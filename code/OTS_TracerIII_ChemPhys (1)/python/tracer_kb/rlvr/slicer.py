"""Equation subgraph selection strategies."""

from __future__ import annotations

import random

from .types import GenerationRequest, SliceBundle, WorldState

__all__ = ["SingleEquationStrategy", "ChainStrategy", "ScoredStrategy", "BatteryGenerator"]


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

        var_ids: set[str] = set()
        cats: set[str] = set()
        n_hidden = 0
        n_confusable = 0
        n_edge_cases = 0
        for eid in chain:
            eq = graph.node_data(eid)  # type: ignore[attr-defined]
            for iv in eq.get("input_variables", []):
                vid = iv.get("variable_id")
                if vid:
                    var_ids.add(vid)
                    try:
                        vd = graph.node_data(vid)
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
        leaf_count = len(graph.leaf_variables(chain))
        d_c = round(
            0.25 * min(len(chain) / 20.0, 1.0)        # chain length (20 = max)
            + 0.20 * min(leaf_count / 30.0, 1.0)       # extraction complexity
            + 0.20 * min(n_hidden / 50.0, 1.0)         # hidden constraint density
            + 0.15 * min(n_confusable / 10.0, 1.0)     # confusion trap density
            + 0.10 * min(n_edge_cases / 30.0, 1.0)     # edge case coverage
            + 0.10 * min(len(cats) / 5.0, 1.0),        # capability breadth
            4,
        )

        return SliceBundle(
            eq_ids=tuple(chain),
            var_ids=tuple(sorted(var_ids)),
            topology_class="chain",
            d_c_estimate=round(d_c / max(len(chain), 1), 3),
            capability_tags=tuple(sorted(cats - {""})),
            rationale=f"chain from {seed_eq_id} depth {max_depth}, {len(chain)} equations",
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
