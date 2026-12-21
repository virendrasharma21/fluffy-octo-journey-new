"""Author a standalone Alibaba Q&A item from a decomposed :class:`SubQuestion`.

``author_question(subq, client=None)`` produces an :class:`AlibabaQA`.

* With an OpenRouter authoring client it sends a strict prompt (embedding the
  Alibaba structural rules + LaTeX standards read from the reference files)
  asking for ONE self-contained question that restates all shared givens and
  constants, strips Tracer scaffolding (the declare-frame/coordinates/regime/
  units mandate, the four-significant-figure reporting convention, and the
  "answer in order, each building on the previous" framing), plus a numbered
  ``Step N`` solution and metadata. The model returns strict JSON; we validate
  with the schema + LaTeX rules and do one repair round.
* Without a client it builds a deterministic fallback question + solution from
  the prompt/ideal fragments and the frozen GT.

The ground-truth binding (``gt_value`` / ``gt_unit`` / ``gt_kind`` /
``compare_kind``) is ALWAYS carried from the SubQuestion and never regenerated.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from .config import PACKAGE_DIR
from .latex_rules import _to_title_case, validate_alibaba
from .schema import AlibabaQA, SubQuestion

_REFERENCE_DIR = PACKAGE_DIR / "_reference"


@lru_cache(maxsize=4)
def _read_reference(name: str) -> str:
    p = _REFERENCE_DIR / name
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return ""


# --------------------------------------------------------------------------- #
# Final-answer formatting from a frozen GT value
# --------------------------------------------------------------------------- #


def _format_number_latex(value: float, *, sig: int = 6) -> str:
    """Format a number as compact LaTeX, using scientific notation when needed.

    Mirrors the Alibaba convention: ``a \\times 10^{n}`` with ``a in [1, 10)``
    for magnitudes below ``1e-3`` or at/above ``1e4``; otherwise a plain decimal
    trimmed of trailing zeros.
    """
    if value == 0:
        return "0"
    mag = abs(value)
    if mag < 1e-3 or mag >= 1e4:
        mantissa, exp = _sci_parts(value, sig)
        return rf"{mantissa} \times 10^{{{exp}}}"
    # plain decimal
    s = f"{value:.{sig}g}"
    # avoid exponent form leaking from %g for borderline values
    if "e" in s or "E" in s:
        mantissa, exp = _sci_parts(value, sig)
        return rf"{mantissa} \times 10^{{{exp}}}"
    return s


def _sci_parts(value: float, sig: int) -> tuple[str, int]:
    from decimal import Decimal

    d = Decimal(repr(value))
    sign = "-" if d < 0 else ""
    d = abs(d)
    exp = d.adjusted()
    mant = d / (Decimal(10) ** exp)
    mant_str = f"{mant:.{max(0, sig - 1)}f}".rstrip("0").rstrip(".")
    return f"{sign}{mant_str}", exp


def format_final_answer(subq: SubQuestion) -> str:
    """Build the inline LaTeX ``final_answer`` (under 50 chars) from the GT."""
    if subq.gt_kind == "bool":
        body = r"\text{True}" if bool(subq.gt_value) else r"\text{False}"
        return f"${body}$"
    val = float(subq.gt_value)
    if subq.gt_kind == "integer":
        body = str(int(round(val)))
    else:
        body = _format_number_latex(val)
    fa = f"${body}$"
    if len(body) > 50:  # extreme fallback: fewer sig figs
        body = _format_number_latex(val, sig=4)
        fa = f"${body}$"
    return fa


# --------------------------------------------------------------------------- #
# Deterministic fallback authoring
# --------------------------------------------------------------------------- #

_SCAFFOLDING_PATTERNS = [
    re.compile(r"(?im)^.*declare\b.*(?:frame|coordinate|regime|unit).*$"),
    re.compile(r"(?im)^.*four\s+significant\s+figures.*$"),
    re.compile(r"(?im)^.*\b(?:to|report).*\bsignificant\s+figures?.*$"),
    re.compile(r"(?im)^.*answer\s+in\s+order.*$"),
    re.compile(r"(?im)^.*each\s+building\s+on\s+the\s+previous.*$"),
    re.compile(r"(?im)^\s*Before\s+any\s+computation.*$"),
    re.compile(r"(?im)^.*Use\s+scientific\s+notation.*$"),
]

# Cross-references to other "parts" that must be neutralized so the single
# authored question stands alone.
_PART_REF_PATTERNS = [
    (re.compile(r"(?i)\bUsing\s+the\s+anchor\s+value\s+from\s+part\s+\d+\b"),
     "Using the anchor value"),
    (re.compile(r"(?i)\bfrom\s+part\s+\d+\b"), ""),
    (re.compile(r"(?i)\bin\s+part\s+\d+\b"), ""),
    (re.compile(r"(?i),?\s*this\s+time\b"), ""),
    (re.compile(r"(?i)\band\s+compare\s+it\s+with\s+your[^.]*\bfrom\s+part\s+\d+\b"), ""),
    (re.compile(r"(?i)\bRe-determine\b"), "Determine"),
    (re.compile(r"(?i)\bthis\s+same\b"), "the"),
    (re.compile(r"(?i)\bUsing\s+the\s+same\s+anchor\s+value\b"), "Using the anchor value"),
]


def _sanitize_text(text: str) -> str:
    """Normalize text that will appear in the authored question.

    Replaces em dashes with hyphens, removes cross-part references, drops
    "Show your full working" boilerplate, and collapses leftover whitespace.
    """
    out = text
    # em dash -> hyphen (with surrounding spaces tidied)
    out = out.replace("—", "-").replace("–", "-")
    for pat, repl in _PART_REF_PATTERNS:
        out = pat.sub(repl, out)
    out = re.sub(r"(?i)\.?\s*Show\s+your\s+full\s+working\.?", ".", out)
    # drop "and compare it with ... figure" cross-step comparison clauses
    out = re.sub(
        r"(?i),?\s*and\s+compare\s+it\s+with[^.]*\bfigure\b", "", out
    )
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\s+([.,;])", r"\1", out)
    return out.strip()


def _strip_scaffolding(text: str) -> str:
    out = text
    for pat in _SCAFFOLDING_PATTERNS:
        out = pat.sub("", out)
    out = _sanitize_text(out)
    return out.strip()


def _shared_givens_text(subq: SubQuestion) -> str:
    g = subq.shared_givens or {}
    raw = g.get("_text", "")
    if raw:
        return _strip_scaffolding(raw)
    # build from parsed bullets
    lines = []
    for k, v in g.items():
        if k.startswith("_"):
            continue
        lines.append(f"- {k}: {v}")
    return "\n".join(lines)


def _disciplines_for(func_name: str) -> list[str]:
    fl = func_name.lower()
    if any(k in fl for k in ("qcd", "coupling", "alpha_s", "lambda", "asymptotic", "loop")):
        return ["Physics", "Particle Physics"]
    if any(k in fl for k in ("orbit", "gravity", "kepler", "star", "tov")):
        return ["Physics", "Astrophysics"]
    return ["Physics"]


def _key_points_for(func_name: str, computes: str) -> list[str]:
    fl = func_name.lower()
    pts: list[str] = []
    if "alpha_s" in fl or "coupling" in fl:
        pts.append("Strong Coupling Constant")
    if "three_loop" in fl:
        pts.append("Three-Loop Running")
    elif "two_loop" in fl:
        pts.append("Two-Loop Running")
    if "lambda" in fl:
        pts.append("QCD Scale Parameter")
    if "rg" in fl or "running" in fl:
        pts.append("Renormalization Group Evolution")
    if "asymptotic" in fl:
        pts.append("Asymptotic Freedom")
    if not pts:
        # Domain-neutral derivation from the function name + 'computes' (NO QCD
        # hardcoding): the func name is usually the model/quantity name itself.
        name_words = [w for w in re.split(r"[_\W]+", func_name) if len(w) > 1]
        if name_words:
            pts.append(_to_title_case(" ".join(name_words)))
        comp_words = [w for w in re.split(r"\W+", computes) if len(w) > 2]
        if comp_words:
            cand = _to_title_case(" ".join(comp_words[:4]))
            if cand and cand not in pts:
                pts.append(cand)
        if not pts:
            pts = ["Physics Computation"]
    # ensure 3-5 with DOMAIN-NEUTRAL pads (never inject an unrelated topic name like
    # "Perturbative QCD" onto, say, a radiobiology problem).
    extras = ["Model Evaluation", "Parameter Substitution", "Numerical Estimation"]
    i = 0
    while len(pts) < 3 and i < len(extras):
        if extras[i] not in pts:
            pts.append(extras[i])
        i += 1
    return pts[:5]


# Derived 1-D reductions the GT builder appends to a vector/complex result.
_REDUCTION_LABELS = {"|.|": "magnitude", "arg": "phase (argument)"}
_INDEX_PATH_RE = re.compile(r"^\[(\d+)\]$")


def _component_label(path: str, subq: SubQuestion) -> str:
    """Human-readable name for a graded component path.

    A component path is a SERIALIZATION COORDINATE, not a physics name. A named
    multi-output dict gives real names (``energy_dissipated`` -> "energy dissipated"), but
    a tuple gives ``[1]`` and a reduction gives ``|.|`` -- and "Determine the [1]." is not
    a question. Those are rendered against what the step computes instead, so the ask is
    always a physical quantity a reader can act on.
    """
    p = (path or "").strip()
    if not p:
        return ""
    base = (subq.computes or subq.source_func_name.replace("_", " ")).strip()
    if p in _REDUCTION_LABELS:
        label = _REDUCTION_LABELS[p]
        return f"{label} of the {base}" if base else label
    m = _INDEX_PATH_RE.match(p)
    if m:
        n = int(m.group(1)) + 1
        return f"component {n} of the {base}" if base else f"component {n}"
    return p.replace("_", " ").strip()


def _fallback_question(subq: SubQuestion) -> str:
    givens = _shared_givens_text(subq)
    if subq.terminal_path:
        # Multi-output equation: ask ONLY for the terminal quantity; the other
        # components are hidden waypoints the solver must derive itself (§3b).
        ask = f"determine the {_component_label(subq.terminal_path, subq)}."
    else:
        ask = _strip_scaffolding(subq.prompt_part_text).strip()
    if not ask:
        ask = f"determine {subq.computes or subq.source_func_name}."
    unit_clause = ""
    if subq.gt_unit:
        unit_clause = f" Report the answer in $\\mathrm{{{subq.gt_unit}}}$."
    parts = [
        "Consider the following self-contained problem in perturbative QCD.",
        "",
        "Given data and conventions (all values explicitly provided so the "
        "problem stands alone):",
        givens if givens else "- (see stated values in the task).",
        "",
        f"Task: {ask}{unit_clause}",
        "",
        "Provide a single numerical answer.",
    ]
    return "\n".join(p for p in parts if p is not None)


def _fallback_solution(subq: SubQuestion) -> str:
    ideal = _strip_scaffolding(subq.ideal_part_text).strip()
    lines: list[str] = []
    lines.append("Step 1: Identify the governing relation and the required inputs "
                 "for this computation.")
    if subq.inputs_used:
        inp = ", ".join(f"{k} = {v}" for k, v in subq.inputs_used.items())
        lines.append(f"Step 2: Substitute the given inputs ({inp}) into the relation.")
    else:
        lines.append("Step 2: Apply the stated relation with the given conventions.")
    if ideal:
        lines.append("Step 3: Carry out the evaluation as follows.\n" + ideal)
        next_step = 4
    else:
        next_step = 3
    fa_body = format_final_answer(subq)
    unit_txt = f" $\\mathrm{{{subq.gt_unit}}}$" if subq.gt_unit else ""
    lines.append(
        f"Step {next_step}: Report the final result, {fa_body}{unit_txt}."
    )
    return "\n\n".join(lines)


def _fallback_qa(subq: SubQuestion) -> AlibabaQA:
    fa = format_final_answer(subq)
    return AlibabaQA(
        level="Graduate",
        disciplines=_disciplines_for(subq.source_func_name),
        key_points=_key_points_for(subq.source_func_name, subq.computes),
        question=_fallback_question(subq),
        question_type="numerical" if subq.gt_kind != "bool" else "numerical",
        options=None,
        solution_process=_fallback_solution(subq),
        final_answer=fa,
        answer_unit=subq.gt_unit,
        gt_value=subq.gt_value,
        gt_unit=subq.gt_unit,
        gt_kind=subq.gt_kind,
        compare_kind=subq.compare_kind,
        source_equation_id=subq.equation_id,
        source_func_name=subq.source_func_name,
        terminal_path=subq.terminal_path,
        implicit_checks=list(subq.implicit_checks),
    )


# --------------------------------------------------------------------------- #
# LLM authoring
# --------------------------------------------------------------------------- #

_AUTHOR_SYSTEM = (
    "You are an expert physics problem author creating ONE self-contained, "
    "graduate-level physics question in the Alibaba single-question format. "
    "You must follow the Alibaba structural rules and LaTeX formatting standards "
    "exactly. You output STRICT JSON only — no prose, no code fences."
)


_MEANS_DIMENSIONLESS = {
    "", "-", "--", "n/a", "na", "none", "null", "nil", "1", "unitless", "dimensionless",
    "no unit", "no units", "without unit", "without units", "pure number", "ratio",
    "(dimensionless)", "dimensionless (ratio)",
}


def _clean_authored_unit(raw: Any) -> str:
    """Normalise the author's ``answer_unit`` into something ``convert_value`` can use.

    The author's unit becomes a GRADING TARGET (``convert_value`` converts the model's answer into
    it), so a sentence, a LaTeX wrapper or a hedge must never reach the grader — a bogus target is
    worse than no target, because it rescales a correct answer into a wrong one.

    Strips ``$…$`` and ``\\mathrm{…}`` (including the nested-brace form), turns LaTeX spacing macros
    into real spaces (``mol\\,L^{-1}`` -> ``mol L^-1``; without this it collapses to the unmatchable
    ``molL^-1``), drops a trailing parenthetical, maps every "means-dimensionless" spelling to ``""``,
    and rejects sentence-shaped input so prose can never become a conversion target.
    """
    s = str(raw or "").strip()
    if not s:
        return ""
    s = re.sub(r"\^\s*\{\s*(-?\d+)\s*\}", r"^\1", s)           # ^{-1} -> ^-1 before any unwrap
    s = re.sub(r"\\(?:mathrm|text|mathsf|mathbf|rm)\s*\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\(?:,|;|:|!|quad|qquad)", " ", s)             # LaTeX thin spaces -> real spaces
    s = s.replace("$", "").replace("{", "").replace("}", "").replace("\\", "").strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()              # drop a trailing parenthetical
    s = re.sub(r"[ \t]+", " ", s)
    if s.lower() in _MEANS_DIMENSIONLESS:
        return ""
    # Sentence-shaped input is prose, not a unit. A real unit is short and has few spaces.
    if len(s) > 40 or s.count(" ") > 4:
        return ""
    return s


def _gt_unit_directive(gt_unit: str) -> str:
    """The GROUND TRUTH unit clause for the author prompt.

    When the upstream unit is known, state it. When it is NOT, this used to assert
    ``with unit "(dimensionless)"`` — telling the author the answer has no unit merely because the
    DKG failed to record one, which is how a dimensionless label ended up attached to answers that
    are nothing of the kind (a turnover number in s^-1, a rate constant, a molar mass). Ask for it
    instead, and name the trap: the unit must be the one the worked reasoning ACTUALLY ends in, not a
    prettier or more conventional one, because the stored value is not reconverted before grading.
    """
    u = (gt_unit or "").strip()
    if u:
        return f' with unit "{u}".'
    return (
        " (its unit was NOT recorded upstream).\n"
        "Determine the unit from the worked reasoning above and put it in \"answer_unit\". Use the"
        " SAME unit the worked answer ends in — never a prettier or more conventional one, because"
        " the stored value is NOT reconverted before grading, so a mismatch marks a correct solver"
        " wrong. Leave \"answer_unit\" empty ONLY if the quantity is genuinely dimensionless."
    )


def _author_user_prompt(subq: SubQuestion) -> str:
    guidelines = _read_reference("alibaba_training_guidelines.md")
    latex_std = _read_reference("latex_formatting_standards.md")
    givens = _shared_givens_text(subq)
    if subq.terminal_path:
        ask = f"Determine the {_component_label(subq.terminal_path, subq)}."
    else:
        ask = _strip_scaffolding(subq.prompt_part_text).strip()
    ideal = _strip_scaffolding(subq.ideal_part_text).strip()
    fa = format_final_answer(subq)

    waypoints_block = ""
    if subq.terminal_path or subq.implicit_checks:
        wp_names = ", ".join(_component_label(c.path, subq) for c in subq.implicit_checks)
        terminal_nice = (_component_label(subq.terminal_path, subq)
                         if subq.terminal_path else "final quantity")
        waypoints_block = (
            "\n# HIDDEN WAYPOINTS (do NOT reveal these)\n"
            "This computation yields several quantities, but the question must ask for "
            f"EXACTLY ONE: the {terminal_nice} (the terminal result)."
            + (f" The intermediate quantities ({wp_names}) are STEPS the solver must "
               "derive on its own — do NOT name them, list them, or ask for them in the "
               "question; they are graded separately from the shown work." if wp_names else "")
            + " Ask for the terminal quantity only, as a single final numeric answer.\n"
        )

    _ = _gt_unit_directive          # used in the f-string below; keeps linters from flagging it
    schema_hint = {
        "level": "Graduate",
        "disciplines": ["Physics", "<secondary, optional>"],
        "key_points": ["Title Case Topic", "...3 to 5..."],
        "question": "<one self-contained question, LaTeX math in $...$ / $$...$$>",
        "question_type": "numerical | latex_formula | mcq",
        "options": None,
        "solution_process": "Step 1: ... Step 2: ... (numbered, with reasoning)",
        "final_answer": fa,
        # A real placeholder, not the (usually empty) upstream unit. An empty string here reads to
        # the author as "this answer has no unit", so it echoes the emptiness back and the field is
        # useless downstream -- measured on the chemistry twin as answer_unit == "" on 5283/5283.
        "answer_unit": subq.gt_unit or "<SI unit of the final answer, or \"\" if truly dimensionless>",
    }

    return f"""\
