"""ConstraintGraphSource: implements the RLVR GraphSource protocol.

Loads DKG, auto-populates KB, builds constraint graph, then exposes
the same interface as DKGGraph so the RLVR pipeline can use it
as a drop-in replacement.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import networkx as nx

from .builder import GraphBuilder
from .constraint_types import ConstraintGraph, ConstraintNodeType
from ..populate import PopulatedKB, populate_from_dkg

__all__ = ["ConstraintGraphSource"]


class ConstraintGraphSource:
    """GraphSource implementation backed by the constraint graph.

    Adapts constraint graph nodes to the dict-based interface expected
    by the RLVR pipeline (fabricator, GT engine, rubric compiler, renderer).
    """

    def __init__(self) -> None:
        self._kb: PopulatedKB | None = None
        self._cg: ConstraintGraph | None = None
        self._dkg_data: dict[str, Any] = {}
        self._eq_index: dict[str, dict] = {}
        self._var_index: dict[str, dict] = {}

    def load(self, path: Path | str) -> ConstraintGraphSource:
        import json
        path = Path(path)
        with open(path, encoding="utf-8") as f:  # utf-8: DKG text fields contain non-ASCII (µ, →, ...)
            self._dkg_data = json.load(f)

        for eq in self._dkg_data.get("equations", []):
            if eq.get("node_id"):
                self._eq_index[eq["node_id"]] = eq
        for var in self._dkg_data.get("variables", []):
            if var.get("node_id"):
                self._var_index[var["node_id"]] = var

        self._kb = populate_from_dkg(path)
        self._cg = GraphBuilder().build(self._kb)
        return self

    def executable_subgraph(self) -> ConstraintGraphSource:
        return self

    def topological_order(self, eq_ids: Sequence[str]) -> list[str]:
        """Topo-sort equation IDs via constraint graph FEEDS_INTO edges."""
        sub = nx.DiGraph()
        eq_set = set(eq_ids)
        for eq_id in eq_ids:
            sub.add_node(eq_id)

        for e in self._cg.edges:
            if e.edge_type.value == "feeds_into":
                from_eq = self._step_to_eq(e.from_id)
                to_eq = self._step_to_eq(e.to_id)
                if from_eq and to_eq and from_eq in eq_set and to_eq in eq_set and from_eq != to_eq:
                    sub.add_edge(from_eq, to_eq)

        try:
            return list(nx.topological_sort(sub))
        except nx.NetworkXUnfeasible:
            return list(eq_ids)

    def leaf_variables(self, eq_ids: Sequence[str]) -> set[str]:
        """Variables consumed but not produced by equations in the set."""
        eq_set = set(eq_ids)
        inputs: set[str] = set()
        outputs: set[str] = set()
        for eq_id in eq_set:
            eq = self._eq_index.get(eq_id, {})
            for iv in eq.get("input_variables", []):
                vid = iv.get("variable_id")
                if vid:
                    inputs.add(vid)
            out = (eq.get("output_variable") or {}).get("variable_id")
            if out:
                outputs.add(out)
        return inputs - outputs

    def node_data(self, node_id: str) -> dict[str, Any]:
        """Return DKG node data for equations and variables (pipeline compatibility)."""
        if node_id in self._eq_index:
            return self._eq_index[node_id]
        if node_id in self._var_index:
            return self._var_index[node_id]
        raise KeyError(f"unknown node: {node_id!r}")

    @property
    def equation_ids(self) -> list[str]:
        return list(self._eq_index.keys())

    @property
    def variable_ids(self) -> list[str]:
        return list(self._var_index.keys())

    @property
    def constraint_graph(self) -> ConstraintGraph:
        assert self._cg is not None
        return self._cg

    @property
    def kb(self) -> PopulatedKB:
        assert self._kb is not None
        return self._kb

    def chain_from(self, eq_id: str, max_depth: int = 4) -> list[str]:
        """BFS along feeds_out_to for pipeline compatibility."""
        chain = [eq_id]
        seen = {eq_id}
        queue = [eq_id]
        while queue:
            current = queue.pop(0)
            for nxt in self._eq_index.get(current, {}).get("feeds_out_to", []):
                if nxt not in seen and nxt in self._eq_index:
                    seen.add(nxt)
                    chain.append(nxt)
                    queue.append(nxt)
                    if len(chain) > max_depth * 5:
                        return chain
        return chain

    def _step_to_eq(self, step_node_id: str) -> str | None:
        """Map a constraint step node ID back to its source equation."""
        if self._cg is None:
            return None
        node = self._cg.nodes.get(step_node_id)
        if node and node.source_equation_id:
            return node.source_equation_id
        return None
