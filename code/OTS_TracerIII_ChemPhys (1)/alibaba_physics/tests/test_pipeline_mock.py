"""End-to-end offline pipeline test on the example case using MockClient.

No network. Uses the REAL ground-truth values so grading is genuinely exercised:
Qwen gets 2 correct + 3 wrong (stumped), Gemini gets 4 correct (solves) -> the
first question is a SUCCESS, and accepted.jsonl is non-empty.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from alibaba_physics import load_config
from alibaba_physics.author import author_question
from alibaba_physics.decompose import decompose
from alibaba_physics.examine import examine_question
from alibaba_physics.openrouter import MockClient
from alibaba_physics.report import matrix_table, results_table, write_outputs

_REPO_ROOT = Path(__file__).resolve().parents[2]
_CASE_DIR = (
    _REPO_ROOT
    / "data" / "rlvr_physics" / "factory" / "case_2_seeds" / "case_2_seeds_case_1"
)

# Real GT for the first kept sub-question (alpha_s_three_loop_rg_ode).
_GT_FIRST = 0.1779117049529594


def _build_mock(cfg) -> MockClient:
    mc = MockClient(cfg)
    # Qwen: 3 wrong (well outside 1%) + 2 correct (within 1%) -> 40% acc, stumped.
    mc.queue_role_responses(
        "qwen",
        [
            r"After my reasoning, Final Answer: $0.150$",   # wrong (~15.7% off)
            r"After my reasoning, Final Answer: $0.200$",   # wrong (~12.4% off)
            r"After my reasoning, Final Answer: $0.160$",   # wrong (~10.1% off)
            rf"After my reasoning, Final Answer: $0.1779$",  # correct (~0.007% off)
            rf"After my reasoning, Final Answer: $0.17791$", # correct
        ],
    )
    # Gemini: 4 correct + 1 wrong -> 80% acc, solves (>= 3/5).
    mc.queue_role_responses(
        "gemini",
        [
            r"Final Answer: $0.1779$",
            r"Final Answer: $0.17791$",
            r"Final Answer: $0.177912$",
            r"Final Answer: $0.300$",   # wrong
            r"Final Answer: $0.1779117$",
        ],
    )
    return mc


def test_end_to_end_success(tmp_path):
    assert _CASE_DIR.exists(), f"example case dir missing: {_CASE_DIR}"
    cfg = load_config()

    subs = decompose(
        _CASE_DIR / "prompt.md",
        _CASE_DIR / "ideal_response.md",
        _CASE_DIR / "ground_truth.json",
    )
    assert len(subs) == 4
    assert subs[0].gt_value == pytest.approx(_GT_FIRST, rel=1e-15)

    # Author the first question deterministically (no authoring client needed).
    qa = author_question(subs[0], client=None)
    assert qa.gt_value == pytest.approx(_GT_FIRST, rel=1e-15)
    assert qa.final_answer.startswith("$") and qa.final_answer.endswith("$")

    mc = _build_mock(cfg)
    qexam = examine_question(qa, mc, trials=5, max_workers=1)

    # Qwen stumped (3/5 wrong -> 40% accuracy), Gemini solves (80%).
    assert qexam.qwen is not None
    assert qexam.qwen.correct_count == 2
    assert qexam.qwen.stumped_count == 3
    assert qexam.qwen.accuracy_pct == pytest.approx(40.0)
    assert qexam.qwen_stumped_gate is True
    assert "gemini" in qexam.others
    assert qexam.others["gemini"].correct_count == 4
    assert qexam.solvable_by == "gemini"
    assert qexam.success is True

    # chatgpt should NOT have been consulted (gemini already passed).
    assert "chatgpt" not in qexam.others

    # Tables render.
    tbl = results_table([qexam])
    assert "qwen" in tbl and "gemini" in tbl
    mtx = matrix_table([qexam])
    assert "YES" in mtx

    # Write artifacts and confirm accepted.jsonl is non-empty + valid Alibaba row.
    artifacts = write_outputs([qexam], tmp_path, case_id=qa.source_func_name, examined=True)
    accepted = Path(artifacts["accepted"])
    assert accepted.exists()
    lines = [ln for ln in accepted.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) == 1
    row = json.loads(lines[0])
    # Exact Alibaba field names present.
    for key in ("Level", "Disciplines", "Key Points", "Question", "Question Type",
                "Solution Process", "Final Answer", "Answer Unit"):
        assert key in row
    assert row["Final Answer"] == qa.final_answer

    # report.md exists and mentions the success criterion.
    report = Path(artifacts["report"]).read_text(encoding="utf-8")
    assert "Success" in report
    assert Path(artifacts["results"]).exists()


def test_qwen_not_stumped_skips_frontier(tmp_path):
    """If Qwen solves >= 3/5, the question fails and frontier models aren't run."""
    cfg = load_config()
    subs = decompose(
        _CASE_DIR / "prompt.md",
        _CASE_DIR / "ideal_response.md",
        _CASE_DIR / "ground_truth.json",
    )
    qa = author_question(subs[0], client=None)

    mc = MockClient(cfg)
    # Qwen 4/5 correct -> not stumped.
    mc.queue_role_responses(
        "qwen",
        [r"Final Answer: $0.1779$"] * 4 + [r"Final Answer: $0.99$"],
    )
    qexam = examine_question(qa, mc, trials=5, max_workers=1)
    assert qexam.qwen.correct_count == 4
    assert qexam.qwen_stumped_gate is False
    assert qexam.others == {}  # frontier never consulted
    assert qexam.success is False


def test_build_only_rejects_everything(tmp_path):
    """Build-only (no examination) must not falsely accept any question."""
    from alibaba_physics.pipeline import run_case

    result = run_case(case_dir=_CASE_DIR, out_dir=tmp_path, examine=False)
    assert len(result.qas) == 4
    assert result.examined is False
    accepted = Path(result.artifacts["accepted"]).read_text(encoding="utf-8").strip()
    assert accepted == ""  # nothing accepted without passing the stumping gate
    rejected_lines = [
        ln for ln in
        Path(result.artifacts["rejected"]).read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    assert len(rejected_lines) == 4
