"""Post-stump case examiner — the last gate before ``stumped.json``.

A case that the subject failed ``>= stump_min`` of ``trials`` is a *candidate*
stump, not yet a verified one: the subject may have been right and the authored
ideal response wrong, or the prompt may have been mangled by the generation
model until the problem no longer holds together. Roughly 60% of a hand-audited
sample of 20 stumped physics cases carried a defect of that kind, so shipping
the raw stump set means shipping the generator's mistakes as ground truth.

This module runs an independent model over each candidate **after** the stump
gate and **before** the append, in up to FOUR phases — each later one able only
to turn ``legitimate`` into ``not legitimate``, and each skipped once the case
is already rejected:

1. **Blind solve** — the prompt only. The examiner answers as a PhD-level
   physicist with no sight of the authored ideal response, so its answer cannot be
   anchored on the value it is about to audit.
2. **Critique** — the prompt, the authored ideal response, and its own phase-1
   answer. It compares the two final answers under the same tolerance the
   subject was graded on (``examine.tol_pct``), and on a mismatch is instructed
   to suspect *itself* first. Only when it is confident the ideal response or
   the prompt is at fault does it return ``not legitimate case``.
3. **Convergence** (``_sys_converge``) — did its phase-1 answer land on the SAME
   value as the examined model while the ideal response admits a defect? Two
   independent models agreeing against the stored answer, plus the author's own
   written admission, is not a hard question — it is a broken one.
4. **Stump re-grade** (``_sys_regrade``) — were the failed trials only a unit/scale
   difference, or a sign the question never required? Rescue those and recount
   against ``stump_min``; if the case no longer clears the bar it was never a stump.

The examiner writes a markdown report into the case directory whose final line
is a machine-readable verdict::

    result: legitimate case
    result: not legitimate case

``examine_case`` returns that verdict; the caller appends only on
``legitimate``. Nothing about the model is hardcoded — every knob is read from
the environment, which the driver populates from
``config_pipeline_physics_general.json`` (``examine.case_examiner``).

Failure policy: each call is retried ``attempts`` times with backoff. If the
examiner still cannot be reached, or its reply carries no parseable verdict, the
case is **kept** and flagged ``unexamined`` — a dead key or a gateway wobble
must never silently shrink the corpus. Key/auth errors propagate so the
driver's existing key-abort contract can stop the run.
"""
from __future__ import annotations

import json
import math
import os
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .units_convert import answer_unit_from_prose, convert_value

REPORT_DEFAULT = "stumped_generated_case_examined.md"

# Verdict line the examiner must end its report with. Tolerant of surrounding
# markdown emphasis/backticks and of trailing punctuation, because the model
# writes prose around it; anchored to a line so it cannot match mid-sentence.
_RESULT_RE = re.compile(
    r"^[\s>*_`#-]*result\s*[:=]\s*[\s*_`\"']*(not\s+legitimate\s+case|legitimate\s+case)"
    r"[\s*_`\"'.]*$",
    re.IGNORECASE | re.MULTILINE,
)

LEGIT = "legitimate case"
NOT_LEGIT = "not legitimate case"
UNEXAMINED = "unexamined"


# --------------------------------------------------------------------------- #
# Config (driver -> env -> here; nothing model-specific is hardcoded)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ExaminerConfig:
    enabled: bool
    model: str
    max_tokens: int
    attempts: int
    tol_pct: float
    report_name: str
    providers: tuple[dict[str, str], ...] = ()

    @classmethod
    def from_env(cls) -> "ExaminerConfig":
        def _f(name: str, default: str) -> str:
            return (os.environ.get(name) or default).strip()

        return cls(
            enabled=_f("ALIBABA_CASE_EXAMINER", "0") not in ("", "0", "false", "False"),
            model=_f("ALIBABA_CASE_EXAMINER_MODEL", ""),
            max_tokens=int(_f("ALIBABA_CASE_EXAMINER_MAX_TOKENS", "65536") or 65536),
            attempts=max(1, int(_f("ALIBABA_CASE_EXAMINER_ATTEMPTS", "3") or 3)),
            tol_pct=float(_f("ALIBABA_CASE_EXAMINER_TOL_PCT", "1.0") or 1.0),
            report_name=_f("ALIBABA_CASE_EXAMINER_REPORT", REPORT_DEFAULT),
            providers=_parse_pool(os.environ.get("ALIBABA_CASE_EXAMINER_POOL")),
        )


# --------------------------------------------------------------------------- #
# Examiner KEY POOL — the analogue of generation.providers / examine.subject_providers
# --------------------------------------------------------------------------- #
# Rotate examiner calls across several keys, so one dead key degrades throughput
# instead of stopping the run. A key that returns an auth/quota/hard-rate error is
# dropped from rotation and the SAME call retries on the next live key; when the
# pool is exhausted the key error propagates so the driver's key-abort trips and
# the run STOPS (never a silent "everything unexamined" degrade).
#
# State is per-process and that is correct here: unlike generation (which runs in a
# subprocess per stack and therefore needs a shared dead-key file), the examiner runs
# IN-PROCESS inside append_case_from_folder, so all workers share this module.
_POOL_LOCK = threading.Lock()
_POOL_DEAD: set[str] = set()
_POOL_RR = [0]


def _parse_pool(raw: str | None) -> tuple[dict[str, str], ...]:
    """Parse ``ALIBABA_CASE_EXAMINER_POOL`` (JSON list of ``{model, key_env}``)."""
    if not (raw or "").strip():
        return ()
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError):
        return ()
    out: list[dict[str, str]] = []
    for e in parsed if isinstance(parsed, list) else []:
        if isinstance(e, dict) and str(e.get("key_env") or "").strip():
            out.append({"model": str(e.get("model") or "").strip(),
                        "key_env": str(e["key_env"]).strip()})
    return tuple(out)


def _pool_live(pool: tuple[dict[str, str], ...]) -> list[int]:
    """Indices whose key_env is present in the env and not marked dead.
    Caller must hold ``_POOL_LOCK``."""
    return [i for i, e in enumerate(pool)
            if e["key_env"] not in _POOL_DEAD and os.environ.get(e["key_env"])]


def pool_status(pool: tuple[dict[str, str], ...]) -> str:
    with _POOL_LOCK:
        return f"{len(_pool_live(pool))}/{len(pool)} live (dead: {sorted(_POOL_DEAD) or 'none'})"


# --------------------------------------------------------------------------- #
# Prompts
# --------------------------------------------------------------------------- #
SYS_SOLVE = (
    "You are a PhD-level physicist. Solve the problem below completely and independently, "
    "from established physics and first principles.\n\n"
    "Work carefully:\n"
    "- Identify which of the supplied values are the ones the question actually asks you to use. "
    "Some problems deliberately include superseded, mislabelled, or irrelevant data.\n"
    "- COMPUTE WITH THE VALUES AS SUPPLIED. If a magnitude or unit looks physically implausible "
    "for the quantity named, note that in ONE line and then use the supplied value anyway, exactly "
    "as given. Do NOT substitute a 'more realistic' number, a literature value, or a reference "
    "constant in its place, and do not refuse the arithmetic. Judging whether the data are "
    "physically realistic is not your task; reproducing the calculation the question defines is.\n"
    "- Apply the model the question names, not a superficially similar one.\n"
    "- Work in the REGIME, REFERENCE FRAME, COORDINATE SYSTEM and SIGN/METRIC CONVENTION the "
    "question specifies, even where another choice would be more natural. If the question pins a "
    "convention, adopt it; if it genuinely pins none and the answer's sign or form depends on that "
    "choice, state the convention you adopted in ONE line.\n"
    "- Keep the unit system the question uses (SI vs Gaussian vs natural units) and carry every "
    "factor it implies — c, hbar, 4*pi*epsilon_0 — rather than silently setting them to 1.\n\n"
    "End your reply with the final answer on its own last line, in exactly this form:\n"
    "FINAL: <value with unit if any>\n\n"
    "If the problem cannot be answered as posed, still end with a FINAL: line reading "
    "FINAL: unanswerable, and say why immediately above it."
)


