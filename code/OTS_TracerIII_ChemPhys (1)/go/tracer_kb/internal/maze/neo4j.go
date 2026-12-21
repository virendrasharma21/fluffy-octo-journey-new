package maze

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"

	neo4jdriver "github.com/neo4j/neo4j-go-driver/v5/neo4j"
)

// Neo4jSession is an interface satisfied by neo4j.SessionWithContext so we
// can inject a mock in tests. The variadic matches the driver's Run signature.
type Neo4jSession interface {
	Run(ctx context.Context, cypher string, params map[string]any,
		configurers ...func(*neo4jdriver.TransactionConfig)) (Neo4jResult, error)
}

// Neo4jResult is the driver's result cursor; a type alias so Neo4jSession matches
// neo4j.SessionWithContext (identical Run return type).
type Neo4jResult = neo4jdriver.ResultWithContext

// ── Node MERGE templates ─────────────────────────────────────────────────────

// MergeDataConstraint upserts a DataConstraint node.
func MergeDataConstraint(ctx context.Context, sess Neo4jSession, n *DataConstraint) error {
	catJSON, _ := json.Marshal(n.CategoryAssignments)
	params := map[string]any{
		"id":                   n.ID,
		"name":                 n.Name,
		"description":          n.Description,
		"data_format":          n.DataFormat,
		"known_issues":         n.KnownIssues,
		"column_count":         n.ColumnCount,
		"row_count_hint":       n.RowCountHint,
		"temporal_resolution":  n.TemporalResolution,
		"parent_categories":    n.ParentCategories,
		"category_assignments": string(catJSON),
		"trap_type":            n.TrapType,
		"trap_severity":        n.TrapSeverity,
		"correct_handling":     n.CorrectHandling,
		"trap_target_ref":      n.TrapTargetRef,
	}
	if jq := n.JudgingQuestion; jq != nil {
		jqJSON, _ := json.Marshal(jq)
		params["judging_question"] = string(jqJSON)
	}
	cypher := `
MERGE (n:DataConstraint {id: $id})
SET n.name                = $name,
    n.description         = $description,
    n.data_format         = $data_format,
    n.known_issues        = $known_issues,
    n.column_count        = $column_count,
    n.row_count_hint      = $row_count_hint,
    n.temporal_resolution = $temporal_resolution,
    n.parent_categories   = $parent_categories,
    n.category_assignments = $category_assignments,
    n.trap_type           = $trap_type,
    n.trap_severity       = $trap_severity,
    n.correct_handling    = $correct_handling,
    n.trap_target_ref     = $trap_target_ref`
	if _, ok := params["judging_question"]; ok {
		cypher += `,
    n.judging_question    = $judging_question`
	}
	return runCypher(ctx, sess, cypher, params)
}

// MergeCoordinationProtocol upserts a CoordinationProtocol node.
func MergeCoordinationProtocol(ctx context.Context, sess Neo4jSession, n *CoordinationProtocol) error {
	catJSON, _ := json.Marshal(n.CategoryAssignments)
	visJSON, _ := json.Marshal(n.VisibilityRules)
	params := map[string]any{
		"id":                   n.ID,
		"name":                 n.Name,
		"description":          n.Description,
		"protocol_type":        n.ProtocolType,
		"participants":         n.Participants,
		"visibility_rules":     string(visJSON),
		"failure_mode":         n.FailureMode,
		"timeout_seconds":      n.TimeoutSeconds,
		"quorum":               n.Quorum,
		"parent_categories":    n.ParentCategories,
		"category_assignments": string(catJSON),
		"trap_type":            n.TrapType,
		"trap_severity":        n.TrapSeverity,
	}
	cypher := `
MERGE (n:CoordinationProtocol {id: $id})
SET n.name                = $name,
    n.description         = $description,
    n.protocol_type       = $protocol_type,
    n.participants        = $participants,
    n.visibility_rules    = $visibility_rules,
    n.failure_mode        = $failure_mode,
    n.timeout_seconds     = $timeout_seconds,
    n.quorum              = $quorum,
    n.parent_categories   = $parent_categories,
    n.category_assignments = $category_assignments,
    n.trap_type           = $trap_type,
    n.trap_severity       = $trap_severity`
	return runCypher(ctx, sess, cypher, params)
}

