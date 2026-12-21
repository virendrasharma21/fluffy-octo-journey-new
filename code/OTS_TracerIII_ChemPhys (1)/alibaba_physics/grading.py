"""Deterministic grading core — implements ``one_percent_error_rule.md`` EXACTLY.

The 1% Error Margin Rule (verbatim source: ``_reference/one_percent_error_rule.md``):

* A model's *decimal* response is CORRECT (not stumped) iff
  ``Percent Error = |(model - exact) / exact| * 100 <= 1``.
* The 1% tolerance applies ONLY to decimals / irrational approximations.
* If the exact answer is a *whole number* (integer), tolerance is strictly 0%:
  the model must produce that exact integer; an off-by-one is INCORRECT
  (even though 1001 is within 1% of 1000).
* Booleans are matched by exact boolean equality.

Stumping is judged on the FINAL ANSWER only: a correct final answer reached via
a flawed method is NOT stumped (training_guidelines.md §2 "Flawed reasoning but
correct answer case").

Case-level success (training_guidelines.md §2):
    SUCCESS = Qwen stumped (>= 3 of 5 trials wrong, i.e. accuracy < 60%)
              AND at least one frontier model solves it (> 59% accuracy,
              i.e. >= 3 of 5 correct).
"""

from __future__ import annotations

import math
import re
from typing import Literal

GtKind = Literal["decimal", "integer", "bool"]

# Above 2**53 a float64 cannot represent any non-integer, so is_integer() stops
# distinguishing integers from decimals; whole numbers at/above this magnitude are
# treated as decimals (1% rule) rather than exact-match integers (counts).
_INT_EXACT_MAX = 2 ** 53  # 9_007_199_254_740_992


def percent_error(model: float, exact: float) -> float:
    """Percent error ``|(model - exact) / exact| * 100``.

    Guards the ``exact == 0`` singular case: when the exact value is exactly
    zero, percent error is undefined, so we return ``0.0`` iff the model value
    is also (essentially) zero and ``inf`` otherwise. Callers for the zero case
    should prefer an explicit absolute check, but this keeps the function total.
    """
    if exact == 0.0:
        return 0.0 if model == 0.0 else math.inf
    return abs((model - exact) / exact) * 100.0


def classify_gt(value: float | bool | int, kind_hint: str | None = None) -> GtKind:
    """Classify a ground-truth value as ``"bool"`` | ``"integer"`` | ``"decimal"``.

    Rules:
    * An explicit ``kind_hint`` is honoured first (case-insensitive). Accepted
      synonyms: ``bool``/``boolean``; ``integer``/``int``/``whole``;
      ``decimal``/``float``/``scalar``/``number``. ``scalar`` is intentionally
      *not* treated as "always decimal" only when no value disambiguates — when
      a hint says ``scalar`` we still inspect the value to decide integer vs
      decimal (a scalar may be a whole number).
    * A genuine Python ``bool`` is always ``"bool"`` (checked before ``int``,
      since ``bool`` subclasses ``int``).
    * A numeric whole number (``float.is_integer()`` or a plain ``int``) is
      ``"integer"``.
    * Everything else numeric is ``"decimal"``.
    """
    hint = (kind_hint or "").strip().lower()
    if hint in {"bool", "boolean"}:
        return "bool"
    if hint in {"integer", "int", "whole"}:
        return "integer"
    if hint in {"decimal", "float", "double", "real"}:
        return "decimal"
    # hint in {"scalar", "number", "", ...} -> fall through to value inspection.

    # bool must be checked before int (bool is a subclass of int in Python).
    if isinstance(value, bool):
        return "bool"
    # A whole number is graded as an exact "integer" (0% tolerance) ONLY when it is
    # small enough that the integer-vs-decimal distinction is REAL. At or above
    # 2**53 a float64 has no fractional bits, so value.is_integer() is ALWAYS True
    # (a representation artifact, not a physical fact); and a magnitude that large
    # is a continuous quantity measured to a few significant figures, not a discrete
    # count. Such values must be graded as a decimal under the 1% rule. Without this
    # guard a number density like 7.034e17 m^-3 would be classified "integer" and
    # the model forced to reproduce 703370416088752000 exactly -- so a correctly
    # rounded 7.034e17 answer is wrongly marked stumped.
    if isinstance(value, (int, float)) and abs(value) >= _INT_EXACT_MAX:
        return "decimal"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "integer" if value.is_integer() else "decimal"
    # Last resort: try to coerce.
    try:
        f = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return "decimal"
    if abs(f) >= _INT_EXACT_MAX:
        return "decimal"
    return "integer" if f.is_integer() else "decimal"


