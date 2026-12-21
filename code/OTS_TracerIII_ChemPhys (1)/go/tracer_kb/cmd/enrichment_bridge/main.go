// Command enrichment_bridge maps variable_enrichment_with_rag.json (new format)
// into the legacy enriched_graph.json format consumed by the financegraph builder.
//
// This immediately populates the viewer's four panel fields
// (FORMAL DEFINITION, USE CASE, COMMON ERRORS, EXCEPTION CASES) with content
// from the new enrichment without any LLM cost.
//
// Mapping:
//   function_context          → formal_definition  (one-sentence grounding)
//   edge_case_behavior[]      → exception_cases    (joined, one per line)
//   implicit_constraints[]    → common_errors      (mathematical/joint_parameter types)
//   y_as_x + domain           → use_case           (synthesized from graph structure)
//
// Usage (from repo go/tracer_kb/):
//
//	go run ./cmd/enrichment_bridge \
//	  --enrichment ../../variable_enrichment_with_rag.json \
//	  --ir         ../../data/graph/finance_graph_ir.json \
//	  --output     ../../data/enriched/enriched_graph.json
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// enrichmentInput mirrors the variable_enrichment_with_rag.json structure
// (only the fields we need for the bridge).
type enrichmentInput struct {
	Functions map[string]functionResult `json:"functions"`
}

type functionResult struct {
	FunctionName        string                     `json:"function_name"`
	FunctionContext     string                     `json:"function_context"`
	ImplicitConstraints []implicitConstraint       `json:"implicit_constraints"`
	EdgeCaseBehavior    []string                   `json:"edge_case_behavior"`
	Params              map[string]paramEnrichment `json:"params"`
}

type implicitConstraint struct {
	Type           string   `json:"type"`
	Constraint     string   `json:"constraint"`
	Binding        string   `json:"binding"`
	VariablesBound []string `json:"variables_bound"`
}

type paramEnrichment struct {
	PreciseDescription string `json:"precise_description"`
	EconomicType       string `json:"economic_type"`
	SourceType         string `json:"source_type"`
}

// irInput provides y_as_x and domain for use_case synthesis.
type irInput struct {
	Equations []irEquation `json:"equations"`
}

type irEquation struct {
	FuncName  string   `json:"func_name"`
	Domain    string   `json:"domain"`
	SubDomain string   `json:"sub_domain"`
	YAsX      []string `json:"y_as_x"`
	HumanName string   `json:"human_name"`
}

// enrichedOutput is the format financegraph's -enriched flag reads.
type enrichedOutput struct {
	Equations []enrichedRow `json:"equations"`
}

type enrichedRow struct {
	FuncName         string `json:"func_name"`
	FormalDefinition string `json:"formal_definition,omitempty"`
	UseCase          string `json:"use_case,omitempty"`
	ReviewStatus     string `json:"review_status,omitempty"`
	CommonErrors     string `json:"common_errors,omitempty"`
	ExceptionCases   string `json:"exception_cases,omitempty"`
}

