"""Deterministic ask-vs-answer gates (stump-audit-4).

Five checks, all pure and fail-safe (any parse failure returns ``[]``, never a false reject):

  C29-DET  check_stressor_consumed  -- a planted `distractor_value` must NOT be in `inputs_used`.
  C46      check_ask_unit_parity    -- the unit the prompt ASKS FOR and the unit the graded sink
                                       IS IN must have the same SI base-dimension exponents.
  C47      check_baked_literals     -- numeric literals baked into the backing function that are
                                       neither trivial, nor a physical constant, nor an input,
                                       must appear in prompt_md (worklist for C25).
  C48      check_zero_sink          -- a graded sink of exactly 0 cannot be graded at a RELATIVE
                                       tolerance: no answer can ever be within 1% of zero.
  C50      check_imperative_formula -- a relation the prompt states imperatively ("calculate
                                       p = tanh(J/kT)") must reproduce the graded sink.

Why deterministic: every one of these is a relation between two artefacts, and the LLM auditor
holds ~40 such relations at once against a ~33k-token payload. The three gates added after the
previous audit (C39/C40/C41) are the pattern these follow.

NOTE ON SCOPE — these do NOT duplicate existing gates:
  * C46 is DIMENSIONAL parity. C9b owns SI-PREFIX/scale parity (meV vs J) and explicitly routes
    "a genuinely DIFFERENT quantity" away to C8/C13; a m^-1-vs-m^-2 ask fell in the seam between
    them. C46 fires only when the base-dimension VECTORS differ, so it can never double-report a
    pure prefix slip.
  * C48 is exact-zero only. `regime_gate.check_gt_integrity` / `check_residual_is_structural_zero`
    own NEAR-zero (round-off and structural residuals) and both return early on exact 0.0;
    `conditioning._amplifications` also bails when the output is 0.0, so `check_insensitivity`
    (C41's real implementation) never sees the case. C48 closes exactly that hole and only for
    the GRADED SINK -- an intermediate step returning 0.0 (a SQUID in the zero-voltage state) is
    legitimate and is not touched.
  * C50 recomputes only a relation the PROMPT ITSELF states. C32 already forbids a stated relation
    that contradicts the GT, but its remedy path is "DELETE the relation", so an auditor routing
    there repairs the sentence and never notices the graded sink is a different quantity. C50
    reports against `final_answer`, not against a step.
"""
from __future__ import annotations

import ast
import math
import re
from typing import Any

# ---------------------------------------------------------------- SI dimension algebra
# (m, kg, s, A, K, mol, cd). Angle/dimensionless are the zero vector.
_BASE = ("m", "kg", "s", "A", "K", "mol", "cd")
_Z = (0,) * 7


def _v(**kw: int) -> tuple[int, ...]:
    return tuple(kw.get(b, 0) for b in _BASE)


