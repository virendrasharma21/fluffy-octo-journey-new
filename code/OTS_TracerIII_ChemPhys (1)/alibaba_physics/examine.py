"""Run the model-stumping examination for one authored Q&A item.

``examine_question(qa, client, trials=5, max_workers=...)`` returns a
:class:`QuestionExam`.

Procedure (training_guidelines.md §2):
  1. Run the ``qwen`` role ``trials`` times as INDEPENDENT calls (fresh
     system+user messages each, ``temperature > 0`` so sampling varies, NO
     "you were wrong" feedback). Extract + grade each trial vs the Q&A's frozen
     ground truth (the 1% rule).
  2. If Qwen is stumped in >= ceil(0.6*trials) trials, run the ``gemini`` role
     ``trials`` times; it must get >= 3 correct.
  3. If gemini gets < 3 correct, run the ``chatgpt`` role ``trials`` times.
  4. Overall ``success`` via :func:`grading.case_success`.

Trials run on a thread pool. The "only finalize after Qwen is stumped" gate is
exposed on the result as ``qwen_stumped_gate``.

NAMING -- read before touching ``role="qwen"``.
    The role key ``"qwen"`` is a WIRE IDENTIFIER, not the name of the model. The model
    under test comes from ``examine.subject_model`` (physics: ``xai/grok-4.3``), and once
    the post-stump case examiner is enabled an actual Qwen is typically THAT, not the
    subject. So any user-visible label must be DERIVED (``qwen_exam.slug`` /
    :func:`_subject_role`), never the literal string "Qwen" -- those notes land verbatim in
    ``report.md``.

    Do NOT rename the key itself. It is load-bearing in at least five places:
    ``cfg.roles["qwen"]``; ``RCGS_SUBJECT_POOL_ROLE`` defaults to it; ``openrouter.py``
    matches on it to route the subject key pool; ``report.py`` maps it to "examined model";
    and ``stumped_qwen`` / ``qwen_stumped_count`` / ``qwen_trials`` are CLIENT DATA-SPEC
    field names in ``results.json``. Renaming is a separate change with the tests
    re-baselined.
"""

from __future__ import annotations

import math
import os
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from .extract import extract_final_answer, extract_final_answer_llm, _json_obj
from .grading import case_success, find_value_in_text, is_correct, qwen_stumped_gate
from .units_convert import answer_unit_from_prose, convert_value
from .schema import AlibabaQA, ModelExam, QuestionExam, TrialResult

_EXAM_SYSTEM = (
    "You are a careful expert solving a single physics problem. "
    "Solve it and state your final answer clearly. "
    "End your response with a line of the form: Final Answer: $<value>$ (a single "
    "number or formula). Only that final answer is graded."
)


def _exam_user_prompt(qa: AlibabaQA) -> str:
    if qa.question_type == "mcq" and qa.options:
        opts = "\n".join(
            f"{chr(ord('A') + i)}. {opt}" for i, opt in enumerate(qa.options)
        )
        return (
            f"{qa.question}\n\nOptions:\n{opts}\n\n"
            "Choose the single correct option. End with 'Final Answer: <letter>'."
        )
    unit_hint = ""
    if qa.answer_unit:
        unit_hint = f" Give the answer in $\\mathrm{{{qa.answer_unit}}}$."
    return (
        f"{qa.question}\n\n"
        f"Provide your full reasoning and a single final answer.{unit_hint}\n"
        "End with a line: Final Answer: $<value>$."
    )


