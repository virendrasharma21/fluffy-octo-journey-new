"""Tests for the LaTeX format pass guard, the -thinking model name, and prompt_id
alignment across the emitted artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from alibaba_physics.latexify import (
    content_preserved,
    content_words,
    numeric_values,
)
from alibaba_physics.report import write_outputs
from alibaba_physics.schema import AlibabaQA, ModelExam, QuestionExam, TrialResult
from alibaba_physics.template_export import _display_model_name, build_template_object


# --------------------------------------------------------------------------- #
# Content-preservation guard (format may change; content must not)
# --------------------------------------------------------------------------- #


def test_guard_accepts_pure_format_change():
    orig = "The flux is 6.797 × 10²⁶ m⁻³ s⁻¹ and the lifetime is 1.037 ns."
    new = (r"The flux is $6.797 \times 10^{26}\,\mathrm{m^{-3}\,s^{-1}}$ and the "
           r"lifetime is $1.037\,\mathrm{ns}$.")
    assert content_preserved(orig, new) is True


def test_guard_accepts_scientific_notation_reformat():
    assert content_preserved("use it below 1e-3 here", r"use it below $10^{-3}$ here")
    assert content_preserved("at or above 1e4 only", r"at or above $10^{4}$ only")


def test_guard_rejects_value_change():
    assert content_preserved("the ratio is 100", "the ratio is 101") is False
    assert content_preserved("magnitude 0.6271", "magnitude 0.6272") is False


def test_guard_rejects_word_change_or_addition():
    assert content_preserved("the radiant flux ratio", "the radiant brightness ratio") is False
    assert content_preserved("determine the flux", "determine the flux now please") is False
    assert content_preserved("energy and momentum", "energy or momentum") is False


def test_word_and_number_extractors():
    assert "flux" in content_words(r"the $\mathrm{flux}$ value")
    # LaTeX command names are NOT counted as prose words
    assert "frac" not in content_words(r"$\frac{a}{b}$ ratio")
    assert "mathrm" not in content_words(r"$\mathrm{m}$")
    # unicode + latex powers normalize to the same values
    assert numeric_values("6.797 × 10²⁶") == numeric_values(r"6.797 \times 10^{26}")


# --------------------------------------------------------------------------- #
# #3 — model name -thinking suffix when reasoning_effort == high
# --------------------------------------------------------------------------- #


def test_display_model_name():
    assert _display_model_name("qwen/qwen3.7-max", "high") == "qwen/qwen3.7-max-thinking"
    assert _display_model_name("qwen/qwen3.7-max", "") == "qwen/qwen3.7-max"
    assert _display_model_name("qwen/qwen3.7-max", "low") == "qwen/qwen3.7-max"
    # already-thinking slug is untouched
    assert _display_model_name("qwen/qwen3.7-max-thinking", "high") == "qwen/qwen3.7-max-thinking"


def _qexam(*, effort: str = "high", case_unit: str = "") -> QuestionExam:
    qa = AlibabaQA(
        level="Graduate", disciplines=["Physics"],
        key_points=["Pogson Magnitude Ratio", "Model Evaluation", "Parameter Substitution"],
        question="Compute the flux ratio.", question_type="numerical",
        solution_process="Step 1: terse.", final_answer="$0.6233$",
        answer_unit=case_unit, gt_value=0.6233, gt_unit=case_unit,
    )
    trials = [TrialResult(trial_index=i, role="qwen", slug="qwen/qwen3.7-max",
                          reasoning_effort=effort, raw_text=f"ans {i}",
                          correct=False, stumped=True) for i in range(5)]
    qwen = ModelExam.from_trials("qwen", "qwen/qwen3.7-max", trials)
    qwen.stumped_count = 5
    return QuestionExam(qa=qa, qwen=qwen, examined=True)


def test_template_model_response_name_is_thinking():
    obj = build_template_object(_qexam(effort="high"), ideal_response_md="## A\nx",
                                case_id="case_z")
    names = {m["model"]["name"] for m in obj["model_response"]}
    assert names == {"qwen/qwen3.7-max-thinking"}


def test_template_model_response_name_plain_when_not_high():
    obj = build_template_object(_qexam(effort=""), ideal_response_md="## A\nx",
                                case_id="case_z")
    names = {m["model"]["name"] for m in obj["model_response"]}
    assert names == {"qwen/qwen3.7-max"}


# --------------------------------------------------------------------------- #
# #1 — prompt_id present across results.json / samples / accepted-rejected
# --------------------------------------------------------------------------- #


def test_case_id_in_all_artifacts(tmp_path: Path):
    arts = write_outputs([_qexam()], tmp_path, case_id="case_z_1", examined=True)

    results = json.loads(Path(arts["results"]).read_text(encoding="utf-8"))
    assert results["case_id"] == "case_z_1" and "prompt_id" not in results

    samples = [json.loads(l) for l in Path(arts["samples"]).read_text(encoding="utf-8").splitlines() if l.strip()]
    assert samples and all(r["case_id"] == "case_z_1" for r in samples)

    # the case did not stump (stumped_count=5 but examined w/ no frontier) -> rejected
    rej = Path(arts["rejected"]).read_text(encoding="utf-8").splitlines()
    acc = Path(arts["accepted"]).read_text(encoding="utf-8").splitlines()
    for line in [l for l in rej + acc if l.strip()]:
        assert json.loads(line)["case_id"] == "case_z_1"

    # the per-case template carries case_id
    tpl = json.loads(Path(arts["template"]).read_text(encoding="utf-8"))[0]
    assert tpl["case_id"] == "case_z_1"