_UNITS: dict[str, tuple[int, ...]] = {
    "": _Z, "1": _Z, "dimensionless": _Z, "arb": _Z, "count": _Z, "rad": _Z, "sr": _Z,
    "degree": _Z, "deg": _Z, "dB": _Z, "percent": _Z, "fraction": _Z,
    "m": _v(m=1), "kg": _v(kg=1), "s": _v(s=1), "A": _v(A=1), "K": _v(K=1),
    "mol": _v(mol=1), "cd": _v(cd=1),
    "g": _v(kg=1), "t": _v(kg=1), "u": _v(kg=1), "amu": _v(kg=1), "Da": _v(kg=1),
    "Hz": _v(s=-1), "Bq": _v(s=-1), "N": _v(kg=1, m=1, s=-2),
    "Pa": _v(kg=1, m=-1, s=-2), "bar": _v(kg=1, m=-1, s=-2), "atm": _v(kg=1, m=-1, s=-2),
    "J": _v(kg=1, m=2, s=-2), "eV": _v(kg=1, m=2, s=-2), "erg": _v(kg=1, m=2, s=-2),
    "cal": _v(kg=1, m=2, s=-2), "Ry": _v(kg=1, m=2, s=-2), "Ha": _v(kg=1, m=2, s=-2),
    "W": _v(kg=1, m=2, s=-3), "C": _v(A=1, s=1), "V": _v(kg=1, m=2, s=-3, A=-1),
    "F": _v(kg=-1, m=-2, s=4, A=2), "ohm": _v(kg=1, m=2, s=-3, A=-2),
    "Ohm": _v(kg=1, m=2, s=-3, A=-2), "S": _v(kg=-1, m=-2, s=3, A=2),
    "Wb": _v(kg=1, m=2, s=-2, A=-1), "T": _v(kg=1, s=-2, A=-1),
    "G": _v(kg=1, s=-2, A=-1), "gauss": _v(kg=1, s=-2, A=-1),
    "H": _v(kg=1, m=2, s=-2, A=-2), "lm": _v(cd=1), "lx": _v(cd=1, m=-2),
    "Gy": _v(m=2, s=-2), "Sv": _v(m=2, s=-2), "Ci": _v(s=-1),
    "L": _v(m=3), "liter": _v(m=3), "litre": _v(m=3), "barn": _v(m=2),
    "AU": _v(m=1), "pc": _v(m=1), "ly": _v(m=1), "angstrom": _v(m=1), "Ang": _v(m=1),
    "au": _v(m=1), "Mpc": _v(m=1), "kpc": _v(m=1), "yr": _v(s=1), "year": _v(s=1),
    "day": _v(s=1), "hr": _v(s=1), "h": _v(s=1), "min": _v(s=1), "Msun": _v(kg=1),
    "M_sun": _v(kg=1), "poise": _v(kg=1, m=-1, s=-1), "P": _v(kg=1, m=-1, s=-1),
    "St": _v(m=2, s=-1), "M": _v(mol=1, m=-3), "molar": _v(mol=1, m=-3),
}
# SI prefixes are dimensionally inert; C9b owns scale. Longest-first so "da" loses to "d".
_PREFIX = ("Y", "Z", "E", "P", "T", "G", "M", "k", "h", "da", "d", "c", "m",
           "u", "\u00b5", "\u03bc", "n", "p", "f", "a", "z", "y")
_NO_PREFIX = {"dimensionless", "arb", "count", "rad", "sr", "deg", "degree", "dB",
              "percent", "fraction", "min", "mol", "cd", "Pa", "Ci", "Gy", "Sv", "AU",
              "amu", "Da", "atm", "bar", "barn", "molar", "gauss", "gaussian"}


def _atom(tok: str) -> tuple[int, ...] | None:
    tok = tok.strip()
    if not tok:
        return _Z
    if tok in _UNITS:
        return _UNITS[tok]
    if tok not in _NO_PREFIX:
        for p in _PREFIX:
            if tok.startswith(p) and len(tok) > len(p):
                rest = tok[len(p):]
                if rest in _UNITS and rest not in _NO_PREFIX:
                    return _UNITS[rest]
    return None


_TOK = re.compile(r"([A-Za-z\u00b5\u03bc_]+)\s*(?:\^|\*\*)?\s*(-?\d+)?")


def si_dims(unit: str | None) -> tuple[int, ...] | None:
    """SI base-dimension exponent vector of a unit string, or ``None`` if unparseable.

    Handles ``m^-2``, ``C/(m^2*K)``, ``kg m^2 s^-3 A^-1``, ``W/K``, ``rad/s``, ``C/(s*J)``.
    """
    if unit is None:
        return None
    u = str(unit).strip()
    if not u:
        return _Z
    u = u.replace("\u00b7", "*").replace("\u22c5", "*").replace("\u2212", "-")
    u = re.sub(r"\s+", " ", u)
    if u.lower() in ("dimensionless", "unitless", "none", "n/a", "-", "1"):
        return _Z
    # Split on the top-level "/" (only the first; "a/b/c" is left-assoc).
    depth = 0
    num, den = u, ""
    for i, ch in enumerate(u):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "/" and depth == 0:
            num, den = u[:i], u[i + 1:]
            break
    out = [0] * 7

    def accum(expr: str, sign: int) -> bool:
        expr = expr.strip().strip("()").strip()
        if not expr:
            return True
        for part in re.split(r"[*\s]+", expr):
            part = part.strip().strip("()")
            if not part:
                continue
            m = _TOK.fullmatch(part)
            if not m:
                return False
            base, exp = m.group(1), int(m.group(2) or 1)
            vec = _atom(base)
            if vec is None:
                return False
            for k in range(7):
                out[k] += sign * exp * vec[k]
        return True

    if not accum(num, 1):
        return None
    if den:
        # A parenthesised denominator is one group; a bare one is everything after "/".
        if not accum(den, -1):
            return None
    return tuple(out)


