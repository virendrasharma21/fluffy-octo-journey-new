"""Numeric input fabrication for leaf variables in a slice.

Produces realistic-magnitude values by clamping DKG valid_range to
domain-appropriate scales and rounding to human-plausible precision.

Variables that are consumed by statistical functions (np.std, np.cov, etc.)
are detected via equation code inspection and fabricated as arrays of
realistic periodic returns/prices rather than single scalars.
"""

from __future__ import annotations

import json
import logging
import math
import os
import random
import re
from collections.abc import Iterable
from typing import Any

import httpx

from .types import FeasibilityResult, InputSet, SliceBundle, WorldState

log = logging.getLogger(__name__)

__all__ = ["RangeFabricator", "BasicFeasibilityCompiler", "is_constant_of_nature",
           "FUNDAMENTAL_CONSTANTS"]

# Fundamental / known physical constants by NORMALIZED symbol. These -- and ONLY these --
# legitimately get a ZERO-variance range in the value-chooser (the electron mass is the
# electron mass in every case). Every other input MUST carry physical variance so the
# generated cases are heterogeneous. Symbol match is the reliable signal; the value-chooser
# also lets the LLM flag a constant, and this is the backstop for a clearly-named constant
# it forgot to pin (and, inversely, lets the pipeline REJECT a non-constant collapsed to a
# point). Values are CODATA SI.
FUNDAMENTAL_CONSTANTS: dict[str, float] = {
    # NOTE: bare single-letter symbols (e, c, h, g, t, ...) are DELIBERATELY excluded -- they
    # are ambiguous (E=energy vs e=charge; g=gravitational ACCELERATION vs G=Newton's constant;
    # c=specific heat vs speed of light; h=height vs Planck), and a false match would PIN a free
    # variable. Only unambiguous multi-character names are matched; the LLM's variance flag governs
    # the rest. is_constant_of_nature() also refuses any length<=1 symbol as a backstop.
    "m_e": 9.1093837015e-31, "me": 9.1093837015e-31, "electron_mass": 9.1093837015e-31,
    "m_p": 1.67262192369e-27, "mp": 1.67262192369e-27, "proton_mass": 1.67262192369e-27,
    "m_n": 1.67492749804e-27, "neutron_mass": 1.67492749804e-27,
    "e_charge": 1.602176634e-19, "q_e": 1.602176634e-19, "elementary_charge": 1.602176634e-19,
    "c_light": 299792458.0, "speed_of_light": 299792458.0,
    "h_planck": 6.62607015e-34, "planck_constant": 6.62607015e-34,
    "hbar": 1.054571817e-34, "h_bar": 1.054571817e-34,
    "k_b": 1.380649e-23, "kb": 1.380649e-23, "k_boltzmann": 1.380649e-23, "boltzmann": 1.380649e-23,
    "g_newton": 6.6743e-11, "newton_g": 6.6743e-11, "gravitational_constant": 6.6743e-11,
    "n_a": 6.02214076e23, "avogadro": 6.02214076e23, "n_avogadro": 6.02214076e23,
    "epsilon_0": 8.8541878128e-12, "eps_0": 8.8541878128e-12,
    "mu_0": 1.25663706212e-6,
    "alpha_fs": 7.2973525693e-3, "alpha_em": 7.2973525693e-3, "fine_structure": 7.2973525693e-3,
    "sigma_sb": 5.670374419e-8, "stefan_boltzmann": 5.670374419e-8,
    "r_gas": 8.314462618, "r_molar": 8.314462618, "molar_gas_constant": 8.314462618,
    "a_0": 5.29177210903e-11, "bohr_radius": 5.29177210903e-11,
    "mu_b": 9.2740100783e-24, "bohr_magneton": 9.2740100783e-24,
}


def _norm_sym(s: object) -> str:
    return str(s).strip().lower().replace(" ", "_").replace("-", "_") if s else ""


def is_constant_of_nature(symbol: object = None, param_key: object = None) -> bool:
    """True iff the symbol / param_key UNAMBIGUOUSLY names a fundamental physical constant that
    must NOT vary across cases (zero-variance range). The backstop to the value-chooser's own
    per-input constant flag. A length<=1 symbol is refused (too ambiguous -- 'E' is energy, 'e'
    is charge), so it can never falsely pin a free variable."""
    for s in (symbol, param_key):
        n = _norm_sym(s)
        if len(n) > 1 and n in FUNDAMENTAL_CONSTANTS:
            return True
    return False


# --- Integer-valued physics inputs -------------------------------------------------
# A parameter that is PHYSICALLY a whole number (a quantum number n/l/m, a count, a
# mode/harmonic index, a number of particles/nodes/levels) must be fabricated as an
# INTEGER, not a continuous float (a particle-in-a-box state index of 19.84 is
# unphysical). Detection: the value-chooser's per-input `integer` flag is PRIMARY
# (context-aware -- it knows a quantum-number n from a refractive-index n); the
# deterministic fallback is economic_type=='count' or an unambiguous description keyword.
# Bare parameter NAMES are NOT used (ambiguous: n = quantum number vs refractive index).
_INTEGER_DESC_RE = re.compile(
    r"\b(?:integer|quantum\s+number|principal\s+quantum|azimuthal\s+quantum|"
    r"magnetic\s+quantum|number\s+of\b|mode\s+(?:number|index|order)|"
    r"harmonic\s+(?:number|index|order)|node\s+count|occupation\s+number|"
    r"count\s+of\b|positive\s+integer|non[-\s]?negative\s+integer)\b",
    re.IGNORECASE,
)


def _is_integer_param(econ: object, var_data: dict | None, flag: object = None) -> bool:
    """True iff a parameter must be drawn as a whole number. ``flag`` is the value-chooser's
    explicit per-input boolean (PRIMARY, context-aware); when it is None (deterministic /
    keyless path) fall back to economic_type=='count' or an unambiguous integer description."""
    if flag is True:
        return True
    if flag is False:
        return False
    if str(econ or "").strip().lower() == "count":
        return True
    vd = var_data or {}
    desc = " ".join(str(vd.get(k) or "") for k in
                    ("precise_description", "definition_short", "canonical_name", "formal_definition"))
    return bool(_INTEGER_DESC_RE.search(desc))


