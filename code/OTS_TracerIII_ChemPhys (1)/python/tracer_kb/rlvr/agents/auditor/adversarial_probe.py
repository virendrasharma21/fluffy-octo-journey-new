from __future__ import annotations

from ..consensus import call_single_model, MODELS
from ..prompts import ADVERSARIAL_PROBE_SYSTEM


class AdversarialProbe:
    """Red-team the prompt for shortcuts and exploits."""

    def probe(self, prompt: str, rubric_summary: str) -> tuple[list[str], list[str]]:
        """Returns (critical_issues, warnings)."""
        try:
            probe_prompt = f"Prompt:\n{prompt[:3000]}\n\nRubric summary:\n{rubric_summary[:1000]}\n\nRed-team this case."
            result = call_single_model(MODELS["deepseek"], ADVERSARIAL_PROBE_SYSTEM, probe_prompt, max_tokens=1000)
            text = result.get("text", "")

            criticals: list[str] = []
            warnings: list[str] = []
            for line in text.split("\n"):
                line_lower = line.lower()
                if "critical" in line_lower:
                    criticals.append(line.strip())
                elif "major" in line_lower or "warning" in line_lower:
                    warnings.append(line.strip())

            return criticals, warnings
        except Exception:
            return [], []