def _sys_converge(tol_pct: float) -> str:
    """PHASE 3 — the convergence audit. A SEPARATE call, deliberately.

    Phases 1 and 2 are unchanged: phase 1 solves blind, phase 2 audits the item against the
    STORED FINAL ANSWER with physical possibility explicitly out of scope. This third phase asks
    one narrow question phase 2 cannot be trusted with:

        did the examiner's own phase-1 answer land on the SAME value as the examined model,
        while the authored ideal response admits something about the item is broken?

    Three reasons it is its own call and not another step inside ``_sys_audit``:

    * Phase 2 is built around "suspect ITSELF first" and "the burden of proof is on rejection --
      when unsure, answer legitimate case". Those are right for the judgement phase 2 makes, and
      they are exactly what let a MEASURED 6400% mismatch through: on case_9 the examiner computed
      9.000 itself, compared it against a stored -0.142857, and returned
      ``verdict: legitimate case`` with ``finding: none``. A mandatory-reject rule placed in that
      prompt inherits that pressure.
    * Phase 2's comparison target is the STORED answer. This phase's target is a different pair --
      the examined model vs the examiner's phase-1 answer -- and one prompt holding two comparison
      targets answers neither cleanly.
    * A single-purpose prompt that sees only four things is far likelier to fire.

    The convergence of two INDEPENDENT models on a value the stored answer disagrees with is not a
    matter of opinion, so this phase is carved out of self-doubt entirely.
    """
    return (
        "You are performing the FINAL check on one item of RLVR physics training data. A frontier "
        "model (the EXAMINED MODEL) already failed this item, and an earlier audit phase has already "
        "judged it against the stored answer. You are not repeating that audit.\n\n"
        "You are asked ONE question, and you must answer it mechanically.\n\n"
        "You will be shown: the QUESTION; the AUTHORED IDEAL RESPONSE; the EXAMINED MODEL'S "
        "ANSWER(S) (the values it was graded wrong for); and YOUR OWN PHASE-1 ANSWER, which you "
        "produced from the question alone before seeing any of the rest.\n\n"
        "## Test (i) — CONVERGENCE\n"
        "Does your phase-1 answer agree with the examined model's answer, to within "
        f"{tol_pct:g}%?\n"
        "- Compare the NUMBERS, not the wording. Ignore differences of formatting, significant "
        "figures, or notation (0.3888 and 38.88% are the same value; 9 nm and 9e-9 m are the same "
        "value).\n"
        "- If the examined model's answer could not be extracted at all, test (i) is NOT satisfied. "
        "An unreadable reply is a different defect and must not be counted as agreement.\n"
        "- If you and it agree only up to a SIGN or a stated convention, treat that as agreement for "
        "this test and say so.\n\n"
        "## Test (ii) — AN AUTHORED ADMISSION\n"
        "Does the IDEAL RESPONSE (or the question itself) state that something about this item is "
        "problematic? Any of these counts, wherever it appears, however briefly it is hedged:\n"
        "- a value, input or result is outside its physically meaningful range, unphysical, "
        "chemically impossible, or 'not realistic';\n"
        "- a quantity is negative that cannot be negative, or a fraction exceeds 1;\n"
        "- the data are internally inconsistent, over-determined, or contradictory;\n"
        "- the chemistry, the dynamics, a mechanism, a convention or the setup 'does not hold', "
        "'breaks down', or applies outside its regime;\n"
        "- a phrase of the shape 'under the standard definition the result would be ...', "
        "'follows from the given parameters but ...', or 'implying an error in the reported "
        "values'.\n"
        "A sentence that merely INSTRUCTS the solver to check a range is not an admission. The "
        "admission is the author saying THIS item's own values are wrong.\n\n"
        "## Decision — this is not a judgement call\n"
        "If (i) AND (ii) are both true, the item is DEFECTIVE and you MUST answer "
        f"`result: {NOT_LEGIT}`. Two independent models reached the same value while the author "
        "recorded that the item's own data are broken; that is not a hard question, it is a bad "
        "one. You may NOT resolve this as legitimate, you may NOT report 'no finding', and you may "
        "NOT defer to the earlier audit phase.\n"
        "DO NOT apply 'suspect yourself first' here. It governs the earlier phase and does not "
        "govern this one: both tests are objective, and neither can be your own error.\n"
        "If either test fails, answer "
        f"`result: {LEGIT}` — this phase has found nothing, which leaves the earlier phase's "
        "judgement standing.\n\n"
        "## Output format\n"
        "Answer in at most 12 lines:\n"
        "  `(i) convergence:` yes / no — your value vs the examined model's, and the percent "
        "difference.\n"
        "  `(ii) admission:`  yes / no — if yes, QUOTE the sentence verbatim.\n"
        "  `reason:` one sentence.\n"
        f"  and END with exactly one line: `result: {LEGIT}` or `result: {NOT_LEGIT}`."
    )


def _sys_regrade(tol_pct: float, stump_min: int, n_trials: int) -> str:
    """PHASE 4 — the STUMP RE-GRADE. Was the subject actually wrong, or only differently expressed?

    Phase 3 asks whether the ITEM is defective. Phase 4 asks a different question: whether the
    *stumping decision itself* was earned. A trial is graded by extracting a number and comparing
    it to the stored answer, so a subject that was RIGHT can still be scored wrong two ways:

    * **unit / scale** — 38.88 % vs 0.3888, 9 nm vs 9e-9 m, kJ vs J. ``examine._grade_trial``
      already tries to rescue this (``convert_value`` plus an LLM ``_unit_equivalence_rescue``),
      but that path leans on ``qa.gt_unit``, which is empty on every chemistry case today because
      ``build_gt_json`` emits no ``output_gt`` block. So the primary rescue is frequently inert and
      this is its backstop, not a duplicate of it.
    * **sign only** — |value| matches but the sign is flipped. RCGS §8.3a and audit C14(d) require
      the AUTHOR to keep such a case fair (grade the magnitude + physical character, or pin the
      convention in prompt_md). Nothing checks it at GRADING time, so when the author breaks that
      rule the grader still marks the sign-flipped answer wrong and a false stump ships.

    The threshold arithmetic is deliberately NOT delegated to the model: it returns a per-trial
    judgement and the caller counts the survivors against ``stump_min``.
    """
    return (
        "You are re-grading the trials of one RLVR chemistry item. A frontier model (the EXAMINED "
        "MODEL) was scored WRONG on the trials below, and that score is what made this item a "
        f"candidate stump ({stump_min} or more failures out of {n_trials}).\n\n"
        "Your ONLY question, per trial: was that trial genuinely wrong about the chemistry, or was "
        "it RIGHT and merely expressed differently? Exactly two grounds count as 'expressed "
        "differently'. Nothing else does.\n\n"
        "## Ground A — SAME VALUE, DIFFERENT UNIT OR SCALE\n"
        f"The trial's value and the stored answer are the same physical quantity within {tol_pct:g}% "
        "once the unit or notation is reconciled. Examples that ARE the same value: 38.88% and "
        "0.3888; 9 nm and 9e-9 m; 1.5 kJ/mol and 1500 J/mol; 0.025 M and 25 mM; 1.2e-3 and "
        "0.0012. A power-of-ten or percent factor is the signature.\n"
        "NOT ground A: a value that is off by a factor no unit conversion explains (2x, 3x, 60x, "
        "an arbitrary ratio), or a different quantity that happens to be numerically close.\n\n"
        "## Ground B — SIGN ONLY, AND THE QUESTION NEVER REQUIRED THE DIRECTION\n"
        "The magnitudes agree and only the sign differs. In physics the sign of "
        "E_cell, and of heat q or work w is fixed by an ARBITRARY CONVENTION (system vs "
        "surroundings, IUPAC reduction-vs-oxidation, system-does-work-positive), not by the "
        "chemistry. So a sign flip is a real failure ONLY IF the question actually demanded that "
        "direction. Read the QUESTION and decide:\n"
        "- Does it PIN the convention ('adopt the system-does-work-positive convention', 'report "
        "E_cell with the IUPAC reduction-potential sign')?\n"
        "- Does it explicitly ask for a SIGNED value, or state that the sign/direction is part of "
        "the answer?\n"
        "- Does it ask for the MAGNITUDE (in which case the sign was never being graded)?\n"
        "If the question pins the convention or explicitly demands the sign, a flipped sign is a "
        "REAL FAILURE. If the question does neither — a signed stored answer with no pinned "
        "convention — then BOTH signs are correct physics, the item was under-determined, and "
        "the trial must be rescued.\n\n"
        "## What is NOT a rescue\n"
        "Rounding or precision differences are already inside the tolerance and are not your "
        "concern. Do not rescue a trial because its reasoning looked competent, because it was "
        "'close', or because you sympathise with it. Only ground A or ground B.\n\n"
        "## Output format — one line per trial, then the tally\n"
        "  `trial <index>: rescued (A: <unit reconciled>)`   or\n"
        "  `trial <index>: rescued (B: <why the direction was never required>)`   or\n"
        "  `trial <index>: real failure — <one clause>`\n"
        "and END with exactly one line:\n"
        "  `rescued: <count>`\n"
        "Do not write a `result:` line — the stumping arithmetic is not yours to do."
    )


