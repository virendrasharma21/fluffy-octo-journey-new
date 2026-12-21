package physicsgraph

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"time"
	"unicode"
)

// SchemaVersion is bumped when the JSON contract changes.
const SchemaVersion = "physics-1.0.0"

// sharedInputMaxFanout caps SHARED_INPUT: a param shared by more functions than
// this is ubiquitous (T, r, x, ...) and links are noise that would create
// artificial centrality hubs, so it is skipped. Author-curated PROBLEM_GROUP
// edges carry the real relatedness signal. SHARED_INPUT uses a STAR (not the
// finance clique) so total edges stay O(membership), not O(membership^2) --
// essential at 3127 functions.
const sharedInputMaxFanout = 25

// Document is the canonical physics IR (consumed by Rust analyze, the Go
// constraint-graph builder, and the TS viewer).
type Document struct {
	SchemaVersion  string                `json:"schema_version"`
	SourcePy       string                `json:"source_py"`
	UnitsFrom      string                `json:"units_from,omitempty"`
	EnrichedFrom   string                `json:"enriched_from,omitempty"`
	GeneratedAt    string                `json:"generated_at"`
	Equations      []EquationNode        `json:"equations"`
	Edges          []TypedEdge           `json:"edges"`
	Layers         []Layer               `json:"layers"`
	ProblemGroups  []ProblemGroupCluster `json:"problem_groups,omitempty"`
	ParameterNodes []VariableBinding     `json:"parameter_nodes"`
	Stats          BuildStats            `json:"stats"`
}

// EquationNode is one callable physics unit (maps to PROCEDURE_STEP / equation).
type EquationNode struct {
	ID                   string              `json:"id"`
	FuncName             string              `json:"func_name"`
	HumanName            string              `json:"human_name"`
	Domain               string              `json:"domain"`
	SubDomain            string              `json:"sub_domain"`
	Description          string              `json:"description,omitempty"`
	Formula              string              `json:"formula"`
	FormulaKind          string              `json:"formula_kind,omitempty"` // scalar|tuple|dict|branched|non_closed_form|none
	ReturnDescription    string              `json:"return_description,omitempty"`
	ReturnUnit           string              `json:"return_unit,omitempty"`
	ReturnUnits          map[string]string   `json:"return_units,omitempty"` // per-output-path units (dict/tuple returns); the GT builder stamps each leaf with its own unit instead of broadcasting ReturnUnit
	ReturnQuantityKind   string              `json:"return_quantity_kind,omitempty"`
	Outputs              []OutputComponent   `json:"outputs,omitempty"` // multi-output components [B2]
	Params               []Param             `json:"params"`
	YAsX                 []string            `json:"y_as_x"`
	DynamicalUses        string              `json:"dynamical_uses,omitempty"`
	ProblemGroupThemes   []string            `json:"problem_group_themes,omitempty"`
	FunctionDocstring    string              `json:"function_docstring,omitempty"`    // NEW: docstring function: field
	ProblemGroupMembers  map[string][]string `json:"problem_group_members,omitempty"` // NEW: theme -> co-member func_names (incl self)
	RequiresDataFile     []string            `json:"requires_data_file,omitempty"`    // external-table dep [C19]
	StartLine            int                 `json:"start_line"`
	ComputationSteps     []string            `json:"computation_steps,omitempty"`
	ImplementationPython string              `json:"implementation_python,omitempty"`
	Enrich               *EnrichmentFields   `json:"enrichment,omitempty"`
}

// Param is a Python parameter, now SI-unit/dimension/quantity-kind typed.
type Param struct {
	Name         string    `json:"name"`
	Desc         string    `json:"desc,omitempty"`
	Definition   string    `json:"definition"`
	Unit         string    `json:"unit,omitempty"`
	Dimension    []float64 `json:"dimension,omitempty"`
	QuantityKind string    `json:"quantity_kind,omitempty"`
	HasDefault   bool      `json:"has_default,omitempty"`
	Default      string    `json:"default,omitempty"`
}

