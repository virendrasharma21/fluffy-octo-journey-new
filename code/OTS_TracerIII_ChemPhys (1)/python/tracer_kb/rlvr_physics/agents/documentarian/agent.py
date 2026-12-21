from __future__ import annotations

import math

from tracer_kb.rlvr_physics.types import ExhibitSet, SliceBundle, InputSet, GroundTruth, WorldState
from ..contracts import ArchitectOutput, ExecutorOutput, DocumentarianOutput
from ..visibility import AgentRole, redact_for_agent
from .exhibit_planner import ExhibitPlanner
from .document_drafter import DocumentDrafter
from .realism_polisher import RealismPolisher
from .noise_injector import NoiseInjector


class DocumentarianAgent:
    """Synthesize exhibits with LLM polish, value embedding, noise injection."""

    def __init__(self, noise_level: float = 0.8):
        self.planner = ExhibitPlanner()
        self.drafter = DocumentDrafter()
        self.polisher = RealismPolisher()
        self.noise_injector = NoiseInjector()
        self.noise_level = noise_level

    def run(
        self,
        architect_output: ArchitectOutput,
        executor_output: ExecutorOutput,
        graph,
    ) -> DocumentarianOutput:
        slc = architect_output.slice_bundle
        world = architect_output.world_state
        inputs = executor_output.input_set
        gt = executor_output.ground_truth

        # 1. Plan documents
        doc_plan = self.planner.plan(
            architect_output.variable_manifest, graph, list(slc.eq_ids)
        )

        # 2. Draft exhibits
        exhibits = self.drafter.draft(slc, inputs, gt, graph, world, self.noise_level)

        # 3. Verify no non-trivial GT OUTPUT values leaked into exhibits
        gt_outputs: set[str] = set()
        for step in gt.steps:
            if step.output is not None and not math.isnan(step.output) and abs(step.output) > 0.01:
                gt_outputs.add(f"{step.output:.6f}")

        for ex in exhibits.exhibits:
            for gt_str in gt_outputs:
                if gt_str in ex.content:
                    raise ValueError(
                        f"GT output value {gt_str} leaked into exhibit {ex.exhibit_id}"
                    )

        # 4. Build noise manifest
        noise_descriptions: list[str] = []
        for ex in exhibits.exhibits:
            if ex.noise_values:
                noise_descriptions.append(
                    f"{ex.exhibit_id}: {len(ex.noise_values)} distractors "
                    f"({', '.join(list(ex.noise_values.keys())[:3])})"
                )

        return DocumentarianOutput(
            exhibit_set=exhibits,
            value_location_map=dict(exhibits.value_locations),
            noise_manifest=tuple(noise_descriptions),
        )