def _sys_audit(tol_pct: float) -> str:
    return (
        "You are auditing one item of RLVR physics training data before it is accepted into a "
        "benchmark. You will be shown a question, the authored 'ideal response' that the benchmark "
        "treats as ground truth, and the answer YOU produced for the same question earlier, before "
        "you had seen the ideal response.\n\n"
        "A frontier model already failed this item. That is why it is a candidate. Your job is to "
        "decide whether it failed because the item is sound and hard, or because the item is "
        "defective.\n\n"
        "## Step 0 — GRADABILITY: is the STORED FINAL ANSWER the answer this question asks for?\n"
        "Do this FIRST, before any numerical comparison, and do it even if every answer agrees.\n\n"
        "The STORED FINAL ANSWER is not decoration: it is the ONLY thing the failing model was "
        "graded against. The grader extracts a NUMBER from the model's reply and compares it to that "
        "stored value; a reply it cannot read a number out of is scored WRONG automatically. So an "
        "item is unpassable — no matter how good the physics — whenever the answer the question "
        "DEMANDS could not equal the stored value even when produced perfectly.\n\n"
        "Check the three-way agreement of QUESTION <-> STORED FINAL ANSWER <-> IDEAL RESPONSE:\n"
        "1. Read the question's answer directive and state what form it requires: a number (with "
        "which unit, to how many figures), or a word / label / name / formula.\n"
        "2. Read the STORED FINAL ANSWER and state its form: a number, or a string.\n"
        "3. Confirm they are the SAME KIND OF THING, and that the ideal response's own concluding "
        "value is that same stored value in that same unit and scale.\n\n"
        "Reject the item — 'not legitimate case' — on any of these, and say so under '### "
        "Gradability':\n"
        "- TYPE MISMATCH: the question requires a non-numeric answer while the stored value is a "
        "number, or the reverse. The clearest case: the question says \"report your answer as either "
        "'meso' or 'not meso'\" (or 'Yes'/'No', 'True'/'False', a compound name, a formula, a single "
        "word) while the stored answer is a bare number such as 0 or 1. A model answering 'not meso' "
        "is answering CORRECTLY and is still graded wrong, because 'not meso' is not 0. This is "
        "fatal. It is fatal EVEN IF the truth value is right, EVEN IF your own answer agrees, and "
        "EVEN IF the physics and the ideal response are flawless. An encoding stated in the "
        "question itself ('report as a single integer: 1 if it is meso, 0 if it is not') repairs it; "
        "a legend describing an INPUT column ('Internal Symmetry (1=Yes, 0=No)') does NOT — that "
        "tells the model how to read the data, not how to report its answer.\n"
        "- WRONG TARGET: the stored value is not the quantity asked for — it answers a different "
        "step, an intermediate, or one of several quantities the question requests without saying "
        "which is the answer.\n"
        "- UNIT / SCALE MISMATCH: the stored value is in a different unit or off by a power of ten "
        "from what the question's directive requires.\n"
        "- IDEAL/STORED DISAGREEMENT: the ideal response concludes a different value than the stored "
        "answer. The stored value is what is graded, so this makes the item incorrect regardless of "
        "which of the two is physically right.\n\n"
        "None of these is your own error, so the 'suspect yourself first' rule in Step 2 does NOT "
        "apply to them — do not talk yourself out of a type mismatch. If Step 0 fails, the verdict "
        "is 'not legitimate case' and you may stop; the remaining steps cannot rescue it.\n\n"
        "## Step 1 — compare the final answers\n"
        f"Compare your earlier final answer with the ideal response's final answer under a "
        f"{tol_pct:g}% relative tolerance — the same rule the failing model was graded on. State both "
        "values and the percent difference explicitly.\n\n"
        "If they agree within tolerance, the ground truth is corroborated. Provided Step 0 passed, "
        "and unless the *question text itself* is defective (see Step 3), the verdict is 'legitimate "
        "case'. Agreement here never overrides a Step 0 failure: two right answers to a question "
        "whose stored value cannot be produced from its own answer directive still make an "
        "ungradable item.\n\n"
        "## Step 2 — if they disagree, suspect YOURSELF first\n"
        "A disagreement is more often your error than the author's. Do not defend your answer. Work "
        "through the ideal response's steps in order and ask, at each one, whether it is right and "
        "you are wrong. Specifically check whether you:\n"
        "- used a value the question told you not to use (a superseded measurement, a value from "
        "the wrong solvent/temperature/batch, an 'alternative' table);\n"
        "- were misled by a distractor or authority statement planted in the prompt, or conversely "
        "ignored an explicit instruction the prompt did give;\n"
        "- applied a related-but-different model, formula, or convention than the one named;\n"
        "- mis-set a unit, prefix, or power of ten;\n"
        "- silently 'repaired' an input you judged implausible when the question intended it as "
        "given.\n\n"
        "If any of these explains the gap, YOU were wrong: the item is legitimate.\n\n"
        "## Step 2b — the KNOWN DEFECT CHECKLIST (run every item, always)\n"
        "These are the defect classes measured on a 5,283-case run of this pipeline, where 2,519 "
        "cases (48%) had to be discarded. The generation-side auditor is the SAME model that wrote "
        "the case, so it passed 5,283 of 5,283 — you are the first independent reader, and for most "
        "of these you are the ONLY gate. Work the list explicitly; do not assume a defect is absent "
        "because the physics looks sound.\n\n"
        "**D1 — Rounding in DECIMAL PLACES instead of significant figures.** Search the question "
        "for 'decimal places', 'd.p.', 'decimals', 'nearest hundredth/thousandth/tenth'. N decimal "
        "places bounds only ABSOLUTE error, so on a small-magnitude answer a solver that OBEYS the "
        "instruction is graded wrong: a stored answer of -3.696e-4 asked 'to four decimal places' "
        "becomes -0.0004, an 8.2% error against a 1% band. REJECT only when the rounding the "
        "question demands, applied to the stored answer, actually moves it OUTSIDE 1% (a GT of 82.3 "
        "asked to 1 d.p. is harmless — note it and move on). A stored answer that rounds to ZERO "
        "under the demanded precision is always fatal.\n"
        "**D2 — Stored answer's PRECISION differs from what the question demands.** If the question "
        "says four significant figures and the stored answer carries six, that is a FORMATTING "
        "difference, not a defect: 5.75717e-39 vs 5.757e-39 is 0.0006% apart, far inside the "
        "tolerance. NOTE IT IN ONE LINE AND KEEP THE CASE. Do not reject on it — ~507 sound cases "
        "were destroyed this way on the measured run.\n"
        "**D3 — A CATEGORICAL answer demanded while the stored answer is a NUMBER.** Covered by "
        "Step 0 above; it is fatal. Re-check here if Step 0 was inconclusive.\n"
        "**D4 — The question asks for a value the ground truth does not contain.** Count the "
        "quantities the question demands as ANSWERS. There is exactly ONE stored final answer, so "
        "if two or more distinct numbers are requested — 'state the measured value AND compute the "
        "theoretical value', 'report both the weight fraction and the PDI', 'express your answer in "
        "both kJ/mol and eV' — at least one has nothing to grade it against, and the grader takes "
        "whichever number the reply happens to end with. That is not a fair test: REJECT. A "
        "commentary or comparison clause asks for no number and is fine.\n"
        "**D5 — A figure, diagram, plot or structure is referenced but not supplied.** 'the "
        "structure shown below', 'from the plot in Figure 1', a markdown image link. If the datum "
        "it carries is needed and appears nowhere in the text, the question is unanswerable: "
        "REJECT.\n"
        "**D6 — UNIT PARITY: the unit the question ASKS FOR is not the unit the answer IS IN.** The "
        "stored answer is never reconverted before grading, so this grades a correct solver wrong "
        "by exactly the scale factor. Compare the unit demanded by the answer directive against the "
        "unit of the ideal response's FINAL value and of the stored answer. An SI-prefix difference "
        "is the usual defect and is fatal: µmol vs mol, µM vs mol/m^3, kJ/mol vs J/mol, nm vs m — "
        "each 1000x or worse. Measured example: the question asked for µmol L^-1 s^-1 while the "
        "stored answer was 1.42491e-4, the value in mol L^-1 s^-1. REJECT.\n"
        "**D7 — A relation the QUESTION STATES does not reproduce the stored answer.** If the "
        "question asserts a formula, a definition ('for a Dixon plot, K_i = slope / y-intercept') "
        "or a sign convention ('V = V_outer - V_inner'), substitute the question's own data into "
        "THAT relation as literally written. It must land on the stored answer. If the ideal "
        "response silently uses a different relation — even a more physically correct one — the "
        "item is contradictory: it tells the solver to do one thing and rewards another. REJECT. "
        "This was the largest single defect family. Note: the mere PRESENCE of a formula is NOT a "
        "defect (it occurs in half of all sound cases) — only a formula that disagrees with the "
        "stored answer.\n"
        "**D8 — A load-bearing convention the answer depends on is stated NOWHERE.** A degeneracy "
        "or statistical weight (g_gauche = 2 for a gauche conformer), a symmetry number, the "
        "electrons transferred n, a standard state, gamma = Cp/Cv. If the stored answer can only be "
        "reproduced by assuming a value the question never gives, a solver using the textbook "
        "convention gets a different number through no fault of its own: REJECT.\n\n"
        "A defect from this list is objective and is NOT traceable to your own reasoning, so the "
        "'suspect yourself first' rule does not apply to it — report it without hedging. Record "
        "each one you find under '### Defect' with its D-number.\n\n"
        "PHYSICS NOTES ON THE CHECKLIST (apply these readings, not the chemistry ones):\n"
        "- D3 answer-type: the physics GT is a scalar or a bool (gt_value: float | bool); non-scalar components are hidden waypoints, not the graded answer. Judge TYPE MISMATCH, not 'categorical vs numeric'.\n"
        "- D4 asks-for-a-value-the-GT-lacks: the ceiling is the number of gradable deliverables, NOT one. Physics is compound-sequential by design, so a case revealing N questions against N deliverables is correct; under-revealing is correct too (interior waypoints stay hidden).\n"
        "- D5 figures: physics figures are pysketcher and gated to 12 domains.\n"
        "- D6 units: a non-SI presentation under units_mix is DELIBERATE and is not a defect.\n"
        "- D7 stated relation: where the relation is a sign / metric-signature convention, the convention-invariant reading governs -- flag only if the pinned convention fails to reproduce the frozen GT.\n"
        "- D8 unstated convention: physics-rich -- metric signature, degeneracy, reference frame, coordinate system, inward-vs-outward normal.\n"
        "\n"
        "## Step 3 — only then, consider that the item is at fault\n"
        "Conclude the item is defective only if you can point to the specific defect. Legitimate "
        "grounds include:\n"
        "- the ideal response applies the wrong model, formula, or convention for the system named;\n"
        "- its arithmetic does not reproduce its own stated result;\n"
        "- its stored final answer does not match what the question asks for — a TYPE mismatch "
        "(a word demanded, a number stored, or the reverse), wrong unit or a 1000x scale slip, wrong "
        "number of parts answered, or a rounding instruction that its own value contradicts "
        "(this is Step 0; it is repeated here because it is a defect of the item, not of you);\n"
        "- the question's data are internally inconsistent — one statement in the prompt CONTRADICTS "
        "another statement in the same prompt (a stated quantity contradicts the structure, "
        "sequence, formula, or composition given elsewhere in it). This is a contradiction between "
        "two things the prompt itself says, NOT a judgment about whether a value is realistic;\n"
        "- the question is unanswerable from what it supplies (it depends on a figure, table, or "
        "value that is referenced but never given);\n"
        "- inserted narrative or 'stressor' text has broken the problem's dynamics — removed a "
        "quantity the question needs, contradicted another part of the prompt, or left the intended "
        "answer underdetermined.\n\n"
        "## NOT grounds for rejection — do not reject on any of these\n"
        "Physical and physical PLAUSIBILITY is explicitly OUT OF SCOPE for you. Separate automated "
        "checks own it: the equations are validated against the corpus, and dedicated audit and "
        "ground-truth gates screen magnitudes, units, and regimes. Judging realism is the harder "
        "problem and it is not your job. So you must NOT answer 'not legitimate case' because:\n"
        "- an input or the answer is physically or physically IMPLAUSIBLE, unrealistic, "
        "'impossible', or off by orders of magnitude for the quantity named;\n"
        "- a value disagrees with the literature, a textbook, a reference constant, or a "
        "measurement you recall;\n"
        "- the regime is unusual or extrapolated far outside where the named model normally "
        "applies (an extreme temperature, pressure, wavelength, concentration, or ring size);\n"
        "- a stated quantity is not achievable in a real laboratory, or the substance / conditions "
        "are contrived;\n"
        "- the precision demanded exceeds that of the inputs;\n"
        "- **a PRECISION or FORMATTING difference that is INSIDE the grading tolerance** — the "
        "stored answer carrying six significant figures where the question asked for four "
        "(5.75717e-39 vs 5.757e-39 is 0.0006% apart, ~1600x inside the 1% band), a trailing zero, "
        "scientific vs decimal notation, or LaTeX styling. This is D2: note it in ONE line and KEEP "
        "the case. It is the single most common way sound items are destroyed — ~507 of them on the "
        "measured run — and it never changes what a correct solver would be graded.\n"
        "You MAY and SHOULD note any of these in one line in the report — flagging them is useful. "
        "But on its own, none of them makes the item defective, and none of them may change the "
        "verdict. An implausible-but-clearly-specified number is DATA: the correct behaviour is to "
        "compute with it as given. If your only objection is plausibility, the verdict is "
        "'legitimate case'.\n\n"
        "## Output format\n"
        "Write a concise markdown report:\n\n"
        "### Gradability\n"
        "The form the question's answer directive requires; the form of the STORED FINAL ANSWER; "
        "whether they are the same kind of thing; and whether the ideal response concludes that same "
        "stored value. Write 'gradable' if all hold, otherwise name the mismatch and quote the "
        "offending directive.\n\n"
        "### Checklist\n"
        "One line per checklist item D1-D8: `D1 ok` / `D1 note: <one clause>` / "
        "`D1 FAIL: <the specific defect, quoted>`. All eight lines, every time — a silent omission "
        "is indistinguishable from a check you did not run.\n\n"
        "### Comparison\n"
        "Your answer, the ideal response's answer, the percent difference, and whether that is "
        f"within {tol_pct:g}%.\n\n"
        "### Reconciliation\n"
        "On a mismatch: what you checked in your own work, and what you concluded. Name the step of "
        "the ideal response you examined.\n\n"
        "### Defect\n"
        "If and only if the item is at fault: the specific defect, quoting the offending value, "
        "step, or sentence. Otherwise write 'none'.\n\n"
        "Then, as the FINAL LINE of your reply and nothing after it, exactly one of:\n\n"
        "result: legitimate case\n"
        "result: not legitimate case\n\n"
        "Use 'not legitimate case' only when you are confident the item is defective. When you are "
        "unsure, or when the disagreement traces back to your own reasoning, answer 'legitimate "
        "case' — wrongly rejecting a sound item silently deletes a genuine finding. The one place "
        "that caution does not apply is Step 0: a type / target / unit mismatch between the question "
        "and the STORED FINAL ANSWER is objective and is never traceable to your reasoning, so "
        "report it as 'not legitimate case' without hedging."
    )


