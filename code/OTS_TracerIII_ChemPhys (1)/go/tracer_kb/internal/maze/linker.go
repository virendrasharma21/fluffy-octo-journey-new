package maze

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"

	"golang.org/x/sync/errgroup"
)

// CrossLayerLinker resolves cross-layer edges from the MazeOverlay against the
// existing knowledge graph, then writes them via Neo4j MERGE.
//
// The three cross-layer edge kinds are:
//   - TESTS_KNOWLEDGE  (RubricComponent → existing KG nodes)
//   - MAPS_TO_VARIABLE (DataConstraint   → Variable)
//   - ENFORCES_RULE    (CoordinationProtocol → StandardRule)
//
// For TESTS_KNOWLEDGE the extractor embeds rubric text and retrieves the K
// nearest neighbours from the knowledge graph's vector index. We re-execute
// that lookup here to confirm all cross-layer endpoints actually exist in Neo4j
// before writing the edge.
type CrossLayerLinker struct {
	// SessionFactory creates one Neo4jSession per goroutine.
	SessionFactory func() Neo4jSession

	// Concurrency is the max number of goroutines for cross-layer checks.
	Concurrency int
}

// NewCrossLayerLinker constructs a linker with sensible defaults.
func NewCrossLayerLinker(sessionFactory func() Neo4jSession) *CrossLayerLinker {
	return &CrossLayerLinker{
		SessionFactory: sessionFactory,
		Concurrency:    8,
	}
}

// VerifyAndLink validates that every cross-layer edge endpoint exists in the
// graph, then writes the edges concurrently.
//
// Edges whose target node does not exist are logged and skipped; no error is
// returned for missing targets to keep the pipeline idempotent when the KG is
// partially populated.
func (l *CrossLayerLinker) VerifyAndLink(ctx context.Context, overlay *MazeOverlay) error {
	g, ctx := errgroup.WithContext(ctx)
	g.SetLimit(l.Concurrency)

	// TESTS_KNOWLEDGE
	for i := range overlay.CrossLayerEdges.TestsKnowledge {
		e := &overlay.CrossLayerEdges.TestsKnowledge[i]
		g.Go(func() error {
			sess := l.SessionFactory()
			exists, err := nodeExists(ctx, sess, e.ToID)
			if err != nil {
				return fmt.Errorf("TESTS_KNOWLEDGE check %s→%s: %w", e.FromID, e.ToID, err)
			}
			if !exists {
				// Target node absent — skip silently; extractor may have
				// proposed a node that has not yet been ingested.
				return nil
			}
			return MergeTestsKnowledgeEdge(ctx, sess, e)
		})
	}

	// MAPS_TO_VARIABLE
	for i := range overlay.CrossLayerEdges.MapsToVariable {
		e := &overlay.CrossLayerEdges.MapsToVariable[i]
		g.Go(func() error {
			sess := l.SessionFactory()
			exists, err := nodeExists(ctx, sess, e.ToID)
			if err != nil {
				return fmt.Errorf("MAPS_TO_VARIABLE check %s→%s: %w", e.FromID, e.ToID, err)
			}
			if !exists {
				return nil
			}
			return MergeMapsToVariableEdge(ctx, sess, e)
		})
	}

	// ENFORCES_RULE
	for i := range overlay.CrossLayerEdges.EnforcesRule {
		e := &overlay.CrossLayerEdges.EnforcesRule[i]
		g.Go(func() error {
			sess := l.SessionFactory()
			exists, err := nodeExists(ctx, sess, e.ToID)
			if err != nil {
				return fmt.Errorf("ENFORCES_RULE check %s→%s: %w", e.FromID, e.ToID, err)
			}
			if !exists {
				return nil
			}
			return MergeEnforcesRuleEdge(ctx, sess, e)
		})
	}

	return g.Wait()
}

// nodeExists runs a cheap MATCH to verify the node is present in the graph.
func nodeExists(ctx context.Context, sess Neo4jSession, nodeID string) (bool, error) {
	const cypher = `MATCH (n {id: $id}) RETURN count(n) AS c`
	result, err := sess.Run(ctx, cypher, map[string]any{"id": nodeID})
	if err != nil {
		return false, err
	}
	if result.Next(ctx) {
		c, _ := result.Record().Get("c")
		if count, ok := toInt64(c); ok {
			return count > 0, nil
		}
	}
	return false, result.Err()
}

// toInt64 coerces neo4j integer result values.
func toInt64(v any) (int64, bool) {
	switch t := v.(type) {
	case int64:
		return t, true
	case float64:
		return int64(t), true
	case json.Number:
		n, err := t.Int64()
		return n, err == nil
	}
	return 0, false
}

