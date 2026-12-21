package ingestion

import (
	"context"
	"fmt"
	"strings"
	"sync"
	"time"

	"github.com/google/uuid"
	"github.com/sourcegraph/conc/pool"
	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/enrichment"
	"tracer-iii/orchestrator/tracer_kb/internal/graph"
	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
	"tracer-iii/orchestrator/tracer_kb/internal/rubric"
)

// Config holds pipeline-wide settings.
type Config struct {
	// PoolSize is the maximum number of concurrent goroutines in Stage 2.
	// Set to runtime.NumCPU() * 2 as a starting point, then tune for API concurrency.
	PoolSize int
	// RunID is a stable identifier for this pipeline run, used for DuckDB checkpoints.
	RunID string
	// NotebookLMConfig is the path to notebooklm-config.json.
	NotebookLMConfig string
	// Neo4jURI is the bolt URI for Neo4j (e.g. "bolt://localhost:7687").
	Neo4jURI string
	// Neo4jUser and Neo4jPassword are the Neo4j credentials.
	Neo4jUser     string
	Neo4jPassword string
	// CheckpointDBPath is the path to the DuckDB checkpoint database.
	CheckpointDBPath string
	// CacheDBPath is the path to the DuckDB grounding result cache.
	CacheDBPath string
}

// Pipeline is the top-level orchestrator for all three ingestion stages.
type Pipeline struct {
	cfg          Config
	scavenger    *Scavenger
	parser       *Parser
	deduplicator *Deduplicator
	varRegistry  *VariableRegistry
	emitter      *graph.EdgeEmitter
	semantic     *enrichment.SemanticEnricher
	gapFiller    *enrichment.GapFiller
	rubricGen    *rubric.Generator
	log          *zap.Logger

	// dedupMu serialises canonical hash map access in Deduplicator.
	dedupMu sync.Mutex
}

// NewPipeline wires all components together.
func NewPipeline(
	cfg Config,
	scavenger *Scavenger,
	parser *Parser,
	deduplicator *Deduplicator,
	varRegistry *VariableRegistry,
	emitter *graph.EdgeEmitter,
	semantic *enrichment.SemanticEnricher,
	gapFiller *enrichment.GapFiller,
	rubricGen *rubric.Generator,
	log *zap.Logger,
) *Pipeline {
	return &Pipeline{
		cfg:          cfg,
		scavenger:    scavenger,
		parser:       parser,
		deduplicator: deduplicator,
		varRegistry:  varRegistry,
		emitter:      emitter,
		semantic:     semantic,
		gapFiller:    gapFiller,
		rubricGen:    rubricGen,
		log:          log,
	}
}

// Run executes all three stages in order and returns aggregate counts.
//
//   Stage 1: TermNodes  (serial — small set, taxonomy lookups)
//   Stage 2: EquationNodes + lazy VariableNodes  (concurrent goroutine pool)
//   Stage 3: ConstraintNodes  (serial — presupposes Stage 1 + 2 output)
func (p *Pipeline) Run(ctx context.Context, sources []RawSource, termSources []TermSource, constraintSources []ConstraintSource) (*graph.BuildResult, error) {
	// --- Stage 1: TermNodes ---
	p.log.Info("pipeline stage 1: term nodes")
	if err := p.buildTermNodes(ctx, termSources); err != nil {
		return nil, fmt.Errorf("stage1: %w", err)
	}
	if err := p.emitter.FlushDeferred(); err != nil {
		return nil, fmt.Errorf("stage1 flush deferred: %w", err)
	}

	// --- Stage 2: EquationNodes (concurrent) ---
	p.log.Info("pipeline stage 2: equation nodes")
	frags, err := p.scavenger.Scavenge(ctx, sources)
	if err != nil {
		return nil, fmt.Errorf("stage2 scavenge: %w", err)
	}

	return p.runStage2And3(ctx, frags, constraintSources)
}

// RunWithFragments runs stages 1–3 using pre-built fragments (e.g. from LoadFinanceEquationsCSV)
// instead of HTTP scavenging.
func (p *Pipeline) RunWithFragments(ctx context.Context, frags []RawFragment, termSources []TermSource, constraintSources []ConstraintSource) (*graph.BuildResult, error) {
	p.log.Info("pipeline stage 1: term nodes")
	if err := p.buildTermNodes(ctx, termSources); err != nil {
		return nil, fmt.Errorf("stage1: %w", err)
	}
	if err := p.emitter.FlushDeferred(); err != nil {
		return nil, fmt.Errorf("stage1 flush deferred: %w", err)
	}

	p.log.Info("pipeline stage 2: equation nodes", zap.Int("fragments", len(frags)))
	return p.runStage2And3(ctx, frags, constraintSources)
}

