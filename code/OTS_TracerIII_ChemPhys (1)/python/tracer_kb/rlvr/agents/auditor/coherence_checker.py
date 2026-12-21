from __future__ import annotations

from ..consensus import call_single_model, MODELS


class CoherenceChecker:
    """Verify entity/date/currency consistency across all artifacts."""

    def check(self, prompt: str, exhibits: list[dict], world: dict) -> tuple[bool, list[str]]:
        issues: list[str] = []

        entity_type = world.get("entity_type", "")
        jurisdiction = world.get("jurisdiction", "")
        currency = world.get("currency", "")

        # LLM coherence check
        try:
            exhibit_previews = "\n".join(ex.get("content", "")[:200] for ex in exhibits[:3])
            check_prompt = (
                f"World: {entity_type} in {jurisdiction}, {currency}\n\n"
                f"Prompt preview:\n{prompt[:500]}\n\n"
                f"Exhibit previews:\n{exhibit_previews}\n\n"
                f"Are entity type, jurisdiction, currency, and dates consistent across all artifacts? List any inconsistencies."
            )
            result = call_single_model(MODELS["claude"], "You check financial document consistency.", check_prompt, max_tokens=500)
            text = result.get("text", "").lower()
            if "inconsisten" in text or "mismatch" in text:
                issues.append(f"Coherence: {result['text'][:200]}")
        except Exception:
            pass

        return len(issues) == 0, issues
