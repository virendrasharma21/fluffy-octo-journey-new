"""Tests for the labs template export + unified stumped_v1.json append."""

from __future__ import annotations

import json
from pathlib import Path

from alibaba_physics.schema import (
    AlibabaQA,
    ModelExam,
    QuestionExam,
    TrialResult,
)
from alibaba_physics.template_export import (
    append_case_from_folder,
    append_case_to_unified,
    build_template_object,
    write_template_file,
)

# The canonical reference template (key set must match what we emit).
_TEMPLATE = (
    Path(__file__).resolve().parents[2]
    / "alibaba_physics_examples" / "output_template" / "labs_phy_phase3_0015.json"
)


def _qexam(stumped: int, *, case_unit: str = "cm^3/s") -> QuestionExam:
    qa = AlibabaQA(
        level="Graduate",
        disciplines=["Physics"],
        key_points=["Thermal Relic Xsec"],
        question="Compute the thing.",
        question_type="numerical",
        solution_process="Step 1: terse.",
        final_answer="$2.0 \\times 10^{-26}$",
        answer_unit=case_unit,
        gt_value=2.0e-26,
        gt_unit=case_unit,
    )
    trials = [
        TrialResult(trial_index=i, role="qwen", slug="qwen/qwen3.7-max",
                    raw_text=f"answer {i}", correct=False, stumped=True)
        for i in range(5)
    ]
    qwen = ModelExam.from_trials("qwen", "qwen/qwen3.7-max", trials[:5])
    # Force the stumped_count the test wants.
    qwen.stumped_count = stumped
    return QuestionExam(qa=qa, qwen=qwen, qwen_stumped_gate=(stumped >= 3),
                        examined=True)


def test_template_object_key_parity_with_reference():
    obj = build_template_object(
        _qexam(5), ideal_response_md="## A\nbody\n## B\nmore", case_id="case_x_1"
    )
    if _TEMPLATE.exists():
        tpl = json.loads(_TEMPLATE.read_text(encoding="utf-8"))[0]
        # the id key is renamed prompt_id -> case_id; every other field must match.
        assert (set(obj) - {"case_id"}) == (set(tpl) - {"prompt_id"})
    assert obj["status"] == ""             # per directive (not "Submitted")
    assert obj["case_id"] == "case_x_1"
    assert obj["qwen_stumped"] == 5
    assert obj["breaks_model"] == "Yes"
    assert len(obj["model_response"]) == 5
    assert obj["solution_process"].lstrip().startswith("Step 1")


def test_solution_is_step_structured_even_without_headings():
    obj = build_template_object(
        _qexam(3), ideal_response_md="para one\n\npara two\n\npara three",
        case_id="c1",
    )
    sp = obj["solution_process"]
    assert sp.lstrip().startswith("Step 1")
    assert sp.count("Step ") >= 2
    # gold final answer must survive into the steps
    assert "2.0 \\times 10^{-26}" in sp


def test_append_create_then_append_then_dedup(tmp_path: Path):
    unified = tmp_path / "stumped_v1.json"

    o1 = build_template_object(_qexam(5), ideal_response_md="x", case_id="a")
    r1 = append_case_to_unified(unified, o1, case_id="a")
    assert r1 == {"action": "created", "id": 1, "total": 1}

    o2 = build_template_object(_qexam(4), ideal_response_md="y", case_id="b")
    r2 = append_case_to_unified(unified, o2, case_id="b")
    assert r2 == {"action": "appended", "id": 2, "total": 2}

    # element 1 untouched after the second append
    arr = json.loads(unified.read_text(encoding="utf-8"))
    assert [e["id"] for e in arr] == [1, 2]
    assert arr[0]["case_id"] == "a"

    # re-append "a" -> update in place, keep id=1, no duplicate
    r3 = append_case_to_unified(unified, o1, case_id="a")
    assert r3["action"] == "update" and r3["id"] == 1 and r3["total"] == 2


def test_append_from_folder_gates_on_min_stumped(tmp_path: Path):
    unified = tmp_path / "stumped_v1.json"

    # qualifying case -> per-folder file -> append
    yes_dir = tmp_path / "case_yes"
    write_template_file([_qexam(3)], yes_dir, case_id="case_yes",
                        ideal_response_md="## A\nbody")
    res = append_case_from_folder(yes_dir / "case_yes.json", unified, min_stumped=3)
    assert res is not None and res["action"] == "created" and res["id"] == 1

    # non-qualifying case (stumped 2 < 3) -> not appended
    no_dir = tmp_path / "case_no"
    write_template_file([_qexam(2)], no_dir, case_id="case_no",
                        ideal_response_md="## A\nbody")
    res2 = append_case_from_folder(no_dir / "case_no.json", unified, min_stumped=3)
    assert res2 is None
    assert len(json.loads(unified.read_text(encoding="utf-8"))) == 1