# LLM unit-equivalence rescue --------------------------------------------------
# The deterministic grader reconciles only units in its curated linear table
# (units_convert.UNIT_TABLE) and only when the unit string matches a key exactly.
# A physically-CORRECT answer expressed in an unrecognised unit/notation -- a
# compound unit (km h^-2 kg^-1), a non-canonical spelling (m s^-1 / m.s-1), a
# unit the table lacks, or an answer whose unit the extractor missed -- is then
# wrongly marked stumped. When (and ONLY when) the deterministic grade is
# STUMPED, an Opus judge converts the model's FINAL answer into the gold unit;
# we then re-check that converted value against the frozen GT with the SAME
# is_correct() rule. So the LLM only does the unit conversion the table could
# not, and the value still has to match the GT deterministically -- the judge
# can never hand-wave a genuinely different number into a pass. It can only flip
# stumped -> correct, never the reverse. No API key / any failure -> no rescue.
_UNIT_RESCUE_SYSTEM = (
    "You are a STRICT grading adjudicator for a physics exam. You receive a REFERENCE (gold) "
    "final answer and a student MODEL's final answer. Do ONE thing: express the MODEL's FINAL "
    "ANSWER as a number IN THE REFERENCE'S UNIT.\n"
    "This step exists to forgive ONLY unit or numeric-notation differences -- a different metric "
    "prefix (9 nm vs 9e-9 m), scientific vs decimal form (0.0091 vs 9.1e-3), an equivalent unit "
    "(6.725e7 erg vs 6.725 J; 1 eV vs 1.602e-19 J; 455.6 cm/s vs 4.556 m/s), or a different "
    "unit-symbol spelling (m/s vs m*s^-1 vs m.s-1). It must NOT forgive a genuinely different "
    "value: a different number, a power of ten NOT absorbed by a unit, a missing/extra factor, or "
    "the wrong physical quantity.\n"
    "CRUCIAL DIMENSION CHECK: the model answer and the reference must be the SAME physical quantity "
    "(same dimension). They are NEVER equivalent if their dimensions differ, even when the bare "
    "numbers coincide -- energy (J) is NOT power (W), force (N) is NOT energy (J), a wavenumber is "
    "NOT an energy, velocity is NOT acceleration. A 'unit-label difference' is allowed ONLY between "
    "units of the SAME dimension. If the model's quantity has a different dimension from the "
    "reference, set model_value_in_reference_unit = null and same_value = false.\n"
    "Judge the FINAL ANSWER ONLY -- ignore the solution method, the intermediate steps, and any "
    "incorrect working. Convert faithfully and honestly; NEVER adjust the model's number to make "
    "it match the reference.\n"
    'Return ONLY JSON: {"model_value_in_reference_unit": <number or null>, "same_value": '
    'true|false, "reason": "<one short sentence>"}. model_value_in_reference_unit = the model\'s '
    "final value converted into the reference unit (null if the model gave no single convertible "
    "quantity); same_value = true only if that converted value equals the reference value."
)


class JudgeUnavailableError(ValueError):
    """The configured LLM judge (final-answer extraction / unit-equivalence rescue) did not
    respond -- missing/invalid provider key, unroutable slug, or a provider error. Raised (as a
    ``ValueError``) so the WHOLE run HARD-STOPS instead of silently grading with the deterministic
    1% rule alone: the config asked for the LLM judge, so a dead judge is a process failure."""


