// Command dkg_llm_agent fills reasoning_trace and cross_validation.test_vectors
// on DKG-shaped JSON from scripts/decompose_and_enrich.py (dkg_enriched.json).
//
// Uses the same Anthropic client and concurrency pattern as cmd/enrich.
//
// Usage (from repo go/):
//
//	go run ./tracer_kb/cmd/dkg_llm_agent \
//	  --input ../data/graph/dkg_enriched.json \
//	  --output ../data/graph/dkg_enriched_llm.json \
//	  --checkpoint ../data/graph/dkg_llm_checkpoints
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

	"tracer-iii/orchestrator/tracer_kb/internal/dkgagent"
	"tracer-iii/orchestrator/tracer_kb/internal/envbootstrap"
)

func main() {
	envbootstrap.LoadDotenv("")

	cfg := dkgagent.Config{}
	flag.StringVar(&cfg.InputPath, "input", "", "path to dkg_enriched.json (required)")
	flag.StringVar(&cfg.OutputPath, "output", "", "path to write merged JSON (required)")
	flag.StringVar(&cfg.CheckpointDir, "checkpoint", "data/graph/dkg_llm_checkpoints", "per-batch LLM JSON checkpoints")
	flag.StringVar(&cfg.Model, "model", "claude-opus-4-6", "Anthropic model name")
	flag.IntVar(&cfg.Concurrency, "concurrency", 5, "parallel LLM workers")
	flag.IntVar(&cfg.BatchSize, "batch-size", 3, "equations per LLM call (keep small for context)")
	flag.IntVar(&cfg.MaxTokens, "max-tokens", 16384, "max output tokens per call")
	flag.BoolVar(&cfg.ForceAll, "force-all", false, "re-run LLM for every equation, not only empty trace/vectors")

	flag.Usage = func() {
		fmt.Fprintf(flag.CommandLine.Output(), "Usage: dkg_llm_agent [flags]\n\nFlags:\n")
		flag.PrintDefaults()
	}
	flag.Parse()

	if cfg.InputPath == "" || cfg.OutputPath == "" {
		flag.Usage()
		log.Fatal("--input and --output are required")
	}

	ctx, cancel := signal.NotifyContext(context.Background(), os.Interrupt)
	defer cancel()

	if err := dkgagent.Run(ctx, cfg); err != nil {
		log.Fatalf("Error: %v", err)
	}
	log.Printf("Wrote %s", cfg.OutputPath)
}
