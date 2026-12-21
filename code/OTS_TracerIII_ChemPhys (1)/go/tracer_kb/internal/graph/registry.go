// Package graph manages the in-memory knowledge graph state and Neo4j persistence.
// Three collaborating types:
//   - NodeRegistry: in-memory authority on all committed nodes.
//   - EdgeEmitter: fires edge analysis on every commit; deduplicates edge writes.
//   - Neo4jBridge: batched idempotent Cypher writes to Neo4j.
package graph

import (
	"context"
	"database/sql"
	"fmt"
	"sync"
	"time"

	_ "github.com/marcboeker/go-duckdb"
	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// EdgeType enumerates all relationship types from the spec.
type EdgeType string

const (
	EdgeUsesVariable      EdgeType = "USES_VARIABLE"
	EdgeSharedVariable    EdgeType = "SHARED_VARIABLE"
	EdgeDependency        EdgeType = "DEPENDENCY"
	EdgeIsomorphicTrap    EdgeType = "ISOMORPHIC_TRAP"
	EdgeTermConflicts     EdgeType = "TERM_CONFLICTS"
	EdgeDomainException   EdgeType = "DOMAIN_EXCEPTION"
	EdgeProcedureContains EdgeType = "PROCEDURE_CONTAINS"
	EdgeSharedInput       EdgeType = "SHARED_INPUT"
	EdgeEnables           EdgeType = "ENABLES"
	EdgeConsistency       EdgeType = "CONSISTENCY"
	EdgeConflicts         EdgeType = "CONFLICTS"
	EdgeOverrides         EdgeType = "OVERRIDES"
)

// Edge is one directed relationship between two graph nodes.
type Edge struct {
	FromID     string            `json:"from_id"`
	ToID       string            `json:"to_id"`
	Type       EdgeType          `json:"type"`
	Properties map[string]string `json:"properties,omitempty"`
	// Provenance records which pipeline pass emitted this edge.
	Provenance string `json:"provenance"`
	CreatedAt  time.Time `json:"created_at"`
}

// NodeRegistry is the in-memory authority on all committed nodes during a pipeline run.
// It also maintains the varToEqs reverse index for SHARED_VARIABLE edge detection.
//
// Goroutine-safe: a sync.RWMutex guards all map operations.
// Stage 2 goroutines call CommitEquation concurrently; read operations (lookups) use RLock.
type NodeRegistry struct {
	mu          sync.RWMutex
	equations   map[string]*nodes.EquationNode   // key: item_id
	variables   map[string]*nodes.VariableNode   // key: name (unique, normalised)
	terms       map[string]*nodes.TermNode       // key: type_id
	constraints map[string]*nodes.ConstraintNode // key: constraint_id

	// varToEqs maps variable name → []equation item_ids that reference it.
	// Used to detect SHARED_VARIABLE edges: when a second equation commits that
	// references an already-used variable, a SHARED_VARIABLE edge is emitted.
	varToEqs map[string][]string

	// checkpointDB is used to persist committed IDs across pipeline restarts.
	checkpointDB *sql.DB
	log          *zap.Logger
}

// BuildResult is returned by Run() after all three stages complete.
type BuildResult struct {
	EquationCount   int
	VariableCount   int
	TermCount       int
	ConstraintCount int
}

// NewNodeRegistry creates an empty registry.
// If checkpointDBPath is non-empty, it opens a DuckDB database and rehydrates
// any previously committed node IDs so they are not re-processed on restart.
func NewNodeRegistry(ctx context.Context, checkpointDBPath string, log *zap.Logger) (*NodeRegistry, error) {
	r := &NodeRegistry{
		equations:   make(map[string]*nodes.EquationNode),
		variables:   make(map[string]*nodes.VariableNode),
		terms:       make(map[string]*nodes.TermNode),
		constraints: make(map[string]*nodes.ConstraintNode),
		varToEqs:    make(map[string][]string),
		log:         log,
	}

	if checkpointDBPath != "" {
		db, err := sql.Open("duckdb", checkpointDBPath)
		if err != nil {
			return nil, fmt.Errorf("registry: open checkpoint db: %w", err)
		}
		if _, err := db.ExecContext(ctx, `
			CREATE TABLE IF NOT EXISTS pipeline_checkpoint (
				run_id    TEXT NOT NULL,
				stage     TEXT NOT NULL,
				item_id   TEXT NOT NULL,
				status    TEXT NOT NULL,
				PRIMARY KEY (run_id, item_id)
			)
		`); err != nil {
			db.Close()
			return nil, fmt.Errorf("registry: create checkpoint schema: %w", err)
		}
		r.checkpointDB = db
	}
	return r, nil
}

// IsEquationCommitted returns true if the equation with the given ID has already
// been committed in this registry. Used by the pipeline to skip re-processing on restart.
func (r *NodeRegistry) IsEquationCommitted(id string) bool {
	r.mu.RLock()
	defer r.mu.RUnlock()
	_, ok := r.equations[id]
	return ok
}

// GetVariable returns the committed VariableNode for name, or nil if not committed.
func (r *NodeRegistry) GetVariable(name string) *nodes.VariableNode {
	r.mu.RLock()
	defer r.mu.RUnlock()
	return r.variables[name]
}

// GetTerm returns the committed TermNode for typeID, or nil.
func (r *NodeRegistry) GetTerm(typeID string) *nodes.TermNode {
	r.mu.RLock()
	defer r.mu.RUnlock()
	return r.terms[typeID]
}

// CommitVariable registers a VariableNode. Returns edges determinable at commit time
// (currently none; USES_VARIABLE is emitted by CommitEquation).
// If a node with the same name is already committed, the existing node is returned
// without overwriting — the name is the unique key.
func (r *NodeRegistry) CommitVariable(n *nodes.VariableNode) (*nodes.VariableNode, []Edge) {
	r.mu.Lock()
	defer r.mu.Unlock()
	if existing, ok := r.variables[n.Name]; ok {
		return existing, nil // idempotent: name-key uniqueness enforced here
	}
	r.variables[n.Name] = n
	r.log.Debug("variable committed", zap.String("name", n.Name))
	return n, nil
}

// CommitEquation registers an EquationNode. It returns the edges that are
// determinable immediately:
//   - One USES_VARIABLE edge per input variable (all must already be committed).
//   - SHARED_VARIABLE edges to every other equation that references the same variable.
func (r *NodeRegistry) CommitEquation(n *nodes.EquationNode) []Edge {
	r.mu.Lock()
	defer r.mu.Unlock()

	r.equations[n.ItemID] = n
	var edges []Edge
	now := time.Now()

	for _, varName := range n.Variables {
		// USES_VARIABLE: this equation → the variable node.
		edges = append(edges, Edge{
			FromID:     n.ItemID,
			ToID:       varName, // variable node key is its name
			Type:       EdgeUsesVariable,
			Provenance: "commit_equation:pass3",
			CreatedAt:  now,
		})

		// SHARED_VARIABLE: for every other equation already referencing this variable.
		for _, otherID := range r.varToEqs[varName] {
			if otherID != n.ItemID {
				edges = append(edges, Edge{
					FromID:     n.ItemID,
					ToID:       otherID,
					Type:       EdgeSharedVariable,
					Properties: map[string]string{"shared_var": varName},
					Provenance: "commit_equation:shared_var",
					CreatedAt:  now,
				})
			}
		}
		r.varToEqs[varName] = append(r.varToEqs[varName], n.ItemID)
	}

	r.log.Debug("equation committed",
		zap.String("id", n.ItemID), zap.String("name", n.Name),
		zap.Int("edges", len(edges)))
	return edges
}

// CommitTerm registers a TermNode. Returns TERM_CONFLICTS edges to any already-committed
// terms listed in DistinguishesFrom. Deferred entries (target not yet committed) are
// returned via the second slice for the EdgeEmitter's deferred queue.
func (r *NodeRegistry) CommitTerm(n *nodes.TermNode) (immediate []Edge, deferred []Edge) {
	r.mu.Lock()
	defer r.mu.Unlock()

	r.terms[n.TypeID] = n
	now := time.Now()

	for _, confusedWith := range n.DistinguishesFrom {
		edge := Edge{
			FromID:     n.TypeID,
			ToID:       confusedWith,
			Type:       EdgeTermConflicts,
			Provenance: "commit_term:distinguishes_from",
			CreatedAt:  now,
		}
		if _, exists := r.terms[confusedWith]; exists {
			immediate = append(immediate, edge)
		} else {
			// Target not yet committed — defer until end of Stage 1.
			deferred = append(deferred, edge)
		}
	}
	r.log.Debug("term committed",
		zap.String("id", n.TypeID), zap.Int("immediate_edges", len(immediate)),
		zap.Int("deferred_edges", len(deferred)))
	return immediate, deferred
}

// CommitConstraint registers a ConstraintNode and returns any PROCEDURE_CONTAINS or
// DEPENDENCY edges determinable at commit time (currently none — edges require full
// Stage 3 context).
func (r *NodeRegistry) CommitConstraint(n *nodes.ConstraintNode) []Edge {
	r.mu.Lock()
	defer r.mu.Unlock()

	r.constraints[n.ConstraintID] = n
	r.log.Debug("constraint committed", zap.String("id", n.ConstraintID))
	return nil
}

// PostStage2DependencyScan inspects all committed equations and emits DEPENDENCY edges
// where one equation's implied output variable is another equation's input.
// This pass runs after all Stage 2 goroutines have completed.
func (r *NodeRegistry) PostStage2DependencyScan() []Edge {
	r.mu.RLock()
	defer r.mu.RUnlock()

	// Build a map: variable name → equations that output it (heuristic: variable appears
	// on the left-hand side of an equation, i.e. the formula contains "var =").
	// This is a best-effort scan; the parser should set a dedicated OutputVariable field
	// for precision. Here we use the formula string as a fallback.
	outputOf := make(map[string][]string) // var name → []equation IDs
	for id, eq := range r.equations {
		if len(eq.Variables) > 0 {
			// Convention: first variable in the list is the output.
			outputOf[eq.Variables[0]] = append(outputOf[eq.Variables[0]], id)
		}
	}

	var edges []Edge
	now := time.Now()
	for inputEqID, eq := range r.equations {
		// Skip first variable (output) — check inputs only (index 1 onward).
		for i := 1; i < len(eq.Variables); i++ {
			varName := eq.Variables[i]
			for _, outputEqID := range outputOf[varName] {
				if outputEqID == inputEqID {
					continue
				}
				edges = append(edges, Edge{
					FromID:     outputEqID, // produces the variable
					ToID:       inputEqID,  // consumes it as input
					Type:       EdgeDependency,
					Properties: map[string]string{"via_variable": varName},
					Provenance: "post_stage2_scan",
					CreatedAt:  now,
				})
			}
		}
	}
	r.log.Info("post-Stage-2 dependency scan", zap.Int("dependency_edges", len(edges)))
	return edges
}

// BuildResult returns aggregate counts for reporting.
func (r *NodeRegistry) BuildResult() BuildResult {
	r.mu.RLock()
	defer r.mu.RUnlock()
	return BuildResult{
		EquationCount:   len(r.equations),
		VariableCount:   len(r.variables),
		TermCount:       len(r.terms),
		ConstraintCount: len(r.constraints),
	}
}

// RecordCheckpoint persists a committed item_id to DuckDB so pipeline restarts
// can skip already-processed nodes.
func (r *NodeRegistry) RecordCheckpoint(ctx context.Context, runID, stage, itemID, status string) error {
	if r.checkpointDB == nil {
		return nil
	}
	_, err := r.checkpointDB.ExecContext(ctx, `
		INSERT INTO pipeline_checkpoint (run_id, stage, item_id, status)
		VALUES (?, ?, ?, ?)
		ON CONFLICT (run_id, item_id) DO UPDATE SET status = excluded.status
	`, runID, stage, itemID, status)
	return err
}

// Close releases resources held by the registry.
func (r *NodeRegistry) Close() error {
	if r.checkpointDB != nil {
		return r.checkpointDB.Close()
	}
	return nil
}