def _fmt(vec: tuple[int, ...]) -> str:
    parts = [f"{b}^{e}" for b, e in zip(_BASE, vec) if e]
    return "*".join(parts) or "dimensionless"


# ---------------------------------------------------------------- shared helpers
def _steps(gt_json: dict) -> list[dict]:
    st = gt_json.get("steps") or []
    if isinstance(st, dict):
        st = list(st.values())
    return [s for s in st if isinstance(s, dict)]


def sink_step(gt_json: dict) -> dict | None:
    """The graded step: the declared multistep sink, else the last ok scalar step."""
    ok = [s for s in _steps(gt_json) if s.get("status") in (None, "ok")]
    if not ok:
        return None
    ms = gt_json.get("multistep")
    sink = str((ms or {}).get("sink") or (ms or {}).get("sink_func") or
               (ms or {}).get("sink_equation_id") or "") if isinstance(ms, dict) else ""
    if sink:
        for s in ok:
            if sink in (str(s.get("equation_id") or ""), str(s.get("func_name") or "")):
                return s
    return ok[-1]


def _sink_unit(step: dict) -> str | None:
    og = step.get("output_gt")
    if isinstance(og, dict):
        if og.get("unit"):
            return str(og["unit"])
        comps = og.get("components")
        if isinstance(comps, list):
            for c in comps:
                if isinstance(c, dict) and c.get("unit") and not (c.get("path") or ""):
                    return str(c["unit"])
            for c in comps:
                if isinstance(c, dict) and c.get("unit"):
                    return str(c["unit"])
    return None


# ---------------------------------------------------------------- C29-DET
def check_stressor_consumed(case_result: dict, gt_json: dict) -> list[str]:
    """C29 deterministic arm: the GT must not have consumed a planted distractor value.

    The LLM half (C29 in AUDIT_SYSTEM) asks which of the competing values is authoritative.
    This half is the mechanical part: if the manifest says ``distractor_value = X`` and X is
    literally one of ``inputs_used``, the golden used the trap. Two measured cases
    (``case_443`` an obsolete ICRP dose coefficient, ``case_3538`` an obsolete alpha_s(M_Z)).
    """
    out: list[str] = []
    man = case_result.get("stressor_manifest") or []
    if not isinstance(man, list):
        return out
    used: dict[str, float] = {}
    for s in _steps(gt_json):
        iu = s.get("inputs_used")
        if isinstance(iu, dict):
            for k, v in iu.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)):
                    used[str(k)] = float(v)
    if not used:
        return out
    for ent in man:
        if not isinstance(ent, dict):
            continue
        dv = ent.get("distractor_value")
        if isinstance(dv, bool) or not isinstance(dv, (int, float)):
            continue
        d = float(dv)
        if not math.isfinite(d) or d == 0.0:
            continue
        for k, v in used.items():
            if math.isclose(d, v, rel_tol=1e-9, abs_tol=0.0):
                out.append(
                    f"C29 stressor consumed (NOT prose-fixable by deleting the trap -> either "
                    f"regrade against the authoritative value or re-word so the planted value IS "
                    f"the applicable one): stressor "
                    f"{ent.get('stressor_id') or ent.get('type') or '?'} declares "
                    f"distractor_value={d:g}, and the ground truth executed with "
                    f"'{k}'={v:g} -- the golden consumed the value a correct solver is meant to "
                    f"REJECT, so every model that resolves the stressor correctly is graded wrong.")
                break
    return out


# ---------------------------------------------------------------- C46
_ASK_UNIT = [
    re.compile(r"(?:answer|result|value|it)\s+in\s+(?:units\s+of\s+)?\$?\\?\\?mathrm\{([^}]{1,40})\}", re.I),
    re.compile(r"(?:answer|result|value|it)\s+in\s+(?:units\s+of\s+)?`([^`]{1,40})`", re.I),
    re.compile(r"(?:express|report|give|state|provide|return)[^.\n]{0,80}?\bin\s+(?:units\s+of\s+)?([A-Za-z\u00b5\u03bc][A-Za-z0-9\u00b5\u03bc\^\*\/\(\)\.\-\s]{0,24}?)\s*(?:[,.\n]|$)", re.I),
]


