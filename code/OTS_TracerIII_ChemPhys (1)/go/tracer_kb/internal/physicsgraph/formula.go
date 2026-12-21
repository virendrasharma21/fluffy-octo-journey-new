package physicsgraph

import (
	"fmt"
	"regexp"
	"strings"
)

// OutputComponent is one component of a multi-output (tuple/dict) return [B2].
type OutputComponent struct {
	Name string `json:"name"`
	Expr string `json:"expr"`
}

var (
	// non-closed-form signals: iterative / numeric / symbolic-solver bodies whose
	// "formula" cannot be a single algebraic expression. GT for these comes from
	// EXECUTION (Cluster D), so the formula field stays descriptive.
	reNonClosed = regexp.MustCompile(
		`\b(quad|dblquad|tplquad|nquad|romberg|quadrature|simpson|cumulative_trapezoid|` +
			`fsolve|brentq|newton|bisect|ridder|root_scalar|root\(|minimize|minimize_scalar|` +
			`curve_fit|least_squares|odeint|solve_ivp|solve_bvp|eig|eigh|eigvals|eigvalsh|svd|` +
			`np\.linalg|interp1d|interpn|griddata|_safe_derivative|_safe_jacobian|derivative\(|` +
			`differentiate|sp\.solve|sp\.dsolve|sp\.integrate|nsolve|fixed_point|cumtrapz)\b`)
	reBareName    = regexp.MustCompile(`^[A-Za-z_]\w*$`)
	reSimpleAssign = regexp.MustCompile(`^([A-Za-z_]\w*)\s*=\s*(.+)$`)
)

// resolveReturnFormula extracts a best-effort symbolic formula from the body's
// return statement(s) and classifies the return shape. It runs on RAW Python
// (keeps np.*/brackets) and is NEVER routed through a safety gate -- the finance
// julia_emit gate would reject nearly every physics body [Cluster C / B1].
//
// kind in: scalar | tuple | dict | branched | non_closed_form | none
func resolveReturnFormula(body []string) (formula, kind string, outputs []OutputComponent) {
	var returns []string
	assigns := map[string]string{}
	nonClosed := false

	for _, line := range body {
		t := strings.TrimSpace(line)
		if t == "" || strings.HasPrefix(t, "#") {
			continue
		}
		if reNonClosed.MatchString(t) {
			nonClosed = true
		}
		if t == "return" {
			returns = append(returns, "")
		} else if strings.HasPrefix(t, "return ") {
			returns = append(returns, strings.TrimSpace(t[len("return "):]))
		} else if m := reSimpleAssign.FindStringSubmatch(t); m != nil {
			assigns[m[1]] = strings.TrimSpace(m[2]) // last assignment wins
		}
	}

	if len(returns) == 0 {
		return "", "none", nil
	}
	branched := len(returns) > 1
	expr := returns[len(returns)-1]
	if expr == "" {
		return "", "none", nil
	}

	// backtrack a bare-name return one level (return g -> g's RHS).
	if reBareName.MatchString(expr) {
		if rhs, ok := assigns[expr]; ok && rhs != "" {
			expr = rhs
		}
	}

	shape := "scalar"
	if strings.HasPrefix(expr, "{") && strings.HasSuffix(expr, "}") {
		shape = "dict"
		outputs = parseDictReturn(expr)
	} else {
		inner := expr
		if strings.HasPrefix(inner, "(") && strings.HasSuffix(inner, ")") {
			inner = inner[1 : len(inner)-1]
		}
		parts := splitTopLevel(inner, ',')
		// trim a trailing empty part from a trailing comma
		for len(parts) > 0 && strings.TrimSpace(parts[len(parts)-1]) == "" {
			parts = parts[:len(parts)-1]
		}
		if len(parts) > 1 {
			shape = "tuple"
			for idx, pp := range parts {
				outputs = append(outputs, OutputComponent{
					Name: fmt.Sprintf("out_%d", idx),
					Expr: strings.TrimSpace(pp),
				})
			}
		}
	}

	kind = shape
	if nonClosed {
		kind = "non_closed_form"
	} else if branched && shape == "scalar" {
		kind = "branched"
	}
	return expr, kind, outputs
}

// parseDictReturn splits a dict-literal return {'k': expr, ...} into components
// (best-effort; values are arbitrary expressions, keys may be quoted).
func parseDictReturn(expr string) []OutputComponent {
	inner := strings.TrimSpace(expr)
	if strings.HasPrefix(inner, "{") && strings.HasSuffix(inner, "}") {
		inner = inner[1 : len(inner)-1]
	}
	var out []OutputComponent
	for _, part := range splitTopLevel(inner, ',') {
		part = strings.TrimSpace(part)
		if part == "" {
			continue
		}
		colon := indexTopLevel(part, ':')
		if colon < 0 {
			continue
		}
		key := strings.TrimSpace(part[:colon])
		key = strings.Trim(key, "'\"")
		val := strings.TrimSpace(part[colon+1:])
		out = append(out, OutputComponent{Name: key, Expr: val})
	}
	return out
}
