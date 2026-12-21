package constraint

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
	"regexp"
	"strconv"
	"strings"
	"time"
)

// ─── Input types (minimal fields from IR + enrichment) ─────────────────────

type irDoc struct {
	Equations      []irEquation      `json:"equations"`
	Edges          []irEdge          `json:"edges"`
	ParameterNodes []irParamNode     `json:"parameter_nodes"`
}

type irEquation struct {
	ID               string     `json:"id"`
	FuncName         string     `json:"func_name"`
	Domain           string     `json:"domain"`
	SubDomain        string     `json:"sub_domain"`
	ComputationSteps []string   `json:"computation_steps"`
	YAsX             []string   `json:"y_as_x"`
}

type irEdge struct {
	From     string `json:"from"`
	To       string `json:"to"`
	EdgeType string `json:"edge_type"`
}

type irParamNode struct {
	FuncName  string `json:"func_name"`
	ParamKey  string `json:"param_key"`
	ParamName string `json:"param_name"`
}

type enrichDoc struct {
	Functions map[string]enrichFunc `json:"functions"`
}

type enrichFunc struct {
	FunctionName        string                     `json:"function_name"`
	ImplicitConstraints []enrichConstraint         `json:"implicit_constraints"`
	EdgeCaseBehavior    []string                   `json:"edge_case_behavior"`
	Params              map[string]enrichParam     `json:"params"`
}

type enrichConstraint struct {
	Type           string   `json:"type"`
	Constraint     string   `json:"constraint"`
	Binding        string   `json:"binding"`
	VariablesBound []string `json:"variables_bound"`
}

type enrichParam struct {
	CanonicalNames  []string    `json:"canonical_names"`
	EconomicType    string      `json:"economic_type"`
	SourceType      string      `json:"source_type"`
	ValidRange      *enrichRange `json:"valid_range"`
	CommonErrors    []enrichErr  `json:"common_errors"`
	IsNot           []string     `json:"is_not"`
}

type enrichRange struct {
	Min  interface{} `json:"min"`
	Max  interface{} `json:"max"`
	Note string      `json:"note"`
}

type enrichErr struct {
	Description       string `json:"description"`
	DetectionStrategy string `json:"detection_strategy"`
	WhatGoesWrong     string `json:"what_goes_wrong"`
}

// ─── Regex patterns ──────────────────────────────────────────────────────────

var (
	reBranch    = regexp.MustCompile(`(?m)^\s*(if |elif |else:|match )`)
	reCallName  = regexp.MustCompile(`\b([a-z_][a-z0-9_]{3,})\s*\(`)
	reNumLit    = regexp.MustCompile(`(?:>=|<=|>|<|==)\s*([-+]?\d+(?:\.\d+)?)`)
)

// ─── Builder ─────────────────────────────────────────────────────────────────

// Build constructs a full ConstraintGraph from the IR and optional enrichment paths.
func Build(irPath, enrichPath string) (*ConstraintGraph, error) {
	irRaw, err := os.ReadFile(irPath)
	if err != nil {
		return nil, fmt.Errorf("constraint builder: read ir: %w", err)
	}
	var ir irDoc
	if err := json.Unmarshal(irRaw, &ir); err != nil {
		return nil, fmt.Errorf("constraint builder: parse ir: %w", err)
	}

	var enrich enrichDoc
	if enrichPath != "" {
		eRaw, err := os.ReadFile(enrichPath)
		if err != nil {
			return nil, fmt.Errorf("constraint builder: read enrichment: %w", err)
		}
		if err := json.Unmarshal(eRaw, &enrich); err != nil {
			return nil, fmt.Errorf("constraint builder: parse enrichment: %w", err)
		}
	}

	b := &graphBuilder{
		ir:       &ir,
		enrich:   &enrich,
		nodes:    make([]Node, 0, 6000),
		edges:    make([]Edge, 0, 20000),
		nodeIDs:  make(map[string]bool),
		funcNames: make(map[string]bool),
	}
	for _, eq := range ir.Equations {
		b.funcNames[eq.FuncName] = true
	}
	b.build()

	stats := CGStats{
		TotalNodes:     len(b.nodes),
		TotalEdges:     len(b.edges),
		NodeTypeCounts: make(map[string]int),
		EdgeTypeCounts: make(map[string]int),
	}
	for _, n := range b.nodes {
		stats.NodeTypeCounts[string(n.NodeType)]++
		if n.NeverStated {
			stats.NeverStatedNodeCount++
		}
	}
	for _, e := range b.edges {
		stats.EdgeTypeCounts[string(e.EdgeType)]++
	}

	return &ConstraintGraph{
		SchemaVersion: "2.0.0",
		SourceIR:      irPath,
		SourceEnrich:  enrichPath,
		GeneratedAt:   time.Now().UTC().Format(time.RFC3339),
		Nodes:         b.nodes,
		Edges:         b.edges,
		Stats:         stats,
	}, nil
}