func (p *Pipeline) runStage2And3(ctx context.Context, frags []RawFragment, constraintSources []ConstraintSource) (*graph.BuildResult, error) {
	wp := pool.New().WithMaxGoroutines(p.cfg.PoolSize).WithErrors()
	for _, frag := range frags {
		frag := frag // capture loop variable
		wp.Go(func() error {
			return p.processFragment(ctx, frag)
		})
	}
	if err := wp.Wait(); err != nil {
		// Non-fatal aggregate error — log and continue.
		p.log.Error("stage 2 errors", zap.Error(err))
	}

	if err := p.emitter.RunPostStage2Scan(); err != nil {
		return nil, fmt.Errorf("stage2 post-scan: %w", err)
	}

	// --- Stage 3: ConstraintNodes ---
	p.log.Info("pipeline stage 3: constraint nodes")
	if err := p.buildConstraintNodes(ctx, constraintSources); err != nil {
		return nil, fmt.Errorf("stage3: %w", err)
	}
	if err := p.emitter.FlushDeferred(); err != nil {
		return nil, fmt.Errorf("stage3 flush deferred: %w", err)
	}

	result := p.emitter.Registry().BuildResult()
	p.log.Info("pipeline complete",
		zap.Int("equations", result.EquationCount),
		zap.Int("variables", result.VariableCount),
		zap.Int("terms", result.TermCount),
		zap.Int("constraints", result.ConstraintCount))
	return &result, nil
}

// processFragment runs all equation passes (2–6) for one raw fragment.
// This is the per-goroutine work unit in Stage 2.
func (p *Pipeline) processFragment(ctx context.Context, frag RawFragment) error {
	var eq *nodes.EquationNode
	if frag.PreParsed != nil {
		eq = equationFromPreParsed(frag)
	} else {
		var err error
		eq, err = p.parser.Parse(ctx, frag)
		if err != nil {
			return fmt.Errorf("pass2 %s: %w", frag.URI, err)
		}
	}
	if eq == nil {
		return nil
	}

	// Pass 3: ground each variable lazily.
	for _, varName := range eq.Variables {
		vn, err := p.varRegistry.GetOrGround(ctx, varName, eq.Domain, eq.NotebookLMRowContext)
		if err != nil {
			p.log.Warn("variable grounding failed",
				zap.String("var", varName), zap.Error(err))
			continue
		}
		if eq.VariableDefinitions == nil {
			eq.VariableDefinitions = make(map[string]string)
		}
		eq.VariableDefinitions[varName] = vn.Definition
		eq.Inputs = append(eq.Inputs, nodes.TypedParam{
			Name:        varName,
			Description: vn.Definition,
		})
	}

	// Pass 4: SymPy deduplication + MultiLangBundle rendering.
	canonicalID, err := p.deduplicator.DeduplicateWithLock(ctx, eq,
		func() { p.dedupMu.Lock() },
		func() { p.dedupMu.Unlock() },
	)
	if err != nil {
		p.log.Warn("deduplication error", zap.String("formula", eq.Formula), zap.Error(err))
	}
	if canonicalID != "" {
		// Isomorphic trap — still commit for adversarial scenario generation.
		p.log.Debug("isomorphic trap committed", zap.String("id", eq.ItemID))
	}

	// Pass 5: NotebookLM batch retrieval → Claude semantic synthesis.
	fields, err := p.semantic.Enrich(ctx, eq)
	if err != nil {
		p.log.Warn("semantic enrichment failed",
			zap.String("equation", eq.Name), zap.Error(err))
	} else {
		applySemanticFields(eq, fields)
	}

	// Pass 6: Claude gap-fill for any remaining empty narrative fields.
	if _, err := p.gapFiller.FillEquationGaps(ctx, eq); err != nil {
		p.log.Warn("gap-fill failed", zap.String("equation", eq.Name), zap.Error(err))
	}

	// Quality gate: quarantine if not ready for commit.
	if !eq.IsReadyForCommit() {
		p.log.Info("equation quarantined — quality gate failed",
			zap.String("id", eq.ItemID), zap.String("formula", eq.Formula))
		eq.ReviewStatus = nodes.ReviewNeedsGrounding
		// Still commit so we can track it; it won't be used for RLVR ground truth.
	}

	// Rubric generation.
	eq.RubricQuestions = p.rubricGen.Generate(eq)

	// Commit to graph via EdgeEmitter.
	if err := p.emitter.CommitEquation(eq); err != nil {
		return fmt.Errorf("commit equation %s: %w", eq.ItemID, err)
	}
	return nil
}