// MergeTemporalConstraint upserts a TemporalConstraint node.
func MergeTemporalConstraint(ctx context.Context, sess Neo4jSession, n *TemporalConstraint) error {
	catJSON, _ := json.Marshal(n.CategoryAssignments)
	params := map[string]any{
		"id":                   n.ID,
		"name":                 n.Name,
		"description":          n.Description,
		"constraint_type":      n.ConstraintType,
		"anchor_ref":           n.AnchorRef,
		"duration_seconds":     n.DurationSeconds,
		"hard":                 n.Hard,
		"parent_categories":    n.ParentCategories,
		"category_assignments": string(catJSON),
		"trap_type":            n.TrapType,
	}
	cypher := `
MERGE (n:TemporalConstraint {id: $id})
SET n.name                = $name,
    n.description         = $description,
    n.constraint_type     = $constraint_type,
    n.anchor_ref          = $anchor_ref,
    n.duration_seconds    = $duration_seconds,
    n.hard                = $hard,
    n.parent_categories   = $parent_categories,
    n.category_assignments = $category_assignments,
    n.trap_type           = $trap_type`
	return runCypher(ctx, sess, cypher, params)
}

// MergeOutputSchema upserts an OutputSchema node.
func MergeOutputSchema(ctx context.Context, sess Neo4jSession, n *OutputSchema) error {
	catJSON, _ := json.Marshal(n.CategoryAssignments)
	params := map[string]any{
		"id":                   n.ID,
		"name":                 n.Name,
		"description":          n.Description,
		"format_type":          n.FormatType,
		"required_fields":      n.RequiredFields,
		"forbidden_fields":     n.ForbiddenFields,
		"max_length":           n.MaxLength,
		"parent_categories":    n.ParentCategories,
		"category_assignments": string(catJSON),
		"trap_type":            n.TrapType,
	}
	cypher := `
MERGE (n:OutputSchema {id: $id})
SET n.name                = $name,
    n.description         = $description,
    n.format_type         = $format_type,
    n.required_fields     = $required_fields,
    n.forbidden_fields    = $forbidden_fields,
    n.max_length          = $max_length,
    n.parent_categories   = $parent_categories,
    n.category_assignments = $category_assignments,
    n.trap_type           = $trap_type`
	return runCypher(ctx, sess, cypher, params)
}

// MergeMetaCognitiveRequirement upserts a MetaCognitiveRequirement node.
func MergeMetaCognitiveRequirement(ctx context.Context, sess Neo4jSession, n *MetaCognitiveRequirement) error {
	catJSON, _ := json.Marshal(n.CategoryAssignments)
	params := map[string]any{
		"id":                   n.ID,
		"name":                 n.Name,
		"description":          n.Description,
		"requirement_type":     n.RequirementType,
		"threshold":            n.Threshold,
		"trigger_condition":    n.TriggerCondition,
		"parent_categories":    n.ParentCategories,
		"category_assignments": string(catJSON),
		"trap_type":            n.TrapType,
	}
	cypher := `
MERGE (n:MetaCognitiveRequirement {id: $id})
SET n.name                = $name,
    n.description         = $description,
    n.requirement_type    = $requirement_type,
    n.threshold           = $threshold,
    n.trigger_condition   = $trigger_condition,
    n.parent_categories   = $parent_categories,
    n.category_assignments = $category_assignments,
    n.trap_type           = $trap_type`
	return runCypher(ctx, sess, cypher, params)
}

// ── Edge MERGE templates ─────────────────────────────────────────────────────

