package financegraph

import (
	"strings"
	"testing"

	"tracer-iii/orchestrator/tracer_kb/internal/pyparse"
)

func TestEmitJuliaReference_simpleReturn(t *testing.T) {
	fn := &pyparse.ParsedPyFunction{
		Name: "active_return",
		Params: []pyparse.PyParam{
			{Name: "portfolio_return"},
			{Name: "benchmark_return"},
		},
		BodyLines: []string{
			"    return portfolio_return - benchmark_return",
		},
	}
	out := EmitJuliaReference(fn, "Active Return", "AR = R_p - R_b")
	if strings.Contains(out, "error(\"Julia port pending") {
		t.Fatalf("expected runnable Julia, got stub:\n%s", out)
	}
	if !strings.Contains(out, "return portfolio_return - benchmark_return") {
		t.Fatalf("missing translated return:\n%s", out)
	}
	if !strings.Contains(out, "function active_return(portfolio_return::Real, benchmark_return::Real)") {
		t.Fatalf("bad signature:\n%s", out)
	}
}

func TestEmitJuliaReference_assignmentChain(t *testing.T) {
	fn := &pyparse.ParsedPyFunction{
		Name: "abnormal_earnings_growth",
		Params: []pyparse.PyParam{
			{Name: "eps_next"},
			{Name: "required_return"},
			{Name: "abnormal_growth_pv"},
		},
		BodyLines: []string{
			"    capitalized_earnings = eps_next / required_return",
			"    return capitalized_earnings + abnormal_growth_pv",
		},
	}
	out := EmitJuliaReference(fn, "Abnormal Earnings", "P = ...")
	if strings.Contains(out, "Julia port pending") {
		t.Fatalf("expected portable Julia:\n%s", out)
	}
	if !strings.Contains(out, "capitalized_earnings = eps_next / required_return") {
		t.Fatalf("missing assignment:\n%s", out)
	}
}

func TestEmitJuliaReference_rejects_numpy_body(t *testing.T) {
	fn := &pyparse.ParsedPyFunction{
		Name: "alpha",
		Params: []pyparse.PyParam{{Name: "returns"}, {Name: "factor_returns"}, {Name: "risk_free_rate"}},
		BodyLines: []string{
			"    returns = np.asarray(returns, dtype=float)",
			"    return np.mean(returns)",
		},
	}
	out := EmitJuliaReference(fn, "Alpha", "alpha")
	if !strings.Contains(out, "Julia port pending") {
		t.Fatalf("expected stub for numpy body, got:\n%s", out)
	}
}

func TestBuildParamDefinition_synthetic(t *testing.T) {
	got := buildParamDefinition("rate", "", "after_tax_cost", "After Tax Cost", "R * (1-T)")
	if !strings.Contains(got, "rate") || !strings.Contains(got, "After Tax Cost") {
		t.Fatal(got)
	}
}