// VariableBinding is one parameter surfaced as a typed IR variable.
type VariableBinding struct {
	ID           string    `json:"id"`
	EquationID   string    `json:"equation_id"`
	FuncName     string    `json:"func_name"`
	ParamName    string    `json:"param_name"`
	ParamKey     string    `json:"param_key"`
	Definition   string    `json:"definition"`
	DocDesc      string    `json:"doc_desc,omitempty"`
	Unit         string    `json:"unit,omitempty"`
	Dimension    []float64 `json:"dimension,omitempty"`
	QuantityKind string    `json:"quantity_kind,omitempty"`
}

// TypedEdge: FEEDS_INTO (y_as_x data-flow), SHARED_INPUT (shared param_key, star),
// PROBLEM_GROUP (dpogm theme co-membership), USES_PARAMETER (eq -> param node).
type TypedEdge struct {
	From     string `json:"from"`
	To       string `json:"to"`
	EdgeType string `json:"edge_type"`
}

// Layer groups equations by domain + subdomain.
type Layer struct {
	LayerID   string   `json:"layer_id"`
	Domain    string   `json:"domain"`
	SubDomain string   `json:"sub_domain"`
	Members   []string `json:"members"`
}

// ProblemGroupCluster is one dpogm theme and its equation members.
type ProblemGroupCluster struct {
	Theme   string   `json:"theme"`
	Members []string `json:"members"`
}

// EnrichmentFields overlays enrichment when an enriched_graph.json is merged.
type EnrichmentFields struct {
	FormalDefinition string `json:"formal_definition,omitempty"`
	UseCase          string `json:"use_case,omitempty"`
	ReviewStatus     string `json:"review_status,omitempty"`
	CommonErrors     string `json:"common_errors,omitempty"`
	ExceptionCases   string `json:"exception_cases,omitempty"`
}

// BuildStats summarizes graph integrity signals.
type BuildStats struct {
	EquationCount           int `json:"equation_count"`
	ParameterNodeCount      int `json:"parameter_node_count"`
	EdgeCount               int `json:"edge_count"`
	FEEDSINTO               int `json:"feeds_into_count"`
	SharedParam             int `json:"shared_param_count"`
	ProblemGroupEdges       int `json:"problem_group_edge_count"`
	UsesParameterEdgeCount  int `json:"uses_parameter_edge_count"`
	DanglingYAsX            int `json:"dangling_y_as_x"`
	SelfLoopYAsXSkipped     int `json:"self_loop_y_as_x_skipped"`
	ReversePairsBroken      int `json:"feeds_into_reverse_pairs_broken"`
	UbiquitousParamsSkipped int `json:"ubiquitous_params_skipped"`
	UnitsResolved           int `json:"units_resolved"`
	RequiresDataFileCount   int `json:"requires_data_file_count"`
}

type enrichedFile struct {
	Equations []struct {
		FuncName         string `json:"func_name"`
		FormalDefinition string `json:"formal_definition"`
		UseCase          string `json:"use_case"`
		ReviewStatus     string `json:"review_status"`
		CommonErrors     string `json:"common_errors"`
		ExceptionCases   string `json:"exception_cases"`
	} `json:"equations"`
}

