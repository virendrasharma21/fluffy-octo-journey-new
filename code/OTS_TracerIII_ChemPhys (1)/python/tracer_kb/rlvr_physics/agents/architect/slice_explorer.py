"""Deterministic graph traversal for candidate chain discovery.

BFS/DFS the DKG graph to find executable equation chains. No LLM calls.
"""

from __future__ import annotations


class SliceExplorer:
    """BFS/DFS the DKG graph to find candidate chains."""

    def find_chain(self, graph, seed_eq_id: str, max_depth: int = 6) -> list[str]:
        """BFS along FEEDS_INTO from seed, filtering to executable equations."""
        chain = graph.chain_from(seed_eq_id, max_depth=max_depth)
        return [eq_id for eq_id in chain if self._has_code(graph.node_data(eq_id))]

    def find_best_seed(self, graph, domain: str | None = None, min_chain: int = 8) -> str:
        """Find the equation with the longest executable chain, optionally filtered by domain."""
        candidates = graph.equations_for_domain(domain) if domain else graph.equation_ids
        best_eq = ""
        best_len = 0
        for eq_id in candidates:
            chain = self.find_chain(graph, eq_id)
            if len(chain) > best_len:
                best_len = len(chain)
                best_eq = eq_id
        return best_eq

    @staticmethod
    def _has_code(eq_data: dict) -> bool:
        impl = (eq_data.get("implementations") or {}).get("python") or {}
        code = impl.get("code", "")
        return bool(code and "def " in code)
