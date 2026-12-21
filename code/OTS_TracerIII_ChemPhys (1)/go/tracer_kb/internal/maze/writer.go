package maze

import (
	"context"
	"encoding/json"
	"fmt"
	"log/slog"
	"os"
	"path/filepath"
	"sync"
	"sync/atomic"

	"golang.org/x/sync/errgroup"
)

// MazeWriter orchestrates the three-phase concurrent Neo4j ingestion pipeline.
//
// Phase 1 (single goroutine): Load maze_overlay.json + structural validation.
// Phase 2 (N goroutines): Concurrent node MERGE. Nodes are independent so
//   all N goroutines can run in parallel. Each goroutine writes one node.
// Phase 3 (M goroutines): Concurrent edge MERGE. Runs AFTER all nodes are
//   written (edges reference node IDs). Three sub-pools run concurrently:
//   (a) Intra-maze edges, (b) TENSIONS_WITH, (c) Cross-layer edges.
//
// Checkpoint-based resumability: a checkpoint file records the IDs of
// already-written nodes/edges so the pipeline can be resumed after failure.
type MazeWriter struct {
	// SessionFactory creates a new Neo4jSession for each goroutine.
	// This signature is compatible with neo4j.NewDriverWithContext().NewSession().
	SessionFactory func() Neo4jSession

	// Concurrency is the max number of goroutines per phase. Default: 8.
	Concurrency int

	// CheckpointDir is the directory where checkpoint files are stored.
	// If empty, checkpoints are disabled.
	CheckpointDir string

	logger *slog.Logger
}

// NewMazeWriter constructs a MazeWriter with sensible defaults.
func NewMazeWriter(sessionFactory func() Neo4jSession, concurrency int, checkpointDir string) *MazeWriter {
	if concurrency <= 0 {
		concurrency = 8
	}
	return &MazeWriter{
		SessionFactory: sessionFactory,
		Concurrency:    concurrency,
		CheckpointDir:  checkpointDir,
		logger:         slog.Default(),
	}
}

// checkpoint holds the set of already-written node/edge IDs.
type checkpoint struct {
	mu      sync.Mutex
	written map[string]bool
	path    string
}

func loadCheckpoint(dir string) *checkpoint {
	cp := &checkpoint{written: make(map[string]bool)}
	if dir == "" {
		return cp
	}
	cp.path = filepath.Join(dir, "maze_writer_checkpoint.json")
	data, err := os.ReadFile(cp.path)
	if err != nil {
		return cp
	}
	_ = json.Unmarshal(data, &cp.written)
	return cp
}

func (cp *checkpoint) isDone(id string) bool {
	cp.mu.Lock()
	defer cp.mu.Unlock()
	return cp.written[id]
}

func (cp *checkpoint) markDone(id string) {
	cp.mu.Lock()
	defer cp.mu.Unlock()
	cp.written[id] = true
	if cp.path == "" {
		return
	}
	data, _ := json.Marshal(cp.written)
	_ = os.WriteFile(cp.path, data, 0o644)
}

// Write executes the full three-phase ingestion pipeline.
func (w *MazeWriter) Write(ctx context.Context, overlay *MazeOverlay) error {
	// ── Phase 1: Validate ──────────────────────────────────────────────────
	w.logger.Info("MazeWriter Phase 1: validating overlay",
		"scenario_id", overlay.ScenarioID,
		"nodes", len(overlay.Nodes))

	if err := validateOverlay(overlay); err != nil {
		return fmt.Errorf("MazeWriter phase 1 validation: %w", err)
	}

	cp := loadCheckpoint(w.CheckpointDir)

	// ── Phase 2: Concurrent node writes ───────────────────────────────────
	w.logger.Info("MazeWriter Phase 2: writing nodes", "concurrency", w.Concurrency)

	var written, skipped atomic.Int64

	g2, ctx2 := errgroup.WithContext(ctx)
	g2.SetLimit(w.Concurrency)

	for i := range overlay.Nodes {
		node := &overlay.Nodes[i]
		nodeID := node.NodeID()
		if cp.isDone("node:" + nodeID) {
			skipped.Add(1)
			continue
		}
		g2.Go(func() error {
			sess := w.SessionFactory()
			if err := mergeNode(ctx2, sess, node); err != nil {
				return fmt.Errorf("node %s: %w", nodeID, err)
			}
			cp.markDone("node:" + nodeID)
			written.Add(1)
			return nil
		})
	}
	if err := g2.Wait(); err != nil {
		return fmt.Errorf("MazeWriter phase 2: %w", err)
	}
	w.logger.Info("MazeWriter Phase 2 complete",
		"written", written.Load(), "skipped", skipped.Load())

	// ── Phase 3: Concurrent edge writes ───────────────────────────────────
	w.logger.Info("MazeWriter Phase 3: writing edges")

	g3, ctx3 := errgroup.WithContext(ctx)

	// Sub-pool (a): intra-maze edges
	g3.Go(func() error {
		return w.writeIntraEdges(ctx3, overlay, cp)
	})

	// Sub-pool (b): TENSIONS_WITH edges (already in intra_edges.tensions)
	// — tensions are part of sub-pool (a) since they are intra-maze edges.
	// Split here is for conceptual clarity; tensions are written in sub-pool (a).

	// Sub-pool (c): cross-layer edges
	g3.Go(func() error {
		return w.writeCrossLayerEdges(ctx3, overlay, cp)
	})

	if err := g3.Wait(); err != nil {
		return fmt.Errorf("MazeWriter phase 3: %w", err)
	}

	w.logger.Info("MazeWriter complete", "scenario_id", overlay.ScenarioID)
	return nil
}