// MergeTensionEdge upserts a TENSIONS_WITH edge.
func MergeTensionEdge(ctx context.Context, sess Neo4jSession, e *TensionEdge) error {
	catJSON, _ := json.Marshal(e.AffectedCategories)
	params := map[string]any{
		"from_id":                e.FromID,
		"to_id":                  e.ToID,
		"tension_kind":           e.TensionKind,
		"affected_categories":    string(catJSON),
		"resolution_strategy":    e.ResolutionStrategy,
		"feasibility_width":      e.FeasibilityWidth,
		"difficulty_contribution": e.DifficultyContribution,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:TENSIONS_WITH]->(b)
SET r.tension_kind            = $tension_kind,
    r.affected_categories     = $affected_categories,
    r.resolution_strategy     = $resolution_strategy,
    r.feasibility_width       = $feasibility_width,
    r.difficulty_contribution = $difficulty_contribution`
	return runCypher(ctx, sess, cypher, params)
}

// MergeDependsOnEdge upserts a MAZE_DEPENDS_ON edge.
func MergeDependsOnEdge(ctx context.Context, sess Neo4jSession, e *DependsOnEdge) error {
	params := map[string]any{
		"from_id":         e.FromID,
		"to_id":           e.ToID,
		"dependency_type": e.DependencyType,
		"hard":            e.Hard,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:MAZE_DEPENDS_ON]->(b)
SET r.dependency_type = $dependency_type,
    r.hard            = $hard`
	return runCypher(ctx, sess, cypher, params)
}

// MergeScopesEdge upserts a MAZE_SCOPES edge.
func MergeScopesEdge(ctx context.Context, sess Neo4jSession, e *ScopesEdge) error {
	params := map[string]any{
		"from_id":          e.FromID,
		"to_id":            e.ToID,
		"scope_dimension":  e.ScopeDimension,
		"scope_expression": e.ScopeExpression,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:MAZE_SCOPES]->(b)
SET r.scope_dimension  = $scope_dimension,
    r.scope_expression = $scope_expression`
	return runCypher(ctx, sess, cypher, params)
}

// MergeReinforcesEdge upserts a MAZE_REINFORCES edge.
func MergeReinforcesEdge(ctx context.Context, sess Neo4jSession, e *ReinforcesEdge) error {
	params := map[string]any{
		"from_id":               e.FromID,
		"to_id":                 e.ToID,
		"compound_mechanism":    e.CompoundMechanism,
		"difficulty_multiplier": e.DifficultyMultiplier,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:MAZE_REINFORCES]->(b)
SET r.compound_mechanism    = $compound_mechanism,
    r.difficulty_multiplier = $difficulty_multiplier`
	return runCypher(ctx, sess, cypher, params)
}

// MergeGatesEdge upserts a MAZE_GATES edge.
func MergeGatesEdge(ctx context.Context, sess Neo4jSession, e *GatesEdge) error {
	params := map[string]any{
		"from_id":   e.FromID,
		"to_id":     e.ToID,
		"gate_type": e.GateType,
		"blocking":  e.Blocking,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:MAZE_GATES]->(b)
SET r.gate_type = $gate_type,
    r.blocking  = $blocking`
	return runCypher(ctx, sess, cypher, params)
}

// MergeInformsEdge upserts a MAZE_INFORMS edge.
func MergeInformsEdge(ctx context.Context, sess Neo4jSession, e *InformsEdge) error {
	params := map[string]any{
		"from_id":          e.FromID,
		"to_id":            e.ToID,
		"information_kind": e.InformationKind,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:MAZE_INFORMS]->(b)
SET r.information_kind = $information_kind`
	return runCypher(ctx, sess, cypher, params)
}

// MergeTestsKnowledgeEdge upserts a TESTS_KNOWLEDGE cross-layer edge.
func MergeTestsKnowledgeEdge(ctx context.Context, sess Neo4jSession, e *TestsKnowledgeEdge) error {
	params := map[string]any{
		"from_id":        e.FromID,
		"to_id":          e.ToID,
		"knowledge_kind": e.KnowledgeKind,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:TESTS_KNOWLEDGE]->(b)
SET r.knowledge_kind = $knowledge_kind`
	return runCypher(ctx, sess, cypher, params)
}

// MergeMapsToVariableEdge upserts a MAPS_TO_VARIABLE cross-layer edge.
func MergeMapsToVariableEdge(ctx context.Context, sess Neo4jSession, e *MapsToVariableEdge) error {
	params := map[string]any{
		"from_id":      e.FromID,
		"to_id":        e.ToID,
		"mapping_kind": e.MappingKind,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:MAPS_TO_VARIABLE]->(b)
SET r.mapping_kind = $mapping_kind`
	return runCypher(ctx, sess, cypher, params)
}

