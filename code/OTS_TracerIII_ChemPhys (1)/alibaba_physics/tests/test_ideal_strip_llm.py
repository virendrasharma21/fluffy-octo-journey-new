"""Tests for the LLM variant of the ideal-response declaration strip
(:func:`alibaba_physics.prompt_rephrase.strip_ideal_declaration_llm`).

The LLM is mocked (no key / network needed): we patch
``alibaba_physics.template_export._call_opus`` — the function the strip imports lazily.
The LLM variant drops a declaration/assumptions preamble EVEN when it carries
regime/justification numbers (which the deterministic pass refuses), while remaining
incapable of altering the gold worked solution: the model returns section INDICES + the
numbers it removes, and code keeps survivors byte-for-byte under a whole-document numeric
backstop (every removed number must be explicitly enumerated as droppable).
"""
from __future__ import annotations

import json

from alibaba_physics import prompt_rephrase as pr
from alibaba_physics import template_export

# Gold whose DECLARATION carries numbers (Re = 4500, transition 2300) that appear NOWHERE
# in the worked solution -> the deterministic strip refuses it (skip-would-drop-number).
# The worked solution uses different numbers (0.0386, 18500).
_IDEAL = (
    "## Declaration of setup\n\n"
    "- **Reference frame:** the laboratory frame of the pipe.\n"
    "- **Coordinate system:** cylindrical, axis along the pipe.\n"
    "- **Regime:** turbulent flow; the Reynolds number Re = 4500 exceeds the transition "
    "value 2300, so a turbulent friction correlation applies.\n\n"
    "## Modelling assumptions\n\n"
    "- Steady, incompressible, fully developed flow.\n"
    "- The pipe wall is hydraulically smooth.\n\n"
    "## Calculation\n\n"
    "Using the Blasius correlation and the Darcy-Weisbach relation:\n\n"
    "  f = 0.0386,   pressure drop = 18500 Pa\n\n"
    "## Result\n\n  **pressure drop ~ 18500 Pa**\n"
)


def _fake_opus(payload: dict):
    def _call(system, user, *, max_tokens=4096):
        return json.dumps(payload)
    return _call


def _set_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.delenv("ALIBABA_IDEAL_STRIP_LLM", raising=False)


def test_deterministic_refuses_this_case():
    # Premise: the existing deterministic strip cannot handle a declaration-only number.
    assert pr.strip_ideal_declaration(_IDEAL)["provenance"] == "skip-would-drop-number"


def test_llm_strip_drops_declaration_with_regime_numbers(monkeypatch):
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [0, 1],
                    "droppable_numbers": ["4500", "2300"], "reason": "leading setup"}),
    )
    _set_key(monkeypatch)

    res = pr.strip_ideal_declaration_llm(_IDEAL)
    assert res["provenance"] == "stripped-llm"
    out = res["text"]
    assert out.lstrip().startswith("## Calculation")
    assert "Declaration of setup" not in out
    assert "Modelling assumptions" not in out
    # regime-justification numbers (declaration only) are gone...
    assert "4500" not in out
    assert "2300" not in out
    # ...but the worked solution is kept byte-for-byte (its numbers intact).
    assert "0.0386" in out
    assert "18500 Pa" in out


def test_llm_strip_rejects_when_removed_number_not_enumerated(monkeypatch):
    # The model drops the declarations but FORGETS to list 2300 as droppable -> the
    # whole-document backstop refuses (a number would vanish unauthorized).
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [0, 1],
                    "droppable_numbers": ["4500"], "reason": "x"}),
    )
    _set_key(monkeypatch)
    res = pr.strip_ideal_declaration_llm(_IDEAL)
    assert res["provenance"] == "skip-llm-would-drop-number"
    assert res["text"] == _IDEAL


def test_llm_strip_protects_loadbearing_value_in_dropped_section(monkeypatch):
    # Reviewer CRITICAL: a value living ONLY in a dropped declaration must not vanish.
    ideal = (
        "## Reference frame and conventions\n\n"
        "Lab frame. Take E0 = 13.6 eV (used below).\n\n"
        "## Calculation\n\nE_2 = -E0 / 4.\n\n## Result\n\nE_2 = -3.4 eV.\n"
    )
    # Model names the declaration to drop but does NOT enumerate the load-bearing 13.6.
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [0],
                    "droppable_numbers": [], "reason": "leading setup"}),
    )
    _set_key(monkeypatch)
    res = pr.strip_ideal_declaration_llm(ideal)
    assert res["provenance"] == "skip-llm-would-drop-number"
    assert res["text"] == ideal  # gold untouched; 13.6 preserved


def test_llm_strip_protects_small_int_answer(monkeypatch):
    # Reviewer MEDIUM: a small-integer answer (|v|<10) in a dropped section is still
    # protected by the whole-document backstop (it uses numeric_values, not _data_set).
    ideal = (
        "## Assumptions\n\n"
        "The system supports exactly 3 bound states; this count is the quantity asked for.\n\n"
        "## Calculation\n\nSolving the eigenvalue condition yields that integer count.\n\n"
        "## Result\n\nThe number of bound states equals that integer.\n"
    )
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [0],
                    "droppable_numbers": [], "reason": "x"}),
    )
    _set_key(monkeypatch)
    res = pr.strip_ideal_declaration_llm(ideal)
    assert res["provenance"] == "skip-llm-would-drop-number"
    assert res["text"] == ideal  # the '3' is not silently dropped


