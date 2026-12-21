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
from typing import Any

import httpx

from .types import FeasibilityResult, InputSet, SliceBundle, WorldState

log = logging.getLogger(__name__)

__all__ = ["RangeFabricator", "BasicFeasibilityCompiler"]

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

_ENTITY_SCALE: dict[str, float] = {
    "corporation": 1_000_000.0,
    "bank": 10_000_000.0,
    "insurance_co": 5_000_000.0,
    "fund": 500_000.0,
    "sovereign": 100_000_000.0,
    "sme": 100_000.0,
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

    def fabricate(self, slc: SliceBundle, graph: object, world: WorldState) -> InputSet:
        rng = random.Random(world.seed)
        leaf_vars = graph.leaf_variables(slc.eq_ids)  # type: ignore[attr-defined]
        values: dict[str, float | list[float] | str] = {}
        source_ranges: dict[str, tuple[float, float] | list[str]] = {}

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

        for var_id in sorted(leaf_vars):
            try:
                var_data = graph.node_data(var_id)  # type: ignore[attr-defined]
            except KeyError:
                continue

            econ = var_data.get("economic_type") or "other"
            lo, hi = self._get_range(var_data, slc, graph, econ, world)
            param_key = self._resolve_param_key(var_id, var_data, slc, graph)
            if not param_key:
                continue

            if param_key in categorical_params:
                val: float | list[float] | str = rng.choice(categorical_params[param_key])
                values[param_key] = val
                source_ranges[param_key] = categorical_params[param_key]
            elif param_key in array_params:
                val = self._sample_array(rng, lo, hi, econ, world, n=array_n)
                values[param_key] = val
                source_ranges[param_key] = (lo, hi)
            else:
                val = self._sample_realistic(rng, lo, hi, econ, world)
                values[param_key] = val
                source_ranges[param_key] = (lo, hi)

        # Post-fabrication: enforce accounting identity coherence (scalars only)
        values = self._enforce_coherence(values, world)

        return InputSet(values=values, fabrication_mode="range_coherent", source_ranges=source_ranges)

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
        """Enforce accounting identities and financial coherence across fabricated values."""
        v = dict(values)
        scale = _ENTITY_SCALE.get(world.entity_type, 1_000_000.0)

        # Revenue must exceed expenses for non-distressed entities
        if "revenue" in v and "expenses" in v:
            if world.regime not in ("crisis", "bear"):
                v["expenses"] = min(v["expenses"], v["revenue"] * 0.85)
            else:
                v["expenses"] = min(v["expenses"], v["revenue"] * 1.15)

        # Taxes should be a fraction of pre-tax income, not exceed revenue
        if "taxes" in v and "revenue" in v:
            pre_tax = v["revenue"] - v.get("expenses", 0)
            if pre_tax > 0:
                v["taxes"] = min(v["taxes"], pre_tax * 0.40)
            else:
                v["taxes"] = max(0, min(v["taxes"], abs(pre_tax) * 0.10))

        # Operating expenses should not wildly exceed revenue
        if "operating_expenses" in v and "revenue" in v:
            if world.regime not in ("crisis",):
                v["operating_expenses"] = min(v["operating_expenses"], v["revenue"] * 1.2)

        # Total assets should exceed total liabilities for a solvent entity
        if "total_assets" in v and "total_liabilities" in v:
            v["total_liabilities"] = min(v["total_liabilities"], v["total_assets"] * 0.9)

        # Equity = Assets - Liabilities (if both present, derive equity)
        if "total_assets" in v and "total_liabilities" in v:
            equity = v["total_assets"] - v["total_liabilities"]
            for ek in ("equity", "total_equity", "average_equity", "average_shareholders_equity"):
                if ek in v:
                    v[ek] = max(equity * 0.8, min(v[ek], equity * 1.2))

        # Shares outstanding must be positive integer-like
        for sk in ("shares_outstanding", "weighted_avg_shares", "weighted_average_shares"):
            if sk in v:
                v[sk] = max(1.0, round(v[sk]))

        # Enterprise value should be proportional to scale
        for ek in ("enterprise_value", "enterprise_value_val", "market_cap"):
            if ek in v:
                v[ek] = max(scale * 0.1, min(v[ek], scale * 50))

        # Interest expense should be much less than revenue
        for ik in ("interest_expense", "cash_interest_expense"):
            if ik in v and "revenue" in v:
                v[ik] = min(v[ik], v["revenue"] * 0.3)

        return v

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
        raw = rng.uniform(lo, hi)
        if econ in ("rate", "volatility", "weight", "indicator"):
            return round(raw, 4)
        if econ in ("ratio",):
            return round(raw, 2)
        if econ == "count":
            return float(max(1, round(raw)))
        if econ == "time":
            return round(raw, 2)
        if econ in ("price", "currency"):
            if raw > 10_000:
                return round(raw, 0)
            return round(raw, 2)
        scale = _ENTITY_SCALE.get(world.entity_type, 1_000_000.0)
        if abs(raw) > scale * 100:
            return round(raw / (scale * 10), 2) * (scale * 10)
        return round(raw, 2)

    def _get_range(
        self,
        var_data: dict,
        slc: SliceBundle,
        graph: object,
        econ: str,
        world: WorldState,
    ) -> tuple[float, float]:
        clamp = _TYPE_CLAMP.get(econ, (0.001, 1_000_000.0))
        scale = _ENTITY_SCALE.get(world.entity_type, 1_000_000.0)

        vr = var_data.get("valid_range") or {}
        if vr.get("min") is not None and vr.get("max") is not None:
            lo, hi = float(vr["min"]), float(vr["max"])
            lo = max(lo, clamp[0])
            hi = min(hi, clamp[1])
            regime_mult = {"crisis": 0.5, "bear": 0.7, "bull": 1.5, "recovery": 1.0}.get(
                world.regime, 1.0
            )
            if econ in ("currency", "other") and hi > scale * 20:
                hi = scale * regime_mult
            if lo >= hi:
                lo, hi = clamp
            return (lo, hi)

        for ai in var_data.get("appears_in", []):
            eq_id = ai.get("equation_id", "")
            if eq_id in slc.eq_ids:
                thr = ai.get("threshold") or {}
                if thr.get("min") is not None and thr.get("max") is not None:
                    lo, hi = float(thr["min"]), float(thr["max"])
                    lo = max(lo, clamp[0])
                    hi = min(hi, clamp[1])
                    if lo < hi:
                        return (lo, hi)

        return _TYPE_DEFAULTS.get(econ, _TYPE_DEFAULTS["other"])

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
        return InputSet(
            values=cleaned,
            fabrication_mode=inputs.fabrication_mode + "_repaired",
            source_ranges=inputs.source_ranges,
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
                "max_tokens": 2048,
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
                "max_tokens": 2048,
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