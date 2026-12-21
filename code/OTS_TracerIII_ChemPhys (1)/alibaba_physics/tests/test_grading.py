"""Tests for the deterministic grading core (one_percent_error_rule.md)."""

from __future__ import annotations

import math

import pytest

from alibaba_physics.grading import (
    accuracy,
    case_success,
    classify_gt,
    is_correct,
    is_stumped_trial,
    percent_error,
    qwen_stumped_gate,
)


# --------------------------------------------------------------------------- #
# percent_error
# --------------------------------------------------------------------------- #


def test_percent_error_basic():
    assert percent_error(6.41, 6.40519) == pytest.approx(0.0751, abs=1e-3)
    assert percent_error(6.54, 6.40519) == pytest.approx(2.105, abs=1e-2)


def test_percent_error_zero_guard():
    assert percent_error(0.0, 0.0) == 0.0
    assert math.isinf(percent_error(1.0, 0.0))


# --------------------------------------------------------------------------- #
# Worked Example 1 — Physics kinematics (decimal tolerance)
# --------------------------------------------------------------------------- #


def test_worked_example_1_kinematics():
    # one_percent_error_rule.md states the exact SME answer is 6.40519 for this
    # example (its "9.8 - 1.963" prose is illustrative, not the literal exact
    # value). We grade against the stated exact decimal 6.40519.
    exact = 6.40519
    # Output A: 6.41 -> ~0.075% -> CORRECT (not stumped)
    assert is_correct(6.41, exact, "decimal") is True
    assert is_stumped_trial(6.41, exact, "decimal") is False
    # Output B: 6.54 -> ~2.10% -> INCORRECT (stumped)
    assert is_correct(6.54, exact, "decimal") is False
    assert is_stumped_trial(6.54, exact, "decimal") is True


# --------------------------------------------------------------------------- #
# Worked Example 2 — Biology population genetics (decimal tolerance)
# --------------------------------------------------------------------------- #


def test_worked_example_2_population_genetics():
    exact = 3795 / 8192  # 0.4632568359375
    # Output A: 0.46 -> ~0.70% -> CORRECT
    assert is_correct(0.46, exact, "decimal") is True
    # Output B: 0.48 -> ~3.61% -> INCORRECT
    assert is_correct(0.48, exact, "decimal") is False


# --------------------------------------------------------------------------- #
# Worked Example 3 — Whole number exception (zero tolerance)
# --------------------------------------------------------------------------- #


def test_worked_example_3_integer_exception():
    # exact = 1000 (integer): 1000 -> CORRECT, 1001 -> INCORRECT even though <1%
    assert is_correct(1000, 1000, "integer") is True
    assert is_correct(1000.0, 1000, "integer") is True
    assert is_correct(1001, 1000, "integer") is False
    # Confirm the 1% rule WOULD have passed 1001 if it were a decimal:
    assert percent_error(1001, 1000) == pytest.approx(0.1)
    assert is_correct(1001, 1000, "decimal") is True  # demonstrates the difference


def test_integer_requires_near_whole_model_value():
    # model produces a non-integer-ish value -> wrong for an integer GT
    assert is_correct(7.4, 7, "integer") is False
    assert is_correct(7.0000001, 7, "integer") is True  # within int_eps
    assert is_correct(6.9999999, 7, "integer") is True


# --------------------------------------------------------------------------- #
# Booleans
# --------------------------------------------------------------------------- #


def test_bool_exact():
    assert is_correct(True, True, "bool") is True
    assert is_correct(False, True, "bool") is False
    # numeric coercion: 1 -> True, 0 -> False
    assert is_correct(1, True, "bool") is True
    assert is_correct(0, True, "bool") is False
    assert is_correct(0, False, "bool") is True


def test_none_is_incorrect():
    assert is_correct(None, 0.5, "decimal") is False
    assert is_correct(None, True, "bool") is False
    assert is_correct(None, 7, "integer") is False
    assert is_stumped_trial(None, 0.5, "decimal") is True


# --------------------------------------------------------------------------- #
# classify_gt
# --------------------------------------------------------------------------- #


def test_classify_gt():
    assert classify_gt(True) == "bool"
    assert classify_gt(False) == "bool"
    assert classify_gt(7) == "integer"
    assert classify_gt(7.0) == "integer"
    assert classify_gt(0.5) == "decimal"
    assert classify_gt(0.1779) == "decimal"
    # explicit hints
    assert classify_gt(5.0, "decimal") == "decimal"
    assert classify_gt(5.3, "integer") == "integer"
    assert classify_gt(1.0, "bool") == "bool"
    # 'scalar' hint inspects the value
    assert classify_gt(7.0, "scalar") == "integer"
    assert classify_gt(0.5, "scalar") == "decimal"