# --- DERIVED inputs: physics-locked parameters must not be sampled independently (FIX-6) ----
# Some parameters are not free. Physics fixes one from another, and drawing both independently
# guarantees an incoherent pair. Measured in the bad-physics audit of 20,049 stumped cases:
#
#   em_wave_relation_E_B   E0 in [1, 1e9] V/m and B0 in [3e-9, 3] T drawn independently -> the
#                          ratio E0/B0 spans ~18 orders of magnitude while a vacuum plane wave
#                          admits exactly ONE value, c. Shipped GT: 7.55e13 m/s = 2.5e5 x c.
#   led_wall_plug_efficiency  P_optical <= 500 W and P_electrical >= 1e-5 W independent ->
#                          eta = P_opt/P_elec reached 5.13e6, an efficiency of 5 million.
#   flrw_..._lambda        H_lambda <= 1e38 Hz times t <= 1e19 s puts a(t) = exp(H t) at the
#                          float64 ceiling (H t ~ 709). 26 of 27 cases returned 1.797e308.
#   quantum_fidelity       two eigenvalue vectors drawn in [0,1] and never normalised, so they
#                          are not density-matrix spectra at all.
#
# A hard EQUALITY predicate cannot fix this: it has measure zero, so the rejection sampler
# would reject every draw and hang (pipeline.py notes the couplings are inequalities for
# exactly this reason). The parameter has to be DERIVED instead -- which is what the slice
# context in describe() already anticipates: "DERIVE coupled inputs from anchors instead of
# sampling them independently".
#
# Each rule is (target_param_key, expression over the other param_keys). Applied AFTER
# sampling, so the anchor keeps its full per-case variance and only the locked partner is
# recomputed. Keyed on EXACT func_name; an unlisted function is untouched.
_DERIVED_INPUTS: dict[str, tuple[tuple[str, str], ...]] = {
    # E = cB for a plane wave in vacuum. B0 is the anchor (its band is the physically narrow
    # one); E0 follows. A pinned medium (n != 1) would scale c by 1/n -- the prompt states n,
    # and the corpus docstring gives E/B = c/n -- but no corpus parameter carries n, so vacuum
    # is the only branch derivable here.
    "em_wave_relation_E_B": (("e0", "2.99792458e8 * b0"),),
    # eta = P_opt/P_elec must land in (0,1). Rescaling to P_elec * x/(x+1) with x the sampled
    # ratio is smooth and monotonic in the draw, so efficiency keeps genuine per-case variance
    # instead of collapsing onto a spike at eta = 1 (which min(P_opt, P_elec) would produce).
    "led_wall_plug_efficiency": (
        ("p_optical", "p_electrical * p_optical / (p_optical + p_electrical)"),),
    # a(t) = a0*exp(H t): cap the DIMENSIONLESS product, which is the only thing that decides
    # whether the exponential is representable. H t <= 10 gives a <= 2.2e4 * a0 -- generous for
    # a dark-energy expansion factor and ~70x below the overflow point.
    "flrw_metric_scale_factor_lambda": (("t", "min(t, 10.0 / h_lambda)"),),
}
# Vector inputs that must be normalised to sum to 1 (a density-matrix spectrum). Expressed
# separately because the rule is over a whole array, not a scalar expression.
_NORMALISED_SPECTRA: dict[str, tuple[str, ...]] = {
    "quantum_fidelity": ("rho1_eigenvalues", "rho2_eigenvalues"),
}


def apply_input_derivations(values: dict[str, Any], func_names: Iterable[str]) -> list[str]:
    """Overwrite physics-locked inputs in `values` in place. Returns a log of what changed.

    Silent no-op for any function without a rule, so an ordinary case is never touched.
    """
    from .regime_gate import _safe_eval  # noqa: PLC0415 - shared AST whitelist, avoids a cycle

    notes: list[str] = []
    for fn in dict.fromkeys(func_names):        # de-duplicated, order preserved
        for target, expr in _DERIVED_INPUTS.get(fn, ()):
            ns = {k: v for k, v in values.items()
                  if isinstance(v, (int, float)) and not isinstance(v, bool)}
            ns.update({k.lower(): v for k, v in ns.items()})
            if target not in values:
                continue
            try:
                new = float(_safe_eval(expr, ns))
            except Exception:  # noqa: BLE001 - a missing partner means nothing to derive from
                continue
            if math.isfinite(new):
                old = values[target]
                values[target] = new
                notes.append(f"{fn}: derived {target} = {expr} ({old:.6g} -> {new:.6g})")
        for key in _NORMALISED_SPECTRA.get(fn, ()):
            vec = values.get(key)
            if not isinstance(vec, (list, tuple)) or not vec:
                continue
            nums = [float(x) for x in vec if isinstance(x, (int, float))]
            total = sum(nums)
            if len(nums) != len(vec) or total <= 0:
                continue
            values[key] = [x / total for x in nums]
            notes.append(f"{fn}: normalised {key} to sum 1 (was {total:.6g})")
    return notes


def _sample_integer(rng: random.Random, lo: float, hi: float) -> float:
    """Draw a uniform whole number in ``[lo, hi]`` (returned as a float that ``is_integer()``).
    Guarantees a valid integer window (widening to the nearest integers if none lies strictly
    inside) and a positive value when the range is positive (quantum numbers start at 1)."""
    a, b = math.ceil(lo), math.floor(hi)
    if a > b:                                   # no integer inside [lo, hi] -> nearest integers
        a, b = int(round(lo)), int(round(hi))
        if a > b:
            a, b = b, a
    if lo > 0:                                  # positive quantity (quantum number / count) -> >= 1
        a = max(a, 1)
        if a > b:
            b = a
    return float(rng.randint(a, b))


def integer_param_keys(slc: SliceBundle, graph: object) -> set[str]:
    """Leaf param_keys in the slice that must be whole numbers (deterministic detection:
    economic_type=='count' or an unambiguous integer description). The value-chooser flag is
    applied separately at sampling time; this is the keyless/backstop signal."""
    out: set[str] = set()
    try:
        leaf_vars = graph.leaf_variables(slc.eq_ids)  # type: ignore[attr-defined]
    except Exception:  # noqa: BLE001
        return out
    fab = RangeFabricator()
    for var_id in leaf_vars:
        try:
            vd = graph.node_data(var_id)  # type: ignore[attr-defined]
        except KeyError:
            continue
        pk = fab._resolve_param_key(var_id, vd, slc, graph)
        if pk and _is_integer_param(vd.get("economic_type") or "other", vd):
            out.add(pk)
    return out

