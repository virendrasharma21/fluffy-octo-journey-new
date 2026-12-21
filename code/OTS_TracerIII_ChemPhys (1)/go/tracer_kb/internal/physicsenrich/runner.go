package physicsenrich

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"os"
	"path/filepath"
	"sync"
	"time"

	"golang.org/x/sync/errgroup"
)

// Config drives one physics enrichment run.
type Config struct {
	IRPath        string
	UnitsPath     string // F0 unit_metadata.json (informational; units already in IR)
	RAGPath       string
	QueriesPath   string
	OutputPath    string
	CheckpointDir string
	Model         string
	Concurrency   int
	TopK          int
	MaxTokens     int
	NoRAG         bool // de-RAG'd: skip RAG/query loading + retrieval
	Domain        string
	Limit         int // 0 = all; else cap total functions enriched (sample run)
	BatchSize     int // functions per LLM batch (default 20; lower to avoid output truncation)
}

// Run: load IR → (optionally RAG/queries) → process batches concurrently → merge → write.
func Run(ctx context.Context, cfg Config) error {
	if cfg.Concurrency < 1 {
		cfg.Concurrency = 1
	}
	if cfg.TopK < 1 {
		cfg.TopK = 1
	}
	if cfg.MaxTokens <= 0 {
		cfg.MaxTokens = 8192
	}

	log.Printf("Loading IR from %s", cfg.IRPath)
	ir, err := LoadIR(cfg.IRPath)
	if err != nil {
		return err
	}
	log.Printf("Loaded IR: %d equations, %d params, %d edges",
		ir.Stats.EquationCount, ir.Stats.ParameterNodeCount, ir.Stats.EdgeCount)

	var ragIndex *RAGIndex
	var queryIndex *QueryIndex
	if cfg.NoRAG {
		log.Printf("De-RAG'd mode (--no-rag): skipping RAG index + query index; batches from IR layers")
	} else {
		log.Printf("Loading RAG index from %s", cfg.RAGPath)
		if ragIndex, err = LoadRAGIndex(cfg.RAGPath); err != nil {
			return err
		}
		log.Printf("Loading query index from %s", cfg.QueriesPath)
		if queryIndex, err = LoadQueryIndex(cfg.QueriesPath); err != nil {
			return err
		}
	}

	eqMap := BuildEquationMap(ir)

	bs := cfg.BatchSize
	if bs < 1 {
		bs = 20
	}
	var batches []Batch
	if queryIndex != nil && len(queryIndex.Batches) > 0 {
		batches = buildBatchesFromQueryIndex(queryIndex, ir)
	} else {
		batches = BuildBatchesFromLayers(ir, bs)
	}
	if cfg.Limit > 0 {
		batches = limitBatches(batches, cfg.Limit)
		log.Printf("Sample run: limited to %d batches (~%d functions)", len(batches), cfg.Limit)
	}
	log.Printf("Using %d batches", len(batches))

	client, err := NewClient(cfg.Model)
	if err != nil {
		return err
	}

	if err := os.MkdirAll(cfg.CheckpointDir, 0o755); err != nil {
		return fmt.Errorf("checkpoint dir: %w", err)
	}

	var (
		mu        sync.Mutex
		completed int
		errorsN   int
		ragUsed   int
	)

	g, gctx := errgroup.WithContext(ctx)
	g.SetLimit(cfg.Concurrency)

	for i := range batches {
		batch := batches[i]
		g.Go(func() error {
			if CheckpointExists(cfg.CheckpointDir, batch.BatchID) {
				mu.Lock()
				completed++
				mu.Unlock()
				return nil
			}

			if ragIndex != nil && queryIndex != nil {
				queryEmb := queryIndex.Queries[batch.BatchID]
				if queryEmb != nil {
					mu.Lock()
					ragUsed += len(ragIndex.Search(queryEmb, cfg.TopK))
					mu.Unlock()
				}
			}

			var equations []*Equation
			for _, name := range batch.FuncNames {
				if eq, ok := eqMap[name]; ok {
					equations = append(equations, eq)
				}
			}

			userPrompt := BuildUserPrompt(batch, equations)

			resp, err := client.Complete(gctx, SYSTEM_PROMPT, userPrompt, cfg.MaxTokens)
			if err != nil {
				log.Printf("[ERROR] %s: %v", batch.BatchID, err)
				mu.Lock()
				errorsN++
				completed++
				mu.Unlock()
				return nil
			}

			var results []Pass1Result
			if err := json.Unmarshal([]byte(resp), &results); err != nil {
				log.Printf("[PARSE ERROR] %s: %v\nFirst 200 chars: %.200s", batch.BatchID, err, resp)
				mu.Lock()
				errorsN++
				completed++
				mu.Unlock()
				return nil
			}

			if err := SaveCheckpoint(cfg.CheckpointDir, batch.BatchID, results); err != nil {
				log.Printf("[CHECKPOINT ERROR] %s: %v", batch.BatchID, err)
			}

			mu.Lock()
			completed++
			in, out := client.TokenUsage()
			log.Printf("[Enrich] %d/%d | %dk/%dk tokens | %d err | %s",
				completed, len(batches), in/1000, out/1000, errorsN, batch.BatchID)
			mu.Unlock()
			return nil
		})
	}

	if err := g.Wait(); err != nil {
		return fmt.Errorf("pipeline: %w", err)
	}

	log.Printf("Loading all checkpoints from %s", cfg.CheckpointDir)
	allResults, err := LoadAllCheckpoints(cfg.CheckpointDir)
	if err != nil {
		return err
	}
	log.Printf("Merging %d checkpoint files...", len(allResults))
	in, out := client.TokenUsage()
	enrichment := Merge(ir, allResults, OutputMeta{
		GeneratedAt:       time.Now().UTC().Format(time.RFC3339),
		SourceIR:          cfg.IRPath,
		EquationCount:     ir.Stats.EquationCount,
		Model:             cfg.Model,
		RAGChunksUsed:     ragUsed,
		TotalInputTokens:  in,
		TotalOutputTokens: out,
	})

	data, err := json.MarshalIndent(enrichment, "", "  ")
	if err != nil {
		return fmt.Errorf("marshal output: %w", err)
	}
	if d := filepath.Dir(cfg.OutputPath); d != "." && d != "" {
		if err := os.MkdirAll(d, 0o755); err != nil {
			return fmt.Errorf("mkdir output dir: %w", err)
		}
	}
	if err := os.WriteFile(cfg.OutputPath, data, 0o644); err != nil {
		return fmt.Errorf("write output: %w", err)
	}
	log.Printf("Done. %d functions enriched. %d variable candidates. Written to %s",
		len(enrichment.Functions), len(enrichment.VariableCandidates), cfg.OutputPath)
	return nil
}

// limitBatches keeps whole batches until the cumulative function count reaches n.
func limitBatches(batches []Batch, n int) []Batch {
	var out []Batch
	total := 0
	for _, b := range batches {
		out = append(out, b)
		total += len(b.FuncNames)
		if total >= n {
			break
		}
	}
	return out
}
