// Command physics_enrich runs concurrent, de-RAG'd LLM enrichment of the physics
// equations from physics_graph_ir.json. It is the physics twin of cmd/enrich
// (finance left intact). Enrichment grounds in each function's own docstring +
// code + the SI units already in the IR -- never books.
//
// Usage (from repo go/):
//
//	go run ./tracer_kb/cmd/physics_enrich -- \
//	  --ir ../data/graph/physics_graph_ir.json \
//	  --units ../data/physics/unit_metadata.json \
//	  --output ../variable_enrichment_physics.json \
//	  --no-rag --domain physics
//
// Requires: ANTHROPIC_API_KEY (or repo-root .env). --no-rag needs no OPENROUTER.
package main

import (
	"context"
	"flag"
	"fmt"
	"log"
	"os"
	"os/signal"

	"tracer-iii/orchestrator/tracer_kb/internal/envbootstrap"
	"tracer-iii/orchestrator/tracer_kb/internal/physicsenrich"
)

func main() {
	envbootstrap.LoadDotenv("")

	cfg := physicsenrich.Config{}
	flag.StringVar(&cfg.IRPath, "ir", "data/graph/physics_graph_ir.json", "path to physics_graph_ir.json")
	flag.StringVar(&cfg.UnitsPath, "units", "", "path to F0 unit_metadata.json (informational)")
	flag.StringVar(&cfg.RAGPath, "rag", "", "path to rag_index.json (only if not --no-rag)")
	flag.StringVar(&cfg.QueriesPath, "queries", "", "path to batch_queries.json (only if not --no-rag)")
	flag.StringVar(&cfg.OutputPath, "output", "variable_enrichment_physics.json", "output file path")
	flag.StringVar(&cfg.CheckpointDir, "checkpoint", "data/physics_enrichment/checkpoints", "checkpoint directory")
	flag.StringVar(&cfg.Model, "model", "claude-opus-4-6", "Anthropic model name")
	flag.IntVar(&cfg.Concurrency, "concurrency", 5, "parallel LLM workers")
	flag.IntVar(&cfg.TopK, "top-k", 5, "RAG results per batch (ignored under --no-rag)")
	flag.IntVar(&cfg.MaxTokens, "max-tokens", 8192, "max tokens per LLM call")
	flag.BoolVar(&cfg.NoRAG, "no-rag", false, "de-RAG'd: skip RAG/query loading (physics default)")
	flag.StringVar(&cfg.Domain, "domain", "physics", "domain (physics)")
	flag.IntVar(&cfg.Limit, "limit", 0, "cap total functions enriched (0 = all; use for a sample run)")
	flag.IntVar(&cfg.BatchSize, "batch-size", 8, "functions per LLM batch (lower avoids output truncation)")

	flag.Usage = func() {
		fmt.Fprintf(flag.CommandLine.Output(), "Usage: physics_enrich [flags]\n\nFlags:\n")
		flag.PrintDefaults()
	}
	flag.Parse()

	if cfg.IRPath == "" {
		flag.Usage()
		log.Fatal("--ir is required")
	}
	if !cfg.NoRAG && (cfg.RAGPath == "" || cfg.QueriesPath == "") {
		flag.Usage()
		log.Fatal("--rag and --queries are required unless --no-rag")
	}

	ctx, cancel := signal.NotifyContext(context.Background(), os.Interrupt)
	defer cancel()

	if err := physicsenrich.Run(ctx, cfg); err != nil {
		log.Fatalf("Error: %v", err)
	}
}
