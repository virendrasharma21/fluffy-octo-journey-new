from __future__ import annotations

from ..consensus import consensus
from ..prompts import CREATIVE_ADVERSARY_SYSTEM


class CreativeAdversary:
    """Invent non-obvious failure modes using multi-LLM consensus."""

    def invent_failures(self, chain_summary: str) -> list[str]:
        """Returns list of failure mode descriptions."""
        try:
            result = consensus(
                CREATIVE_ADVERSARY_SYSTEM,
                f"Equation chain:\n{chain_summary}\n\nInvent 3-5 non-obvious failure modes.",
                model_keys=["claude", "kimi"],
                max_tokens=1000,
            )
            if result.text:
                return [result.text]
        except Exception:
            pass
        return []
