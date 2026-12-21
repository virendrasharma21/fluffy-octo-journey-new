// Package financegraph builds a deterministic interchange graph from the Python
// financial_functions corpus (plus optional NotebookLM enrichment JSON) for slicing,
// Rust centrality analysis, and TypeScript visualization.
package financegraph

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"
	"unicode"

	"tracer-iii/orchestrator/tracer_kb/internal/pyparse"
)

// SchemaVersion is bumped when the JSON contract changes.
const SchemaVersion = "1.3.0"

// Document is the canonical IR exchanged with Rust analyze and the TS viewer.
type Document struct {
	SchemaVersion string         `json:"schema_version"`
	SourcePy      string         `json:"source_py"`
	EnrichedFrom  string         `json:"enriched_from,omitempty"`
	GeneratedAt   string         `json:"generated_at"`
	Equations     []EquationNode      `json:"equations"`
	Edges         []TypedEdge         `json:"edges"`
	Layers        []Layer             `json:"layers"`
	ParameterNodes []VariableBinding  `json:"parameter_nodes"`
	Stats         BuildStats          `json:"stats"`
}

// EquationNode is one callable unit in the corpus (maps to PROCEDURE_STEP / equation in TRACER).
type EquationNode struct {
	ID                   string            `json:"id"`
	FuncName             string            `json:"func_name"`
	HumanName            string            `json:"human_name"`
	Domain               string            `json:"domain"`
	SubDomain            string            `json:"sub_domain"`
	Description          string            `json:"description,omitempty"`           // docstring "function:" narrative
	Formula              string            `json:"formula"`                       // primary symbolic / return line
	ReturnDescription    string            `json:"return_description,omitempty"`  // :return: docstring
	Params               []Param           `json:"params"`
	YAsX                 []string          `json:"y_as_x"`
	StartLine            int               `json:"start_line"`
	ComputationSteps     []string          `json:"computation_steps,omitempty"`     // non-trivial body lines for rubric-style steps
	ImplementationPython string            `json:"implementation_python,omitempty"` // full function body as in corpus
	JuliaReference       string            `json:"julia_reference,omitempty"`       // skeleton + embedded Python for porting
	Enrich               *EnrichmentFields `json:"enrichment,omitempty"`
}

// Param is a Python parameter with optional docstring description.
type Param struct {
	Name       string `json:"name"`
	Desc       string `json:"desc,omitempty"`
	Definition string `json:"definition"` // docstring or synthesized from equation context
}

// VariableBinding is one parameter surfaced as a typed variable for IR consumers (viewer, Neo4j).
type VariableBinding struct {
	ID         string `json:"id"`
	EquationID string `json:"equation_id"`
	FuncName   string `json:"func_name"`
	ParamName  string `json:"param_name"`
	ParamKey   string `json:"param_key"`
	Definition string `json:"definition"`
	DocDesc    string `json:"doc_desc,omitempty"`
}

// TypedEdge uses names aligned with docs/slice-algorithms.json (topology subset).
// FEEDS_INTO: equation → equation (y_as_x / data-flow).
// SHARED_INPUT: equation ↔ equation (shared normalized param_key).
// USES_PARAMETER: equation → parameter node (declared input slot on that function).
type TypedEdge struct {
	From     string `json:"from"`
	To       string `json:"to"`
	EdgeType string `json:"edge_type"`
}

// Layer groups equations by domain + subdomain for curriculum-style test batteries.
type Layer struct {
	LayerID   string   `json:"layer_id"`
	Domain    string   `json:"domain"`
	SubDomain string   `json:"sub_domain"`
	Members   []string `json:"members"`
}

// EnrichmentFields overlays LLM/NotebookLM fields when an enriched_graph.json is merged.
type EnrichmentFields struct {
	FormalDefinition string `json:"formal_definition,omitempty"`
	UseCase          string `json:"use_case,omitempty"`
	ReviewStatus     string `json:"review_status,omitempty"`
	CommonErrors     string `json:"common_errors,omitempty"`
	ExceptionCases   string `json:"exception_cases,omitempty"`
}