# --------------------------------------------------------------------------- #
# Model call
# --------------------------------------------------------------------------- #
def call_model(model: str, system: str, user: str, *, max_tokens: int,
               purpose: str = "alibaba_case_examiner", api_key: str | None = None) -> str:
    """One model call through the shared provider router. Raises on failure.

    Two entrypoints are tried, mirroring ``template_export._call_opus``:

    1. ``scripts.generate_rlvr_cases_physics._call_llm``
    2. ``...orchestrate_evaluation_physics._get_response_from_prompt``

    The fallback is not belt-and-braces — it is load-bearing. The repo's
    ``scripts/`` directory has no ``__init__.py``, so it is only a *namespace*
    package candidate, and a regular ``scripts`` package installed in
    site-packages (one exists in at least one dev environment here) takes
    precedence and shadows it. Path 1 then raises ``ModuleNotFoundError`` no
    matter what ``sys.path`` says. Path 2 lives under a real package and routes
    the same slugs through the same router — including the Alibaba lane's
    mandatory SSE streaming, without which any request over ~31s comes back as a
    Tengine 302.

    Runs under the process-global concurrency slot so the worker pool cannot
    exceed its configured cap on simultaneous LLM calls.
    """
    from ._concurrency import model_call_slot

    first_exc: Exception | None = None
    try:
        from scripts.generate_rlvr_cases_physics import _call_llm  # type: ignore

        with model_call_slot():
            return _call_llm(system, user, model=model, max_tokens=max_tokens,
                             purpose=purpose, api_key=api_key) or ""
    except ImportError as exc:            # shadowed / unavailable -> use path 2
        first_exc = exc
    except Exception:                     # a real call failure must NOT be retried on path 2
        raise

    try:
        from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (  # type: ignore
            _get_response_from_prompt,
        )
    except ImportError as exc:
        raise RuntimeError(
            f"no usable LLM entrypoint for the case examiner "
            f"(scripts path: {first_exc!r}; package path: {exc!r})"
        ) from exc

    with model_call_slot():
        resp = _get_response_from_prompt(
            model, [{"role": "user", "content": user}],
            system_prompt=system, max_tokens=max_tokens, purpose=purpose,
            api_key=api_key,
        )
    return (resp or {}).get("text", "") or ""


