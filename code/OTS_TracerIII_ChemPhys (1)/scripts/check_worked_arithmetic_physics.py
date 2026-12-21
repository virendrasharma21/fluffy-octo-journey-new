"""Deterministic per-step arithmetic verifier for physics RLVR cases.

The ideal-response author (M3) writes a worked derivation and, since the endpoint of each
step is FORCED to the frozen ground-truth output, the shown arithmetic in between can silently
disagree with it -- the two failure modes the grok-500 audit isolated:

  * SYMBOLIC DRIFT ("a+b" written where the code computes "a-b"): the substituted expression
    evaluates to the wrong number, yet the printed result is the forced GT.
  * ARITHMETIC DRIFT ("1+1=3 because 3 is forced"): the shown steps do not actually produce the
    number the step reports.

C7/C8/C17 only check that the author *typed* the GT output and *used* the GT inputs; nothing
re-executes what the author wrote. This module does: it re-evaluates the author's own machine-
readable `worked_steps` through a real (whitelisted-AST) arithmetic evaluator and requires

    eval(substituted)  ==  stated value  ==  frozen GT output      (within a generous tol),

so a step that is internally inconsistent, or whose shown arithmetic does not reach the GT, is
flagged for the fixer. Deterministic, sibling to check_case_coherence_physics.py; no LLM.

`verify_worked_steps(case_result, gt_json) -> (critical, warnings)` -- criticals join the
fixer's fix_list (fixer-loop first; the case is only discarded if the fixer cannot converge).
"""
from __future__ import annotations

import ast
import math
import re
from typing import Any

# Relative tolerance CEILING for the re-evaluated arithmetic. Sign flips, dropped/added factors,
# and forced landings are orders-of-magnitude / O(1) discrepancies; hand-rounding of shown
# intermediate digits is <<1%. 2% separates those, so genuine blunders are caught without
# false-flagging (a false positive would loop the fixer needlessly).
#
# But a FIXED 2% is wider than the band the model is graded at. stump-audit-4, case_2687: the
# golden truncated H_Lambda and t to 4 s.f. BEFORE forming an exponent, so exp() amplified the
# error to 1.96% -- under this ceiling by 0.04 percentage points, and therefore passed, while
# the case is graded at 1%. Any arithmetic slack wider than half the grading band is a hole by
# construction, so the effective tolerance is now min(2%, 0.5 x band); see `_arith_tol`.
_ARITH_TOL = 2e-2
# The stated final value should equal the frozen GT closely (the author transcribes it); allow
# 4-sig-fig rounding of the printed final.
_VALUE_TOL = 2e-3

# A step is NUMERICAL (no hand arithmetic to re-check -- rcgs_v2 §7.4) when its solve_method /
# formula_kind marks integration, root-finding, optimization, an ODE/eigen/FFT solve, or a
# non-closed-form/branched routine. For these we still require value == GT, but do NOT demand a
# re-evaluable `substituted`.
_NUMERICAL_MARKERS = (
    "integrate", "integral", "quad", "root", "optim", "minimize", "ode",
    "non_closed", "nonclosed", "branched", "numeric", "eigen", "fft", "solve",
    "fit", "montecarlo", "monte_carlo", "iterat",
)

_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")
_SUPER_CHARS = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻"
_SUPER_RUN = re.compile("[" + _SUPER_CHARS + "]+")

_ALLOWED_FUNCS = {
    "sqrt": math.sqrt, "cbrt": lambda x: math.copysign(abs(x) ** (1.0 / 3.0), x),
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan, "atan2": math.atan2,
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    "exp": math.exp, "expm1": math.expm1,
    "log": math.log, "ln": math.log, "log10": math.log10, "log2": math.log2, "log1p": math.log1p,
    "abs": abs, "fabs": math.fabs, "pow": math.pow, "hypot": math.hypot,
    "floor": math.floor, "ceil": math.ceil, "factorial": lambda x: float(math.factorial(int(x))),
    "radians": math.radians, "degrees": math.degrees,
    "gamma": math.gamma, "lgamma": math.lgamma, "erf": math.erf, "erfc": math.erfc,
}
_ALLOWED_CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}
_ALLOWED_MODULES = {"math", "np", "numpy", "cmath"}