def _clean_unit_phrase(s: str) -> str:
    s = s.strip().strip("$").strip()
    s = re.sub(r"\\,|\\;|\\ |\\mathrm|\{|\}", "", s)
    s = re.sub(r"\b(the|a|an|units?|of|per)\b", " ", s, flags=re.I) if " " in s else s
    return re.sub(r"\s+", " ", s).strip()


def check_ask_unit_parity(case_result: dict, gt_json: dict) -> list[str]:
    """C46: the unit the prompt asks for must have the SAME SI base dimensions as the sink.

    NOT a prefix check -- C9b owns scale (meV vs J). This fires only when the base-dimension
    vectors differ, e.g. prompt says m^-1 while the GT is m^-2 (``case_3046``), or asks for
    A*W^-1 while the expression is A*W^-1*s^-1 (``case_1386``), or asks for hertz while the GT
    is a rad/s decay rate (``case_204``).
    """
    out: list[str] = []
    step = sink_step(gt_json)
    if step is None:
        return out
    gu = _sink_unit(step)
    gvec = si_dims(gu)
    if gvec is None:
        return out                       # unparseable GT unit -> no verdict (fail-safe)
    prompt = str(case_result.get("prompt_md") or "")
    if not prompt:
        return out
    tail = prompt[-1500:]                # the ask lives at the end of the prompt
    for rx in _ASK_UNIT:
        m = rx.search(tail)
        if not m:
            continue
        phrase = _clean_unit_phrase(m.group(1))
        if not phrase or phrase.lower() in ("si", "si units", "the same", "full"):
            continue
        avec = si_dims(phrase)
        if avec is None:
            continue                     # not a unit we can parse -> no verdict
        if avec != gvec:
            out.append(
                f"C46 ask/answer dimensional mismatch (fix the ASK or the exported unit; do NOT "
                f"silently reconvert the frozen value): prompt_md asks for the answer in "
                f"{phrase!r} (dimensions {_fmt(avec)}) but the graded sink "
                f"'{step.get('equation_id') or step.get('func_name') or '?'}' is in {gu!r} "
                f"(dimensions {_fmt(gvec)}). These are different physical quantities, not a "
                f"unit-prefix difference, so no correct answer can land inside the tolerance.")
        break
    return out


# ---------------------------------------------------------------- C47
_TRIVIAL = {0.0, 1.0, 2.0, 3.0, 4.0, 0.5, 10.0, 100.0, 12.0, 6.0, 8.0, 1e-3, 1e3}


def check_baked_literals(case_result: dict, gt_json: dict) -> list[str]:
    """C47: numeric literals baked into the backing function must be stated in prompt_md.

    Worklist generator for C25 (which asks the auditor to find these unaided -- the most
    expensive judgement in the checklist). A literal is reported only when it is not trivial,
    not one of the case's own inputs, and its 3-significant-figure rendering does not appear in
    the prompt. Measured misses: the 5 mm/MeV practical-range constant, Rossi's
    ``E_c = 800/(Z+1.2)``, the ``Z^4.5`` photoelectric exponent.
    """
    out: list[str] = []
    prompt = str(case_result.get("prompt_md") or "")
    if not prompt:
        return out
    inputs: set[float] = set()
    for s in _steps(gt_json):
        iu = s.get("inputs_used")
        if isinstance(iu, dict):
            for v in iu.values():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    inputs.add(float(v))
    for s in _steps(gt_json):
        src = str(s.get("source_ref") or "")
        if not src:
            continue
        body = src.split("'''")[-1] if src.count("'''") >= 2 else src
        try:
            tree = ast.parse(body.strip())
        except SyntaxError:
            continue
        seen: set[float] = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Constant) or isinstance(node.value, bool):
                continue
            if not isinstance(node.value, (int, float)):
                continue
            f = float(node.value)
            if not math.isfinite(f) or abs(f) in _TRIVIAL or f in seen:
                continue
            if any(math.isclose(f, i, rel_tol=1e-9, abs_tol=0.0) for i in inputs):
                continue
            seen.add(f)
            txt = f"{abs(f):.3g}"
            digits = txt.split("e")[0].rstrip("0").rstrip(".")
            if digits and digits in prompt.replace(",", ""):
                continue
            out.append(
                f"C47 baked-in constant not stated (prompt-fixable: state the value, or reject "
                f"if stating it gives the answer away): the backing function "
                f"'{s.get('func_name') or s.get('equation_id') or '?'}' consumes the literal "
                f"{f:g}, it is not one of the case's inputs, and no rendering of it appears in "
                f"prompt_md -- so the question is not answerable as written without the solver "
                f"independently supplying the same empirical constant.")
    return out[:6]


