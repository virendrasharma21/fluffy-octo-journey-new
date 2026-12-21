package main

import (
	"strings"
	"testing"

	"tracer-iii/orchestrator/tracer_kb/internal/ingestion"
)

func TestSanitizeSourceName(t *testing.T) {
	if g, w := sanitizeSourceName("pv_fv_rate  "), "pv_fv_rate"; g != w {
		t.Fatalf("got %q want %q", g, w)
	}
	if sanitizeSourceName("   ") != "unnamed_equation" {
		t.Fatal("empty should default")
	}
}

func TestTruncateRunes(t *testing.T) {
	s := "αβγδε"
	// max is total runes in output (ellipsis counts as one).
	if truncateRunes(s, 4) != "αβγ…" {
		t.Fatalf("got %q", truncateRunes(s, 4))
	}
}

func TestEquationCardText_hasDefinitionSection(t *testing.T) {
	text := equationCardText(ingestion.ParsedPyFunction{
		Name:       "foo",
		Domain:     "lending",
		Function:   "Computes X from Y.",
		ReturnDesc: "scalar",
		Params:     []ingestion.PyParam{{Name: "r", Desc: "rate"}},
		BodyLines:  []string{"return 1"},
		StartLine:  42,
	})
	if !strings.Contains(text, "DEFINITION") || !strings.Contains(text, "Computes X from Y.") {
		t.Fatalf("missing definition block: %q", text)
	}
}