def _unit_equivalence_rescue(
    qa: AlibabaQA, ext: Any, text: str, *, tol_pct: float, int_eps: float,
    integer_grading: bool = True,
) -> tuple[bool, str]:
    """Only invoked for an already-STUMPED trial. Returns ``(rescued, reason)``.

    Asks the LLM judge to convert the model's final answer into the gold unit, then
    DETERMINISTICALLY re-checks that converted value against the frozen GT with
    ``is_correct``. Rescues (True) only when the judge confirms a unit/notation-only
    match AND the converted value actually passes the GT tolerance. A judge that is DOWN
    (import/call failure, or a None/empty response) raises :class:`JudgeUnavailableError`
    to HARD-STOP the run -- never a silent deterministic-only degrade. A judge that RESPONDS
    but declines (unparseable JSON / no convertible value / value != GT) -> ``(False, "")``
    so the trial stays stumped (never a wrong rescue)."""
    if isinstance(qa.gt_value, bool) or qa.gt_kind == "bool":
        return (False, "")  # boolean answers have no unit/notation variants
    try:
        from .template_export import _call_opus, _llm_model
    except Exception as exc:  # noqa: BLE001
        raise JudgeUnavailableError(
            f"examine LLM judge unavailable (cannot import template_export._call_opus): {exc}"
        ) from exc
    gold = (getattr(qa, "final_answer", "") or "").strip() or f"{qa.gt_value} {qa.gt_unit}".strip()
    # The reference unit. This previously fell straight to the literal string "dimensionless" when
    # `gt_unit` was blank -- which does not merely lose information, it turns the prompt's own
    # CRUCIAL DIMENSION CHECK against the rescue: asked whether 4642 min^-1 equals a *dimensionless*
    # 77.3796, the judge is instructed to answer "different dimension -> same_value = false". It
    # obeyed, and 5/5 trials of a correct answer shipped as a stump (measured on the chemistry twin,
    # enzyme_turnover_number, 2026-07-28). `gt_unit` is blank whenever build_gt_json emits no
    # output_gt block, so this is not a rare path.
    #
    # The unit is in the IDEAL RESPONSE all along ("**Result:** 77.38 s^-1"), so read it from there,
    # and when nothing can be determined say UNKNOWN rather than asserting dimensionlessness -- an
    # unknown reference unit must RELAX the dimension check, not weaponise it.
    gold_unit = (qa.gt_unit or "").strip() or answer_unit_from_prose(
        getattr(qa, "solution_process", "") or "")
    unit_known = bool(gold_unit)
    if not unit_known:
        gold_unit = "UNKNOWN (not stated in the item)"
    model_final = (getattr(ext, "raw", "") or "").strip() or (text or "")[-300:].strip()
    if not model_final:
        return (False, "")
    sys_prompt = _UNIT_RESCUE_SYSTEM
    # The IDEAL RESPONSE goes in too. Parsed numbers alone cannot settle a unit question when the
    # reference unit is missing, and the worked solution is where the unit is actually written --
    # withholding it is what left this judge unable to see that 4642 min^-1 and 77.3796 s^-1 are one
    # value. Tail-limited so a long derivation cannot crowd out the instruction.
    ideal = (getattr(qa, "solution_process", "") or "").strip()
    ideal_block = ""
    if ideal:
        ideal_block = ("\nREFERENCE worked solution (read the unit its final answer is stated in; "
                       "ignore its method):\n"
                       f"{ideal[-1500:]}\n")
    user = (
        f"REFERENCE (gold) final answer: {gold}\n"
        f"REFERENCE value = {qa.gt_value} ; REFERENCE unit = {gold_unit}\n"
        + ideal_block
        + f"\nMODEL final answer (verbatim): {model_final}\n"
        f"MODEL parsed value = {getattr(ext, 'value', None)} ; "
        f"MODEL parsed unit = {getattr(ext, 'unit', None)!r}\n\n"
        + (f"Convert the MODEL answer into {gold_unit} and return the JSON now."
           if unit_known else
           "The reference unit was NOT recorded for this item. Determine it from the REFERENCE "
           "worked solution above, then convert the MODEL answer into that unit and return the JSON "
           "now. Because the unit is not recorded, do NOT apply the dimension check against a "
           "'dimensionless' reference -- judge the dimensions of the two ANSWERS as written.")
    )
    try:
        out = _call_opus(sys_prompt, user, max_tokens=700)
    except Exception as exc:  # noqa: BLE001
        raise JudgeUnavailableError(
            f"LLM judge (unit-rescue, model={_llm_model()!r}) call failed: "
            f"{type(exc).__name__}: {str(exc)[:200]}"
        ) from exc
    if not (out and str(out).strip()):
        # A working judge always returns SOMETHING; None/empty == the judge is DOWN (missing key,
        # unroutable slug, provider error). Hard-stop instead of silently keeping a deterministic-
        # only stump verdict -- the config asked for the LLM judge.
        raise JudgeUnavailableError(
            f"LLM judge (unit-rescue, model={_llm_model()!r}) returned no response; refusing to "
            f"fall back to deterministic-only grading."
        )
    obj = _json_obj(out)
    # The DETERMINISTIC is_correct (1% rule) below is the SOLE authority: take the judge's faithful
    # CONVERTED value regardless of its own (often over-strict, exact-match) `same_value` flag -- a
    # correctly-rounded answer (0.3888 vs a GT of 0.388825) is within tolerance and must pass, and a
    # genuinely different quantity yields a null/None value that fails the float()/is_correct gate.
    if not obj:
        return (False, "")  # judge RESPONDED but not parseable JSON -> a genuine decline, not 'down'
    mv = obj.get("model_value_in_reference_unit")
    try:
        mv = float(mv)
    except (TypeError, ValueError):
        return (False, "judge returned no verifiable converted value")
    if not math.isfinite(mv):
        return (False, "judge returned a non-finite value")
    # Verify the LLM's converted value against the frozen GT deterministically.
    if is_correct(mv, qa.gt_value, qa.gt_kind, tol_pct=tol_pct, int_eps=int_eps,
                  integer_grading=integer_grading):
        return (True, str(obj.get("reason") or "unit/notation-only match")[:300])
    return (False, "converted value does not match GT")


