"""Offline tests for the case-splitting orchestrator on the case_3 example.

No network. The orchestrator carves a multi-question Tracer case into N
standalone single-question case directories, then (build-only / mock) drives the
existing pipeline per directory. All assertions are exercised against the real
``case_3_seeds_case_1`` bundle so the robust (heading-independent) question-block
finder is genuinely tested — case_3's heading "Reference quantities to enter"
is NOT recognized by ``decompose``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from alibaba_physics.orchestrator import run_orchestration, split_case

_REPO_ROOT = Path(__file__).resolve().parents[2]
_CASE_DIR = (
    _REPO_ROOT
    / "data" / "rlvr_physics" / "factory" / "case_3_seeds" / "case_3_seeds_case_1"
)
_PROMPT = _CASE_DIR / "prompt.md"
_IDEAL = _CASE_DIR / "ideal_response.md"

# Start-of-line numbered marker (same family as decompose._split_numbered_parts).
_MARKER_RE = re.compile(r"(?m)^[ \t]*\d+[.)]\s+")

# Per-step expected (func_name, value) for the 5 kept questions.
_EXPECTED_STEPS = [
    ("moment_of_inertia_thin_rod", 0.0099609375),
    ("moment_of_inertia_solid_cylinder", 468562.5),
    ("moment_of_inertia_solid_sphere", 374850.0),
    ("parallel_axis_theorem", 0.039843712499999996),
    ("rotational_kinetic_energy_basic", 1.5078886109999996),
]

# Distinctive QUESTION-WORDING phrases (not bench-log body descriptions), one per
# kept question, used for the cross-isolation assertions.
_DISTINCTIVE = [
    "rotational inertia of the thin rod",
    "rotational inertia of the solid cylinder",
    "rotational inertia of the solid sphere",
    "offset mounting axis",
    "rotational kinetic energy",
]


def _count_markers(text: str) -> int:
    return len(_MARKER_RE.findall(text))


@pytest.fixture()
def split_dirs(tmp_path):
    assert _CASE_DIR.exists(), f"example case dir missing: {_CASE_DIR}"
    return split_case(_PROMPT, _IDEAL, out_root=tmp_path)


# --------------------------------------------------------------------------- #
# split_case structure
# --------------------------------------------------------------------------- #


def test_split_returns_five_sequential_dirs(split_dirs):
    assert len(split_dirs) == 5
    names = [d.name for d in split_dirs]
    assert names == [
        "case_3_seeds_case_2_1",
        "case_3_seeds_case_1_2",
        "case_3_seeds_case_1_3",
        "case_3_seeds_case_1_4",
        "case_3_seeds_case_1_5",
    ]
    for d in split_dirs:
        assert (d / "prompt.md").exists()
        assert (d / "ideal_response.md").exists()
        assert (d / "ground_truth.json").exists()


def test_each_prompt_has_exactly_one_numbered_question(split_dirs):
    for d in split_dirs:
        text = (d / "prompt.md").read_text(encoding="utf-8")
        assert _count_markers(text) == 1, f"{d.name} should have exactly one '<n>. ' marker"
        # The single question is renumbered to 1.
        assert re.search(r"(?m)^[ \t]*1[.)]\s+", text)


def test_cross_isolation_question_wording(split_dirs):
    """Each prompt carries ONLY its own question wording; sibling question wording
    is absent (the shared bench log is still present in all)."""
    for i, d in enumerate(split_dirs):
        text = (d / "prompt.md").read_text(encoding="utf-8")
        # The kept question's distinctive phrase is present.
        assert _DISTINCTIVE[i] in text, f"{d.name} missing its own phrase {_DISTINCTIVE[i]!r}"
        # Every sibling question's distinctive phrase is absent.
        for j, phrase in enumerate(_DISTINCTIVE):
            if j == i:
                continue
            assert phrase not in text, (
                f"{d.name} unexpectedly contains sibling phrase {phrase!r}"
            )


def test_rod_prompt_excludes_cylinder_and_sphere_questions(split_dirs):
    """Explicit case of the cross-isolation: the _1 (rod) prompt asks the rod
    question and does NOT contain the cylinder or sphere question wording."""
    p1 = (split_dirs[0] / "prompt.md").read_text(encoding="utf-8")
    assert "rotational inertia of the thin rod" in p1
    assert "rotational inertia of the solid cylinder" not in p1
    assert "rotational inertia of the solid sphere" not in p1


def test_ground_truth_is_single_step_with_correct_values(split_dirs):
    for d, (func, value) in zip(split_dirs, _EXPECTED_STEPS):
        gt = json.loads((d / "ground_truth.json").read_text(encoding="utf-8"))
        assert gt["n_steps"] == 1
        assert len(gt["steps"]) == 1
        step = gt["steps"][0]
        assert step["func_name"] == func
        assert step["output_gt"]["value"] == pytest.approx(value, rel=1e-12)
        # case_id is suffixed with the sequential index.
        assert gt["case_id"] == d.name


def test_ke_value_is_approx(split_dirs):
    gt = json.loads((split_dirs[4] / "ground_truth.json").read_text(encoding="utf-8"))
    assert gt["steps"][0]["func_name"] == "rotational_kinetic_energy_basic"
    assert gt["steps"][0]["output_gt"]["value"] == pytest.approx(1.5078886, rel=1e-6)


def test_ideal_keeps_declaration_prefix_and_renumbers_part(split_dirs):
    for d in split_dirs:
        text = (d / "ideal_response.md").read_text(encoding="utf-8")
        # Shared Declaration prefix is preserved verbatim.
        assert "Declaration" in text
        assert "Reference frame" in text
        # The kept part is renumbered to Part 1; sibling part headings are gone.
        assert "Part 1" in text
        assert "Part 2" not in text
        assert "Part 3" not in text
        assert "Part 4" not in text
        assert "Part 5" not in text


def test_figures_copied_into_each_dir(split_dirs):
    for d in split_dirs:
        assert (d / "figures").is_dir(), f"{d.name} should have a copied figures/ dir"


def test_prompt_preserves_figure_reference(split_dirs):
    # case_3's numbered block is followed by a figure reference (the suffix).
    p1 = (split_dirs[0] / "prompt.md").read_text(encoding="utf-8")
    assert "![Figure 1]" in p1


# --------------------------------------------------------------------------- #
# run_orchestration: build-only and mock
# --------------------------------------------------------------------------- #


def test_run_orchestration_build_only(tmp_path):
    summary = run_orchestration(_PROMPT, _IDEAL, mode="build-only", out_root=tmp_path)
    assert summary["case_id"] == "case_3_seeds_case_1"
    assert summary["mode"] == "build-only"
    assert len(summary["dirs"]) == 5

    for r in summary["results"]:
        d = Path(r["dir"])
        # Exactly one authored question per split dir.
        assert r["n_questions"] == 1
        assert r["examined"] is False
        # build-only writes the single authored Q&A to rejected.jsonl (the
        # stumping gate cannot accept anything without examination).
        accepted = (d / "accepted.jsonl").read_text(encoding="utf-8").strip()
        assert accepted == ""
        rejected_lines = [
            ln for ln in (d / "rejected.jsonl").read_text(encoding="utf-8").splitlines()
            if ln.strip()
        ]
        assert len(rejected_lines) == 1
        row = json.loads(rejected_lines[0])
        # Exact Alibaba field names.
        for key in ("Level", "Question", "Final Answer", "Answer Unit"):
            assert key in row
        # Per-dir artifacts written.
        assert (d / "results.json").exists()
        assert (d / "report.md").exists()
        assert (d / "submission.md").exists()


def test_run_orchestration_build_only_final_answers(tmp_path):
    """The authored Final Answer per dir reflects that step's frozen GT."""
    summary = run_orchestration(_PROMPT, _IDEAL, mode="build-only", out_root=tmp_path)
    # _2 (solid cylinder) GT is 468562.5 -> rendered in scientific notation.
    d2 = Path(summary["dirs"][1])
    row = json.loads(
        [ln for ln in (d2 / "rejected.jsonl").read_text(encoding="utf-8").splitlines()
         if ln.strip()][0]
    )
    assert "Answer Unit" in row and row["Answer Unit"] == "kg*m^2"
    # The final answer encodes 4.68...e5 (mantissa 4.68 present).
    assert "4.68" in row["Final Answer"]


def test_run_orchestration_split_only(tmp_path):
    summary = run_orchestration(_PROMPT, _IDEAL, mode="split-only", out_root=tmp_path)
    assert len(summary["dirs"]) == 5
    # split-only does not run the pipeline: no accepted/rejected artifacts.
    for d in summary["dirs"]:
        assert not (Path(d) / "rejected.jsonl").exists()


def test_run_orchestration_mock(tmp_path):
    summary = run_orchestration(
        _PROMPT, _IDEAL, mode="mock", out_root=tmp_path, trials=5, max_workers=2
    )
    assert len(summary["dirs"]) == 5
    for r in summary["results"]:
        d = Path(r["dir"])
        assert r["examined"] is True
        # mock examination writes results.json per dir.
        assert (d / "results.json").exists()
        data = json.loads((d / "results.json").read_text(encoding="utf-8"))
        assert data["n_questions"] == 1


# --------------------------------------------------------------------------- #
# all_questions toggle
# --------------------------------------------------------------------------- #


def test_all_questions_keeps_all_five(tmp_path):
    # case_3 has no bool/recall steps, so all_questions=True yields the same 5.
    dirs = split_case(_PROMPT, _IDEAL, out_root=tmp_path, all_questions=True)
    assert len(dirs) == 5
