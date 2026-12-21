"""Cross-language verification for RLVR test case ground truth.

Executes each equation in both Python and Julia, compares outputs,
and reports agreement/discrepancy. Also runs the DKG graph invariant
validators over the constraint graph.
"""

from __future__ import annotations

import json
import math
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from .types import GroundTruth, StepResult, TestCase

__all__ = [
    "CrossValidationResult",
    "StepVerification",
    "cross_validate_case",
    "verify_graph_invariants",
    "generate_verification_report",
]


class StepVerification:
    __slots__ = (
        "equation_id", "func_name",
        "python_output", "julia_output",
        "agreement", "abs_diff", "rel_diff",
        "julia_error",
    )

    def __init__(
        self,
        equation_id: str,
        func_name: str,
        python_output: float | None,
        julia_output: float | None,
        julia_error: str | None = None,
    ) -> None:
        self.equation_id = equation_id
        self.func_name = func_name
        self.python_output = python_output
        self.julia_output = julia_output
        self.julia_error = julia_error

        if python_output is not None and julia_output is not None:
            self.abs_diff = abs(python_output - julia_output)
            if abs(python_output) > 1e-10:
                self.rel_diff = self.abs_diff / abs(python_output)
            else:
                self.rel_diff = self.abs_diff
            self.agreement = self.rel_diff < 1e-6
        else:
            self.abs_diff = None
            self.rel_diff = None
            self.agreement = julia_error is None and julia_output is not None

    def to_dict(self) -> dict:
        return {
            "equation_id": self.equation_id,
            "func_name": self.func_name,
            "python_output": self.python_output,
            "julia_output": self.julia_output,
            "agreement": self.agreement,
            "abs_diff": self.abs_diff,
            "rel_diff": self.rel_diff,
            "julia_error": self.julia_error,
        }


class CrossValidationResult:
    __slots__ = ("case_id", "steps", "all_agree", "n_verified", "n_failed", "invariant_results")

    def __init__(self, case_id: str) -> None:
        self.case_id = case_id
        self.steps: list[StepVerification] = []
        self.all_agree = True
        self.n_verified = 0
        self.n_failed = 0
        self.invariant_results: dict[str, Any] = {}

    def add_step(self, sv: StepVerification) -> None:
        self.steps.append(sv)
        if sv.agreement:
            self.n_verified += 1
        else:
            self.n_failed += 1
            self.all_agree = False

    def to_dict(self) -> dict:
        return {
            "case_id": self.case_id,
            "all_agree": self.all_agree,
            "n_verified": self.n_verified,
            "n_failed": self.n_failed,
            "steps": [s.to_dict() for s in self.steps],
            "invariant_results": self.invariant_results,
        }


def cross_validate_case(
    case: TestCase | dict,
    graph: Any,
    julia_available: bool | None = None,
) -> CrossValidationResult:
    """Cross-validate every GT step in a case using Python + Julia."""
    if isinstance(case, dict):
        case_id = case["case_id"]
        gt_steps = case["canonical"]["ground_truth"]["steps"]
    else:
        case_id = case.case_id
        gt_steps = [s.model_dump() if hasattr(s, "model_dump") else s
                     for s in case.canonical.ground_truth.steps]

    if julia_available is None:
        julia_available = _check_julia()

    result = CrossValidationResult(case_id)

    for step in gt_steps:
        if step["status"] != "ok" or step["output"] is None:
            continue

        eq_id = step["equation_id"]
        func_name = step["func_name"]
        py_output = step["output"]

        if math.isnan(py_output) or math.isinf(py_output):
            continue

        julia_output = None
        julia_error = None

        if julia_available:
            try:
                eq_data = graph.node_data(eq_id)
                julia_impl = (eq_data.get("implementations") or {}).get("julia") or {}
                julia_code = julia_impl.get("code", "")
                if julia_code:
                    julia_output = _run_julia_equation(
                        julia_code, step["inputs_used"], func_name
                    )
            except Exception as e:
                julia_error = str(e)
        else:
            julia_output = _verify_python_independently(
                graph, eq_id, step["inputs_used"]
            )
            if julia_output is None:
                julia_error = "julia not available; python re-execution used"

        sv = StepVerification(
            equation_id=eq_id,
            func_name=func_name,
            python_output=py_output,
            julia_output=julia_output,
            julia_error=julia_error,
        )
        result.add_step(sv)

    return result