// applySemanticFields copies the enriched semantic fields onto the equation node.
func applySemanticFields(eq *nodes.EquationNode, fields enrichment.SemanticFields) {
	if fields.FormalDefinition != "" {
		eq.FormalDefinition = fields.FormalDefinition
	}
	if fields.UseCase != "" {
		eq.UseCase = fields.UseCase
	}
	if len(fields.SimilarTermsDistinction) > 0 {
		eq.SimilarTermsDistinction = fields.SimilarTermsDistinction
	}
	if len(fields.ExceptionCases) > 0 {
		eq.ExceptionCases = fields.ExceptionCases
	}
	if len(fields.CommonErrors) > 0 {
		eq.CommonErrors = fields.CommonErrors
	}
	if fields.Domain != "" {
		eq.Domain = fields.Domain
	}
	if fields.SubDomain != "" {
		eq.SubDomain = fields.SubDomain
	}
}

// equationFromPreParsed converts a PreParsed fragment to an EquationNode, skipping Pass 2 entirely.
func equationFromPreParsed(frag RawFragment) *nodes.EquationNode {
	pp := frag.PreParsed
	if pp.Formula == "" && pp.Name == "" {
		return nil
	}
	eq := &nodes.EquationNode{
		ItemID:               uuid.New().String(),
		Formula:              pp.Formula,
		Name:                 pp.Name,
		Variables:            pp.Variables,
		Domain:               pp.Domain,
		SubDomain:            pp.SubDomain,
		ParentFragmentURI:    frag.URI,
		NotebookLMRowContext: frag.NotebookLMRowContext,
		ReviewStatus:         nodes.ReviewDraft,
		Metadata: nodes.Metadata{
			SchemaVersion: 1,
			CreatedAt:     time.Now(),
		},
	}
	if len(pp.VarDescs) > 0 {
		eq.VariableDefinitions = make(map[string]string, len(pp.VarDescs))
		for k, v := range pp.VarDescs {
			eq.VariableDefinitions[k] = v
		}
		for _, varName := range pp.Variables {
			if desc, ok := pp.VarDescs[varName]; ok {
				eq.Inputs = append(eq.Inputs, nodes.TypedParam{
					Name:        varName,
					Description: desc,
				})
			}
		}
	}
	// Seed FormalDefinition from the structured Python docstring so the quality gate
	// doesn't quarantine the node before enrichment has a chance to replace it.
	if frag.Text != "" {
		lines := strings.SplitN(frag.Text, "\n", 20)
		for _, l := range lines {
			if strings.HasPrefix(l, "Description: ") {
				eq.FormalDefinition = strings.TrimPrefix(l, "Description: ")
				break
			}
		}
	}
	return eq
}

// TermSource is a source of TermNode definitions (e.g. XBRL taxonomy, FASB ASC).
type TermSource struct {
	// TypeID is the unique term identifier.
	TypeID string
	// DisplayName is the human-readable label.
	DisplayName string
	// Domain is the financial domain.
	Domain string
	// DistinguishesFrom lists TypeIDs of confusable terms.
	DistinguishesFrom []string
	// SourceURI is the authoritative source URL.
	SourceURI string
}

// buildTermNodes populates Stage 1 TermNodes from pre-loaded term sources.
func (p *Pipeline) buildTermNodes(ctx context.Context, sources []TermSource) error {
	for _, src := range sources {
		term := &nodes.TermNode{
			TypeID:            src.TypeID,
			DisplayName:       src.DisplayName,
			Domain:            src.Domain,
			DistinguishesFrom: src.DistinguishesFrom,
			ReviewStatus:      nodes.ReviewDraft,
		}
		if err := p.emitter.CommitTerm(term); err != nil {
			p.log.Warn("term commit failed",
				zap.String("type_id", src.TypeID), zap.Error(err))
		}
	}
	return nil
}

// ConstraintSource is one KB procedure or block item to build a ConstraintNode from.
type ConstraintSource struct {
	ConstraintID  string
	SourceType    nodes.ConstraintSource
	Description   string
	Verification  string
	Derivation    string
	KBItemID      string
	KBProcedureID string
	KBStepID      string
}

// buildConstraintNodes populates Stage 3 ConstraintNodes.
func (p *Pipeline) buildConstraintNodes(ctx context.Context, sources []ConstraintSource) error {
	for _, src := range sources {
		cn := nodes.NewConstraintNode(
			src.ConstraintID, src.SourceType,
			src.Description, src.Verification, src.Derivation,
		)
		cn.KBItemID = src.KBItemID
		cn.KBProcedureID = src.KBProcedureID
		cn.KBStepID = src.KBStepID
		if err := p.emitter.CommitConstraint(cn); err != nil {
			p.log.Warn("constraint commit failed",
				zap.String("id", src.ConstraintID), zap.Error(err))
		}
	}
	return nil
}
