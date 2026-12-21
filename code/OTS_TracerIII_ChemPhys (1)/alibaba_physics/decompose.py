"""Decompose a Tracer RLVR physics case into standalone :class:`SubQuestion`s.

``decompose(prompt_md, ideal_md, ground_truth_json)`` maps each ``ground_truth``
step 1:1 onto the prompt's "Requested determinations" parts and the ideal
response's "Part N" sections, then applies the ALWAYS-DROP policy:

    Drop a step iff EITHER
      * its ``output_gt.kind`` is ``bool`` (true/false answers are forbidden by
        Alibaba), OR
      * it is pure recall: ``inputs_used`` is empty AND its ``formula`` is a
        literal constant (no variables, no function call).

Everything else (scalar computational steps) is kept, with its frozen ground
truth attached. Shared givens (constants, scales, conventions) are extracted
from the prompt's "Reference data and conventions" block so each authored
question can restate them and stand alone.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .grading import classify_gt
from .schema import ImplicitCheck, SubQuestion


# --------------------------------------------------------------------------- #
# I/O helpers
# --------------------------------------------------------------------------- #


def _read_text(src: str | Path | None) -> str:
    """Read text from a path, or treat ``src`` as raw text if it isn't a file."""
    if src is None:
        return ""
    if isinstance(src, Path):
        return src.read_text(encoding="utf-8") if src.exists() else ""
    s = str(src)
    # Heuristic: a short, single-line, existing path -> read it; else raw text.
    if "\n" not in s and len(s) < 400:
        p = Path(s)
        try:
            if p.exists():
                return p.read_text(encoding="utf-8")
        except OSError:
            pass
    return s


def _load_gt(src: str | Path | dict[str, Any] | None) -> dict[str, Any]:
    if src is None:
        return {}
    if isinstance(src, dict):
        return src
    if isinstance(src, Path):
        return json.loads(src.read_text(encoding="utf-8")) if src.exists() else {}
    s = str(src)
    if "\n" not in s and len(s) < 400:
        p = Path(s)
        try:
            if p.exists():
                return json.loads(p.read_text(encoding="utf-8"))
        except OSError:
            pass
    # raw JSON string
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return {}


# --------------------------------------------------------------------------- #
# Parsing the prompt
# --------------------------------------------------------------------------- #

# Heading variants for the requested-determinations block.
_REQ_HEADINGS = [
    "Requested determinations",
    "Requested determination",
    "Tasks",
    "Questions",
]

# Heading variants for the shared-givens block.  Newer service-desk style cases
# (e.g. case_2) carry the anchor/scheme constants under a "Desk reference card"
# heading rather than the classic "Reference data and conventions" heading, so
# both families are recognized here.  (Deliberately NOT including a bare "Run
# configuration": that phrase recurs inside prose lines like "...holds the current
# run configuration and...", which would false-match the substring branch of
# ``_slice_section`` on the intro paragraph.)
_GIVENS_HEADINGS = [
    "Reference data and conventions",
    "Reference data",
    "Given data",
    "Data and conventions",
    "Conventions",
    "Desk reference card",
    "Reference card",
]


def _slice_section(text: str, heading_options: list[str]) -> str:
    """Return the body of the first matching heading up to the next heading."""
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        low = ln.lower()
        if low.lstrip("#* ").startswith(tuple(h.lower() for h in heading_options)):
            start = i
            break
        if any(h.lower() in low for h in heading_options) and (
            ln.strip().startswith("#") or ln.strip().startswith("**")
            or ln.strip().startswith("###")
        ):
            start = i
            break
    if start is None:
        return ""
    body: list[str] = []
    for ln in lines[start + 1:]:
        stripped = ln.strip()
        # stop at the next markdown heading
        if stripped.startswith("#"):
            break
        body.append(ln)
    return "\n".join(body).strip()


def _split_numbered_parts(block: str) -> list[str]:
    """Split a numbered-list block ('1. ...', '2. ...') into part texts."""
    if not block:
        return []
    # Match "N. text" or "N) text" at line starts.
    parts: list[str] = []
    matches = list(re.finditer(r"(?m)^\s*(\d+)[.)]\s+", block))
    if not matches:
        return []
    for idx, m in enumerate(matches):
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(block)
        parts.append(block[start:end].strip())
    return parts


