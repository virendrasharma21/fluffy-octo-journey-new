// Package dkgagent runs LLM passes over DKG-shaped JSON (e.g. dkg_enriched.json)
// to fill reasoning_trace and cross_validation.test_vectors per equation.
package dkgagent

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"sync"

	"golang.org/x/sync/errgroup"

	"tracer-iii/orchestrator/tracer_kb/internal/enrich"
)

// Config drives one DKG LLM agent run over dkg_enriched-style JSON.
type Config struct {
	InputPath     string
	OutputPath    string
	CheckpointDir string
	Model         string
	Concurrency   int
	BatchSize     int
	MaxTokens     int
	// ForceAll runs every equation, not only those with empty trace or empty test_vectors.
	ForceAll bool
}

type fileDoc struct {
	Meta      json.RawMessage   `json:"meta"`
	Stats     json.RawMessage   `json:"stats"`
	Variables []json.RawMessage `json:"variables"`
	Equations []map[string]any  `json:"equations"`
}

type llmBatchResult struct {
	FuncName        string           `json:"func_name"`
	ReasoningTrace  []map[string]any `json:"reasoning_trace"`
	CrossValidation map[string]any   `json:"cross_validation"`
}

func eqFuncName(eq map[string]any) string {
	if fn, ok := eq["func_name"].(string); ok && fn != "" {
		return fn
	}
	if id, ok := eq["node_id"].(string); ok {
		if i := strings.LastIndex(id, "#"); i >= 0 {
			return id[i+1:]
		}
		return id
	}
	return ""
}

func needsLLMPass(eq map[string]any, force bool) bool {
	if force {
		return true
	}
	rt, _ := eq["reasoning_trace"].([]any)
	if len(rt) > 0 {
		return false
	}
	cv, ok := eq["cross_validation"].(map[string]any)
	if !ok {
		return true
	}
	tv, _ := cv["test_vectors"].([]any)
	return len(tv) == 0
}

func batchCheckpointPath(dir, batchID string) string {
	return filepath.Join(dir, "dkg_llm_"+batchID+".json")
}

func loadCheckpoint(dir, batchID string) ([]llmBatchResult, bool) {
	p := batchCheckpointPath(dir, batchID)
	b, err := os.ReadFile(p)
	if err != nil {
		return nil, false
	}
	var out []llmBatchResult
	if json.Unmarshal(b, &out) != nil {
		return nil, false
	}
	return out, true
}

func saveCheckpoint(dir, batchID string, results []llmBatchResult) error {
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return err
	}
	p := batchCheckpointPath(dir, batchID)
	b, err := json.MarshalIndent(results, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(p, b, 0o644)
}

func buildUserPrompt(eqs []map[string]any) string {
	var sb strings.Builder
	sb.WriteString("Produce the JSON array for these equations. One object per equation, same order.\n\n")
	for i, eq := range eqs {
		fn := eqFuncName(eq)
		sb.WriteString(fmt.Sprintf("--- Equation %d: func_name=%q ---\n", i+1, fn))
		compact, _ := json.Marshal(map[string]any{
			"func_name":            fn,
			"human_name":           eq["human_name"],
			"formula":              eq["formula"],
			"domain":               eq["domain"],
			"input_variables":      eq["input_variables"],
			"output_variable":      eq["output_variable"],
			"implementations":      eq["implementations"],
			"definitions":          eq["definitions"],
			"implicit_constraints": eq["implicit_constraints"],
		})
		sb.Write(compact)
		sb.WriteByte('\n')
	}
	return sb.String()
}

func applyResults(equations []map[string]any, results []llmBatchResult) {
	byName := make(map[string]llmBatchResult, len(results))
	for _, r := range results {
		if r.FuncName != "" {
			byName[r.FuncName] = r
		}
	}
	for _, eq := range equations {
		fn := eqFuncName(eq)
		r, ok := byName[fn]
		if !ok {
			continue
		}
		if len(r.ReasoningTrace) > 0 {
			rt := make([]any, len(r.ReasoningTrace))
			for i := range r.ReasoningTrace {
				rt[i] = r.ReasoningTrace[i]
			}
			eq["reasoning_trace"] = rt
		}
		if r.CrossValidation != nil {
			if tv, ok := r.CrossValidation["test_vectors"].([]any); ok && len(tv) >= 2 {
				prev, _ := eq["cross_validation"].(map[string]any)
				if prev == nil {
					prev = map[string]any{
						"all_implementations_agree": nil,
						"max_discrepancy":           nil,
						"symbolic_verified":         false,
					}
				}
				prev["test_vectors"] = tv
				if v, ok := r.CrossValidation["symbolic_verified"].(bool); ok {
					prev["symbolic_verified"] = v
				}
				eq["cross_validation"] = prev
			}
		}
	}
}