def _clean_numeric_str(s: str) -> str:
    """Normalise a prose numeric/expression string toward Python arithmetic syntax: a superscript
    run is a POWER ('10¹⁶' -> '10**(16)', 'x²' -> 'x**(2)'), ×/· -> *, unicode minus -> -, ^ -> **,
    drop thousands commas."""
    s = _SUPER_RUN.sub(lambda m: "**(" + m.group(0).translate(_SUP) + ")", s)
    s = s.replace("−", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    s = s.replace("^", "**")
    s = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", s)   # 2,148,000 -> 2148000
    return s.strip()


def _to_float(v: Any) -> float | None:
    """Coerce a JSON number or a prose numeric token ('1.493e16', '1.493 × 10^16') to float."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(float(v)) else None
    if not isinstance(v, str):
        return None
    s = _clean_numeric_str(v)
    # direct float first (fast path for '1.493e16', '-2.0'); strip a leading numeric token
    m = re.search(r"^[-+]?\d[\d]*\.?\d*(?:[eE][-+]?\d+)?\s*$", s)
    if m:
        try:
            f = float(m.group(0))
            return f if math.isfinite(f) else None
        except ValueError:
            return None
    # otherwise evaluate the (now-normalised) arithmetic: '1.493 * 10**(16)', '(2.85e8)**2', ...
    return safe_eval_arith(s)


def _resolve_func(node: ast.AST):
    if isinstance(node, ast.Name) and node.id in _ALLOWED_FUNCS:
        return _ALLOWED_FUNCS[node.id]
    if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
            and node.value.id in _ALLOWED_MODULES and node.attr in _ALLOWED_FUNCS):
        return _ALLOWED_FUNCS[node.attr]
    raise ValueError("disallowed function")


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("non-numeric constant")
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        v = _eval_node(node.operand)
        return v if isinstance(node.op, ast.UAdd) else -v
    if isinstance(node, ast.BinOp):
        lo, ro, op = _eval_node(node.left), _eval_node(node.right), node.op
        if isinstance(op, ast.Add):
            return lo + ro
        if isinstance(op, ast.Sub):
            return lo - ro
        if isinstance(op, ast.Mult):
            return lo * ro
        if isinstance(op, ast.Div):
            return lo / ro
        if isinstance(op, ast.FloorDiv):
            return lo // ro
        if isinstance(op, ast.Mod):
            return lo % ro
        if isinstance(op, ast.Pow):
            return lo ** ro
        raise ValueError("disallowed operator")
    if isinstance(node, ast.Name):
        if node.id in _ALLOWED_CONSTS:
            return _ALLOWED_CONSTS[node.id]
        raise ValueError(f"disallowed name {node.id}")
    if isinstance(node, ast.Attribute):
        if (isinstance(node.value, ast.Name) and node.value.id in _ALLOWED_MODULES
                and node.attr in _ALLOWED_CONSTS):
            return _ALLOWED_CONSTS[node.attr]
        raise ValueError("disallowed attribute")
    if isinstance(node, ast.Call):
        if node.keywords:
            raise ValueError("kwargs not allowed")
        fn = _resolve_func(node.func)
        return float(fn(*[_eval_node(a) for a in node.args]))
    raise ValueError(f"disallowed node {type(node).__name__}")


def safe_eval_arith(expr: str) -> float | None:
    """Evaluate a pure-numeric arithmetic expression via a whitelisted AST (no names except
    pi/e/tau, no attributes except math.*, only arithmetic + whitelisted math functions).
    Returns None if the string is not a clean numeric expression (e.g. carries units) -- the
    verifier then simply cannot re-check that step rather than false-flagging it."""
    if not expr or not isinstance(expr, str):
        return None
    s = _clean_numeric_str(expr)
    # strip a trailing '= result' the author may have appended
    if "=" in s:
        s = s.split("=", 1)[0].strip()
    if not s or not re.search(r"\d", s):
        return None
    try:
        tree = ast.parse(s, mode="eval")
        v = _eval_node(tree)
        return v if math.isfinite(v) else None
    except Exception:      # noqa: BLE001  -- unparseable/units-bearing -> not checkable
        return None


def _rel_close(a: float | None, b: float | None, tol: float) -> bool:
    if a is None or b is None:
        return False
    d = abs(a - b)
    return d <= 1e-12 or d <= tol * max(abs(a), abs(b), 1e-300)


def _fmt(x: float | None) -> str:
    if x is None:
        return "?"
    if x == 0:
        return "0"
    if abs(x) < 1e-3 or abs(x) >= 1e4:
        return f"{x:.4e}"
    return f"{x:.6g}"


def _scalar_gt(step: dict, gt_json: dict | None = None) -> float | None:
    """The step's frozen GT number to check the shown arithmetic against, or None.

    For a plain scalar step this is ``output``. For a MULTI-OUTPUT step (dict / vector /
    complex) ``output`` is a container, so the number that matters is the GRADED one: the
    terminal component named by the case's ``asked_component`` marker. Without this, a
    multi-output case is verified against NOTHING -- the step is skipped as non-scalar and,
    with no scalar steps left, ``worked_steps`` is not even required -- so the graded
    answer's arithmetic would ship unchecked, which is precisely the golden-value drift
    this checker exists to catch.
    """
    if step.get("status", "ok") != "ok":
        return None
    out = step.get("output")
    if isinstance(out, bool) or not isinstance(out, (int, float)):
        ac = (gt_json or {}).get("asked_component") or {}
        if not ac.get("verified"):
            return None
        eid = str(step.get("equation_id") or "")
        fn = str(step.get("func_name") or "")
        if (str(ac.get("equation_id") or "") != eid
                and str(ac.get("func_name") or "") != fn):
            return None
        tpath = str(ac.get("terminal_path") or "")
        for c in ((step.get("output_gt") or {}).get("components") or []):
            if isinstance(c, dict) and str(c.get("path", "")) == tpath:
                v = c.get("value")
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    return None
                return float(v) if math.isfinite(float(v)) else None
        return None
    return float(out) if math.isfinite(float(out)) else None


def _is_numerical(step: dict) -> bool:
    marker = f"{step.get('solve_method', '')} {step.get('formula_kind', '')}".lower()
    return any(m in marker for m in _NUMERICAL_MARKERS)


def _grading_band(step: dict) -> float | None:
    """The tightest relative tolerance this step is actually graded at, or None."""
    band: float | None = None
    og = step.get("output_gt")
    if isinstance(og, dict):
        for c in (og.get("components") or []):
            if not isinstance(c, dict):
                continue
            try:
                t = float(c.get("tol_rel"))
            except (TypeError, ValueError):
                continue
            if t > 0:
                band = t if band is None else min(band, t)
    if band is None:
        try:
            t = float(step.get("tolerance") or 0.0)
            band = t if t > 0 else None
        except (TypeError, ValueError):
            band = None
    return band


def _arith_tol(step: dict) -> float:
    """Arithmetic slack for one step: never wider than HALF the band it is graded at.

    A 4-significant-figure display rounds at ~5e-5 relative, so 0.5 x a 1% band leaves two
    orders of magnitude of headroom for legitimate hand-rounding while closing the
    exponent-amplification hole (case_2687).
    """
    band = _grading_band(step)
    return min(_ARITH_TOL, 0.5 * band) if band else _ARITH_TOL


def verify_worked_steps(case_result: dict, gt_json: dict) -> tuple[list[str], list[str]]:
    """Re-evaluate the author's machine-readable worked_steps against the frozen GT.

    Returns (critical, warnings). Criticals are routed to the fixer's fix_list:
      * a scalar step present in GT but absent from worked_steps;
      * a stated final value that disagrees with the frozen GT output;
      * a re-evaluable `substituted` expression that does not equal its own stated value, or
        does not reach the GT output (the shown arithmetic does not produce the number).
    Warnings are advisory (e.g. a closed-form step whose `substituted` is not machine-checkable,
    or a captured solver intermediate that never appears in the shown work)."""
    crit: list[str] = []
    warn: list[str] = []

    gt_steps = {s.get("equation_id", ""): s for s in gt_json.get("steps", []) if s.get("equation_id")}
    # scalar, ok steps that SHOULD have a worked_step
    scalar_ids = {eid for eid, s in gt_steps.items() if _scalar_gt(s, gt_json) is not None}

    ws_list = case_result.get("worked_steps")
    if not isinstance(ws_list, list) or not ws_list:
        if scalar_ids:
            crit.append(
                "C30: worked_steps missing -- emit the machine-readable per-step arithmetic "
                "(one {equation_id, expr, substituted, value, unit} entry per scalar GT step) so "
                "each step's shown arithmetic can be re-evaluated against the frozen GT.")
        return crit, warn

    seen: set[str] = set()
    for ws in ws_list:
        if not isinstance(ws, dict):
            continue
        eid = ws.get("equation_id", "")
        step = gt_steps.get(eid)
        if step is None:
            warn.append(f"C30: worked_step references unknown equation_id '{eid}' (ignored).")
            continue
        seen.add(eid)
        gt_out = _scalar_gt(step, gt_json)
        if gt_out is None:
            continue      # non-scalar / failed step: not arithmetic-checkable here
        atol = _arith_tol(step)
        stated = _to_float(ws.get("value"))

        # (1) endpoint: stated final value must equal the frozen GT output
        if stated is None:
            crit.append(f"C30: step {eid} -- worked_step 'value' is missing/unparseable; state the "
                        f"final numeric result (= the frozen GT, {_fmt(gt_out)}).")
        elif not _rel_close(stated, gt_out, max(_VALUE_TOL, float(step.get("tolerance", 0) or 0))):
            crit.append(f"C30: step {eid} -- stated final value {_fmt(stated)} != frozen GT "
                        f"{_fmt(gt_out)}. The reported result must equal the ground truth.")

        # (2) self-consistency + reaches-GT: re-evaluate the shown substituted arithmetic
        sub = ws.get("substituted") or ws.get("expr_substituted") or ""
        computed = safe_eval_arith(sub)
        if computed is None:
            if not _is_numerical(step) and str(sub).strip():
                warn.append(f"C30: step {eid} -- 'substituted' is not machine-checkable "
                            f"(units/symbols present?): '{str(sub)[:80]}'. Write it as a pure "
                            f"numeric expression so the arithmetic can be verified.")
            elif not _is_numerical(step) and not str(sub).strip():
                warn.append(f"C30: step {eid} -- closed-form step has no 'substituted' expression "
                            f"to verify; include the numbers substituted into the equation.")
        else:
            target = stated if stated is not None else gt_out
            if not _rel_close(computed, target, atol):
                crit.append(
                    f"C30: step {eid} -- shown arithmetic '{str(sub)[:90]}' evaluates to "
                    f"{_fmt(computed)}, which does not match the stated result {_fmt(target)}. The "
                    f"written steps must actually produce the number (no forced 'a+b=wrong'/'1+1=3').")
            elif not _rel_close(computed, gt_out, atol):
                crit.append(
                    f"C30: step {eid} -- shown arithmetic '{str(sub)[:90]}' evaluates to "
                    f"{_fmt(computed)} but the frozen GT is {_fmt(gt_out)}. The derivation does not "
                    f"reach the ground truth; correct the equation/substitution (do not change GT).")

        # (3) solver-intermediate coverage (advisory): a captured code-true sub-result that never
        # surfaces in the shown work suggests the author skipped the real computation.
        inter = step.get("intermediates")
        if isinstance(inter, dict) and computed is not None:
            shown = _all_numbers(f"{ws.get('expr','')} {sub} {ws.get('value','')}")
            for name, iv in inter.items():
                fv = _to_float(iv)
                if fv is None or abs(fv) < 1e-12:
                    continue
                if gt_out is not None and _rel_close(fv, gt_out, atol):
                    continue      # the intermediate IS the output
                if not any(_rel_close(fv, s, atol) for s in shown):
                    warn.append(f"C30: step {eid} -- solver sub-result {name}={_fmt(fv)} does not "
                                f"appear in the shown work; verify the derivation traverses it.")

    # (4) C45(e) CARRY-FORWARD (advisory): a number in one step's shown work that equals an
    # EARLIER step's stated value times a power of ten -- but is not that value -- is the
    # signature of a unit slip carried between steps (stump-audit-4 case_293: eta = 27.962 m^2/s
    # in step 9 reappears as 2.796e-2 in step 10, a km/s-read-as-m/s error that squared into a
    # 1e6 error in the graded answer). Advisory, not critical: a legitimate in-line unit
    # conversion (m -> km) has the same shape, so this points a human at the step rather than
    # failing the case. C45(b) owns the single-line "X unit = Y SI" conversions.
    prior: list[tuple[str, float]] = []
    for ws in ws_list:
        if not isinstance(ws, dict):
            continue
        eid = ws.get("equation_id", "")
        sub_txt = f"{ws.get('expr','')} {ws.get('substituted') or ws.get('expr_substituted') or ''}"
        for num in _all_numbers(sub_txt):
            if num is None or num == 0.0 or not math.isfinite(num):
                continue
            for peid, pv in prior:
                if pv == 0.0 or peid == eid:
                    continue
                ratio = abs(num / pv)
                if ratio < 1e-12 or ratio > 1e12:
                    continue
                lg = math.log10(ratio)
                if abs(lg - round(lg)) < 1e-6 and round(lg) != 0 and abs(round(lg)) <= 9:
                    warn.append(
                        f"C45(e): step {eid} -- the shown work uses {_fmt(num)}, which is exactly "
                        f"10^{int(round(lg))} times step {peid}'s stated value {_fmt(pv)}. If that "
                        f"is a value carried forward rather than an intentional unit conversion, "
                        f"a decimal slip entered here.")
                    break
        v = _to_float(ws.get("value"))
        if v is not None and math.isfinite(v):
            prior.append((eid, v))

    missing = sorted(scalar_ids - seen)
    for eid in missing:
        crit.append(f"C30: step {eid} -- scalar GT step has no worked_step entry; add its "
                    f"{{equation_id, expr, substituted, value, unit}} so its arithmetic is verified.")
    return crit, warn


def _all_numbers(text: str) -> list[float]:
    out: list[float] = []
    s = _clean_numeric_str(text or "")
    for m in re.finditer(r"[-+]?\d[\d]*\.?\d*(?:e[-+]?\d+)?", s, re.IGNORECASE):
        try:
            f = float(m.group(0))
            if math.isfinite(f):
                out.append(f)
        except ValueError:
            continue
    return out