# ---------------------------------------------------------------- C48
def check_zero_sink(case_result: dict, gt_json: dict) -> list[str]:
    """C48: a graded sink of exactly 0 cannot be graded at a relative tolerance.

    Three gates each return early on exact zero and therefore cannot see this:
    ``regime_gate.check_gt_integrity`` ("exact zero is structural"),
    ``check_residual_is_structural_zero``, and ``conditioning._amplifications`` (so C41's
    ``check_insensitivity`` gets no amplitudes and abstains). Measured: ``case_3413`` froze
    ``final_answer = 0`` for a commutator, which no answer can ever match at 1% relative.

    Only the GRADED SINK is checked -- an intermediate step legitimately returning 0.0 (a SQUID
    in the zero-voltage state) is untouched. If the sink carries an ABSOLUTE tolerance the case
    is gradable and passes.
    """
    out: list[str] = []
    step = sink_step(gt_json)
    if step is None:
        return out
    val = step.get("output")
    if isinstance(val, bool) or not isinstance(val, (int, float)) or float(val) != 0.0:
        return out
    tol_abs = 0.0
    og = step.get("output_gt")
    if isinstance(og, dict):
        for c in (og.get("components") or []):
            if isinstance(c, dict):
                try:
                    tol_abs = max(tol_abs, float(c.get("tol_abs") or 0.0))
                except (TypeError, ValueError):
                    pass
    if tol_abs > 0.0:
        return out
    out.append(
        f"C48 ungradable zero sink (NOT prose-fixable -> REJECT and regenerate, or attach an "
        f"ABSOLUTE tolerance): the graded step "
        f"'{step.get('equation_id') or step.get('func_name') or '?'}' froze final_answer = 0 with "
        f"no tol_abs. Under a relative tolerance nothing can ever be within band of zero, so "
        f"every response -- including the physically correct one -- is scored wrong. Either grade "
        f"a non-zero quantity (e.g. the magnitude of the commutator, hbar) or set tol_abs.")
    return out


# ---------------------------------------------------------------- C50
_IMPERATIVE = re.compile(
    r"(?:calculate|compute|evaluate|determine|find|obtain|report|give)\b[^.\n]{0,120}?"
    r"\b([A-Za-z_][A-Za-z0-9_]{0,18})\s*=\s*([^.\n;]{3,120})", re.I)
_SAFE_FN = {"sqrt": math.sqrt, "exp": math.exp, "log": math.log, "log10": math.log10,
            "sin": math.sin, "cos": math.cos, "tan": math.tan, "tanh": math.tanh,
            "sinh": math.sinh, "cosh": math.cosh, "abs": abs, "atan": math.atan,
            "asin": math.asin, "acos": math.acos, "pi": math.pi, "e": math.e}


def _safe_eval(expr: str, env: dict[str, float]) -> float | None:
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        return None
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Call)
    for n in ast.walk(tree):
        if not isinstance(n, allowed):
            return None
        if isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name)
                                            and n.func.id in _SAFE_FN):
            return None
    try:
        return float(eval(compile(tree, "<c50>", "eval"), {"__builtins__": {}},
                          {**_SAFE_FN, **env}))
    except Exception:
        return None


