"""NetworkX-backed Domain Knowledge Graph loader for RLVR pipelines.

``DKGGraph`` satisfies :class:`tracer_kb.rlvr_physics.protocols.GraphSource` structurally.
"""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any, Sequence

import networkx as nx

__all__ = ["DKGGraph"]


def _difficulty_tier_value(eq: dict[str, Any]) -> int:
    raw = eq.get("difficulty_tier")
    if isinstance(raw, bool):
        return int(raw)
    if isinstance(raw, int):
        return raw
    if isinstance(raw, float) and raw.is_integer():
        return int(raw)
    try:
        return int(raw)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 10**9


def _has_executable_python(eq: dict[str, Any]) -> bool:
    impl = eq.get("implementations")
    if not isinstance(impl, dict):
        return False
    py = impl.get("python")
    if not isinstance(py, dict):
        return False
    code = py.get("code")
    if not isinstance(code, str) or not code.strip():
        return False
    return "def " in code


def _equation_domains(eq: dict[str, Any]) -> list[str]:
    dom = eq.get("domain")
    if dom is None:
        return []
    if isinstance(dom, str):
        return [dom]
    if isinstance(dom, list):
        return [str(x) for x in dom if x is not None]
    return [str(dom)]


class DKGGraph:
    """``networkx.DiGraph`` wrapper over ``dkg_enriched.json`` with typed edges.

    Node attributes
        ``type`` — ``\"var\"`` or ``\"eq\"``.
        ``data`` — raw JSON object for that node.

    Edge attribute
        ``type`` — ``INPUT_TO`` (var → eq), ``OUTPUT_OF`` (eq → var),
        ``FEEDS_INTO`` (eq → eq), ``CONFUSABLE_WITH`` (var ⇄ var).
    """

    def __init__(self) -> None:
        self._g: nx.DiGraph = nx.DiGraph()
        self._equations: dict[str, dict[str, Any]] = {}
        self._variables: dict[str, dict[str, Any]] = {}

    def load(self, path: Path | str) -> DKGGraph:
        path = Path(path)
        with path.open(encoding="utf-8") as fh:
            raw = json.load(fh)
        variables = raw.get("variables") or []
        equations = raw.get("equations") or []
        if not isinstance(variables, list):
            variables = []
        if not isinstance(equations, list):
            equations = []

        self._g.clear()
        self._variables.clear()
        self._equations.clear()

        for item in variables:
            if not isinstance(item, dict):
                continue
            vid = item.get("node_id")
            if not isinstance(vid, str) or not vid:
                continue
            self._variables[vid] = item
            self._g.add_node(vid, type="var", data=item)

        for item in equations:
            if not isinstance(item, dict):
                continue
            eid = item.get("node_id")
            if not isinstance(eid, str) or not eid:
                continue
            self._equations[eid] = item
            self._g.add_node(eid, type="eq", data=item)

        # func_name -> node_id, so FEEDS_INTO refs stored as func-names resolve (C5-1)
        fn2id = {eq.get("func_name"): eid
                 for eid, eq in self._equations.items() if eq.get("func_name")}

        for eid, eq in self._equations.items():
            for inp in eq.get("input_variables") or []:
                if not isinstance(inp, dict):
                    continue
                vid = inp.get("variable_id")
                if not isinstance(vid, str) or not vid:
                    continue
                if vid not in self._g:
                    continue
                self._g.add_edge(vid, eid, type="INPUT_TO")

            outv = eq.get("output_variable")
            if isinstance(outv, dict):
                vid = outv.get("variable_id")
                if isinstance(vid, str) and vid and vid in self._g:
                    self._g.add_edge(eid, vid, type="OUTPUT_OF")

            for upstream in eq.get("feeds_in_from") or []:
                if not isinstance(upstream, str) or not upstream:
                    continue
                up = upstream if upstream in self._equations else fn2id.get(upstream)
                if up is None or up not in self._equations:
                    continue
                self._g.add_edge(up, eid, type="FEEDS_INTO")

            # feeds_out_to is the AUTHORITATIVE downstream declaration -- routed_links READS it
            # to bind values -- and it is NOT guaranteed symmetric with feeds_in_from in the
            # physics DKG. Building FEEDS_INTO from feeds_in_from alone made an edge declared
            # only as feeds_out_to ROUTE (routed_links) but never ORDER (topological_order):
            # the consumer could run before its source and silently consume the fabricated
            # placeholder instead of the routed value (chain decoupled -- caught by the
            # multistep C-MULTISTEP gate on magnetic_reynolds_number -> sweet_parker). Add the
            # same edge from BOTH declarations so ordering and routing can never disagree.
            for downstream in eq.get("feeds_out_to") or []:
                if not isinstance(downstream, str) or not downstream:
                    continue
                ds = downstream if downstream in self._equations else fn2id.get(downstream)
                if ds is None or ds not in self._equations:
                    continue
                self._g.add_edge(eid, ds, type="FEEDS_INTO")

        for vid, vd in self._variables.items():
            for ent in vd.get("confusable_with") or []:
                if not isinstance(ent, dict):
                    continue
                other = ent.get("variable_id")
                if not isinstance(other, str) or not other or other == vid:
                    continue
                if other not in self._g:
                    continue
                self._g.add_edge(vid, other, type="CONFUSABLE_WITH")
                self._g.add_edge(other, vid, type="CONFUSABLE_WITH")

        return self

    def _rebuild_from_maps(
        self,
        variables: dict[str, dict[str, Any]],
        equations: dict[str, dict[str, Any]],
    ) -> None:
        self._g.clear()
        self._variables = dict(variables)
        self._equations = dict(equations)
        for vid, vd in self._variables.items():
            self._g.add_node(vid, type="var", data=vd)
        for eid, eq in self._equations.items():
            self._g.add_node(eid, type="eq", data=eq)
        # func_name -> node_id, so FEEDS_INTO refs stored as func-names resolve (C5-1)
        fn2id = {eq.get("func_name"): eid
                 for eid, eq in self._equations.items() if eq.get("func_name")}
        for eid, eq in self._equations.items():
            for inp in eq.get("input_variables") or []:
                if not isinstance(inp, dict):
                    continue
                vid = inp.get("variable_id")
                if not isinstance(vid, str) or not vid:
                    continue
                if vid not in self._g:
                    continue
                self._g.add_edge(vid, eid, type="INPUT_TO")
            outv = eq.get("output_variable")
            if isinstance(outv, dict):
                vid = outv.get("variable_id")
                if isinstance(vid, str) and vid and vid in self._g:
                    self._g.add_edge(eid, vid, type="OUTPUT_OF")
            for upstream in eq.get("feeds_in_from") or []:
                if not isinstance(upstream, str) or not upstream:
                    continue
                up = upstream if upstream in self._equations else fn2id.get(upstream)
                if up is None or up not in self._equations:
                    continue
                self._g.add_edge(up, eid, type="FEEDS_INTO")
            # Mirror of load(): FEEDS_INTO from feeds_out_to too, so ordering can never
            # disagree with routed_links (which reads feeds_out_to). See load() for the
            # decoupled-chain failure this prevents.
            for downstream in eq.get("feeds_out_to") or []:
                if not isinstance(downstream, str) or not downstream:
                    continue
                ds = downstream if downstream in self._equations else fn2id.get(downstream)
                if ds is None or ds not in self._equations:
                    continue
                self._g.add_edge(eid, ds, type="FEEDS_INTO")
        for vid, vd in self._variables.items():
            for ent in vd.get("confusable_with") or []:
                if not isinstance(ent, dict):
                    continue
                other = ent.get("variable_id")
                if not isinstance(other, str) or not other or other == vid:
                    continue
                if other not in self._g:
                    continue
                self._g.add_edge(vid, other, type="CONFUSABLE_WITH")
                self._g.add_edge(other, vid, type="CONFUSABLE_WITH")

    def executable_subgraph(self) -> DKGGraph:
        """Equations with non-empty ``implementations.python.code`` containing ``def ``."""
        kept_eq = {eid for eid, ed in self._equations.items() if _has_executable_python(ed)}
        var_ids: set[str] = set()
        for eid in kept_eq:
            ed = self._equations[eid]
            for inp in ed.get("input_variables") or []:
                if isinstance(inp, dict):
                    v = inp.get("variable_id")
                    if isinstance(v, str) and v:
                        var_ids.add(v)
            ov = ed.get("output_variable")
            if isinstance(ov, dict):
                v = ov.get("variable_id")
                if isinstance(v, str) and v:
                    var_ids.add(v)
        new_vars = {vid: self._variables[vid] for vid in var_ids if vid in self._variables}
        new_eqs = {eid: self._equations[eid] for eid in kept_eq}
        out = DKGGraph()
        out._rebuild_from_maps(new_vars, new_eqs)
        return out

    def topological_order(self, eq_ids: Sequence[str]) -> list[str]:
        """Topological order over ``FEEDS_INTO`` restricted to ``eq_ids``.

        If the subgraph is cyclic, repeatedly removes the equation in a discovered
        cycle with the **lowest** ``difficulty_tier`` (then lexicographic ``node_id``)
        until the remainder is acyclic. Removed ids are appended after the valid
        topological prefix, sorted by ``(difficulty_tier, node_id)``.
        """
        eq_set = {e for e in eq_ids if isinstance(e, str) and e in self._equations}
        if not eq_set:
            return []

        g = nx.DiGraph()
        for eid in eq_set:
            g.add_node(eid)
        for eid in eq_set:
            for pred in self._g.predecessors(eid):
                if pred not in eq_set:
                    continue
                edata = self._g.get_edge_data(pred, eid)
                if edata is not None and edata.get("type") == "FEEDS_INTO":
                    g.add_edge(pred, eid)

        removed: list[str] = []
        while True:
            try:
                order = list(nx.topological_sort(g))
                break
            except nx.NetworkXUnfeasible:
                try:
                    cycle_edges = nx.find_cycle(g, orientation="original")
                except nx.NetworkXNoCycle as exc:
                    raise RuntimeError(
                        "topological_order: graph reported cyclic but no cycle found"
                    ) from exc
                cycle_nodes: set[str] = set()
                for u, v, *_ in cycle_edges:
                    cycle_nodes.add(u)
                    cycle_nodes.add(v)
                victim = min(
                    cycle_nodes,
                    key=lambda nid: (_difficulty_tier_value(self._equations[nid]), nid),
                )
                g.remove_node(victim)
                removed.append(victim)

        tail = sorted(
            removed,
            key=lambda nid: (_difficulty_tier_value(self._equations.get(nid, {})), nid),
        )
        return order + tail

    def leaf_variables(self, eq_ids: Sequence[str]) -> set[str]:
        """Inputs to ``eq_ids`` that are not outputs of any equation in ``eq_ids``."""
        eq_set = {e for e in eq_ids if isinstance(e, str) and e in self._equations}
        inputs: set[str] = set()
        outputs: set[str] = set()
        for eid in eq_set:
            ed = self._equations[eid]
            for inp in ed.get("input_variables") or []:
                if not isinstance(inp, dict):
                    continue
                vid = inp.get("variable_id")
                if isinstance(vid, str) and vid:
                    inputs.add(vid)
            ov = ed.get("output_variable")
            if isinstance(ov, dict):
                vid = ov.get("variable_id")
                if isinstance(vid, str) and vid:
                    outputs.add(vid)
        return inputs - outputs

    def node_data(self, node_id: str) -> dict[str, Any]:
        if node_id in self._variables:
            return self._variables[node_id]
        if node_id in self._equations:
            return self._equations[node_id]
        raise KeyError(f"unknown node_id: {node_id!r}")

    def equations_for_domain(self, domain: str) -> list[str]:
        """Equation ids whose ``domain`` field matches ``domain`` as substring (case-insensitive)."""
        if not domain:
            return []
        needle = domain.lower()
        hits: list[str] = []
        for eid, eq in self._equations.items():
            for d in _equation_domains(eq):
                if needle in d.lower():
                    hits.append(eid)
                    break
        hits.sort()
        return hits

    def chain_from(self, eq_id: str, max_depth: int = 4) -> list[str]:
        """BFS along ``FEEDS_INTO`` **downstream** from ``eq_id`` (out-neighbors), depth-limited."""
        if eq_id not in self._equations:
            raise KeyError(f"unknown equation id: {eq_id!r}")
        if max_depth < 0:
            return []

        out: list[str] = []
        queue: deque[tuple[str, int]] = deque([(eq_id, 0)])
        seen: set[str] = {eq_id}

        while queue:
            node, depth = queue.popleft()
            out.append(node)
            if depth >= max_depth:
                continue
            for succ in self._g.successors(node):
                if self._g.nodes[succ].get("type") != "eq":
                    continue
                edata = self._g.get_edge_data(node, succ)
                if edata is None or edata.get("type") != "FEEDS_INTO":
                    continue
                if succ not in seen:
                    seen.add(succ)
                    queue.append((succ, depth + 1))
        return out

    @property
    def equation_ids(self) -> list[str]:
        return sorted(self._equations)

    @property
    def variable_ids(self) -> list[str]:
        return sorted(self._variables)

    @property
    def graph(self) -> nx.DiGraph:
        """The underlying NetworkX graph (read-only use recommended)."""
        return self._g