def is_correct(
    model_value: float | bool | None,
    gt_value: float | bool,
    gt_kind: GtKind,
    *,
    tol_pct: float = 1.0,
    int_eps: float = 1e-6,
    integer_grading: bool = True,
) -> bool:
    """Return True iff ``model_value`` is CORRECT (not stumped) for the GT.

    Dispatch by ``gt_kind``:

    * ``"bool"`` — exact boolean equality. ``model_value`` is coerced to a bool
      (a number is truthy via ``> 0.5`` so a model emitting ``1``/``0`` works).
    * ``"integer"`` — when ``integer_grading`` is True (default), the model value must be
      within ``int_eps`` of *an* integer AND that nearest integer must equal the GT integer
      (off-by-one is wrong even though it is within 1%). When ``integer_grading`` is False,
      an integer GT is graded by the ``"decimal"`` percentage rule below instead — ONLY the
      ``tol_pct`` tolerance applies, with no exact-integer requirement.
    * ``"decimal"`` — ``percent_error(model, exact) <= tol_pct`` (default 1.0).

    A ``model_value`` of ``None`` (extraction failed / no answer) is always
    INCORRECT (stumped).
    """
    if model_value is None:
        return False

    if gt_kind == "bool":
        gt_bool = bool(gt_value)
        if isinstance(model_value, bool):
            return model_value == gt_bool
        # numeric or other -> threshold at 0.5 (1 => True, 0 => False).
        try:
            return (float(model_value) > 0.5) == gt_bool
        except (TypeError, ValueError):
            return False

    if gt_kind == "integer" and integer_grading:
        try:
            m = float(model_value)
        except (TypeError, ValueError):
            return False
        if not math.isfinite(m):
            return False
        nearest = round(m)
        if abs(m - nearest) > int_eps:
            return False  # not (close to) a whole number at all
        try:
            gt_int = round(float(gt_value))
        except (TypeError, ValueError):
            return False
        return nearest == gt_int

    # gt_kind == "decimal"
    try:
        m = float(model_value)
        exact = float(gt_value)
    except (TypeError, ValueError):
        return False
    if not math.isfinite(m):
        return False
    if exact == 0.0:
        # Exact zero: percent error undefined; require the model to be ~zero too.
        return abs(m) <= (tol_pct / 100.0)
    return percent_error(m, exact) <= tol_pct


_NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
_TIMES10_RE = re.compile(
    r"([-+]?\d+(?:\.\d+)?)\s*(?:\\times|×|x|\*)\s*10\s*\^?\s*\{?\s*([-+]?\d+)\s*\}?"
)


def _scan_numbers(text: str) -> list[float]:
    """All numeric literals in ``text`` (plain, scientific, and ``a×10^n`` forms)."""
    nums: list[float] = []
    for m in _TIMES10_RE.finditer(text):
        try:
            nums.append(float(m.group(1)) * (10.0 ** int(m.group(2))))
        except (ValueError, OverflowError):
            pass
    for m in _NUM_RE.finditer(text):
        try:
            nums.append(float(m.group(0)))
        except ValueError:
            pass
    return nums


def find_value_in_text(
    text: str,
    expected: float | bool,
    gt_kind: GtKind,
    *,
    tol_pct: float = 1.0,
    int_eps: float = 1e-6,
    integer_grading: bool = True,
) -> bool:
    """Best-effort: True iff some number in ``text`` matches ``expected`` under the
    1% rule (``decimal``/``integer`` only).

    Used to grade hidden waypoints (multi-output equations) from the model's shown
    work. ``bool`` waypoints are not text-scanned (returns ``False``); callers
    exclude them from the graded total.
    """
    if not text or gt_kind == "bool":
        return False
    for n in _scan_numbers(text):
        if is_correct(n, expected, gt_kind, tol_pct=tol_pct, int_eps=int_eps,
                      integer_grading=integer_grading):
            return True
    return False


def is_stumped_trial(
    model_value: float | bool | None,
    gt_value: float | bool,
    gt_kind: GtKind,
    *,
    tol_pct: float = 1.0,
    int_eps: float = 1e-6,
    integer_grading: bool = True,
) -> bool:
    """A trial is stumped iff its final answer is NOT correct.

    Final-answer based: a correct final answer reached by a wrong method is NOT
    stumped (it counts as correct), per the guidelines.
    """
    return not is_correct(
        model_value, gt_value, gt_kind, tol_pct=tol_pct, int_eps=int_eps,
        integer_grading=integer_grading,
    )


def accuracy(correct: int, n: int) -> float:
    """Accuracy as a percentage in ``[0, 100]``. Returns ``0.0`` for ``n == 0``."""
    if n <= 0:
        return 0.0
    return 100.0 * correct / n


def qwen_stumped_gate(stumped: int, n: int) -> bool:
    """Qwen "stumped" gate: stumped in at least ``ceil(0.6 * n)`` of ``n`` trials.

    For the canonical ``n == 5`` this is ``stumped >= 3`` (i.e. Qwen accuracy
    < 60%, at most 2 of 5 correct).
    """
    if n <= 0:
        return False
    threshold = math.ceil(0.6 * n)
    return stumped >= threshold


def case_success(qwen_acc_pct: float, other_acc_pcts: dict[str, float]) -> bool:
    """Overall case success.

    ``SUCCESS = qwen_acc_pct < 60.0 AND any(v > 59.0 for v in other_acc_pcts)``.

    The ``/5`` mapping: Qwen must get **at most 2 of 5** correct (accuracy
    20%/40% < 60%), and at least one other frontier model must get **at least
    3 of 5** correct (accuracy 60%/80%/100% > 59%).
    """
    qwen_stumped = qwen_acc_pct < 60.0
    other_solves = any(v > 59.0 for v in other_acc_pcts.values())
    return qwen_stumped and other_solves