# Key/auth/quota error markers -- a subject or grading call that fails with one of these is a DEAD
# key (retrying won't help), so it must PROPAGATE to stop the run rather than be swallowed as a
# stumped trial (the false-stump bug). Kept LOCAL (mirrors tracer_process/.../_keyabort markers) so
# the engine stays decoupled from the pipeline. Transient 5xx / timeout / empty are NOT here -> they
# become an excluded ERROR trial (never a false stump) and the run continues.
_KEY_ERROR_MARKERS = (
    "Key limit exceeded", "Missing Authentication", "User not found",
    "credit balance is too low", "insufficient_quota", "exceeded your current quota",
    "authentication_error", "invalid x-api-key", "permission_error",
    "InvalidApiKey", "invalid_api_key", "Arrearage", "Throttling", "AccessDenied",
    "HTTP 401", "HTTP 403", "HTTP 429",
    "Incorrect API key",   # xAI signals a bad key as HTTP 400 "Incorrect API key provided" (not 401)
    # OpenRouter out of credit (HTTP 402, live 2026-07-29). Matters MORE here than in the pools: an
    # out-of-credit key that classified "other" left the trial to be recorded as an ordinary
    # failure -- i.e. exactly the false-stump path this list exists to prevent.
    "HTTP 402", "Insufficient credits", "Payment Required",
)


def _is_key_error(text: object) -> bool:
    """True if *text* looks like a dead / invalid / quota / hard-rate key error (retrying won't
    help). Such a failure must propagate to stop the run, never be recorded as a stumped trial."""
    if not text:
        return False
    t = str(text)
    return any(m in t for m in _KEY_ERROR_MARKERS)


def _subject_role() -> str:
    """The role name treated as the MODEL UNDER TEST.

    Read from the same env var the subject key pool uses
    (``RCGS_SUBJECT_POOL_ROLE``, default ``"qwen"``) so the blank-reply guard below
    and the pool can never disagree about which role is the subject.
    """
    return (os.environ.get("RCGS_SUBJECT_POOL_ROLE") or "qwen").strip() or "qwen"