_TYPE_DEFAULTS: dict[str, tuple[float, float]] = {
    "rate": (0.02, 0.12),
    "price": (20.0, 500.0),
    "volatility": (0.10, 0.45),
    "ratio": (0.5, 3.0),
    "weight": (0.05, 0.95),
    "currency": (1_000.0, 500_000.0),
    "time": (0.25, 10.0),
    "count": (1.0, 50.0),
    "indicator": (0.0, 1.0),
    "other": (1.0, 100.0),
}

_TYPE_CLAMP: dict[str, tuple[float, float]] = {
    "rate": (0.001, 0.50),
    "price": (0.01, 10_000.0),
    "volatility": (0.01, 1.5),
    "ratio": (0.001, 100.0),
    "weight": (0.0, 1.0),
    "currency": (1.0, 10_000_000.0),
    "time": (0.01, 50.0),
    "count": (1.0, 10_000.0),
    "indicator": (0.0, 1.0),
    "other": (0.001, 1_000_000.0),
}

_ARRAY_SIGNALS = re.compile(
    r"np\.(?:std|cov|var|corrcoef|mean)\s*\(|"
    r"pd\.Series\s*\(|"
    r"np\.(?:asarray|array)\s*\(|"
    r"empyrical\.|"
    r"ddof\s*=",
)

_PERIOD_RANGES: dict[str, tuple[int, int]] = {
    "daily":     (60, 252),
    "weekly":    (12, 104),
    "monthly":   (12, 60),
    "quarterly": (4, 20),
    "annual":    (3, 10),
}


