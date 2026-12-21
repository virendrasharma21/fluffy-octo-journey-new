"""Pipeline orchestrator wiring all RLVR protocols together."""

from __future__ import annotations

import hashlib
import sys
from typing import Any

from .distribution import QuotaDistributionDesigner
from .exhibit_gen import TemplateExhibitGenerator
from .executor import DKGExecutor
from .physics_eval_bridge import PhysicsExecutor
from .fabricator import RangeFabricator
from .feasibility import DKGFeasibilityCompiler
from .graph import DKGGraph
from .ground_truth import compute_ground_truth
from .renderer import CompoundSequentialRenderer
from .rubric import DKGRubricCompiler
from .slicer import (
    ChainStrategy,
    ScoredStrategy,
    SingleEquationStrategy,
    slice_from_equations,
)
from .types import (
    CanonicalTruthBundle,
    ExhibitSet,
    GenerationRequest,
    GroundTruth,
    InputSet,
    SliceBundle,
    TestCase,
    WorldState,
)
from .world import DKGWorldSampler

__all__ = ["Pipeline"]

_STRATEGIES: dict[str, type] = {
    "single": SingleEquationStrategy,
    "chain": ChainStrategy,
    "scored": ScoredStrategy,
}

# Coordinate-transform functions (the DKG's own cart/cyl/sph converters) used to make
# --require-coordinate-transform actually exercise a coordinate change: if the slice has
# none, pull one in so its GT step grades the conversion (numeric, deterministic).
_COORD_XFORM_TOKENS = (
    "to-cartesian", "to-spherical", "to-cylindrical",
    "cartesian-to", "spherical-to", "cylindrical-to", "jacobian",
)
_COORD_XFORM_PREFERRED = (
    "eq:spherical-to-cartesian", "eq:cartesian-to-spherical",
    "eq:cylindrical-to-cartesian", "eq:cartesian-to-cylindrical",
)


def _has_coordinate_transform(eq_ids) -> bool:
    return any(any(tok in str(e) for tok in _COORD_XFORM_TOKENS) for e in eq_ids)


