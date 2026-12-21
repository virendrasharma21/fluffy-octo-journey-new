package enrichment

import (
	"context"
	"fmt"
	"strings"

	"go.uber.org/zap"
)

// GroundingResult extends GroundedResult with provenance for a specific variable.
type GroundingResult struct {
	GroundedResult
	VariableName string `json:"variable_name"`
	// SourcePass identifies the pipeline pass that produced this result.
	SourcePass string `json:"source_pass"` // "notebooklm:pass3" | "perplexity:pass3" | "quarantine"
}

// Grounder implements Pass 3: get_or_ground.
// For each variable name it attempts, in order:
//  1. NotebookLM Finance KB (highest trust, cached)
//  2. Perplexity web search (web-cited fallback)
//  3. XBRL HTTP lookup (regulatory element IDs)
//  4. Quarantine — sets ReviewNeedsGrounding on the node
type Grounder struct {
	nlm      *NotebookLMClient
	plx      *PerplexityClient
	rewriter *QueryRewriter
	log      *zap.Logger
}

// NewGrounder constructs a Grounder with all three sources wired.
func NewGrounder(nlm *NotebookLMClient, plx *PerplexityClient, rw *QueryRewriter, log *zap.Logger) *Grounder {
	return &Grounder{nlm: nlm, plx: plx, rewriter: rw, log: log}
}

// Ground retrieves a definition for varName in domain, trying sources in priority order.
// catalogRowContext is prepended to NotebookLM queries when non-empty (e.g. full CSV row).
// It never returns an error for "not found" — instead it marks the result as quarantined.
func (g *Grounder) Ground(ctx context.Context, varName, domain, catalogRowContext string) GroundingResult {
	// Pass 3a: Q2E expand the variable name.
	rewrites, err := g.rewriter.Q2E(ctx, varName, domain)
	if err != nil {
		g.log.Warn("q2e failed, using raw name", zap.String("var", varName), zap.Error(err))
		rewrites = RewriteResult{Original: varName, Rewrites: []string{varName}}
	}

	// Pass 3b: NotebookLM with all synonym expansions.
	if g.nlm != nil {
		for _, synonym := range rewrites.Rewrites {
			query := fmt.Sprintf("Define '%s' as used in %s finance. Include the formal definition, "+
				"typical units, and any XBRL taxonomy identifier.", synonym, domain)
			query = AnchorNotebookLMQuery(catalogRowContext, query)
			result, err := g.nlm.Query(ctx, query)
			if err != nil {
				g.log.Warn("notebooklm query failed", zap.String("var", synonym), zap.Error(err))
				continue
			}
			if result.Text != "" {
				return GroundingResult{
					GroundedResult: result,
					VariableName:   varName,
					SourcePass:     "notebooklm:pass3",
				}
			}
		}
	}

	// Pass 3c: Perplexity fallback.
	if g.plx != nil {
		q := fmt.Sprintf("Financial definition of '%s' in %s. "+
			"Cite authoritative sources such as FASB, IFRS, SEC EDGAR, or financial textbooks.",
			strings.ReplaceAll(varName, "_", " "), domain)
		q = AnchorNotebookLMQuery(catalogRowContext, q)
		result, err := g.plx.Search(ctx, q)
		if err != nil {
			g.log.Warn("perplexity search failed", zap.String("var", varName), zap.Error(err))
		} else if result.Text != "" {
			return GroundingResult{
				GroundedResult: result,
				VariableName:   varName,
				SourcePass:     "perplexity:pass3",
			}
		}
	}

	// Quarantine — no trusted source returned a result.
	g.log.Info("variable quarantined — no trusted definition found",
		zap.String("var", varName), zap.String("domain", domain))
	return GroundingResult{
		GroundedResult: GroundedResult{Source: "quarantine"},
		VariableName:   varName,
		SourcePass:     "quarantine",
	}
}

// AnchorNotebookLMQuery prepends catalog/source row text so NotebookLM (and web fallback)
// retrieval is scoped to the same ingest row as the equation.
func AnchorNotebookLMQuery(rowBlock, question string) string {
	rowBlock = strings.TrimSpace(rowBlock)
	question = strings.TrimSpace(question)
	if rowBlock == "" {
		return question
	}
	return fmt.Sprintf(
		"Context — catalog/source row being ingested (treat as the primary subject; answer in light of this row):\n---\n%s\n---\n\n%s",
		rowBlock,
		question,
	)
}
