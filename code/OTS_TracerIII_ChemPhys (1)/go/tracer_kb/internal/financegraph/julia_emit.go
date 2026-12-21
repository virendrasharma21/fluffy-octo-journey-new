package financegraph

import (
	"fmt"
	"regexp"
	"strings"
	"unicode"

	"tracer-iii/orchestrator/tracer_kb/internal/pyparse"
)

// EmitJuliaReference emits runnable Julia when the Python body is a simple scalar
// numeric pipeline; otherwise it embeds Python in a block comment and errors at runtime.
func EmitJuliaReference(fn *pyparse.ParsedPyFunction, humanName, formula string) string {
	jname := juliaIdent(fn.Name)
	sig := juliaParamSig(fn)
	doc := fmt.Sprintf("%s\nCorpus formula: %s", humanName, oneLine(formula))

	if body, ok := tryJuliaPortableBody(fn); ok {
		var b strings.Builder
		fmt.Fprintf(&b, "\"\"\"\n    %s\n\"\"\"\n", doc)
		fmt.Fprintf(&b, "function %s(%s)\n", jname, sig)
		b.WriteString(body)
		b.WriteString("end\n")
		return b.String()
	}

	var b strings.Builder
	fmt.Fprintf(&b, "\"\"\"\n    %s\n\"\"\"\n", doc)
	fmt.Fprintf(&b, "function %s(%s)\n", jname, sig)
	b.WriteString("    #=  Python reference (not auto-ported — needs manual Julia):\n")
	for _, line := range fn.BodyLines {
		b.WriteString("    ")
		b.WriteString(strings.TrimRight(line, "\n"))
		b.WriteByte('\n')
	}
	b.WriteString("    =#\n")
	b.WriteString("    error(\"Julia port pending — see Python block comment above\")\n")
	b.WriteString("end\n")
	return b.String()
}

func juliaParamSig(fn *pyparse.ParsedPyFunction) string {
	var sig strings.Builder
	first := true
	for _, p := range fn.Params {
		if isSkippedParam(p.Name) {
			continue
		}
		if !first {
			sig.WriteString(", ")
		}
		first = false
		fmt.Fprintf(&sig, "%s::Real", juliaIdent(p.Name))
	}
	return sig.String()
}

// tryJuliaPortableBody returns indented Julia lines including a terminating return, or false.
func tryJuliaPortableBody(fn *pyparse.ParsedPyFunction) (string, bool) {
	lines := meaningfulPythonLines(fn.BodyLines)
	if len(lines) == 0 {
		return "", false
	}
	paramNames := paramJuliaNames(fn)
	if len(lines) == 1 {
		expr, ok := extractReturnExpr(lines[0])
		if !ok {
			return "", false
		}
		jx, ok := translatePyExprToJulia(expr, paramNames, nil)
		if !ok {
			return "", false
		}
		return "    return " + jx + "\n", true
	}
	locals := make(map[string]struct{})
	var b strings.Builder
	for i, line := range lines {
		last := i == len(lines)-1
		if last {
			expr, ok := extractReturnExpr(line)
			if !ok {
				return "", false
			}
			jx, ok := translatePyExprToJulia(expr, paramNames, locals)
			if !ok {
				return "", false
			}
			fmt.Fprintf(&b, "    return %s\n", jx)
			return b.String(), true
		}
		name, rhs, ok := parseSimpleAssign(line)
		if !ok {
			return "", false
		}
		jx, ok := translatePyExprToJulia(rhs, paramNames, locals)
		if !ok {
			return "", false
		}
		jn := juliaIdent(name)
		locals[jn] = struct{}{}
		fmt.Fprintf(&b, "    %s = %s\n", jn, jx)
	}
	return "", false
}

func paramJuliaNames(fn *pyparse.ParsedPyFunction) map[string]struct{} {
	m := make(map[string]struct{})
	for _, p := range fn.Params {
		if isSkippedParam(p.Name) {
			continue
		}
		m[juliaIdent(p.Name)] = struct{}{}
	}
	return m
}

func meaningfulPythonLines(body []string) []string {
	var out []string
	for _, line := range body {
		t := strings.TrimSpace(line)
		if t == "" || strings.HasPrefix(t, "#") {
			continue
		}
		if strings.HasPrefix(t, "import ") || strings.HasPrefix(t, "from ") {
			continue
		}
		out = append(out, t)
	}
	return out
}

func extractReturnExpr(line string) (string, bool) {
	t := strings.TrimSpace(line)
	if !strings.HasPrefix(t, "return") {
		return "", false
	}
	rest := strings.TrimSpace(strings.TrimPrefix(t, "return"))
	if rest == "" {
		return "", false
	}
	return rest, true
}

