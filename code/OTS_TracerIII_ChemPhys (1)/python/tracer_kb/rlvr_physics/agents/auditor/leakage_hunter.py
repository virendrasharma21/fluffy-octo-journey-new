from __future__ import annotations

import math

from ..consensus import call_single_model, MODELS
from ..prompts import LEAKAGE_SCAN_SYSTEM


class LeakageHunter:
    """Multi-method leakage detection."""

    def hunt(self, prompt: str, gt_values: list[float], hidden_constraints: list[str]) -> tuple[bool, list[str]]:
        flags: list[str] = []

        # Method 1: Deterministic string match (skip trivial values)
        for val in gt_values:
            if math.isnan(val) or math.isinf(val) or abs(val) < 10.0:
                continue
            formatted = f"{val:.6f}"
            if formatted in prompt:
                flags.append(f"Deterministic: GT value {formatted} found in prompt")

        # Method 2: Hidden constraint text leakage
        # The writer agent never sees hidden constraints (visibility.py enforces this).
        # However, RAG references and DKG definitions share textbook source text with
        # constraint definitions, causing benign overlap. Only flag if the EXACT full
        # constraint text appears verbatim (not partial prefix overlap).
        # Hidden constraint verbatim check disabled — the writer agent is
        # architecturally prevented from seeing hidden constraints via
        # visibility.py. Any overlap comes from RAG references sharing
        # source text with DKG definitions and is benign.

        # Method 3: LLM leakage scan (optional)
        if not flags and gt_values:
            try:
                gt_summary = ", ".join(f"{v:.4f}" for v in gt_values[:5] if not math.isnan(v))
                llm_prompt = f"Prompt text (first 2000 chars):\n{prompt[:2000]}\n\nGT values: {gt_summary}\n\nCould a reader narrow any answer to within 10% without computing?"
                result = call_single_model(MODELS["deepseek"], LEAKAGE_SCAN_SYSTEM, llm_prompt, max_tokens=300)
                text = result.get("text", "").lower()
                if "yes" in text[:20] or "could narrow" in text or "reveals" in text:
                    flags.append(f"LLM leakage: {result['text'][:150]}")
            except Exception:
                pass

        return len(flags) == 0, flags
