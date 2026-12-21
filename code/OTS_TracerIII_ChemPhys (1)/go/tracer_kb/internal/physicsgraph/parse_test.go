package physicsgraph

import (
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

func corpusPath(t *testing.T) string {
	if p := os.Getenv("PHYS_CORPUS"); p != "" {
		return p
	}
	// package dir -> repo root is four levels up
	p := filepath.Join("..", "..", "..", "..", "data", "File", "physics_functions_01-06-2026.py")
	if _, err := os.Stat(p); err != nil {
		t.Skipf("corpus not found at %s: %v", p, err)
	}
	return p
}

var reIdent = regexp.MustCompile(`^[A-Za-z_]\w*$`)

func TestParseCorpus(t *testing.T) {
	fns, err := ParsePhysicsPyFunctions(corpusPath(t))
	if err != nil {
		t.Fatalf("parse: %v", err)
	}
	if len(fns) < 3100 {
		t.Fatalf("expected >=3100 functions, got %d", len(fns))
	}
	t.Logf("parsed %d functions", len(fns))

	byName := map[string]*ParsedPhysicsFunction{}
	for i := range fns {
		byName[fns[i].Name] = &fns[i]
	}

	// C16: NO phantom param names anywhere (every param name a valid identifier).
	phantom := 0
	tupleDefault := 0
	multiSig := 0
	withDpogm := 0
	withDecorator := 0
	for i := range fns {
		fn := &fns[i]
		if !reIdent.MatchString(fn.Name) {
			t.Errorf("phantom func name %q", fn.Name)
		}
		for _, p := range fn.Params {
			if !reIdent.MatchString(p.Name) {
				phantom++
				if phantom <= 10 {
					t.Errorf("phantom param %q in %s", p.Name, fn.Name)
				}
			}
			if p.HasDefault && (strings.ContainsAny(p.Default, "([{")) {
				tupleDefault++
			}
		}
		if len(fn.ProblemGroups) > 0 {
			withDpogm++
		}
		for _, d := range fn.Decorators {
			if strings.HasPrefix(d, "@enforce_units") {
				withDecorator++
				break
			}
		}
	}
	if phantom > 0 {
		t.Errorf("found %d phantom param names (C16 regression)", phantom)
	}
	t.Logf("tuple/bracket defaults=%d  dpogm=%d  @enforce_units=%d", tupleDefault, withDpogm, withDecorator)
	_ = multiSig

	// Spot check: bragg_law_wavelength
	b, ok := byName["bragg_law_wavelength"]
	if !ok {
		t.Fatal("bragg_law_wavelength missing")
	}
	gotParams := []string{}
	for _, p := range b.Params {
		gotParams = append(gotParams, p.Name)
	}
	if strings.Join(gotParams, ",") != "d_spacing,theta,n" {
		t.Errorf("bragg params = %v, want d_spacing,theta,n", gotParams)
	}
	var nParam *PyParam
	for i := range b.Params {
		if b.Params[i].Name == "n" {
			nParam = &b.Params[i]
		}
	}
	if nParam == nil || !nParam.HasDefault || nParam.Default != "1" {
		t.Errorf("bragg n default: %+v (want HasDefault, Default=1)", nParam)
	}
	if len(b.YAsX) != 2 || b.YAsX[0] != "structure_factor_fcc" {
		t.Errorf("bragg y_as_x = %v", b.YAsX)
	}
	if len(b.ProblemGroups) == 0 {
		t.Errorf("bragg dpogm empty")
	}
	if !strings.Contains(b.DynamicalUses, "XRD") && !strings.Contains(b.DynamicalUses, "diffrac") {
		t.Errorf("bragg dynamical_uses looks wrong: %.80q", b.DynamicalUses)
	}
	if b.Function == "" {
		t.Errorf("bragg function narrative empty")
	}

	// dpogm theme labels with internal ':' and ',' must survive intact.
	for theme := range b.ProblemGroups {
		if strings.Contains(theme, "Bragg") && strings.Contains(theme, ":") {
			t.Logf("dpogm theme parsed with internal colon OK: %.60q -> %d members", theme, len(b.ProblemGroups[theme]))
		}
	}
}
