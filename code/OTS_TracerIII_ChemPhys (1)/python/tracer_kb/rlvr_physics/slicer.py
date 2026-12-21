"""Equation subgraph selection strategies."""

from __future__ import annotations

import random

from .types import GenerationRequest, SliceBundle, WorldState

__all__ = [
    "SingleEquationStrategy",
    "ChainStrategy",
    "ScoredStrategy",
    "BatteryGenerator",
    "slice_from_equations",
]


class SingleEquationStrategy:
    """Select a single equation and its direct input/output variables."""

    name = "single"

    def select(
        self,
        graph: object,
        world: WorldState,
        request: GenerationRequest,
        eq_id: str | None = None,
    ) -> SliceBundle:
        if eq_id is None:
            candidates = graph.equation_ids  # type: ignore[attr-defined]
            eq_id = random.Random(world.seed).choice(candidates)

        eq_data = graph.node_data(eq_id)  # type: ignore[attr-defined]
        var_ids = tuple(iv["variable_id"] for iv in eq_data.get("input_variables", []))
        out_var = (eq_data.get("output_variable") or {}).get("variable_id")
        if out_var:
            var_ids = var_ids + (out_var,)

        cats = tuple(c.get("category", "") for c in eq_data.get("category_assignments", []))
        return SliceBundle(
            eq_ids=(eq_id,),
            var_ids=var_ids,
            topology_class="single",
            d_c_estimate=eq_data.get("d_c_score") or 0.0,
            capability_tags=cats,
            rationale=f"single equation: {eq_id}",
        )


class ChainStrategy:
    """Follow FEEDS_INTO edges from a seed equation to build a chain slice."""

    name = "chain"

    def select(
        self,
        graph: object,
        world: WorldState,
        request: GenerationRequest,
        seed_eq_id: str | None = None,
        max_depth: int = 3,
    ) -> SliceBundle:
        rng = random.Random(world.seed)
        if seed_eq_id is None:
            starters = [
                eid
                for eid in graph.equation_ids  # type: ignore[attr-defined]
                if graph.node_data(eid).get("feeds_out_to")  # type: ignore[attr-defined]
            ]
            if not starters:
                starters = graph.equation_ids  # type: ignore[attr-defined]
            seed_eq_id = rng.choice(starters)

        chain = graph.chain_from(seed_eq_id, max_depth=max_depth)  # type: ignore[attr-defined]
        chain = [eid for eid in chain if _has_code(graph.node_data(eid))]  # type: ignore[attr-defined]
        if not chain:
            chain = [seed_eq_id]

        return _compute_bundle(
            graph,
            chain,
            "chain",
            f"chain from {seed_eq_id} depth {max_depth}, {len(chain)} equations",
        )


class ScoredStrategy:
    """Score equations by pagerank + constraint richness, pick top cluster."""

    name = "scored"

    def select(
        self,
        graph: object,
        world: WorldState,
        request: GenerationRequest,
    ) -> SliceBundle:
        rng = random.Random(world.seed + 42)
        scored: list[tuple[str, float]] = []
        for eid in graph.equation_ids:  # type: ignore[attr-defined]
            eq = graph.node_data(eid)  # type: ignore[attr-defined]
            if not _has_code(eq):
                continue
            alg = eq.get("algorithm_scores") or {}
            pr = alg.get("pagerank") or 0.0
            bt = alg.get("betweenness_undirected") or 0.0
            n_cst = len(eq.get("implicit_constraints", [])) + len(eq.get("edge_cases", []))
            tier = eq.get("difficulty_tier") or 3
            score = pr * 0.3 + bt * 0.2 + (n_cst / 20.0) * 0.3 + (tier / 5.0) * 0.2
            scored.append((eid, score))

        scored.sort(key=lambda x: -x[1])
        top = scored[:20]
        seed_eq = rng.choice(top)[0]
        return ChainStrategy().select(graph, world, request, seed_eq_id=seed_eq, max_depth=3)


