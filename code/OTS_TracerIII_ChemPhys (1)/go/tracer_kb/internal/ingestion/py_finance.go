package ingestion

import (
	"fmt"
	"path/filepath"
	"strings"

	"tracer-iii/orchestrator/tracer_kb/internal/pyparse"
)

// ParsedPyFunction is an alias for pyparse.ParsedPyFunction so that existing
// consumers of the ingestion package continue to compile without changes.
type ParsedPyFunction = pyparse.ParsedPyFunction

// PyParam is an alias for pyparse.PyParam.
type PyParam = pyparse.PyParam

// ParseFinancePyFunctions delegates to the pyparse package (stdlib-only, no CGO).
func ParseFinancePyFunctions(path string) ([]ParsedPyFunction, error) {
	return pyparse.ParseFinancePyFunctions(path)
}

// LoadFinancePyFunctions parses a financial_functions_*.py file and returns RawFragments.
// limit <= 0 means all functions.
func LoadFinancePyFunctions(path string, limit int) ([]RawFragment, error) {
	fns, err := ParseFinancePyFunctions(path)
	if err != nil {
		return nil, err
	}
	base := filepath.Base(path)
	var out []RawFragment
	for i, fn := range fns {
		if limit > 0 && len(out) >= limit {
			break
		}
		out = append(out, pyFunctionToFragment(fn, base, i+1))
	}
	return out, nil
}


func pyFunctionToFragment(fn ParsedPyFunction, sourceFile string, idx int) RawFragment {
	uri := fmt.Sprintf("py://%s#%s", sourceFile, fn.Name)

	// Use the return description as the formula, falling back to the function description.
	formula := fn.ReturnDesc
	if formula == "" {
		formula = fn.Function
	}

	// Extract a clean formula from the return description if it contains "=".
	if parts := strings.SplitN(formula, "=", 2); len(parts) == 2 {
		// "Active return AR = R_p - R_b" → keep as-is, it's already a formula.
	} else if fn.ReturnDesc != "" && fn.Function != "" {
		// The function description often has the formula embedded.
		formula = fn.ReturnDesc
	}

	var textB strings.Builder
	fmt.Fprintf(&textB, "Equation name: %s\n", snakeToTitle(fn.Name))
	fmt.Fprintf(&textB, "Mathematical form: %s\n", formula)
	if fn.Domain != "" {
		fmt.Fprintf(&textB, "Domain: %s\n", fn.Domain)
	}
	if fn.SubDomain != "" {
		fmt.Fprintf(&textB, "Sub-domain: %s\n", fn.SubDomain)
	}
	fmt.Fprintf(&textB, "Description: %s\n", fn.Function)
	for _, p := range fn.Params {
		if p.Desc != "" {
			fmt.Fprintf(&textB, "Parameter %s: %s\n", p.Name, p.Desc)
		}
	}
	if fn.ReturnDesc != "" {
		fmt.Fprintf(&textB, "Returns: %s\n", fn.ReturnDesc)
	}
	if len(fn.YAsX) > 0 {
		fmt.Fprintf(&textB, "Cross-references (output used as input in): %s\n", strings.Join(fn.YAsX, ", "))
	}
	if len(fn.BodyLines) > 0 {
		fmt.Fprintf(&textB, "\nPython implementation:\n")
		for _, l := range fn.BodyLines {
			textB.WriteString(l)
			textB.WriteByte('\n')
		}
	}

	rowCtx := buildPyRowContext(fn)

	varNames := make([]string, len(fn.Params))
	varDescs := make(map[string]string, len(fn.Params))
	for i, p := range fn.Params {
		varNames[i] = p.Name
		if p.Desc != "" {
			varDescs[p.Name] = p.Desc
		}
	}

	return RawFragment{
		URI:                  uri,
		Domain:               fn.Domain,
		Text:                 textB.String(),
		NotebookLMRowContext: rowCtx,
		PreParsed: &PreParsedEquation{
			Name:      snakeToTitle(fn.Name),
			Formula:   formula,
			Variables: varNames,
			VarDescs:  varDescs,
			Domain:    fn.Domain,
			SubDomain: fn.SubDomain,
		},
	}
}

func buildPyRowContext(fn ParsedPyFunction) string {
	var b strings.Builder
	b.WriteString("Finance equation function (from Python corpus):\n")
	fmt.Fprintf(&b, "- Function name: %s\n", fn.Name)
	fmt.Fprintf(&b, "- Human name: %s\n", snakeToTitle(fn.Name))
	fmt.Fprintf(&b, "- Domain: %s\n", fn.Domain)
	fmt.Fprintf(&b, "- Sub-domain: %s\n", fn.SubDomain)
	fmt.Fprintf(&b, "- Description: %s\n", fn.Function)
	if fn.ReturnDesc != "" {
		fmt.Fprintf(&b, "- Formula / return: %s\n", fn.ReturnDesc)
	}
	for _, p := range fn.Params {
		fmt.Fprintf(&b, "- Param %s: %s\n", p.Name, p.Desc)
	}
	if len(fn.YAsX) > 0 {
		fmt.Fprintf(&b, "- Cross-references: %s\n", strings.Join(fn.YAsX, ", "))
	}
	b.WriteString("\nSearch the notebook for material on this specific formula/concept. Use the domain and sub-domain to scope retrieval.")
	return b.String()
}


func snakeToTitle(s string) string {
	parts := strings.Split(s, "_")
	for i, p := range parts {
		if len(p) > 0 {
			parts[i] = strings.ToUpper(p[:1]) + p[1:]
		}
	}
	return strings.Join(parts, " ")
}