func main() {
	enrichPath := flag.String("enrichment", "variable_enrichment_with_rag.json", "path to variable_enrichment_with_rag.json")
	irPath := flag.String("ir", "data/graph/finance_graph_ir.json", "path to finance_graph_ir.json")
	outPath := flag.String("output", "data/enriched/enriched_graph.json", "output path for enriched_graph.json")
	flag.Parse()

	// Load enrichment
	enrichRaw, err := os.ReadFile(*enrichPath)
	if err != nil {
		fmt.Fprintf(os.Stderr, "enrichment_bridge: read enrichment: %v\n", err)
		os.Exit(1)
	}
	var enrichIn enrichmentInput
	if err := json.Unmarshal(enrichRaw, &enrichIn); err != nil {
		fmt.Fprintf(os.Stderr, "enrichment_bridge: parse enrichment: %v\n", err)
		os.Exit(1)
	}

	// Load IR for domain + y_as_x context
	irRaw, err := os.ReadFile(*irPath)
	if err != nil {
		fmt.Fprintf(os.Stderr, "enrichment_bridge: read ir: %v\n", err)
		os.Exit(1)
	}
	var ir irInput
	if err := json.Unmarshal(irRaw, &ir); err != nil {
		fmt.Fprintf(os.Stderr, "enrichment_bridge: parse ir: %v\n", err)
		os.Exit(1)
	}
	irByFunc := make(map[string]irEquation, len(ir.Equations))
	for _, eq := range ir.Equations {
		irByFunc[eq.FuncName] = eq
	}

	rows := make([]enrichedRow, 0, len(enrichIn.Functions))
	for funcName, fn := range enrichIn.Functions {
		irEq := irByFunc[funcName]
		rows = append(rows, enrichedRow{
			FuncName:         funcName,
			FormalDefinition: buildFormalDefinition(fn, irEq),
			UseCase:          buildUseCase(fn, irEq),
			ReviewStatus:     "LLM_GENERATED",
			CommonErrors:     buildCommonErrors(fn),
			ExceptionCases:   buildExceptionCases(fn),
		})
	}

	out := enrichedOutput{Equations: rows}
	data, err := json.MarshalIndent(out, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "enrichment_bridge: marshal: %v\n", err)
		os.Exit(1)
	}

	if d := filepath.Dir(*outPath); d != "." && d != "" {
		if err := os.MkdirAll(d, 0o755); err != nil {
			fmt.Fprintf(os.Stderr, "enrichment_bridge: mkdir: %v\n", err)
			os.Exit(1)
		}
	}
	if err := os.WriteFile(*outPath, data, 0o644); err != nil {
		fmt.Fprintf(os.Stderr, "enrichment_bridge: write: %v\n", err)
		os.Exit(1)
	}

	fmt.Printf("enrichment_bridge: wrote %d equations → %s\n", len(rows), *outPath)
}

// buildFormalDefinition uses function_context as the grounded one-sentence definition.
// If the function has a mathematical type constraint, appends it for precision.
func buildFormalDefinition(fn functionResult, irEq irEquation) string {
	if fn.FunctionContext == "" {
		return ""
	}
	var sb strings.Builder
	sb.WriteString(fn.FunctionContext)

	// Append the first mathematical constraint for extra precision.
	for _, ic := range fn.ImplicitConstraints {
		if ic.Type == "mathematical" && ic.Constraint != "" {
			sb.WriteString(" ")
			sb.WriteString(ic.Constraint)
			break
		}
	}
	return sb.String()
}

// buildUseCase synthesizes a use case from domain + y_as_x downstream consumers
// and any instrument_scope or regime implicit constraints.
func buildUseCase(fn functionResult, irEq irEquation) string {
	var parts []string

	domain := strings.TrimSpace(irEq.Domain)
	if domain != "" {
		parts = append(parts, "Applied in "+domain+".")
	}

	if len(irEq.YAsX) > 0 {
		targets := irEq.YAsX
		if len(targets) > 3 {
			targets = targets[:3]
		}
		parts = append(parts, "Feeds into: "+strings.Join(targets, ", ")+".")
	}

	for _, ic := range fn.ImplicitConstraints {
		if (ic.Type == "instrument_scope" || ic.Type == "regime") && ic.Constraint != "" {
			parts = append(parts, ic.Constraint)
			break
		}
	}

	return strings.Join(parts, " ")
}

// buildCommonErrors formats mathematical and joint_parameter implicit constraints
// as common error patterns for the panel.
func buildCommonErrors(fn functionResult) string {
	var lines []string
	for i, ic := range fn.ImplicitConstraints {
		if ic.Type != "mathematical" && ic.Type != "joint_parameter" {
			continue
		}
		c := strings.TrimSpace(ic.Constraint)
		if c == "" {
			continue
		}
		binding := ic.Binding
		if binding == "" {
			binding = "hard"
		}
		prefix := fmt.Sprintf("%d. [%s] ", i+1, strings.ToUpper(binding))
		lines = append(lines, prefix+c)
		if len(lines) >= 5 {
			break
		}
	}
	return strings.Join(lines, "\n")
}

// buildExceptionCases formats edge_case_behavior[] as a bulleted list.
func buildExceptionCases(fn functionResult) string {
	if len(fn.EdgeCaseBehavior) == 0 {
		return ""
	}
	lines := make([]string, 0, len(fn.EdgeCaseBehavior))
	for i, ec := range fn.EdgeCaseBehavior {
		ec = strings.TrimSpace(ec)
		if ec != "" {
			lines = append(lines, fmt.Sprintf("%d. %s", i+1, ec))
		}
	}
	return strings.Join(lines, "\n")
}