def _call_pooled(cfg: ExaminerConfig, system: str, user: str) -> str:
    """One examiner call through the KEY POOL: next live key round-robin, and on a
    dead key drop it and retry the SAME call on the next live one. Pool exhausted ->
    a key-shaped error propagates so the driver's key-abort trips and the run stops.
    A transient (non-key) failure is re-raised for the normal attempts/backoff loop.
    """
    throttled = 0
    while True:
        with _POOL_LOCK:
            live = _pool_live(cfg.providers)
            if not live:
                raise RuntimeError(
                    "LLM call failed (HTTP 403): case-examiner key pool exhausted -- no live "
                    f"keys (dead: {sorted(_POOL_DEAD) or 'none'}; check "
                    "examine.case_examiner.providers keys)."
                )
            idx = live[_POOL_RR[0] % len(live)]
            _POOL_RR[0] += 1
        entry = cfg.providers[idx]
        slug = entry["model"] or cfg.model
        key_env = entry["key_env"]
        try:
            return call_model(slug, system, user, max_tokens=cfg.max_tokens,
                              api_key=os.environ.get(key_env) or None)
        except Exception as exc:  # noqa: BLE001 - dead -> failover; throttled -> backoff; else raise
            kind = _classify(exc)
            if kind == "throttled":
                throttled += 1                    # CAPACITY, not a bad key: never bench
                if throttled > 4:
                    raise
                time.sleep(min(2 ** throttled, 30))
                continue
            if kind != "dead":
                raise
            with _POOL_LOCK:
                _POOL_DEAD.add(key_env)
                remaining = len(_pool_live(cfg.providers))
            print(f"  CASE-EXAMINER POOL: key {key_env!r} ({slug}) DEAD ({exc}); "
                  f"removed -> {remaining} live key(s) remain")
            if remaining == 0:
                raise  # last key died -> key error propagates -> run stops
            # else: loop and retry this same call on the next live key


def _call(cfg: ExaminerConfig, system: str, user: str) -> str:
    txt = (_call_pooled(cfg, system, user) if cfg.providers
           else call_model(cfg.model, system, user, max_tokens=cfg.max_tokens))
    if not (txt or "").strip():
        # The Alibaba gateway reports request errors (e.g. a max_tokens above the
        # model's cap) as HTTP 200 with a JSON error body and no `choices`, which
        # the shared client turns into an empty string rather than an exception.
        # Treat empty as a failure so the retry loop sees it.
        raise RuntimeError(
            f"empty reply from {cfg.model} (gateway error body, or max_tokens "
            f"{cfg.max_tokens} above the model's cap)"
        )
    return txt


def _call_retrying(cfg: ExaminerConfig, system: str, user: str,
                   *, label: str, usage: dict | None = None) -> tuple[str, list[str]]:
    """``_call`` with ``cfg.attempts`` tries and linear backoff.

    Returns ``(text, errors)``; ``text`` is ``""`` when every attempt failed.
    Key/auth errors are re-raised immediately so the driver's key-abort can trip
    instead of burning the remaining attempts on a dead credential.

    *usage* accumulates per-case call accounting. It exists because a dead examiner does not fail
    loudly — an unexaminable case is KEPT and flagged ``unexamined`` — so "examined" and "never
    called" look identical from the outside. On the chemistry twin the billed spend was ~45 in / ~80
    out tokens per case, which is the size of the connectivity PROBE, not of an examination (~3.6k
    input tokens); ``calls: 0`` in the report is what settles that question.
    """
    errors: list[str] = []
    for i in range(cfg.attempts):
        try:
            txt = _call(cfg, system, user)
            if usage is not None:
                usage["calls"] = usage.get("calls", 0) + 1
                usage["sent_chars"] = usage.get("sent_chars", 0) + len(system) + len(user)
                usage["recv_chars"] = usage.get("recv_chars", 0) + len(txt or "")
            return txt, errors
        except Exception as exc:  # noqa: BLE001 - recorded, then retried
            if usage is not None:
                usage["failed_calls"] = usage.get("failed_calls", 0) + 1
            msg = f"{label} attempt {i + 1}/{cfg.attempts}: {exc!r}"
            errors.append(msg)
            if _is_key_error(str(exc)):
                raise
            if i + 1 < cfg.attempts:
                time.sleep(4 * (i + 1))
    return "", errors


def _classify(exc: object) -> str:
    """"dead" / "throttled" / "other" via the SHARED classifier (same one the generation and
    subject/judge pools use), so a rate limit is never mistaken for a dead key."""
    try:
        from tracer_process.processes.physics._keyabort import classify_key_error  # type: ignore

        return classify_key_error(exc)
    except Exception:  # noqa: BLE001 - conservative standalone fallback
        t = str(exc).lower()
        if any(m in t for m in ("429", "rate limit", "throttl", "too many requests")):
            return "throttled"
        if any(m in t for m in ("401", "403", "quota", "api key", "unauthor", "arrearage")):
            return "dead"
        return "other"


def _is_key_error(text: str) -> bool:
    """True iff DEAD (bench). A 429 is throttled, not dead -- see _classify."""
    return _classify(text) == "dead"


# --------------------------------------------------------------------------- #
# Verdict parsing
# --------------------------------------------------------------------------- #
_NUM_RE = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
# Factors a unit or notation change can legitimately introduce.
#
# Powers of ten cover the SI prefix ladder (m/k/M/n/µ...), kJ<->J and percent<->fraction. But a
# decimal-only table MISSES the most common unit slip in physics: TIME. Decay constants, rate constants and half-lives are quoted per second, per minute or per hour, so min<->s is x60 and
# h<->s is x3600 — not powers of ten.
#
# Measured miss (enzyme_turnover_number, 2026-07-28): the subject answered k_cat = 4642 min^-1, the
# stored answer was 77.3796 s^-1, ratio 59.996. An earlier version of this table listed only powers
# of ten and its comment asserted that "60x is a physics error, not a unit error" -- exactly
# backwards. All five trials were the SAME value in a different time unit and the stump shipped.
#
# The composite rows (time x 10^+-3) cover a rate whose CONCENTRATION prefix also differs, e.g.
# µM min^-1 vs nM s^-1. Kept to a short, chemistry-motivated set: every added factor is another
# chance for an arbitrary wrong answer to look like a unit slip, and at 1% tolerance these are all
# >= 14% apart, so none can be confused with another.
def _scale_factor_table() -> tuple[float, ...]:
    decimal = (1e1, 1e2, 1e3, 1e6, 1e9, 1e12)
    time = (60.0, 3600.0, 86400.0)              # min|h|day <-> s
    composite = tuple(t * p for t in time for p in (1e-3, 1e3))
    forward = decimal + time + composite
    return tuple(sorted(set(forward) | {1.0 / f for f in forward}))


_SCALE_FACTORS: tuple[float, ...] = _scale_factor_table()


def _stored_numeric(final_answer: str) -> float | None:
    """The stored answer as a float, dug out of its LaTeX wrapper (``$-0.142857$``).

    Returns None when the stored answer is not a single scalar — a string answer, a tuple, or
    several numbers — because phase 4's arithmetic is only meaningful against one number.
    """
    # Fold LaTeX scientific notation into a plain exponent FIRST, consuming the whitespace on both
    # sides: "9.0 \times 10^{-9}" must become "9.0e-9", not "9.0 e-9", or the number scan below sees
    # two numbers (9.0 and -9), decides the answer is not a single scalar, and skips phase 4.
    s = re.sub(r"\s*\\(?:times|cdot)\s*10\s*\^\s*\{?\s*(-?\d+)\s*\}?", r"e\1",
               str(final_answer or ""))
    s = s.replace("$", "").replace("\\", "").replace(",", "").strip()
    nums = _NUM_RE.findall(s)
    if len(nums) != 1:
        return None
    try:
        v = float(nums[0])
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def _regrade_candidates(
    trials: list[dict[str, Any]],
    stored: float,
    tol_pct: float,
    target_unit: str = "",
) -> list[dict[str, Any]]:
    """FAILED trials whose value differs from the stored answer only by a sign or a unit scale.

    Deterministic pre-pass, for two reasons: it costs nothing, and it means phase 4 spends an LLM
    call only when a rescue is arithmetically possible at all. A trial whose value is off by 2x, or
    by an arbitrary ratio, can never be rescued under ground A or B and is not offered to the model.
    """
    out: list[dict[str, Any]] = []
    if stored == 0.0:
        return out                      # ratios are undefined; nothing to classify
    tol = tol_pct / 100.0
    for t in trials:
        if t.get("correct"):
            continue                    # already counted as passed
        v = t.get("value")
        if v is None or not math.isfinite(v) or v == 0.0:
            continue                    # unextractable / zero -> a different defect class
        kind = ""
        # Strongest evidence first: convert the trial's OWN stated unit into the answer's unit and
        # see whether it lands on the stored value. This is a real conversion, not a ratio that
        # happens to look like one, so it names the units in the report instead of a bare factor.
        t_unit = str(t.get("unit") or "").strip()
        if t_unit and target_unit and t_unit != target_unit:
            conv = convert_value(v, t_unit, target_unit)
            if conv is not None and abs(conv - stored) <= tol * abs(stored):
                kind = (f"unit {t_unit} -> {target_unit}: converts to {conv:.6g}, which matches the "
                        f"stored {stored:.6g}")
        if not kind and v * stored < 0 and abs(abs(v) - abs(stored)) <= tol * abs(stored):
            kind = "sign"
        if not kind:
            ratio = abs(v) / abs(stored)
            for f in _SCALE_FACTORS:
                if abs(ratio - f) <= tol * f:
                    kind = f"scale x{f:g}" + (" (sign also flipped)" if v * stored < 0 else "")
                    break
        # EVERY failed trial with a readable value is returned, annotated or not. The mechanical
        # classification is a HINT for the judge, never a filter: an earlier version offered only
        # trials it could explain arithmetically, and its factor table had no entry for x60 — so a
        # k_cat in min^-1 against a GT in s^-1 was never even shown to the LLM. Deciding unit
        # equivalence is the LLM's job (it is the one component that can read "77.38 s^-1" out of the
        # prose); the pre-pass exists only to tell it what the numbers look like.
        out.append({"index": t.get("index"), "value": v, "unit": t.get("unit") or "",
                    "raw": str(t.get("raw") or "")[:160], "kind": kind})
    return out