type graphBuilder struct {
	ir        *irDoc
	enrich    *enrichDoc
	nodes     []Node
	edges     []Edge
	nodeIDs   map[string]bool
	funcNames map[string]bool
}

func (b *graphBuilder) addNode(n Node) {
	if b.nodeIDs[n.ID] {
		return
	}
	b.nodeIDs[n.ID] = true
	n.Visibility = defaultVisibility(n.NodeType)
	n.Verification = defaultVerification(n.NodeType)
	n.DCWeight = DCWeight(n.NodeType)
	n.NeverStated = n.Visibility == VisibilityNeverStated
	b.nodes = append(b.nodes, n)
}

func (b *graphBuilder) addEdge(e Edge) {
	b.edges = append(b.edges, e)
}

func (b *graphBuilder) build() {
	// Pass 1: PROCEDURE_STEP nodes for every equation.
	for _, eq := range b.ir.Equations {
		b.addNode(Node{
			ID:        eq.ID,
			NodeType:  NodeProcedureStep,
			FuncName:  eq.FuncName,
			Domain:    eq.Domain,
			SubDomain: eq.SubDomain,
		})
	}

	// Pass 2: re-emit existing FEEDS_INTO, SHARED_INPUT, USES_PARAMETER edges.
	for _, e := range b.ir.Edges {
		b.addEdge(Edge{From: e.From, To: e.To, EdgeType: EdgeType(e.EdgeType)})
	}

	// Build lookup maps.
	eqByFunc := make(map[string]irEquation, len(b.ir.Equations))
	for _, eq := range b.ir.Equations {
		eqByFunc[eq.FuncName] = eq
	}
	// param_key → canonical_names[0] → set of (func, domain) for CONSISTENCY / CROSS_PROCEDURE
	type paramSignature struct {
		canonicalName string
		domain        string
	}
	paramSigs := make(map[string][]paramSignature) // param_key → sigs across functions
	for _, pn := range b.ir.ParameterNodes {
		fn, ok := b.enrich.Functions[pn.FuncName]
		if !ok {
			continue
		}
		pe, ok := fn.Params[pn.ParamName]
		if !ok || len(pe.CanonicalNames) == 0 {
			continue
		}
		eq := eqByFunc[pn.FuncName]
		paramSigs[pn.ParamKey] = append(paramSigs[pn.ParamKey], paramSignature{
			canonicalName: pe.CanonicalNames[0],
			domain:        eq.Domain,
		})
	}

	// Pass 3: per-equation enrichment-derived nodes and edges.
	for _, eq := range b.ir.Equations {
		fn, hasEnrich := b.enrich.Functions[eq.FuncName]

		// BRANCH_CONDITION: from computation_steps that contain branching keywords.
		for i, step := range eq.ComputationSteps {
			if reBranch.MatchString(step) {
				bcID := fmt.Sprintf("bc://%s#%d", eq.FuncName, i)
				b.addNode(Node{
					ID:        bcID,
					NodeType:  NodeBranchCondition,
					FuncName:  eq.FuncName,
					ParentID:  eq.ID,
					Condition: strings.TrimSpace(step),
					StepIndex: i,
				})
				b.addEdge(Edge{From: eq.ID, To: bcID, EdgeType: EdgeEquationContains})
			}
		}

		// DEPENDENCY: computation_steps that call a known function by name.
		for _, step := range eq.ComputationSteps {
			for _, match := range reCallName.FindAllStringSubmatch(step, -1) {
				callee := match[1]
				if callee == eq.FuncName || !b.funcNames[callee] {
					continue
				}
				calleeEq := eqByFunc[callee]
				b.addEdge(Edge{From: eq.ID, To: calleeEq.ID, EdgeType: EdgeDependency})
			}
		}

		if !hasEnrich {
			continue
		}

		// EDGE_CASE nodes from edge_case_behavior[].
		for i, ec := range fn.EdgeCaseBehavior {
			ec = strings.TrimSpace(ec)
			if ec == "" {
				continue
			}
			ecID := fmt.Sprintf("ec://%s#%d", eq.FuncName, i)
			b.addNode(Node{
				ID:          ecID,
				NodeType:    NodeEdgeCase,
				FuncName:    eq.FuncName,
				ParentID:    eq.ID,
				Description: ec,
				CaseIndex:   i,
			})
			// EQUATION_CONTAINS: edge_case is part of the procedure.
			b.addEdge(Edge{From: eq.ID, To: ecID, EdgeType: EdgeEquationContains})
		}

		// Per-param nodes: THRESHOLD, COMMON_ERROR_AVOIDANCE.
		for paramName, pe := range fn.Params {
			// THRESHOLD from valid_range.
			if pe.ValidRange != nil {
				minF, minOK := toFloat(pe.ValidRange.Min)
				maxF, maxOK := toFloat(pe.ValidRange.Max)
				if minOK || maxOK {
					thID := fmt.Sprintf("th://%s#%s", eq.FuncName, paramName)
					n := Node{
						ID:        thID,
						NodeType:  NodeThreshold,
						FuncName:  eq.FuncName,
						ParentID:  eq.ID,
						ParamName: paramName,
						RangeNote: pe.ValidRange.Note,
					}
					if minOK {
						n.MinValue = &minF
					}
					if maxOK {
						n.MaxValue = &maxF
					}
					b.addNode(n)
					b.addEdge(Edge{From: eq.ID, To: thID, EdgeType: EdgeRequires})
				}
			}

			// COMMON_ERROR_AVOIDANCE from common_errors[].
			for i, ce := range pe.CommonErrors {
				if ce.Description == "" {
					continue
				}
				ceaID := fmt.Sprintf("cea://%s#%s#%d", eq.FuncName, paramName, i)
				b.addNode(Node{
					ID:               ceaID,
					NodeType:         NodeCommonErrorAvoidance,
					FuncName:         eq.FuncName,
					ParentID:         eq.ID,
					ParamName:        paramName,
					ErrorDesc:        ce.Description,
					DetectionStrategy: ce.DetectionStrategy,
					ErrorIndex:       i,
				})
				b.addEdge(Edge{From: eq.ID, To: ceaID, EdgeType: EdgeBlockImplements})
			}
		}

		// OVERLAY nodes from implicit_constraints of type convention / instrument_scope / precondition.
		for i, ic := range fn.ImplicitConstraints {
			ic.Constraint = strings.TrimSpace(ic.Constraint)
			if ic.Constraint == "" {
				continue
			}
			switch ic.Type {
			case "convention", "instrument_scope":
				ovID := fmt.Sprintf("ov://%s#%d", eq.FuncName, i)
				b.addNode(Node{
					ID:             ovID,
					NodeType:       NodeOverlay,
					FuncName:       eq.FuncName,
					ParentID:       eq.ID,
					ConstraintText: ic.Constraint,
					ConstraintType: ic.Type,
					Binding:        ic.Binding,
					ConstraintIdx:  i,
				})
				b.addEdge(Edge{From: eq.ID, To: ovID, EdgeType: EdgeEnables,
					Condition: ic.Constraint, Binding: ic.Binding})
			case "precondition":
				// TEMPORAL_BEFORE: this function requires something to have happened first.
				if len(ic.VariablesBound) > 0 {
					for _, bound := range ic.VariablesBound {
						if b.funcNames[bound] {
							calleeEq := eqByFunc[bound]
							b.addEdge(Edge{
								From:      calleeEq.ID,
								To:        eq.ID,
								EdgeType:  EdgeTemporalBefore,
								Condition: ic.Constraint,
								Binding:   ic.Binding,
							})
						}
					}
				}
			case "regime":
				// CONFLICTS edges: mutual exclusion between bound functions.
				for j := 0; j < len(ic.VariablesBound)-1; j++ {
					a, bName := ic.VariablesBound[j], ic.VariablesBound[j+1]
					if b.funcNames[a] && b.funcNames[bName] {
						b.addEdge(Edge{
							From:      eqByFunc[a].ID,
							To:        eqByFunc[bName].ID,
							EdgeType:  EdgeConflicts,
							Condition: ic.Constraint,
							Binding:   ic.Binding,
						})
					}
				}
			case "mathematical", "joint_parameter":
				// REQUIRES edges from the function to any numeric thresholds implied by the constraint.
				for _, match := range reNumLit.FindAllStringSubmatch(ic.Constraint, -1) {
					_ = match // numeric literal noted but no separate node needed beyond THRESHOLD
				}
				// CONSISTENCY upgrade: if shared params appear in variables_bound, emit CONSISTENCY.
				for _, bound := range ic.VariablesBound {
					for _, pn := range b.ir.ParameterNodes {
						if pn.FuncName == eq.FuncName && pn.ParamKey == bound {
							// Search for other functions with the same param_key.
							for _, otherPN := range b.ir.ParameterNodes {
								if otherPN.FuncName != eq.FuncName && otherPN.ParamKey == bound {
									otherEq := eqByFunc[otherPN.FuncName]
									b.addEdge(Edge{
										From:     eq.ID,
										To:       otherEq.ID,
										EdgeType: EdgeConsistency,
										Binding:  ic.Binding,
									})
								}
							}
						}
					}
				}
			}
		}
	}

	// Pass 4: TERM_DISTINCTION nodes for top-collision params (≥2 distinct canonical names).
	type canonDomain struct {
		canon  string
		domain string
	}
	paramCanons := make(map[string]map[string]bool) // param_key → set of canonical names
	paramDomains := make(map[string]map[string]bool) // param_key → set of domains
	for _, pn := range b.ir.ParameterNodes {
		fn, ok := b.enrich.Functions[pn.FuncName]
		if !ok {
			continue
		}
		pe, ok := fn.Params[pn.ParamName]
		if !ok || len(pe.CanonicalNames) == 0 {
			continue
		}
		eq := eqByFunc[pn.FuncName]
		if paramCanons[pn.ParamKey] == nil {
			paramCanons[pn.ParamKey] = make(map[string]bool)
		}
		if paramDomains[pn.ParamKey] == nil {
			paramDomains[pn.ParamKey] = make(map[string]bool)
		}
		paramCanons[pn.ParamKey][pe.CanonicalNames[0]] = true
		paramDomains[pn.ParamKey][eq.Domain] = true
	}
	_ = paramSigs
	_ = canonDomain{}
	for paramKey, canons := range paramCanons {
		if len(canons) < 2 {
			continue
		}
		clusters := sortedKeys(canons)
		tdID := fmt.Sprintf("td://%s", paramKey)
		b.addNode(Node{
			ID:       tdID,
			NodeType: NodeTermDistinction,
			ParamKey: paramKey,
			Clusters: clusters,
		})
	}

	// Pass 5: CROSS_PROCEDURE nodes for params in ≥2 domains with different canonical names.
	for paramKey, domains := range paramDomains {
		if len(domains) < 2 {
			continue
		}
		canons := paramCanons[paramKey]
		if len(canons) < 2 {
			continue
		}
		domList := sortedKeys(domains)
		cpID := fmt.Sprintf("cp://%s#%s", paramKey, strings.Join(domList[:min(2, len(domList))], "_vs_"))
		b.addNode(Node{
			ID:       cpID,
			NodeType: NodeCrossProcedure,
			ParamKey: paramKey,
			Clusters: sortedKeys(canons),
			Domain:   strings.Join(domList, " | "),
		})
	}
}

