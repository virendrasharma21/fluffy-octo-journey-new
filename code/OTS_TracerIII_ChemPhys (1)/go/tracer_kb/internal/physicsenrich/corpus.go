package physicsenrich

import (
	"encoding/json"
	"fmt"
	"os"
)

// LoadIR reads and unmarshals finance_graph_ir.json.
func LoadIR(path string) (*IR, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("enrich ir: read %q: %w", path, err)
	}
	var ir IR
	if err := json.Unmarshal(raw, &ir); err != nil {
		return nil, fmt.Errorf("enrich ir: json %q: %w", path, err)
	}
	return &ir, nil
}

// BuildEquationMap returns func_name → *Equation for O(1) lookup.
func BuildEquationMap(ir *IR) map[string]*Equation {
	if ir == nil {
		return nil
	}
	m := make(map[string]*Equation, len(ir.Equations))
	for i := range ir.Equations {
		e := &ir.Equations[i]
		m[e.FuncName] = e
	}
	return m
}

// BuildParamIndex returns param_key → all ParameterNodes with that key.
// This is the collision index: param_key "t" maps to 68 nodes.
func BuildParamIndex(ir *IR) map[string][]*ParameterNode {
	if ir == nil {
		return nil
	}
	m := make(map[string][]*ParameterNode, 256)
	for i := range ir.ParameterNodes {
		n := &ir.ParameterNodes[i]
		m[n.ParamKey] = append(m[n.ParamKey], n)
	}
	return m
}

// CandidateLeaves returns param_keys that never appear as an equation func_name.
func CandidateLeaves(ir *IR) []string {
	if ir == nil {
		return nil
	}
	funcNames := make(map[string]bool, len(ir.Equations))
	for i := range ir.Equations {
		funcNames[ir.Equations[i].FuncName] = true
	}
	keySet := make(map[string]bool, len(ir.ParameterNodes))
	for i := range ir.ParameterNodes {
		keySet[ir.ParameterNodes[i].ParamKey] = true
	}
	leaves := make([]string, 0)
	for k := range keySet {
		if !funcNames[k] {
			leaves = append(leaves, k)
		}
	}
	return leaves
}

// FeedsIntoEdges filters the IR edge list to FEEDS_INTO edges only.
func FeedsIntoEdges(ir *IR) []Edge {
	if ir == nil {
		return nil
	}
	out := make([]Edge, 0, ir.Stats.FeedsIntoCount)
	for _, e := range ir.Edges {
		if e.EdgeType == "FEEDS_INTO" {
			out = append(out, e)
		}
	}
	return out
}
