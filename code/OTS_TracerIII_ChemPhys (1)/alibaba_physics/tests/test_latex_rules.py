"""Tests for LaTeX + Alibaba structural rule validation."""

from __future__ import annotations

from alibaba_physics.latex_rules import _to_title_case, validate_alibaba, validate_latex
from alibaba_physics.schema import AlibabaQA


def _codes(violations):
    return {v.code.split("@")[0] for v in violations}


def test_flag_slash_fraction():
    v = validate_latex(r"The ratio is $a/b$ here.")
    assert "B4_slash_fraction" in _codes(v)


def test_flag_paren_delimiters():
    v = validate_latex(r"Inline \(x + y\) is wrong.")
    assert "B1_paren_delim" in _codes(v)


def test_flag_bracket_delimiters():
    v = validate_latex(r"Display \[x + y\] is wrong.")
    assert "B2_bracket_delim" in _codes(v)


def test_flag_missing_mathrm_unit():
    v = validate_latex("The length is 3 m in this case.")
    assert "B3_unit_mathrm" in _codes(v)


def test_flag_fenced_code():
    v = validate_latex("Here is code:\n```\nprint(1)\n```\n")
    assert "B7_fenced_code" in _codes(v)


def test_flag_em_dash():
    v = validate_latex("This is a range 1—2 with an em dash.")
    assert "B6_em_dash" in _codes(v)


def test_clean_latex_passes():
    clean = r"The energy is $E = mc^2$ and the speed is $9.8\,\mathrm{m\,s^{-2}}$."
    v = validate_latex(clean)
    errors = [x for x in v if x.severity == "error"]
    assert errors == []


def _good_qa(**overrides) -> AlibabaQA:
    base = dict(
        level="Graduate",
        disciplines=["Physics", "Particle Physics"],
        key_points=["Strong Coupling Constant", "Three-Loop Running", "QCD Scale Parameter"],
        question=(
            r"Given the reference coupling $\alpha_s = 0.1179$ at "
            r"$\mu = 91.1876\,\mathrm{GeV}$ with five fixed flavours, determine the "
            r"three-loop running coupling at $10\,\mathrm{GeV}$."
        ),
        question_type="numerical",
        options=None,
        solution_process=(
            "Step 1: Define the beta function. Step 2: Integrate the RG equation. "
            r"Step 3: Evaluate to get $0.1779$."
        ),
        final_answer="$0.1779$",
        answer_unit="",
        gt_value=0.1779117049529594,
        gt_unit="",
        gt_kind="decimal",
        compare_kind="scalar_tol",
        source_equation_id="eq:alpha-s-three-loop-rg-ode",
        source_func_name="alpha_s_three_loop_rg_ode",
    )
    base.update(overrides)
    return AlibabaQA(**base)


def test_compliant_qa_has_no_errors():
    qa = _good_qa()
    errors = [v for v in validate_alibaba(qa) if v.severity == "error"]
    assert errors == [], f"unexpected errors: {[str(e) for e in errors]}"


def test_multipart_question_flagged():
    qa = _good_qa(
        question=(
            r"(a) Determine $\alpha_s$ at $10\,\mathrm{GeV}$. "
            r"(b) Also find the QCD scale $\Lambda$."
        )
    )
    codes = _codes(validate_alibaba(qa))
    assert "A1_multi_question" in codes


def test_proof_question_flagged():
    qa = _good_qa(question=r"Prove that the theory is asymptotically free for $n_f = 5$.")
    codes = _codes(validate_alibaba(qa))
    assert "A12_forbidden_ask" in codes


def test_long_final_answer_flagged():
    long_ans = "$" + "1" * 60 + "$"
    qa = _good_qa(final_answer=long_ans)
    codes = _codes(validate_alibaba(qa))
    assert "A3_answer_len" in codes


def test_display_final_answer_flagged():
    qa = _good_qa(final_answer="$$0.1779$$")
    codes = _codes(validate_alibaba(qa))
    assert "A14_display_answer" in codes or "A14_inline_answer" in codes


def test_external_reference_flagged():
    qa = _good_qa(question=r"Using the table below, find $\alpha_s$ at $10\,\mathrm{GeV}$.")
    codes = _codes(validate_alibaba(qa))
    assert "A6_external_ref" in codes


def test_non_si_unit_flagged():
    qa = _good_qa(
        question=r"Find the energy in erg given $E = mc^2$ with the stated mass.",
        answer_unit="erg",
    )
    codes = _codes(validate_alibaba(qa))
    assert "A4_non_si_unit" in codes


def test_title_case_preserves_single_letter_at_end():
    # Trailing single-letter physics labels (A, B, Q, c) keep their case.
    assert _to_title_case("Theory Of Group A") == "Theory of Group A"
    assert _to_title_case("Vector A Field") == "Vector A Field"
    assert _to_title_case("Speed of Light c") == "Speed of Light c"


def test_title_case_is_idempotent():
    for s in ("Theory of Group A", "Strong Coupling Constant", "Speed of Light c"):
        assert _to_title_case(_to_title_case(s)) == _to_title_case(s)


def test_key_point_with_single_letter_label_not_flagged():
    # A canonical key point ending in a single-letter label must not raise
    # KP_title_case (it equals its own title-cased form).
    qa = _good_qa(
        key_points=["Strong Coupling Constant", "Three-Loop Running", "Gauge Group A"]
    )
    codes = _codes(validate_alibaba(qa))
    assert "KP_title_case" not in codes