def check_imperative_formula(case_result: dict, gt_json: dict) -> list[str]:
    """C50: a relation the prompt states IMPERATIVELY must reproduce the graded sink.

    ``case_216`` told the solver "calculate the Wolff bond probability p = tanh(J/(k_B T))" and
    graded ``1 - exp(-2J/kT)``; ``case_2913`` said "using the approximation rho ~= k_eff - 1"
    and graded ``(k-1)/k``. In both, a model that OBEYS the prompt is guaranteed to fail.

    Distinct from C32 (which forbids a stated relation contradicting the GT but whose remedy is
    "delete the relation", so an auditor repairs the sentence and never notices the sink is a
    different quantity) and from C34 (which forbids naming the governing relation at all -- a
    C34 fail and a C50 fail are the same defect seen from two sides and should be reported
    together, not treated as contradictory).
    """
    out: list[str] = []
    step = sink_step(gt_json)
    if step is None:
        return out
    graded = step.get("output")
    if isinstance(graded, bool) or not isinstance(graded, (int, float)):
        return out
    g = float(graded)
    if not math.isfinite(g) or g == 0.0:
        return out
    env: dict[str, float] = {}
    for s in _steps(gt_json):
        iu = s.get("inputs_used")
        if isinstance(iu, dict):
            for k, v in iu.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    env[str(k)] = float(v)
                    env[str(k).lower()] = float(v)
    if not env:
        return out
    prompt = str(case_result.get("prompt_md") or "")
    for m in _IMPERATIVE.finditer(prompt):
        raw = m.group(2).strip().rstrip("\\").replace("^", "**")
        raw = re.sub(r"\\[a-zA-Z]+|\$|\{|\}|\\", "", raw).strip()
        if not raw or "=" in raw:
            continue
        # The capture runs to end-of-sentence, so it usually carries trailing prose
        # ("p = tanh(J/(k_B T)) for this lattice"). Take the LONGEST leading substring that
        # parses, evaluates, and uses only this case's own inputs.
        expr, val, names = None, None, set()
        for cut in range(len(raw), 2, -1):
            cand = raw[:cut].strip().rstrip(",;:")
            if not cand or cand.count("(") != cand.count(")"):
                continue
            v = _safe_eval(cand, env)
            if v is None:
                continue
            try:
                nm = {n.id for n in ast.walk(ast.parse(cand, mode="eval"))
                      if isinstance(n, ast.Name)}
            except SyntaxError:
                continue
            if not nm or not nm <= (set(env) | set(_SAFE_FN)):
                continue
            if not (nm - set(_SAFE_FN)):
                continue                 # a pure constant expression is not an ask
            expr, val, names = cand, v, nm
            break
        if expr is None or val is None or not math.isfinite(val) or val == 0.0:
            continue
        if abs(val - g) / max(abs(g), 1e-300) > 0.01:
            out.append(
                f"C50 stated ask does not reproduce the graded answer (fix the ASK, not the GT): "
                f"prompt_md instructs the solver to compute "
                f"'{m.group(1)} = {m.group(2).strip()[:60]}', which evaluates on the case's own "
                f"inputs to {val:g}, but the graded sink is {g:g} "
                f"({abs(val - g) / abs(g) * 100:.3g}% apart). A model that OBEYS the instruction "
                f"is guaranteed to be scored wrong. Either grade the quantity the prompt asks "
                f"for, or re-word the ask to name the quantity the ground truth computes.")
            break
    return out


# ---------------------------------------------------------------- C51
def check_gt_plausibility(case_result: dict, gt_json: dict) -> list[str]:
    """C51: the frozen ground truth must be a physically possible value in its own right.

    Every other C-rule in this file and in the RCGS checks a relation BETWEEN artefacts --
    prompt vs GT, ask-unit vs sink-unit, stated relation vs final answer, intent vs regime.
    None of them asks whether the number itself can exist. The bad-physics audit of 20,049
    stumped cases found that gap is load-bearing: an answer key wrote *"the given field
    amplitudes are inconsistent with a plane electromagnetic wave in any passive medium ...
    the ratio is unphysical"* and then boxed `7.551e13 m/s` as the correct answer. A solver
    who reasons correctly is marked WRONG, so the case trains arithmetic over physics.

    Deterministic arm of the two-arm pattern used for C29: this re-runs the GT-build output
    gates (`check_output_regime` + `check_output_plausibility`) over the GRADED SINK, and the
    RCGS asks the auditor the same question in prose. The GT-build gate normally rejects such
    a step before prose is ever authored, so this fires only when the step reached authoring
    anyway -- a sink assembled outside the gate, or a corpus function added since. Cheap
    backstop, no API call.

    Fail-safe: any missing/odd field returns ``[]``.
    """
    from .regime_gate import check_output_plausibility, check_output_regime

    step = sink_step(gt_json)
    if step is None:
        return []
    fn = str(step.get("func_name") or "")
    val = step.get("output")
    if not fn or isinstance(val, bool) or not isinstance(val, (int, float)):
        return []
    viol = check_output_regime(fn, val) + check_output_plausibility(fn, val)
    if not viol:
        return []
    return [
        f"C51 the graded ground truth is not a physically possible value (NOT prose-fixable -> "
        f"REJECT and regenerate with inputs that put the result in range): {viol[0]} "
        f"Grading this enshrines an impossible number as the correct answer, so a solver who "
        f"recognises it as impossible is scored wrong -- the reward-hack class."
    ]