# ALIBABA TRAINING GUIDELINES (authoritative — obey exactly)
{guidelines}

# LATEX FORMATTING STANDARDS (authoritative — obey exactly)
{latex_std}

# YOUR TASK
Rewrite the following Tracer multi-step physics requirement as ONE self-contained
Alibaba question that asks for exactly ONE final numeric answer. Multi-step
reasoning inside the solution is allowed and encouraged, but the QUESTION must
have a single, unique, well-defined answer.

CRITICAL REQUIREMENTS:
- Restate ALL shared givens, constants, scales, scheme and conventions inside the
  question text so it stands completely alone (no reference to "part 1", no
  external tables/figures, nothing "already known").
- STRIP all Tracer scaffolding: do NOT ask the solver to declare a reference
  frame / coordinate system / regime / unit system; do NOT impose a
  "four significant figures" reporting convention; do NOT use the
  "answer in order, each building on the previous" framing.
- The final answer must be a single inline LaTeX expression under 50 characters.
- Units must be SI and written with \\mathrm{{...}}. Reserve an EMPTY answer_unit for
  an answer that is genuinely dimensionless (a ratio, an efficiency, a refractive
  index, a count) — never as a shrug when the unit is merely not stated below.
- The solution must use numbered "Step N:" structure with clear reasoning, and
  must explicitly define each law/formula/constant it uses.

