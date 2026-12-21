"""Executor agent — fabricate inputs, execute GT chain, cross-validate."""

from __future__ import annotations

from tracer_kb.rlvr_physics.executor import DKGExecutor
from tracer_kb.rlvr_physics.fabricator import RangeFabricator
from tracer_kb.rlvr_physics.feasibility import DKGFeasibilityCompiler
from tracer_kb.rlvr_physics.ground_truth import compute_ground_truth
from tracer_kb.rlvr_physics.types import GroundTruth

from ..contracts import ArchitectOutput, ExecutorOutput
from .cross_validator import CrossValidator
from .sanity_checker import SanityChecker


class ExecutorAgent:
    """Fabricate inputs, execute GT chain, cross-validate."""

    def __init__(self) -> None:
        self.fabricator = RangeFabricator()
        self.feasibility = DKGFeasibilityCompiler()
        self.engine = DKGExecutor()
        self.sanity = SanityChecker()
        self.cross_val = CrossValidator()

    def run(self, architect_output: ArchitectOutput, graph) -> ExecutorOutput:
        slc = architect_output.slice_bundle
        world = architect_output.world_state

        inputs = self.fabricator.fabricate(slc, graph, world)

        feas = self.feasibility.validate(slc, world, inputs, graph)
        if not feas.feasible:
            inputs = self.feasibility.repair(slc, world, inputs, graph)

        gt = compute_ground_truth(slc, inputs, graph, self.engine)

        ok_steps = [s for s in gt.steps if s.status == "ok"]
        if not ok_steps:
            msg = "No equations executed successfully"
            raise ValueError(msg)

        ok_eq_ids = tuple(s.equation_id for s in ok_steps)
        filtered_gt = GroundTruth(
            steps=tuple(ok_steps),
            execution_order=ok_eq_ids,
        )

        step_dicts = [s.model_dump() for s in ok_steps]
        warnings = self.sanity.check(step_dicts, world.regime, world.entity_type)

        case_dict = {
            "case_id": "temp",
            "canonical": {"ground_truth": {"steps": step_dicts, "execution_order": list(ok_eq_ids)}},
        }
        cv_passed, cv_issues = self.cross_val.validate(case_dict, graph)
        if cv_issues:
            warnings.extend(cv_issues)

        test_vectors: dict[str, list[dict]] = {}
        for eq_id in ok_eq_ids:
            try:
                eq = graph.node_data(eq_id)
                tvs = (eq.get("cross_validation") or {}).get("test_vectors", [])
                if tvs:
                    test_vectors[eq_id] = tvs
            except KeyError:
                pass

        return ExecutorOutput(
            input_set=inputs,
            ground_truth=filtered_gt,
            cross_validation_passed=cv_passed,
            sanity_warnings=tuple(warnings),
            test_vectors=test_vectors,
        )
