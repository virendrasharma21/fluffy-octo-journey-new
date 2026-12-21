// Command enrich orchestrates concurrent LLM enrichment of 803 financial equations
// from the Go-generated finance_graph_ir.json, using in-memory RAG retrieval.
//
// Usage (from repo go/tracer_kb/):
//
//	go run ./cmd/enrich \
//	  --ir "../../data/graph/finance_graph_ir.json" \
//	  --rag rag_index.json \
//	  --queries batch_queries.json \
//	  --output variable_enrichment.json
//
// Requires: ANTHROPIC_API_KEY (or repo-root .env — loaded when the var is unset)
package main

import (
	"context"
	"flag"
	"fmt"
	"log"
	"os"
	"os/signal"

	"tracer-iii/orchestrator/tracer_kb/internal/enrich"
	"tracer-iii/orchestrator/tracer_kb/internal/envbootstrap"
)

func main() {
	envbootstrap.LoadDotenv("")

	cfg := enrich.Config{}
	flag.StringVar(&cfg.IRPath, "ir", "data/graph/finance_graph_ir.json",
		"path to finance_graph_ir.json")
	flag.StringVar(&cfg.RAGPath, "rag", "", "path to rag_index.json (required)")
	flag.StringVar(&cfg.QueriesPath, "queries", "",
		"path to batch_queries.json (required)")
	flag.StringVar(&cfg.OutputPath, "output", "variable_enrichment.json",
		"output file path")
	flag.StringVar(&cfg.CheckpointDir, "checkpoint",
		"data/enrichment/checkpoints", "checkpoint directory")
	flag.StringVar(&cfg.Model, "model", "claude-opus-4-6", "Anthropic model name")
	flag.IntVar(&cfg.Concurrency, "concurrency", 5, "parallel LLM workers")
	flag.IntVar(&cfg.TopK, "top-k", 5, "RAG results per batch")
	flag.IntVar(&cfg.MaxTokens, "max-tokens", 8192, "max tokens per LLM call")

	flag.Usage = func() {
		fmt.Fprintf(flag.CommandLine.Output(), "Usage: enrich [flags]\n\nFlags:\n")
		flag.PrintDefaults()
	}
	flag.Parse()

	if cfg.RAGPath == "" || cfg.QueriesPath == "" {
		flag.Usage()
		log.Fatal("--rag and --queries are required")
	}

	ctx, cancel := signal.NotifyContext(context.Background(), os.Interrupt)
	defer cancel()

	if err := enrich.Run(ctx, cfg); err != nil {
		log.Fatalf("Error: %v", err)
	}
}
