package ingestion

import (
	"context"
	"fmt"
	"strings"
	"time"

	"github.com/google/uuid"
	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/enrichment"
	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// DraftEquation is the output of Pass 2 (DeepSeek structural parsing).
// It contains formula + variable names extracted from a raw fragment.
type DraftEquation struct {
	// Formula is the extracted mathematical expression.
	Formula string `json:"formula"`
	// Name is the human-readable label.
	Name string `json:"name"`
	// Variables is the ordered list of symbol names; first is conventionally the output.
	Variables []string `json:"variables"`
	// Domain is the financial domain inferred from context.
	Domain string `json:"domain"`
	// SubDomain is the sub-domain (e.g. "Liquidity Ratios").
	SubDomain string `json:"sub_domain"`
}

// Parser implements Pass 2: DeepSeek structural parsing of raw fragments.
// It converts unstructured source text into a draft EquationNode.
type Parser struct {
	router *enrichment.ModelRouter
	log    *zap.Logger
}

// NewParser constructs a Parser.
func NewParser(router *enrichment.ModelRouter, log *zap.Logger) *Parser {
	return &Parser{router: router, log: log}
}

// Parse extracts a draft EquationNode from a raw fragment using DeepSeek.
// Returns nil without error if the fragment contains no usable formula.
func (p *Parser) Parse(ctx context.Context, frag RawFragment) (*nodes.EquationNode, error) {
	if strings.TrimSpace(frag.Text) == "" {
		return nil, nil
	}

	start := time.Now()
	prompt := fmt.Sprintf(
		`You are a financial formula extractor. Given this source text from %s, extract any mathematical formula it contains.

Source text:
<text>
%s
</text>

If a formula is present, return a JSON object:
{
  "formula": "canonical_variable = expression (e.g. DTI = D / I)",
  "name": "human-readable formula name",
  "variables": ["output_var", "input_var1", "input_var2"],
  "domain": "financial domain (e.g. 'Lending', 'Corporate Finance')",
  "sub_domain": "sub-domain (e.g. 'Liquidity Ratios')"
}

If no formula is present, return: {"formula": ""}

Rules:
- variables[0] must be the output/left-hand-side variable
- Use snake_case for variable names
- domain should be one of: Lending, Capital Markets, Wealth Management, Investment Banking, Corporate Finance, Risk Management, or Other
- Return ONLY valid JSON`,
		frag.URI, truncate(frag.Text, 2000),
	)

	var draft DraftEquation
	if err := p.router.CompleteJSON(ctx, enrichment.TaskPass2Parse,
		[]enrichment.LLMMessage{{Role: "user", Content: prompt}},
		&draft,
	); err != nil {
		return nil, fmt.Errorf("parser: deepseek parse: %w", err)
	}

	p.log.Debug("parser pass2",
		zap.String("formula", draft.Formula),
		zap.Duration("latency", time.Since(start)))

	if draft.Formula == "" || draft.Formula == "None" {
		return nil, nil // no formula in this fragment
	}

	rowCtx := strings.TrimSpace(frag.NotebookLMRowContext)
	if rowCtx == "" && strings.TrimSpace(frag.Text) != "" {
		// Non-CSV fragments: still anchor retrieval to the same excerpt the parser saw.
		rowCtx = "Source fragment (excerpt):\n" + truncate(frag.Text, 1500)
	}

	eq := &nodes.EquationNode{
		ItemID:               uuid.New().String(),
		Formula:              draft.Formula,
		Name:                 draft.Name,
		Variables:            draft.Variables,
		Domain:               resolveDomain(draft.Domain, frag.Domain),
		SubDomain:            draft.SubDomain,
		ParentFragmentURI:    frag.URI,
		NotebookLMRowContext: rowCtx,
		ReviewStatus:         nodes.ReviewDraft,
		Metadata: nodes.Metadata{
			SchemaVersion: 1,
			CreatedAt:     time.Now(),
		},
	}
	return eq, nil
}

// resolveDomain returns the more specific of two domain strings.
func resolveDomain(parsed, fromSource string) string {
	if parsed != "" && parsed != "Other" {
		return parsed
	}
	return fromSource
}

// truncate shortens text to maxLen characters for prompt construction.
func truncate(s string, maxLen int) string {
	if len(s) <= maxLen {
		return s
	}
	return s[:maxLen] + "... [truncated]"
}
