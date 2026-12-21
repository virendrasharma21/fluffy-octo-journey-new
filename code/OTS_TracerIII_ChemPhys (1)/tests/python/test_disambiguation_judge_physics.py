"""Regression tests for the C24 disambiguation judge (+ rcgs §5d pins / `pinned_choices`).

The keyless STRUCTURAL asserts always run -- they confirm the C24 judge + repair rule
are wired into AUDIT_SYSTEM / FIX_SYSTEM and that `pinned_choices` is forwarded to the
judge and persisted. The LIVE behavioural asserts (C24 fires on an unpinned
magnitude-vs-signed case and is quiet once "magnitude" is pinned) call Opus via
`audit_case` and run ONLY when ANTHROPIC_API_KEY is set.
"""
import os
import sys
import json
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
for _p in (_REPO / "scripts", _REPO, _REPO / "python"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import generate_rlvr_cases_physics as g  # noqa: E402


# --------------------------------------------------------------------------- #
# Keyless: the C24 judge + repair + pinned_choices plumbing are present.
# --------------------------------------------------------------------------- #

def test_c24_directive_in_audit_system():
    a = g.AUDIT_SYSTEM
    assert "C24 -- DISAMBIGUATION" in a
    assert "pinned 1-to-1" in a
    # umbrella over the input/output analogues
    assert "C23" in a and "C14(d)" in a
    # non-disclosing rule + worked examples
    assert "report the magnitude" in a
    assert "include the colour factor C_F=4/3" in a
    # the anti-always-fail escape
    assert "cannot be pinned without disclosing" in a
    # check-count bumped (en-dash range)
    assert "(C1–C24)" in a


def test_c24_repair_rule_in_fix_system():
    f = g.FIX_SYSTEM
    assert "flags C24" in f
    assert "NON-DISCLOSING" in f
    assert "FORBIDDEN" in f  # repair must not over-disclose


def test_pinned_choices_wired():
    src = Path(g.__file__).read_text(encoding="utf-8")
    # forwarded to the judge inside audit_case AND persisted by write_factory_folder
    assert 'case_result.get("pinned_choices", [])' in src
    assert '"pinned_choices": case_result.get("pinned_choices"' in src


# --------------------------------------------------------------------------- #
# Live (Opus): behavioural -- gated on ANTHROPIC_API_KEY.
# --------------------------------------------------------------------------- #

_HAVE_KEY = bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())

_SCENARIO = (
    "## Critical-State Magnetization of a Type-II Superconducting Slab\n\n"
    "A hard type-II slab is zero-field-cooled, then a field parallel to its faces is ramped "
    "above the full-penetration field (the fully-penetrated critical state); edge effects "
    "negligible; a single characteristic J_c.\n\n"
    "### Given data\n- J_c = 2.791e10 A/m^2\n- Half-thickness a = 4.806e-5 m\n\n"
)
_IDEAL = ("For a Bean slab of half-thickness a, fully penetrated, the magnitude of the "
          "magnetization is M = J_c*a/2 = (2.791e10)(4.806e-5)/2 = 6.70677e5 A/m.")
_GT = {"steps": [{"equation_id": "bean_critical_state_magnetization",
                  "func_name": "bean_critical_state_magnetization",
                  "inputs_used": {"J_c": 2.791e10, "R_sample": 4.806e-5},
                  "input_units": {"J_c": "A/m^2", "R_sample": "m"},
                  "output": 670677.5, "output_units": "A/m", "tolerance": 0.001}]}
_RUBRIC = {"rubric_items": [{"item_id": "gt_001", "equation_id": "bean_critical_state_magnetization",
                             "check_type": "formula", "description": "magnetization magnitude",
                             "expected": 670677.5, "tolerance": 0.001, "units": "A/m"}]}


def _c24_fired(prompt_md, pinned):
    g._PHYS_CONSTANTS_STATE = True
    g._ROUND_ORDER_TO_STATE = True
    cr = {"ideal_response_md": _IDEAL}
    if pinned:
        cr["pinned_choices"] = [{"choice": "magnitude vs signed", "pin": "report the magnitude (positive)",
                                 "pin_type": "answer_form", "why_not_disclosing": "states the form, not the value"}]
    res = g.audit_case(prompt_md, _GT, _RUBRIC, case_result=cr)
    return any("C24" in (c if isinstance(c, str) else json.dumps(c))
               for c in res.get("critical_issues", []))


def test_c24_fires_on_unpinned_magnitude():
    if not _HAVE_KEY:
        import pytest
        pytest.skip("ANTHROPIC_API_KEY not set -- skipping live C24 audit")
    ask = "Determine the magnetization of the slab in its fully-penetrated critical state."
    assert _c24_fired(_SCENARIO + ask, pinned=False) is True


def test_c24_quiet_when_magnitude_pinned():
    if not _HAVE_KEY:
        import pytest
        pytest.skip("ANTHROPIC_API_KEY not set -- skipping live C24 audit")
    ask = ("Determine the magnitude of the magnetization of the slab in its fully-penetrated "
           "critical state (report a single positive value).")
    assert _c24_fired(_SCENARIO + ask, pinned=True) is False
