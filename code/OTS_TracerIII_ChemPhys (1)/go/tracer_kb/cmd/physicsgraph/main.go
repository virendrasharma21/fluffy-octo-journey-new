// Command physicsgraph exports a deterministic physics-equation graph IR from the
// Python physics_functions corpus (+ F0 unit_metadata.json sidecar, + optional
// enriched_graph.json). It is the physics twin of cmd/financegraph (finance left
// intact). Downstream stack:
//
//	Go physicsgraph          -> data/graph/physics_graph_ir.json
//	Rust physics_graph_analyze -> physics_graph_analyzed.json
//	Python build_graph_export_physics -> tracer_kb_graph_physics_full.json
//	Python decompose_and_enrich_physics -> dkg_enriched_physics.json
//
// Usage (from repo go/):
//
//	go run ./tracer_kb/cmd/physicsgraph -py ../data/File/physics_functions_01-06-2026.py -units ../data/physics/unit_metadata.json -out ../data/graph/physics_graph_ir.json
//	go run ./tracer_kb/cmd/physicsgraph -py ../f.py -units ../u.json -enriched ../variable_enrichment_physics.json -out ../ir.json
//	go run ./tracer_kb/cmd/physicsgraph -py ../f.py -units ../u.json -slice
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"strings"

	"tracer-iii/orchestrator/tracer_kb/internal/physicsgraph"
)

func main() {
	pyPath := flag.String("py", "", "path to physics_functions_*.py")
	unitsPath := flag.String("units", "", "path to F0 unit_metadata.json (SI unit/dim sidecar)")
	enrichedPath := flag.String("enriched", "", "optional path to enriched_graph.json")
	outPath := flag.String("out", "data/graph/physics_graph_ir.json", "write Document JSON here")

	sliceSeeds := flag.String("slice-seeds", "", "comma-separated func names for BFS slice (optional)")
	sliceOut := flag.String("slice-out", "", "write SliceBundle JSON here when -slice-seeds set")
	sliceQuick := flag.Bool("slice", false, "shorthand slice: default seeds bragg_law_wavelength,fermi_energy_free_electron; default -slice-out = <dir-of-out>/sample_slice.json")
	sliceMax := flag.Int("slice-max-nodes", 25, "max nodes in slice (0 = unlimited)")
	sliceDomain := flag.String("slice-domain", "", "optional domain substring filter")
	flag.Parse()

	if *pyPath == "" {
		fmt.Fprintln(os.Stderr, "physicsgraph: -py is required")
		os.Exit(2)
	}

	doc, err := physicsgraph.BuildDocument(*pyPath, *unitsPath, *enrichedPath)
	if err != nil {
		fmt.Fprintln(os.Stderr, "physicsgraph:", err)
		os.Exit(1)
	}

	if err := writeJSON(*outPath, doc); err != nil {
		fmt.Fprintln(os.Stderr, "physicsgraph:", err)
		os.Exit(1)
	}
	fmt.Printf("wrote %d equations, %d edges (FEEDS_INTO=%d SHARED_INPUT=%d PROBLEM_GROUP=%d) -> %s\n",
		doc.Stats.EquationCount, doc.Stats.EdgeCount, doc.Stats.FEEDSINTO, doc.Stats.SharedParam,
		doc.Stats.ProblemGroupEdges, *outPath)

	effectiveSeeds := strings.TrimSpace(*sliceSeeds)
	effectiveSliceOut := strings.TrimSpace(*sliceOut)
	if *sliceQuick {
		if effectiveSeeds == "" {
			effectiveSeeds = "bragg_law_wavelength,fermi_energy_free_electron"
		}
		if effectiveSliceOut == "" {
			effectiveSliceOut = defaultSliceOutPath(*outPath)
		}
	}

	if effectiveSeeds != "" {
		if effectiveSliceOut == "" {
			fmt.Fprintln(os.Stderr, "physicsgraph: -slice-out required with -slice-seeds (or use -slice for defaults)")
			os.Exit(2)
		}
		spec := physicsgraph.SliceSpec{
			SeedFuncNames:      splitComma(effectiveSeeds),
			MaxNodes:           *sliceMax,
			DomainFilter:       strings.TrimSpace(*sliceDomain),
			FollowFEEDSINTO:    true,
			FollowSHAREDInput:  true,
			FollowProblemGroup: true,
		}
		bundle, serr := physicsgraph.SliceFromDocument(doc, spec)
		if serr != nil {
			fmt.Fprintln(os.Stderr, "physicsgraph slice:", serr)
			os.Exit(1)
		}
		if err := writeJSON(effectiveSliceOut, bundle); err != nil {
			fmt.Fprintln(os.Stderr, "physicsgraph:", err)
			os.Exit(1)
		}
		fmt.Printf("wrote slice %q (%d nodes) -> %s\n", bundle.SliceID, len(bundle.NodeIDs), effectiveSliceOut)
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
		if p = strings.TrimSpace(p); p != "" {
			out = append(out, p)
		}
	}
	return out
}
