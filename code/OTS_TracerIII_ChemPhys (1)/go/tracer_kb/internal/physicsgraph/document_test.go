package physicsgraph

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func unitsPath(t *testing.T) string {
	if p := os.Getenv("PHYS_UNITS"); p != "" {
		return p
	}
	p := filepath.Join("..", "..", "..", "..", "data", "physics", "unit_metadata.json")
	if _, err := os.Stat(p); err != nil {
		return "" // build without units (unit_unknown) if sidecar absent
	}
	return p
}

func TestBuildDocument(t *testing.T) {
	doc, err := BuildDocument(corpusPath(t), unitsPath(t), "")
	if err != nil {
		t.Fatalf("build: %v", err)
	}
	if doc.Stats.EquationCount < 3100 {
		t.Fatalf("equation_count=%d", doc.Stats.EquationCount)
	}
	if doc.Stats.DanglingYAsX != 0 {
		t.Errorf("dangling y_as_x = %d, want 0", doc.Stats.DanglingYAsX)
	}
	t.Logf("eqs=%d edges=%d (FI=%d SI=%d PG=%d) units_resolved=%d rdf=%d",
		doc.Stats.EquationCount, doc.Stats.EdgeCount, doc.Stats.FEEDSINTO,
		doc.Stats.SharedParam, doc.Stats.ProblemGroupEdges, doc.Stats.UnitsResolved, doc.Stats.RequiresDataFileCount)

	eq := map[string]*EquationNode{}
	for i := range doc.Equations {
		eq[doc.Equations[i].FuncName] = &doc.Equations[i]
	}

	// bragg: formula is CODE-DERIVED (contains the param + np.sin), not docstring prose.
	b := eq["bragg_law_wavelength"]
	if b == nil {
		t.Fatal("bragg_law_wavelength missing")
	}
	if !strings.Contains(b.Formula, "d_spacing") || !strings.Contains(b.Formula, "sin") {
		t.Errorf("bragg formula not code-derived: %q", b.Formula)
	}
	if b.ReturnQuantityKind != "length" || b.ReturnUnit != "m" {
		t.Errorf("bragg return typing: unit=%q kind=%q", b.ReturnUnit, b.ReturnQuantityKind)
	}

	// the C16 golden targets must parse with clean (identifier) param names.
	for _, name := range []string{"riemann_curvature_tensor", "chern_number_hall_conductance"} {
		f := eq[name]
		if f == nil {
			t.Logf("note: %s not in corpus (skipping)", name)
			continue
		}
		for _, p := range f.Params {
			if !reIdent.MatchString(p.Name) {
				t.Errorf("%s: phantom param %q", name, p.Name)
			}
		}
		t.Logf("%s: %d params, formula_kind=%s", name, len(f.Params), f.FormulaKind)
	}

	// cooling fn carries the external-table dependency [C19].
	if c := eq["radiative_cooling_rate"]; c != nil {
		if len(c.RequiresDataFile) == 0 {
			t.Errorf("radiative_cooling_rate missing requires_data_file")
		}
	}

	// edge integrity: no FEEDS_INTO self-loops, no duplicate edges [C10].
	seen := map[string]bool{}
	for _, e := range doc.Edges {
		if e.EdgeType == "FEEDS_INTO" && e.From == e.To {
			t.Errorf("FEEDS_INTO self-loop: %s", e.From)
		}
		k := e.EdgeType + "|" + e.From + "|" + e.To
		if seen[k] {
			t.Errorf("duplicate edge: %s", k)
		}
		seen[k] = true
	}

	// determinism: a second build yields identical equations + edges (sorted).
	doc2, err := BuildDocument(corpusPath(t), unitsPath(t), "")
	if err != nil {
		t.Fatalf("build2: %v", err)
	}
	e1, _ := json.Marshal(doc.Edges)
	e2, _ := json.Marshal(doc2.Edges)
	if string(e1) != string(e2) {
		t.Errorf("edges non-deterministic across builds")
	}
	q1, _ := json.Marshal(doc.Equations)
	q2, _ := json.Marshal(doc2.Equations)
	if string(q1) != string(q2) {
		t.Errorf("equations non-deterministic across builds")
	}
}
