package enrichment

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// gapFillResponse is the typed output of Pass 6.
type gapFillResponse struct {
	// FilledFields maps field name → filled text.
	FilledFields map[string]string `json:"filled_fields"`
	// Confidence maps field name → 0.0–1.0 model self-assessment score.
	// Fields below 0.7 are quarantined instead of stored.
	Confidence map[string]float64 `json:"confidence"`
}

// GapFiller implements Pass 6: Claude Sonnet 4.6 fills empty narrative fields
// after all grounded sources (NotebookLM, Perplexity, XBRL) have been exhausted.
//
// Hard invariants:
//   - Only narrative/semantic prose fields may be filled.
//   - Formula, source_url, variables, numeric values, is_adversarial_trap,
//     and verification type must never be filled by this pass.
//   - All filled fields receive ReviewStatus = ReviewLLMGenerated.
//   - Fields with confidence < minConfidence are left empty and quarantined.
type GapFiller struct {
	router        *ModelRouter
	minConfidence float64
	log           *zap.Logger
}

// allowedGapFillFields is the set of field names this pass may write.
// Any field not in this set is silently skipped.
var allowedGapFillFields = map[string]bool{
	"formal_definition": true,
	"use_case":          true,
}

const minConfidenceDefault = 0.7

// NewGapFiller constructs a GapFiller.
// minConfidence is the threshold below which a filled field is quarantined;
// pass 0 to use the default (0.7).
func NewGapFiller(router *ModelRouter, minConfidence float64, log *zap.Logger) *GapFiller {
	if minConfidence <= 0 {
		minConfidence = minConfidenceDefault
	}
	return &GapFiller{router: router, minConfidence: minConfidence, log: log}
}

// FillEquationGaps examines eq for empty narrative fields and attempts to fill
// them. It returns the list of field names that were successfully filled and
// sets ReviewStatus=ReviewLLMGenerated on the node.
//
// If all allowed fields are already populated, it returns immediately without
// making an API call.
func (f *GapFiller) FillEquationGaps(ctx context.Context, eq *nodes.EquationNode) ([]string, error) {
	emptyFields := f.emptyNarrativeFields(eq)
	if len(emptyFields) == 0 {
		return nil, nil
	}

	resp, err := f.callGapFill(ctx, eq, emptyFields)
	if err != nil {
		return nil, fmt.Errorf("gap_fill %q: %w", eq.Name, err)
	}

	filled := make([]string, 0, len(resp.FilledFields))
	for field, text := range resp.FilledFields {
		if !allowedGapFillFields[field] {
			f.log.Warn("gap_fill attempted forbidden field — skipping",
				zap.String("field", field), zap.String("equation", eq.Name))
			continue
		}
		conf := resp.Confidence[field]
		if conf < f.minConfidence {
			f.log.Info("gap_fill confidence below threshold — quarantining field",
				zap.String("field", field), zap.Float64("confidence", conf),
				zap.Float64("threshold", f.minConfidence))
			continue
		}
		// Apply the fill.
		f.applyField(eq, field, strings.TrimSpace(text))
		if eq.Metadata.FieldProvenance == nil {
			eq.Metadata.FieldProvenance = make(nodes.FieldProvenance)
		}
		eq.Metadata.FieldProvenance[field] = fmt.Sprintf("gap_fill:pass6:conf%.2f", conf)
		filled = append(filled, field)
	}

	if len(filled) > 0 {
		eq.ReviewStatus = nodes.ReviewLLMGenerated
		f.log.Info("gap_fill applied",
			zap.String("equation", eq.Name), zap.Strings("fields", filled))
	}
	return filled, nil
}

// emptyNarrativeFields returns the subset of allowed gap-fill fields that are
// currently empty on the equation.
func (f *GapFiller) emptyNarrativeFields(eq *nodes.EquationNode) []string {
	var empty []string
	if eq.FormalDefinition == "" {
		empty = append(empty, "formal_definition")
	}
	if eq.UseCase == "" {
		empty = append(empty, "use_case")
	}
	return empty
}

// callGapFill constructs the Claude prompt and parses the response.
func (f *GapFiller) callGapFill(ctx context.Context, eq *nodes.EquationNode, emptyFields []string) (gapFillResponse, error) {
	// Summarise what is already grounded to give Claude context.
	groundedCtx := f.buildGroundedContext(eq)

	systemPrompt := `You are a financial knowledge assistant performing a gap-fill pass.
You will be given a partially-enriched financial formula node and a list of empty fields.

CRITICAL RULES:
1. Use the [GROUNDED_CONTEXT] provided as your primary source.
2. Do NOT invent source_url, formula strings, variable names, or numeric values.
3. Only fill the fields explicitly listed in EMPTY_FIELDS.
4. For each field, provide a confidence score 0.0–1.0 reflecting how certain you are.
5. If you cannot fill a field with high confidence, set its confidence below 0.7.
6. Return valid JSON only.`

	userPrompt := fmt.Sprintf(`Formula: %s
Name: %s  
Domain: %s

[GROUNDED_CONTEXT]
%s

EMPTY_FIELDS: %s

Return a JSON object:
{
  "filled_fields": { "field_name": "filled text", ... },
  "confidence": { "field_name": 0.95, ... }
}`,
		eq.Formula, eq.Name, eq.Domain,
		groundedCtx,
		strings.Join(emptyFields, ", "),
	)

	var resp gapFillResponse
	if err := f.router.CompleteJSON(ctx, TaskGapFill, []LLMMessage{
		{Role: "system", Content: systemPrompt},
		{Role: "user", Content: userPrompt},
	}, &resp); err != nil {
		return gapFillResponse{}, err
	}
	return resp, nil
}

// buildGroundedContext summarises all already-filled fields for Claude's context.
func (f *GapFiller) buildGroundedContext(eq *nodes.EquationNode) string {
	var b strings.Builder
	if eq.FormalDefinition != "" {
		fmt.Fprintf(&b, "Formal definition: %s\n", eq.FormalDefinition)
	}
	if eq.UseCase != "" {
		fmt.Fprintf(&b, "Use case: %s\n", eq.UseCase)
	}
	if len(eq.CommonErrors) > 0 {
		fmt.Fprintf(&b, "Common errors: %d documented\n", len(eq.CommonErrors))
	}
	if len(eq.SimilarTermsDistinction) > 0 {
		fmt.Fprintf(&b, "Similar terms: %d confusion pairs documented\n", len(eq.SimilarTermsDistinction))
	}
	if b.Len() == 0 {
		return "(no grounded context available)"
	}
	return b.String()
}

// applyField writes the filled text into the appropriate EquationNode field.
func (f *GapFiller) applyField(eq *nodes.EquationNode, field, text string) {
	switch field {
	case "formal_definition":
		eq.FormalDefinition = text
	case "use_case":
		eq.UseCase = text
	}
}

var _ = json.Marshal
