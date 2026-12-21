package ingestion

import (
	"context"
	"fmt"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
	"tracer-iii/orchestrator/tracer_kb/internal/rendering"
)

// Deduplicator implements Pass 4: SymPy isomorphism deduplication.
// It calls the Python SymPy gRPC rendering service to:
//  1. Parse the formula string into a SymPy expression.
//  2. Simplify and canonicalise the expression.
//  3. Hash the canonical form.
//
// If the hash matches an already-seen equation, the new node is flagged
// IsAdversarialTrap=true. These are structurally identical to a canonical node
// but use a different surface formula — useful as adversarial traps in RLVR scenarios.
type Deduplicator struct {
	sympyClient *rendering.SympyClient
	// canonicalHashes maps canonical hash → first committed equation item_id.
	canonicalHashes map[string]string
	log             *zap.Logger
}

// NewDeduplicator constructs a Deduplicator.
func NewDeduplicator(sympyClient *rendering.SympyClient, log *zap.Logger) *Deduplicator {
	return &Deduplicator{
		sympyClient:     sympyClient,
		canonicalHashes: make(map[string]string),
		log:             log,
	}
}

// Deduplicate checks whether the equation's formula is isomorphic to an already-seen one.
// If isomorphic, sets IsAdversarialTrap=true and returns the canonical equation's item_id.
// Also populates the MultiLangBundle on the equation node if rendering succeeds.
//
// Note: this method is called per-goroutine in Stage 2. The canonicalHashes map access
// must be protected. The caller (pipeline.go) is responsible for serialising calls
// or using a mutex — see pipeline.go.
func (d *Deduplicator) Deduplicate(ctx context.Context, eq *nodes.EquationNode) (canonicalID string, err error) {
	bundle, hash, err := d.sympyClient.RenderFormula(ctx, eq.Formula, eq.Domain)
	if err != nil {
		// Rendering failure is non-fatal: the node proceeds without a bundle.
		d.log.Warn("sympy rendering failed",
			zap.String("formula", eq.Formula), zap.Error(err))
		return "", nil
	}

	eq.Bundle = bundle

	if existing, ok := d.canonicalHashes[hash]; ok {
		eq.IsAdversarialTrap = true
		d.log.Info("adversarial trap detected",
			zap.String("formula", eq.Formula), zap.String("canonical_id", existing))
		return existing, nil
	}

	d.canonicalHashes[hash] = eq.ItemID
	return "", nil
}

// DeduplicateWithLock is a goroutine-safe wrapper that serialises access to
// the canonical hash map via the provided mutex function.
func (d *Deduplicator) DeduplicateWithLock(
	ctx context.Context,
	eq *nodes.EquationNode,
	lock func(),
	unlock func(),
) (canonicalID string, err error) {
	// Rendering can be concurrent; only hash lookup/insert needs serialisation.
	bundle, hash, err := d.sympyClient.RenderFormula(ctx, eq.Formula, eq.Domain)
	if err != nil {
		d.log.Warn("sympy rendering failed", zap.String("formula", eq.Formula), zap.Error(err))
		return "", nil
	}
	eq.Bundle = bundle

	lock()
	existing, ok := d.canonicalHashes[hash]
	if ok {
		unlock()
		eq.IsAdversarialTrap = true
		d.log.Info("adversarial trap detected",
			zap.String("formula", eq.Formula), zap.String("canonical_id", existing))
		return existing, nil
	}
	d.canonicalHashes[hash] = eq.ItemID
	unlock()
	return "", nil
}

// EnsureRendered ensures the equation has a MultiLangBundle if it was skipped
// during deduplication (e.g. because rendering failed transiently).
func (d *Deduplicator) EnsureRendered(ctx context.Context, eq *nodes.EquationNode) error {
	if eq.Bundle != nil {
		return nil
	}
	bundle, _, err := d.sympyClient.RenderFormula(ctx, eq.Formula, eq.Domain)
	if err != nil {
		return fmt.Errorf("deduplicator: ensure_rendered %q: %w", eq.Formula, err)
	}
	eq.Bundle = bundle
	return nil
}