var reSimpleAssign = regexp.MustCompile(`^([A-Za-z_]\w*)\s*=\s*(.+)$`)

func parseSimpleAssign(line string) (name, rhs string, ok bool) {
	m := reSimpleAssign.FindStringSubmatch(strings.TrimSpace(line))
	if len(m) != 3 {
		return "", "", false
	}
	return m[1], m[2], true
}

// translatePyExprToJulia maps a subset of scalar numpy/math Python to Julia.
func translatePyExprToJulia(py string, params, locals map[string]struct{}) (string, bool) {
	s := strings.TrimSpace(py)
	if s == "" || !exprLooksSafe(s) {
		return "", false
	}
	// Normalize common calls before substring checks below.
	s = strings.ReplaceAll(s, "**", "^")
	s = strings.ReplaceAll(s, "True", "true")
	s = strings.ReplaceAll(s, "False", "false")
	s = replaceNumpyMathCalls(s)
	s = strings.ReplaceAll(s, "math.", "")
	if strings.Contains(s, "np.") || strings.Contains(s, "pd.") {
		return "", false
	}
	if !identifiersResolved(s, params, locals) {
		return "", false
	}
	return s, true
}

func exprLooksSafe(s string) bool {
	lower := strings.ToLower(s)
	blocked := []string{
		"import", "exec", "eval", "__", "lambda", "try", "except", "raise",
		"open(", "print(", "path", "os.", "sys.", "json", "pickle",
		"for ", "while ", "if ", "else", " in ", " is ", "pass", "yield",
		" and ", " or ", " not ",
		"def ", "class ", "await", "async",
		"np.", "pd.", "sm.", "talib", "statsmodels", "scipy",
		"'", "\"", "[", "]", "{", "}",
		"len(", "range(", "zip(", "map(", "filter(",
	}
	for _, b := range blocked {
		if strings.Contains(lower, b) {
			return false
		}
	}
	return true
}

// replaceNumpyMathCalls rewrites a small whitelist of numpy/math calls to Julia-ish names.
func replaceNumpyMathCalls(s string) string {
	replacers := []struct{ old, new string }{
		{"np.sqrt(", "sqrt("},
		{"np.cbrt(", "cbrt("},
		{"np.exp(", "exp("},
		{"np.log(", "log("},
		{"np.log10(", "log10("},
		{"np.abs(", "abs("},
		{"np.minimum(", "min("},
		{"np.maximum(", "max("},
		{"np.sign(", "sign("},
		{"np.round(", "round("},
		{"np.floor(", "floor("},
		{"np.ceil(", "ceil("},
		{"np.sin(", "sin("},
		{"np.cos(", "cos("},
		{"np.tan(", "tan("},
	}
	out := s
	for _, r := range replacers {
		out = strings.ReplaceAll(out, r.old, r.new)
	}
	return out
}

var reIdentifier = regexp.MustCompile(`[A-Za-z_]\w*`)

func identifiersResolved(expr string, params, locals map[string]struct{}) bool {
	allowedFuncs := map[string]struct{}{
		"sqrt": {}, "cbrt": {}, "exp": {}, "log": {}, "log10": {}, "abs": {},
		"min": {}, "max": {}, "sign": {}, "round": {}, "floor": {}, "ceil": {},
		"sin": {}, "cos": {}, "tan": {}, "true": {}, "false": {},
	}
	seen := reIdentifier.FindAllString(expr, -1)
	for _, id := range seen {
		idl := strings.ToLower(id)
		if _, ok := allowedFuncs[idl]; ok {
			continue
		}
		if _, ok := params[id]; ok {
			continue
		}
		if _, ok := locals[id]; ok {
			continue
		}
		return false
	}
	return true
}

func isSkippedParam(name string) bool {
	n := strings.TrimSpace(strings.ToLower(name))
	return n == "" || n == "self"
}

func juliaIdent(s string) string {
	s = strings.TrimSpace(s)
	if s == "" {
		return "arg"
	}
	var b strings.Builder
	for i, r := range s {
		if i == 0 && unicode.IsDigit(r) {
			b.WriteByte('_')
		}
		if unicode.IsLetter(r) || unicode.IsDigit(r) || r == '_' {
			b.WriteRune(r)
		} else {
			b.WriteByte('_')
		}
	}
	out := b.String()
	if out == "" {
		return "arg"
	}
	return out
}

func oneLine(s string) string {
	s = strings.ReplaceAll(s, "\n", " ")
	s = strings.Join(strings.Fields(s), " ")
	if len(s) > 200 {
		return s[:197] + "..."
	}
	return s
}
