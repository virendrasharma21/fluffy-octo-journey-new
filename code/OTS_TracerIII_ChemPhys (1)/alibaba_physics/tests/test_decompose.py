"""Tests for the RLVR -> SubQuestion decomposer on the example case."""

from __future__ import annotations

from pathlib import Path

import pytest

from alibaba_physics.decompose import decompose

# Repo root = three levels up from this test file (…/tests/test_x.py).
_REPO_ROOT = Path(__file__).resolve().parents[2]
_CASE_DIR = (
    _REPO_ROOT
    / "data" / "rlvr_physics" / "factory" / "case_2_seeds" / "case_2_seeds_case_1"
)

# Expected kept functions (recall step + bool step dropped).
_EXPECTED_FUNCS = [
    "alpha_s_three_loop_rg_ode",
    "lambda_qcd_from_rg_ode",
    "qcd_running_coupling_one_loop",
    "qcd_running_coupling_two_loop",
]

# Expected frozen GT values.  These mirror ``ground_truth.json`` verbatim (the
# authoritative frozen GT — CLAUDE.md invariant 1), cross-confirmed by the
# numbers stated in ideal_response.md (Q3 Λ = 0.0873916 GeV, Q4 α_s = 0.4251968).
_EXPECTED_GT = {
    "alpha_s_three_loop_rg_ode": (0.1779117049529594, ""),
    "lambda_qcd_from_rg_ode": (0.08737916136043651, "GeV"),
    "qcd_running_coupling_one_loop": (0.4251968393072624, ""),
    "qcd_running_coupling_two_loop": (0.17764195274103062, ""),
}


@pytest.fixture(scope="module")
def subs():
    assert _CASE_DIR.exists(), f"example case dir missing: {_CASE_DIR}"
    return decompose(
        _CASE_DIR / "prompt.md",
        _CASE_DIR / "ideal_response.md",
        _CASE_DIR / "ground_truth.json",
    )


def test_keeps_exactly_four(subs):
    assert len(subs) == 4


def test_keeps_expected_func_names(subs):
    assert [s.source_func_name for s in subs] == _EXPECTED_FUNCS


def test_drops_recall_and_bool(subs):
    names = {s.source_func_name for s in subs}
    assert "strong_coupling_at_mz" not in names  # pure recall (literal constant)
    assert "asymptotic_freedom_condition" not in names  # bool output


def test_gt_values_and_units(subs):
    for s in subs:
        expected_val, expected_unit = _EXPECTED_GT[s.source_func_name]
        assert s.gt_value == pytest.approx(expected_val, rel=1e-15)
        assert s.gt_unit == expected_unit


def test_all_kept_are_decimals(subs):
    for s in subs:
        assert s.gt_kind == "decimal"


def test_index_is_one_based_and_sequential(subs):
    assert [s.index for s in subs] == [1, 2, 3, 4]


def test_shared_givens_extracted(subs):
    g = subs[0].shared_givens
    assert g, "shared givens should be non-empty"
    # the raw conventions block should be captured
    assert "_text" in g
    assert "91.1876" in g["_text"]  # Z-pole anchor scale present


def test_accepts_raw_dict_ground_truth(subs):
    # decompose should also accept a parsed dict for ground_truth
    import json

    gt = json.loads((_CASE_DIR / "ground_truth.json").read_text(encoding="utf-8"))
    subs2 = decompose(
        (_CASE_DIR / "prompt.md").read_text(encoding="utf-8"),
        (_CASE_DIR / "ideal_response.md").read_text(encoding="utf-8"),
        gt,
    )
    assert [s.source_func_name for s in subs2] == _EXPECTED_FUNCS