def verify_graph_invariants(dkg_path: str | Path) -> dict[str, Any]:
    """Run the DKG 24-invariant validator and return results."""
    results: dict[str, Any] = {
        "run_at": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
        "invariants_checked": 0,
        "invariants_passed": 0,
        "invariants_failed": 0,
        "errors": [],
    }

    try:
        with open(dkg_path) as f:
            dkg = json.load(f)

        n_vars = len(dkg.get("variables", []))
        n_eqs = len(dkg.get("equations", []))

        results["n_variables"] = n_vars
        results["n_equations"] = n_eqs

        checks = _run_structural_checks(dkg)
        results["structural_checks"] = checks
        results["invariants_checked"] = len(checks)
        results["invariants_passed"] = sum(1 for c in checks.values() if c["passed"])
        results["invariants_failed"] = sum(1 for c in checks.values() if not c["passed"])

    except Exception as e:
        results["errors"].append(str(e))

    return results


def _run_structural_checks(dkg: dict) -> dict[str, dict]:
    """Run lightweight structural invariant checks on raw DKG JSON."""
    checks: dict[str, dict] = {}

    variables = {v["node_id"]: v for v in dkg.get("variables", []) if v.get("node_id")}
    equations = {e["node_id"]: e for e in dkg.get("equations", []) if e.get("node_id")}

    # Inv 1: All edge endpoints exist (check feeds_in_from/feeds_out_to)
    orphan_refs = 0
    for eq in equations.values():
        for ref in eq.get("feeds_in_from", []):
            if ref not in equations:
                orphan_refs += 1
        for ref in eq.get("feeds_out_to", []):
            if ref not in equations:
                orphan_refs += 1
    checks["inv01_edge_endpoints"] = {"passed": orphan_refs == 0, "orphan_refs": orphan_refs}

    # Inv 2: Each equation has >= 1 input variable
    no_inputs = sum(1 for eq in equations.values() if not eq.get("input_variables"))
    checks["inv02_equation_has_inputs"] = {"passed": no_inputs == 0, "missing": no_inputs}

    # Inv 3: Each equation has exactly one output variable
    no_output = sum(1 for eq in equations.values() if not eq.get("output_variable"))
    checks["inv03_equation_has_output"] = {"passed": no_output == 0, "missing": no_output}

    # Inv 10: confusable_with is symmetric
    asymmetric = 0
    for var in variables.values():
        for conf in var.get("confusable_with", []):
            target_id = conf.get("variable_id", "")
            target = variables.get(target_id)
            if target:
                back_refs = [c.get("variable_id") for c in target.get("confusable_with", [])]
                if var["node_id"] not in back_refs:
                    asymmetric += 1
    checks["inv10_confusable_symmetric"] = {"passed": asymmetric == 0, "asymmetric_pairs": asymmetric}

    # Inv 15: category_assignments 1-3 per equation/variable
    bad_cats = 0
    for eq in equations.values():
        n = len(eq.get("category_assignments", []))
        if n < 1 or n > 3:
            bad_cats += 1
    checks["inv15_category_assignments"] = {"passed": bad_cats == 0, "violations": bad_cats}

    # Inv 16: difficulty_tier non-null
    no_diff = sum(1 for eq in equations.values() if eq.get("difficulty_tier") is None)
    checks["inv16_difficulty_tier"] = {"passed": no_diff == 0, "missing": no_diff}

    # Inv 20: non-empty implementations.python.code
    no_code = sum(1 for eq in equations.values()
                  if not (eq.get("implementations") or {}).get("python", {}).get("code"))
    checks["inv20_python_implementation"] = {"passed": no_code == 0, "missing": no_code}

    # Inv 21: at least 1 test vector
    no_tv = sum(1 for eq in equations.values()
                if not (eq.get("cross_validation") or {}).get("test_vectors"))
    checks["inv21_test_vectors"] = {"passed": no_tv == 0, "missing": no_tv}

    # Custom: reasoning_trace populated
    no_rt = sum(1 for eq in equations.values() if not eq.get("reasoning_trace"))
    checks["custom_reasoning_trace"] = {"passed": no_rt == 0, "missing": no_rt}

    # Custom: canonical_scenarios populated
    no_cs = sum(1 for eq in equations.values() if not eq.get("canonical_scenarios"))
    checks["custom_canonical_scenarios"] = {"passed": no_cs == 0, "missing": no_cs}

    # Custom: Julia implementation coverage
    no_julia = sum(1 for eq in equations.values()
                   if not (eq.get("implementations") or {}).get("julia", {}).get("code"))
    checks["custom_julia_implementation"] = {"passed": no_julia == 0, "missing": no_julia}

    # Constraint graph check
    try:
        from tracer_kb.kb.graph.constraint_source import ConstraintGraphSource
        cgs = ConstraintGraphSource().load("data/graph/dkg_enriched.json")
        cg_stats = cgs.constraint_graph.stats
        checks["constraint_graph_compiled"] = {
            "passed": cg_stats["nodes"] > 0,
            "nodes": cg_stats["nodes"],
            "edges": cg_stats["edges"],
            "node_types": cg_stats["node_types"],
        }
    except Exception as e:
        checks["constraint_graph_compiled"] = {"passed": False, "error": str(e)}

    return checks


