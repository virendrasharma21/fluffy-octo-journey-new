// Command constraint_graph builds the full TRACER-KB constraint graph from the
// finance IR and enrichment JSON. Extracts all 8 node types and 12 edge types
// deterministically (no LLM calls).
//
// Output: constraint_graph_ir.json v2.0 — the foundation for ghost protocol
// Phase B and the Rust centrality analyzer v1.5.0.
//
// Usage (from repo go/tracer_kb/):
//
//	go run ./cmd/constraint_graph \
//	  --ir         ../../data/graph/finance_graph_ir.json \
//	  --enrichment ../../variable_enrichment_with_rag.json \
//	  --output     ../../constraint_graph_ir.json
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"

	"tracer-iii/orchestrator/tracer_kb/internal/constraint"
)

func main() {
	irPath := flag.String("ir", "data/graph/finance_graph_ir.json", "path to finance_graph_ir.json")
	enrichPath := flag.String("enrichment", "variable_enrichment_with_rag.json", "path to variable_enrichment_with_rag.json (optional)")
	outPath := flag.String("output", "constraint_graph_ir.json", "output path")
	flag.Parse()

	fmt.Fprintf(os.Stderr, "constraint_graph: loading IR from %s\n", *irPath)
	if *enrichPath != "" {
		fmt.Fprintf(os.Stderr, "constraint_graph: loading enrichment from %s\n", *enrichPath)
	}

	graph, err := constraint.Build(*irPath, *enrichPath)
	if err != nil {
		fmt.Fprintln(os.Stderr, "constraint_graph:", err)
		os.Exit(1)
	}

	data, err := json.MarshalIndent(graph, "", "  ")
	if err != nil {
		fmt.Fprintln(os.Stderr, "constraint_graph: marshal:", err)
		os.Exit(1)
	}

	if d := filepath.Dir(*outPath); d != "." && d != "" {
		if err := os.MkdirAll(d, 0o755); err != nil {
			fmt.Fprintln(os.Stderr, "constraint_graph: mkdir:", err)
			os.Exit(1)
		}
	}
	if err := os.WriteFile(*outPath, data, 0o644); err != nil {
		fmt.Fprintln(os.Stderr, "constraint_graph: write:", err)
		os.Exit(1)
	}

	s := graph.Stats
	fmt.Printf("constraint_graph: %d nodes, %d edges → %s\n", s.TotalNodes, s.TotalEdges, *outPath)
	fmt.Printf("  node types:  ")
	for nt, cnt := range s.NodeTypeCounts {
		fmt.Printf("%s=%d ", nt, cnt)
	}
	fmt.Println()
	fmt.Printf("  edge types:  ")
	for et, cnt := range s.EdgeTypeCounts {
		fmt.Printf("%s=%d ", et, cnt)
	}
	fmt.Println()
	fmt.Printf("  never_stated nodes: %d\n", s.NeverStatedNodeCount)
}
