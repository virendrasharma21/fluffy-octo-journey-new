package physicsenrich

import (
	"fmt"
	"sort"
	"strings"
)

// ─── Union-find ──────────────────────────────────────────────────────────────

// UnionFind is a disjoint-set structure for parameter-key merging.
type UnionFind struct {
	parent map[string]string
	rank   map[string]int
}

// NewUnionFind constructs an empty union-find.
func NewUnionFind() *UnionFind {
	return &UnionFind{parent: make(map[string]string), rank: make(map[string]int)}
}

// Find returns the representative for x with path compression.
func (uf *UnionFind) Find(x string) string {
	if _, ok := uf.parent[x]; !ok {
		uf.parent[x] = x
		uf.rank[x] = 0
	}
	if uf.parent[x] != x {
		uf.parent[x] = uf.Find(uf.parent[x])
	}
	return uf.parent[x]
}

// Union merges the sets containing a and b (union by rank).
func (uf *UnionFind) Union(a, b string) {
	ra, rb := uf.Find(a), uf.Find(b)
	if ra == rb {
		return
	}
	if uf.rank[ra] < uf.rank[rb] {
		ra, rb = rb, ra
	}
	uf.parent[rb] = ra
	if uf.rank[ra] == uf.rank[rb] {
		uf.rank[ra]++
	}
}

// Components returns each disjoint set as a sorted slice of keys.
func (uf *UnionFind) Components() [][]string {
	groups := make(map[string][]string)
	for k := range uf.parent {
		r := uf.Find(k)
		groups[r] = append(groups[r], k)
	}
	comps := make([][]string, 0, len(groups))
	for _, g := range groups {
		sort.Strings(g)
		comps = append(comps, g)
	}
	sort.Slice(comps, func(i, j int) bool { return comps[i][0] < comps[j][0] })
	return comps
}

// ─── Helpers ─────────────────────────────────────────────────────────────────

func paramMemberKey(funcName, paramName string) string { return funcName + "|" + paramName }

func parseMemberKey(k string) (funcName, paramName string, ok bool) {
	i := strings.IndexByte(k, '|')
	if i <= 0 || i == len(k)-1 {
		return "", "", false
	}
	return k[:i], k[i+1:], true
}

func mostCommon(counts map[string]int) string {
	var best string
	var bestN int
	for s, n := range counts {
		if n > bestN || (n == bestN && s < best) {
			best, bestN = s, n
		}
	}
	return best
}

func slugify(s string) string {
	var b strings.Builder
	lastDash := false
	for _, r := range strings.ToLower(s) {
		if (r >= 'a' && r <= 'z') || (r >= '0' && r <= '9') {
			b.WriteRune(r)
			lastDash = false
		} else {
			if !lastDash && b.Len() > 0 {
				b.WriteByte('-')
				lastDash = true
			}
		}
	}
	out := strings.Trim(b.String(), "-")
	if out == "" {
		return "x"
	}
	return out
}

// ─── Merge ───────────────────────────────────────────────────────────────────