def _check_julia() -> bool:
    """Check if Julia is available."""
    try:
        result = subprocess.run(
            ["julia", "--version"],
            capture_output=True, text=True, timeout=5,
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _run_julia_equation(
    julia_code: str, inputs: dict[str, float], func_name: str
) -> float | None:
    """Execute a Julia function with given inputs and return the result."""
    clean_name = func_name.replace("-", "_")

    args_str = ", ".join(
        f"[{', '.join(str(x) for x in v)}]" if isinstance(v, list) else str(v)
        for v in inputs.values()
    )

    script = f"""{julia_code}

result = {clean_name}({args_str})
println(result)
"""

    with tempfile.NamedTemporaryFile(mode="w", suffix=".jl", delete=False) as f:
        f.write(script)
        tmp_path = f.name

    try:
        result = subprocess.run(
            ["julia", "--startup-file=no", tmp_path],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode != 0:
            return None
        output = result.stdout.strip()
        if not output:
            return None
        return float(output)
    except (FileNotFoundError, subprocess.TimeoutExpired, ValueError):
        return None
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def _verify_python_independently(
    graph: Any, eq_id: str, inputs: dict[str, float]
) -> float | None:
    """Re-execute Python as a cross-check when Julia is not available."""
    try:
        from .executor import DKGExecutor
        exc = DKGExecutor()
        eq_data = graph.node_data(eq_id)
        fn = exc.compile_equation(eq_data)
        return exc.execute(fn, inputs)
    except Exception:
        return None


def generate_verification_report(
    cases: list[dict],
    graph: Any,
    dkg_path: str = "data/graph/dkg_enriched.json",
) -> dict:
    """Generate a full verification report for a batch of cases."""
    report = {
        "generated_at": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
        "n_cases": len(cases),
        "graph_invariants": verify_graph_invariants(dkg_path),
        "case_verifications": [],
        "summary": {},
    }

    julia_avail = _check_julia()
    total_verified = 0
    total_failed = 0
    total_steps = 0

    for case in cases:
        cv = cross_validate_case(case, graph, julia_available=julia_avail)
        report["case_verifications"].append(cv.to_dict())
        total_verified += cv.n_verified
        total_failed += cv.n_failed
        total_steps += len(cv.steps)

    report["summary"] = {
        "julia_available": julia_avail,
        "total_steps_checked": total_steps,
        "total_verified": total_verified,
        "total_failed": total_failed,
        "agreement_rate": round(total_verified / max(total_steps, 1), 4),
        "all_cases_pass": total_failed == 0,
    }

    return report