def _grade_trial(
    qa: AlibabaQA,
    res: Any,
    trial_index: int,
    *,
    tol_pct: float,
    int_eps: float,
    integer_grading: bool = True,
    reasoning_effort: str = "",
) -> TrialResult:
    text = res.text or ""

    # BLANK REPLY IS NOT A WRONG ANSWER.
    # Without this guard an empty reply extracts to no value -> is_correct(None, ...) is
    # False -> stumped=True, i.e. "the model answered, and was wrong". Measured on
    # chemistry: 5 empty replies gave error_count=0, graded_count=5, stumped_count=5, which
    # passed enough_graded, passed the stump gate, and was APPENDED as a 5/5 stump.
    #
    # There is exactly ONE case where a blank is real evidence: the SUBJECT burned its whole
    # budget reasoning and never wrote a final answer (finish_reason == "length"). That is a
    # true stump and is kept. Every other blank -- subject blank for any other reason
    # (provider/config, e.g. an over-cap max_tokens), or ANY non-subject role blank -- is an
    # ERROR trial, which ModelExam.from_trials excludes; graded_count drops and the caller
    # drops the case below the enough-graded floor.
    #
    # For a judge this changes the RECORD, not the decision (correct_count is 0 either way),
    # but a blank judge is NO EVIDENCE, not evidence the question is unsolvable.
    if not text.strip():
        _finish = str(getattr(res, "finish_reason", "") or "")
        _role = str(getattr(res, "role", "") or "")
        if not (_role == _subject_role() and _finish == "length"):
            return TrialResult(
                trial_index=trial_index,
                role=_role,
                slug=str(getattr(res, "slug", "") or ""),
                reasoning_effort=reasoning_effort,
                raw_text="",
                correct=False,
                stumped=False,
                error=(f"blank response (finish_reason={_finish!r}) -- provider returned no "
                       f"content; not graded"),
                wall_ms=float(getattr(res, "wall_ms", 0.0) or 0.0),
            )
        # else: subject + length -> fall through and grade it as a real stump.
    # Final-answer extraction is done by claude-opus-4-8 (robust to LaTeX / units /
    # scientific notation / fractions); falls back to the deterministic parser only when
    # no key is set or the Opus call fails. Opus never mis-reads a unit exponent (m^{-1/2})
    # as the value -- the failure mode that scored a correct 2.551e-10 answer as -0.5.
    ext = extract_final_answer_llm(text, answer_unit=getattr(qa, "answer_unit", None))

    # Unit reconciliation: if the model stated its answer in a different (but
    # dimensionally-equivalent) unit than the GT (erg vs J, cm/s vs m/s, ...),
    # convert into the GT unit BEFORE grading so a physically-correct answer is not
    # failed on the scale mismatch alone. Unknown / cross-dimensional units yield
    # None -> grade the raw extracted value (no wrong "correction").
    # ADDITIVE, not destructive: correct if EITHER the value as written or its converted form passes.
    #
    # This used to replace the raw value with the conversion (`graded_value = conv`), which is only
    # safe while `gt_unit` is trustworthy. Now that an author-supplied unit can populate `gt_unit`
    # (author._qa_from_llm), a MIS-DECLARED unit would rescale a correct answer into a wrong one --
    # e.g. a solver answering `1120800 J/mol` against a GT of `1120800` mislabelled `kJ/mol` gets
    # divided by 1000 and fails. Trying both directions cannot manufacture a false pass: the raw
    # check is the old behaviour, and the converted check only fires on a real table conversion.
    graded_value = ext.value
    correct = is_correct(
        graded_value, qa.gt_value, qa.gt_kind, tol_pct=tol_pct, int_eps=int_eps,
        integer_grading=integer_grading,
    )
    if not correct and ext.value is not None and ext.unit and qa.gt_unit:
        conv = convert_value(ext.value, ext.unit, qa.gt_unit)
        if conv is not None and is_correct(
            conv, qa.gt_value, qa.gt_kind, tol_pct=tol_pct, int_eps=int_eps,
            integer_grading=integer_grading,
        ):
            graded_value = conv
            correct = True

    # LLM unit-equivalence rescue: the deterministic grader only reconciles units in its
    # curated table and only on an exact unit-string match, so a correct answer in an
    # unrecognised unit/notation is wrongly stumped. ONLY for an already-stumped trial, an
    # Opus judge converts the model's FINAL answer into the gold unit; we re-check it against
    # the GT with is_correct(). Confirmed unit/notation-only match (e.g. 9 nm == 9e-9 m) ->
    # correct. Never the reverse; no key / failure -> stays stumped.
    rescued = False
    rescue_reason = ""
    if not correct:
        rescued, rescue_reason = _unit_equivalence_rescue(
            qa, ext, text, tol_pct=tol_pct, int_eps=int_eps,
            integer_grading=integer_grading,
        )
        if rescued:
            correct = True

    # Hidden-waypoint grading (multi-output equations): best-effort scan of the raw
    # response for each implicit check's value. Non-gating — the stumped verdict
    # stays final-answer-only (training_guidelines §2); this is per-step signal.
    imp_results: list[dict[str, Any]] = []
    imp_passed = 0
    imp_total = 0
    for chk in qa.implicit_checks:
        if chk.kind == "bool":
            imp_results.append({
                "path": chk.path, "expected": chk.value, "unit": chk.unit,
                "kind": chk.kind, "passed": None,  # bool waypoints are not text-graded
            })
            continue
        imp_total += 1
        found = find_value_in_text(
            text, chk.value, chk.kind, tol_pct=tol_pct, int_eps=int_eps,
            integer_grading=integer_grading,
        )
        imp_passed += int(found)
        imp_results.append({
            "path": chk.path, "expected": chk.value, "unit": chk.unit,
            "kind": chk.kind, "passed": found,
        })

    return TrialResult(
        trial_index=trial_index,
        role=res.role,
        slug=res.slug,
        reasoning_effort=reasoning_effort,
        raw_text=text,
        extracted_value=ext.value,
        extracted_raw=ext.raw,
        extracted_unit=ext.unit,
        correct=correct,
        stumped=not correct,
        llm_unit_rescued=rescued,
        rescue_reason=rescue_reason,
        wall_ms=getattr(res, "wall_ms", 0.0),
        tokens_in=getattr(res, "tokens_in", 0),
        tokens_out=getattr(res, "tokens_out", 0),
        implicit_results=imp_results,
        implicit_passed=imp_passed,
        implicit_total=imp_total,
    )