// BuildDocument parses pyPath, joins the F0 units sidecar (unitsPath), optionally
// merges enrichedJSONPath, and returns a deterministic Document.
func BuildDocument(pyPath, unitsPath, enrichedJSONPath string) (*Document, error) {
	fns, err := ParsePhysicsPyFunctions(pyPath)
	if err != nil {
		return nil, err
	}
	if len(fns) == 0 {
		return nil, fmt.Errorf("physicsgraph: zero functions parsed from %s", pyPath)
	}

	um, err := LoadUnitMetadata(unitsPath)
	if err != nil {
		return nil, err
	}

	enrichByName, enrichedFrom, err := loadEnriched(enrichedJSONPath)
	if err != nil {
		return nil, err
	}

	base := filepath.Base(pyPath)
	byFunc := make(map[string]int, len(fns))
	for i := range fns {
		byFunc[fns[i].Name] = i
	}

	unitsResolved := 0
	rdfCount := 0
	eqs := make([]EquationNode, 0, len(fns))
	for i := range fns {
		fn := &fns[i]
		id := equationID(base, fn.Name)
		human := snakeToTitle(fn.Name)
		formula, fkind, outputs := resolveReturnFormula(fn.BodyLines)
		if formula == "" {
			if formula = fn.ReturnDesc; formula == "" {
				formula = fn.Function
			}
		}
		fu, hasU := um.forFunc(fn.Name)

		params := make([]Param, 0, len(fn.Params))
		for _, p := range fn.Params {
			pp := Param{
				Name:       p.Name,
				Desc:       p.Desc,
				Definition: buildParamDefinition(p.Name, p.Desc, fn.Name, human, formula),
				HasDefault: p.HasDefault,
				Default:    p.Default,
			}
			if hasU {
				if ui, ok := fu.Params[p.Name]; ok {
					pp.Unit, pp.Dimension, pp.QuantityKind = ui.Unit, ui.Dim7, ui.QuantityKind
					if ui.OK {
						unitsResolved++
					}
				}
			}
			params = append(params, pp)
		}

		node := EquationNode{
			ID:                   id,
			FuncName:             fn.Name,
			HumanName:            human,
			Domain:               fn.Domain,
			SubDomain:            fn.SubDomain,
			Description:          fn.Function,
			Formula:              formula,
			FormulaKind:          fkind,
			ReturnDescription:    fn.ReturnDesc,
			Outputs:              outputs,
			Params:               params,
			YAsX:                 append([]string(nil), fn.YAsX...),
			DynamicalUses:        fn.DynamicalUses,
			StartLine:            fn.StartLine,
			ComputationSteps:     extractComputationSteps(fn.BodyLines),
			ImplementationPython: strings.Join(fn.BodyLines, "\n"),
			FunctionDocstring:    fn.Function,
		}
		if len(fn.ProblemGroups) > 0 {
			themes := make([]string, 0, len(fn.ProblemGroups))
			members := make(map[string][]string, len(fn.ProblemGroups))
			for th, comembers := range fn.ProblemGroups {
				themes = append(themes, th)
				set := map[string]bool{fn.Name: true}
				for _, m := range comembers {
					if _, ok := byFunc[m]; ok { // keep only members that resolve to real funcs
						set[m] = true
					}
				}
				ms := make([]string, 0, len(set))
				for m := range set {
					ms = append(ms, m)
				}
				sort.Strings(ms)
				members[th] = ms
			}
			sort.Strings(themes)
			node.ProblemGroupThemes = themes
			node.ProblemGroupMembers = members
		}
		if hasU {
			if fu.Return != nil {
				node.ReturnUnit = fu.Return.Unit
				node.ReturnQuantityKind = fu.Return.QuantityKind
			}
			if len(fu.ReturnUnits) > 0 {
				ru := make(map[string]string, len(fu.ReturnUnits))
				for k, ui := range fu.ReturnUnits {
					if ui != nil {
						ru[k] = ui.Unit
					} else {
						ru[k] = "" // non-dimensional output (e.g. a boolean flag)
					}
				}
				node.ReturnUnits = ru
			}
			if len(fu.RequiresDataFile) > 0 {
				node.RequiresDataFile = append([]string(nil), fu.RequiresDataFile...)
				rdfCount++
			}
		}
		if ef, ok := enrichByName[fn.Name]; ok && enrichmentNonEmpty(ef) {
			e := ef
			node.Enrich = &e
		}
		eqs = append(eqs, node)
	}

	var edges []TypedEdge
	feedsN, dangling, selfLoops, reverseBroken := addFeedsIntoEdges(&edges, fns, base, byFunc)
	sharedN, ubiqSkipped := addSharedParamEdges(&edges, eqs)
	pgClusters, pgEdges := addProblemGroupEdges(&edges, fns, base, byFunc)
	paramNodes := buildVariableBindings(eqs)
	usesN := addUsesParameterEdges(&edges, paramNodes)
	layers := buildLayers(eqs)
	sortEdges(edges)

	return &Document{
		SchemaVersion:  SchemaVersion,
		SourcePy:       pyPath,
		UnitsFrom:      unitsPath,
		EnrichedFrom:   enrichedFrom,
		GeneratedAt:    time.Now().UTC().Format(time.RFC3339),
		Equations:      eqs,
		Edges:          edges,
		Layers:         layers,
		ProblemGroups:  pgClusters,
		ParameterNodes: paramNodes,
		Stats: BuildStats{
			EquationCount:           len(eqs),
			ParameterNodeCount:      len(paramNodes),
			EdgeCount:               len(edges),
			FEEDSINTO:               feedsN,
			SharedParam:             sharedN,
			ProblemGroupEdges:       pgEdges,
			UsesParameterEdgeCount:  usesN,
			DanglingYAsX:            dangling,
			SelfLoopYAsXSkipped:     selfLoops,
			ReversePairsBroken:      reverseBroken,
			UbiquitousParamsSkipped: ubiqSkipped,
			UnitsResolved:           unitsResolved,
			RequiresDataFileCount:   rdfCount,
		},
	}, nil
}