// Run loads DKG JSON, batches equations that need LLM fills, calls Anthropic concurrently, merges, writes.
func Run(ctx context.Context, cfg Config) error {
	if cfg.Concurrency < 1 {
		cfg.Concurrency = 1
	}
	if cfg.BatchSize < 1 {
		cfg.BatchSize = 3
	}
	if cfg.MaxTokens <= 0 {
		cfg.MaxTokens = 16384
	}

	raw, err := os.ReadFile(cfg.InputPath)
	if err != nil {
		return fmt.Errorf("dkgagent read input: %w", err)
	}
	var doc fileDoc
	if err := json.Unmarshal(raw, &doc); err != nil {
		return fmt.Errorf("dkgagent parse input: %w", err)
	}

	var todo [][]map[string]any
	var batchIDs []string
	for i := 0; i < len(doc.Equations); i += cfg.BatchSize {
		end := i + cfg.BatchSize
		if end > len(doc.Equations) {
			end = len(doc.Equations)
		}
		batch := doc.Equations[i:end]
		var need []map[string]any
		for _, eq := range batch {
			if needsLLMPass(eq, cfg.ForceAll) {
				need = append(need, eq)
			}
		}
		if len(need) == 0 {
			continue
		}
		names := make([]string, len(need))
		for j, eq := range need {
			names[j] = eqFuncName(eq)
		}
		sort.Strings(names)
		batchID := fmt.Sprintf("%05d_%s", len(todo), strings.Join(names, "+"))
		if len(batchID) > 200 {
			batchID = batchID[:200]
		}
		todo = append(todo, need)
		batchIDs = append(batchIDs, batchID)
	}

	log.Printf("dkg_llm_agent: %d equations total, %d batches need LLM", len(doc.Equations), len(todo))

	client, err := enrich.NewClient(cfg.Model)
	if err != nil {
		return err
	}
	if err := os.MkdirAll(cfg.CheckpointDir, 0o755); err != nil {
		return fmt.Errorf("checkpoint dir: %w", err)
	}

	var mu sync.Mutex
	done := 0

	g, gctx := errgroup.WithContext(ctx)
	g.SetLimit(cfg.Concurrency)

	for bi := range todo {
		bi := bi
		batch := todo[bi]
		batchID := batchIDs[bi]
		g.Go(func() error {
			if res, ok := loadCheckpoint(cfg.CheckpointDir, batchID); ok {
				mu.Lock()
				applyResults(doc.Equations, res)
				done++
				log.Printf("dkg_llm_agent: checkpoint hit %s (%d/%d)", batchID, done, len(todo))
				mu.Unlock()
				return nil
			}
			user := buildUserPrompt(batch)
			resp, err := client.Complete(gctx, SystemPrompt, user, cfg.MaxTokens)
			if err != nil {
				log.Printf("dkg_llm_agent ERROR batch %s: %v", batchID, err)
				return nil
			}
			var results []llmBatchResult
			if err := json.Unmarshal([]byte(resp), &results); err != nil {
				log.Printf("dkg_llm_agent PARSE batch %s: %v (first 240 chars: %.240s)", batchID, err, resp)
				return nil
			}
			if err := saveCheckpoint(cfg.CheckpointDir, batchID, results); err != nil {
				log.Printf("dkg_llm_agent checkpoint write %s: %v", batchID, err)
			}
			mu.Lock()
			applyResults(doc.Equations, results)
			done++
			in, out := client.TokenUsage()
			log.Printf("dkg_llm_agent: %d/%d batches | %dk/%dk tokens | %s",
				done, len(todo), in/1000, out/1000, batchID)
			mu.Unlock()
			return nil
		})
	}

	if err := g.Wait(); err != nil {
		return err
	}

	out, err := json.MarshalIndent(doc, "", "  ")
	if err != nil {
		return err
	}
	if err := os.MkdirAll(filepath.Dir(cfg.OutputPath), 0o755); err != nil && filepath.Dir(cfg.OutputPath) != "." {
		return err
	}
	return os.WriteFile(cfg.OutputPath, out, 0o644)
}
