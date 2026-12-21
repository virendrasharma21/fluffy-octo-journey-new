"""Constraint graph types: 8 node types, 12 edge types, graph wrapper.

The constraint graph is compiled deterministically from the executable KB.
Same KB snapshot -> same node/edge multiset.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

import networkx as nx
from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ConstraintEdge",
    "ConstraintEdgeType",
    "ConstraintGraph",
    "ConstraintNode",
    "ConstraintNodeType",
    "ConstraintVisibility",
    "VerificationMethod",
]


class ConstraintNodeType(str, Enum):
    PROCEDURE_STEP = "procedure_step"
    BRANCH_CONDITION = "branch_condition"
    EDGE_CASE = "edge_case"
    THRESHOLD = "threshold"
    TERM_DISTINCTION = "term_distinction"
    CROSS_PROCEDURE = "cross_procedure"
    COMMON_ERROR_AVOIDANCE = "common_error_avoidance"
    OVERLAY = "overlay"


class ConstraintEdgeType(str, Enum):
    DEPENDENCY = "dependency"
    FEEDS_INTO = "feeds_into"
    CONSISTENCY = "consistency"
    SHARED_INPUT = "shared_input"
    ENABLES = "enables"
    REQUIRES = "requires"
    CONFLICTS = "conflicts"
    OVERRIDES = "overrides"
    TEMPORAL_BEFORE = "temporal_before"
    PROCEDURE_CONTAINS = "procedure_contains"
    EQUATION_CONTAINS = "equation_contains"
    BLOCK_IMPLEMENTS = "block_implements"


class ConstraintVisibility(str, Enum):
    STATED = "stated"
    CONFIGURABLE = "configurable"
    IMPLICIT = "implicit"
    NEVER_STATED = "never_stated"


class VerificationMethod(str, Enum):
    FORMULA = "formula"
    LLM_JUDGE = "llm_judge"


_DEFAULT_VISIBILITY: dict[ConstraintNodeType, ConstraintVisibility] = {
    ConstraintNodeType.PROCEDURE_STEP: ConstraintVisibility.IMPLICIT,
    ConstraintNodeType.BRANCH_CONDITION: ConstraintVisibility.IMPLICIT,
    ConstraintNodeType.EDGE_CASE: ConstraintVisibility.IMPLICIT,
    ConstraintNodeType.THRESHOLD: ConstraintVisibility.CONFIGURABLE,
    ConstraintNodeType.TERM_DISTINCTION: ConstraintVisibility.NEVER_STATED,
    ConstraintNodeType.CROSS_PROCEDURE: ConstraintVisibility.NEVER_STATED,
    ConstraintNodeType.COMMON_ERROR_AVOIDANCE: ConstraintVisibility.NEVER_STATED,
    ConstraintNodeType.OVERLAY: ConstraintVisibility.STATED,
}

_DEFAULT_VERIFICATION: dict[ConstraintNodeType, VerificationMethod] = {
    ConstraintNodeType.PROCEDURE_STEP: VerificationMethod.FORMULA,
    ConstraintNodeType.BRANCH_CONDITION: VerificationMethod.FORMULA,
    ConstraintNodeType.EDGE_CASE: VerificationMethod.FORMULA,
    ConstraintNodeType.THRESHOLD: VerificationMethod.FORMULA,
    ConstraintNodeType.TERM_DISTINCTION: VerificationMethod.FORMULA,
    ConstraintNodeType.CROSS_PROCEDURE: VerificationMethod.FORMULA,
    ConstraintNodeType.COMMON_ERROR_AVOIDANCE: VerificationMethod.FORMULA,
    ConstraintNodeType.OVERLAY: VerificationMethod.LLM_JUDGE,
}


class ConstraintNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    node_id: str
    node_type: ConstraintNodeType
    visibility: ConstraintVisibility
    verification: VerificationMethod
    source_procedure_id: str | None = None
    source_equation_id: str | None = None
    source_block_id: str | None = None
    d_c_weight: float = 0.0
    description: str = ""
    condition_evaluable: str | None = None


class ConstraintEdge(BaseModel):
    model_config = ConfigDict(frozen=True)

    from_id: str
    to_id: str
    edge_type: ConstraintEdgeType
    metadata: dict[str, Any] = Field(default_factory=dict)


class ConstraintGraph:
    """NetworkX-backed constraint graph with typed nodes and edges."""

    def __init__(self) -> None:
        self._g: nx.DiGraph = nx.DiGraph()
        self._nodes: dict[str, ConstraintNode] = {}
        self._edges: list[ConstraintEdge] = []

    def add_node(self, node: ConstraintNode) -> None:
        self._nodes[node.node_id] = node
        self._g.add_node(
            node.node_id,
            node_type=node.node_type.value,
            visibility=node.visibility.value,
            verification=node.verification.value,
        )

    def add_edge(self, edge: ConstraintEdge) -> None:
        self._edges.append(edge)
        self._g.add_edge(edge.from_id, edge.to_id, edge_type=edge.edge_type.value)

    def get_node(self, node_id: str) -> ConstraintNode:
        return self._nodes[node_id]

    @property
    def nodes(self) -> dict[str, ConstraintNode]:
        return self._nodes

    @property
    def edges(self) -> list[ConstraintEdge]:
        return self._edges

    @property
    def graph(self) -> nx.DiGraph:
        return self._g

    def procedure_frames(self) -> dict[str, list[str]]:
        """Group PROCEDURE_STEP nodes by their source_procedure_id."""
        frames: dict[str, list[str]] = {}
        for nid, node in self._nodes.items():
            if node.node_type == ConstraintNodeType.PROCEDURE_STEP and node.source_procedure_id:
                frames.setdefault(node.source_procedure_id, []).append(nid)
        return frames

    def nodes_by_type(self, ntype: ConstraintNodeType) -> list[str]:
        return [nid for nid, n in self._nodes.items() if n.node_type == ntype]

    @property
    def stats(self) -> dict[str, int]:
        by_type: dict[str, int] = {}
        for n in self._nodes.values():
            by_type[n.node_type.value] = by_type.get(n.node_type.value, 0) + 1
        edge_types: dict[str, int] = {}
        for e in self._edges:
            edge_types[e.edge_type.value] = edge_types.get(e.edge_type.value, 0) + 1
        return {"nodes": len(self._nodes), "edges": len(self._edges), "node_types": by_type, "edge_types": edge_types}
