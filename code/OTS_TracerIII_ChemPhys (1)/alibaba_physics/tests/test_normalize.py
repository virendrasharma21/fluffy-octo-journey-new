"""Tests for the deterministic spec normalizers and their wiring into the
per-case template emit (LaTeX standards / training guidelines conformance)."""

from __future__ import annotations

import json
from pathlib import Path

from alibaba_physics.latex_rules import validate_template_object
from alibaba_physics.normalize import (
    classify_question_type,
    coerce_level_name,
    ensure_inline_answer,
    normalize_answer_unit,
    normalize_text,
    title_case_points,
)
from alibaba_physics.schema import AlibabaQA, ModelExam, QuestionExam, TrialResult
from alibaba_physics.template_export import (
    audit_question_type_mix,
    build_template_object,
)


# --------------------------------------------------------------------------- #
# Unit: slash -> \frac, '=' spacing
# --------------------------------------------------------------------------- #


def test_slash_fraction_converts_simple_and_subscripted():
    assert normalize_text(r"$s = r/L_0$") == r"$s = \frac{r}{L_0}$"
    assert normalize_text(r"$\tau = r_0/r_{sf}$") == r"$\tau = \frac{r_0}{r_{sf}}$"
    # multi-token numerator: only the immediate operand is wrapped (equivalent)
    assert normalize_text(r"$\omega L_0 / C_{A0}$") == r"$\omega \frac{L_0}{C_{A0}}$"


def test_slash_fraction_leaves_exponents_units_and_chains():
    assert normalize_text(r"$r^{1/2}$") == r"$r^{1/2}$"          # exponent fraction
    assert normalize_text(r"$v = 3 m/s$") == r"$v = 3 m/s$"      # compound unit
    assert normalize_text(r"$kg/m^3$") == r"$kg/m^3$"            # compound unit
    assert normalize_text(r"$a/b/c$") == r"$a/b/c$"             # chained -> untouched


def test_force_over_area_converts_but_velocity_unit_does_not():
    # F/A are ambiguous unit symbols but here are variables -> convert.
    assert normalize_text(r"$P = F/A$") == r"$P = \frac{F}{A}$"


def test_equals_spacing_inside_math_only():
    assert normalize_text(r"$E=mc^2$") == r"$E = mc^2$"
    # '=' inside a brace group (sum bound) must NOT gain spaces
    assert normalize_text(r"$\sum_{n=1}^{N} a_n$") == r"$\sum_{n=1}^{N} a_n$"


def test_no_change_to_prose_outside_math():
    assert normalize_text("Plain prose with no math stays as is.") == \
        "Plain prose with no math stays as is."


# --------------------------------------------------------------------------- #
# Unit: delimiters, dashes, fenced code
# --------------------------------------------------------------------------- #


def test_delimiters_dashes_fences():
    assert normalize_text(r"inline \(x\) and display \[y\]") == r"inline $x$ and display $$y$$"
    assert normalize_text("range 1—2") == "range 1-2"
    assert "`" not in normalize_text("code ```py\nprint(1)\n``` end")


# --------------------------------------------------------------------------- #
# Unit: final answer, answer unit, classify, level, title case
# --------------------------------------------------------------------------- #


def test_ensure_inline_answer_wraps_and_downconverts():
    assert ensure_inline_answer(r"\frac{C_{A0}^2}{\omega L_0}") == r"$\frac{C_{A0}^2}{\omega L_0}$"
    assert ensure_inline_answer("$$0.1779$$") == "$0.1779$"
    assert ensure_inline_answer("$205$") == "$205$"


def test_answer_unit_negative_powers():
    assert normalize_answer_unit("cm^3/s") == "cm^3 s^-1"
    assert normalize_answer_unit("m/s^2") == "m s^-2"
    assert normalize_answer_unit("kg m^2 s^-1") == "kg m^2 s^-1"  # already fine
    assert normalize_answer_unit("") == ""


def test_classify_question_type():
    assert classify_question_type(r"$\frac{C_{A0}^2}{\omega L_0}$", "essay-style") == "latex_formula"
    assert classify_question_type(r"$2.0 \times 10^{-26}$", "numerical") == "numerical"
    assert classify_question_type("$205$", "essay-style") == "numerical"
    assert classify_question_type("$B$", "mcq") == "mcq"


def test_coerce_level_and_title_case():
    assert coerce_level_name("Doctorate") == "Graduate"
    assert coerce_level_name("PhD") == "Graduate"
    assert coerce_level_name("undergraduate") == "Undergraduate"
    assert title_case_points(["Magnetoacoustic waves", "WKB approximation"]) == \
        ["Magnetoacoustic Waves", "WKB Approximation"]
    assert len(title_case_points(["a", "b", "c", "d", "e", "f"])) == 5  # capped at 5


