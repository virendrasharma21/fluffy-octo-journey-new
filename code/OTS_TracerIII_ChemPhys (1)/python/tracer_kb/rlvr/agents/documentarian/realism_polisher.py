from __future__ import annotations

from ..consensus import consensus
from ..prompts import REALISM_POLISHER_SYSTEM


class RealismPolisher:
    """Rewrite exhibits for institutional realism using multi-LLM consensus."""

    def polish(self, exhibit_content: str, world_ctx: str) -> str:
        prompt = (
            f"{world_ctx}\n\nOriginal exhibit:\n{exhibit_content}\n\n"
            "Rewrite for institutional realism. PRESERVE ALL NUMERIC VALUES EXACTLY."
        )
        try:
            result = consensus(
                REALISM_POLISHER_SYSTEM,
                prompt,
                model_keys=["gemini", "kimi"],
                max_tokens=2048,
            )
            if result.text and len(result.text) > 100:
                return result.text
        except Exception:
            pass
        return exhibit_content