func loadEnriched(path string) (map[string]EnrichmentFields, string, error) {
	out := map[string]EnrichmentFields{}
	if path == "" {
		return out, "", nil
	}
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, "", fmt.Errorf("physicsgraph: read enriched: %w", err)
	}
	var ef enrichedFile
	if err := json.Unmarshal(raw, &ef); err != nil {
		return nil, "", fmt.Errorf("physicsgraph: enriched json: %w", err)
	}
	for _, e := range ef.Equations {
		if e.FuncName == "" {
			continue
		}
		out[e.FuncName] = EnrichmentFields{
			FormalDefinition: e.FormalDefinition,
			UseCase:          e.UseCase,
			ReviewStatus:     e.ReviewStatus,
			CommonErrors:     e.CommonErrors,
			ExceptionCases:   e.ExceptionCases,
		}
	}
	return out, path, nil
}

func buildParamDefinition(paramName, docDesc, funcName, humanName, formula string) string {
	if d := strings.TrimSpace(docDesc); d != "" {
		return d
	}
	if f := strings.TrimSpace(formula); f != "" {
		return fmt.Sprintf("Parameter %q for %s (`%s`). Context: %s", paramName, humanName, funcName, oneLine(f))
	}
	return fmt.Sprintf("Parameter %q for %s (`%s`).", paramName, humanName, funcName)
}

func buildVariableBindings(eqs []EquationNode) []VariableBinding {
	out := make([]VariableBinding, 0)
	for i := range eqs {
		eq := &eqs[i]
		seen := map[string]bool{}
		for _, p := range eq.Params {
			k := paramKey(p.Name)
			if k == "" || k == "self" || seen[k] {
				continue
			}
			seen[k] = true
			out = append(out, VariableBinding{
				ID:           fmt.Sprintf("%s::param:%s", eq.ID, k),
				EquationID:   eq.ID,
				FuncName:     eq.FuncName,
				ParamName:    p.Name,
				ParamKey:     k,
				Definition:   p.Definition,
				DocDesc:      p.Desc,
				Unit:         p.Unit,
				Dimension:    p.Dimension,
				QuantityKind: p.QuantityKind,
			})
		}
	}
	return out
}

func enrichmentNonEmpty(e EnrichmentFields) bool {
	return e.FormalDefinition != "" || e.UseCase != "" || e.ReviewStatus != "" ||
		e.CommonErrors != "" || e.ExceptionCases != ""
}

func extractComputationSteps(lines []string) []string {
	const maxSteps = 64
	var out []string
	for _, line := range lines {
		t := strings.TrimSpace(line)
		if t == "" || strings.HasPrefix(t, "#") {
			continue
		}
		if strings.HasPrefix(t, "def ") || strings.HasPrefix(t, "import ") || strings.HasPrefix(t, "from ") {
			continue
		}
		out = append(out, t)
		if len(out) >= maxSteps {
			break
		}
	}
	return out
}

func equationID(sourceBase, funcName string) string {
	return fmt.Sprintf("py://%s#%s", sourceBase, funcName)
}

func countEdgeType(edges []TypedEdge, t string) int {
	n := 0
	for i := range edges {
		if edges[i].EdgeType == t {
			n++
		}
	}
	return n
}