def _extract_shared_givens(prompt_text: str) -> dict[str, Any]:
    """Extract a shared-givens mapping from the prompt conventions block.

    Returns a dict whose ``_text`` key holds the raw conventions block (so the
    author step can restate it verbatim), plus best-effort parsed
    ``label -> value`` bullet pairs.
    """
    block = _slice_section(prompt_text, _GIVENS_HEADINGS)
    givens: dict[str, Any] = {}
    if block:
        givens["_text"] = block
    # Parse "- **Label:** value" or "- Label: value" bullets.
    for m in re.finditer(r"(?m)^\s*[-*]\s*(?:\*\*)?([^:*][^:]*?)(?:\*\*)?\s*:\s*(.+)$", block):
        label = m.group(1).strip().rstrip("*").strip()
        value = m.group(2).strip()
        if label:
            givens[label] = value
    return givens


def _extract_ideal_parts(ideal_text: str) -> dict[int, str]:
    """Map part number -> body text from the ideal response 'Part N' sections."""
    parts: dict[int, str] = {}
    # Headings like "### Part 2 — ..." or "Part 2 -" or "**Part 2**".
    heading_re = re.compile(
        r"(?im)^[#*\s]*Part\s+(\d+)\b[^\n]*$"
    )
    matches = list(heading_re.finditer(ideal_text))
    for idx, m in enumerate(matches):
        num = int(m.group(1))
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(ideal_text)
        parts[num] = ideal_text[start:end].strip()
    return parts


# --------------------------------------------------------------------------- #
# Drop policy
# --------------------------------------------------------------------------- #

_LITERAL_CONST_RE = re.compile(r"^[-+]?(?:\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)$")


def _is_literal_constant(formula: str) -> bool:
    """True iff ``formula`` is a bare numeric literal (no variables/calls).

    Examples that ARE literal constants: ``"0.1179"``, ``"-3.0e8"``.
    Examples that are NOT: ``"float(sol.y[0,-1])"``, ``"a + b"``, ``"bool(b0>0)"``.
    """
    if not formula:
        return False
    s = formula.strip()
    return bool(_LITERAL_CONST_RE.match(s))


def _gt_kind_of(step: dict[str, Any]) -> str:
    gt = step.get("output_gt") or {}
    return str(gt.get("kind", "")).lower()


def _should_drop(step: dict[str, Any]) -> tuple[bool, str]:
    """Apply the ALWAYS-DROP policy. Returns ``(drop, reason)``."""
    kind = _gt_kind_of(step)
    if kind == "bool":
        return True, "bool output (true/false forbidden by Alibaba)"
    if kind in {"enum", "str", "string", "label"}:
        # A categorical/label answer is not a number or a formula, so it cannot be the
        # client's final answer, and it is deliberately NOT re-encoded as an integer code
        # (that would disguise a judgment as a measurement — same reasoning that forbids
        # a 1/0 boolean encoding). Dropped WITH A REASON here rather than left to raise a
        # ValidationError deeper in the binding.
        return True, f"non-numeric categorical output ({kind}: not a number or formula)"
    inputs_used = step.get("inputs_used") or {}
    formula = str(step.get("formula", ""))
    if not inputs_used and _is_literal_constant(formula):
        return True, "pure recall (no inputs, literal-constant formula)"
    return False, ""


# --------------------------------------------------------------------------- #
# GT value extraction
# --------------------------------------------------------------------------- #


# Upstream kinds that ASSERT a genuinely discrete/count answer (always honoured).
_EXPLICIT_INTEGER_HINTS = {"integer", "int", "whole", "count", "index", "quantum_number"}


def _refine_integer_kind(kind: str, unit: str, kind_hint: str = "") -> str:
    """Apply the client's 'truly an integer' rule.

    Per the client directive -- "a whole number answer indicates discrete counting
    or clean algebraic cancellation; an off-by-one is a fundamental failure, not a
    rounding quirk" -- exact (0% tolerance) integer grading is reserved for answers
    whose PHYSICAL ENTITY is genuinely discrete. The deterministic signal is
    DIMENSIONLESSNESS: a count / quantum number / clean-cancellation result is a
    dimensionless whole number, whereas a value carrying a physical unit
    (``m^-3``, ``N``, ``m/s``, ...) is a continuous measurement and must be graded
    by the 1% rule even when it happens to land on a whole number. An explicit
    upstream integer/count kind is always honoured.
    """
    if kind != "integer":
        return kind
    if (kind_hint or "").strip().lower() in _EXPLICIT_INTEGER_HINTS:
        return "integer"
    return "decimal" if str(unit).strip() else "integer"