# --------------------------------------------------------------------------- #
# Integration: the example's defects are fixed at emit time
# --------------------------------------------------------------------------- #


def _example_like_qexam() -> QuestionExam:
    qa = AlibabaQA(
        level="Graduate",
        disciplines=["Physics", "Plasma Physics"],
        key_points=["Magnetoacoustic waves", "WKB approximation"],
        question=(
            r"A wave with $B(r) = B_0 r / L_0$ moves inward toward ($r=0$); "
            r"the speed is $C_A(r) = C_{A0} (r/L_0)$."
        ),
        question_type="latex_formula",
        solution_process="Step 1: define $s = r/L_0$.",
        final_answer=r"\frac{C_{A0}^2}{\omega L_0}",   # NOTE: bare, no $...$
        answer_unit="",
        gt_value=1.0,
        gt_unit="",
    )
    trials = [TrialResult(trial_index=i, role="qwen", slug="qwen/qwen3.7-max",
                          raw_text="x", correct=False, stumped=True) for i in range(5)]
    qwen = ModelExam.from_trials("qwen", "qwen/qwen3.7-max", trials)
    qwen.stumped_count = 5
    return QuestionExam(qa=qa, qwen=qwen, examined=True)


def test_emit_fixes_example_defects():
    obj = build_template_object(
        _example_like_qexam(),
        ideal_response_md="## Setup\n$B(r) = B_0 r / L_0$",
        case_id="case_x",
        # simulate the opus-enrich lane handing back the off-spec 'essay-style' tag
        tags={"knowledge_points": ["Magnetoacoustic waves", "Weakly nonlinear steepening",
                                   "WKB approximation"],
              "discipline": "Physics, Plasma Physics",
              "question_type": "essay-style"},
    )
    # final_answer now inline $...$
    assert obj["final_answer"] == r"$\frac{C_{A0}^2}{\omega L_0}$"
    # question_type coerced off 'essay-style' to a spec value
    assert obj["question_type"] == "latex_formula"
    # slash fractions in the question were rewritten to \frac, '=' spaced
    assert r"\frac{r}{L_0}" in obj["input_text"]
    assert "$r = 0$" in obj["input_text"]
    assert " / " not in obj["input_text"]
    # key points Title-Cased
    assert obj["knowledge_points"] == ["Magnetoacoustic Waves", "Weakly Nonlinear Steepening",
                                       "WKB Approximation"]
    # level stays in the allowed vocabulary
    assert obj["level"]["name"] == "Graduate"
    # the whole object now passes the deliverable validator with no ERRORs
    errors = [v for v in validate_template_object(obj) if v.severity == "error"]
    assert errors == [], f"unexpected errors: {[str(e) for e in errors]}"


def test_validate_template_object_flags_bad_object():
    bad = {
        "input_text": r"ratio $a/b$ and \(x\)",
        "solution_process": "no steps here",
        "final_answer": r"\frac{1}{2}",          # missing $...$
        "question_type": "essay-style",          # not in enum
        "level": {"name": "Doctorate"},          # not in vocab
        "knowledge_points": ["one point"],       # < 3
        "answer_unit": "erg",                    # non-SI
    }
    codes = {v.code.split("@")[0] for v in validate_template_object(bad)}
    assert "A14_inline_answer" in codes
    assert "QTYPE_enum" in codes
    assert "A4_non_si_unit" in codes
    assert "B4_slash_fraction" in codes
    assert "B1_paren_delim" in codes


# --------------------------------------------------------------------------- #
# Integration: set-level question-type mix audit
# --------------------------------------------------------------------------- #


def test_audit_question_type_mix(tmp_path: Path):
    unified = tmp_path / "stumped_v1.json"
    rows = ([{"question_type": "numerical"}] * 6
            + [{"question_type": "latex_formula"}] * 1
            + [{"question_type": "mcq"}] * 3)
    unified.write_text(json.dumps(rows), encoding="utf-8")
    rep = audit_question_type_mix(unified)
    assert rep["n"] == 10
    assert rep["pct_mcq"] == 30.0 and rep["mcq_under_40"] is True
    assert rep["pct_numerical_formula"] == 70.0 and rep["numerical_over_60"] is True
    assert rep["issues"] == []

    # now make MCQ exceed 40%
    rows2 = [{"question_type": "mcq"}] * 5 + [{"question_type": "numerical"}] * 5
    unified.write_text(json.dumps(rows2), encoding="utf-8")
    rep2 = audit_question_type_mix(unified)
    assert rep2["mcq_under_40"] is False
    assert rep2["issues"]