// paramKey normalizes parameter names for SHARED_INPUT discovery. Fixes the
// finance **kwargs quirk by stripping all leading '*'.
func paramKey(name string) string {
	s := strings.TrimSpace(strings.ToLower(name))
	s = strings.TrimLeft(s, "*")
	return s
}

func addUsesParameterEdges(edges *[]TypedEdge, bindings []VariableBinding) int {
	n := 0
	for i := range bindings {
		*edges = append(*edges, TypedEdge{From: bindings[i].EquationID, To: bindings[i].ID, EdgeType: "USES_PARAMETER"})
		n++
	}
	return n
}

// addFeedsIntoEdges emits FEEDS_INTO from y_as_x with a self-loop guard, exact
// dedup, and reverse-pair break (keep from<to) [C10].
func addFeedsIntoEdges(edges *[]TypedEdge, fns []ParsedPhysicsFunction, base string, byFunc map[string]int) (added, dangling, selfLoops, reverseBroken int) {
	type pr struct{ from, to string }
	want := map[pr]bool{}
	var order []pr
	for i := range fns {
		from := fns[i].Name
		for _, target := range fns[i].YAsX {
			target = strings.TrimSpace(target)
			if target == "" {
				continue
			}
			if _, ok := byFunc[target]; !ok {
				dangling++
				continue
			}
			if target == from {
				selfLoops++
				continue
			}
			p := pr{from, target}
			if want[p] {
				continue
			}
			want[p] = true
			order = append(order, p)
		}
	}
	for _, p := range order {
		if want[pr{p.to, p.from}] && p.from > p.to {
			reverseBroken++
			continue
		}
		*edges = append(*edges, TypedEdge{From: equationID(base, p.from), To: equationID(base, p.to), EdgeType: "FEEDS_INTO"})
		added++
	}
	return added, dangling, selfLoops, reverseBroken
}

