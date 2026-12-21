"""Offline test of the submission package.

`submission.md` carries every validated Q&A pair in full (all Alibaba fields +
numbered solution + final answer) plus its stumping-evidence table, and is
regenerable from `results.json` via `render_submission` (no re-examination).
"""

from __future__ import annotations

from pathlib import Path

from alibaba_physics.pipeline import run_case
from alibaba_physics.report import render_submission

_REPO_ROOT = Path(__file__).resolve().parents[2]
_CASE_DIR = (
    _REPO_ROOT
    / "data" / "rlvr_physics" / "factory" / "case_2_seeds" / "case_2_seeds_case_1"
)


def test_submission_md_full_and_regenerable(tmp_path) -> None:
    result = run_case(
        case_dir=_CASE_DIR, out_dir=tmp_path,
        examine=True, mock=True, trials=5, max_workers=1,
    )
    sub = Path(result.artifacts["submission"])
    assert sub.exists()
    text = sub.read_text(encoding="utf-8")

    # Full Q&A submission fields + the stumping proof must be present.
    for marker in (
        "Submission Package", "Level:", "Key Points:", "Question",
        "Solution Process", "Final Answer:", "Answer Unit:",
        "Model-stumping verification",
    ):
        assert marker in text, marker
    # The demo engineers 3 of 4 questions to validate.
    assert text.count("## Submission ") == 3

    # Regenerate from results.json into a fresh dir -> identical submission body.
    out2 = tmp_path / "regen"
    arts = render_submission(result.artifacts["results"], out2)
    regen = Path(arts["submission"]).read_text(encoding="utf-8")
    assert regen == text