// OverlayDiffReport computes a diff between the maze overlay and the current
// graph state, useful for incremental updates.
type OverlayDiffReport struct {
	MissingNodes         []string
	MissingIntraEdges    []string
	MissingCrossEdges    []string
	UnresolvableCrossIDs []string
}

// Diff checks which nodes and edges from the overlay are absent from the graph.
func (l *CrossLayerLinker) Diff(ctx context.Context, overlay *MazeOverlay) (*OverlayDiffReport, error) {
	report := &OverlayDiffReport{}
	sess := l.SessionFactory()

	// Collect all node IDs
	allNodeIDs := make([]string, 0, len(overlay.Nodes))
	for _, n := range overlay.Nodes {
		allNodeIDs = append(allNodeIDs, n.NodeID())
	}
	present, err := batchNodeExistence(ctx, sess, allNodeIDs)
	if err != nil {
		return nil, fmt.Errorf("Diff batch node check: %w", err)
	}
	for _, id := range allNodeIDs {
		if !present[id] {
			report.MissingNodes = append(report.MissingNodes, id)
		}
	}

	// Cross-layer edge endpoints against external graph
	crossIDs := make([]string, 0)
	for _, e := range overlay.CrossLayerEdges.TestsKnowledge {
		crossIDs = append(crossIDs, e.ToID)
	}
	for _, e := range overlay.CrossLayerEdges.MapsToVariable {
		crossIDs = append(crossIDs, e.ToID)
	}
	for _, e := range overlay.CrossLayerEdges.EnforcesRule {
		crossIDs = append(crossIDs, e.ToID)
	}
	crossPresent, err := batchNodeExistence(ctx, sess, crossIDs)
	if err != nil {
		return nil, fmt.Errorf("Diff batch cross-layer check: %w", err)
	}
	for _, id := range crossIDs {
		if !crossPresent[id] {
			report.UnresolvableCrossIDs = append(report.UnresolvableCrossIDs, id)
		}
	}
	return report, nil
}

// batchNodeExistence checks many node IDs in one Cypher query using UNWIND.
// Returns a map[id]→exists.
func batchNodeExistence(ctx context.Context, sess Neo4jSession, ids []string) (map[string]bool, error) {
	if len(ids) == 0 {
		return map[string]bool{}, nil
	}
	// Convert []string → []any for Cypher parameter
	params := make([]any, len(ids))
	for i, id := range ids {
		params[i] = id
	}
	const cypher = `
UNWIND $ids AS id
MATCH (n {id: id})
RETURN id`
	result, err := sess.Run(ctx, cypher, map[string]any{"ids": params})
	if err != nil {
		return nil, err
	}
	found := make(map[string]bool, len(ids))
	for result.Next(ctx) {
		rec := result.Record()
		if v, ok := rec.Get("id"); ok {
			found[fmt.Sprint(v)] = true
		}
	}
	return found, result.Err()
}