// addSharedParamEdges links functions sharing a normalized param key with a STAR
// (member[0] -> others), skipping singletons and ubiquitous params (> fanout cap).
func addSharedParamEdges(edges *[]TypedEdge, eqs []EquationNode) (added, ubiqSkipped int) {
	paramToFuncs := map[string][]int{}
	for i := range eqs {
		seen := map[string]bool{}
		for _, p := range eqs[i].Params {
			k := paramKey(p.Name)
			if k == "" || k == "self" || seen[k] {
				continue
			}
			seen[k] = true
			paramToFuncs[k] = append(paramToFuncs[k], i)
		}
	}
	keys := make([]string, 0, len(paramToFuncs))
	for k := range paramToFuncs {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	// Two functions can share MORE THAN ONE param key; dedup the symmetric pair
	// globally so a pair gets at most one SHARED_INPUT edge. The star center is
	// the sorted min, so (center, other) is already canonical (from < to).
	pairSeen := map[[2]string]bool{}
	for _, k := range keys {
		idxs := paramToFuncs[k]
		if len(idxs) < 2 {
			continue
		}
		if len(idxs) > sharedInputMaxFanout {
			ubiqSkipped++
			continue
		}
		ids := make([]string, 0, len(idxs))
		for _, ix := range idxs {
			ids = append(ids, eqs[ix].ID)
		}
		sort.Strings(ids)
		for _, other := range ids[1:] {
			pk := [2]string{ids[0], other}
			if pairSeen[pk] {
				continue
			}
			pairSeen[pk] = true
			*edges = append(*edges, TypedEdge{From: ids[0], To: other, EdgeType: "SHARED_INPUT"})
			added++
		}
	}
	return added, ubiqSkipped
}

// addProblemGroupEdges emits PROBLEM_GROUP edges from dynamical_problem_other_group_members,
// deduped globally per theme, as a STAR over the full membership (self + co-members) [C11].
func addProblemGroupEdges(edges *[]TypedEdge, fns []ParsedPhysicsFunction, base string, byFunc map[string]int) (clusters []ProblemGroupCluster, added int) {
	themeMembers := map[string]map[string]bool{}
	for i := range fns {
		fn := &fns[i]
		for theme, members := range fn.ProblemGroups {
			set := themeMembers[theme]
			if set == nil {
				set = map[string]bool{}
				themeMembers[theme] = set
			}
			set[fn.Name] = true
			for _, m := range members {
				if _, ok := byFunc[m]; ok {
					set[m] = true
				}
			}
		}
	}
	themes := make([]string, 0, len(themeMembers))
	for th := range themeMembers {
		themes = append(themes, th)
	}
	sort.Strings(themes)
	// A pair of functions can co-occur in MULTIPLE themes; dedup the symmetric
	// edge pair globally (the per-theme cluster list keeps the full theme info).
	pairSeen := map[[2]string]bool{}
	for _, th := range themes {
		names := make([]string, 0, len(themeMembers[th]))
		for n := range themeMembers[th] {
			names = append(names, n)
		}
		sort.Strings(names)
		if len(names) < 2 {
			continue
		}
		ids := make([]string, 0, len(names))
		for _, n := range names {
			ids = append(ids, equationID(base, n))
		}
		clusters = append(clusters, ProblemGroupCluster{Theme: th, Members: ids})
		// CLIQUE among co-members: every pair of same-theme functions gets a direct
		// PROBLEM_GROUP edge, so the slicer can pull ALL same-dynamics relatives of any
		// seed node to ENRICH a question (distinct from y_as_x -> FEEDS_INTO follow-ups,
		// which are the directional "next sub-question" chain). dpogm themes are
		// author-curated and bounded (max ~15 members) so the clique is cheap (~10k edges).
		for a := 0; a < len(ids); a++ {
			for b := a + 1; b < len(ids); b++ {
				lo, hi := ids[a], ids[b]
				if lo > hi {
					lo, hi = hi, lo
				}
				pk := [2]string{lo, hi}
				if pairSeen[pk] {
					continue
				}
				pairSeen[pk] = true
				*edges = append(*edges, TypedEdge{From: lo, To: hi, EdgeType: "PROBLEM_GROUP"})
				added++
			}
		}
	}
	return clusters, added
}

var reNonAlnum = regexp.MustCompile(`[^a-z0-9]+`)

func buildLayers(eqs []EquationNode) []Layer {
	type key struct{ d, sd string }
	buckets := make(map[key][]string)
	for i := range eqs {
		d := strings.TrimSpace(eqs[i].Domain)
		sd := strings.TrimSpace(eqs[i].SubDomain)
		if d == "" {
			d = "unspecified"
		}
		if sd == "" {
			sd = "unspecified"
		}
		buckets[key{d, sd}] = append(buckets[key{d, sd}], eqs[i].ID)
	}
	out := make([]Layer, 0, len(buckets))
	for k, members := range buckets {
		out = append(out, Layer{LayerID: layerSlug(k.d, k.sd), Domain: k.d, SubDomain: k.sd, Members: members})
	}
	// deterministic: sort layers by id (map iteration order is random) [new fix]
	sort.Slice(out, func(i, j int) bool { return out[i].LayerID < out[j].LayerID })
	return out
}

func layerSlug(domain, sub string) string {
	raw := strings.ToLower(domain + "::" + sub)
	raw = reNonAlnum.ReplaceAllString(raw, "-")
	raw = strings.Trim(raw, "-")
	if raw == "" {
		return "layer"
	}
	return raw
}

func sortEdges(edges []TypedEdge) {
	sort.Slice(edges, func(i, j int) bool {
		if edges[i].EdgeType != edges[j].EdgeType {
			return edges[i].EdgeType < edges[j].EdgeType
		}
		if edges[i].From != edges[j].From {
			return edges[i].From < edges[j].From
		}
		return edges[i].To < edges[j].To
	})
}

func snakeToTitle(s string) string {
	parts := strings.Split(s, "_")
	for i, p := range parts {
		if len(p) == 0 {
			continue
		}
		r := []rune(p)
		r[0] = unicode.ToUpper(r[0])
		parts[i] = string(r)
	}
	return strings.Join(parts, " ")
}

func oneLine(s string) string {
	s = strings.ReplaceAll(s, "\n", " ")
	s = strings.ReplaceAll(s, "\r", " ")
	return strings.TrimSpace(s)
}
