"""Offline end-to-end test of the ``--mock`` demo path.

``run_case(..., mock=True, examine=True)`` must build a GT-aware synthetic client
and produce a realistic mix: the first sub-question is rejected by the stumping
gate; the rest validate (Qwen stumped, Gemini solves) and land in accepted.jsonl.
No network.
"""

from __future__ import annotations

import json
from pathlib import Path

from alibaba_physics.pipeline import run_case

_REPO_ROOT = Path(__file__).resolve().parents[2]
_CASE_DIR = (
    _REPO_ROOT
    / "data" / "rlvr_physics" / "factory" / "case_2_seeds" / "case_2_seeds_case_1"
)


def test_mock_examine_produces_successes(tmp_path) -> None:
    result = run_case(
        case_dir=_CASE_DIR, out_dir=tmp_path,
        examine=True, mock=True, trials=5, max_workers=1,
    )
    assert result.examined is True
    assert len(result.qas) == 4

    # Engineered demo: question 0 rejected (Qwen not stumped), the other 3 succeed.
    assert result.exams[0].qwen_stumped_gate is False
    assert result.exams[0].success is False
    for q in result.exams[1:]:
        assert q.qwen_stumped_gate is True
        assert q.solvable_by == "gemini"
        assert q.success is True

    n_success = sum(1 for q in result.exams if q.success)
    assert n_success == 3

    # accepted.jsonl holds exactly the 3 successes, as valid Alibaba rows.
    accepted = [
        ln for ln in
        Path(result.artifacts["accepted"]).read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    assert len(accepted) == 3
    row = json.loads(accepted[0])
    for key in ("Level", "Question", "Final Answer", "Answer Unit", "Key Points"):
        assert key in row


def test_mock_concurrent_counts_order_independent(tmp_path) -> None:
    # With the default thread pool, right/wrong COUNTS (not order) drive grading,
    # so the outcome is identical to the single-worker run above.
    result = run_case(
        case_dir=_CASE_DIR, out_dir=tmp_path,
        examine=True, mock=True, trials=5,
    )
    assert sum(1 for q in result.exams if q.success) == 3