// BuildStats summarizes graph integrity signals for QA harnesses.
type BuildStats struct {
	EquationCount           int `json:"equation_count"`
	ParameterNodeCount      int `json:"parameter_node_count"`
	EdgeCount               int `json:"edge_count"`
	FEEDSINTO               int `json:"feeds_into_count"`
	SharedParam             int `json:"shared_param_count"`
	UsesParameterEdgeCount  int `json:"uses_parameter_edge_count"`
	DanglingYAsX            int `json:"dangling_y_as_x"`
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

// BuildDocument parses pyPath, optionally merges enrichedJSONPath, and returns a Document.
func BuildDocument(pyPath, enrichedJSONPath string) (*Document, error) {
	fns, err := pyparse.ParseFinancePyFunctions(pyPath)
	if err != nil {
		return nil, err
	}
	if len(fns) == 0 {
		return nil, fmt.Errorf("financegraph: zero functions parsed from %s", pyPath)
	}

	enrichByName := map[string]EnrichmentFields{}
	var enrichedFrom string
	if enrichedJSONPath != "" {
		raw, rerr := os.ReadFile(enrichedJSONPath)
		if rerr != nil {
			return nil, fmt.Errorf("financegraph: read enriched: %w", rerr)
		}
		var ef enrichedFile
		if jerr := json.Unmarshal(raw, &ef); jerr != nil {
			return nil, fmt.Errorf("financegraph: enriched json: %w", jerr)
		}
		for _, e := range ef.Equations {
			if e.FuncName == "" {
				continue
			}
			enrichByName[e.FuncName] = EnrichmentFields{
				FormalDefinition: e.FormalDefinition,
				UseCase:          e.UseCase,
				ReviewStatus:     e.ReviewStatus,
				CommonErrors:     e.CommonErrors,
				ExceptionCases:   e.ExceptionCases,
			}
		}
		enrichedFrom = enrichedJSONPath
	}

	base := filepath.Base(pyPath)
	byFunc := make(map[string]int, len(fns))
	for i := range fns {
		byFunc[fns[i].Name] = i
	}

	eqs := make([]EquationNode, 0, len(fns))
	for i := range fns {
		fn := &fns[i]
		id := equationID(base, fn.Name)
		formula := fn.ReturnDesc
		if formula == "" {
			formula = fn.Function
		}
		human := snakeToTitle(fn.Name)
		params := make([]Param, 0, len(fn.Params))
		for _, p := range fn.Params {
			params = append(params, Param{
				Name:       p.Name,
				Desc:       p.Desc,
				Definition: buildParamDefinition(p.Name, p.Desc, fn.Name, human, formula),
			})
		}
		pyBody := strings.Join(fn.BodyLines, "\n")
		steps := extractComputationSteps(fn.BodyLines)
		node := EquationNode{
			ID:                   id,
			FuncName:             fn.Name,
			HumanName:            human,
			Domain:               fn.Domain,
			SubDomain:            fn.SubDomain,
			Description:          fn.Function,
			Formula:              formula,
			ReturnDescription:    fn.ReturnDesc,
			Params:               params,
			YAsX:                 append([]string(nil), fn.YAsX...),
			StartLine:            fn.StartLine,
			ComputationSteps:     steps,
			ImplementationPython: pyBody,
			JuliaReference:       EmitJuliaReference(fn, human, formula),
		}
		if ef, ok := enrichByName[fn.Name]; ok && enrichmentNonEmpty(ef) {
			e := ef
			node.Enrich = &e
		}
		eqs = append(eqs, node)
	}

	var edges []TypedEdge
	dangling := 0
	for i := range fns {
		fromID := equationID(base, fns[i].Name)
		for _, target := range fns[i].YAsX {
			target = strings.TrimSpace(target)
			if target == "" {
				continue
			}
			if _, ok := byFunc[target]; !ok {
				dangling++
				continue
			}
			toID := equationID(base, target)
			edges = append(edges, TypedEdge{
				From:     fromID,
				To:       toID,
				EdgeType: "FEEDS_INTO",
			})
		}
	}

	sharedN := addSharedParamEdges(&edges, eqs)

	paramNodes := buildVariableBindings(eqs)
	usesN := addUsesParameterEdges(&edges, paramNodes)

	layers := buildLayers(eqs)

	return &Document{
		SchemaVersion: SchemaVersion,
		SourcePy:      pyPath,
		EnrichedFrom:  enrichedFrom,
		GeneratedAt:   time.Now().UTC().Format(time.RFC3339),
		Equations:     eqs,
		Edges:         edges,
		Layers:        layers,
		ParameterNodes: paramNodes,
		Stats: BuildStats{
			EquationCount:          len(eqs),
			ParameterNodeCount:     len(paramNodes),
			EdgeCount:              len(edges),
			FEEDSINTO:              countEdgeType(edges, "FEEDS_INTO"),
			SharedParam:            sharedN,
			UsesParameterEdgeCount: usesN,
			DanglingYAsX:           dangling,
		},
	}, nil
}

func buildParamDefinition(paramName, docDesc, funcName, humanName, formula string) string {
	d := strings.TrimSpace(docDesc)
	if d != "" {
		return d
	}
	f := strings.TrimSpace(formula)
	if f == "" {
		return fmt.Sprintf("Parameter %q for %s (`%s`).", paramName, humanName, funcName)
	}
	return fmt.Sprintf("Parameter %q for %s (`%s`). Context: %s", paramName, humanName, funcName, oneLine(f))
}

func buildVariableBindings(eqs []EquationNode) []VariableBinding {
	out := make([]VariableBinding, 0)
	for i := range eqs {
		eq := &eqs[i]
		for _, p := range eq.Params {
			k := paramKey(p.Name)
			if k == "" || k == "self" {
				continue
			}
			out = append(out, VariableBinding{
				ID:         fmt.Sprintf("%s::param:%s", eq.ID, k),
				EquationID: eq.ID,
				FuncName:   eq.FuncName,
				ParamName:  p.Name,
				ParamKey:   k,
				Definition: p.Definition,
				DocDesc:    p.Desc,
			})
		}
	}
	return out
}

func enrichmentNonEmpty(e EnrichmentFields) bool {
	return e.FormalDefinition != "" || e.UseCase != "" || e.ReviewStatus != "" ||
		e.CommonErrors != "" || e.ExceptionCases != ""
}

// extractComputationSteps keeps substantive body lines (assignments, returns, conditionals)
// for rubric-style “steps” in the UI — not a full AST, but stable and fast.
func extractComputationSteps(lines []string) []string {
	const maxSteps = 64
	var out []string
	for _, line := range lines {
		t := strings.TrimSpace(line)
		if t == "" || strings.HasPrefix(t, "#") {
			continue
		}
		if strings.HasPrefix(t, "def ") {
			continue
		}
		if strings.HasPrefix(t, "import ") || strings.HasPrefix(t, "from ") {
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

// paramKey normalizes parameter names for cross-function SHARED_INPUT discovery.
func paramKey(name string) string {
	s := strings.TrimSpace(strings.ToLower(name))
	s = strings.TrimPrefix(s, "*")
	s = strings.TrimPrefix(s, "**")
	return s
}

func addUsesParameterEdges(edges *[]TypedEdge, bindings []VariableBinding) int {
	n := 0
	for i := range bindings {
		b := &bindings[i]
		*edges = append(*edges, TypedEdge{
			From:     b.EquationID,
			To:       b.ID,
			EdgeType: "USES_PARAMETER",
		})
		n++
	}
	return n
}

// addSharedParamEdges links equation pairs that share a normalized parameter name
// (cross-procedure input consistency; TRACER SHARED_INPUT).
func addSharedParamEdges(edges *[]TypedEdge, eqs []EquationNode) int {
	type pair struct{ a, b int }
	seen := make(map[pair]struct{})
	paramToFuncs := make(map[string][]int)
	for i := range eqs {
		for _, p := range eqs[i].Params {
			k := paramKey(p.Name)
			if k == "" || k == "self" {
				continue
			}
			paramToFuncs[k] = append(paramToFuncs[k], i)
		}
	}
	added := 0
	for _, idxs := range paramToFuncs {
		if len(idxs) < 2 {
			continue
		}
		for a := 0; a < len(idxs); a++ {
			for b := a + 1; b < len(idxs); b++ {
				i, j := idxs[a], idxs[b]
				if i == j {
					continue
				}
				p := pair{i, j}
				if i > j {
					p = pair{j, i}
				}
				if _, ok := seen[p]; ok {
					continue
				}
				seen[p] = struct{}{}
				fromID, toID := eqs[i].ID, eqs[j].ID
				if fromID > toID {
					fromID, toID = toID, fromID
				}
				*edges = append(*edges, TypedEdge{
					From:     fromID,
					To:       toID,
					EdgeType: "SHARED_INPUT",
				})
				added++
			}
		}
	}
	return added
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
		lid := layerSlug(k.d, k.sd)
		out = append(out, Layer{
			LayerID:   lid,
			Domain:    k.d,
			SubDomain: k.sd,
			Members:   members,
		})
	}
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
