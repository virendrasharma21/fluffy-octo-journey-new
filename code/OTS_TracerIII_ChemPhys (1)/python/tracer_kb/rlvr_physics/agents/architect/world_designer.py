"""LLM-assisted world state sampling with ReAct pattern.

Starts with a deterministic baseline from ``DKGWorldSampler``, then
optionally uses an LLM coherence check to fix inconsistencies.
"""

from __future__ import annotations

from tracer_kb.rlvr_physics.types import WorldState
from tracer_kb.rlvr_physics.world import DKGWorldSampler

from ..consensus import MODELS, call_single_model
from ..prompts import WORLD_DESIGNER_SYSTEM


class WorldDesigner:
    """Sample a coherent world state matching the slice's domains."""

    def design(self, graph, eq_ids: list[str], seed: int) -> WorldState:
        sampler = DKGWorldSampler()
        base_world = sampler.sample(graph, seed=seed)

        domains: set[str] = set()
        for eq_id in eq_ids:
            try:
                eq = graph.node_data(eq_id)
                for d in eq.get("domain", []):
                    domains.add(d)
            except KeyError:
                continue

        try:
            domain_str = ", ".join(sorted(domains))
            prompt = (
                f"Domains in this case: {domain_str}\n"
                f"Proposed world state: regime={base_world.regime}, "
                f"jurisdiction={base_world.jurisdiction}, entity={base_world.entity_type}, "
                f"basis={base_world.accounting_basis}, currency={base_world.currency}\n\n"
                f"Is this world state coherent with these domains? If not, suggest fixes. "
                f"Respond with COHERENT or FIX: <field>=<new_value>"
            )
            result = call_single_model(MODELS["gemini"], WORLD_DESIGNER_SYSTEM, prompt, max_tokens=200)
            text = result.get("text", "")
            if "FIX:" in text:
                base_world = self._apply_fixes(base_world, text)
        except Exception:  # noqa: BLE001 — graceful fallback to deterministic world
            pass

        return base_world

    @staticmethod
    def _apply_fixes(world: WorldState, fix_text: str) -> WorldState:
        """Parse 'FIX: field=value' lines and rebuild world."""
        overrides: dict[str, str] = {}
        for line in fix_text.split("\n"):
            if "FIX:" in line:
                parts = line.split("FIX:")[-1].strip()
                for fix in parts.split(","):
                    if "=" in fix:
                        k, v = fix.split("=", 1)
                        overrides[k.strip()] = v.strip()
        if not overrides:
            return world
        data = world.model_dump()
        data.update(overrides)
        try:
            return WorldState(**data)
        except Exception:  # noqa: BLE001
            return world