// writeIntraEdges writes all intra-maze edges with bounded parallelism.
func (w *MazeWriter) writeIntraEdges(ctx context.Context, o *MazeOverlay, cp *checkpoint) error {
	g, ctx := errgroup.WithContext(ctx)
	g.SetLimit(w.Concurrency)

	for i := range o.IntraEdges.Tensions {
		e := &o.IntraEdges.Tensions[i]
		if cp.isDone("tension:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeTensionEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("tension %s: %w", e.ID, err)
			}
			cp.markDone("tension:" + e.ID)
			return nil
		})
	}
	for i := range o.IntraEdges.DependsOn {
		e := &o.IntraEdges.DependsOn[i]
		if cp.isDone("depends:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeDependsOnEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("depends_on %s: %w", e.ID, err)
			}
			cp.markDone("depends:" + e.ID)
			return nil
		})
	}
	for i := range o.IntraEdges.Scopes {
		e := &o.IntraEdges.Scopes[i]
		if cp.isDone("scopes:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeScopesEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("scopes %s: %w", e.ID, err)
			}
			cp.markDone("scopes:" + e.ID)
			return nil
		})
	}
	for i := range o.IntraEdges.Reinforces {
		e := &o.IntraEdges.Reinforces[i]
		if cp.isDone("reinforces:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeReinforcesEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("reinforces %s: %w", e.ID, err)
			}
			cp.markDone("reinforces:" + e.ID)
			return nil
		})
	}
	for i := range o.IntraEdges.Gates {
		e := &o.IntraEdges.Gates[i]
		if cp.isDone("gates:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeGatesEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("gates %s: %w", e.ID, err)
			}
			cp.markDone("gates:" + e.ID)
			return nil
		})
	}
	for i := range o.IntraEdges.Informs {
		e := &o.IntraEdges.Informs[i]
		if cp.isDone("informs:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeInformsEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("informs %s: %w", e.ID, err)
			}
			cp.markDone("informs:" + e.ID)
			return nil
		})
	}
	return g.Wait()
}

// writeCrossLayerEdges writes all cross-layer edges with bounded parallelism.
func (w *MazeWriter) writeCrossLayerEdges(ctx context.Context, o *MazeOverlay, cp *checkpoint) error {
	g, ctx := errgroup.WithContext(ctx)
	g.SetLimit(w.Concurrency)

	for i := range o.CrossLayerEdges.TestsKnowledge {
		e := &o.CrossLayerEdges.TestsKnowledge[i]
		if cp.isDone("tk:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeTestsKnowledgeEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("tests_knowledge %s: %w", e.ID, err)
			}
			cp.markDone("tk:" + e.ID)
			return nil
		})
	}
	for i := range o.CrossLayerEdges.MapsToVariable {
		e := &o.CrossLayerEdges.MapsToVariable[i]
		if cp.isDone("mv:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeMapsToVariableEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("maps_to_variable %s: %w", e.ID, err)
			}
			cp.markDone("mv:" + e.ID)
			return nil
		})
	}
	for i := range o.CrossLayerEdges.EnforcesRule {
		e := &o.CrossLayerEdges.EnforcesRule[i]
		if cp.isDone("er:" + e.ID) {
			continue
		}
		g.Go(func() error {
			sess := w.SessionFactory()
			if err := MergeEnforcesRuleEdge(ctx, sess, e); err != nil {
				return fmt.Errorf("enforces_rule %s: %w", e.ID, err)
			}
			cp.markDone("er:" + e.ID)
			return nil
		})
	}
	return g.Wait()
}

// mergeNode dispatches to the correct MERGE function based on node type.
func mergeNode(ctx context.Context, sess Neo4jSession, node *MazeNode) error {
	switch node.NodeType {
	case "DataConstraint":
		if node.DataConstraint == nil {
			return fmt.Errorf("DataConstraint node has nil payload")
		}
		return MergeDataConstraint(ctx, sess, node.DataConstraint)
	case "CoordinationProtocol":
		if node.CoordinationProtocol == nil {
			return fmt.Errorf("CoordinationProtocol node has nil payload")
		}
		return MergeCoordinationProtocol(ctx, sess, node.CoordinationProtocol)
	case "TemporalConstraint":
		if node.TemporalConstraint == nil {
			return fmt.Errorf("TemporalConstraint node has nil payload")
		}
		return MergeTemporalConstraint(ctx, sess, node.TemporalConstraint)
	case "OutputSchema":
		if node.OutputSchema == nil {
			return fmt.Errorf("OutputSchema node has nil payload")
		}
		return MergeOutputSchema(ctx, sess, node.OutputSchema)
	case "MetaCognitiveRequirement":
		if node.MetaCognitiveRequirement == nil {
			return fmt.Errorf("MetaCognitiveRequirement node has nil payload")
		}
		return MergeMetaCognitiveRequirement(ctx, sess, node.MetaCognitiveRequirement)
	default:
		// RubricComponent and other nodes handled as raw MERGE via generic Cypher
		return mergeRawNode(ctx, sess, node)
	}
}

// mergeRawNode handles node kinds that are not in the 5 structured types
// (e.g. RubricComponent from existing agentic layer).
func mergeRawNode(ctx context.Context, sess Neo4jSession, node *MazeNode) error {
	var raw map[string]any
	if err := json.Unmarshal(node.RawNode, &raw); err != nil {
		return fmt.Errorf("raw node unmarshal: %w", err)
	}
	id, _ := raw["id"].(string)
	if id == "" {
		return fmt.Errorf("raw node has no id field")
	}
	label := node.NodeType
	if label == "" {
		label = "MazeNode"
	}
	cypher := fmt.Sprintf(`
MERGE (n:%s {id: $id})
SET n += $props`, label)
	params := map[string]any{
		"id":    id,
		"props": raw,
	}
	return runCypher(ctx, sess, cypher, params)
}
