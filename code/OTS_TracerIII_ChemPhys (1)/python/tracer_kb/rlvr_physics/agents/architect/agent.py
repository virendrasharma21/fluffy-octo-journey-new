"""Architect agent — selects slice, designs world, writes intent."""

from __future__ import annotations

from tracer_kb.rlvr_physics.types import SliceBundle

from ..contracts import ArchitectOutput
from .intent_writer import IntentWriter
from .slice_explorer import SliceExplorer
from .world_designer import WorldDesigner


class ArchitectAgent:
    """Selects slice, designs world, writes intent."""

    def __init__(self) -> None:
        self.explorer = SliceExplorer()
        self.world_designer = WorldDesigner()
        self.intent_writer = IntentWriter()

    def run(
        self,
        graph,
        seed_eq_id: str,
        seed: int = 42,
        max_depth: int = 6,
        min_steps: int = 8,
    ) -> ArchitectOutput:
        chain = self.explorer.find_chain(graph, seed_eq_id, max_depth)
        if len(chain) < min_steps:
            msg = f"Chain from {seed_eq_id} has only {len(chain)} steps (need {min_steps})"
            raise ValueError(msg)

        world = self.world_designer.design(graph, chain, seed)

        var_manifest: dict[str, str] = {}
        leaf_vars = graph.leaf_variables(chain)
        for var_id in leaf_vars:
            try:
                var = graph.node_data(var_id)
                var_manifest[var_id] = var.get("source_type", "other")
            except KeyError:
                var_manifest[var_id] = "other"

        domains: set[str] = set()
        caps: set[str] = set()
        for eq_id in chain:
            try:
                eq = graph.node_data(eq_id)
                for d in eq.get("domain", []):
                    domains.add(d)
                for c in eq.get("category_assignments", []):
                    caps.add(c.get("category", ""))
            except KeyError:
                continue

        intent = self.intent_writer.write_intent(chain, domains, graph)

        all_vars: set[str] = set()
        for eq_id in chain:
            try:
                eq = graph.node_data(eq_id)
                for iv in eq.get("input_variables", []):
                    vid = iv.get("variable_id")
                    if vid:
                        all_vars.add(vid)
                out = (eq.get("output_variable") or {}).get("variable_id")
                if out:
                    all_vars.add(out)
            except KeyError:
                continue

        slice_bundle = SliceBundle(
            eq_ids=tuple(chain),
            var_ids=tuple(sorted(all_vars)),
            topology_class="deep_chain",
            d_c_estimate=0.0,
            capability_tags=tuple(sorted(caps - {""})),
            rationale=f"Deep chain from {seed_eq_id}, depth {max_depth}, {len(chain)} executable steps",
        )

        return ArchitectOutput(
            slice_bundle=slice_bundle,
            world_state=world,
            intent=intent,
            variable_manifest=var_manifest,
        )
