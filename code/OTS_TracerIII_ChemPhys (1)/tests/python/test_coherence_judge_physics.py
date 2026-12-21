"""Regression test for guardrail G2 / audit check C20 — the FUNCTION-BLIND coherence judge
in scripts/generate_rlvr_cases_physics.py.

It guards the bb84 class of bug: a prompt that describes a *weak-coherent-pulse, no-decoy*
QKD link while the ideal_response / ground truth actually compute the *ideal single-photon*
rate (a ~3.5x different quantity). The judge sees ONLY prompt_md + ideal_response_md +
function_intent (never the corpus/formula), so a mislabeled function docstring cannot fool it.

- The graceful-skip assertions always run (no API key needed).
- The live mismatch/consistent assertions need ANTHROPIC_API_KEY and are skipped otherwise.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
for _p in (str(_REPO / "scripts"), str(_REPO / "python")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generate_rlvr_cases_physics as G  # noqa: E402


# --- The bb84 trap: prompt states WCP/no-decoy, response computes the ideal single-photon rate ---
PROMPT_WCP = (
    "A decoy-free BB84 quantum-key-distribution link uses an attenuated-laser (weak coherent "
    "pulse) source. Pulse repetition rate 11.6 MHz; mean photon number per pulse 0.3778; "
    "end-to-end detection efficiency 0.01637; measured quantum bit error rate 0.03005; "
    "error-correction reconciliation inefficiency 1.126. Determine the asymptotic secret-key "
    "generation rate of this weak-coherent-pulse, no-decoy link, in Hz."
)
IDEAL_SINGLE_PHOTON = (
    "R = f_rep*mu*eta*max(0, 1 - f_EC*h(Q) - h(Q)). h(0.03005)=0.1946. "
    "secret fraction = 1 - 1.126*0.1946 - 0.1946 = 0.586. "
    "R = 11.6e6 * 0.3778 * 0.01637 * 0.586 = 42054 Hz."
)
INTENT_IDEAL_SP = (
    "Ideal single-photon Shor-Preskill secure-key rate (an upper bound); NOT the GLLP "
    "weak-coherent-pulse rate -- the formula applies the secret fraction to the whole detection "
    "rate, with no single-photon gain Q1, no multi-photon (PNS) discount, and no 1/2 sifting factor."
)
# --- The coherent version: prompt states an ideal single-photon source ---
PROMPT_IDEAL_SP = (
    "An IDEAL single-photon-source BB84 link (a deterministic single-photon emitter; every pulse "
    "is exactly one photon). Repetition rate 11.6 MHz; mean photon number per pulse 0.3778; "
    "overall detection efficiency 0.01637; measured quantum bit error rate 0.03005; reconciliation "
    "inefficiency 1.126. Determine the ideal-single-photon (Shor-Preskill upper-bound) secret-key "
    "generation rate, in Hz."
)


def _has_key() -> bool:
    try:
        return bool(G._get_api_key("ANTHROPIC_API_KEY"))
    except Exception:  # noqa: BLE001
        return bool(os.environ.get("ANTHROPIC_API_KEY"))


def test_coherence_judge_degrades_safely():
    """Empty/missing inputs must return None (never hard-fail the keyless deterministic spine)."""
    assert G._coherence_judge("", "non-empty", "intent") is None
    assert G._coherence_judge("non-empty", "", "intent") is None
    if not _has_key():
        # No key -> the judge must SKIP (return None), not raise, even with full inputs.
        assert G._coherence_judge(PROMPT_WCP, IDEAL_SINGLE_PHOTON, INTENT_IDEAL_SP) is None


def test_coherence_judge_catches_bb84_mismatch():
    """Live check (needs ANTHROPIC_API_KEY): the WCP prompt over an ideal-single-photon response
    must be flagged as a mismatch; the coherent ideal-single-photon framing must pass."""
    if not _has_key():
        try:
            import pytest
            pytest.skip("no ANTHROPIC_API_KEY; live coherence-judge assertions skipped")
        except ImportError:
            return
    bad = G._coherence_judge(PROMPT_WCP, IDEAL_SINGLE_PHOTON, INTENT_IDEAL_SP)
    assert bad is not None and bad.get("verdict") == "mismatch", f"expected mismatch, got {bad}"
    good = G._coherence_judge(PROMPT_IDEAL_SP, IDEAL_SINGLE_PHOTON, INTENT_IDEAL_SP)
    assert good is not None and good.get("verdict") == "consistent", f"expected consistent, got {good}"


if __name__ == "__main__":
    test_coherence_judge_degrades_safely()
    print("degrade-safely: OK")
    if _has_key():
        test_coherence_judge_catches_bb84_mismatch()
        print("live bb84 mismatch/consistent: OK")
    else:
        print("live test skipped (no ANTHROPIC_API_KEY)")