class BatteryGenerator:
    """Generate N diverse slices using MMR-style dedup."""

    def __init__(self, strategy: object, n: int = 5) -> None:
        self._strategy = strategy
        self._n = n

    def generate(
        self, graph: object, world: WorldState, request: GenerationRequest
    ) -> list[SliceBundle]:
        results: list[SliceBundle] = []
        seen_eqs: set[str] = set()
        attempts = 0
        while len(results) < self._n and attempts < self._n * 10:
            attempts += 1
            varied = WorldState(
                seed=world.seed + attempts,
                regime=world.regime,
                jurisdiction=world.jurisdiction,
                entity_type=world.entity_type,
                accounting_basis=world.accounting_basis,
                currency=world.currency,
                fx_source_currency=world.fx_source_currency,
                time_horizon=world.time_horizon,
                notation_convention=world.notation_convention,
                visibility_regime=world.visibility_regime,
                stressor_budget=world.stressor_budget,
                timestamp=world.timestamp,
            )
            slc = self._strategy.select(graph, varied, request)  # type: ignore[attr-defined]
            overlap = len(set(slc.eq_ids) & seen_eqs) / max(len(slc.eq_ids), 1)
            if overlap < 0.5:
                results.append(slc)
                seen_eqs.update(slc.eq_ids)
        return results


def _has_code(eq_data: dict) -> bool:
    impl = eq_data.get("implementations") or {}
    py = impl.get("python") or {}
    code = py.get("code") or ""
    return bool(code and "def " in code)


def _node_exists(graph: object, eq_id: str) -> bool:
    try:
        graph.node_data(eq_id)  # type: ignore[attr-defined]
        return True
    except KeyError:
        return False


def _compute_bundle(graph: object, eq_ids, topology_class: str, rationale: str) -> SliceBundle:
    """Build a SliceBundle (var ids, capability tags, structural D_C) from a fixed
    equation-id list. Shared by ChainStrategy (chain walk) and slice_from_equations
    (explicit combined slice) so both score difficulty identically."""
    eq_ids = list(eq_ids)
    var_ids: set[str] = set()
    cats: set[str] = set()
    n_hidden = 0
    n_confusable = 0
    n_edge_cases = 0
    for eid in eq_ids:
        eq = graph.node_data(eid)  # type: ignore[attr-defined]
        for iv in eq.get("input_variables", []):
            vid = iv.get("variable_id")
            if vid:
                var_ids.add(vid)
                try:
                    vd = graph.node_data(vid)  # type: ignore[attr-defined]
                    n_confusable += len(vd.get("confusable_with", []))
                except KeyError:
                    pass
        out = (eq.get("output_variable") or {}).get("variable_id")
        if out:
            var_ids.add(out)
        for ic in eq.get("implicit_constraints", []):
            if ic.get("never_stated"):
                n_hidden += 1
        n_edge_cases += len(eq.get("edge_cases", []))
        for c in eq.get("category_assignments", []):
            cats.add(c.get("category", ""))

    # Structural difficulty from graph properties (not reliant on d_c_score)
    leaf_count = len(graph.leaf_variables(eq_ids))  # type: ignore[attr-defined]
    d_c = round(
        0.25 * min(len(eq_ids) / 20.0, 1.0)        # slice size (20 = max)
        + 0.20 * min(leaf_count / 30.0, 1.0)       # extraction complexity
        + 0.20 * min(n_hidden / 50.0, 1.0)         # hidden constraint density
        + 0.15 * min(n_confusable / 10.0, 1.0)     # confusion trap density
        + 0.10 * min(n_edge_cases / 30.0, 1.0)     # edge case coverage
        + 0.10 * min(len(cats) / 5.0, 1.0),        # capability breadth
        4,
    )
    return SliceBundle(
        eq_ids=tuple(eq_ids),
        var_ids=tuple(sorted(var_ids)),
        topology_class=topology_class,
        d_c_estimate=round(d_c / max(len(eq_ids), 1), 3),
        capability_tags=tuple(sorted(cats - {""})),
        rationale=rationale,
    )


