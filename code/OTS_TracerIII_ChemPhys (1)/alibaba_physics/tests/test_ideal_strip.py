"""Tests for the ideal-response declaration-preamble strip (the ANSWER counterpart
of the prompt reporting-block removal).

The strip is DETERMINISTIC and purely subtractive: it deletes the contiguous run of
leading §3 declaration sections (Declaration of setup / Modelling assumptions / frame
/ coordinates / regime / unit-system) and keeps everything from the first worked
solution section (Calculation / Result / ...) onward BYTE-FOR-BYTE. These tests pin
that behaviour, the over-removal guards, header-variant robustness, the prompt
coupling, and idempotency. No network.
"""

from __future__ import annotations

from pathlib import Path

from alibaba_physics.prompt_rephrase import (
    strip_ideal_declaration,
    strip_ideal_response_file,
)

# The real case_2_seeds_case_1 ideal response: two declaration sections followed by
# the worked solution. The strip must drop the first two and keep the last two.
_DECL = (
    "## Declaration of setup\n"
    "\n"
    "- **Reference frame:** the laboratory frame in which the cavity mirrors are at "
    "rest. The resonance linewidth is a property of the cold cavity measured in this "
    "frame; it is not a frame-dependent kinematic quantity, so no boost or change of "
    "frame is involved.\n"
    "- **Coordinate system:** cartesian, with the optical axis along the line joining "
    "the mirrors. The relevant physics is one-dimensional, so the transverse "
    "coordinates do not enter.\n"
    "- **Regime:** classical linear optics. SI units are used throughout (frequencies "
    "in Hz).\n"
    "\n"
    "## Modelling assumptions\n"
    "\n"
    "- The finesse quoted is the **total loaded finesse** of the passive cavity.\n"
    "- Both the finesse and the free spectral range are strictly positive.\n"
    "- Because the finesse is very large (F ≫ 1), the longitudinal resonances are "
    "narrow Lorentzian peaks.\n"
    "\n"
)
_SOLUTION = (
    "## Calculation\n"
    "\n"
    "For a passive Fabry–Pérot cavity, the resonance FWHM linewidth is the free "
    "spectral range divided by the finesse:\n"
    "\n"
    "  δν = FSR / F\n"
    "\n"
    "Convert the free spectral range to SI base units:\n"
    "\n"
    "  FSR = 26.72 MHz = 2.672×10⁷ Hz\n"
    "\n"
    "Substitute the given values:\n"
    "\n"
    "  δν = (2.672×10⁷ Hz) / (7.30800×10⁵)\n"
    "\n"
    "  δν = 36.5627 Hz\n"
    "\n"
    "## Result\n"
    "\n"
    "The FWHM linewidth of a longitudinal resonance is\n"
    "\n"
    "  **δν ≈ 36.56 Hz**\n"
)
_FULL_IDEAL = _DECL + _SOLUTION


# --------------------------------------------------------------------------- #
# strip_ideal_declaration: the core transform
# --------------------------------------------------------------------------- #


def test_strips_declaration_keeps_solution_verbatim():
    res = strip_ideal_declaration(_FULL_IDEAL)
    assert res["provenance"] == "stripped"
    out = res["text"]
    # The orphaned declaration is gone.
    assert "Declaration of setup" not in out
    assert "Modelling assumptions" not in out
    assert "Reference frame" not in out
    # The worked solution starts the document and is kept verbatim.
    assert out.lstrip().startswith("## Calculation")
    assert out.strip() == _SOLUTION.strip()


def test_kept_solution_is_byte_for_byte():
    """Nothing in the kept solution is modified -- it is a verbatim slice."""
    out = strip_ideal_declaration(_FULL_IDEAL)["text"]
    # Every solution line survives unchanged, including numbers and units.
    for line in _SOLUTION.strip().splitlines():
        assert line in out
    assert "36.5627 Hz" in out
    assert "**δν ≈ 36.56 Hz**" in out
    assert "2.672×10⁷ Hz" in out


def test_idempotent_on_already_stripped():
    once = strip_ideal_declaration(_FULL_IDEAL)["text"]
    twice = strip_ideal_declaration(once)
    assert twice["provenance"] == "skip-no-preamble"
    assert twice["text"] == once


def test_no_preamble_is_noop():
    res = strip_ideal_declaration(_SOLUTION)
    assert res["provenance"] == "skip-no-preamble"
    assert res["text"] == _SOLUTION