class RangeFabricator:
    """Fabricate numeric inputs for leaf variables using valid ranges or economic-type defaults."""

    name = "range"

    # Canonical SI unit per quantity_kind (simple strings the corpus convert_units accepts).
    # Compound/exotic-unit kinds are intentionally absent -> they keep their declared unit.
    _SI_UNIT_FOR_KIND = {
        "length": "m", "mass": "kg", "time": "s", "temperature": "K",
        "velocity": "m/s", "acceleration": "m/s^2", "force": "N", "energy": "J",
        "power": "W", "pressure": "Pa", "frequency": "Hz", "current": "A",
        "voltage": "V", "charge": "C", "amount": "mol", "angle": "rad",
    }

    def _si_range(self, var_data: dict, slc: SliceBundle, graph: object, econ: str,
                  world: WorldState, convert) -> tuple[float, float, str | None]:
        """(lo, hi, unit) for fabrication in the quantity_kind's canonical SI unit when one
        is defined and the conversion is available. DKG valid_range / appears_in thresholds
        are stated in the variable's OWN unit and converted to SI here (self-validating: on a
        failed/unknown conversion the raw var-unit range is kept); the per-kind fallback table
        is already SI. Sampling every value of a kind in ONE canonical unit makes values+units
        uniform; ground_truth converts SI -> the corpus @enforce_units code-true unit (C2-5)."""
        from .physics_eval_bridge import physics_range
        si_unit = self._SI_UNIT_FOR_KIND.get(econ)
        var_unit = var_data.get("unit")
        vr = var_data.get("valid_range") or {}
        lo = hi = None
        raw_unit = None
        try:
            if vr.get("min") is not None and vr.get("max") is not None:
                lo, hi, raw_unit = float(vr["min"]), float(vr["max"]), var_unit
        except (TypeError, ValueError):
            lo = hi = None
        if lo is None and vr.get("min") is None:
            for ai in var_data.get("appears_in", []):
                if ai.get("equation_id", "") in slc.eq_ids:
                    thr = ai.get("threshold") or {}
                    if thr.get("min") is not None and thr.get("max") is not None:
                        t_lo, t_hi = float(thr["min"]), float(thr["max"])
                        if t_lo < t_hi:
                            lo, hi, raw_unit = t_lo, t_hi, var_unit
                            break
        if lo is None or hi is None or not (lo < hi):
            lo, hi = physics_range(econ, None)   # per-kind SI table (already SI)
            raw_unit = si_unit
        target = raw_unit
        if convert and si_unit and raw_unit and raw_unit != si_unit:
            try:
                a, b = convert(lo, raw_unit, si_unit), convert(hi, raw_unit, si_unit)
                lo, hi = (a, b) if a <= b else (b, a)
                target = si_unit
            except Exception:  # noqa: BLE001 — unparseable / dim-incompatible var unit
                target = raw_unit  # keep the var unit; ground_truth still converts it (C2-5)
        return lo, hi, (target or var_unit)

    @staticmethod
    def _force_unit_for_param(slc: SliceBundle, graph: object, param_key: str, convert) -> str | None:
        """The corpus @enforce_units CODE-TRUE unit for ``param_key`` in this slice's function(s),
        read from the live corpus module reachable via the ``convert`` callable's globals (the
        ``convert`` passed in IS the corpus ``convert_units``, whose ``__globals__`` is the corpus
        namespace, where every @enforce_units-wrapped function exposes ``.input_units``). Returns
        None when unavailable (no corpus / undecorated function / no declared unit) so the caller
        falls back to the generic per-kind SI unit. This is what lets the fabricator land each
        value in the unit the function body actually assumes -- converting nm->1e-9 m, MA->1e6 A,
        eV->1.602e-19 J, ... -- instead of a per-kind SI guess that the executor must later
        reconcile (and that the prompt-author may relabel without converting)."""
        mod = getattr(convert, "__globals__", None)
        if not isinstance(mod, dict):
            return None
        for eq_id in slc.eq_ids:
            try:
                eqd = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except Exception:  # noqa: BLE001
                continue
            if not any((iv.get("param_key") == param_key) for iv in eqd.get("input_variables", [])):
                continue
            fn = mod.get((eqd.get("func_name") or "").strip())
            iu = getattr(fn, "input_units", None) or {}
            u = iu.get(param_key)
            if not u:  # DKG param_key may differ in CASE from the function signature param
                u = {k.lower(): v for k, v in iu.items()}.get(param_key.lower())
            if u:
                return str(u)
        return None

    def _collect_input_anchors(self, slc: SliceBundle, graph: object) -> dict[str, dict]:
        """param_key -> anchor spec for inputs the corpus TABULATES.

        Read off the `input_anchors` field the DKG postprocess stamps on a CONSUMER
        equation, so resolving an anchor needs nothing but the nodes already being
        fabricated for. Each spec carries the tabulated {key: value} map inline, so no
        corpus code runs here.

        The binding is CURATED, never inferred: matching a table to a parameter by unit or
        quantity-kind is ambiguous at best (debye_model_heat_capacity takes TWO kelvin
        params, `t` and `theta_d`) and confidently wrong at worst (a work-function table
        unit-matches the vacuum-level parameter, a different physical quantity). A param
        claimed by more than one table is skipped rather than arbitrated.
        """
        anchors: dict[str, dict] = {}
        claimed_twice: set[str] = set()
        for eq_id in slc.eq_ids:
            try:
                eq = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            for pk, spec in ((eq or {}).get("input_anchors") or {}).items():
                if not isinstance(spec, dict) or not spec.get("values"):
                    continue
                if pk in anchors and anchors[pk].get("source_function") != spec.get(
                        "source_function"):
                    claimed_twice.add(pk)
                    continue
                anchors[pk] = spec
        for pk in claimed_twice:
            anchors.pop(pk, None)
        return anchors

    def fabricate(self, slc: SliceBundle, graph: object, world: WorldState,
                  convert=None) -> InputSet:
        rng = random.Random(world.seed)
        leaf_vars = graph.leaf_variables(slc.eq_ids)  # type: ignore[attr-defined]
        values: dict[str, float | list[float] | str] = {}
        units: dict[str, str] = {}
        source_ranges: dict[str, tuple[float, float] | list[str]] = {}
        provenance: dict[str, dict[str, str]] = {}

        # Inputs the corpus tabulates, so a real material property can be used instead of a
        # plausible invention. Gated on the world flag: the anchor draws from the rng, so an
        # unflagged run fabricates exactly as before even for a slice that COULD anchor.
        anchors = self._collect_input_anchors(slc, graph) if world.use_fact_anchors else {}
        # Never anchor a param the GT engine will OVERWRITE with a routed upstream output.
        # The engine writes the producing step's result into that param, so an anchored
        # value would be stated in the prompt and then silently not be the value the
        # computation consumed -- a self-inflicted internal contradiction. Uses the engine's
        # OWN routing rule so the two cannot disagree about what "routed" means.
        if anchors:
            try:
                from .ground_truth import routed_links

                routed_pks = {
                    pk
                    for pairs in routed_links(graph, slc.eq_ids).values()
                    for _src, pk, *_c in pairs
                }
            except Exception:  # noqa: BLE001 -- never let the guard's absence anchor blindly
                routed_pks = set(anchors)
            for pk in routed_pks:
                anchors.pop(pk, None)

        # Detect which param_keys need array inputs
        array_params = self._detect_array_params(slc, graph)

        # Pick one array length for this case so paired arrays (e.g. returns
        # and benchmark_returns) have equal length — required by np.cov etc.
        array_n: int | None = None
        if array_params:
            lo_n, hi_n = _PERIOD_RANGES.get(world.time_horizon, (12, 60))
            array_n = rng.randint(lo_n, hi_n)

        # Detect categorical params: param_key -> list of allowed string values
        categorical_params = self._detect_categorical_params(slc, graph)

        # Detect integer-valued params (quantum numbers / counts / mode indices) so they
        # are drawn as whole numbers, never a continuous float (deterministic/keyless path).
        int_params = integer_param_keys(slc, graph)

        for var_id in sorted(leaf_vars):
            try:
                var_data = graph.node_data(var_id)  # type: ignore[attr-defined]
            except KeyError:
                continue

            econ = var_data.get("economic_type") or "other"
            lo, hi, fab_unit = self._si_range(var_data, slc, graph, econ, world, convert)
            param_key = self._resolve_param_key(var_id, var_data, slc, graph)
            if not param_key:
                continue
            # FORCE-UNIT TARGETING: fabricate in the function's @enforce_units CODE-TRUE unit, not
            # merely a generic per-kind SI -- so a force-unit != generic-SI (nm, MA, eV, barn, G, ...)
            # carries the real conversion factor (nm->1e-9 m, MA->1e6 A) and the value+unit recorded
            # for the prompt is the one the GT actually computes in (no silent scale-split / relabel).
            # Falls back to the SI unit when the force-unit is unknown/unconvertible (executor still
            # reconciles), so undecorated functions and the deterministic path are unchanged.
            force_u = self._force_unit_for_param(slc, graph, param_key, convert)
            if force_u and convert and fab_unit and force_u != fab_unit:
                try:
                    a2, b2 = convert(lo, fab_unit, force_u), convert(hi, fab_unit, force_u)
                    lo, hi = (a2, b2) if a2 <= b2 else (b2, a2)
                    fab_unit = force_u
                except Exception:  # noqa: BLE001 — unconvertible -> keep SI; executor still converts
                    pass
            # Value + its UNIT travel together: each value is fabricated in (and recorded with) the
            # corpus code-true unit when known, else the kind's canonical SI unit.
            if fab_unit:
                units[param_key] = fab_unit

            if param_key in anchors:
                # FACT ANCHOR: take a real tabulated value instead of sampling. The key is
                # drawn over sorted() keys so the choice depends only on the case seed, not
                # on corpus dict ordering. The table's unit is converted to the same
                # code-true unit the sampled path would have used, so nothing downstream can
                # tell an anchored input from a fabricated one except by its provenance.
                spec = anchors[param_key]
                tbl: dict[str, float] = spec["values"]
                key = rng.choice(sorted(tbl))
                raw = float(tbl[key])
                src_unit = str(spec.get("unit") or "") or fab_unit or ""
                aval = raw
                if convert and fab_unit and src_unit and src_unit != fab_unit:
                    try:
                        aval = float(convert(raw, src_unit, fab_unit))
                    except Exception:  # noqa: BLE001 -- unconvertible: keep the tabulated
                        aval = raw     # value and record the unit it is actually in
                        units[param_key] = src_unit
                vals = sorted(float(v) for v in tbl.values())
                values[param_key] = aval
                source_ranges[param_key] = (vals[0], vals[-1])
                provenance[param_key] = {
                    "source_function": str(spec.get("source_function") or ""),
                    "key": str(key),
                    "unit": units.get(param_key, fab_unit or ""),
                    "method": "corpus_lookup",
                }
            elif param_key in categorical_params:
                val: float | list[float] | str = rng.choice(categorical_params[param_key])
                values[param_key] = val
                source_ranges[param_key] = categorical_params[param_key]
            elif param_key in array_params:
                val = self._sample_array(rng, lo, hi, econ, world, n=array_n)
                values[param_key] = val
                source_ranges[param_key] = (lo, hi)
            elif param_key in int_params:
                val = _sample_integer(rng, lo, hi)
                values[param_key] = val
                source_ranges[param_key] = (lo, hi)
            else:
                val = self._sample_realistic(rng, lo, hi, econ, world)
                values[param_key] = val
                source_ranges[param_key] = (lo, hi)

        # Post-fabrication: enforce accounting identity coherence (scalars only)
        values = self._enforce_coherence(values, world)

        # FIX-6: recompute physics-locked inputs from their anchors. Must run AFTER every
        # sampling step, or the derived value is overwritten by an independent draw.
        for _note in apply_input_derivations(values, self._slice_func_names(slc, graph)):
            log.debug("  %s", _note)

        return InputSet(values=values, units=units, fabrication_mode="range_coherent",
                        source_ranges=source_ranges, provenance=provenance)

    @staticmethod
    def _slice_func_names(slc: SliceBundle, graph: object) -> list[str]:
        """`func_name` for every equation in the slice; silently skips unresolvable ids."""
        out: list[str] = []
        for eq_id in getattr(slc, "eq_ids", ()) or ():
            try:
                fn = graph.node_data(eq_id).get("func_name")  # type: ignore[attr-defined]
            except Exception:  # noqa: BLE001 - a missing node must not break fabrication
                continue
            if fn:
                out.append(fn)
        return out

    def describe(self, slc: SliceBundle, graph: object, world: WorldState,
                 convert=None) -> dict:
        """Per-case SCALAR input spec for LLM value selection: param_key -> {economic_type,
        unit, valid_range, range_lo/hi, description, symbol}. Mirrors fabricate's leaf
        enumeration but samples nothing. Array/categorical params are omitted (those stay
        deterministic); only scalar inputs are offered to the value-choosing LLM."""
        spec: dict[str, dict] = {}
        leaf_vars = graph.leaf_variables(slc.eq_ids)  # type: ignore[attr-defined]
        categorical = self._detect_categorical_params(slc, graph)
        arrays = self._detect_array_params(slc, graph)
        # A FACT-ANCHORED input is pinned to a real tabulated value, so it is not offered to
        # the value chooser at all: a band for it could only move the value off the table it
        # is attributed to.
        anchored = (set(self._collect_input_anchors(slc, graph))
                    if world.use_fact_anchors else set())
        for var_id in sorted(leaf_vars):
            try:
                var_data = graph.node_data(var_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            param_key = self._resolve_param_key(var_id, var_data, slc, graph)
            if not param_key or param_key in categorical or param_key in arrays:
                continue
            if param_key in anchored:
                continue
            econ = var_data.get("economic_type") or "other"
            lo, hi, su = self._si_range(var_data, slc, graph, econ, world, convert)
            # Advertise the function's @enforce_units CODE-TRUE unit (not a generic per-kind SI) so
            # the value-chooser LLM picks within the band the function body assumes; convert the
            # range with the real factor. Falls back to SI when the force-unit is unknown.
            force_u = self._force_unit_for_param(slc, graph, param_key, convert)
            if force_u and convert and su and force_u != su:
                try:
                    a2, b2 = convert(lo, su, force_u), convert(hi, su, force_u)
                    lo, hi = (a2, b2) if a2 <= b2 else (b2, a2)
                    su = force_u
                except Exception:  # noqa: BLE001
                    pass
            spec[param_key] = {
                "economic_type": econ,
                "unit": su or var_data.get("unit"),  # advertise the code-true (or SI) unit the LLM should use
                "valid_range": var_data.get("valid_range"),
                "range_lo": lo,
                "range_hi": hi,
                "description": (var_data.get("definition_short")
                                or var_data.get("precise_description") or ""),
                "symbol": var_data.get("symbol"),
            }
        # Cross-input COUPLING predicates for this slice: the hard condition_evaluable
        # constraints where one input forces a tighter range on another (e.g.
        # n*wavelength<=2*d_spacing, T<Tc). Fed to the value-chooser so it selects a
        # mutually-coherent set, then re-verified deterministically by eval_predicates.
        # Reserved key (value is a list, not a param dict); the chooser pops it.
        constraints: list[str] = []
        seen_c: set[str] = set()
        for eq_id in slc.eq_ids:
            try:
                eqd = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            for ic in (eqd.get("implicit_constraints") or []):
                if ic.get("binding") != "hard":
                    continue
                ce = (ic.get("condition_evaluable") or "").strip()
                if ce and ce not in seen_c:
                    seen_c.add(ce)
                    constraints.append(ce)
        if constraints:
            spec["__coupling_constraints__"] = constraints
        # Slice CONTEXT for cross-equation coherence: what each equation computes, its inputs,
        # and its output kind/unit. The value-chooser uses this to spot couplings that are NOT
        # encoded as predicates (e.g. break frequencies fixing B and gamma in a GRB afterglow)
        # and to DERIVE coupled inputs from anchors instead of sampling them independently.
        # Reserved key (value is a dict, not a param dict); the chooser pops it.
        equations: list[dict] = []
        for eq_id in slc.eq_ids:
            try:
                eqd = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            outv = eqd.get("output_variable") or {}
            equations.append({
                "func_name": eqd.get("func_name") or eq_id,
                "computes": (eqd.get("human_name")
                             or eqd.get("return_description") or ""),
                "formula": (eqd.get("formula") or eqd.get("formal_definition") or ""),
                "inputs": [iv.get("param_key") for iv in (eqd.get("input_variables") or [])
                           if iv.get("param_key")],
                "output_unit": (eqd.get("return_unit")
                                or (outv.get("unit") if isinstance(outv, dict) else None)),
                "output_kind": outv.get("economic_type") if isinstance(outv, dict) else None,
            })
        if equations:
            spec["__slice_context__"] = {
                "equations": equations,
                "note": ("These equations form ONE dynamical problem; any input shared or "
                         "physically linked across them must describe one system at one epoch "
                         "in one reference frame."),
            }
        return spec

    @staticmethod
    def _detect_array_params(slc: SliceBundle, graph: object) -> set[str]:
        """Inspect equation code to find param_keys that need array inputs."""
        needs_array: set[str] = set()
        for eq_id in slc.eq_ids:
            try:
                eq_data = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            code = (eq_data.get("implementations") or {}).get("python", {}).get("code", "")
            if not code or not _ARRAY_SIGNALS.search(code):
                continue
            # This equation uses statistical functions — all its input param_keys
            # that are named like return/price series probably need arrays.
            # More precisely: find param_keys that the code wraps with np.asarray/pd.Series.
            for iv in eq_data.get("input_variables", []):
                pk = iv.get("param_key", "")
                if not pk:
                    continue
                # Check if this specific param_key is converted to an array in the code
                if re.search(rf"np\.(?:asarray|array)\(\s*{re.escape(pk)}\b", code):
                    needs_array.add(pk)
                elif re.search(rf"pd\.Series\(\s*{re.escape(pk)}\b", code):
                    needs_array.add(pk)
                elif re.search(rf"np\.(?:std|cov|var|mean)\(\s*{re.escape(pk)}\b", code):
                    needs_array.add(pk)
                elif re.search(rf"empyrical\.\w+\(\s*{re.escape(pk)}\b", code):
                    needs_array.add(pk)
        return needs_array

    @staticmethod
    def _detect_categorical_params(slc: SliceBundle, graph: object) -> dict[str, list[str]]:
        """Detect params with allowed string values by scanning equation code.

        A param is categorical iff the equation code compares it to string
        literals (``pk == 'value'`` or ``pk in [...]``).  This is the ground
        truth — the code IS what will execute.  The ``how_used`` text is then
        mined only for *confirmed* categoricals to discover values from
        if/else branches not explicit in the code.
        """
        categoricals: dict[str, set[str]] = {}

        for eq_id in slc.eq_ids:
            try:
                eq_data = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            code = (eq_data.get("implementations") or {}).get("python", {}).get("code", "")
            if not code:
                continue
            for iv in eq_data.get("input_variables", []):
                pk = iv.get("param_key", "")
                if not pk:
                    continue
                # Pattern 1: pk == 'value' or pk != 'value'
                vals = re.findall(
                    rf"\b{re.escape(pk)}\b\s*[=!]=\s*['\"]([^'\"]+)['\"]", code,
                )
                if vals:
                    categoricals.setdefault(pk, set()).update(vals)
                # Pattern 2: pk in ['v1', 'v2'] or pk in ('v1', 'v2')
                in_match = re.search(
                    rf"\b{re.escape(pk)}\b\s+in\s+[\[({{]([^)\]}}]+)[\])\}}]", code,
                )
                if in_match:
                    in_vals = re.findall(r"['\"]([^'\"]+)['\"]", in_match.group(1))
                    if in_vals:
                        categoricals.setdefault(pk, set()).update(in_vals)

        # Supplement from how_used text (only for confirmed categoricals)
        # to capture values from implicit else branches
        for eq_id in slc.eq_ids:
            try:
                eq_data = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            for iv in eq_data.get("input_variables", []):
                pk = iv.get("param_key", "")
                if pk not in categoricals:
                    continue
                how_used = iv.get("how_used", "")
                if not how_used:
                    continue
                hw_vals = re.findall(r"'(\w+)'", how_used)
                categoricals[pk].update(hw_vals)

        return {pk: sorted(vals) for pk, vals in categoricals.items()}

    @staticmethod
    def _sample_array(
        rng: random.Random, lo: float, hi: float, econ: str, world: WorldState,
        *, n: int | None = None,
    ) -> list[float]:
        """Generate a realistic time series for a return/price variable.

        If *n* is given it is used directly (ensures paired arrays like
        ``returns`` and ``benchmark_returns`` have equal length).  Otherwise
        the length is sampled from ``_PERIOD_RANGES`` based on
        ``world.time_horizon``.
        """
        if n is None:
            lo_n, hi_n = _PERIOD_RANGES.get(world.time_horizon, (12, 60))
            n = rng.randint(lo_n, hi_n)

        mean = (lo + hi) / 2
        spread = (hi - lo) / 2
        vol = max(spread * 0.3, 0.01)
        series = [round(rng.gauss(mean, vol), 6) for _ in range(n)]
        series = [max(lo, min(hi, v)) for v in series]
        return series

    @staticmethod
    def _enforce_coherence(values: dict[str, float | list[float]], world: WorldState) -> dict[str, float | list[float]]:
        """Deliberate no-op: physics has no name-based cross-input coherence to enforce here.

        The finance fork applied accounting identities at fabrication time (revenue>expenses,
        assets>liabilities, integer shares, enterprise value ~ entity scale, ...). Physics has
        no such universal scalar identities keyed on variable names. Real physics coherence is a
        PER-SLICE property of the equations' hard coupling predicates (e.g.
        n*wavelength<=2*d_spacing, T<Tc) and the dimensionless regime ratios (v/c, GM/rc^2) --
        neither of which can be enforced from a variable name alone. So coherence is enforced
        downstream, where the couplings are known:
          * regime_gate.eval_preconditions + check_regime    -- the GT gate (authority)
          * rejection sampling in Pipeline.generate_gt_only  -- deterministic path
          * the max-effort, coupling-aware LLM value_chooser -- keyed path
        Returning values unchanged also removes the finance-key leak: a physics input that
        happened to be named 'revenue'/'expenses'/'taxes'/... would otherwise be silently
        mutated by the inherited finance rules (red_team_report2 H6).
        """
        return values

    def fabricate_variants(
        self, slc: SliceBundle, graph: object, world: WorldState, n: int = 5
    ) -> list[InputSet]:
        results: list[InputSet] = []
        for i in range(n):
            varied = WorldState(
                seed=world.seed + i + 1,
                regime=world.regime,
                jurisdiction=world.jurisdiction,
                entity_type=world.entity_type,
                accounting_basis=world.accounting_basis,
                currency=world.currency,
                fx_source_currency=world.fx_source_currency,
                time_horizon=world.time_horizon,
                notation_convention=world.notation_convention,
                visibility_regime=world.visibility_regime,
                stressor_budget=world.stressor_budget,
                timestamp=world.timestamp,
            )
            results.append(self.fabricate(slc, graph, varied))
        return results

    @staticmethod
    def _sample_realistic(
        rng: random.Random, lo: float, hi: float, econ: str, world: WorldState
    ) -> float:
        # Log-uniform across multi-decade physical ranges (energy/length/time/pressure
        # span many orders of magnitude); uniform otherwise. ~4 significant figures
        # (plan2 ENG-5). Finance rate/price/currency rounding is gone.
        if lo > 0 and hi > 0 and (hi / lo) >= 1e4:
            raw = math.exp(rng.uniform(math.log(lo), math.log(hi)))
        else:
            raw = rng.uniform(lo, hi)
        if econ in ("dimensionless", "angle", "solid_angle"):
            return round(raw, 4)
        if raw == 0.0:
            return 0.0
        digits = 3 - int(math.floor(math.log10(abs(raw))))
        return round(raw, digits)

    def sample_from_ranges(self, ranges: dict, world: WorldState,
                           seed_offset: int = 0) -> tuple[dict[str, float], dict[str, str]]:
        """Draw ONE value per parameter within the value-chooser's physics-sane SI range.

        This is the deterministic 'random chooser' (step 2 of the diversity design):
        the value-chooser supplies, per input, a regime-coherent ``[min, max]`` band (in
        SI), and this samples within it -- log-uniform across multi-decade physical ranges,
        uniform otherwise -- seeded by ``world.seed`` so the N cases of a seed SPREAD across
        each band. A constant of nature has ``min == max`` and is therefore PINNED (zero
        variance); every other input gets genuine per-case variance. ``seed_offset`` lets the
        pipeline rejection-resample within the SAME ranges (perturbed seed) when the regime /
        coupling gate rejects a draw. Returns ``(values, units)``."""
        rng = random.Random((world.seed or 0) + 7919 * (seed_offset + 1))
        values: dict[str, float] = {}
        units: dict[str, str] = {}
        for pk in sorted(ranges):
            r = ranges[pk]
            if not isinstance(r, dict):
                continue
            try:
                lo, hi = float(r["min"]), float(r["max"])
            except (KeyError, TypeError, ValueError):
                continue
            if not (math.isfinite(lo) and math.isfinite(hi)):
                continue
            if hi < lo:
                lo, hi = hi, lo
            econ = r.get("econ") or r.get("economic_type") or "other"
            u = r.get("unit")
            if u:
                units[pk] = str(u)
            if hi <= lo:                       # constant of nature / pinned -> zero variance
                values[pk] = lo
            elif _is_integer_param(econ, None, r.get("integer")):
                values[pk] = _sample_integer(rng, lo, hi)
            else:
                values[pk] = self._sample_realistic(rng, lo, hi, econ, world)
        return values, units

    def _get_range(
        self,
        var_data: dict,
        slc: SliceBundle,
        graph: object,
        econ: str,
        world: WorldState,
    ) -> tuple[float, float]:
        # Physics ranges driven by quantity_kind (the economic_type slot) + LLM
        # valid_range, via the bridge's per-kind physical table -- NOT the finance
        # clamps/defaults (plan2 ENG-5). valid_range wins inside physics_range().
        from .physics_eval_bridge import physics_range

        lo, hi = physics_range(econ, var_data.get("valid_range"))

        # PER-APPEARANCE BAND WINS over the variable's global valid_range.
        #
        # These two came from different places and only one of them is what the GT gate enforces:
        #
        #   valid_range   ONE band per VARIABLE NODE, shared across every equation that uses it.
        #                 1183 variables are shared across 5892 (variable, equation) pairs, so it
        #                 is homonym-collapsed by construction -- `var:z--dimensionless` carries a
        #                 cosmological-redshift band of 0..10, which a nuclear atomic number then
        #                 inherits.
        #   threshold     the appearance row written by dkg_physics_input_domain_apply.py S2 from
        #                 the corpus `input_domain` -- PER FUNCTION, per parameter, and the exact
        #                 band `regime_gate.check_input_domain_bands` rejects against at GT build.
        #
        # The old precedence consulted `threshold` ONLY when the variable had no valid_range min,
        # i.e. the homonym-collapsed global band beat the per-function one. So the sampler drew
        # from one source of truth while the gate rejected against another, and the two were never
        # intersected -- the mechanism behind the ~40% of generations discarded at GT with
        # PHYSICS_ENFORCE_INPUT_DOMAIN=1 (changes_vm_2, filed there as still-open and worked around
        # by setting the flag to 0, which also disables the band protection entirely).
        #
        # Preferring the appearance band makes the sampler draw inside the band the gate enforces.
        # It is also strictly the better physics: a per-function reviewed bound beats a band
        # averaged over every homonym of the same symbol.
        for ai in var_data.get("appears_in", []):
            if ai.get("equation_id", "") in slc.eq_ids:
                thr = ai.get("threshold") or {}
                if thr.get("min") is not None and thr.get("max") is not None:
                    t_lo, t_hi = float(thr["min"]), float(thr["max"])
                    if t_lo < t_hi:
                        lo, hi = t_lo, t_hi
                        break

        # Regime cap: a velocity feeding a non-relativistic consumer must stay <~0.1c
        # so the classical formula's GT is in-regime (plan2 CR-1 / FIX-R5).
        if econ == "velocity":
            from .regime_gate import velocity_cap
            fns: list[str] = []
            for eq_id in slc.eq_ids:
                try:
                    fns.append(graph.node_data(eq_id).get("func_name", ""))
                except Exception:
                    pass
            cap = velocity_cap(fns)
            if cap is not None:
                lo, hi = max(lo, -cap), min(hi, cap)
        return (lo, hi)

    def _resolve_param_key(
        self,
        var_id: str,
        var_data: dict,
        slc: SliceBundle,
        graph: object,
    ) -> str | None:
        for ai in var_data.get("appears_in", []):
            eq_id = ai.get("equation_id", "")
            if eq_id in slc.eq_ids and ai.get("param_key"):
                return ai["param_key"]

        for eq_id in slc.eq_ids:
            try:
                eq_data = graph.node_data(eq_id)  # type: ignore[attr-defined]
            except KeyError:
                continue
            for iv in eq_data.get("input_variables", []):
                if iv.get("variable_id") == var_id and iv.get("param_key"):
                    return iv["param_key"]

        name = var_data.get("canonical_name", var_id.split(":")[-1])
        return name.replace(" ", "_").replace("-", "_").lower()


class BasicFeasibilityCompiler:
    """Validate fabricated inputs: no NaN/Inf, all required param_keys present."""

    def validate(
        self,
        slc: SliceBundle,
        world: WorldState,
        inputs: InputSet,
        graph: object,
    ) -> FeasibilityResult:
        violations: list[str] = []
        for k, v in inputs.values.items():
            if isinstance(v, str):
                allowed = inputs.source_ranges.get(k)
                if isinstance(allowed, list) and v not in allowed:
                    violations.append(f"{k}={v!r} not in {allowed}")
                continue
            if isinstance(v, list):
                for i, x in enumerate(v):
                    if math.isnan(x) or math.isinf(x):
                        violations.append(f"{k}[{i}] is {x}")
            elif math.isnan(v) or math.isinf(v):
                violations.append(f"{k} is {v}")

        # Integer-valued inputs (quantum numbers, counts, mode indices) must be whole numbers:
        # a fractional value (e.g. a particle-in-a-box index of 19.84) is unphysical GT. This is
        # the backstop -- the fabricator already samples these as integers; this catches a stray
        # float (e.g. a non-integer band edge from the LLM value chooser) so the case re-samples.
        for k in integer_param_keys(slc, graph):
            v = inputs.values.get(k)
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                continue
            if abs(float(v) - round(float(v))) > 1e-9:
                violations.append(f"{k}={v} must be an integer (quantum number / count / mode index)")

        return FeasibilityResult(
            feasible=len(violations) == 0,
            violations=tuple(violations),
            repaired=False,
        )

    def repair(
        self,
        slc: SliceBundle,
        world: WorldState,
        inputs: InputSet,
        graph: object,
    ) -> InputSet:
        cleaned: dict[str, float | list[float]] = {}
        for k, v in inputs.values.items():
            if isinstance(v, list):
                cleaned[k] = [1.0 if (math.isnan(x) or math.isinf(x)) else x for x in v]
            elif math.isnan(v) or math.isinf(v):
                cleaned[k] = 1.0
            else:
                cleaned[k] = v
        # Carry `units` and `provenance` through the rebuild. Repair only replaces non-finite
        # NUMBERS; it must not also erase what unit each value is in or where a real
        # tabulated value came from. (`units` was dropped here before, which silently
        # un-labelled every value in a repaired case.)
        return InputSet(
            values=cleaned,
            units=inputs.units,
            fabrication_mode=inputs.fabrication_mode + "_repaired",
            source_ranges=inputs.source_ranges,
            provenance=inputs.provenance,
        )


# ---------------------------------------------------------------------------
# LLM-based categorical detection (module-level helpers)
# ---------------------------------------------------------------------------

_CATEGORICAL_SYSTEM_PROMPT = """\
You are a financial domain expert analyzing function parameter descriptions.
For each parameter, determine if it is CATEGORICAL — meaning it accepts only
a closed set of discrete allowed values (like 'call'/'put', 'daily'/'monthly',
True/False, 'c'/'ct'/'n', 'discrete'/'continuous', etc.).

Rules:
- A parameter is categorical if its description specifies a fixed set of
  allowed options that the user must choose from.
- Quoted strings in the description that are EXAMPLES or REFERENCES
  (e.g. textbook quotes, formula notation like 'y_t = c + ...') are NOT
  allowed values.
- Boolean parameters (True/False) count as categorical.
- Numeric parameters with defaults (like timeperiod=14) are NOT categorical.
- If the description just mentions terms in quotes as part of an explanation
  but doesn't restrict the input to those values, it is NOT categorical.

Return a JSON object mapping param_key -> list of allowed values (as strings).
Only include parameters that ARE categorical. Omit non-categorical ones.
Example: {"option_type": ["call", "put"], "constant": ["True", "False"]}
"""


def _regex_detect_categoricals(candidates: list[dict[str, str]]) -> dict[str, list[str]]:
    """Regex fallback: extract single-quoted strings from how_used."""
    categoricals: dict[str, list[str]] = {}
    for c in candidates:
        allowed = re.findall(r"'([^']+)'", c["how_used"])
        if allowed:
            categoricals[c["param_key"]] = allowed
    return categoricals


def _llm_detect_categoricals(candidates: list[dict[str, str]]) -> dict[str, list[str]] | None:
    """Call LLM to classify which params are categorical. Returns None if unavailable."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key and not openrouter_key:
        return None

    user_prompt = "Analyze these parameters and return ONLY the categorical ones:\n\n"
    for c in candidates:
        user_prompt += f"param_key: {c['param_key']}\nhow_used: {c['how_used']}\n\n"

    try:
        if api_key:
            text = _call_anthropic(api_key, user_prompt)
        else:
            text = _call_openrouter(openrouter_key, user_prompt)

        # Parse JSON from response
        raw = _extract_json(text)
        if not isinstance(raw, dict):
            log.warning("LLM categorical detection returned non-dict: %s", type(raw))
            return None

        # Validate: every value must be a list of strings
        result: dict[str, list[str]] = {}
        for k, v in raw.items():
            if isinstance(v, list) and all(isinstance(x, str) for x in v) and len(v) >= 2:
                result[k] = v
        return result

    except Exception as e:
        log.warning("LLM categorical detection failed: %s", e)
        return None


def _call_anthropic(api_key: str, user_prompt: str) -> str:
    model = "claude-haiku-4-5-20251001"
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": model,
                "max_tokens": 64000,
                "temperature": 0.0,
                "system": _CATEGORICAL_SYSTEM_PROMPT,
                "messages": [{"role": "user", "content": user_prompt}],
            },
        )
    data = resp.json()
    if "error" in data:
        raise ValueError(data["error"].get("message", str(data["error"])))
    return data["content"][0]["text"]


def _call_openrouter(api_key: str, user_prompt: str) -> str:
    model = "google/gemini-2.5-flash"
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": _CATEGORICAL_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                "max_tokens": 64000,
                "temperature": 0.0,
            },
        )
    data = resp.json()
    if "error" in data:
        raise ValueError(data["error"].get("message", str(data["error"])))
    return data["choices"][0]["message"]["content"]


def _extract_json(text: str) -> Any:
    """Extract JSON from LLM output, stripping markdown fences if present."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```\w*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return json.loads(text)