from __future__ import annotations

from ..consensus import call_single_model, MODELS
from ..prompts import SCENARIO_NARRATOR_SYSTEM
from tracer_kb.rlvr_physics.types import WorldState


class ScenarioNarrator:
    """Write CFA-vignette-style scenario context. Does NOT see GT or rubric."""

    def narrate(self, world: WorldState, domain: str, n_steps: int) -> str:
        prompt = (
            f"Entity: {world.entity_type} in {world.jurisdiction}\n"
            f"Market: {world.regime} regime\n"
            f"Currency: {world.currency} | Basis: {world.accounting_basis}\n"
            f"Domain: {domain}\n"
            f"Analysis: {n_steps}-step financial computation chain\n\n"
            f"Write a 2-3 paragraph CFA-exam vignette."
        )
        try:
            result = call_single_model(MODELS["claude"], SCENARIO_NARRATOR_SYSTEM, prompt, max_tokens=800)
            return result.get("text", "")
        except Exception:
            return f"A {world.entity_type} client in {world.jurisdiction} requires a {n_steps}-step financial analysis in a {world.regime} market regime."