def test_no_headings_is_noop():
    text = "Just a paragraph of prose with no markdown headings at all.\n"
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "skip-no-headings"
    assert res["text"] == text


def test_empty_is_noop():
    assert strip_ideal_declaration("")["provenance"] == "skip"
    assert strip_ideal_declaration("   \n")["provenance"] == "skip"


# --------------------------------------------------------------------------- #
# Over-removal guards
# --------------------------------------------------------------------------- #


def test_declaration_titled_section_with_computation_is_kept():
    """A section titled like a declaration but holding the derivation is NOT removed."""
    text = (
        "## Assumptions and calculation\n"
        "\n"
        "Substitute the given values: δν = 2.672e7 / 7.308e5 = 36.56 Hz.\n"
        "\n"
        "## Result\n"
        "\n"
        "δν ≈ 36.56 Hz\n"
    )
    res = strip_ideal_declaration(text)
    # "calculation" in the heading is a solution word -> kept; nothing removed.
    assert res["provenance"] == "skip-no-preamble"
    assert res["text"] == text


def test_declaration_body_with_equations_is_kept():
    """Heading is purely a declaration word, but the body is an evaluation chain
    (two '= number' lines) -> kept, not removed (over-removal guard)."""
    text = (
        "## Assumptions\n"
        "\n"
        "We take m = 5 and then v = 10, giving the working below.\n"
        "\n"
        "## Result\n"
        "\n"
        "answer 42\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "skip-no-preamble"
    assert res["text"] == text


def test_all_declaration_no_solution_keeps_original():
    """If every section looks like a declaration, refuse to empty the response."""
    text = (
        "## Declaration of setup\n\n- **Frame:** lab.\n\n"
        "## Modelling assumptions\n\n- steady state.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "skip-no-solution"
    assert res["text"] == text


# --------------------------------------------------------------------------- #
# Header-variant robustness
# --------------------------------------------------------------------------- #


def test_header_variants_are_recognised():
    text = (
        "## Reference frame and coordinates\n\n- lab frame; cartesian.\n\n"
        "## Modeling assumptions\n\n- ideal gas; steady state.\n\n"
        "## Derivation\n\nThe result follows from the governing relation.\n\n"
        "answer = 7\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "stripped"
    assert res["text"].lstrip().startswith("## Derivation")
    assert "Reference frame" not in res["text"]
    assert "Modeling assumptions" not in res["text"]


def test_leading_declaration_prose_before_heading_is_dropped():
    text = (
        "**Reference frame:** the laboratory frame.\n"
        "**Coordinates:** cartesian.\n"
        "**Regime:** non-relativistic.\n"
        "\n"
        "## Calculation\n"
        "\n"
        "The answer is 5 units.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "stripped"
    assert res["text"].lstrip().startswith("## Calculation")
    assert "Reference frame" not in res["text"]


def test_non_declaration_title_is_preserved():
    """A genuine title (not a declaration) is kept; only the declaration sections go."""
    text = (
        "# Optical cavity linewidth\n"
        "\n"
        "## Declaration of setup\n\n- **Frame:** lab.\n\n"
        "## Calculation\n\nδν = 36.56 Hz.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "stripped"
    assert "Optical cavity linewidth" in res["text"]
    assert "Declaration of setup" not in res["text"]
    assert "## Calculation" in res["text"]


# --------------------------------------------------------------------------- #
# strip_ideal_response_file: gate + prompt coupling
# --------------------------------------------------------------------------- #

_CLEAN_PROMPT = (
    "An ultra-high-finesse Fabry–Pérot optical reference cavity is characterized.\n\n"
    "- Total (loaded) finesse: 730800\n- Free spectral range: 26.72 MHz\n\n"
    "Determine the FWHM spectral linewidth. Provide your answer in scientific "
    "notation to four significant figures.\n"
)
_REPORTING_PROMPT = (
    _CLEAN_PROMPT
    + "\n**Reporting instructions.** Before any calculation, state the reference "
    "frame, the coordinate description, and the physical regime you are working in.\n"
)


def _write_case(dir_: Path, prompt: str, ideal: str) -> None:
    (dir_ / "prompt.md").write_text(prompt, encoding="utf-8")
    (dir_ / "ideal_response.md").write_text(ideal, encoding="utf-8")


def test_file_strip_disabled_is_noop(tmp_path):
    _write_case(tmp_path, _CLEAN_PROMPT, _FULL_IDEAL)
    res = strip_ideal_response_file(
        tmp_path / "ideal_response.md", prompt_path=tmp_path / "prompt.md", enable=False
    )
    assert res == {"provenance": "skip", "changed": False}
    assert (tmp_path / "ideal_response.md").read_text(encoding="utf-8") == _FULL_IDEAL


def test_file_strip_skips_when_prompt_still_has_reporting(tmp_path):
    """Coupling: the prompt still asks for the declaration -> keep the answer preamble."""
    _write_case(tmp_path, _REPORTING_PROMPT, _FULL_IDEAL)
    res = strip_ideal_response_file(
        tmp_path / "ideal_response.md", prompt_path=tmp_path / "prompt.md", enable=True
    )
    assert res["provenance"] == "skip-prompt-has-reporting"
    assert res["changed"] is False
    assert (tmp_path / "ideal_response.md").read_text(encoding="utf-8") == _FULL_IDEAL


def test_file_strip_runs_when_prompt_is_clean(tmp_path):
    _write_case(tmp_path, _CLEAN_PROMPT, _FULL_IDEAL)
    res = strip_ideal_response_file(
        tmp_path / "ideal_response.md", prompt_path=tmp_path / "prompt.md", enable=True
    )
    assert res["provenance"] == "stripped"
    assert res["changed"] is True
    out = (tmp_path / "ideal_response.md").read_text(encoding="utf-8")
    assert "Declaration of setup" not in out
    assert out.lstrip().startswith("## Calculation")
    assert "**δν ≈ 36.56 Hz**" in out


def test_file_strip_missing_file_returns_error(tmp_path):
    res = strip_ideal_response_file(tmp_path / "nope.md", enable=True)
    assert res["provenance"] == "error"
    assert res["changed"] is False


def test_file_strip_unreadable_prompt_keeps_preamble(tmp_path):
    """Safe default: if the prompt can't be read, the coupling is unverifiable -> keep."""
    (tmp_path / "ideal_response.md").write_text(_FULL_IDEAL, encoding="utf-8")
    res = strip_ideal_response_file(
        tmp_path / "ideal_response.md",
        prompt_path=tmp_path / "missing_prompt.md",
        enable=True,
    )
    assert res["provenance"] == "skip-prompt-unreadable"
    assert res["changed"] is False
    assert (tmp_path / "ideal_response.md").read_text(encoding="utf-8") == _FULL_IDEAL


def test_file_strip_noop_leaves_file_byte_identical(tmp_path):
    """An already-clean ideal is not rewritten (skip-no-preamble, file unchanged)."""
    _write_case(tmp_path, _CLEAN_PROMPT, _SOLUTION)
    before = (tmp_path / "ideal_response.md").read_text(encoding="utf-8")
    res = strip_ideal_response_file(
        tmp_path / "ideal_response.md", prompt_path=tmp_path / "prompt.md", enable=True
    )
    assert res["provenance"] == "skip-no-preamble"
    assert res["changed"] is False
    assert (tmp_path / "ideal_response.md").read_text(encoding="utf-8") == before


def test_coupling_prompt_asks_modelling_assumptions_keeps_preamble(tmp_path):
    """Gate parity: a prompt that still asks for 'modelling assumptions' must keep the
    answer's declaration preamble (no Q-wants-it / A-lacks-it incoherence)."""
    prompt = (
        "A Fabry-Perot cavity has finesse 730800 and FSR 26.72 MHz. Stating any "
        "modelling assumptions you adopt, determine the FWHM linewidth.\n"
    )
    _write_case(tmp_path, prompt, _FULL_IDEAL)
    res = strip_ideal_response_file(
        tmp_path / "ideal_response.md", prompt_path=tmp_path / "prompt.md", enable=True
    )
    assert res["provenance"] == "skip-prompt-has-reporting"
    assert res["changed"] is False


# --------------------------------------------------------------------------- #
# Over-removal regression guards (numeric backstop + symbolic / sci-notation veto).
# Each was a reproducible CRITICAL/HIGH over-removal before the fix; all must KEEP the
# value-bearing section now.
# --------------------------------------------------------------------------- #


def test_no_strip_when_declaration_titled_section_holds_governing_eq_and_answer():
    text = (
        "## Setup and assumptions\n\n"
        "Lab frame, SI units. Hence δν = FSR/F = 36.5627 Hz.\n\n"
        "## Result\n\nThe FWHM linewidth is as computed above.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] != "stripped"
    assert "36.5627" in res["text"] and "FSR/F" in res["text"]
    assert res["text"] == text


def test_no_strip_when_declaration_holds_lone_answer_number():
    text = (
        "## Assumptions\n\nThe period works out to T = 6.28 s for this pendulum.\n\n"
        "## Result\n\nDone.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "skip-would-drop-number"
    assert "6.28" in res["text"]


def test_no_strip_when_declaration_holds_unicode_scientific_magnitudes():
    text = (
        "## Assumptions\n\nThe relevant magnitudes are 2.672×10⁷ Hz and 7.308×10⁵ here.\n\n"
        "## Result\n\nDone.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] != "stripped"
    assert "2.672×10⁷" in res["text"] and "7.308×10⁵" in res["text"]


def test_no_strip_when_value_in_prose_under_declaration_heading():
    text = (
        "## Regime\n\nThe linewidth comes out to 36.56 Hz in this regime.\n\n"
        "## Result\n\nx.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "skip-would-drop-number"
    assert "36.56" in res["text"]


def test_no_strip_when_declaration_titled_section_holds_symbolic_only():
    text = (
        "## Model and conventions\n\nBy the standard relation δν = FSR/F here.\n\n"
        "## Result\n\nThe linewidth follows from the relation above.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] != "stripped"
    assert "FSR/F" in res["text"]


def test_strips_when_declaration_restates_a_value_also_in_solution():
    """A declaration may restate a given that ALSO appears in the kept solution -> the
    backstop passes (no number lost) and the strip proceeds."""
    text = (
        "## Declaration of setup\n\n"
        "- **Frame:** lab. The free spectral range is 26.72 MHz.\n\n"
        "## Calculation\n\nδν = 26.72 MHz / 730800 = 36.56 Hz.\n\n"
        "## Result\n\n**δν ≈ 36.56 Hz**\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "stripped"
    assert "Declaration of setup" not in res["text"]
    assert "36.56" in res["text"] and "26.72" in res["text"]


def test_working_assumptions_heading_is_a_declaration():
    """'Working assumptions' must not be shadowed by the solution token 'workings'."""
    text = (
        "## Working assumptions\n\n- ideal; steady-state; lab frame; SI units.\n\n"
        "## Calculation\n\nδν = 2.672×10⁷/7.308×10⁵ = 36.56 Hz\n\n"
        "## Result\n\n**δν ≈ 36.56 Hz**\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "stripped"
    assert "Working assumptions" not in res["text"]
    assert res["text"].lstrip().startswith("## Calculation")


def test_us_spelling_modeling_assumptions_standalone():
    text = "## Modeling assumptions\n\n- ideal gas; steady state.\n\n## Result\n\nanswer = 7\n"
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "stripped"
    assert "Modeling assumptions" not in res["text"]
    assert res["text"].lstrip().startswith("## Result")


def test_declaration_with_verb_but_no_number_is_stripped():
    """Regression (case_4): a declaration mentioning a computation VERB ('converted to
    SI') but carrying NO value must still be stripped -- a verb alone is intent prose,
    not a worked step. The worked '## Unit conversions' section (with numbers) is kept."""
    text = (
        "## Declaration\n\n"
        "- **Unit system:** SI throughout. The givens are stated in idiomatic units "
        "and are first converted to SI.\n"
        "- **Modelling assumptions:** all source parameters strictly positive.\n\n"
        "## Unit conversions\n\n- `P = 439.4 mW = 0.4394 W`.\n\n"
        "## Result\n\n`R ≈ 2.777×10⁵`.\n"
    )
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "stripped"
    assert "## Declaration" not in res["text"]
    assert res["text"].lstrip().startswith("## Unit conversions")
    assert "439.4" in res["text"] and "2.777×10⁵" in res["text"]


def test_declaration_intent_verb_without_value_does_not_veto():
    """A bare computation verb with no co-occurring value is not a computation signal."""
    from alibaba_physics.prompt_rephrase import _looks_like_computation
    assert _looks_like_computation("The givens are first converted to SI.") is False
    assert _looks_like_computation("We then compute the regime of operation.") is False
    # ...but a verb WITH a value is.
    assert _looks_like_computation("Substitute to get v = 25 m/s.") is True


def test_trailing_declaration_after_solution_is_kept():
    """Only LEADING declarations are removed; one after the solution stays."""
    text = "## Calculation\n\nx = 5.\n\n## Assumptions\n\n- steady state.\n\n## Result\n\nx = 5\n"
    res = strip_ideal_declaration(text)
    assert res["provenance"] == "skip-no-preamble"
    assert res["text"] == text
