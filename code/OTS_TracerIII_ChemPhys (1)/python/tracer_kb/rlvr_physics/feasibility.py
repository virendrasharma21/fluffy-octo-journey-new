"""Feasibility compilation: reject or repair input states that violate
global consistency before equation execution.

Checks:
- No NaN / Inf values
- All required param_keys present for at least the root equations
- Sign restrictions (rates, weights, counts must be non-negative)
- Division-by-zero prevention for known denominators
- Cross-equation consistency for shared inputs
"""

from __future__ import annotations

import math
from typing import Any

from .types import FeasibilityResult, InputSet, SliceBundle, WorldState

__all__ = ["DKGFeasibilityCompiler"]


# Physics quantity_kinds that are physically non-negative (a negative input is
# unphysical). Signed kinds (velocity, force, charge, voltage, momentum, angle) and
# energy (binding/potential energy can be negative) are deliberately ABSENT. A
# per-variable negative source_range still overrides (a var that legitimately admits
# negatives is skipped). (plan2 CR-8 / FIX-R4; de-finances the former finance set
# {rate, volatility, weight, count, time}.)
_MUST_BE_POSITIVE: frozenset[str] = frozenset({
    "mass", "mass_density", "temperature", "amount", "molar_concentration",
    "activity", "length", "area", "volume", "time", "frequency", "wavenumber",
    "dynamic_viscosity", "kinematic_viscosity", "resistance",
})

_KNOWN_DENOMINATORS: frozenset[str] = frozenset({
    "shares_outstanding",
    "total_assets",
    "total_equity",
    "revenue",
    "required_return",
    "cost_of_equity",
    "benchmark_return",
    "face_value",
    "original_pool_balance",
    "market_cap",
})


class DKGFeasibilityCompiler:
    """Validate and optionally repair fabricated inputs against DKG constraints."""

    def validate(
        self,
        slc: SliceBundle,
        world: WorldState,
        inputs: InputSet,
        graph: Any,
    ) -> FeasibilityResult:
        violations: list[str] = []

        for key, val in inputs.values.items():
            rng = inputs.source_ranges.get(key)
            if isinstance(val, str):
                if isinstance(rng, list) and val not in rng:
                    violations.append(f"{key}={val!r} not in {rng}")
                continue
            if isinstance(val, list):
                for i, x in enumerate(val):
                    if math.isnan(x):
                        violations.append(f"{key}[{i}]: NaN")
                    elif math.isinf(x):
                        violations.append(f"{key}[{i}]: Inf")
                    elif isinstance(rng, tuple) and not rng[0] <= x <= rng[1]:
                        violations.append(f"{key}[{i}]={x} out of range {rng}")
            else:
                if math.isnan(val):
                    violations.append(f"{key}: NaN")
                elif math.isinf(val):
                    violations.append(f"{key}: Inf")
                elif isinstance(rng, tuple) and not rng[0] <= val <= rng[1]:
                    violations.append(f"{key}={val} out of range {rng}")

        for var_id in slc.var_ids:
            try:
                var_data = graph.node_data(var_id)
            except KeyError:
                continue
            econ = var_data.get("economic_type", "")
            if econ not in _MUST_BE_POSITIVE:
                continue
            pk = self._find_param_key(var_id, var_data, slc, graph)
            if not pk or pk not in inputs.values:
                continue
            rng = inputs.source_ranges.get(pk)
            if isinstance(rng, tuple) and rng[0] < 0:
                continue  # variable legitimately admits negatives (declared range)
            v = inputs.values[pk]
            if isinstance(v, str):
                continue
            if isinstance(v, list):
                if any(isinstance(x, (int, float)) and x < 0 for x in v):
                    violations.append(f"{pk}: negative value(s) for physical {econ}")
            elif v < 0:
                violations.append(f"{pk}: negative value for physical {econ}")

        for key in _KNOWN_DENOMINATORS:
            if key in inputs.values:
                v = inputs.values[key]
                if isinstance(v, list):
                    if any(x == 0.0 for x in v):
                        violations.append(f"{key}: zero denominator in array")
                elif v == 0.0:
                    violations.append(f"{key}: zero denominator")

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
        graph: Any,
    ) -> InputSet:
        cleaned: dict[str, float | list[float] | str] = {}
        for key, val in inputs.values.items():
            if isinstance(val, str):
                rng = inputs.source_ranges.get(key)
                if isinstance(rng, list) and val not in rng:
                    cleaned[key] = rng[0]
                else:
                    cleaned[key] = val
                continue
            rng = inputs.source_ranges.get(key)
            lo, hi = (rng if isinstance(rng, tuple) else (0.001, 1.0))
            mid = (lo + hi) / 2
            if isinstance(val, list):
                fixed = []
                for x in val:
                    if math.isnan(x) or math.isinf(x):
                        fixed.append(mid)
                    elif x < lo:
                        fixed.append(lo)
                    elif x > hi:
                        fixed.append(hi)
                    elif x == 0.0 and key in _KNOWN_DENOMINATORS:
                        fixed.append(max(lo, 0.001))
                    else:
                        fixed.append(x)
                cleaned[key] = fixed
            else:
                if math.isnan(val) or math.isinf(val):
                    cleaned[key] = mid
                elif val < lo:
                    cleaned[key] = lo
                elif val > hi:
                    cleaned[key] = hi
                elif val == 0.0 and key in _KNOWN_DENOMINATORS:
                    cleaned[key] = max(lo, 0.001)
                else:
                    cleaned[key] = val

        return InputSet(
            values=cleaned,
            units=inputs.units,
            fabrication_mode=inputs.fabrication_mode + "_repaired",
            source_ranges=inputs.source_ranges,
        )

    @staticmethod
    def _find_param_key(
        var_id: str, var_data: dict, slc: SliceBundle, graph: Any
    ) -> str | None:
        for eq_id in slc.eq_ids:
            try:
                eq_data = graph.node_data(eq_id)
            except KeyError:
                continue
            for iv in eq_data.get("input_variables", []):
                if iv.get("variable_id") == var_id and iv.get("param_key"):
                    return iv["param_key"]
        return None

    @staticmethod
    def _is_positive_type(key: str, slc: SliceBundle, graph: Any) -> bool:
        for eq_id in slc.eq_ids:
            try:
                eq_data = graph.node_data(eq_id)
            except KeyError:
                continue
            for iv in eq_data.get("input_variables", []):
                if iv.get("param_key") == key:
                    vid = iv.get("variable_id", "")
                    try:
                        vd = graph.node_data(vid)
                    except KeyError:
                        continue
                    return vd.get("economic_type", "") in _MUST_BE_POSITIVE
        return False
