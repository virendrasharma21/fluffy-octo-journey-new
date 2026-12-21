// Command financegraph exports a deterministic finance-equation graph IR from the Python
// corpus (and optional enriched_graph.json). Downstream stack:
//
//	Go financegraph     → data/graph/finance_graph_ir.json
//	Rust finance_graph_analyze → finance_graph_analyzed.json
//	Python build_graph_export → tracer_kb_graph_full.json
//	Python build_variable_graph → tracer_kb_variable_graph.json (canonical variable nodes)
//	TypeScript graph-viewer (Vite) loads IR + analyzed + CG + optional variable graph from public/
//
// Usage (from repo go/):
//
//	go run ./tracer_kb/cmd/financegraph -py "../data/File/financial_functions_03-04-2026_1 (4).py" -out ../data/graph/ir.json
//	go run ./tracer_kb/cmd/financegraph -py "../data/File/financial_functions_*.py" -enriched ../demo/enriched_graph.json -out ../data/graph/ir.json
//	go run ./tracer_kb/cmd/financegraph -py ../f.py -slice-seeds accounting_identity,accrued_interest -slice-out ../data/graph/slice.json
//	go run ./tracer_kb/cmd/financegraph -py ../f.py -slice   # defaults: same seeds, -slice-out next to -out → sample_slice.json
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"strings"

	"tracer-iii/orchestrator/tracer_kb/internal/financegraph"
)

func main() {
	pyPath := flag.String("py", "", "path to financial_functions_*.py")
	enrichedPath := flag.String("enriched", "", "optional path to enriched_graph.json")
	outPath := flag.String("out", "data/graph/finance_graph_ir.json", "write Document JSON here")

	sliceSeeds := flag.String("slice-seeds", "", "comma-separated func names for BFS slice (optional)")
	sliceOut := flag.String("slice-out", "", "write SliceBundle JSON here when -slice-seeds set")
	sliceQuick := flag.Bool("slice", false, "shorthand slice: default seeds accounting_identity,accrued_interest; default -slice-out = <dir-of-out>/sample_slice.json")
	sliceMax := flag.Int("slice-max-nodes", 25, "max nodes in slice (0 = unlimited)")
	sliceDomain := flag.String("slice-domain", "", "optional domain substring filter")
	flag.Parse()

	if *pyPath == "" {
		fmt.Fprintln(os.Stderr, "financegraph: -py is required")
		os.Exit(2)
	}

	doc, err := financegraph.BuildDocument(*pyPath, *enrichedPath)
	if err != nil {
		fmt.Fprintln(os.Stderr, "financegraph:", err)
		os.Exit(1)
	}

	if err := writeJSON(*outPath, doc); err != nil {
		fmt.Fprintln(os.Stderr, "financegraph:", err)
		os.Exit(1)
	}
	fmt.Printf("wrote %d equations, %d edges → %s\n", doc.Stats.EquationCount, doc.Stats.EdgeCount, *outPath)

	effectiveSeeds := strings.TrimSpace(*sliceSeeds)
	effectiveSliceOut := strings.TrimSpace(*sliceOut)
	if *sliceQuick {
		if effectiveSeeds == "" {
			effectiveSeeds = "accounting_identity,accrued_interest"
		}
		if effectiveSliceOut == "" {
			effectiveSliceOut = defaultSliceOutPath(*outPath)
		}
	}

	if effectiveSeeds != "" {
		if effectiveSliceOut == "" {
			fmt.Fprintln(os.Stderr, "financegraph: -slice-out required with -slice-seeds (or use -slice for defaults)")
			os.Exit(2)
		}
		seeds := splitComma(effectiveSeeds)
		spec := financegraph.SliceSpec{
			SeedFuncNames:     seeds,
			MaxNodes:          *sliceMax,
			DomainFilter:      strings.TrimSpace(*sliceDomain),
			FollowFEEDSINTO:   true,
			FollowSHAREDInput: true,
		}
		bundle, serr := financegraph.SliceFromDocument(doc, spec)
		if serr != nil {
			fmt.Fprintln(os.Stderr, "financegraph slice:", serr)
			os.Exit(1)
		}
		if err := writeJSON(effectiveSliceOut, bundle); err != nil {
			fmt.Fprintln(os.Stderr, "financegraph:", err)
			os.Exit(1)
		}
		fmt.Printf("wrote slice %q (%d nodes) → %s\n", bundle.SliceID, len(bundle.NodeIDs), effectiveSliceOut)
	}
}

func defaultSliceOutPath(irOut string) string {
	d := dirOf(irOut)
	if d == "." {
		return filepath.Join("data", "graph", "sample_slice.json")
	}
	return filepath.Join(d, "sample_slice.json")
}

func writeJSON(path string, v any) error {
	if err := os.MkdirAll(dirOf(path), 0o755); err != nil {
		return fmt.Errorf("mkdir: %w", err)
	}
	raw, err := json.MarshalIndent(v, "", "  ")
	if err != nil {
		return fmt.Errorf("json: %w", err)
	}
	return os.WriteFile(path, raw, 0o644)
}

func dirOf(path string) string {
	for i := len(path) - 1; i >= 0; i-- {
		if path[i] == '/' || path[i] == '\\' {
			return path[:i]
		}
	}
	return "."
}

func splitComma(s string) []string {
	parts := strings.Split(s, ",")
	out := make([]string, 0, len(parts))
	for _, p := range parts {
		p = strings.TrimSpace(p)
		if p != "" {
			out = append(out, p)
		}
	}
	return out
}