def _run_role_trials(
    qa: AlibabaQA,
    client: Any,
    role: str,
    *,
    trials: int,
    max_workers: int,
    tol_pct: float,
    int_eps: float,
    integer_grading: bool = True,
    early_stop_after: int = 0,
    early_stop_max_stumps: int = 0,
) -> ModelExam:
    """Run ``trials`` INDEPENDENT calls for ``role`` and grade each.

    Early-stop (subject role only): when ``0 < early_stop_after < trials``, run the first
    ``early_stop_after`` trials as a PROBE wave; if the role was stumped in
    ``<= early_stop_max_stumps`` of them, ABANDON and return the partial exam WITHOUT launching the
    remaining trials (they are never started, so their API cost is saved -- an in-flight LLM call
    cannot be cancelled, so the only way to not pay for a trial is to not run it). Otherwise the
    remaining trials run and the full set is graded. Disabled (all trials at once) when
    ``early_stop_after`` is 0 / negative / >= trials."""
    system = _EXAM_SYSTEM
    user = _exam_user_prompt(qa)

    # Resolve the role's slug up front (for error rows that have no response).
    cfg = getattr(client, "cfg", None)
    role_slug = role
    role_effort = ""
    if cfg is not None and role in getattr(cfg, "roles", {}):
        role_slug = cfg.roles[role].slug
        role_effort = getattr(cfg.roles[role], "reasoning_effort", "") or ""

    def one(i: int) -> TrialResult:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        try:
            # Different seed per trial nudges independence for backends that
            # honour it; temperature>0 (from role config) drives sampling.
            res = client.complete(role, messages, seed=1000 + i)
            return _grade_trial(qa, res, i, tol_pct=tol_pct, int_eps=int_eps,
                                integer_grading=integer_grading,
                                reasoning_effort=role_effort)
        except JudgeUnavailableError:
            raise  # LLM judge is DOWN -> HARD-STOP the whole run (never silent deterministic-only)
        except Exception as exc:
            # A DEAD key (auth / quota / hard-rate) must PROPAGATE so the run stops -- the subject is
            # single-key, so a bad key cannot be routed around here, and swallowing it as a stumped
            # trial is the false-stump bug. A TRANSIENT failure (timeout / 5xx / empty) becomes an
            # excluded ERROR trial: NOT graded, NOT a stump (ModelExam.from_trials drops it), and the
            # case is dropped when too few trials complete.
            if _is_key_error(exc):
                raise
            return TrialResult(
                trial_index=i,
                role=role,
                slug=role_slug,
                reasoning_effort=role_effort,
                raw_text="",
                extracted_value=None,
                correct=False,
                stumped=False,          # a failed API call is NOT a stump (excluded from the gate)
                error=f"{type(exc).__name__}: {exc}",
            )

    def _run_indices(indices: list[int]) -> list[TrialResult]:
        """Run ``one(i)`` for each i in *indices* in parallel (seed = 1000 + i preserved)."""
        workers = max(1, min(max_workers, len(indices)))
        if workers == 1:
            return [one(i) for i in indices]
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(one, indices))

    use_early_stop = 0 < early_stop_after < trials
    if use_early_stop:
        # Probe wave: run only the first `early_stop_after` trials. If the role was stumped in
        # <= early_stop_max_stumps of them, ABANDON -- return the partial exam and never launch
        # the remaining trials (so they cost nothing).
        results = _run_indices(list(range(early_stop_after)))
        probe_stumped = sum(1 for t in results if t.stumped)
        if probe_stumped > early_stop_max_stumps:
            results = results + _run_indices(list(range(early_stop_after, trials)))
    else:
        results = _run_indices(list(range(trials)))

    results.sort(key=lambda t: t.trial_index)
    slug = results[0].slug if results else role
    return ModelExam.from_trials(role, slug, results)


