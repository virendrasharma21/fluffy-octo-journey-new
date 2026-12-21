"""Pipeline orchestrator wiring all RLVR protocols together."""

from __future__ import annotations

import hashlib
from typing import Any

from .distribution import QuotaDistributionDesigner
from .exhibit_gen import TemplateExhibitGenerator
from .executor import DKGExecutor
from .fabricator import RangeFabricator
from .feasibility import DKGFeasibilityCompiler
from .graph import DKGGraph
from .ground_truth import compute_ground_truth
from .renderer import CompoundSequentialRenderer
from .rubric import DKGRubricCompiler
from .slicer import ChainStrategy, ScoredStrategy, SingleEquationStrategy
from .types import (
    CanonicalTruthBundle,
    ExhibitSet,
    GroundTruth,
    SliceBundle,
    TestCase,
)
from .world import DKGWorldSampler

__all__ = ["Pipeline"]

_STRATEGIES: dict[str, type] = {
    "single": SingleEquationStrategy,
    "chain": ChainStrategy,
    "scored": ScoredStrategy,
}


class Pipeline:
    """End-to-end test-case generator.

    Wires together graph loading, world sampling, slicing, input fabrication,
    ground truth execution, rubric compilation, exhibit generation, and prompt
    rendering into a single ``generate_case`` call.
    """

    def __init__(
        self,
        dkg_path: str = "data/graph/dkg_enriched.json",
        strategy: str = "chain",
        exhibits: str = "template",
        noise_level: float = 0.5,
        use_constraint_graph: bool = False,
    ) -> None:
        self.dkg_path = dkg_path
        self.noise_level = noise_level

        if use_constraint_graph:
            from python.tracer_kb.kb.graph.constraint_source import ConstraintGraphSource
            from python.tracer_kb.kb.executor import ProcedureExecutor

            cgs = ConstraintGraphSource().load(dkg_path)
            self.graph = cgs
            self.engine = ProcedureExecutor(kb=cgs.kb)
        else:
            self.graph = DKGGraph().load(dkg_path)
            self.engine = DKGExecutor()

        self.world_sampler = DKGWorldSampler()
        self.distribution = QuotaDistributionDesigner()
        self.fabricator = RangeFabricator()
        self.feasibility = DKGFeasibilityCompiler()
        self.rubric_compiler = DKGRubricCompiler()
        self.renderer = CompoundSequentialRenderer()

        cls = _STRATEGIES.get(strategy, ChainStrategy)
        self.strategy = cls()

        self.exhibit_gen: TemplateExhibitGenerator | None = (
            TemplateExhibitGenerator() if exhibits != "none" else None
        )

    # ------------------------------------------------------------------
    # Single case
    # ------------------------------------------------------------------

    def generate_case(
        self,
        seed: int | None = None,
        seed_eq_id: str | None = None,
        max_depth: int = 3,
    ) -> TestCase:
        world = self.world_sampler.sample(self.graph, seed=seed)
        request = self.distribution.next_request(world)

        # Slice
        kwargs: dict[str, Any] = {}
        if seed_eq_id:
            kwargs["seed_eq_id"] = seed_eq_id
        if max_depth != 3:
            kwargs["max_depth"] = max_depth
        slc = self.strategy.select(self.graph, world, request, **kwargs)

        # Fabricate inputs
        inputs = self.fabricator.fabricate(slc, self.graph, world)

        # Feasibility gate
        feas = self.feasibility.validate(slc, world, inputs, self.graph)
        if not feas.feasible:
            inputs = self.feasibility.repair(slc, world, inputs, self.graph)

        # Ground truth
        gt = compute_ground_truth(slc, inputs, self.graph, self.engine)

        # Filter to successfully executed equations only
        ok_eqs = tuple(s.equation_id for s in gt.steps if s.status == "ok")
        if not ok_eqs:
            raise ValueError(f"no equations executed successfully for seed {seed}")

        slc = SliceBundle(
            eq_ids=ok_eqs,
            var_ids=slc.var_ids,
            topology_class=slc.topology_class,
            d_c_estimate=slc.d_c_estimate,
            capability_tags=slc.capability_tags,
            rationale=slc.rationale + " (filtered to ok)",
        )
        gt_filtered = GroundTruth(
            steps=tuple(s for s in gt.steps if s.status == "ok"),
            execution_order=tuple(s.equation_id for s in gt.steps if s.status == "ok"),
        )

        # Exhibits
        exhibits: ExhibitSet | None = None
        if self.exhibit_gen:
            exhibits = self.exhibit_gen.generate(
                slc, inputs, gt_filtered, self.graph, world, self.noise_level
            )

        # Rubric
        rubric = self.rubric_compiler.compile(slc, gt_filtered, self.graph, exhibits)

        # Render
        rendered = self.renderer.render(
            slc, inputs, gt_filtered, rubric, self.graph, exhibits, world=world
        )

        # Hidden constraints for canonical bundle
        hidden: list[str] = []
        for eq_id in slc.eq_ids:
            eq_data = self.graph.node_data(eq_id)
            for ic in eq_data.get("implicit_constraints", []):
                if ic.get("never_stated"):
                    hidden.append(ic.get("constraint", ""))

        canonical = CanonicalTruthBundle(
            ground_truth=gt_filtered,
            rubric=rubric,
            value_locations=exhibits.value_locations if exhibits else {},
            hidden_constraints=tuple(hidden),
        )

        # Domain tags
        domains: set[str] = set()
        for eq_id in slc.eq_ids:
            for d in self.graph.node_data(eq_id).get("domain", []):
                domains.add(d)

        case_id = hashlib.sha256(
            f"{world.seed}:{':'.join(slc.eq_ids)}".encode()
        ).hexdigest()[:12]

        return TestCase(
            case_id=case_id,
            world=world,
            slice_bundle=slc,
            inputs=inputs,
            canonical=canonical,
            observed=rendered,
            difficulty=slc.d_c_estimate,
            capability_tags=slc.capability_tags,
            domain=", ".join(sorted(domains)),
        )

    # ------------------------------------------------------------------
    # Battery
    # ------------------------------------------------------------------

    def generate_battery(
        self,
        n: int = 5,
        seeds: list[tuple[int, str]] | None = None,
        max_depth: int = 3,
    ) -> list[TestCase]:
        """Generate multiple test cases, skipping failures."""
        cases: list[TestCase] = []
        if seeds:
            for seed, eq_id in seeds:
                try:
                    cases.append(self.generate_case(seed=seed, seed_eq_id=eq_id, max_depth=max_depth))
                except Exception as exc:  # noqa: BLE001
                    print(f"  SKIP {eq_id}: {exc}")
        else:
            for i in range(n):
                try:
                    cases.append(self.generate_case(seed=None))
                except Exception as exc:  # noqa: BLE001
                    print(f"  SKIP case {i + 1}: {exc}")
        return cases