// Merge flattens batch results, clusters variables via union-find, computes
// orbit levels, assembles DAG edges, and returns the final VariableEnrichment.
func Merge(ir *IR, allResults map[string][]Pass1Result, meta OutputMeta) *VariableEnrichment {
	// 1. Flatten to funcName → Pass1Result
	funcResults := make(map[string]Pass1Result)
	for _, results := range allResults {
		for _, r := range results {
			funcResults[r.FunctionName] = r
		}
	}

	// 2. Union-find by canonical_name[0] + economic_type
	uf := NewUnionFind()
	for fname, res := range funcResults {
		for pname := range res.Params {
			uf.Find(paramMemberKey(fname, pname))
		}
	}
	byCanon := make(map[string][]string)
	for fname, res := range funcResults {
		for pname, pe := range res.Params {
			if len(pe.CanonicalNames) == 0 || pe.EconomicType == "" {
				continue
			}
			canon := pe.CanonicalNames[0] + "|" + pe.EconomicType
			byCanon[canon] = append(byCanon[canon], paramMemberKey(fname, pname))
		}
	}
	for _, keys := range byCanon {
		if len(keys) < 2 {
			continue
		}
		for i := 1; i < len(keys); i++ {
			uf.Union(keys[0], keys[i])
		}
	}

	// 3. Build candidate set from IR func names for leaf/derived classification
	irFuncNames := make(map[string]bool, len(ir.Equations))
	for i := range ir.Equations {
		irFuncNames[ir.Equations[i].FuncName] = true
	}

	// 4. Build VariableCandidates from components
	comps := uf.Components()
	usedSlug := make(map[string]int)
	keyToCandID := make(map[string]string, len(comps)*4)
	candidates := make([]VariableCandidate, 0, len(comps))

	for _, members := range comps {
		aliasSet := make(map[string]bool)
		funcSet := make(map[string]bool)
		canonCounts := make(map[string]int)
		sourceCounts := make(map[string]int)
		econCounts := make(map[string]int)

		for _, k := range members {
			fname, pname, ok := parseMemberKey(k)
			if !ok {
				continue
			}
			if !aliasSet[pname] {
				aliasSet[pname] = true
			}
			if !funcSet[fname] {
				funcSet[fname] = true
			}
			if res, ok := funcResults[fname]; ok {
				if pe, ok := res.Params[pname]; ok {
					if len(pe.CanonicalNames) > 0 {
						canonCounts[pe.CanonicalNames[0]]++
					}
					if pe.SourceType != "" {
						sourceCounts[pe.SourceType]++
					}
					if pe.EconomicType != "" {
						econCounts[pe.EconomicType]++
					}
				}
			}
		}

		aliases := sortedKeys(aliasSet)
		boundFuncs := sortedKeys(funcSet)
		canonName := mostCommon(canonCounts)
		if canonName == "" && len(aliases) > 0 {
			canonName = aliases[0]
		}

		isLeaf := true
		for _, alias := range aliases {
			if irFuncNames[alias] {
				isLeaf = false
				break
			}
		}

		base := slugify(canonName)
		usedSlug[base]++
		n := usedSlug[base]
		candidateID := "var:" + base
		if n > 1 {
			candidateID = fmt.Sprintf("var:%s-%d", base, n)
		}

		for _, k := range members {
			keyToCandID[k] = candidateID
		}
		candidates = append(candidates, VariableCandidate{
			CandidateID:      candidateID,
			CanonicalName:    canonName,
			SourceType:       mostCommon(sourceCounts),
			EconomicType:     mostCommon(econCounts),
			Aliases:          aliases,
			BoundToFunctions: boundFuncs,
			Leaf:             isLeaf,
		})
	}

	// 5. Attach defining equations for derived variables.
	attachDefiningEquations(candidates, ir)

	// 6. Compute orbit levels (iterate to fixed point, max 256)
	computeOrbits(candidates, keyToCandID, funcResults)

	// 6. Build DAG edges from IR FEEDS_INTO
	dagEdges := make([]DAGEdge, 0, ir.Stats.FeedsIntoCount)
	for _, e := range ir.Edges {
		if e.EdgeType != "FEEDS_INTO" {
			continue
		}
		from := funcNameFromURI(e.From)
		to := funcNameFromURI(e.To)
		dagEdges = append(dagEdges, DAGEdge{From: from, To: to, ViaFunction: from})
	}

	// 7. Orbit histogram
	orbitCounts := make(map[string]int)
	for _, c := range candidates {
		orbitCounts[fmt.Sprintf("%d", c.Orbit)]++
	}

	return &VariableEnrichment{
		Metadata:           meta,
		Functions:          funcResults,
		VariableCandidates: candidates,
		VariableDAG:        DAGOutput{Edges: dagEdges, OrbitCounts: orbitCounts},
	}
}

// attachDefiningEquations populates DefiningEquations for each variable candidate
// whose aliases include one or more function names from the IR.
func attachDefiningEquations(candidates []VariableCandidate, ir *IR) {
	eqByName := make(map[string]*Equation, len(ir.Equations))
	for i := range ir.Equations {
		eqByName[ir.Equations[i].FuncName] = &ir.Equations[i]
	}
	for i := range candidates {
		c := &candidates[i]
		for _, alias := range c.Aliases {
			eq, ok := eqByName[alias]
			if !ok {
				continue
			}
			formula := eq.Formula
			if formula == "" {
				formula = eq.ReturnDescription
			}
			if formula == "" {
				formula = eq.Description
			}
			if c.DefiningEquations == nil {
				c.DefiningEquations = make(map[string]DefiningEquation)
			}
			c.DefiningEquations[alias] = DefiningEquation{
				Formula:           formula,
				ReturnDescription: eq.ReturnDescription,
				Description:       eq.Description,
				ComputationSteps:  eq.ComputationSteps,
				Domain:            eq.Domain,
			}
		}
	}
}

// computeOrbits assigns orbit levels to variable candidates.
// Leaves are orbit 0; a derived variable's orbit = max(input orbits) + 1.
// Iterates until stable (≤ 256 passes).
func computeOrbits(
	candidates []VariableCandidate,
	keyToCandID map[string]string,
	funcResults map[string]Pass1Result,
) {
	idToIdx := make(map[string]int, len(candidates))
	for i := range candidates {
		idToIdx[candidates[i].CandidateID] = i
	}
	orbs := make([]int, len(candidates))

	for step := 0; step < 256; step++ {
		changed := false
		// Compute per-function output orbit = max(input param orbits) + 1
		fOrbit := make(map[string]int, len(funcResults))
		for fname, res := range funcResults {
			maxP := 0
			for pname := range res.Params {
				k := paramMemberKey(fname, pname)
				cid, ok := keyToCandID[k]
				if !ok {
					continue
				}
				idx := idToIdx[cid]
				if orbs[idx] > maxP {
					maxP = orbs[idx]
				}
			}
			fOrbit[fname] = maxP + 1
		}
		for i := range candidates {
			if candidates[i].Leaf {
				if orbs[i] != 0 {
					orbs[i] = 0
					changed = true
				}
				continue
			}
			maxO := 0
			for _, f := range candidates[i].BoundToFunctions {
				if fo := fOrbit[f]; fo > maxO {
					maxO = fo
				}
			}
			if maxO > orbs[i] {
				orbs[i] = maxO
				changed = true
			}
		}
		if !changed {
			break
		}
	}
	for i := range candidates {
		candidates[i].Orbit = orbs[i]
	}
}

// sortedKeys returns the keys of a bool-valued set in sorted order.
func sortedKeys(m map[string]bool) []string {
	out := make([]string, 0, len(m))
	for k := range m {
		out = append(out, k)
	}
	sort.Strings(out)
	return out
}
