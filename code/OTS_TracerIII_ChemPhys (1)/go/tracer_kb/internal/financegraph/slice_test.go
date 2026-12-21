package financegraph

import (
	"path/filepath"
	"testing"
)

func TestSliceFromDocument_chain(t *testing.T) {
	doc := &Document{
		SchemaVersion: SchemaVersion,
		SourcePy:      "t.py",
		Equations: []EquationNode{
			{ID: "py://t.py#a", FuncName: "a", Domain: "D1"},
			{ID: "py://t.py#b", FuncName: "b", Domain: "D1"},
			{ID: "py://t.py#c", FuncName: "c", Domain: "D2"},
		},
		Edges: []TypedEdge{
			{From: "py://t.py#a", To: "py://t.py#b", EdgeType: "FEEDS_INTO"},
		},
		Layers: []Layer{{LayerID: "d1", Domain: "D1", Members: []string{"py://t.py#a", "py://t.py#b"}}},
	}
	spec := SliceSpec{
		SeedFuncNames:     []string{"a"},
		MaxNodes:          10,
		FollowFEEDSINTO:   true,
		FollowSHAREDInput: false,
	}
	b, err := SliceFromDocument(doc, spec)
	if err != nil {
		t.Fatal(err)
	}
	if len(b.NodeIDs) != 2 {
		t.Fatalf("expected 2 nodes, got %d", len(b.NodeIDs))
	}
	if len(b.Edges) != 1 {
		t.Fatalf("expected 1 induced edge, got %d", len(b.Edges))
	}
}

func TestBuildDocument_smoke(t *testing.T) {
	// Repo-relative: ../../.. from internal/financegraph = repo root
	root := filepath.Join("..", "..", "..", "..")
	py := filepath.Join(root, "data", "File", "financial_functions_03-04-2026_1 (4).py")
	doc, err := BuildDocument(py, "")
	if err != nil {
		t.Skip("corpus file missing:", err)
	}
	if doc.Stats.EquationCount < 10 {
		t.Fatalf("unexpected equation count %d", doc.Stats.EquationCount)
	}
	if doc.Stats.FEEDSINTO < 1 {
		t.Fatalf("expected some FEEDS_INTO edges")
	}
	if doc.Stats.ParameterNodeCount < 1 {
		t.Fatalf("expected parameter nodes")
	}
	if doc.Stats.UsesParameterEdgeCount != doc.Stats.ParameterNodeCount {
		t.Fatalf("USES_PARAMETER count %d should match parameter nodes %d",
			doc.Stats.UsesParameterEdgeCount, doc.Stats.ParameterNodeCount)
	}
}
