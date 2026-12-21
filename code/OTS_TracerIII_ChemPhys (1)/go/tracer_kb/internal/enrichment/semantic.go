package enrichment

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// SemanticFields is the typed output of Pass 5 semantic enrichment.
// Claude Sonnet 4.6 composes these from retrieved NotebookLM context passages.
// Fields marked with a source are grounded; empty fields go to gap-fill or quarantine.
type SemanticFields struct {
	FormalDefinition        string                           `json:"formal_definition"`
	UseCase                 string                           `json:"use_case"`
	SimilarTermsDistinction []nodes.SimilarTermDistinction   `json:"similar_terms_distinction"`
	ExceptionCases          []nodes.ExceptionCase            `json:"exception_cases"`
	CommonErrors            []nodes.CommonError              `json:"common_errors"`
	Domain                  string                           `json:"domain"`
	SubDomain               string                           `json:"sub_domain"`
	// SourceSlots records which batch slot populated each field.
	SourceSlots map[string]int `json:"source_slots,omitempty"`
}

// SemanticEnricher implements Pass 5: batch NotebookLM retrieval → Claude synthesis.
// Claude Sonnet 4.6 receives retrieved passages as [CONTEXT_n] blocks.
// It must compose output only from those contexts — not from parametric memory.
type SemanticEnricher struct {
	nlm      *NotebookLMClient
	plx      *PerplexityClient
	rewriter *QueryRewriter
	router   *ModelRouter
	log      *zap.Logger
}

// NewSemanticEnricher constructs a SemanticEnricher.
func NewSemanticEnricher(
	nlm *NotebookLMClient,
	plx *PerplexityClient,
	rw *QueryRewriter,
	router *ModelRouter,
	log *zap.Logger,
) *SemanticEnricher {
	return &SemanticEnricher{nlm: nlm, plx: plx, rewriter: rw, router: router, log: log}
}

// Enrich runs Pass 5 for one equation: builds batch NotebookLM queries,
// retrieves context passages, then synthesises typed semantic fields via Claude.
func (s *SemanticEnricher) Enrich(ctx context.Context, eq *nodes.EquationNode) (SemanticFields, error) {
	queries, slotDesc := s.buildBatchQueries(ctx, eq)

	batchResults := make([]GroundedResult, len(queries))
	if s.nlm != nil {
		var err error
		batchResults, err = s.nlm.BatchQuery(ctx, queries)
		if err != nil {
			return SemanticFields{}, fmt.Errorf("semantic enrich %q: notebooklm batch: %w", eq.Name, err)
		}
	} else {
		for i, q := range queries {
			if s.plx != nil {
				if r, e := s.plx.Search(ctx, q); e == nil {
					batchResults[i] = r
				}
			}
		}
	}

	// For empty slots, fall back to Perplexity.
	for i, r := range batchResults {
		if r.Text == "" && s.plx != nil {
			fallback, fErr := s.plx.Search(ctx, queries[i])
			if fErr == nil && fallback.Text != "" {
				batchResults[i] = fallback
			}
		}
	}

	// Build the [CONTEXT_n] prompt for Claude.
	fields, err := s.synthesise(ctx, eq, batchResults, slotDesc)
	if err != nil {
		return SemanticFields{}, fmt.Errorf("semantic enrich %q: synthesis: %w", eq.Name, err)
	}
	s.log.Info("semantic enrichment complete",
		zap.String("equation", eq.Name),
		zap.Bool("formal_def_filled", fields.FormalDefinition != ""))
	return fields, nil
}

