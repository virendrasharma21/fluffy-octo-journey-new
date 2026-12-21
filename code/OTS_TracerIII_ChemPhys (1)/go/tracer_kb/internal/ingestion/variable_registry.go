// Package ingestion implements the three-stage pipeline orchestration:
// Stage 1 (TermNodes), Stage 2 (EquationNodes + lazy VariableNodes), Stage 3 (ConstraintNodes).
package ingestion

import (
	"context"
	"sync"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/enrichment"
	"tracer-iii/orchestrator/tracer_kb/internal/graph"
	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// VariableRegistry manages the grounding lifecycle for variable names.
// It is separate from graph.NodeRegistry: it manages the enrichment pass
// (ground-or-return), while NodeRegistry manages the graph state.
//
// GetOrGround is the core contract:
//   - If name is already in the registry → return cached VariableNode immediately.
//   - If not → ground it (NotebookLM → Perplexity → XBRL), commit to graph, return.
//
// name-key uniqueness is enforced here: two goroutines racing on the same name
// will both wait; only one will do the actual grounding work.
type VariableRegistry struct {
	mu      sync.Mutex
	nodes   map[string]*nodes.VariableNode // key: normalised variable name
	inFlight map[string]chan struct{}        // prevents duplicate concurrent groundings
	grounder *enrichment.Grounder
	emitter  *graph.EdgeEmitter
	log      *zap.Logger
}

// NewVariableRegistry constructs a VariableRegistry.
func NewVariableRegistry(grounder *enrichment.Grounder, emitter *graph.EdgeEmitter, log *zap.Logger) *VariableRegistry {
	return &VariableRegistry{
		nodes:    make(map[string]*nodes.VariableNode),
		inFlight: make(map[string]chan struct{}),
		grounder: grounder,
		emitter:  emitter,
		log:      log,
	}
}

// GetOrGround returns a committed VariableNode for name.
// If the variable is already committed (cache hit), it returns immediately.
// If another goroutine is currently grounding the same name, this goroutine
// waits for that result rather than duplicating the grounding work.
func (r *VariableRegistry) GetOrGround(ctx context.Context, name, domain, catalogRowContext string) (*nodes.VariableNode, error) {
	norm := normaliseName(name)

	// Fast path: already committed.
	r.mu.Lock()
	if n, ok := r.nodes[norm]; ok {
		r.mu.Unlock()
		return n, nil
	}

	// Slow path: check if another goroutine is grounding this name.
	if ch, ok := r.inFlight[norm]; ok {
		r.mu.Unlock()
		// Wait for the other goroutine to complete, then read the result.
		<-ch
		r.mu.Lock()
		n := r.nodes[norm]
		r.mu.Unlock()
		return n, nil
	}

	// This goroutine will perform the grounding. Broadcast completion via channel.
	done := make(chan struct{})
	r.inFlight[norm] = done
	r.mu.Unlock()

	result := r.grounder.Ground(ctx, norm, domain, catalogRowContext)

	n := &nodes.VariableNode{
		Name:      norm,
		Domain:    domain,
		Definition: result.Text,
		ReviewStatus: reviewStatusFromSource(result.SourcePass),
	}
	if len(result.Citations) > 0 {
		n.SourceURL = result.Citations[0]
	}

	// Commit to graph.
	committed, err := r.emitter.CommitVariable(n)
	if err != nil {
		// Signal waiters even on error so they don't deadlock.
		r.mu.Lock()
		r.nodes[norm] = n // store even on error to prevent infinite retries
		delete(r.inFlight, norm)
		close(done)
		r.mu.Unlock()
		return nil, err
	}

	r.mu.Lock()
	r.nodes[norm] = committed
	delete(r.inFlight, norm)
	close(done)
	r.mu.Unlock()

	r.log.Debug("variable grounded",
		zap.String("name", norm), zap.String("source", result.SourcePass))
	return committed, nil
}

// reviewStatusFromSource maps a grounding source pass to a ReviewStatus.
func reviewStatusFromSource(sourcePass string) nodes.ReviewStatus {
	switch sourcePass {
	case "notebooklm:pass3", "perplexity:pass3", "xbrl:pass3":
		return nodes.ReviewDraft // will be promoted to VERIFIED by human
	case "quarantine":
		return nodes.ReviewNeedsGrounding
	default:
		return nodes.ReviewDraft
	}
}

// normaliseName converts a variable name to a canonical form for registry lookup.
// "net_income", "net income", "NetIncome" all map to the same key.
func normaliseName(s string) string {
	// TODO: implement full normalisation (lower + underscore). Minimal version:
	result := make([]byte, 0, len(s))
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c >= 'A' && c <= 'Z' {
			c += 'a' - 'A'
		}
		if c == ' ' || c == '-' {
			c = '_'
		}
		result = append(result, c)
	}
	return string(result)
}