// ─── Helpers ─────────────────────────────────────────────────────────────────

func toFloat(v interface{}) (float64, bool) {
	if v == nil {
		return 0, false
	}
	switch vt := v.(type) {
	case float64:
		if math.IsInf(vt, 0) || math.IsNaN(vt) {
			return 0, false
		}
		return vt, true
	case int:
		return float64(vt), true
	case int64:
		return float64(vt), true
	case json.Number:
		f, err := strconv.ParseFloat(string(vt), 64)
		if err != nil {
			return 0, false
		}
		return f, true
	case string:
		if vt == "" || vt == "∞" || vt == "Inf" || vt == "N/A" || vt == "null" {
			return 0, false
		}
		f, err := strconv.ParseFloat(vt, 64)
		if err != nil {
			return 0, false
		}
		return f, true
	}
	return 0, false
}

func sortedKeys(m map[string]bool) []string {
	keys := make([]string, 0, len(m))
	for k := range m {
		keys = append(keys, k)
	}
	// simple sort
	for i := 0; i < len(keys); i++ {
		for j := i + 1; j < len(keys); j++ {
			if keys[j] < keys[i] {
				keys[i], keys[j] = keys[j], keys[i]
			}
		}
	}
	return keys
}

func min(a, b int) int {
	if a < b {
		return a
	}
	return b
}