// buildBatchQueries constructs one query per semantic field for the BatchQuery call.
// Returns the query slice and a parallel slice describing what each slot covers.
func (s *SemanticEnricher) buildBatchQueries(ctx context.Context, eq *nodes.EquationNode) ([]string, []string) {
	var queries, descs []string

	// Slot 0: formal definition (Q2D)
	if rw, err := s.rewriter.Q2D(ctx, eq.Name, eq.Domain); err == nil {
		queries = append(queries, rw.ExpandedQuery())
	} else {
		queries = append(queries, fmt.Sprintf("Define %s as a formal financial formula in %s", eq.Name, eq.Domain))
	}
	descs = append(descs, "formal_definition")

	// Slot 1: use case (CoT)
	if rw, err := s.rewriter.CoT(ctx, fmt.Sprintf("What scenarios require applying %s?", eq.Name), eq.Domain); err == nil {
		queries = append(queries, rw.ExpandedQuery())
	} else {
		queries = append(queries, fmt.Sprintf("What scenarios require applying %s?", eq.Name))
	}
	descs = append(descs, "use_case")

	// Slots 2..N: similar term distinctions (CoT per confusion pair)
	for i, term := range eq.SimilarTermsDistinction {
		q := fmt.Sprintf("How does %s differ from %s in %s finance?",
			term.ThisTerm, term.ConfusedWith, eq.Domain)
		if rw, err := s.rewriter.CoT(ctx, q, eq.Domain); err == nil {
			queries = append(queries, rw.ExpandedQuery())
		} else {
			queries = append(queries, q)
		}
		descs = append(descs, fmt.Sprintf("similar_terms[%d]", i))
	}

	// Slot N+1: exception cases (CoT)
	excQ := fmt.Sprintf("When does %s break down or become invalid in %s?", eq.Name, eq.Domain)
	if rw, err := s.rewriter.CoT(ctx, excQ, eq.Domain); err == nil {
		queries = append(queries, rw.ExpandedQuery())
	} else {
		queries = append(queries, excQ)
	}
	descs = append(descs, "exception_cases")

	// Slot N+2: common errors (Q2E + CoT)
	errQ := fmt.Sprintf("Common errors and mistakes when applying %s in %s", eq.Name, eq.Domain)
	queries = append(queries, errQ)
	descs = append(descs, "common_errors")

	for i := range queries {
		queries[i] = AnchorNotebookLMQuery(eq.NotebookLMRowContext, queries[i])
	}
	return queries, descs
}

// synthesise calls Claude Sonnet 4.6 to produce typed semantic fields from retrieved passages.
// Claude receives the batch results as numbered [CONTEXT_n] blocks and must compose output
// only from those blocks — never from parametric memory.
func (s *SemanticEnricher) synthesise(
	ctx context.Context,
	eq *nodes.EquationNode,
	results []GroundedResult,
	slotDesc []string,
) (SemanticFields, error) {
	var ctxBlocks strings.Builder
	for i, r := range results {
		if r.Text == "" {
			fmt.Fprintf(&ctxBlocks, "[CONTEXT_%d] (empty — no source returned a result)\n\n", i)
		} else {
			fmt.Fprintf(&ctxBlocks, "[CONTEXT_%d] (source: %s)\n%s\n\n", i, r.Source, r.Text)
		}
	}

	systemPrompt := `You are a precise financial knowledge extractor. You receive retrieved passages 
from an authoritative financial knowledge base and must extract structured data from them.

CRITICAL RULES:
1. Only use information present in the [CONTEXT_n] blocks below. Do not generate from memory.
2. If a [CONTEXT_n] block is empty or insufficient, leave the corresponding field empty — do not invent.
3. Do not invent source_url, formula strings, or numeric values.
4. Every CommonError must have all five fields: description, what_goes_wrong, wrong_value_description, detection_strategy, test_input_strategy.
5. Return valid JSON only.`

	rowBlock := strings.TrimSpace(eq.NotebookLMRowContext)
	rowSection := ""
	if rowBlock != "" {
		rowSection = fmt.Sprintf("Catalog/source row (same as NotebookLM query anchor):\n---\n%s\n---\n\n", rowBlock)
	}

	userPrompt := fmt.Sprintf(`Formula: %s
Name: %s
Domain: %s

%sSlot mapping:
%s

Retrieved contexts:
%s

Extract and return a JSON object with this exact structure:
{
  "formal_definition": "...",
  "use_case": "...",
  "similar_terms_distinction": [{"this_term":"...","confused_with":"...","distinction":"..."}],
  "exception_cases": [{"condition":"...","why_invalid":"..."}],
  "common_errors": [{"description":"...","what_goes_wrong":"...","wrong_value_description":"...","detection_strategy":"...","test_input_strategy":"..."}],
  "domain": "...",
  "sub_domain": "..."
}`,
		eq.Formula, eq.Name, eq.Domain,
		rowSection,
		formatSlotMap(slotDesc),
		ctxBlocks.String(),
	)

	var fields SemanticFields
	if err := s.router.CompleteJSON(ctx, TaskSynthesis, []LLMMessage{
		{Role: "system", Content: systemPrompt},
		{Role: "user", Content: userPrompt},
	}, &fields); err != nil {
		return SemanticFields{}, fmt.Errorf("synthesis: %w", err)
	}

	// Validate CommonErrors — reject incomplete entries.
	valid := fields.CommonErrors[:0]
	for _, ce := range fields.CommonErrors {
		if ce.IsComplete() {
			valid = append(valid, ce)
		}
	}
	fields.CommonErrors = valid

	return fields, nil
}

func formatSlotMap(descs []string) string {
	var b strings.Builder
	for i, d := range descs {
		fmt.Fprintf(&b, "  [CONTEXT_%d] → %s\n", i, d)
	}
	return b.String()
}

// Ensure json is used.
var _ = json.Marshal
