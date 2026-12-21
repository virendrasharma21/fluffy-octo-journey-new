"""LLM-assisted sanity checking for computed ground truth values."""

from __future__ import annotations

import math

from ..consensus import MODELS, call_single_model
from ..prompts import SANITY_CHECKER_SYSTEM


class SanityChecker:
    """LLM-verify that computed values make financial sense."""

    def check(self, steps: list[dict], world_regime: str, entity_type: str) -> list[str]:
        """Return list of warnings for implausible values."""
        warnings: list[str] = []
        for step in steps:
            if step.get("status") != "ok" or step.get("output") is None:
                continue
            val = step["output"]
            func = step.get("func_name", "?")

            if math.isnan(val) or math.isinf(val):
                warnings.append(f"{func}: NaN/Inf output")
                continue

            if "margin" in func or "ratio" in func or "return" in func:
                if abs(val) > 10:
                    warnings.append(f"{func}: extreme ratio/margin value {val:.4f} (>1000%)")

            if "rate" in func and abs(val) > 1:
                warnings.append(f"{func}: rate {val:.4f} exceeds 100%")

        if len(steps) > 5 and warnings:
            try:
                summary = "\n".join(
                    f"  {s['func_name']}: {s['output']}"
                    for s in steps[:10]
                    if s.get("output") is not None
                )
                prompt = (
                    f"Entity: {entity_type}, regime: {world_regime}\n"
                    f"Computed chain:\n{summary}\n\n"
                    f"Are these values financially plausible? List any concerns."
                )
                result = call_single_model(MODELS["deepseek"], SANITY_CHECKER_SYSTEM, prompt, max_tokens=500)
                llm_text = result.get("text", "")
                if "concern" in llm_text.lower() or "implausible" in llm_text.lower():
                    warnings.append(f"LLM sanity: {llm_text[:200]}")
            except Exception:  # noqa: BLE001
                pass

        return warnings
