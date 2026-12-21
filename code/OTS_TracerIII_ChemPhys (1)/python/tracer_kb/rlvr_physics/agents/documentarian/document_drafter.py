from __future__ import annotations

from tracer_kb.rlvr_physics.exhibit_gen import TemplateExhibitGenerator
from tracer_kb.rlvr_physics.types import ExhibitSet, SliceBundle, InputSet, GroundTruth, WorldState


class DocumentDrafter:
    """Generate base exhibit content using templates."""

    def __init__(self):
        self._gen = TemplateExhibitGenerator()

    def draft(
        self,
        slc: SliceBundle,
        inputs: InputSet,
        gt: GroundTruth,
        graph,
        world: WorldState,
        noise_level: float,
    ) -> ExhibitSet:
        return self._gen.generate(slc, inputs, gt, graph, world, noise_level)