// MergeEnforcesRuleEdge upserts an ENFORCES_RULE cross-layer edge.
func MergeEnforcesRuleEdge(ctx context.Context, sess Neo4jSession, e *EnforcesRuleEdge) error {
	params := map[string]any{
		"from_id":            e.FromID,
		"to_id":              e.ToID,
		"enforcement_level":  e.EnforcementLevel,
	}
	cypher := `
MATCH (a {id: $from_id}), (b {id: $to_id})
MERGE (a)-[r:ENFORCES_RULE]->(b)
SET r.enforcement_level = $enforcement_level`
	return runCypher(ctx, sess, cypher, params)
}

// ── Cypher evaluation queries ────────────────────────────────────────────────

// CypherMazeDifficultyScore returns Cypher for the maze difficulty score.
const CypherMazeDifficultyScore = `
// Maze difficulty score for a scenario
MATCH (n)-[t:TENSIONS_WITH]->()
WHERE n.id IN $node_ids
WITH sum(t.difficulty_contribution) AS tension_sum
MATCH ()-[r:MAZE_REINFORCES]-()
WHERE r.difficulty_multiplier > 1.0
WITH tension_sum, reduce(mult = 1.0, r IN collect(r) | mult * r.difficulty_multiplier) AS reinforce_mult
RETURN tension_sum * reinforce_mult AS difficulty_score`

// CypherCategoryPressureMap returns Cypher for per-category tension density.
const CypherCategoryPressureMap = `
// Count tensions per RubricCategory
MATCH ()-[t:TENSIONS_WITH]->()
UNWIND t.affected_categories AS cat
RETURN cat, count(*) AS tension_count
ORDER BY tension_count DESC`

// CypherNarrowestCorridor returns Cypher to find the hardest tension.
const CypherNarrowestCorridor = `
// Find TENSIONS_WITH edges with narrowest feasibility
MATCH (a)-[t:TENSIONS_WITH]->(b)
WHERE t.feasibility_width = 'exact_single_value'
RETURN a.name AS from_name, b.name AS to_name,
       t.tension_kind, t.difficulty_contribution
ORDER BY t.difficulty_contribution DESC
LIMIT 10`

// CypherDependencyChainDepth returns Cypher for the longest DEPENDS_ON path.
const CypherDependencyChainDepth = `
// Longest dependency chain in the maze
MATCH path = (start)-[:MAZE_DEPENDS_ON*]->(end)
WHERE NOT ()-[:MAZE_DEPENDS_ON]->(start)
RETURN length(path) AS depth, [n IN nodes(path) | n.name] AS chain
ORDER BY depth DESC
LIMIT 1`

// CypherGateCoverage returns Cypher for fraction of nodes behind gates.
const CypherGateCoverage = `
// Fraction of maze nodes reachable from MAZE_GATES edges
MATCH (g)-[:MAZE_GATES]->(downstream)
WITH collect(DISTINCT downstream.id) AS gated
MATCH (all_nodes)
WHERE all_nodes.id IN $node_ids
RETURN toFloat(size(gated)) / toFloat(count(all_nodes)) AS gate_coverage`

// CypherOverlayIsolation returns Cypher to delete all maze overlay nodes and edges.
const CypherOverlayIsolation = `
// Clean peel: delete the overlay for a specific scenario
MATCH (n)
WHERE n.id IN $node_ids
DETACH DELETE n`

// CypherCategoryAssignmentAudit returns Cypher to find high-risk implicit assignments.
const CypherCategoryAssignmentAudit = `
// Find nodes with implicit category assignments with high violation_likelihood
MATCH (n)
WHERE n.id IN $node_ids
  AND any(a IN n.category_assignments WHERE
    a.visibility = 'implicit'
    AND a.implicit_evidence.violation_likelihood = 'high')
RETURN n.name, n.category_assignments`

// ── Internal helper ──────────────────────────────────────────────────────────

func runCypher(ctx context.Context, sess Neo4jSession, cypher string, params map[string]any) error {
	result, err := sess.Run(ctx, strings.TrimSpace(cypher), params)
	if err != nil {
		return fmt.Errorf("neo4j run: %w", err)
	}
	if _, err := result.Consume(ctx); err != nil {
		return fmt.Errorf("neo4j consume: %w", err)
	}
	return nil
}