def _ensure_coordinate_transform(graph: object, eq_ids: list[str], seed: int) -> list[str]:
    """If no coordinate-transform function is in the slice, append one (deterministic
    pick) so --require-coordinate-transform genuinely requires a coordinate change. The
    appended id is dropped by slice_from_equations if absent from the graph."""
    if _has_coordinate_transform(eq_ids):
        return eq_ids
    n = len(_COORD_XFORM_PREFERRED)
    for i in range(n):
        cand = _COORD_XFORM_PREFERRED[(seed + i) % n]
        try:
            graph.node_data(cand)  # type: ignore[attr-defined]
            return list(eq_ids) + [cand]
        except KeyError:
            continue
    return eq_ids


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
        physics_corpus_path: str | None = None,
    ) -> None:
        self.dkg_path = dkg_path
        self.noise_level = noise_level
        self.physics_corpus_path = physics_corpus_path

        if use_constraint_graph:
            from python.tracer_kb.kb.graph.constraint_source import ConstraintGraphSource
            from python.tracer_kb.kb.executor import ProcedureExecutor

            cgs = ConstraintGraphSource().load(dkg_path)
            self.graph = cgs
            self.engine = ProcedureExecutor(kb=cgs.kb)
        else:
            self.graph = DKGGraph().load(dkg_path)
            if physics_corpus_path:
                self.engine = PhysicsExecutor(physics_corpus_path)
            else:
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

        # RAISE on a failed step inside the slice -- never silently drop a broken
        # value or collapse the chain (plan2 PHYS-04). 'skipped' (missing inputs /
        # data-file) is tolerated and filtered out below.
        failed = [s for s in gt.steps if s.status == "failed"]
        if failed:
            raise ValueError(
                "GT failed for: " + "; ".join(f"{s.equation_id} ({s.error})" for s in failed)
            )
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
    # Ground-truth-only (deterministic; no exhibits/prose/render) -- plan2 M1c
    # ------------------------------------------------------------------

    def generate_gt_only(
        self,
        seed: int | None = None,
        seed_eq_id: str | None = None,
        max_depth: int = 3,
        require_coordinate_transform: bool = False,
        require_frame_change: bool = False,
        eq_ids: list[str] | None = None,
        value_chooser=None,
        use_fact_anchors: bool = False,
    ) -> tuple[WorldState, SliceBundle, Any, GroundTruth, Any, tuple[str, ...]]:
        """Deterministic slice -> fabricate -> GT -> rubric, with NO exhibit/prose/
        render lane (those are the finance-vocab modules, deferred to M2). Returns
        (world, slice, inputs, ground_truth, rubric, hidden_constraints). A failed
        step RAISES (plan2 PHYS-04); 'skipped' steps are filtered out."""
        world = WorldState(
            seed=seed if seed is not None else 0,
            regime="lab", jurisdiction="-", entity_type="-", accounting_basis="-",
            currency="-", fx_source_currency="-", time_horizon="annual",
            notation_convention="SI", visibility_regime="explicit",
            stressor_budget=0.0, timestamp="1970-01-01",
            use_fact_anchors=use_fact_anchors,
        )
        request = GenerationRequest(
            target_difficulty=(0.0, 1.0), target_capabilities=(),
            target_topology=None, target_doc_types=None, split="train",
        )

        if eq_ids is not None:
            # Combined dynamical-problem case: use the EXPLICIT equation set the driver
            # already chose+expanded (seed + group-mates + y_as_x chain). For
            # --require-coordinate-transform, ensure a coordinate-transform function is
            # present so the case genuinely exercises a coordinate change (its GT step
            # grades the conversion -- numeric, deterministic).
            ids = list(eq_ids)
            if require_coordinate_transform:
                ids = _ensure_coordinate_transform(self.graph, ids, seed if seed is not None else 0)
            slc = slice_from_equations(self.graph, ids)
        else:
            kwargs: dict[str, Any] = {}
            if seed_eq_id:
                kwargs["seed_eq_id"] = seed_eq_id
            if max_depth != 3:
                kwargs["max_depth"] = max_depth
            slc = self.strategy.select(self.graph, world, request, **kwargs)

        _conv = getattr(self.engine, "convert_units", None)  # corpus convert_units (SI fabrication)
        inputs = self.fabricator.fabricate(slc, self.graph, world, convert=_conv)
        llm_used = False
        ranges = None

        def _draw(seed_offset: int = 0):
            """Draw one in-band value per input (seeded by the case + seed_offset) and merge onto the
            fabricated inputs -- only the ranged params are overwritten; the rest keep their values."""
            sv, su = self.fabricator.sample_from_ranges(ranges, world, seed_offset=seed_offset)
            if not sv:
                return None
            mv = dict(inputs.values)
            mu = dict(inputs.units)
            for _k, _v in sv.items():
                # A FACT-ANCHORED input is a real tabulated value, not a band to draw in:
                # overwriting it would move the value off the table while the prompt still
                # names the material it came from. The chooser is not offered these keys
                # (describe() withholds them), so this is the belt to that braces.
                if _k in mv and _k not in inputs.provenance:
                    mv[_k] = _v
            for _k, _u in su.items():
                if _k in mv and _u and _k not in inputs.provenance:
                    mu[_k] = str(_u)
            # FIX-6: the ranged path samples each input independently too, so the physics-locked
            # partners must be recomputed here as well -- otherwise a derivation applied during
            # deterministic fabrication is silently undone the moment the LLM-ranged draw wins.
            from .fabricator import apply_input_derivations
            apply_input_derivations(mv, self.fabricator._slice_func_names(slc, self.graph))
            return InputSet(values=mv, units=mu, fabrication_mode="llm_ranged",
                            source_ranges=inputs.source_ranges,
                            provenance=inputs.provenance)

        if value_chooser is not None:
            # The value-chooser (opus 4.8) returns a physics-sane SI RANGE per input -- regime-valid,
            # cross-equation coherent, with ONLY constants of nature zero-width -- computed once per
            # slice. A deterministic sampler then draws ONE value per input WITHIN each band (seeded
            # by the case seed), so the cases are heterogeneous yet physical: variety comes from the
            # draw, physics from the band. The GT regime/coupling gate stays the authority -- a draw
            # it rejects is RESAMPLED within the same bands before any deterministic fallback. Any
            # input the chooser omits keeps its fabricated value.
            try:
                spec = self.fabricator.describe(slc, self.graph, world, convert=_conv)  # type: ignore[attr-defined]
                ranges = value_chooser(spec) or None
            except Exception:  # noqa: BLE001
                ranges = None
            if ranges:
                drawn = _draw(0)
                if drawn is not None:
                    inputs = drawn
                    llm_used = True

        def _redrawable(g):
            return any(
                s.status == "failed" and any(
                    t in (s.error or "") for t in ("regime/precondition", "non-finite"))
                for s in g.steps
            )

        if llm_used:
            gt = compute_ground_truth(slc, inputs, self.graph, self.engine)
            _att = 0
            while _redrawable(gt) and _att < 8:
                # A draw hit the regime/coupling gate -> RESAMPLE within the SAME physics-sane bands
                # (rejection sampling; the couplings are inequalities -> positive measure -> high pass
                # rate) with a perturbed seed, before any deterministic fallback.
                _att += 1
                drawn = _draw(_att)
                if drawn is None:
                    break
                inputs = drawn
                gt = compute_ground_truth(slc, inputs, self.graph, self.engine)
            if _redrawable(gt):
                # Bands could not yield an in-regime coherent draw in the budget -> deterministic
                # fabrication + rejection sampling so the case still yields with regime-correct GT.
                llm_used = False
                inputs = self.fabricator.fabricate(slc, self.graph, world, convert=_conv)
        if not llm_used:
            # Deterministic path (incl. LLM fallback): validate/repair against valid_range, then
            # rejection-sample inputs the regime/precondition gate (or finiteness) rejects, so
            # wrong-regime GT is never produced AND the case still yields (plan2 CR-1 / FIX-R6).
            # Bounded, deterministic per seed. Coherent LLM-chosen values skip this.
            feas = self.feasibility.validate(slc, world, inputs, self.graph)
            if not feas.feasible:
                inputs = self.feasibility.repair(slc, world, inputs, self.graph)
            gt = compute_ground_truth(slc, inputs, self.graph, self.engine)
            attempt = 0
            while attempt < 24 and _redrawable(gt):
                attempt += 1
                inputs = self.fabricator.fabricate(
                    slc, self.graph, world.model_copy(update={"seed": world.seed + 7919 * attempt}),
                    convert=_conv)
                feas = self.feasibility.validate(slc, world, inputs, self.graph)
                if not feas.feasible:
                    inputs = self.feasibility.repair(slc, world, inputs, self.graph)
                gt = compute_ground_truth(slc, inputs, self.graph, self.engine)
        failed = [s for s in gt.steps if s.status == "failed"]
        ok = tuple(s.equation_id for s in gt.steps if s.status == "ok")
        if eq_ids is not None:
            # Combined explicit slice (no-cap union): non-executable equations
            # (callable-arg / matrix / non-finite) are DROPPED and logged, never
            # raised -- else a large union would almost never all-execute. Only
            # status=='ok' steps survive, so wrong GT is never enshrined (PHYS-04).
            if not ok:
                raise ValueError("combined slice: no equations executed successfully")
            if failed:
                print(
                    f"[gt] combined slice dropped {len(failed)} non-executable "
                    f"equation(s): {', '.join(s.equation_id for s in failed)}",
                    file=sys.stderr,
                )
        else:
            if failed:
                raise ValueError(
                    "GT failed for: " + "; ".join(f"{s.equation_id} ({s.error})" for s in failed)
                )
            if not ok:
                raise ValueError(f"no equations executed successfully for seed {seed}")

        slc = SliceBundle(
            eq_ids=ok, var_ids=slc.var_ids, topology_class=slc.topology_class,
            d_c_estimate=slc.d_c_estimate, capability_tags=slc.capability_tags,
            rationale=slc.rationale + " (gt_only ok)",
        )
        # --require-coordinate-transform pulled a coordinate-transform function into the
        # slice above (its GT step grades the conversion). --require-frame-change is
        # BEST-EFFORT and never rejects: the generator records the status and computes the
        # boosted ground truth. Neither flag rejects a case here.
        _ = require_frame_change
        gt_f = GroundTruth(
            steps=tuple(s for s in gt.steps if s.status == "ok"), execution_order=ok,
        )
        rubric = self.rubric_compiler.compile(slc, gt_f, self.graph, None)

        hidden: list[str] = []
        for eq_id in slc.eq_ids:
            for ic in self.graph.node_data(eq_id).get("implicit_constraints", []):
                if ic.get("never_stated"):
                    hidden.append(ic.get("constraint", ""))
        return world, slc, inputs, gt_f, rubric, tuple(hidden)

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