def _scalar_gt_value(step: dict[str, Any]) -> tuple[float | bool, str, str]:
    """Return ``(value, unit, kind)`` for a step's frozen ground truth.

    Prefers the ``output_gt`` block (its scalar ``value``/``unit``), falling
    back to the step-level ``output``.
    """
    gt = step.get("output_gt") or {}
    value: Any = gt.get("value", step.get("output"))
    unit = gt.get("unit")
    if unit is None:
        unit = ""
    # normalize dimensionless
    if str(unit).lower() in {"dimensionless", "none", "unitless", "1"}:
        unit = ""
    kind_hint = str(gt.get("kind", "")).lower()
    # bool stays bool; numbers via classify_gt
    if isinstance(value, bool):
        kind = "bool"
    else:
        kind = classify_gt(value, kind_hint if kind_hint else None)
        try:
            value = bool(value) if kind == "bool" else float(value)
        except (TypeError, ValueError):
            pass
        kind = _refine_integer_kind(kind, str(unit), kind_hint)
    return value, str(unit), kind


# --------------------------------------------------------------------------- #
# Multi-output (dict) GT -> terminal scalar + hidden waypoints (§3b)
# --------------------------------------------------------------------------- #


def _is_numeric_nonbool(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _is_dict_gt(step: dict[str, Any]) -> bool:
    """True iff the step's GT is a dict of named components (multi-output equation)."""
    gt = step.get("output_gt") or {}
    if str(gt.get("kind", "")).lower() == "dict":
        return True
    if str(gt.get("compare_kind", "")).lower() == "dict_keys":
        return True
    return isinstance(gt.get("value"), dict)


def _is_nonscalar_gt(step: dict[str, Any]) -> bool:
    """True iff the GT is not a single scalar (dict / vector / complex / array)."""
    gt = step.get("output_gt") or {}
    v = gt.get("value", step.get("output"))
    if isinstance(v, (dict, list)):
        return True
    if str(gt.get("kind", "")).lower() in {"dict", "vector", "array", "complex"}:
        return True
    if str(gt.get("compare_kind", "")).lower() in {
        "vector_componentwise", "vector_norm", "complex_magphase", "dict_keys",
    }:
        return True
    return False


def _components_of(step: dict[str, Any]) -> list[dict[str, Any]]:
    """Normalized component list ``[{path, value, unit, tol_rel, tol_abs}, ...]``.

    Prefers ``output_gt.components``; falls back to the ``output_gt.value`` dict.
    """
    gt = step.get("output_gt") or {}
    raw = gt.get("components")
    out: list[dict[str, Any]] = []
    if raw:
        for c in raw:
            if not isinstance(c, dict) or "value" not in c:
                continue
            out.append({
                "path": str(c.get("path", "")),
                "value": c.get("value"),
                "unit": str(c.get("unit", "") or ""),
                "tol_rel": float(c.get("tol_rel", 0.001) or 0.001),
                "tol_abs": float(c.get("tol_abs", 0.0) or 0.0),
            })
        return out
    val = gt.get("value")
    if isinstance(val, dict):
        for k, v in val.items():
            out.append({
                "path": str(k), "value": v, "unit": "",
                "tol_rel": 0.001, "tol_abs": 0.0,
            })
    return out


# Reserved paths of the DERIVED 1-D reductions the GT builder appends to a vector /
# complex result. Mirrors ``physics_eval_bridge.MAGNITUDE_PATH`` / ``PHASE_PATH`` (the
# engine is intentionally not imported here — this package is a black box behind its
# orchestrator, per the pipeline's engine contract).
_MAGNITUDE_PATH = "|.|"
_DERIVED_PATHS = frozenset({_MAGNITUDE_PATH, "arg"})


def _pick_terminal(
    components: list[dict[str, Any]], gt: dict[str, Any]
) -> dict[str, Any] | None:
    """Choose the terminal (deliverable) component — DETERMINISTICALLY (GT must be
    reproducible, never LLM-chosen).

    Order of authority:

    1. An explicit ``output_gt.terminal`` / ``output_gt.primary`` component path.
    2. For a COMPLEX result, the modulus ``|.|`` — the physical deliverable of a complex
       amplitude/impedance, rather than the imaginary part that merely happens to be
       serialized last.
    3. Otherwise the LAST numeric (non-bool) RAW component: a multi-output function
       returns its synthesizing result after its building blocks, and the frozen GT's
       component order IS the function's return order (dicts preserve insertion order,
       tuples are indexed), so "last numeric" is the return-order deliverable. The
       derived reductions are excluded from this scan — being appended, they would
       otherwise always win, and a norm is the right ask only when chosen deliberately
       (for a 2-tuple of two ratios that should be EQUAL, a norm is meaningless).

    Returns ``None`` when no numeric component exists (e.g. an all-bool dict), which the
    callers turn into a clean drop.
    """
    hint = str(gt.get("terminal") or gt.get("primary") or "").strip()
    if hint:
        for c in components:
            if c["path"] == hint and _is_numeric_nonbool(c["value"]):
                return c
    if str(gt.get("kind", "")).lower() == "complex":
        for c in components:
            if c["path"] == _MAGNITUDE_PATH and _is_numeric_nonbool(c["value"]):
                return c
    numeric = [c for c in components
               if _is_numeric_nonbool(c["value"]) and c["path"] not in _DERIVED_PATHS]
    return numeric[-1] if numeric else None


def _multi_gt_binding(step: dict[str, Any]) -> dict[str, Any] | None:
    """GT binding for a dict-output step: one terminal scalar + the other
    components as hidden ``ImplicitCheck`` waypoints. Returns ``None`` to drop the
    step (no numeric terminal, e.g. an all-bool dict)."""
    gt = step.get("output_gt") or {}
    components = _components_of(step)
    terminal = _pick_terminal(components, gt)
    if terminal is None:
        return None
    tval = float(terminal["value"])
    implicit: list[ImplicitCheck] = []
    for c in components:
        if c["path"] == terminal["path"]:
            continue
        cv = c["value"]
        if isinstance(cv, bool):
            implicit.append(ImplicitCheck(
                path=c["path"], value=bool(cv), unit=c["unit"], kind="bool",
                tol_rel=c["tol_rel"], tol_abs=c["tol_abs"],
            ))
        elif _is_numeric_nonbool(cv):
            implicit.append(ImplicitCheck(
                path=c["path"], value=float(cv), unit=c["unit"],
                kind=_refine_integer_kind(classify_gt(float(cv), None), c["unit"]),  # type: ignore[arg-type]
                tol_rel=c["tol_rel"], tol_abs=c["tol_abs"],
            ))
        # non-numeric, non-bool components are ungradeable -> skipped
    return {
        "gt_value": tval,
        "gt_unit": terminal["unit"],
        "gt_kind": _refine_integer_kind(classify_gt(tval, None), terminal["unit"]),
        "compare_kind": "scalar_tol",
        "tol_rel": terminal["tol_rel"],
        "tol_abs": terminal["tol_abs"],
        "terminal_path": terminal["path"],
        "implicit_checks": implicit,
    }


def _is_collapsed_complex(step: dict[str, Any], comps: list[dict[str, Any]]) -> bool:
    """True for a complex GT whose imaginary part was a numerically-zero quadrature
    residue: the GT builder already reduced it to a single real leaf and re-tagged
    ``compare_kind='scalar_tol'``, so it is a SCALAR answer wearing a complex label."""
    gt = step.get("output_gt") or {}
    return (str(gt.get("kind", "")).lower() == "complex"
            and str(gt.get("compare_kind", "")).lower() == "scalar_tol"
            and len(comps) == 1 and _is_numeric_nonbool(comps[0]["value"]))


def _gt_binding(step: dict[str, Any]) -> dict[str, Any] | None:
    """Unified GT binding. Any MULTI-COMPONENT step (dict / vector / tensor / complex)
    -> one terminal scalar + the remaining components as hidden ``implicit_checks``;
    plain scalar -> one ``gt_value``. Returns ``None`` only when nothing numeric can be
    graded (e.g. an all-bool dict), which the caller turns into a clean drop.

    A vector/complex result is bound through the SAME terminal machinery as a dict: the
    deliverable is one number (a named component, the magnitude, or the phase — all of
    which are real frozen-GT leaves), because the client format admits exactly one value
    per answer. Its sibling components ride as hidden waypoints per system-prompt §3b.
    """
    gt = step.get("output_gt") or {}
    if _is_nonscalar_gt(step):
        comps = _components_of(step)
        if _is_collapsed_complex(step, comps):
            c = comps[0]
            v = float(c["value"])
            unit = c["unit"] or str(gt.get("unit") or "")
            return {
                "gt_value": v,
                "gt_unit": unit,
                "gt_kind": _refine_integer_kind(classify_gt(v, None), unit),
                "compare_kind": "scalar_tol",
                "tol_rel": c["tol_rel"],
                "tol_abs": c["tol_abs"],
                "terminal_path": "",
                "implicit_checks": [],
            }
        return _multi_gt_binding(step)
    value, unit, kind = _scalar_gt_value(step)
    if not _is_numeric_nonbool(value):
        # A non-numeric scalar (enum / label / string) is not askable as a number and
        # must never reach SubQuestion(gt_value=...), whose schema is float|bool — that
        # raised a per-case ValidationError. Owner decision: categorical answers are NOT
        # numerically re-encoded (an integer code index would disguise a judgment as a
        # measurement), so this is a clean drop.
        return None
    comps = gt.get("components") or [{}]
    comp0 = comps[0] if comps else {}
    return {
        "gt_value": value,
        "gt_unit": unit,
        "gt_kind": kind,
        "compare_kind": str(gt.get("compare_kind", "scalar_tol")),
        "tol_rel": float(comp0.get("tol_rel", 0.001) or 0.001),
        "tol_abs": float(comp0.get("tol_abs", 0.0) or 0.0),
        "terminal_path": "",
        "implicit_checks": [],
    }


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def decompose(
    prompt_md: str | Path,
    ideal_md: str | Path,
    ground_truth_json: str | Path | dict[str, Any],
) -> list[SubQuestion]:
    """Decompose a Tracer case into kept :class:`SubQuestion`s.

    Args:
        prompt_md: Path to (or raw text of) ``prompt.md``.
        ideal_md: Path to (or raw text of) ``ideal_response.md``.
        ground_truth_json: Path to / raw JSON of / parsed dict of
            ``ground_truth.json``.

    Returns:
        The kept sub-questions, in step order, each carrying its frozen GT.
    """
    prompt_text = _read_text(prompt_md)
    ideal_text = _read_text(ideal_md)
    gt = _load_gt(ground_truth_json)

    case_id = str(gt.get("case_id", ""))
    steps: list[dict[str, Any]] = list(gt.get("steps", []))

    # make_question_multistep: grade the chain's SINK only -- the interior steps are hidden
    # waypoints, never their own questions. (The orchestrator's split already carries the
    # sink alone; this guard makes a direct decompose() call on a SOURCE multistep case
    # behave identically instead of minting one SubQuestion per chained step.)
    ms = gt.get("multistep") or {}
    if ms.get("verified"):
        sink_id = str(ms.get("sink_equation_id") or "")
        sink_fn = str(ms.get("sink_func") or "")
        only = [s for s in steps
                if (sink_id and str(s.get("equation_id") or "") == sink_id)
                or (sink_fn and str(s.get("func_name") or "") == sink_fn)]
        steps = only or steps

    # Prompt parts (Requested determinations) and ideal Part N sections.
    req_block = _slice_section(prompt_text, _REQ_HEADINGS)
    prompt_parts = _split_numbered_parts(req_block)
    ideal_parts = _extract_ideal_parts(ideal_text)
    shared_givens = _extract_shared_givens(prompt_text)

    kept: list[SubQuestion] = []
    out_index = 0
    for i, step in enumerate(steps):
        drop, _reason = _should_drop(step)
        if drop:
            continue
        binding = _gt_binding(step)
        if binding is None:
            # No scalar terminal to grade (vector/complex GT, or an all-bool dict).
            # Skip rather than crash the scalar contract.
            continue
        out_index += 1

        # 1:1 mapping prompt part N and ideal Part N (1-based on the GT step).
        part_num = i + 1
        prompt_part_text = prompt_parts[i] if i < len(prompt_parts) else ""
        ideal_part_text = ideal_parts.get(part_num, "")

        kept.append(
            SubQuestion(
                index=out_index,
                case_id=case_id,
                equation_id=str(step.get("equation_id", "")),
                source_func_name=str(step.get("func_name", "")),
                computes=str(step.get("computes", "")),
                formula=str(step.get("formula", "")),
                gt_value=binding["gt_value"],
                gt_unit=binding["gt_unit"],
                gt_kind=binding["gt_kind"],  # type: ignore[arg-type]
                compare_kind=binding["compare_kind"],  # type: ignore[arg-type]
                tol_rel=binding["tol_rel"],
                tol_abs=binding["tol_abs"],
                terminal_path=binding["terminal_path"],
                implicit_checks=binding["implicit_checks"],
                prompt_part_text=prompt_part_text,
                ideal_part_text=ideal_part_text,
                inputs_used=dict(step.get("inputs_used") or {}),
                input_units=dict(step.get("input_units") or {}),
                shared_givens=shared_givens,
            )
        )

    return kept