// BuildCypherMergeScript generates a single idempotent Cypher script that can
// be executed via cypher-shell or neo4j-admin import. This is an alternative
// to the live streaming API for bulk loads.
func BuildCypherMergeScript(overlay *MazeOverlay) (string, error) {
	var b strings.Builder
	b.WriteString("// Auto-generated maze overlay merge script\n")
	b.WriteString("// scenario_id: " + overlay.ScenarioID + "\n\n")

	for i := range overlay.Nodes {
		n := &overlay.Nodes[i]
		if n.DataConstraint != nil {
			line, err := dataConstraintMergeScript(n.DataConstraint)
			if err != nil {
				return "", err
			}
			b.WriteString(line + "\n")
		} else if n.CoordinationProtocol != nil {
			line, err := coordinationProtocolMergeScript(n.CoordinationProtocol)
			if err != nil {
				return "", err
			}
			b.WriteString(line + "\n")
		} else if n.TemporalConstraint != nil {
			line, err := temporalConstraintMergeScript(n.TemporalConstraint)
			if err != nil {
				return "", err
			}
			b.WriteString(line + "\n")
		} else if n.OutputSchema != nil {
			line, err := outputSchemaMergeScript(n.OutputSchema)
			if err != nil {
				return "", err
			}
			b.WriteString(line + "\n")
		} else if n.MetaCognitiveRequirement != nil {
			line, err := metaCogMergeScript(n.MetaCognitiveRequirement)
			if err != nil {
				return "", err
			}
			b.WriteString(line + "\n")
		}
	}

	b.WriteString("\n// Edges\n")
	for _, e := range overlay.IntraEdges.Tensions {
		b.WriteString(fmt.Sprintf(
			"MERGE (a {id:'%s'})-[r:TENSIONS_WITH {id:'%s'}]->(b {id:'%s'}) SET r.tension_kind='%s';\n",
			e.FromID, e.ID, e.ToID, e.TensionKind,
		))
	}
	for _, e := range overlay.IntraEdges.DependsOn {
		b.WriteString(fmt.Sprintf(
			"MERGE (a {id:'%s'})-[r:MAZE_DEPENDS_ON {id:'%s'}]->(b {id:'%s'}) SET r.dependency_type='%s', r.hard=%v;\n",
			e.FromID, e.ID, e.ToID, e.DependencyType, e.Hard,
		))
	}
	for _, e := range overlay.IntraEdges.Gates {
		b.WriteString(fmt.Sprintf(
			"MERGE (a {id:'%s'})-[r:MAZE_GATES {id:'%s'}]->(b {id:'%s'}) SET r.gate_type='%s', r.blocking=%v;\n",
			e.FromID, e.ID, e.ToID, e.GateType, e.Blocking,
		))
	}
	for _, e := range overlay.CrossLayerEdges.TestsKnowledge {
		b.WriteString(fmt.Sprintf(
			"MERGE (a {id:'%s'})-[r:TESTS_KNOWLEDGE {id:'%s'}]->(b {id:'%s'}) SET r.knowledge_kind='%s';\n",
			e.FromID, e.ID, e.ToID, e.KnowledgeKind,
		))
	}
	for _, e := range overlay.CrossLayerEdges.MapsToVariable {
		b.WriteString(fmt.Sprintf(
			"MERGE (a {id:'%s'})-[r:MAPS_TO_VARIABLE {id:'%s'}]->(b {id:'%s'}) SET r.mapping_kind='%s';\n",
			e.FromID, e.ID, e.ToID, e.MappingKind,
		))
	}
	for _, e := range overlay.CrossLayerEdges.EnforcesRule {
		b.WriteString(fmt.Sprintf(
			"MERGE (a {id:'%s'})-[r:ENFORCES_RULE {id:'%s'}]->(b {id:'%s'}) SET r.enforcement_level='%s';\n",
			e.FromID, e.ID, e.ToID, e.EnforcementLevel,
		))
	}

	return b.String(), nil
}

// ── Script helpers for individual node kinds ─────────────────────────────────

func dataConstraintMergeScript(n *DataConstraint) (string, error) {
	cats, err := json.Marshal(n.ParentCategories)
	if err != nil {
		return "", err
	}
	return fmt.Sprintf(
		"MERGE (n:DataConstraint {id:'%s'}) SET n.label='%s', n.data_format='%s', n.parent_categories=%s;",
		n.ID, n.Name, n.DataFormat, string(cats),
	), nil
}

func coordinationProtocolMergeScript(n *CoordinationProtocol) (string, error) {
	cats, err := json.Marshal(n.ParentCategories)
	if err != nil {
		return "", err
	}
	return fmt.Sprintf(
		"MERGE (n:CoordinationProtocol {id:'%s'}) SET n.label='%s', n.protocol_type='%s', n.parent_categories=%s;",
		n.ID, n.Name, n.ProtocolType, string(cats),
	), nil
}

func temporalConstraintMergeScript(n *TemporalConstraint) (string, error) {
	cats, err := json.Marshal(n.ParentCategories)
	if err != nil {
		return "", err
	}
	return fmt.Sprintf(
		"MERGE (n:TemporalConstraint {id:'%s'}) SET n.label='%s', n.constraint_type='%s', n.hard=%v, n.parent_categories=%s;",
		n.ID, n.Name, n.ConstraintType, n.Hard, string(cats),
	), nil
}

func outputSchemaMergeScript(n *OutputSchema) (string, error) {
	cats, err := json.Marshal(n.ParentCategories)
	if err != nil {
		return "", err
	}
	return fmt.Sprintf(
		"MERGE (n:OutputSchema {id:'%s'}) SET n.label='%s', n.format_type='%s', n.parent_categories=%s;",
		n.ID, n.Name, n.FormatType, string(cats),
	), nil
}

func metaCogMergeScript(n *MetaCognitiveRequirement) (string, error) {
	cats, err := json.Marshal(n.ParentCategories)
	if err != nil {
		return "", err
	}
	return fmt.Sprintf(
		"MERGE (n:MetaCognitiveRequirement {id:'%s'}) SET n.label='%s', n.requirement_type='%s', n.parent_categories=%s;",
		n.ID, n.Name, n.RequirementType, string(cats),
	), nil
}
