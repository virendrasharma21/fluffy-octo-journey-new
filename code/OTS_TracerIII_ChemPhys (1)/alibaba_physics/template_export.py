"""Emit Alibaba *labs* template-format files and maintain the unified
``stumped_v1.json``.

Two jobs, both **network-free except for the optional opus-4.8 enrichment**:

1. **Per-case template file.** :func:`write_template_file` turns one examined case
   (a :class:`~alibaba_physics.schema.QuestionExam` + its verbatim
   ``ideal_response.md``) into a single JSON object shaped exactly like
   ``alibaba_physics_examples/output_template/labs_phy_phase3_0015.json`` and writes
   it as ``<case_id>.json`` inside the case folder.  Ground truth, the gold final
   answer, and the verbatim model responses are copied deterministically; only the
   non-scored taxonomy fields (``knowledge_points`` / ``discipline`` /
   ``question_type``) and the *presentation* of ``solution_process`` (re-segmented
   into ``Step N:`` blocks) may be touched by claude-opus-4-8 — gated, guarded, and
   with a deterministic fallback (so a key-less run still produces every file).

2. **Unified append.** :func:`append_case_from_folder` reads a per-case
   ``<case_id>.json`` and, when Qwen was stumped ``>= min_stumped`` of its trials,
   **appends** it to ``stumped_v1.json`` — creating the file with the first such
   case, giving each later one ``id = max+1`` (append order, stable ids), and
   updating in place by ``prompt_id`` so re-runs never duplicate.
   :func:`bootstrap_unified` loops that over the existing ``case_*`` folders.

The opus path mirrors ``tracer_process.processes.physics.equation_hardness._call_opus``
(physics trusts only Opus 4.8); see that module for the provider routing it reuses.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any

from .domain_lookup import domain_fields
from .latex_rules import validate_template_object
from .normalize import (
    classify_question_type,
    coerce_level_name,
    ensure_inline_answer,
    normalize_answer_unit,
    normalize_text,
    title_case_points,
)
from .schema import ModelExam, QuestionExam

# Stable namespace for deterministic per-case UUIDv5 (so re-runs reproduce uuids).
_UUID_NAMESPACE = uuid.UUID("a7f1c0de-0000-4000-8000-616c69626162")  # "alibab"
_LLM_MODEL = "deepseek/deepseek-v4-pro"  # DEFAULT helper LLM; pipeline overrides via ALIBABA_LLM_MODEL


def _llm_model() -> str:
    """The helper/grading LLM slug, read at CALL time so the config (``ALIBABA_LLM_MODEL``, set by
    the pipeline from ``examine.grading_model``) overrides this default. Routed by slug prefix via
    ``_call_llm`` (e.g. ``deepseek/*`` -> OpenRouter). No opus is hardcoded."""
    return os.environ.get("ALIBABA_LLM_MODEL", "").strip() or _LLM_MODEL

# Env switches (default OFF so nothing calls the network unexpectedly).
_ENABLE_ENV = "ALIBABA_LLM_TAGS"      # "1"/"true" -> allow opus enrichment
_REFRESH_ENV = "ALIBABA_REFRESH_TAGS"  # "1"/"true" -> recompute even if cached


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #


def _truthy(env_name: str) -> bool:
    return os.environ.get(env_name, "").strip().lower() in {"1", "true", "yes", "on"}


def add_audits_enabled() -> bool:
    """Responsible-AI audit-trail attach switch (set by the general-case pipeline from
    case_options.add_audits via ALIBABA_ADD_AUDITS). When true, the examine engine attaches an
    ``audits`` key (the generation + examine audit/check/fix trail) to results.json and the
    ``<case_id>.json`` template (-> stumped.json)."""
    return _truthy("ALIBABA_ADD_AUDITS")


# --------------------------------------------------------------------------- #
# Responsible-AI constants-stated check (part of the audit trail).
# --------------------------------------------------------------------------- #
_CONSTANTS_VERDICTS = (
    "there are constants and they are stated",
    "there are no constants used in this question and golden response",
    "there is ambiguity with the constants",
)

_CONSTANTS_CHECK_SYSTEM = (
    "You are a physics exam integrity auditor. Given a PROBLEM statement and its GOLDEN SOLUTION, "
    "decide how PHYSICAL CONSTANTS are handled. A physical constant is a fundamental / tabulated "
    "value the solver cannot derive from the problem (e.g. k_B, h, hbar, c, e, G, N_A, R, epsilon_0, "
    "mu_0, sigma, m_e, m_p, the Rydberg constant, the Faraday constant, standard gravity g, standard "
    "atomic masses). It is NOT a value that is defined by or given in the problem itself. Classify "
    "into EXACTLY ONE case and reply with the corresponding VERBATIM string and NOTHING else:\n"
    "1. The golden solution uses one or more physical constants AND every such constant's numerical "
    "value is given in the problem statement -> 'there are constants and they are stated'\n"
    "2. The golden solution uses NO physical constants -> 'there are no constants used in this "
    "question and golden response'\n"
    "3. The golden solution uses a physical constant whose value is NOT stated in the problem "
    "statement (the solver would have to supply it from memory) -> 'there is ambiguity with the "
    "constants'"
)


def constants_stated_check(prompt_text: str, ideal_text: str, *, max_tokens: int = 700) -> str:
    """LLM audit of physical-constant handling across the FINAL prompt + golden solution. Returns
    ONE of the three canonical verdict strings in ``_CONSTANTS_VERDICTS`` (or a short 'unavailable'
    note if the grading LLM cannot be reached). Uses the grading LLM (:func:`_call_opus`, i.e.
    ``examine.grading_model`` via ALIBABA_LLM_MODEL, routed through the shared provider router)."""
    user = (
        f"PROBLEM (prompt.md):\n{(prompt_text or '').strip()}\n\n"
        f"GOLDEN SOLUTION (ideal_response.md):\n{(ideal_text or '').strip()}\n\n"
        "Reply with exactly one of the three verdict strings and nothing else."
    )
    try:
        out = _call_opus(_CONSTANTS_CHECK_SYSTEM, user, max_tokens=max_tokens)
    except Exception:  # noqa: BLE001 - the audit must never break reporting
        out = None
    if not out or not str(out).strip():
        return "constants check unavailable (grading LLM returned no response)"
    low = str(out).strip().lower()
    # Primary: the model is instructed to reply with a VERBATIM canonical string.
    for v in _CONSTANTS_VERDICTS:
        if v in low:
            return v
    # Fallback heuristics for a paraphrased reply (MOST specific first).
    if "ambigu" in low:
        return _CONSTANTS_VERDICTS[2]
    if "constant" in low and "no " in low and "stated" not in low:
        return _CONSTANTS_VERDICTS[1]
    if "constant" in low and "stated" in low:
        return _CONSTANTS_VERDICTS[0]
    return str(out).strip()[:200]


def _stable_uuid(case_id: str) -> str:
    return str(uuid.uuid5(_UUID_NAMESPACE, case_id or ""))


def _resolve_answer_unit(qa: Any) -> str:
    """The reported unit: ``qa.answer_unit`` else ``qa.gt_unit`` else ``""``."""
    return (getattr(qa, "answer_unit", "") or getattr(qa, "gt_unit", "") or "").strip()


def _discipline_str(qa: Any) -> str:
    disc = list(getattr(qa, "disciplines", []) or [])
    return ", ".join(d for d in disc if str(d).strip()) or "Physics"


def _natural_key(name: str) -> list[Any]:
    """Sort key so ``case_4`` < ``case_10`` (numeric runs compared as ints)."""
    return [int(tok) if tok.isdigit() else tok for tok in re.split(r"(\d+)", name)]


# --------------------------------------------------------------------------- #
# Deterministic Step-N segmentation of the gold ideal response
# --------------------------------------------------------------------------- #

_HEADING_RE = re.compile(r"(?m)^[ \t]{0,3}#{1,6}[ \t]+(.+?)[ \t]*$")


_TERMINAL_NUM = re.compile(
    r"(-?\d+(?:\.\d+)?)\s*(?:\\times|\\cdot)\s*10\^\{?\s*(-?\d+)\s*\}?"
    r"|(-?\d+(?:\.\d+)?[eE][-+]?\d+)"
    r"|(-?\d+(?:\.\d+)?)"
)


def _first_number(text: str) -> float | None:
    """The first numeric literal in *text*, understanding LaTeX `a \\times 10^{b}`."""
    m = _TERMINAL_NUM.search(text or "")
    if not m:
        return None
    try:
        if m.group(1) is not None:
            return float(m.group(1)) * 10.0 ** int(m.group(2))
        return float(m.group(3) if m.group(3) is not None else m.group(4))
    except (TypeError, ValueError):
        return None


# NOTE — a DETERMINISTIC terminal-value check (C36) was attempted here and REMOVED as unworkable.
# `final_answer` is authored rather than parsed, so it can disagree with the derivation, and 7
# cases in the stumped audit do exactly that: the solution transforms to the requested frame
# correctly and the key quotes the PRE-transform intermediate. But the defect cannot be found by
# text position. Measured on those 7 (`case_1092`/id 83 is the documented example: correct 4313 on
# line 70, shipped 3813 on line 64, of 79 lines):
#   * "last line carrying a number"  -> catches 7/7 but flags 49/60 unrelated cases, because
#     solutions close with prose commentary whose numbers are not the answer;
#   * "answer appears in the last N lines" -> flags almost nothing (2/7 at N=3, 0/7 at N=20),
#     because the closing text usually repeats the SAME wrong value the key carries.
# Both the right and the wrong value sit mid-solution, and which line is a "result" versus a
# remark is a semantic judgement. C36 is therefore enforced by the LLM auditor (now present in
# `_REQUIRED_CHECKS`), not here. A viable deterministic variant would need the frame/boost factor
# from `case_options`, checking that the key differs from the untransformed value by exactly that.


def _deterministic_solution_steps(
    ideal_md: str, *, final_answer: str, answer_unit: str
) -> str:
    """Segment ``ideal_md`` into ``Step 1: … Step N:`` blocks WITHOUT changing any
    content. Splits on markdown headings; if there are none, on blank-line
    paragraphs. Guarantees the final step states the gold final answer."""
    text = (ideal_md or "").strip()
    blocks: list[tuple[str, str]] = []  # (title, body)

    headings = list(_HEADING_RE.finditer(text))
    if headings:
        # Optional preamble before the first heading becomes its own step.
        pre = text[: headings[0].start()].strip()
        if pre:
            blocks.append(("Setup", pre))
        for i, m in enumerate(headings):
            title = m.group(1).strip()
            body_start = m.end()
            body_end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
            body = text[body_start:body_end].strip()
            blocks.append((title, body))
    else:
        # No headings -> paragraphs (blank-line separated).
        paras = [p.strip() for p in re.split(r"\n[ \t]*\n", text) if p.strip()]
        for p in paras:
            blocks.append(("", p))

    if not blocks:
        blocks = [("", text)] if text else []

    lines: list[str] = []
    for i, (title, body) in enumerate(blocks, 1):
        head = f"Step {i}: {title}".rstrip(": ").rstrip() if title else f"Step {i}:"
        lines.append(f"{head}\n{body}".rstrip())

    out = "\n\n".join(lines).strip()

    # Ensure the gold final answer is present in the closing step.
    fa = (final_answer or "").strip()
    fa_body = fa[1:-1].strip() if fa.startswith("$") and fa.endswith("$") else fa
    unit = f" {answer_unit}".rstrip() if answer_unit else ""
    if fa_body and fa_body not in out:
        n = len(blocks) + 1
        out = f"{out}\n\nStep {n}: Final answer: {fa}{unit}.".strip()
    return out


# --------------------------------------------------------------------------- #
# Optional opus-4.8 enrichment (tags + solution re-segmentation)
# --------------------------------------------------------------------------- #


def _first_json_obj(text: str) -> dict[str, Any] | None:
    """Parse the first balanced top-level ``{...}`` object in *text*, or ``None``
    (mirrors ``equation_hardness._first_json_obj``)."""
    depth = 0
    start = -1
    in_str = False
    esc = False
    for i, ch in enumerate(text or ""):
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if in_str:
            continue
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                try:
                    obj = json.loads(text[start : i + 1])
                    return obj if isinstance(obj, dict) else None
                except json.JSONDecodeError:
                    start = -1
    return None


def _call_opus(system: str, user: str, *, max_tokens: int = 64000) -> str | None:
    """Call claude-opus-4-8 via whichever in-repo client is importable (same
    strategy as ``equation_hardness._call_opus``). Returns text or ``None`` on any
    import/call failure. Caller does the API-key precheck.

    Every actual model call is taken under the process-global concurrency slot
    (:func:`alibaba_physics._concurrency.model_call_slot`) so the 48-way driver pool
    cannot exceed its configured cap on simultaneous LLM calls (the slot is a no-op
    until the driver installs a cap, so other callers/tests are unaffected)."""
    from ._concurrency import model_call_slot
    try:
        from scripts.generate_rlvr_cases_physics import _call_llm  # type: ignore

        with model_call_slot():
            txt = _call_llm(
                system, user, model=_llm_model(), max_tokens=max_tokens,
                thinking_budget=2048, purpose="alibaba_template_enrich",
            )
        if txt and txt.strip():
            return txt
    except Exception:  # noqa: BLE001 - fall through to the plain client
        pass
    try:
        from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (  # type: ignore
            _dead_envs_from_file, _get_response_from_prompt, _pool_from_env,
        )

        # KEY POOL on the fallback path too. Path 1 above is what normally applies the grading pool
        # (via _call_llm -> _pool_for_model), but `scripts/` has no __init__.py, so a site-packages
        # `scripts` package shadows it and path 1 raises ImportError -- observed in a real run. This
        # path takes no api_key, so it silently used the ROUTER DEFAULT env var for the slug
        # (OPENROUTER_API_KEY for `deepseek/*`). When that key is the one the startup probe benched,
        # the grading judge returns None on EVERY trial and the examine degrades to deterministic-only
        # grading -- with a clean log. So pick a live pooled key explicitly.
        _model = _llm_model()
        _api_key = None
        try:
            _dead = _dead_envs_from_file()
            for _var in ("RCGS_GRADING_POOL", "RCGS_GEN_POOL"):
                _cands = [d for d in _pool_from_env(_var)
                          if not (d.get("model") or "") or d.get("model") == _model]
                _live = [d["key_env"] for d in _cands
                         if d.get("key_env") not in _dead and os.environ.get(d.get("key_env") or "")]
                if _live:
                    _api_key = os.environ.get(_live[0])
                    break
        except Exception:  # noqa: BLE001 - no pool visible -> router default, as before
            _api_key = None

        with model_call_slot():
            resp = _get_response_from_prompt(
                _model,
                [{"role": "user", "content": user}],
                system_prompt=system,
                max_tokens=max_tokens,
                purpose="alibaba_template_enrich",
                api_key=_api_key,
            )
        return (resp or {}).get("text") or None
    except Exception:  # noqa: BLE001
        return None


_ENRICH_SYSTEM = (
    "You are a PhD physicist tagging an exam problem for a physics question bank. "
    "From the problem statement and its gold solution, return STRICT JSON with keys:\n"
    '  "knowledge_points": 3-6 short Title-Case physics topic tags (concepts, not '
    "sentences, e.g. \"WKB Approximation\", \"Method of Characteristics\");\n"
    '  "discipline": one comma-joined specificity string, broad->narrow, starting '
    'with "Physics" (e.g. "Physics, Plasma Physics, Magnetized Plasma");\n'
    '  "question_type": exactly one of "numerical", "latex_formula", "mcq".\n'
    "Return ONLY the JSON object. Do not invent physics; tags must reflect the given "
    "content."
)


def enrich_tags(
    prompt: str,
    ideal_response_md: str,
    *,
    qa: Any,
    enable: bool = False,
) -> dict[str, Any]:
    """Return ``{knowledge_points, discipline, question_type, _provenance}``.

    Uses deepseek/deepseek-v4-pro (OpenRouter) when ``enable`` and ``OPENROUTER_API_KEY`` is set and the
    call/parse succeeds; otherwise the deterministic fallback
    (``qa.key_points`` / joined ``qa.disciplines`` / ``qa.question_type``).
    """
    fallback = {
        "knowledge_points": list(getattr(qa, "key_points", []) or []),
        "discipline": _discipline_str(qa),
        "question_type": getattr(qa, "question_type", "numerical"),
        "_provenance": "deterministic-fallback",
    }
    if not (enable and os.environ.get("OPENROUTER_API_KEY", "").strip()):
        return fallback

    user = (
        f"PROBLEM:\n{(prompt or '').strip()}\n\n"
        f"GOLD SOLUTION:\n{(ideal_response_md or '').strip()}\n\n"
        "Return the JSON now."
    )
    txt = _call_opus(_ENRICH_SYSTEM, user, max_tokens=64000)
    obj = _first_json_obj(txt or "")
    if not obj:
        return fallback

    kps = obj.get("knowledge_points")
    kps = [str(x).strip() for x in kps if str(x).strip()] if isinstance(kps, list) else []
    disc = str(obj.get("discipline", "")).strip()
    qt = str(obj.get("question_type", "")).strip()
    if qt not in {"numerical", "latex_formula", "mcq"}:
        qt = fallback["question_type"]
    return {
        "knowledge_points": kps or fallback["knowledge_points"],
        "discipline": disc or fallback["discipline"],
        "question_type": qt,
        "_provenance": f"llm:{_llm_model()}",
    }


_STEPS_SYSTEM = (
    "You reformat an EXISTING gold physics solution into explicit numbered steps. "
    "RULES: re-segment the given derivation into 'Step 1: ... Step 2: ... Step N: ...'; "
    "PRESERVE every equation, symbol, and number EXACTLY; do NOT add, drop, or alter "
    "any physics or any value; the FINAL step MUST state the given final answer "
    "verbatim. Output ONLY the reformatted step text (no preamble, no JSON)."
)


def restructure_solution_steps(
    ideal_response_md: str,
    *,
    qa: Any,
    gt: dict[str, Any] | None = None,
    enable: bool = False,
) -> dict[str, str]:
    """Re-segment the gold derivation into ``Step N:`` blocks.

    Returns ``{"solution_process": str, "_provenance": str}``. The LLM path runs
    only when ``enable`` + ``OPENROUTER_API_KEY``; a hard guard requires the gold
    final answer to survive in the output, else it falls back to deterministic
    segmentation (which is itself step-structured)."""
    final_answer = getattr(qa, "final_answer", "") or ""
    answer_unit = _resolve_answer_unit(qa)
    fa_body = final_answer.strip()
    if fa_body.startswith("$") and fa_body.endswith("$"):
        fa_body = fa_body[1:-1]
    fa_body = fa_body.strip()

    det = _deterministic_solution_steps(
        ideal_response_md, final_answer=final_answer, answer_unit=answer_unit
    )

    if not (enable and os.environ.get("OPENROUTER_API_KEY", "").strip()):
        return {"solution_process": det, "_provenance": "deterministic-segmentation"}

    order = (gt or {}).get("execution_order") or []
    user = (
        f"FINAL ANSWER (must appear verbatim in the last step): {final_answer} "
        f"{answer_unit}\n"
        f"COMPUTATION ORDER: {order}\n\n"
        f"GOLD DERIVATION:\n{(ideal_response_md or '').strip()}\n\n"
        "Reformat into Step 1..N now."
    )
    txt = _call_opus(_STEPS_SYSTEM, user, max_tokens=64000)
    out = (txt or "").strip()
    # Guard: must be step-shaped AND retain the gold final answer.
    ok = bool(out) and out.lstrip().lower().startswith("step 1") and (
        not fa_body or fa_body in out
    )
    if ok:
        return {"solution_process": out, "_provenance": f"llm:{_llm_model()}"}
    return {"solution_process": det, "_provenance": "deterministic-segmentation"}


# --------------------------------------------------------------------------- #
# Build one template object
# --------------------------------------------------------------------------- #


def _display_model_name(slug: str, reasoning_effort: str = "") -> str:
    """Output display name for a model trial. A model run with ``reasoning_effort``
    'high' is a thinking-mode run, so it is named with a ``-thinking`` suffix in the
    emitted template (e.g. ``qwen/qwen3.7-max`` at high effort -> ``qwen/qwen3.7-max-
    thinking``). Slugs that already carry ``-thinking`` are left unchanged."""
    s = slug or ""
    if (reasoning_effort or "").strip().lower() == "high" and not s.endswith("-thinking"):
        return f"{s}-thinking"
    return s


def _build_model_response(qexam: QuestionExam) -> list[dict[str, Any]]:
    """The Qwen trials as the template's ``model_response`` entries (verbatim)."""
    qwen: ModelExam | None = qexam.qwen
    if qwen is None:
        return []
    out: list[dict[str, Any]] = []
    for t in qwen.trials:
        out.append({
            "data": {
                "id": int(t.trial_index) + 1,
                "content": t.raw_text or "",
                "reasoning_content": "",
                "mark_incorrect": (not t.correct),
                "usage": {},
            },
            "model": {
                "id": 60,
                "name": _display_model_name(t.slug or qwen.slug,
                                            getattr(t, "reasoning_effort", "")),
            },
        })
    return out


def build_template_object(
    qexam: QuestionExam,
    *,
    ideal_response_md: str,
    case_id: str,
    tags: dict[str, Any] | None = None,
    solution_process: str | None = None,
    question_override: str | None = None,
    audits: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Map one examined case to the labs template object (no top-level ``id`` — that
    is injected only on append to the unified file).

    Ground truth, the gold final answer, and the verbatim model responses are
    copied deterministically. ``tags`` (Part 3) and ``solution_process`` (Part 4),
    when given, supply the LLM-enriched non-scored fields; otherwise they fall back
    to ``qa.*`` and a deterministic step-segmentation of ``ideal_response_md``.
    """
    qa = qexam.qa
    answer_unit = _resolve_answer_unit(qa)
    # Per-case taxonomy: constant domain="physics" + the source function's corpus
    # domain -> subdomain and corpus subdomain -> tertiary_domain (comma-joined),
    # plus graduate_level (PHD/GRAD) when ALIBABA_DOMAIN_EDC_LEVEL is on. Splatted
    # into `obj` below so the level ships with the record it belongs to rather than
    # depending on the later domain_tagging sweep reaching it.
    dom = domain_fields(getattr(qa, "source_func_name", ""))

    tg = tags or {
        "knowledge_points": list(getattr(qa, "key_points", []) or []),
        "discipline": _discipline_str(qa),
        "question_type": getattr(qa, "question_type", "numerical"),
    }
    if solution_process is None:
        solution_process = _deterministic_solution_steps(
            ideal_response_md, final_answer=qa.final_answer, answer_unit=answer_unit
        )

    # --- Deterministic spec normalization of the AUTHORED fields (LaTeX standards
    # / training guidelines). Applied at this single choke point so EVERY emit path
    # (deterministic, LLM-enriched, or cached) yields a conformant template. ---
    input_text = normalize_text(question_override if question_override is not None else qa.question)
    solution_process = normalize_text(solution_process)
    final_answer = ensure_inline_answer(qa.final_answer)        # guarantee inline $...$
    answer_unit = normalize_answer_unit(answer_unit)            # m/s^2 -> m s^-2
    knowledge_points = title_case_points(list(tg.get("knowledge_points", []) or []))
    question_type = classify_question_type(
        final_answer, tg.get("question_type", getattr(qa, "question_type", "numerical"))
    )                                                          # essay-style -> latex_formula
    level_name = coerce_level_name(getattr(qa, "level", ""))   # Doctorate -> Graduate

    qwen = qexam.qwen
    qwen_stumped = int(qwen.stumped_count) if qwen is not None else 0
    breaks = "Yes" if qwen_stumped > 0 else "No"

    obj = {
        "case_id": case_id,
        **dom,                       # domain, subdomain, tertiary_domain [, graduate_level]
        "uuid": _stable_uuid(case_id),
        "turn": 1,
        "question_type": question_type,
        "input_text": input_text,
        "solution_process": solution_process,
        "thinking_process": "",
        "final_answer": final_answer,
        "incorrect_responses": [],
        "shuffled_options": "",
        "answer_unit": answer_unit,
        "knowledge_points": knowledge_points,
        "status": "",
        "model_response": _build_model_response(qexam),
        "benchmark_model_response": [],
        "media_link": [],
        "frontier_model_correct_answer": 0,
        "breaks_model": breaks,
        "pillar": {"name": ""},
        "category": {"name": ""},
        "level": {"name": level_name},
        "discipline": {"name": tg.get("discipline", _discipline_str(qa))},
        "no_unit_required": not bool(answer_unit),
        "start_time": "",
        "end_time": "",
        "created_by": {"uid": "999", "name": "innolabs", "email": ""},
        "total_frontier_models_stumped": 0,
        "mut_stumped": qwen_stumped,
    }
    # Responsible-AI audit trail (--add-audits). Attached to the template object so it flows into
    # <case_id>.json and, on append, into stumped.json. Omitted entirely when the flag is off.
    if audits is not None:
        obj["audits"] = audits
    return obj


def write_template_file(
    exams: list[QuestionExam],
    out_dir: str | Path,
    *,
    case_id: str,
    ideal_response_md: str,
    prompt_text: str | None = None,
    gt: dict[str, Any] | None = None,
    enable_llm: bool | None = None,
    refresh: bool | None = None,
    question_override: str | None = None,
    solution_override: str | None = None,
    audits: dict[str, Any] | None = None,
) -> str | None:
    """Write ``<case_id>.json`` (a 1-element JSON array) into ``out_dir``.

    ``question_override`` / ``solution_override`` (when given) supply already-
    LaTeX-formatted ``input_text`` / ``solution_process`` and take precedence over
    the cache and the deterministic step-segmentation (so the template's solution is
    the step-segmented gold AFTER the format pass).

    Caching: when the file already exists and ``refresh`` is off, the previously
    enriched ``knowledge_points`` / ``discipline`` / ``question_type`` /
    ``solution_process`` are reused (no opus call), while GT / answer / model
    responses are rebuilt from the current exams. Returns the path, or ``None`` if
    there is nothing to write.
    """
    if not exams:
        return None
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"{case_id}.json"

    if enable_llm is None:
        enable_llm = _truthy(_ENABLE_ENV)
    if refresh is None:
        refresh = _truthy(_REFRESH_ENV)

    qexam = exams[0]
    qa = qexam.qa

    tags: dict[str, Any] | None = None
    solution_process: str | None = solution_override  # explicit override wins

    # Reuse cached enrichment from an existing file unless refreshing.
    if dest.exists() and not refresh:
        try:
            prev = json.loads(dest.read_text(encoding="utf-8"))
            prev_obj = prev[0] if isinstance(prev, list) and prev else {}
        except (OSError, json.JSONDecodeError, IndexError):
            prev_obj = {}
        if prev_obj:
            tags = {
                "knowledge_points": prev_obj.get("knowledge_points", []),
                "discipline": (prev_obj.get("discipline") or {}).get("name", ""),
                "question_type": prev_obj.get("question_type", ""),
            }
            if solution_process is None:
                solution_process = prev_obj.get("solution_process")

    if tags is None:
        tags = enrich_tags(
            prompt_text or qa.question, ideal_response_md, qa=qa, enable=bool(enable_llm)
        )
    if solution_process is None:
        solution_process = restructure_solution_steps(
            ideal_response_md, qa=qa, gt=gt, enable=bool(enable_llm)
        )["solution_process"]

    obj = build_template_object(
        qexam,
        ideal_response_md=ideal_response_md,
        case_id=case_id,
        tags=tags,
        solution_process=solution_process,
        question_override=question_override,
        audits=audits,
    )
    _atomic_write_json(dest, [obj])

    # Spec-conformance gate (non-blocking): validate the emitted template and record
    # any residual LaTeX/structural violations beside it as <case_id>.violations.json
    # so a malformed authored field is auditable rather than silently shipped.
    side = out / f"{case_id}.violations.json"
    try:
        viol = validate_template_object(obj)
        if viol:
            _atomic_write_json(
                side,
                [{"severity": v.severity, "code": v.code, "message": v.message}
                 for v in viol],
            )
        elif side.exists():
            side.unlink()
    except Exception:  # noqa: BLE001 - logging must never break the emit
        pass
    return str(dest)


# --------------------------------------------------------------------------- #
# Unified stumped_v1.json — incremental append
# --------------------------------------------------------------------------- #


def case_is_stumped(qexam: QuestionExam, min_stumped: int = 3) -> bool:
    return qexam.qwen is not None and qexam.qwen.stumped_count >= min_stumped


def load_exam_from_results(
    results_json_path: str | Path,
) -> tuple[str, str, QuestionExam] | None:
    """Rehydrate ``(case_id, ideal_response_md, QuestionExam)`` from a case's
    ``results.json`` (same approach as ``report.render_submission``). ``None`` if
    the file is missing/empty/unparseable."""
    p = Path(results_json_path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    questions = data.get("questions") or []
    if not questions:
        return None
    try:
        qexam = QuestionExam.model_validate(questions[0])
    except Exception:  # noqa: BLE001 - skip a malformed record
        return None
    return (
        str(data.get("case_id", data.get("prompt_id", ""))),
        str(data.get("ideal_response_md", "")),
        qexam,
    )


class UnifiedStoreCorrupt(RuntimeError):
    """The unified stumped file exists, is non-empty, and does not parse as JSON.

    Raised instead of degrading to "empty", because the two are not the same thing: an empty
    read makes :func:`append_case_to_unified` restart ids at 1 and orphan everything already
    written. Carries the ``unified_store_corrupt`` marker so a DRIVER can recognise it without
    importing this module -- the pipeline selects its examine engine dynamically and must not
    know the engine's file layout (see ``_import_examine_engine``). Drivers should treat it as
    RUN-fatal, not case-fatal.

    The damaged file is deliberately LEFT WHERE IT IS. Moving it aside (the first design) makes
    the very next append read "absent", create a fresh array, and carry on -- re-opening the
    door this exception exists to shut. Left in place the store fails closed: every subsequent
    read raises, so no run can quietly build a second set on top of a lost one. Renaming it is
    an operator decision, taken once the entries have been rebuilt from the case dirs.
    """

    unified_store_corrupt = True


def _atomic_write_json(dest: Path, obj: Any) -> None:
    """Write JSON to ``dest`` via a PRIVATE temp file + atomic rename (preserve unicode).

    The temp name MUST be unique per writer. It used to be a fixed ``<dest>.tmp``, which
    ``domain_tagging._augment_stumped_entry`` computes identically -- so two concurrent writers
    interleaved their bytes into one temp file and ``os.replace`` published the wreckage as
    ``stumped.json``. ``os.replace`` is atomic; the ``write_text`` into a SHARED temp is not, so
    the per-write atomicity bought nothing. mkstemp in ``dest.parent`` keeps the rename on one
    filesystem (and therefore atomic). This is defence in depth, not a substitute for the
    caller's lock.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dest.parent, prefix=dest.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, dest)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def _read_unified(unified_path: Path) -> list[dict[str, Any]]:
    """The unified array, or ``[]`` when the file is genuinely absent/empty.

    A non-empty file that will not parse raises :class:`UnifiedStoreCorrupt`. Returning ``[]``
    there (the old behaviour) is indistinguishable from "no file yet": the caller sets
    ``existed = False``, logs ``created id=1``, and silently rebuilds the array on top of the
    entries it just discarded. The file is left untouched -- see the exception's docstring for
    why not quarantining it is the safer half of this fix.
    """
    try:
        raw = unified_path.read_text(encoding="utf-8")
    except OSError:
        return []                       # genuinely absent -> the first case creates it
    if not raw.strip():
        return []
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise UnifiedStoreCorrupt(
            f"unified stumped file {unified_path.name} is corrupt ({exc}). Refusing to restart "
            f"id numbering on top of it -- rebuild the set from the case dirs, then move the "
            f"damaged file aside by hand."
        ) from exc
    return data if isinstance(data, list) else []


def append_case_to_unified(
    unified_path: str | Path,
    obj: dict[str, Any],
    *,
    case_id: str,
    dedup: bool = True,
) -> dict[str, Any]:
    """Append ``obj`` to the unified ``stumped_v1.json``.

    Creates the file with the first case (``id = 1``); each later case gets
    ``id = max(existing) + 1`` (append order). When ``dedup`` and an element with
    the same ``prompt_id`` exists, it is updated in place keeping its id (no
    duplicate, no renumbering). Atomic write. Returns
    ``{"action", "id", "total"}``.
    """
    path = Path(unified_path)
    arr = _read_unified(path)
    existed = path.exists() and bool(arr)

    idx = None
    if dedup:
        for i, e in enumerate(arr):
            if e.get("case_id", e.get("prompt_id")) == case_id:
                idx = i
                break

    if idx is not None:
        keep_id = arr[idx].get("id")
        new_elem = {"id": keep_id, **{k: v for k, v in obj.items() if k != "id"}}
        arr[idx] = new_elem
        action, the_id = "update", keep_id
    else:
        new_id = max((int(e.get("id", 0)) for e in arr), default=0) + 1
        new_elem = {"id": new_id, **{k: v for k, v in obj.items() if k != "id"}}
        arr.append(new_elem)
        action, the_id = ("appended" if existed else "created"), new_id

    _atomic_write_json(path, arr)
    return {"action": action, "id": the_id, "total": len(arr)}


_FINAL_LINE_RE = re.compile(r"^FINAL:\s*(.+?)\s*$", re.MULTILINE)


def _report_section(report: str, head: str) -> str:
    """One `### <head>` section of the examiner report, flattened to a single line."""
    m = re.search(rf"###\s*{head}\s*\n(.*?)(?=\n###|\nresult\s*[:=]|\Z)",
                  report, re.IGNORECASE | re.DOTALL)
    return re.sub(r"\s+", " ", (m.group(1) if m else "").strip())


def _report_finding(report: str) -> str:
    """The examiner's DEFECT, falling back to its RECONCILIATION when Defect is empty.

    Order matters and must be Defect-first. The report is emitted as
    ``### Comparison`` / ``### Reconciliation`` / ``### Defect`` (case_examiner.py:247-253),
    so a single ``(Defect|Reconciliation)`` alternation matches whichever comes FIRST in
    the document -- i.e. always Reconciliation -- and records several hundred characters
    of "here is how I checked myself" instead of the one-line verdict. ``re.search``
    returns the first match POSITION in the text; it does not prefer the first branch in
    the pattern, so listing Defect first there buys nothing.

    That also diverges from the corpus: the save_of_5000 batch runner
    (report_builder.defect_prose) resolves Defect first, and in the 2,929-case chemistry
    corpus this field is ``"none"`` in 2,325 records with a median length of 4 characters.
    The same key must not mean two different things across one corpus.
    """
    return _report_section(report, "Defect") or _report_section(report, "Reconciliation")


def examination_record(res: dict[str, Any]) -> dict[str, Any]:
    """The case-examiner verdict, condensed for the audit trail.

    ``res`` is what :func:`case_examiner.examine_case` returns. The full report is
    already written to the case dir as markdown, so what is kept here is the part
    worth querying across thousands of cases: what the examiner decided, the
    answer it committed to BEFORE it saw the authored one, and the defect it named
    (empty when it found none).

    The examiner's model SLUG is deliberately NOT recorded. It is internal
    tooling, the corpus ships to third parties, and the slug is not needed to
    interpret a verdict. (The model under test is a different matter — that one is
    the product, and stays in ``model_response``.) The slug remains in the
    per-case markdown report and the run log if it is ever needed for debugging.
    """
    blind = str(res.get("blind") or "")
    # `examine_case` returns res["report"] as the PATH of the markdown report it wrote
    # (_write_report -> str(p)), NOT the report body -- while a batch caller may pass the
    # text directly. Handle both: read the file when it is a path that exists, otherwise
    # treat the value as the text. Regexing the path would silently yield finding="".
    report = str(res.get("report") or "")
    if report and len(report) < 4096 and "\n" not in report:
        try:
            _p = Path(report)
            if _p.is_file():
                report = _p.read_text(encoding="utf-8")
        except (OSError, ValueError):
            pass
    finals = _FINAL_LINE_RE.findall(blind)
    finding = _report_finding(report)
    try:
        from .case_examiner import ExaminerConfig

        tol = ExaminerConfig.from_env().tol_pct
    except Exception:  # noqa: BLE001 - the audit trail must NEVER break the append
        tol = 0.0
    return {
        "verdict": str(res.get("verdict") or ""),
        "tol_pct": tol,
        "blind_answer": finals[-1].strip() if finals else "",
        "finding": finding,
    }


def attach_examination_audit(obj: dict[str, Any], res: dict[str, Any] | None) -> None:
    """Record the examiner verdict at ``audits.examine.examination``, in place.

    A no-op unless ``--add-audits`` is on AND the examiner actually ran, so a run
    without either is byte-identical to before.

    ``examination`` is written LAST inside ``audits.examine`` — immediately after
    ``grading`` — by rebuilding the sub-dict rather than assigning into it, so the
    position holds even if the key already exists from an earlier pass.
    """
    if res is None or not add_audits_enabled():
        return
    audits = obj.get("audits")
    if not isinstance(audits, dict):
        return
    examine = audits.get("examine")
    if not isinstance(examine, dict):
        examine = {}
    rebuilt = {k: v for k, v in examine.items() if k != "examination"}
    rebuilt["examination"] = examination_record(res)
    audits["examine"] = rebuilt


def examine_candidate(
    case_json_path: str | Path,
    *,
    min_stumped: int = 3,
) -> dict[str, Any] | None:
    """Run the post-stump examiner for one case, OUTSIDE any caller-held lock.

    Returns the examiner result dict, or ``None`` when there is nothing to do
    (unreadable file, below the stump gate, or the examiner disabled).

    WHY THIS EXISTS SEPARATELY. The driver appends inside
    ``with ctx.stump_thread_lock, FileLock(stumped_path + ".lock")``. Examining
    inside :func:`append_case_from_folder` would hold a global thread lock AND a
    cross-process file lock across two multi-minute LLM calls, serializing the
    whole worker pool behind each stumped case. Measured with 8 workers and a
    0.5 s stand-in: 4.03 s total wall / 4.03 s worst lock wait inside the lock,
    versus 0.52 s / 0.01 s outside it — the pool ran strictly one at a time. At
    3,000 stumps x ~350 s that is ~292 hours of exclusive time.

    The caller runs this first and passes the result as
    ``append_case_from_folder(..., examined=res)``. The inline path there remains
    as a fallback, so the choke point stays unbypassable.
    """
    p = Path(case_json_path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    obj = data[0] if isinstance(data, list) and data else (data if isinstance(data, dict) else None)
    if not obj:
        return None
    # NEVER examine below the stump gate -- those cases are discarded anyway, so
    # examining them is pure wasted tokens.
    if int(obj.get("mut_stumped", obj.get("qwen_stumped", 0))) < min_stumped:
        return None
    try:
        from .case_examiner import ExaminerConfig, examine_case

        cfg = ExaminerConfig.from_env()
        if not cfg.enabled:
            return None
        return examine_case(p.parent, obj, cfg=cfg)
    except ImportError:
        return None  # examiner unavailable -> behave exactly as before


def append_case_from_folder(
    case_json_path: str | Path,
    unified_path: str | Path,
    *,
    min_stumped: int = 3,
    verdict_sink: dict[str, Any] | None = None,
    examined: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Append the per-folder ``<case_id>.json`` to the unified file IFF its
    ``mut_stumped >= min_stumped`` AND the post-stump case examiner passes it.
    Returns the append result, or ``None`` when the case does not qualify / the
    file is unreadable / the examiner rejected it.

    The examiner (:mod:`alibaba_physics.case_examiner`) is consulted here — after
    the stump gate, before the append — because this is the one choke point every
    path to the stumped JSON goes through, so the gate cannot be bypassed. It is a
    no-op unless ``examine.case_examiner.enabled`` is set in the driver config
    (surfaced as ``$ALIBABA_CASE_EXAMINER``).

    ``examined``, when given, is a result the caller already obtained via
    :func:`examine_candidate` OUTSIDE its locks — the hot path (see that
    function). Falling back to examining inline keeps this unbypassable for any
    other caller, at the cost of holding the caller's lock if it holds one.

    ``verdict_sink``, when given, is populated with the examiner result so the
    caller can log and count rejections — a rejected case returns ``None``, which
    is otherwise indistinguishable from "not stumped".
    """
    p = Path(case_json_path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    obj = data[0] if isinstance(data, list) and data else (data if isinstance(data, dict) else None)
    if not obj:
        return None
    if int(obj.get("mut_stumped", obj.get("qwen_stumped", 0))) < min_stumped:
        return None
    # A case NO frontier judge could solve is far more likely a BROKEN item than a hard one, and
    # until now that signal was computed and then thrown away: the engine wrote
    # "subject stumped but no frontier model solved it -- does not validate", set
    # `solvable_by = None`, and the case was appended anyway, because `solvable_by` was only ever
    # used for labelling. Measured on the chemistry twin (case_9, 2026-07-28): the subject, the judge
    # and the examiner all produced 9.0 against a stored -0.142857, the judge lane recorded
    # "does not validate", and it shipped as validated training data.
    #

    res = examined
    if res is None:
        try:
            from .case_examiner import ExaminerConfig, examine_case

            ex_cfg = ExaminerConfig.from_env()
            if ex_cfg.enabled:
                res = examine_case(p.parent, obj, cfg=ex_cfg, min_stumped=min_stumped)
        except ImportError:
            res = None  # examiner unavailable -> behave exactly as before
    if res is not None:
        if verdict_sink is not None:
            verdict_sink.update(res)
        if not res.get("append", True):
            return None

    # The examiner verdict belongs with the rest of the examine trail, not as a
    # sibling of the template's own fields -- so it rides in audits.examine, right
    # after `grading`. Gated on --add-audits like everything else there.
    attach_examination_audit(obj, res)

    obj = {k: v for k, v in obj.items() if k != "id"}
    return append_case_to_unified(
        unified_path, obj, case_id=str(obj.get("case_id", obj.get("prompt_id", p.stem)))
    )


def audit_question_type_mix(unified_path: str | Path) -> dict[str, Any]:
    """Set-level question-type proportions across the unified file (guidelines
    §3.2 a/b): MCQ must be < 40% and numerical+latex_formula > 60% of the set.

    Returns ``{n, counts, pct_mcq, pct_numerical_formula, mcq_under_40,
    numerical_over_60, issues}`` (``issues`` lists any breached proportion)."""
    from collections import Counter

    arr = _read_unified(Path(unified_path))
    counts = Counter(str(e.get("question_type", "")).strip().lower() for e in arr)
    n = sum(counts.values())
    n_mcq = counts.get("mcq", 0)
    n_non_mcq = counts.get("numerical", 0) + counts.get("latex_formula", 0)
    pct_mcq = 100.0 * n_mcq / n if n else 0.0
    pct_non_mcq = 100.0 * n_non_mcq / n if n else 0.0
    issues: list[str] = []
    if n and pct_mcq >= 40.0:
        issues.append(f"MCQ is {pct_mcq:.1f}% of {n} cases (must be < 40%).")
    if n and pct_non_mcq <= 60.0:
        issues.append(
            f"numerical+latex_formula is {pct_non_mcq:.1f}% of {n} cases (must be > 60%)."
        )
    return {
        "n": n,
        "counts": dict(counts),
        "pct_mcq": pct_mcq,
        "pct_numerical_formula": pct_non_mcq,
        "mcq_under_40": (pct_mcq < 40.0) if n else True,
        "numerical_over_60": (pct_non_mcq > 60.0) if n else True,
        "issues": issues,
    }


def bootstrap_unified(
    root: str | Path,
    unified_path: str | Path,
    *,
    min_stumped: int = 3,
    enable_llm: bool | None = None,
    refresh: bool | None = None,
) -> dict[str, Any]:
    """Populate ``stumped_v1.json`` from the existing ``case_*`` folders under
    ``root`` (natural-sorted). For each, ensure its per-folder ``<case_id>.json``
    exists (build it from ``results.json`` if missing) then append when stumped
    ``>= min_stumped``. Returns ``{n_scanned, n_appended, kept:[(id, case_id)], out}``.
    """
    root_p = Path(root)
    unified = Path(unified_path)
    case_dirs = sorted(
        (d for d in root_p.iterdir() if d.is_dir() and d.name.startswith("case")),
        key=lambda d: _natural_key(d.name),
    )
    n_scanned = 0
    kept: list[tuple[int, str]] = []
    for d in case_dirs:
        results = d / "results.json"
        if not results.exists():
            continue
        n_scanned += 1
        loaded = load_exam_from_results(results)
        if loaded is None:
            continue
        _inner_case_id, ideal_md, qexam = loaded
        # Identity is the FOLDER NAME (unique on disk), not the internal results
        # case_id — some source folders share an internal case_id (e.g. both
        # case_7_seeds_case_1_1 and case_7_seeds_case_2_1 carry "case_7_seeds_case_1_1"),
        # which would otherwise collapse two distinct cases on append. In the live
        # pipeline the split-dir name already equals the case_id, so this matches.
        case_id = d.name
        gt = _load_ground_truth(d)
        prompt_text = _read_optional(d / "prompt.md")
        write_template_file(
            [qexam], d, case_id=case_id, ideal_response_md=ideal_md,
            prompt_text=prompt_text, gt=gt, enable_llm=enable_llm, refresh=refresh,
        )
        res = append_case_from_folder(
            d / f"{case_id}.json", unified, min_stumped=min_stumped
        )
        if res is not None:
            kept.append((int(res["id"]), case_id))
    return {
        "n_scanned": n_scanned,
        "n_appended": len(kept),
        "kept": kept,
        "out": str(unified),
    }


def _read_optional(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return ""


def _load_ground_truth(case_dir: Path) -> dict[str, Any]:
    try:
        return json.loads((case_dir / "ground_truth.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


# --------------------------------------------------------------------------- #
# CLI — bootstrap over existing case folders
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="alibaba_physics.template_export",
        description="Build per-case labs template files and the unified "
                    "stumped_v1.json over existing case_* folders.",
    )
    p.add_argument("--root", required=True,
                   help="Dir containing case_* folders (e.g. alibaba_physics_examples).")
    p.add_argument("--out", required=True, help="Path to the unified stumped_v1.json.")
    p.add_argument("--min-stumped", type=int, default=3,
                   help="Qwen-stumped threshold to include a case (default 3).")
    p.add_argument("--llm-tags", action="store_true",
                   help="Enable LLM enrichment (needs OPENROUTER_API_KEY).")
    p.add_argument("--refresh-tags", action="store_true",
                   help="Recompute enrichment even if a cached <case_id>.json exists.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    summary = bootstrap_unified(
        args.root, args.out,
        min_stumped=args.min_stumped,
        enable_llm=args.llm_tags or None,
        refresh=args.refresh_tags or None,
    )
    print(f"Scanned {summary['n_scanned']} case folder(s); "
          f"appended {summary['n_appended']} to {summary['out']}")
    for the_id, cid in summary["kept"]:
        print(f"  - id={the_id}: {cid}")
    return 0


# Make the repo root importable for `python -m alibaba_physics.template_export`.
_PKG_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_PKG_DIR)
for _p in (_REPO_ROOT, _PKG_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)


if __name__ == "__main__":
    raise SystemExit(main())