def slice_from_equations(graph: object, eq_ids, topology_class: str = "combined") -> SliceBundle:
    """Build a slice from an EXPLICIT equation-id list (no chain walk).

    Used for combined dynamical-problem cases: the driver already chose the seed,
    sampled the problem group, and added the downstream ``feeds_out_to`` (``y_as_x``)
    chain, so step 1 must NOT re-slice -- it executes exactly the given set. Dedupes,
    drops ids absent from the graph, and prefers ids with executable code (falling
    back to any present node so GT execution can still report/drop failures)."""
    uniq = list(dict.fromkeys(str(e) for e in eq_ids))
    present = [e for e in uniq if _node_exists(graph, e)]
    coded = [e for e in present if _has_code(graph.node_data(e))]  # type: ignore[attr-defined]
    kept = coded or present
    # Never drop the SEED (the first id) at slice time: it must reach the GT executor,
    # which is the sole authority for dropping non-executable steps (combined mode
    # drops+logs failures). Without this, an uncoded seed alongside a coded group-mate
    # would silently vanish before execution.
    if uniq and uniq[0] in present and uniq[0] not in kept:
        kept = [uniq[0], *kept]
    return _compute_bundle(
        graph, kept, topology_class, f"combined: {len(kept)} explicit equation(s)"
    )


# --- transform-admissibility predicates (plan2 6 / PHYS-02 / PHYS-11) ---
# Used to gate --require-coordinate-transform / --require-frame-change so those flags
# only apply to slices whose output actually changes under the transform (a no-op
# otherwise). DKG metadata is coarse, so these are heuristics; the runtime return
# shape is the most reliable signal and is also checked downstream.

# Output quantity-kinds (the DKG variable 'economic_type' slot) whose VALUE changes
# under a reference-frame boost. This is the physically correct signal -- a velocity is
# frame-covariant regardless of which frame it was posed in -- so we key on the output's
# quantity-kind, NOT on return_unit/solve_frame (which over-flag rest-frame-invariant
# energies and rest on coarse frame tags).
_FRAME_COVARIANT_KINDS = {
    "velocity", "momentum", "force", "acceleration",
    "angular_velocity", "angular_momentum", "power",
}
# 'energy' is covariant ONLY for energy-of-motion; binding / internal / potential
# energies are rest-frame INVARIANTS, so the energy kind is gated by func-name stem.
_MOTION_ENERGY_STEMS = ("kinetic", "total_energy", "work", "relativistic_energy", "orbital_energy")


def is_coordinate_dependent(eq_data: dict) -> bool:
    """Output whose VALUE changes with the coordinate system: a multi-component
    (vector/tensor) return, or a non-cartesian field/operator result."""
    if (eq_data.get("formula_kind") or "") == "tuple":
        return True
    return (eq_data.get("preferred_coordinate_system") or "").lower() in ("spherical", "cylindrical")


def _output_quantity_kind(eq_data: dict, graph: object) -> str | None:
    """The quantity-kind (economic_type slot) of the equation's output variable."""
    ov = eq_data.get("output_variable") or {}
    vid = ov.get("variable_id")
    if not vid:
        return None
    try:
        return graph.node_data(vid).get("economic_type")  # type: ignore[attr-defined]
    except KeyError:
        return None


def is_frame_dependent(eq_data: dict, graph: object) -> bool:
    """True if the equation's OUTPUT is frame-covariant -- its value changes under a
    reference-frame boost. Keyed on the output variable's quantity-kind (economic_type),
    NOT return_unit/solve_frame: velocity / momentum / force / acceleration /
    angular-momentum / angular-velocity / power always transform; 'energy' transforms
    only for energy-of-motion (kinetic / total / work), since binding / internal /
    potential energies are rest-frame invariants."""
    qk = _output_quantity_kind(eq_data, graph)
    if qk in _FRAME_COVARIANT_KINDS:
        return True
    if qk == "energy":
        return any(s in (eq_data.get("func_name") or "") for s in _MOTION_ENERGY_STEMS)
    return False
