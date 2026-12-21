package physicsenrich

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func irPath(t *testing.T) string {
	if p := os.Getenv("PHYS_IR"); p != "" {
		return p
	}
	p := filepath.Join("..", "..", "..", "..", "data", "graph", "physics_graph_ir.json")
	if _, err := os.Stat(p); err != nil {
		t.Skipf("physics IR not found at %s (run physicsgraph first): %v", p, err)
	}
	return p
}

func TestSystemPromptIsPhysics(t *testing.T) {
	for _, want := range []string{"PhD physicist", "quantity_kind", "SI unit", "llm_judge"} {
		if !strings.Contains(SYSTEM_PROMPT, want) {
			t.Errorf("SYSTEM_PROMPT missing %q", want)
		}
	}
	finance := []string{"CFA", "Hull", "Fabozzi", "financial", "textbook", "no-arbitrage"}
	low := strings.ToLower(SYSTEM_PROMPT)
	for _, bad := range finance {
		if strings.Contains(low, strings.ToLower(bad)) {
			t.Errorf("SYSTEM_PROMPT leaks finance vocab: %q", bad)
		}
	}
}

func TestBuildUserPromptInjectsUnitsNoBooks(t *testing.T) {
	ir, err := LoadIR(irPath(t))
	if err != nil {
		t.Fatalf("load IR: %v", err)
	}
	if ir.Stats.EquationCount < 3100 {
		t.Fatalf("IR equation_count=%d", ir.Stats.EquationCount)
	}
	// confirm physics fields round-tripped
	var bragg *Equation
	for i := range ir.Equations {
		if ir.Equations[i].FuncName == "bragg_law_wavelength" {
			bragg = &ir.Equations[i]
		}
	}
	if bragg == nil {
		t.Fatal("bragg_law_wavelength not in IR")
	}
	if bragg.DynamicalUses == "" {
		t.Errorf("bragg DynamicalUses empty (IR field not read)")
	}
	var theta *IRParam
	for i := range bragg.Params {
		if bragg.Params[i].Name == "theta" {
			theta = &bragg.Params[i]
		}
	}
	if theta == nil || theta.Unit != "rad" || theta.QuantityKind != "angle" {
		t.Errorf("bragg theta typing not read from IR: %+v", theta)
	}

	batches := BuildBatchesFromLayers(ir, 20)
	if len(batches) == 0 {
		t.Fatal("no batches")
	}
	eqMap := BuildEquationMap(ir)
	var eqs []*Equation
	for _, n := range batches[0].FuncNames {
		if e, ok := eqMap[n]; ok {
			eqs = append(eqs, e)
		}
	}
	prompt := BuildUserPrompt(batches[0], eqs)

	for _, want := range []string{"SI unit : quantity_kind", "Formula (code-derived"} {
		if !strings.Contains(prompt, want) {
			t.Errorf("user prompt missing %q", want)
		}
	}
	for _, bad := range []string{"textbook passages", "Hull", "Fabozzi", "[Source:"} {
		if strings.Contains(prompt, bad) {
			t.Errorf("user prompt leaks book/finance: %q", bad)
		}
	}
	t.Logf("batch[0]=%s/%s (%d fns), prompt %d chars", batches[0].Domain, batches[0].SubDomain, len(eqs), len(prompt))
}