# SOURCE MATERIAL (for your reference; rewrite, do not copy scaffolding)
What this step computes: {subq.computes}
The single ask (Tracer part text):
{ask}

Inputs used by the underlying computation: {json.dumps(subq.inputs_used)}

Reference data / conventions block from the original prompt:
{givens}

Worked reasoning from the ideal response for this step (rewrite cleanly):
{ideal}

# GROUND TRUTH (FIXED — already computed upstream; DO NOT change it)
The correct final answer is {fa}{_gt_unit_directive(subq.gt_unit)}
Your authored question MUST be one whose unique correct answer equals this value.
{waypoints_block}
# OUTPUT
Return STRICT JSON with EXACTLY these keys (no extra keys, no markdown):
{json.dumps(schema_hint, indent=2)}
"""


def _parse_llm_json(text: str) -> dict[str, Any]:
    """Extract the first JSON object from an LLM response (tolerant of fences)."""
    s = text.strip()
    # strip ```json ... ``` fences if present
    s = re.sub(r"^```(?:json)?\s*", "", s)
    s = re.sub(r"\s*```$", "", s)
    # find the outermost {...}
    start = s.find("{")
    end = s.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found in authoring response.")
    blob = s[start: end + 1]
    return json.loads(blob)


def _qa_from_llm(data: dict[str, Any], subq: SubQuestion) -> AlibabaQA:
    """Build an AlibabaQA from LLM JSON, forcing the frozen GT binding."""
    qtype = str(data.get("question_type", "numerical")).strip().lower()
    if qtype not in {"numerical", "latex_formula", "mcq"}:
        qtype = "numerical"
    options = data.get("options")
    if options is not None and not isinstance(options, list):
        options = None
    # final_answer: prefer the deterministically-formatted GT (authoritative),
    # but accept the model's if it is sane and matches; safest is to force ours.
    final_answer = format_final_answer(subq)
    # The author's unit is a SECONDARY source for a field the DKG leaves blank, so it must survive
    # exactly when `gt_unit` is empty. The old line below discarded it in that case
    # (`answer_unit if subq.gt_unit else ""`) — i.e. it kept the author's unit only when it was not
    # needed and dropped it whenever it was. Measured on the chemistry twin: answer_unit == "" on
    # 5283/5283 cases, which left the unit-equivalence rescue inert for an entire corpus.
    authored_unit = _clean_authored_unit(data.get("answer_unit"))
    resolved_unit = (subq.gt_unit or "").strip() or authored_unit
    return AlibabaQA(
        level=_coerce_level(data.get("level")),
        disciplines=data.get("disciplines") or _disciplines_for(subq.source_func_name),
        key_points=data.get("key_points") or _key_points_for(subq.source_func_name, subq.computes),
        question=str(data.get("question", "")).strip() or _fallback_question(subq),
        question_type=qtype,  # type: ignore[arg-type]
        options=options,
        solution_process=str(data.get("solution_process", "")).strip()
        or _fallback_solution(subq),
        final_answer=final_answer,
        # BOTH fields take the resolved unit: answer_unit is what the report and the examiner read,
        # gt_unit is what convert_value and the LLM rescue grade against. Leaving gt_unit empty here
        # would keep the rescue disarmed no matter what the author supplied.
        answer_unit=resolved_unit,
        gt_value=subq.gt_value,
        gt_unit=resolved_unit,
        gt_kind=subq.gt_kind,
        compare_kind=subq.compare_kind,
        source_equation_id=subq.equation_id,
        source_func_name=subq.source_func_name,
        terminal_path=subq.terminal_path,
        implicit_checks=list(subq.implicit_checks),
    )


def _coerce_level(v: Any) -> str:
    s = str(v or "").strip().lower()
    if "under" in s:
        return "Undergraduate"
    return "Graduate"


def author_question(subq: SubQuestion, client: Any | None = None) -> AlibabaQA:
    """Author one Alibaba Q&A from a sub-question.

    Args:
        subq: The decomposed sub-question with frozen ground truth.
        client: An OpenRouter-style client (``complete(role, messages, ...)``)
            or ``None`` for the deterministic fallback.

    Returns:
        A validated :class:`AlibabaQA`. On any LLM/parse error, falls back to
        the deterministic builder.
    """
    if client is None:
        return _fallback_qa(subq)

    user = _author_user_prompt(subq)
    messages = [
        {"role": "system", "content": _AUTHOR_SYSTEM},
        {"role": "user", "content": user},
    ]
    try:
        res = client.complete("authoring", messages)
        data = _parse_llm_json(res.text)
        qa = _qa_from_llm(data, subq)
    except Exception:
        return _fallback_qa(subq)

    # one repair round if there are hard (error) violations
    errors = [v for v in validate_alibaba(qa) if v.severity == "error"]
    if errors:
        repair = (
            "Your previous JSON violated these Alibaba rules:\n"
            + "\n".join(f"- {v.code}: {v.message}" for v in errors)
            + "\nReturn corrected STRICT JSON with the SAME keys, fixing every "
            "violation. Keep the final answer value identical."
        )
        try:
            res2 = client.complete(
                "authoring",
                messages + [
                    {"role": "assistant", "content": res.text},
                    {"role": "user", "content": repair},
                ],
            )
            data2 = _parse_llm_json(res2.text)
            qa2 = _qa_from_llm(data2, subq)
            errors2 = [v for v in validate_alibaba(qa2) if v.severity == "error"]
            if len(errors2) <= len(errors):
                qa = qa2
        except Exception:
            pass

    return qa
