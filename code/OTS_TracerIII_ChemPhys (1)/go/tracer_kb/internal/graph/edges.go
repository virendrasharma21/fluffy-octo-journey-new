package graph

import (
	"fmt"
	"sync"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// EdgeEmitter wraps NodeRegistry commit calls and routes writes to Neo4jWriter.
// It deduplicates edges (key: from_id:type:to_id) and maintains a deferred queue
// for edges whose target node has not yet been committed.
//
// Goroutine-safe: the emittedEdges map is protected by a mutex. The registry's
// own mutex guards node maps; EdgeEmitter takes no additional lock on the registry.
type EdgeEmitter struct {
	registry     *NodeRegistry
	bridge       Neo4jWriter
	mu           sync.Mutex
	emittedEdges map[string]bool // key: "from_id:type:to_id"
	deferred     []Edge          // edges awaiting target node commitment
	log          *zap.Logger
}

// NewEdgeEmitter constructs an EdgeEmitter.
func NewEdgeEmitter(registry *NodeRegistry, bridge Neo4jWriter, log *zap.Logger) *EdgeEmitter {
	return &EdgeEmitter{
		registry:     registry,
		bridge:       bridge,
		emittedEdges: make(map[string]bool),
		log:          log,
	}
}

// CommitVariable commits a VariableNode and persists it via Neo4jBridge.
// Returns the node actually stored (may differ from n on duplicate name).
func (e *EdgeEmitter) CommitVariable(n *nodes.VariableNode) (*nodes.VariableNode, error) {
	stored, edges := e.registry.CommitVariable(n)
	if err := e.bridge.WriteVariable(stored); err != nil {
		return nil, fmt.Errorf("edge_emitter: write variable %q: %w", n.Name, err)
	}
	return stored, e.emit(edges)
}

// CommitEquation commits an EquationNode and emits all immediately determinable edges.
func (e *EdgeEmitter) CommitEquation(n *nodes.EquationNode) error {
	edges := e.registry.CommitEquation(n)
	if err := e.bridge.WriteEquation(n); err != nil {
		return fmt.Errorf("edge_emitter: write equation %q: %w", n.ItemID, err)
	}
	return e.emit(edges)
}

// CommitTerm commits a TermNode and emits TERM_CONFLICTS edges.
// Edges to not-yet-committed terms are placed on the deferred queue.
func (e *EdgeEmitter) CommitTerm(n *nodes.TermNode) error {
	immediate, deferred := e.registry.CommitTerm(n)
	if err := e.bridge.WriteTerm(n); err != nil {
		return fmt.Errorf("edge_emitter: write term %q: %w", n.TypeID, err)
	}
	e.mu.Lock()
	e.deferred = append(e.deferred, deferred...)
	e.mu.Unlock()
	return e.emit(immediate)
}

// CommitConstraint commits a ConstraintNode.
func (e *EdgeEmitter) CommitConstraint(n *nodes.ConstraintNode) error {
	edges := e.registry.CommitConstraint(n)
	if err := e.bridge.WriteConstraint(n); err != nil {
		return fmt.Errorf("edge_emitter: write constraint %q: %w", n.ConstraintID, err)
	}
	return e.emit(edges)
}

// FlushDeferred attempts to emit all edges in the deferred queue.
// Called at the end of each stage. Edges whose target is still not committed
// are logged as warnings and discarded.
func (e *EdgeEmitter) FlushDeferred() error {
	e.mu.Lock()
	pending := e.deferred
	e.deferred = nil
	e.mu.Unlock()

	var remaining []Edge
	for _, edge := range pending {
		// Check whether the target is now committed.
		switch edge.Type {
		case EdgeTermConflicts:
			if e.registry.GetTerm(edge.ToID) != nil {
				if err := e.emit([]Edge{edge}); err != nil {
					return err
				}
				continue
			}
		}
		// Target still not committed.
		e.log.Warn("deferred edge target not committed",
			zap.String("from", edge.FromID), zap.String("type", string(edge.Type)),
			zap.String("to", edge.ToID))
		remaining = append(remaining, edge)
	}

	if len(remaining) > 0 {
		e.log.Warn("deferred edges unresolved after flush", zap.Int("count", len(remaining)))
	}
	return nil
}

// RunPostStage2Scan emits DEPENDENCY edges across equations after Stage 2 completes.
func (e *EdgeEmitter) RunPostStage2Scan() error {
	edges := e.registry.PostStage2DependencyScan()
	return e.emit(edges)
}

// Registry returns the underlying NodeRegistry for result reporting.
func (e *EdgeEmitter) Registry() *NodeRegistry {
	return e.registry
}

// emit writes a batch of edges through deduplication then to Neo4jBridge.
func (e *EdgeEmitter) emit(edges []Edge) error {
	if len(edges) == 0 {
		return nil
	}
	e.mu.Lock()
	toWrite := make([]Edge, 0, len(edges))
	for _, edge := range edges {
		key := fmt.Sprintf("%s:%s:%s", edge.FromID, edge.Type, edge.ToID)
		if !e.emittedEdges[key] {
			e.emittedEdges[key] = true
			toWrite = append(toWrite, edge)
		}
	}
	e.mu.Unlock()

	if len(toWrite) == 0 {
		return nil
	}
	if err := e.bridge.WriteEdges(toWrite); err != nil {
		return fmt.Errorf("edge_emitter: write edges: %w", err)
	}
	e.log.Debug("edges emitted", zap.Int("count", len(toWrite)))
	return nil
}