def examine_question(
    qa: AlibabaQA,
    client: Any,
    *,
    trials: int = 5,
    max_workers: int = 5,
    tol_pct: float = 1.0,
    int_eps: float = 1e-6,
    integer_grading: bool = True,
    finalize_only_if_stumped: bool = True,
    judge_roles: tuple[str, ...] | list[str] = (),
    early_stop_after: int = 0,
    early_stop_max_stumps: int = 0,
) -> QuestionExam:
    """Examine one Q&A item against the SUBJECT model and (conditionally) the frontier models.

    (The subject's role key is ``"qwen"`` for historical reasons; the model itself comes
    from ``examine.subject_model``. See the module docstring's NAMING note.)

    Args:
        qa: The authored Q&A with frozen ground truth.
        client: An OpenRouter-style client.
        trials: Independent trials per model (default 5).
        max_workers: Thread-pool size for trial fan-out.
        tol_pct: Decimal percent-error tolerance (1% rule).
        int_eps: Integer closeness epsilon.
        integer_grading: When True (default), integer-kind GTs are graded STRICTLY
            (exact nearest integer); when False, integer GTs use the tol_pct
            percentage rule (no exact-integer requirement).
        finalize_only_if_stumped: If True, only run the frontier models when
            Qwen is stumped (the guideline ordering). Exposed for callers.
        judge_roles: RETIRED LANE, now OPT-IN and empty by default. Ordered frontier/judge role
            names that used to validate solvability;
            each is run in turn and the first to clear the bar short-circuits the
            rest. An empty sequence runs NO judges (a Qwen-only run that can never
            be "validated"). The default ``("gemini", "chatgpt")`` reproduces the
            original gemini-then-chatgpt ladder.
        early_stop_after / early_stop_max_stumps: Subject-only early abandonment.
            When ``0 < early_stop_after < trials``, the subject runs the first
            ``early_stop_after`` trials as a probe; if stumped in ``<=
            early_stop_max_stumps`` of them the case is ABANDONED (remaining trials
            never run) and the gate is evaluated on the trials actually run. Judges
            always run the full ``trials``. ``0`` (default) disables early-stop.

    Returns:
        A :class:`QuestionExam` with the qwen exam, any frontier exams, the
        stumped gate, who (if anyone) solved it, and overall success.
    """
    qwen_exam = _run_role_trials(
        qa, client, "qwen",
        trials=trials, max_workers=max_workers, tol_pct=tol_pct, int_eps=int_eps,
        integer_grading=integer_grading,
        early_stop_after=early_stop_after, early_stop_max_stumps=early_stop_max_stumps,
    )
    # Evaluate the gate on the SUCCESSFULLY-GRADED trials only: a failed subject/grading API call is
    # an ERROR trial (excluded by ModelExam.from_trials), never a stump. Early-stop may also have
    # abandoned the case after a non-stump probe (fewer trials run). Additionally require at least
    # the stump threshold of GRADED trials -- if API errors left too few to trust the verdict, DROP
    # the case (never append a stump judged on a handful of mostly-errored trials). An early-stop
    # abandonment (no errors) is unaffected: it is already not-stumped below the threshold.
    n_qwen = qwen_exam.graded_count
    min_graded = math.ceil(0.6 * trials)
    enough_graded = n_qwen >= min_graded
    gate = enough_graded and qwen_stumped_gate(qwen_exam.stumped_count, n_qwen)

    others: dict[str, ModelExam] = {}
    solvable_by: str | None = None

    if (gate or not finalize_only_if_stumped) and judge_roles:
        # Frontier validation: run each judge role IN ORDER; the first to clear
        # the bar (>= ceil(0.6*trials) correct) proves the question is solvable and
        # short-circuits the rest. The default ("gemini", "chatgpt") reproduces the
        # original gemini-then-chatgpt ladder exactly.
        pass_min = math.ceil(0.6 * trials)  # >= 3 of 5
        for role in judge_roles:
            ex = _run_role_trials(
                qa, client, role,
                trials=trials, max_workers=max_workers, tol_pct=tol_pct, int_eps=int_eps,
                integer_grading=integer_grading,
            )
            others[role] = ex
            if ex.correct_count >= pass_min:
                solvable_by = role
                break

    other_accs = {role: ex.accuracy_pct for role, ex in others.items()}
    # With the judge lane retired, `others` is empty and `case_success` -- which requires SOME
    # other model above 59% -- would label every question rejected and leave accepted.jsonl empty
    # forever. No judges means there is no cross-model criterion to apply, so the subject gate is
    # the whole of it.
    success = gate and (case_success(qwen_exam.accuracy_pct, other_accs) if others else True)

    note = ""
    stump_threshold = math.ceil(0.6 * max(1, n_qwen))
    early_prefix = (
        f"[early-stop: {n_qwen}/{trials} trials run] " if n_qwen < trials else ""
    )
    if not enough_graded and qwen_exam.error_count:
        note = (
            f"Inconclusive: only {n_qwen}/{trials} trials graded "
            f"({qwen_exam.error_count} API error(s)); need >= {min_graded} graded — case dropped."
        )
    # NAMING: these notes land VERBATIM in report.md, so they must name the model that
    # actually ran. The role key is "qwen" for historical reasons only -- the model under
    # test comes from examine.subject_model (physics: xai/grok-4.3), and the post-stump
    # case examiner is typically an actual Qwen. A literal "Qwen" here therefore names the
    # wrong model twice over. Derive the labels; never hardcode them.
    subject_label = qwen_exam.slug or _subject_role()
    judge_label = solvable_by
    if solvable_by is not None:
        _js = getattr(others.get(solvable_by), "slug", "") or ""
        judge_label = f"{solvable_by} ({_js})" if _js and _js != solvable_by else solvable_by

    if not gate:
        note = (
            f"{early_prefix}subject {subject_label} not stumped: "
            f"{qwen_exam.stumped_count}/{n_qwen} failures (need >= {stump_threshold})."
        )
    elif not judge_roles:
        note = (
            f"{early_prefix}subject {subject_label} stumped "
            f"({qwen_exam.stumped_count}/{n_qwen} failures); "
            f"no solvability judge lane (retired) — the subject stump gate is the only gate."
        )
    elif solvable_by is None:
        note = (f"subject {subject_label} stumped but no frontier model solved it (>=3/5) "
                f"— does not validate.")
    else:
        note = f"Validated: subject {subject_label} stumped and {judge_label} solved it."

    return QuestionExam(
        qa=qa,
        qwen=qwen_exam,
        others=others,
        qwen_stumped_gate=gate,
        solvable_by=solvable_by,
        success=success,
        examined=True,
        note=note,
    )
