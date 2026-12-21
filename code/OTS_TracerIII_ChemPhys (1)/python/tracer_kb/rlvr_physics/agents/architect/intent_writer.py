"""LLM-assisted pedagogical intent articulation."""

from __future__ import annotations

from ..consensus import MODELS, call_single_model
from ..prompts import ARCHITECT_SYSTEM


class IntentWriter:
    """Articulate pedagogical intent for the case."""

    def write_intent(self, eq_ids: list[str], domains: set[str], graph) -> str:
        eq_names: list[str] = []
        for eq_id in eq_ids[:8]:
            try:
                eq = graph.node_data(eq_id)
                eq_names.append(eq.get("human_name", eq_id))
            except KeyError:
                eq_names.append(eq_id)

        prompt = (
            f"Equation chain ({len(eq_ids)} steps): {' → '.join(eq_names)}\n"
            f"Domains: {', '.join(sorted(domains))}\n\n"
            f"Write a 2-3 sentence pedagogical intent statement: what financial skill "
            f"does this case test, what is the hidden difficulty, what capability does "
            f"it exercise?"
        )
        try:
            result = call_single_model(MODELS["claude"], ARCHITECT_SYSTEM, prompt, max_tokens=300)
            return result.get("text", "")
        except Exception:  # noqa: BLE001
            return f"Tests {len(eq_ids)}-step financial reasoning chain across {', '.join(sorted(domains))}."
