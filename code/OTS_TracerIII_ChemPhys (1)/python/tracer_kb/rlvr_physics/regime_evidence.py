"""Per-step REGIME EVIDENCE -- raw dimensionless numbers, never labels, never a verdict.

WHY NUMBERS AND NOT LABELS
--------------------------
The obvious design is to bucket each step into a named regime ("classical" / "relativistic")
and reject when two steps disagree. That design kills good cases two ways:

  1. **Threshold brittleness.** Step 1 at beta = 0.0099 buckets "classical", step 2 at
     beta = 0.0101 buckets "mildly-relativistic". Both are far below 1 and the case is
     perfectly coherent -- but a threshold comparison rejects it. A cutoff fires identically
     on a 1.2x separation and a 100x separation; only a judge can tell those apart.
  2. **Vocabulary.** Comparing a computed bucket against a docstring's regime sentence means
     deciding whether "non-relativistic", "classical", "Newtonian limit" and "v << c" are the
     same thing. That is a language judgment, and keyword matching on it manufactures false
     rejections on healthy cases.

So this module MEASURES and RECORDS. It assigns no label, applies no threshold, and rejects
nothing. The frozen numbers -- together with the fired branch guard from ``branch_trace`` and
the corpus docstrings -- are what the C39 LLM gate reasons over, exactly as
``_verify_multistep_edges_llm`` reasons over routed-edge facts that units alone cannot settle.

An indicator that cannot be computed from the step's own inputs is ABSENT from the dict, never
``0`` and never "unknown": a missing measurement must not read as a physical claim.
"""

from __future__ import annotations

import math
from typing import Any

__all__ = ["regime_evidence", "INDICATORS"]

_C = 2.99792458e8          # m/s
_G = 6.67430e-11           # m^3 kg^-1 s^-2
_HBAR = 1.054571817e-34    # J s
_KB = 1.380649e-23         # J/K

INDICATORS = (
    "beta_v_over_c", "compactness_GM_rc2", "reynolds", "mach", "knudsen",
    "hbar_omega_over_kT", "T_over_T_F",
)

# Inputs already carrying a dimensionless regime number under a conventional name. Matched on
# the PARAM KEY (lowercased), so `Ma`, `mach_number`, `Re`, `Re_L` are all picked up without
# needing to re-derive the group from its constituents.
_NAMED: dict[str, tuple[str, ...]] = {
    "reynolds": ("re", "re_l", "re_x", "reynolds", "reynolds_number", "re_d", "re_p"),
    "mach": ("ma", "mach", "mach_number", "ma1", "ma_inf", "m_inf"),
    "knudsen": ("kn", "knudsen", "knudsen_number"),
}


def _finite(x: Any) -> float | None:
    """*x* as a finite float, or ``None`` (lists/strings/NaN/Inf are not measurements)."""
    if isinstance(x, bool) or x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _by_kind(inputs: dict[str, Any], kinds: dict[str, str], kind: str) -> list[float]:
    """Finite values of every input whose recorded quantity kind is *kind*."""
    out = []
    for pk, val in inputs.items():
        if kinds.get(pk) != kind:
            continue
        v = _finite(val)
        if v is not None:
            out.append(v)
    return out


def _named(inputs: dict[str, Any], names: tuple[str, ...]) -> float | None:
    for pk, val in inputs.items():
        if pk.strip().lower() in names:
            v = _finite(val)
            if v is not None:
                return v
    return None


def regime_evidence(inputs_used: dict[str, Any],
                    quantity_kinds: dict[str, str]) -> dict[str, float]:
    """Whatever dimensionless regime indicators this step's own inputs determine.

    Returns e.g. ``{"beta_v_over_c": 0.9999, "compactness_GM_rc2": 2.1e-09}``. Absent keys
    mean "not determinable from these inputs" -- callers must not read a missing key as a
    physical statement. Never raises: an observation failure yields a smaller dict.
    """
    ev: dict[str, float] = {}
    try:
        vels = [abs(v) for v in _by_kind(inputs_used, quantity_kinds, "velocity")]
        if vels:
            ev["beta_v_over_c"] = max(vels) / _C

        masses = [m for m in _by_kind(inputs_used, quantity_kinds, "mass") if m > 0]
        lengths = [abs(x) for x in _by_kind(inputs_used, quantity_kinds, "length") if x]
        if masses and lengths:
            r = min(lengths)
            if r > 0:
                ev["compactness_GM_rc2"] = _G * max(masses) / (r * _C * _C)

        for key, names in _NAMED.items():
            v = _named(inputs_used, names)
            if v is not None:
                ev[key] = v

        # hbar*omega / kT -- the quantum-vs-classical excitation ratio. `frequency` is
        # ordinary f (so 2*pi), `angular_velocity` is already omega; keep them distinct
        # rather than folding both into one number that is wrong by 2*pi for one of them.
        temps = [t for t in _by_kind(inputs_used, quantity_kinds, "temperature") if t > 0]
        if temps:
            T = max(temps)
            omegas = [abs(w) for w in _by_kind(inputs_used, quantity_kinds, "angular_velocity")]
            freqs = [abs(f) for f in _by_kind(inputs_used, quantity_kinds, "frequency")]
            omega = max(omegas) if omegas else (2.0 * math.pi * max(freqs) if freqs else None)
            if omega:
                ev["hbar_omega_over_kT"] = _HBAR * omega / (_KB * T)
            # A Fermi energy in the inputs sets the degeneracy ratio directly.
            e_f = _named(inputs_used, ("e_f", "ef", "fermi_energy", "e_fermi"))
            if e_f and e_f > 0:
                ev["T_over_T_F"] = (_KB * T) / e_f
    except Exception:  # noqa: BLE001 - measurement must never break a GT step
        pass
    return {k: v for k, v in ev.items() if math.isfinite(v)}