def test_llm_strip_refuses_to_drop_a_solution_section(monkeypatch):
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [2],
                    "droppable_numbers": [], "reason": "x"}),
    )
    _set_key(monkeypatch)
    res = pr.strip_ideal_declaration_llm(_IDEAL)
    assert res["provenance"] == "skip-llm-drops-solution"
    assert res["text"] == _IDEAL


def test_llm_strip_keep_action_skips(monkeypatch):
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "keep", "drop_indices": [], "droppable_numbers": [],
                    "reason": "convention needed"}),
    )
    _set_key(monkeypatch)
    res = pr.strip_ideal_declaration_llm(_IDEAL)
    assert res["provenance"] == "skip-llm-keep"
    assert res["text"] == _IDEAL


def test_llm_strip_out_of_range_index_skips(monkeypatch):
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [99], "droppable_numbers": []}),
    )
    _set_key(monkeypatch)
    res = pr.strip_ideal_declaration_llm(_IDEAL)
    assert res["provenance"] == "skip-llm-nomatch"
    assert res["text"] == _IDEAL


def test_llm_strip_no_key_skips(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    res = pr.strip_ideal_declaration_llm(_IDEAL)
    assert res["provenance"] == "skip-llm-no-key"
    assert res["text"] == _IDEAL


def test_headings_ignore_code_fences():
    # Reviewer CRITICAL: a '#'-comment inside a fenced code block is NOT a section heading.
    text = (
        "## Real heading\n\n```\n# fake heading in code\nx = 1\n```\n\n## Another real\n"
    )
    titles = [h.group(2) for h in pr._headings_outside_fences(text)]
    assert titles == ["Real heading", "Another real"]


def test_llm_strip_protects_loadbearing_number_in_code_fence(monkeypatch):
    # Reviewer CRITICAL: a constant defined inside a code fence in a dropped section is
    # protected (fence not split, number not silently lost).
    ideal = (
        "## Modelling assumptions\n\n"
        "Set up constants (SI):\n\n"
        "```\nT0 = 288.15   # reference temperature, load-bearing\np0 = 101325\n```\n\n"
        "## Result\n\np = p0 * exp(-M*g*h/(R*T0)) = 9.0e4 Pa.\n"
    )
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [0], "droppable_numbers": []}),
    )
    _set_key(monkeypatch)
    res = pr.strip_ideal_declaration_llm(ideal)
    # 288.15 / 101325 live only in the dropped section and are not enumerated -> refuse.
    assert res["provenance"] == "skip-llm-would-drop-number"
    assert res["text"] == ideal


def test_file_wrapper_uses_llm_primary(tmp_path, monkeypatch):
    ideal = tmp_path / "ideal_response.md"
    ideal.write_text(_IDEAL, encoding="utf-8")
    prompt = tmp_path / "prompt.md"
    prompt.write_text(
        "Determine the pressure drop along the pipe. Give a single numerical value.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        template_export, "_call_opus",
        _fake_opus({"action": "strip", "drop_indices": [0, 1],
                    "droppable_numbers": ["4500", "2300"], "reason": "x"}),
    )
    monkeypatch.setenv("ALIBABA_REPHRASE", "1")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.delenv("ALIBABA_IDEAL_STRIP_LLM", raising=False)

    res = pr.strip_ideal_response_file(ideal, prompt_path=prompt)
    assert res["provenance"] == "stripped-llm"
    assert res["changed"] is True
    out = ideal.read_text(encoding="utf-8")
    assert out.lstrip().startswith("## Calculation")
    assert "18500 Pa" in out
    assert "4500" not in out


def test_file_wrapper_opt_out_falls_back_to_deterministic(tmp_path, monkeypatch):
    # ALIBABA_IDEAL_STRIP_LLM=0 -> never call the LLM; deterministic strip runs and (for
    # this declaration-number case) refuses -> file unchanged.
    ideal = tmp_path / "ideal_response.md"
    ideal.write_text(_IDEAL, encoding="utf-8")
    prompt = tmp_path / "prompt.md"
    prompt.write_text("Determine the pressure drop. Give a single value.\n", encoding="utf-8")

    def _boom(system, user, *, max_tokens=4096):
        raise AssertionError("LLM must not be called when ALIBABA_IDEAL_STRIP_LLM=0")
    monkeypatch.setattr(template_export, "_call_opus", _boom)
    monkeypatch.setenv("ALIBABA_REPHRASE", "1")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("ALIBABA_IDEAL_STRIP_LLM", "0")

    res = pr.strip_ideal_response_file(ideal, prompt_path=prompt)
    assert res["provenance"] == "skip-would-drop-number"
    assert res["changed"] is False
    assert ideal.read_text(encoding="utf-8") == _IDEAL
