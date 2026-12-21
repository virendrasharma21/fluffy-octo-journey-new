from __future__ import annotations

from ..consensus import call_single_model, MODELS


class StyleEditor:
    """Polish prose for CFA-exam-level quality."""

    def polish(self, text: str, role: str = "prompt") -> str:
        """Polish text. role is 'prompt' or 'response'."""
        if not text or len(text) < 100:
            return text

        system = f"You are a financial document editor. Polish this {role} for professional CFA-exam quality. Preserve ALL numeric values and technical terms exactly. Improve clarity, flow, and formatting only."
        try:
            result = call_single_model(MODELS["kimi"], system, text[:4000], max_tokens=4000)
            polished = result.get("text", "")
            if polished and len(polished) > len(text) * 0.5:
                return polished
        except Exception:
            pass
        return text
