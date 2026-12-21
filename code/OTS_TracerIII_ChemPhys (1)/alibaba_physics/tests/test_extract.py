"""Tests for answer extraction from free-form LLM text."""

from __future__ import annotations

import pytest

from alibaba_physics.extract import extract_final_answer


def test_boxed_scientific_notation():
    r = extract_final_answer(r"Therefore \boxed{8.94 \times 10^{40}}")
    assert r.value == pytest.approx(8.94e40, rel=1e-9)


def test_final_answer_cue():
    r = extract_final_answer("Working... Final Answer: 0.1779")
    assert r.value == pytest.approx(0.1779, rel=1e-9)


def test_fraction_in_text():
    r = extract_final_answer(r"The probability is \frac{3795}{8192} overall.")
    assert r.value == pytest.approx(0.4632568359375, rel=1e-9)


def test_value_with_unit():
    r = extract_final_answer(r"$\Lambda = 0.2418\,\mathrm{GeV}$")
    assert r.value == pytest.approx(0.2418, rel=1e-9)
    assert r.unit is not None and "GeV" in r.unit


def test_integer():
    r = extract_final_answer("There are exactly 7 distinct signals.")
    assert r.value == pytest.approx(7.0)
    assert r.looks_integer is True


def test_boxed_full_precision():
    r = extract_final_answer(r"\boxed{0.1779117049529594}")
    assert r.value == pytest.approx(0.1779117049529594, rel=1e-12)


def test_boxed_with_compound_unit():
    r = extract_final_answer(
        r"\boxed{8.94 \times 10^{40}\,\mathrm{kg\,m^2\,s^{-1}}}"
    )
    assert r.value == pytest.approx(8.94e40, rel=1e-9)


def test_display_math_span():
    r = extract_final_answer(r"Hence $$\alpha_s = 0.5628405531105453$$ (dimensionless).")
    assert r.value == pytest.approx(0.5628405531105453, rel=1e-12)


def test_e_notation_plain():
    r = extract_final_answer("Final Answer: 8.94e40")
    assert r.value == pytest.approx(8.94e40, rel=1e-9)


def test_boxed_wins_over_earlier_numbers():
    # earlier distractor numbers must not override the boxed final answer
    txt = "We had 3.14 and then 2.71, but the result is \\boxed{0.2418}."
    r = extract_final_answer(txt)
    assert r.value == pytest.approx(0.2418, rel=1e-9)


def test_no_number_returns_none():
    r = extract_final_answer("There is no numerical content here at all.")
    assert r.value is None


def test_empty_and_none_safe():
    assert extract_final_answer("").value is None
    assert extract_final_answer(None).value is None


def test_negative_value():
    r = extract_final_answer(r"Final Answer: $-3.2 \times 10^{-5}$")
    assert r.value == pytest.approx(-3.2e-5, rel=1e-9)


def test_percent_suffix():
    r = extract_final_answer("The efficiency is 42%.")
    assert r.value == pytest.approx(0.42, rel=1e-9)


def test_boxed_trailing_period_integer():
    # \boxed{42.} must extract 42, not 4 (sympy.parse_latex mis-tokenizes "42.")
    r = extract_final_answer(r"Therefore \boxed{42.}")
    assert r.value == pytest.approx(42.0)
    assert r.looks_integer is True


def test_boxed_trailing_period_hundred():
    # \boxed{100.} must extract 100, not 0
    r = extract_final_answer(r"\boxed{100.}")
    assert r.value == pytest.approx(100.0)


def test_trailing_period_after_cue_midstring():
    # The bare decimal point sits mid-region after a cue; must still read 42.
    r = extract_final_answer("The result is 42. Next sentence.")
    assert r.value == pytest.approx(42.0)


def test_trailing_period_plain_sentence():
    r = extract_final_answer("Final Answer: 100. End of solution.")
    assert r.value == pytest.approx(100.0)