def _parse_rescued(report: str, candidate_indices: list[int]) -> tuple[set[int], int | None]:
    """Trial indices phase 4 rescued, plus its own ``rescued:`` tally for cross-checking.

    Only indices that were OFFERED as candidates are honoured, so a model that invents a trial
    number cannot rescue a trial the deterministic pass never put in play.
    """
    rescued: set[int] = set()
    for m in re.finditer(r"^\s*trial\s+(\d+)\s*:\s*(.+)$", report or "", re.IGNORECASE | re.MULTILINE):
        idx, verdict = int(m.group(1)), m.group(2).strip().lower()
        if idx in candidate_indices and verdict.startswith("rescued"):
            rescued.add(idx)
    tally = None
    m = re.search(r"^\s*rescued\s*:\s*(\d+)\s*$", report or "", re.IGNORECASE | re.MULTILINE)
    if m:
        tally = int(m.group(1))
    return rescued, tally


def _subject_answers_from_dir(d: Path, obj: dict[str, Any]) -> list[float | None] | None:
    """The EXAMINED MODEL's per-trial extracted answers, read off the sibling ``results.json``.

    Phase 3 compares the examined model's value against the examiner's own phase-1 value, but
    neither phase-1 nor phase-2 payload carries it: ``examine_case`` receives the unified labs
    record, which stores only ``mut_stumped`` and the raw ``model_response`` prose. The NUMBERS the
    grader actually used are the ``extracted_value`` fields the examine engine writes to
    ``results.json`` in this same directory (the values handed to ``grading.is_correct``), so they
    are read from there rather than re-extracted with another LLM call, and rather than widening
    the client-facing labs-JSON contract with a new key.

    Returns ``None`` when they cannot be found — phase 3 then SKIPS and says so in the report. It
    must never silently pass a case for lack of its own input.
    """
    try:
        data = json.loads((d / "results.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    questions = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list) or not questions:
        return None
    # Single-question dirs are the only ones examined (the driver skips multi-question cases), but
    # match on case_id when it is present so a multi-question layout cannot silently pick the wrong
    # question's trials.
    cid = str(obj.get("case_id") or "").strip()
    q = next((x for x in questions
              if isinstance(x, dict) and cid and str(x.get("case_id") or "").strip() == cid), None)
    if q is None:
        q = questions[0] if isinstance(questions[0], dict) else None
    if q is None:
        return None
    # The subject role is "qwen" by the engine's convention, with the same env override the subject
    # key pool uses (examine._subject_role). Resolved the same way here so the two cannot diverge.
    role = (os.environ.get("RCGS_SUBJECT_POOL_ROLE") or "qwen").strip() or "qwen"
    subj = q.get(role)
    if not isinstance(subj, dict):
        return None
    out: list[float | None] = []
    for t in (subj.get("trials") or []):
        if not isinstance(t, dict):
            continue
        v = t.get("extracted_value")
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            out.append(None)                     # unreadable reply -> explicitly not a value
        else:
            out.append(float(v))
    return out or None


def _subject_trials_from_dir(d: Path, obj: dict[str, Any]) -> list[dict[str, Any]] | None:
    """Per-trial ``{index, value, correct, unit}`` for the subject, from the sibling results.json.

    Phase 3 needs only the values; phase 4 also needs to know WHICH trials were graded wrong (it
    re-grades exactly those) and what unit each answer carried. Field names follow
    ``schema.TrialResult``: ``trial_index`` / ``extracted_value`` / ``extracted_unit`` / ``correct``.
    """
    try:
        data = json.loads((d / "results.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    questions = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list) or not questions:
        return None
    cid = str(obj.get("case_id") or "").strip()
    q = next((x for x in questions
              if isinstance(x, dict) and cid and str(x.get("case_id") or "").strip() == cid), None)
    if q is None and isinstance(questions[0], dict):
        q = questions[0]
    if q is None:
        return None
    role = (os.environ.get("RCGS_SUBJECT_POOL_ROLE") or "qwen").strip() or "qwen"
    subj = q.get(role)
    if not isinstance(subj, dict):
        return None
    out: list[dict[str, Any]] = []
    for i, t in enumerate(subj.get("trials") or []):
        if not isinstance(t, dict):
            continue
        v = t.get("extracted_value")
        val = None if (isinstance(v, bool) or not isinstance(v, (int, float))) else float(v)
        out.append({
            "index": int(t.get("trial_index", i)),
            "value": val,
            "correct": bool(t.get("correct", False)),
            "unit": t.get("extracted_unit") or "",
            # The answer AS WRITTEN. A parsed value loses the unit whenever the extractor could not
            # isolate one, and phase 4 is precisely a question about units.
            "raw": str(t.get("extracted_raw") or t.get("raw_text") or "")[:200],
        })
    return out or None


def _subject_answer_block(answers: list[float | None]) -> str:
    """Render the examined model's answers NUMERICALLY for phase 3 — never as prose.

    The modal value is stated because the comparison phase 3 makes is against "the examined
    model's answer", and a 5-trial subject may have produced several. Unreadable trials are shown
    as ``(no value extracted)`` rather than dropped, so the model can apply the rule that an
    unextractable answer does not count as agreement.
    """
    lines = []
    for i, v in enumerate(answers):
        lines.append(f"- trial {i}: {v!r}" if v is None else f"- trial {i}: {v:.10g}")
    vals = [v for v in answers if v is not None]
    if vals:
        from collections import Counter
        modal, n = Counter(f"{v:.10g}" for v in vals).most_common(1)[0]
        lines.append(f"\nMost frequent extracted value: **{modal}** ({n} of {len(answers)} trial(s); "
                     f"{len(answers) - len(vals)} trial(s) produced no readable value).")
    else:
        lines.append("\nNo trial produced a readable value — test (i) cannot be satisfied.")
    return "\n".join(lines)


def _admission_hint(prompt_md: str, ideal_md: str) -> str:
    """A deterministic pre-scan for test (ii), passed to phase 3 as a labelled hint.

    Reuses the C32 prose arm (``_verify_physical_plausibility``) rather than a second regex, so the
    generator's audit gate and the examiner's phase 3 recognise the same sentences. Measured over
    the 5,283-case shipped chemistry corpus it fires on 395 cases (7.5%), of which 339 (85.8%) also
    stored a NEGATIVE final answer -- so this is a ~340-case class, not one incident.

    It is a HINT, not the test: the regex misses semantically-phrased admissions ("the denaturation
    term exceeds unity"), which is exactly why phase 3 is an LLM call. Silent on import failure --
    the same ``scripts``-shadowing hazard ``call_model`` documents.
    """
    try:
        from scripts.generate_rlvr_cases_physics import (  # type: ignore
            _verify_physical_plausibility,
        )
    except Exception:  # noqa: BLE001 - a missing hint must never block the phase
        return ""
    try:
        _, prose = _verify_physical_plausibility(
            {"prompt_md": prompt_md, "ideal_response_md": ideal_md}, {"steps": []}, verbose=False)
    except Exception:  # noqa: BLE001
        return ""
    if not prose:
        return ""
    quoted = prose[0].split('"')[1] if '"' in prose[0] else prose[0]
    return ("\n\n---\n\n## DETERMINISTIC PRE-SCAN (test (ii) candidate)\n\n"
            "A regex scan flagged this sentence as an admission that a value of this item is out of "
            f"range:\n\n> {quoted}\n\n"
            "Verify it yourself — the scan can be wrong in either direction, and an admission it "
            "did NOT flag still counts.")


def parse_verdict(report: str) -> str | None:
    """The verdict from the LAST ``result:`` line in *report*, or ``None``.

    The last occurrence wins so that a report which quotes the output format in
    its prose (or restates the options while reasoning) still resolves to the
    line the examiner actually ended on.
    """
    matches = _RESULT_RE.findall(report or "")
    if not matches:
        return None
    verdict = re.sub(r"\s+", " ", matches[-1]).strip().lower()
    return NOT_LEGIT if verdict.startswith("not") else LEGIT


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #
def examine_case(
    case_dir: str | Path,
    obj: dict[str, Any],
    *,
    cfg: ExaminerConfig | None = None,
    subject_answers: list[float | None] | None = None,
    min_stumped: int = 3,
) -> dict[str, Any]:
    """Audit one candidate stump. Returns a dict with:

    ``verdict``  ``"legitimate case"`` / ``"not legitimate case"`` / ``"unexamined"``
    ``append``   whether the caller should append the case
    ``report``   path to the written report, or ``None``
    ``blind``    the examiner's phase-1 answer (``""`` when unavailable)
    ``errors``   per-attempt failure messages

    ``unexamined`` means the examiner could not be reached or returned no
    parseable verdict; ``append`` is ``True`` in that case by design.

    Four phases, each later one able only to turn ``legitimate case`` into ``not legitimate case``,
    and each skipped once the case is already rejected:

    1. blind solve;
    2. audit against the stored answer;
    3. ``_sys_converge`` — the examiner's phase-1 answer converged with the examined model's while
       the ideal response admits a defect;
    4. ``_sys_regrade`` — trials scored wrong only by a unit/scale difference or by a sign the
       question never required are rescued, and if the surviving failure count drops below
       *min_stumped* the stumping decision itself is overruled.

    So ``calls`` reads 1–4 depending on how far the case got, and ``calls: 0`` still means the
    examiner never ran at all. Every skip writes its reason into the report — a phase that quietly
    no-ops is indistinguishable from one that ran and found nothing.

    *subject_answers* supplies the EXAMINED MODEL's extracted per-trial values for phase 3; when
    omitted they are read from the sibling ``results.json``, which is also where phase 4 gets the
    per-trial pass/fail it re-grades. *min_stumped* is the stump bar phase 4 counts against and must
    match the caller's gate, or phase 4 would re-grade against a threshold the corpus never used.
    """
    cfg = cfg or ExaminerConfig.from_env()
    d = Path(case_dir)
    # Per-case call accounting, always present so a caller can tell "examined" from
    # "never called" without reading the provider's billing page. calls == 0 with a
    # verdict of `unexamined` means the examiner did NOT run on this case.
    usage: dict[str, Any] = {"calls": 0, "failed_calls": 0, "sent_chars": 0, "recv_chars": 0}
    out: dict[str, Any] = {"verdict": UNEXAMINED, "append": True,
                           "report": None, "blind": "", "errors": [], "usage": usage}
    if not cfg.enabled:
        out["verdict"] = "disabled"
        return out
    if not cfg.model:
        out["errors"].append("no examiner model configured "
                             "(examine.case_examiner.model / ALIBABA_CASE_EXAMINER_MODEL)")
        return out

    prompt_md = _read(d / "prompt.md") or str(obj.get("input_text") or "")
    ideal_md = _read(d / "ideal_response.md") or str(obj.get("solution_process") or "")
    final_answer = str(obj.get("final_answer") or "").strip()
    unit = str(obj.get("answer_unit") or "").strip()
    if not prompt_md.strip() or not ideal_md.strip():
        # NOTE this returns with usage.calls == 0 — no LLM call is made. It is the one
        # path that silently examines nothing while looking like a normal `unexamined`,
        # so the message names both sources it tried.
        out["errors"].append(
            f"missing prompt and/or ideal response — cannot examine "
            f"(prompt.md {'found' if _read(d / 'prompt.md') else 'absent'}, "
            f"input_text {'set' if str(obj.get('input_text') or '').strip() else 'empty'}; "
            f"ideal_response.md {'found' if _read(d / 'ideal_response.md') else 'absent'}, "
            f"solution_process {'set' if str(obj.get('solution_process') or '').strip() else 'empty'})"
        )
        return out

    # Phase 1 — blind solve. The ideal response is deliberately absent here.
    blind, errs = _call_retrying(cfg, SYS_SOLVE, prompt_md, label="blind", usage=usage)
    out["errors"].extend(errs)
    out["blind"] = blind

    # Phase 2 — critique, with the ideal response and its own answer in hand.
    #
    # The STORED FINAL ANSWER is labelled as the graded value on purpose. It is the sole
    # thing the failing model was scored against (examine._grade_trial extracts a number
    # from the reply and hands it to grading.is_correct), so Step 0 of the audit has to
    # check that the question's answer directive can actually produce it. Without that
    # framing the examiner compares its answer to the *ideal response* and never notices a
    # question that demands a word while the stored value is a bare 0 or 1 — the defect
    # that produced 148 unpassable cases in the 2929-case stumped physics corpus.
    stored = final_answer + (f" {unit}" if unit and unit not in final_answer else "")
    user2 = (
        "## QUESTION\n\n" + prompt_md
        + "\n\n---\n\n## AUTHORED IDEAL RESPONSE (the benchmark's ground truth)\n\n" + ideal_md
        + "\n\n## STORED FINAL ANSWER — the ONLY value the failing model was graded against\n\n"
        + (stored or "(none recorded)")
        + "\n\n(The grader extracts a number from the model's reply and compares it to this "
          "value; a reply it cannot read a number out of is scored wrong automatically. "
          "Step 0 of your audit is to verify this value is the answer the QUESTION asks for, "
          "in a form a correct reply could actually match.)"
        + "\n\n---\n\n## YOUR OWN ANSWER, PRODUCED BEFORE YOU SAW THE ABOVE\n\n"
        + (blind.strip() or "(unavailable — your blind solve did not return; audit the item on its "
                            "own merits and solve it yourself now before comparing)")
        + "\n\nNow audit this item."
    )
    report, errs2 = _call_retrying(cfg, _sys_audit(cfg.tol_pct), user2, label="audit",
                                   usage=usage)
    out["errors"].extend(errs2)

    verdict = parse_verdict(report)
    if verdict is None:
        # Keep the case, but leave an auditable trail explaining why it shipped
        # without a verdict.
        out["report"] = _write_report(d, cfg, _unexamined_report(cfg, out["errors"], report, blind))
        return out

    # Phase 3 — CONVERGENCE. Its own call, with its own narrow prompt (see _sys_converge for why it
    # is not a step inside phase 2). It can only ever move a verdict from legitimate -> NOT
    # legitimate, so it is skipped once phase 2 has already rejected: nothing is left to catch and a
    # third call would be spent for no decision.
    conv_report = ""
    conv_note = ""
    if verdict == LEGIT:
        answers = subject_answers if subject_answers is not None else _subject_answers_from_dir(d, obj)
        if not answers:
            # No input -> no phase. SAY SO instead of passing silently: a phase that quietly
            # no-ops is indistinguishable from a phase that ran and found nothing, which is the
            # failure mode this whole examiner exists to avoid.
            conv_note = ("SKIPPED — the examined model's extracted answers were unavailable "
                         "(results.json absent, unreadable, or carrying no subject trials), so "
                         "convergence could not be tested.")
        elif not blind.strip():
            conv_note = ("SKIPPED — the phase-1 blind solve did not return, so there is no "
                         "examiner answer to compare against.")
        elif not any(v is not None for v in answers):
            # Every subject trial was unextractable, so test (i) cannot be satisfied whatever the
            # model would say. Decide it here rather than paying for a call with a foregone answer.
            conv_note = (f"SKIPPED — none of the {len(answers)} subject trial(s) produced a readable "
                         "value, so convergence cannot be established (an unreadable reply is a "
                         "separate defect, not agreement).")
        else:
            user3 = (
                "## QUESTION\n\n" + prompt_md
                + "\n\n---\n\n## AUTHORED IDEAL RESPONSE\n\n" + ideal_md
                + "\n\n---\n\n## THE EXAMINED MODEL'S ANSWERS — the values it was graded WRONG for\n\n"
                + _subject_answer_block(answers)
                + "\n\n---\n\n## YOUR OWN PHASE-1 ANSWER, produced from the question alone\n\n"
                + blind.strip()
                + _admission_hint(prompt_md, ideal_md)
                + "\n\n---\n\nNow apply tests (i) and (ii)."
            )
            conv_report, errs3 = _call_retrying(cfg, _sys_converge(cfg.tol_pct), user3,
                                                label="converge", usage=usage)
            out["errors"].extend(errs3)
            conv_verdict = parse_verdict(conv_report)
            if conv_verdict is None:
                # Transport/parse failure here must not flip a case either way: phase 2's verdict
                # stands and the report records that phase 3 reached no conclusion.
                conv_note = ("NO VERDICT — phase 3 could not be reached or returned no parseable "
                             "`result:` line; phase 2's verdict stands.")
            elif conv_verdict == NOT_LEGIT:
                # Phase 3 OVERRIDES phase 2. The verdict written last is the one consumers read.
                verdict = NOT_LEGIT
                conv_note = "REJECTED the case (overriding phase 2)."
            else:
                conv_note = "found no convergence defect; phase 2's verdict stands."

    # Phase 4 — STUMP RE-GRADE. Phase 3 asks "is the item broken?"; this asks "was the stumping
    # decision earned?". A trial scored wrong only because of a unit/scale difference (ground A) or a
    # sign flip the question never required (ground B, RCGS §8.3a / audit C14(d)) was not a real
    # failure. Rescue those, recount against stump_min, and if the case no longer clears the bar it
    # was never a stump. Like phase 3 it only ever moves legitimate -> NOT legitimate, so it is
    # skipped once the case is already rejected.
    regrade_report = ""
    regrade_note = ""
    if verdict == LEGIT:
        trials = _subject_trials_from_dir(d, obj)
        stored_val = _stored_numeric(final_answer)
        n_failed = sum(1 for t in (trials or []) if not t.get("correct"))
        if not trials:
            regrade_note = ("SKIPPED — per-trial results unavailable (results.json absent or "
                            "carrying no subject trials), so the stump count cannot be re-derived.")
        elif stored_val is None:
            regrade_note = (f"SKIPPED — the stored answer {final_answer!r} is not a single scalar, "
                            "so a unit/sign comparison is not defined.")
        elif n_failed < min_stumped:
            # Should not happen (the caller gates on the stump bar) but must never be assumed away.
            regrade_note = (f"SKIPPED — only {n_failed} recorded failure(s) against a bar of "
                            f"{min_stumped}; nothing to re-grade.")
        else:
            # The conversion TARGET. Prefer the recorded answer_unit, but on physics that is
            # routinely EMPTY (the DKG supplies no output unit and the author fallback can return
            # nothing), so fall back to the unit the ideal response states in prose — which is
            # where "77.38 s^-1" actually lives. Without a target, convert_value cannot fire and a
            # per-minute answer against a per-second GT is graded 60x wrong.
            target_unit = unit or answer_unit_from_prose(ideal_md)
            cands = _regrade_candidates(trials, stored_val, cfg.tol_pct, target_unit)
            if not cands:
                regrade_note = (f"no rescue was arithmetically possible — none of the {n_failed} "
                                "failed trial(s) differ from the stored answer by only a sign or a "
                                "unit scale, so the stump stands.")
            else:
                idxs = [int(c["index"]) for c in cands]
                lines = "\n".join(
                    f"- trial {c['index']}: extracted {c['value']:.10g}"
                    + (f" {c['unit']}" if c['unit'] else " (no unit isolated)")
                    + (f"  |  answered verbatim: {c['raw']!r}" if c.get("raw") else "")
                    + (f"  |  mechanically: {c['kind']}" if c['kind'] else
                       "  |  mechanically: no sign/scale relation found — judge it yourself")
                    for c in cands)
                user4 = (
                    "## QUESTION\n\n" + prompt_md
                    + "\n\n---\n\n## STORED ANSWER the trials were graded against\n\n"
                    + (stored or "(none recorded)")
                    + f"\n\n(as a number: {stored_val:.10g}; unit: "
                    + (target_unit or "NOT STATED — the item never fixes the answer's unit, so a "
                                      "trial that used a different but valid unit was never wrong")
                    + ")"
                    + "\n\n---\n\n## THE IDEAL RESPONSE — when the item records no unit, the unit its "
                      "final answer is stated in is the authoritative one\n\n"
                    + ideal_md[-2000:]
                    + "\n\n---\n\n## THE FAILED TRIALS\n\n"
                    + lines
                    + f"\n\n(The item recorded {n_failed} failed trial(s) in total; the stump bar is "
                      f"{min_stumped}. Only the trials listed above are yours to judge — the others "
                      f"differ from the stored answer in a way no unit conversion or sign convention "
                      f"explains.)"
                    + "\n\n---\n\nNow judge each listed trial under ground A or ground B."
                )
                regrade_report, errs4 = _call_retrying(
                    cfg, _sys_regrade(cfg.tol_pct, min_stumped, len(trials)), user4,
                    label="regrade", usage=usage)
                out["errors"].extend(errs4)
                rescued, tally = _parse_rescued(regrade_report, idxs)
                if not regrade_report.strip():
                    regrade_note = ("NO VERDICT — phase 4 could not be reached; the recorded stump "
                                    "count stands.")
                else:
                    real = n_failed - len(rescued)
                    mismatch = ("" if tally is None or tally == len(rescued)
                                else f" (model tallied {tally}; {len(rescued)} honoured — only "
                                     f"offered trials count)")
                    if real < min_stumped:
                        verdict = NOT_LEGIT
                        regrade_note = (
                            f"OVERRULED the stump: {len(rescued)} of {n_failed} failure(s) were "
                            f"unit- or sign-only, leaving {real} real failure(s) against a bar of "
                            f"{min_stumped}. The subject was not stumped, so this is not a case."
                            + mismatch)
                    else:
                        regrade_note = (
                            f"stump stands: {len(rescued)} rescued, {real} real failure(s) >= "
                            f"{min_stumped}." + mismatch)

    out["verdict"] = verdict
    out["append"] = verdict == LEGIT
    out["report"] = _write_report(
        d, cfg, _ensure_verdict_last(
            _final_report(cfg, report, blind, usage, conv_report, conv_note,
                          regrade_report, regrade_note), verdict))
    return out


def _unexamined_report(cfg: ExaminerConfig, errors: list[str], report: str, blind: str) -> str:
    return "\n".join([
        "# Stumped case examination — NO VERDICT",
        "",
        f"Examiner `{cfg.model}` could not be reached, or replied without a parseable",
        "`result:` line, after "
        f"{cfg.attempts} attempt(s). Per the configured failure policy the case was",
        "**kept** and flagged `unexamined` rather than dropped, so an infrastructure",
        "fault cannot silently shrink the corpus.",
        "",
        "## Attempt errors",
        "",
        *(f"- `{e}`" for e in (errors or ["(none recorded)"])),
        "",
        "## Blind answer (phase 1)",
        "",
        "```", (blind.strip() or "(unavailable)"), "```",
        "",
        "## Raw audit reply (phase 2)",
        "",
        "```", (report.strip() or "(empty)"), "```",
        "",
        "NOTE: the verdict line below is the configured FAIL-OPEN DEFAULT, not an examiner",
        "judgement. This case entered the corpus unverified.",
        "",
        f"result: {LEGIT}",
    ])


def _final_report(cfg: ExaminerConfig, report: str, blind: str,
                  usage: dict | None = None,
                  conv_report: str = "", conv_note: str = "",
                  regrade_report: str = "", regrade_note: str = "") -> str:
    """The examiner's report, with its phase-1 answer preserved above it.

    The final ``result:`` line must remain the last line of the file, so the blind answer goes
    *before* the report body and phase 3 goes *after* it — phase 3 can override phase 2, so a
    reader scanning downwards must meet the phases in the order they decided.
    """
    acct = ""
    if usage:
        acct = (f" · calls: {usage.get('calls', 0)}"
                f" (failed {usage.get('failed_calls', 0)})"
                f" · sent {usage.get('sent_chars', 0):,} chars"
                f" · received {usage.get('recv_chars', 0):,} chars")
    parts = [
        "# Stumped case examination",
        "",
        f"Examiner: `{cfg.model}` · tolerance: {cfg.tol_pct:g}% · "
        f"max_tokens: {cfg.max_tokens}{acct}",
        "",
        "Protocol: the examiner solved the question blind (phase 1, below) before being "
        "shown the authored ideal response, then audited the item against the stored answer "
        "(phase 2), then tested whether its own phase-1 answer converged with the examined "
        "model's while the ideal response admits a defect (phase 3, which can override phase 2).",
        "",
        "## Phase 1 — blind answer, produced without sight of the ideal response",
        "",
        "```", (blind.strip() or "(unavailable)"), "```",
        "",
        "## Phase 2 — audit against the stored answer",
        "",
        report.strip(),
    ]
    if conv_note or conv_report:
        parts += [
            "",
            "## Phase 3 — convergence check (examined model vs the phase-1 answer)",
            "",
            f"Outcome: {conv_note or '(no note recorded)'}",
        ]
        if conv_report.strip():
            parts += ["", conv_report.strip()]
    if regrade_note or regrade_report:
        parts += [
            "",
            "## Phase 4 — stump re-grade (unit-equivalent or sign-only failures)",
            "",
            f"Outcome: {regrade_note or '(no note recorded)'}",
        ]
        if regrade_report.strip():
            parts += ["", regrade_report.strip()]
    return "\n".join(parts)


def _ensure_verdict_last(text: str, verdict: str) -> str:
    """Guarantee the report's FINAL line is the machine-readable verdict.

    The examiner is told to end on it, but a model that appends a closing remark
    would leave the file's last line as prose. The consumer contract is "read the
    last line", so a canonical line is appended when the text does not already
    end on one. Nothing is deleted — the model's full reply is preserved above.
    """
    lines = text.rstrip().splitlines()
    if lines and _RESULT_RE.match(lines[-1]):
        return "\n".join(lines)
    return "\n".join(lines + ["", f"result: {verdict}"])


def _write_report(d: Path, cfg: ExaminerConfig, text: str) -> str | None:
    try:
        d.mkdir(parents=True, exist_ok=True)
        p = d / cfg.report_name
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(text.rstrip() + "\n", encoding="utf-8")
        os.replace(tmp, p)
        return str(p)
    except OSError:
        return None


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return ""