def test_large_float_is_decimal_not_integer():
    # A continuous physical magnitude stored as a large float is_integer()==True
    # purely as a float64 artifact (>= 2**53). It must be graded as a DECIMAL,
    # never as an exact-match integer. (Regression: a 7.034e17 m^-3 number density
    # was wrongly classified "integer" and a correct answer marked stumped.)
    gt = 7.03370416088752e+17
    assert gt.is_integer() is True          # the artifact
    assert classify_gt(gt) == "decimal"
    assert classify_gt(gt, "scalar") == "decimal"
    # the model's correctly-rounded 4-sig-fig answer is within 1% -> CORRECT
    assert percent_error(7.034e17, gt) < 1.0
    assert is_correct(7.034e17, gt, classify_gt(gt, "scalar")) is True
    assert is_stumped_trial(7.034e17, gt, classify_gt(gt, "scalar")) is False
    # small genuine counts are unaffected (still exact-match integers)
    assert classify_gt(7.0, "scalar") == "integer"
    assert is_correct(1001, 1000, "integer") is False


def test_truly_integer_requires_discrete_dimensionless_entity():
    # Client rule: exact-integer (0% tolerance) grading applies only when the
    # physical entity is genuinely discrete -- a DIMENSIONLESS count / quantum
    # number / clean-cancellation result. A whole number carrying a physical unit
    # is a continuous measurement -> 1% rule.
    from alibaba_physics.decompose import _refine_integer_kind, _scalar_gt_value

    # _refine_integer_kind: unit decides for value-inferred integers
    assert _refine_integer_kind("integer", "") == "integer"        # dimensionless count
    assert _refine_integer_kind("integer", "m^-3") == "decimal"    # dimensioned -> continuous
    assert _refine_integer_kind("integer", "N") == "decimal"
    assert _refine_integer_kind("integer", "m/s", "") == "decimal"
    assert _refine_integer_kind("integer", "N", "integer") == "integer"  # explicit hint honoured
    assert _refine_integer_kind("decimal", "") == "decimal"        # non-integers untouched

    # _scalar_gt_value end-to-end on minimal GT steps (no fixtures needed)
    def kind(value, unit, k="scalar"):
        return _scalar_gt_value({"output_gt": {"value": value, "unit": unit, "kind": k}})[2]

    assert kind(7.0, "") == "integer"            # 7 NMR signals (count)
    assert kind(100.0, "N") == "decimal"         # a force that lands on 100.0 is continuous
    assert kind(7.03370416088752e+17, "m^-3") == "decimal"   # the reported case
    assert kind(5.0, "", "count") == "integer"   # explicit count hint
    assert kind(0.4633, "") == "decimal"         # dimensionless but not whole


# --------------------------------------------------------------------------- #
# accuracy / qwen gate
# --------------------------------------------------------------------------- #


def test_accuracy():
    assert accuracy(2, 5) == 40.0
    assert accuracy(3, 5) == 60.0
    assert accuracy(0, 0) == 0.0


def test_qwen_stumped_gate():
    # n=5 -> need ceil(0.6*5)=3 failures
    assert qwen_stumped_gate(3, 5) is True
    assert qwen_stumped_gate(2, 5) is False
    assert qwen_stumped_gate(5, 5) is True
    # n=10 -> need 6
    assert qwen_stumped_gate(6, 10) is True
    assert qwen_stumped_gate(5, 10) is False


# --------------------------------------------------------------------------- #
# case_success truth table (the /5 mapping)
# --------------------------------------------------------------------------- #


def test_case_success_qwen2of5_gemini3of5_is_success():
    # Qwen 2/5 correct -> 40% (< 60, stumped); gemini 3/5 -> 60% (> 59) -> SUCCESS
    assert case_success(40.0, {"gemini": 60.0}) is True


def test_case_success_qwen3of5_fails():
    # Qwen 3/5 correct -> 60% (NOT < 60) -> not stumped -> FAIL regardless
    assert case_success(60.0, {"gemini": 100.0}) is False


def test_case_success_qwen2of5_gemini2of5_chatgpt3of5_is_success():
    # Qwen 40%; gemini 2/5 -> 40% (fails bar); chatgpt 3/5 -> 60% (passes) -> SUCCESS
    assert case_success(40.0, {"gemini": 40.0, "chatgpt": 60.0}) is True


def test_case_success_qwen2of5_all_others_2of5_fails():
    # Qwen 40%; all frontier 2/5 -> 40% (none > 59) -> FAIL
    assert case_success(40.0, {"gemini": 40.0, "chatgpt": 40.0}) is False


def test_case_success_boundaries():
    # exactly 60% Qwen is NOT stumped; exactly 59% frontier does NOT pass.
    assert case_success(59.999, {"gemini": 60.0}) is True
    assert case_success(60.0, {"gemini": 60.0}) is False
    assert case_success(40.0, {"gemini": 59.0}) is False  # 59 not > 59
    assert case_success(40.0, {"gemini": 59.0001}) is True
