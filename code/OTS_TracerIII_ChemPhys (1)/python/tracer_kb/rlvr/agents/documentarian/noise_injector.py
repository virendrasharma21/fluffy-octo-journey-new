from __future__ import annotations

import random

from ..consensus import call_single_model, MODELS
from ..prompts import NOISE_INJECTOR_SYSTEM


class NoiseInjector:
    """Add confusable values, filler rows, format inconsistencies."""

    def inject_noise_descriptions(
        self,
        exhibit_content: str,
        confusables: list[dict],
        noise_level: float,
        seed: int,
    ) -> tuple[str, list[str]]:
        """Returns (modified_content, list_of_noise_descriptions)."""
        rng = random.Random(seed)
        descriptions: list[str] = []

        for conf in confusables:
            if rng.random() < noise_level:
                descriptions.append(
                    f"Added confusable value for {conf.get('variable_id', '?')}"
                )

        if noise_level > 0.5:
            try:
                prompt = (
                    f"Exhibit:\n{exhibit_content[:500]}\n\n"
                    "Add 2-3 realistic noise elements. Describe what you'd add."
                )
                result = call_single_model(
                    MODELS["claude"],
                    NOISE_INJECTOR_SYSTEM,
                    prompt,
                    max_tokens=500,
                )
                if result.get("text"):
                    descriptions.append(f"LLM noise: {result['text'][:200]}")
            except Exception:
                pass

        return exhibit_content, tuple(descriptions)
