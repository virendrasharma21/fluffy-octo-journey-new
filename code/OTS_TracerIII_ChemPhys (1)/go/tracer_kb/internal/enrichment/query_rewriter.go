package enrichment

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"
	"time"

	"go.uber.org/zap"
)

// RewriteResult is the output of one query rewriting operation.
type RewriteResult struct {
	Strategy  string    `json:"strategy"`   // "q2e" | "q2d" | "cot"
	Original  string    `json:"original"`
	Rewrites  []string  `json:"rewrites"`  // Q2E: synonym list; Q2D/CoT: single rewritten query
	ModelUsed string    `json:"model_used"`
	LatencyMs int64     `json:"latency_ms"`
}

// QueryRewriter generates reformulated queries before every RAG call.
// Strategies:
//   - Q2E (Query2Expand): synonym expansion for variable grounding.
//     Uses MiniMax M2.5 (T1, $0.30/M) — cheap, high-volume.
//   - Q2D (Query2Doc): pseudo-document generation for semantic retrieval.
//     Uses Kimi K2 0905 (T2, $0.60/M) — better reasoning.
//   - CoT: chain-of-thought rewriting for concept distinction queries.
//     Uses Kimi K2 0905 (T2).
//
// QueryRewriter is stateless and goroutine-safe.
type QueryRewriter struct {
	router *ModelRouter
	log    *zap.Logger
}

// NewQueryRewriter constructs a QueryRewriter backed by the given ModelRouter.
func NewQueryRewriter(router *ModelRouter, log *zap.Logger) *QueryRewriter {
	return &QueryRewriter{router: router, log: log}
}

// Q2E expands the variable name into synonymous financial terms.
// Returns a list of synonym strings; the caller queries each against the RAG source.
// Model: MiniMax M2.5 (Fireworks T1).
func (qr *QueryRewriter) Q2E(ctx context.Context, varName, domain string) (RewriteResult, error) {
	start := time.Now()
	prompt := fmt.Sprintf(
		`You are a financial terminology expert. Given the variable name %q used in %s finance, `+
			`produce a JSON object {"synonyms": ["...", ...]} containing 5–10 alternative names, `+
			`abbreviations, and XBRL element names that refer to the same concept. `+
			`Include common variants across GAAP, IFRS, and practitioner usage. `+
			`Return ONLY valid JSON.`,
		varName, domain,
	)

	messages := []LLMMessage{
		{Role: "system", Content: "You are a financial terminology expert. Return only valid JSON."},
		{Role: "user", Content: prompt},
	}

	var out struct {
		Synonyms []string `json:"synonyms"`
	}
	if err := qr.router.CompleteJSON(ctx, TaskQ2E, messages, &out); err != nil {
		return RewriteResult{}, fmt.Errorf("q2e %q: %w", varName, err)
	}

	// Always include the original name normalised to natural language.
	natural := strings.ReplaceAll(varName, "_", " ")
	rewrites := deduplicateStrings(append([]string{natural}, out.Synonyms...))

	result := RewriteResult{
		Strategy:  "q2e",
		Original:  varName,
		Rewrites:  rewrites,
		ModelUsed: qr.router.ModelName(TaskQ2E),
		LatencyMs: time.Since(start).Milliseconds(),
	}
	qr.log.Debug("q2e", zap.String("var", varName), zap.Int("synonyms", len(rewrites)))
	return result, nil
}

// Q2D constructs a pseudo-document query that mirrors the style of passages in the KB.
// Returns a single rewritten query string.
// Model: Kimi K2 0905 (Fireworks T2).
func (qr *QueryRewriter) Q2D(ctx context.Context, formulaName, domain string) (RewriteResult, error) {
	start := time.Now()
	prompt := fmt.Sprintf(
		`You are composing a short financial reference passage that directly addresses the formula %q `+
			`as used in %s. Write a 2–3 sentence passage that would appear in a financial textbook or `+
			`regulatory guide, defining what the formula computes, what it is used for, and its `+
			`primary inputs. This passage will be used to retrieve matching documents from a knowledge base. `+
			`Return ONLY the passage text, no JSON wrapper.`,
		formulaName, domain,
	)

	messages := []LLMMessage{
		{Role: "user", Content: prompt},
	}

	text, err := qr.router.Complete(ctx, TaskQ2DCoT, messages)
	if err != nil {
		return RewriteResult{}, fmt.Errorf("q2d %q: %w", formulaName, err)
	}

	result := RewriteResult{
		Strategy:  "q2d",
		Original:  formulaName,
		Rewrites:  []string{strings.TrimSpace(text)},
		ModelUsed: qr.router.ModelName(TaskQ2DCoT),
		LatencyMs: time.Since(start).Milliseconds(),
	}
	qr.log.Debug("q2d", zap.String("formula", formulaName))
	return result, nil
}

// CoT performs chain-of-thought query rewriting for a conceptual question.
// Breaks the question into sub-concepts and surfaces related keywords.
// Model: Kimi K2 0905 (Fireworks T2).
func (qr *QueryRewriter) CoT(ctx context.Context, question, domain string) (RewriteResult, error) {
	start := time.Now()
	prompt := fmt.Sprintf(
		`Please carefully consider this financial question about %s: %q`+"\n\n"+
			`First, break down what the question is asking — key concepts, definitions, possible `+
			`interpretations, and required background knowledge. Then list important words, concepts, `+
			`or phrases from your reasoning that could help retrieve a precise answer from a financial `+
			`knowledge base. Finally, write one improved, detailed search query that captures all `+
			`relevant concepts.`+"\n\n"+
			`Return a JSON object: {"reasoning": "...", "keywords": ["..."], "search_query": "..."}`,
		domain, question,
	)

	messages := []LLMMessage{
		{Role: "system", Content: "You are a financial domain expert. Return only valid JSON."},
		{Role: "user", Content: prompt},
	}

	var out struct {
		Reasoning   string   `json:"reasoning"`
		Keywords    []string `json:"keywords"`
		SearchQuery string   `json:"search_query"`
	}
	if err := qr.router.CompleteJSON(ctx, TaskQ2DCoT, messages, &out); err != nil {
		return RewriteResult{}, fmt.Errorf("cot %q: %w", shorten(question), err)
	}

	// Return the expanded search query as the single rewrite.
	rewrite := out.SearchQuery
	if rewrite == "" {
		rewrite = question
	}

	result := RewriteResult{
		Strategy:  "cot",
		Original:  question,
		Rewrites:  []string{rewrite},
		ModelUsed: qr.router.ModelName(TaskQ2DCoT),
		LatencyMs: time.Since(start).Milliseconds(),
	}
	qr.log.Debug("cot", zap.String("question", shorten(question)),
		zap.Int("keywords", len(out.Keywords)))
	return result, nil
}

// ExpandedQuery returns the first rewrite from a RewriteResult.
// Convenience helper for callers that only need one string.
func (r RewriteResult) ExpandedQuery() string {
	if len(r.Rewrites) == 0 {
		return r.Original
	}
	return r.Rewrites[0]
}

func deduplicateStrings(ss []string) []string {
	seen := make(map[string]bool, len(ss))
	out := make([]string, 0, len(ss))
	for _, s := range ss {
		norm := strings.ToLower(strings.TrimSpace(s))
		if norm != "" && !seen[norm] {
			seen[norm] = true
			out = append(out, s)
		}
	}
	return out
}

// Ensure json is used (it's used in Q2E / CoT unmarshalling).
var _ = json.Marshal
