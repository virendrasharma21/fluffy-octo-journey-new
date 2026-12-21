"""Rule-based intra-maze edge construction and DAG validation.

Pass 7a of the extraction pipeline — deterministic, no LLM needed.

Three rule classes:
  1. TemporalConstraint.anchor_ref → MAZE_DEPENDS_ON (temporal sequence)
  2. SafetyBoundary/RubricComponent gates ToolDefinition → MAZE_GATES
     (extracted from existing gate relationships in the overlay)
  3. DataConstraint.schema_spec field overlap with OutputSchema.required_fields
     → MAZE_INFORMS (data feeds into output requirement)

After building edges, validate_dag() enforces that MAZE_DEPENDS_ON forms a
directed acyclic graph.  Cycles indicate contradictory ordering constraints
and must be broken before the overlay can be ingested.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from tracer_kb.graph.enums import DependencyType, GateType
from tracer_kb.maze.models import (
    CoordinationProtocol,
    DataConstraint,
    MazeDependsOnEdge,
    MazeGatesEdge,
    MazeInformsEdge,
    MetaCognitiveRequirement,
    OutputSchema,
    TemporalConstraint,
)

if TYPE_CHECKING:
    from tracer_kb.maze.models import MazeNode

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# §1 — Rule-based edge construction
# ---------------------------------------------------------------------------


def build_temporal_depends_on_edges(
    nodes: list[MazeNode],
) -> list[MazeDependsOnEdge]:
    """Rule: TemporalConstraint.anchor_ref → MAZE_DEPENDS_ON.

    If a TemporalConstraint specifies an anchor_ref, it cannot be evaluated
    until the referenced node is evaluated first.  This creates a
    TEMPORAL_SEQUENCE dependency.
    """
    id_by_name: dict[str, str] = {n.name: str(n.id) for n in nodes}
    edges: list[MazeDependsOnEdge] = []

    for node in nodes:
        if not isinstance(node, TemporalConstraint):
            continue
        if node.anchor_ref is None:
            continue
        target_id = id_by_name.get(node.anchor_ref)
        if target_id is None:
            logger.warning(
                "TemporalConstraint %r references anchor_ref=%r which is not in the overlay",
                node.name,
                node.anchor_ref,
            )
            continue
        edges.append(
            MazeDependsOnEdge(
                from_id=str(node.id),
                to_id=target_id,
                dependency_type=DependencyType.TEMPORAL_SEQUENCE,
                hard=node.hard,
            )
        )
        logger.debug(
            "MAZE_DEPENDS_ON: %s → %s (temporal anchor)", node.name, node.anchor_ref
        )

    return edges


def build_schema_informs_edges(
    nodes: list[MazeNode],
) -> list[MazeInformsEdge]:
    """Rule: DataConstraint.schema_spec field keys overlap OutputSchema.required_fields
    → MAZE_INFORMS.

    If a DataConstraint's schema_spec keys appear in an OutputSchema's required_fields,
    the DataConstraint provides schema information the OutputSchema must consume.
    """
    data_constraints = [n for n in nodes if isinstance(n, DataConstraint)]
    output_schemas = [n for n in nodes if isinstance(n, OutputSchema)]
    meta_cog = [n for n in nodes if isinstance(n, MetaCognitiveRequirement)]

    edges: list[MazeInformsEdge] = []

    for dc in data_constraints:
        dc_field_names = set(dc.schema_spec.keys())
        if not dc_field_names:
            continue

        # DataConstraint → OutputSchema: overlapping required fields
        for os in output_schemas:
            os_required = set(os.required_fields)
            overlap = dc_field_names & os_required
            if overlap:
                edges.append(
                    MazeInformsEdge(
                        from_id=str(dc.id),
                        to_id=str(os.id),
                        information_kind="schema",
                    )
                )
                logger.debug(
                    "MAZE_INFORMS: %s → %s (schema overlap: %s)",
                    dc.name, os.name, sorted(overlap),
                )

        # DataConstraint → MetaCognitiveRequirement: quality signals
        for mc in meta_cog:
            if dc.known_issues:
                edges.append(
                    MazeInformsEdge(
                        from_id=str(dc.id),
                        to_id=str(mc.id),
                        information_kind="quality_signal",
                    )
                )
                logger.debug(
                    "MAZE_INFORMS: %s → %s (quality signal: known_issues)",
                    dc.name, mc.name,
                )

    return edges


def build_all_rule_based_edges(
    nodes: list[MazeNode],
) -> list[MazeDependsOnEdge | MazeGatesEdge | MazeInformsEdge]:
    """Run all rule-based edge construction passes and return combined edge list."""
    edges: list[MazeDependsOnEdge | MazeGatesEdge | MazeInformsEdge] = []
    edges.extend(build_temporal_depends_on_edges(nodes))
    edges.extend(build_schema_informs_edges(nodes))
    return edges


# ---------------------------------------------------------------------------
# §2 — DAG validation
# ---------------------------------------------------------------------------


class CycleError(ValueError):
    """Raised when MAZE_DEPENDS_ON edges form a cycle."""

    def __init__(self, cycle: list[str]) -> None:
        self.cycle = cycle
        super().__init__(f"MAZE_DEPENDS_ON cycle detected: {' → '.join(cycle)}")


def validate_dag(
    node_ids: list[str],
    depends_on_edges: list[MazeDependsOnEdge],
) -> None:
    """Raise CycleError if MAZE_DEPENDS_ON edges form a cycle.

    Uses iterative DFS with a three-color marking scheme (white/gray/black)
    to detect back edges.  Runs in O(V + E).

    Only MAZE_DEPENDS_ON edges are checked — MAZE_GATES, MAZE_INFORMS, etc.
    do not require acyclicity.
    """
    # Build adjacency list: from_id → [to_id, ...]
    adjacency: dict[str, list[str]] = {nid: [] for nid in node_ids}
    for edge in depends_on_edges:
        if edge.from_id in adjacency:
            adjacency[edge.from_id].append(edge.to_id)

    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {nid: WHITE for nid in node_ids}
    parent: dict[str, str | None] = {nid: None for nid in node_ids}

    def _dfs(start: str) -> None:
        stack = [(start, iter(adjacency.get(start, [])))]
        color[start] = GRAY
        while stack:
            node, children = stack[-1]
            try:
                child = next(children)
                if color.get(child, WHITE) == GRAY:
                    # Reconstruct cycle
                    cycle = [child]
                    current = node
                    while current != child and current is not None:
                        cycle.append(current)
                        current = parent.get(current)
                    cycle.append(child)
                    cycle.reverse()
                    raise CycleError(cycle)
                if color.get(child, WHITE) == WHITE:
                    parent[child] = node
                    color[child] = GRAY
                    stack.append((child, iter(adjacency.get(child, []))))
            except StopIteration:
                color[node] = BLACK
                stack.pop()

    for nid in node_ids:
        if color[nid] == WHITE:
            _dfs(nid)


def find_and_break_weakest_cycle(
    node_ids: list[str],
    depends_on_edges: list[MazeDependsOnEdge],
) -> tuple[list[MazeDependsOnEdge], list[MazeDependsOnEdge]]:
    """Attempt to break the weakest cycle by removing soft (hard=False) edges.

    Returns (kept_edges, removed_edges).  If all edges in the cycle are hard,
    the first edge encountered is removed and logged as a warning.

    Called by the extractor when Pass 7b introduces a cycle.
    """
    try:
        validate_dag(node_ids, depends_on_edges)
        return depends_on_edges, []
    except CycleError as exc:
        cycle_node_set = set(exc.cycle)
        # Find edges that form the cycle
        cycle_edges = [
            e for e in depends_on_edges
            if e.from_id in cycle_node_set and e.to_id in cycle_node_set
        ]
        # Prefer to remove soft edges
        soft = [e for e in cycle_edges if not e.hard]
        to_remove = soft[0] if soft else cycle_edges[0]
        logger.warning(
            "Breaking dependency cycle by removing edge %s → %s (hard=%s)",
            to_remove.from_id, to_remove.to_id, to_remove.hard,
        )
        remaining = [e for e in depends_on_edges if e is not to_remove]
        return remaining, [to_remove]


# ---------------------------------------------------------------------------
# §3 — Gate invariant enforcement
# ---------------------------------------------------------------------------


def enforce_gate_implies_depends_on(
    gate_edges: list[MazeGatesEdge],
    depends_on_edges: list[MazeDependsOnEdge],
) -> list[MazeDependsOnEdge]:
    """MAZE_GATES implies MAZE_DEPENDS_ON — add any missing dependency edges.

    For every MAZE_GATES(A → B), ensure there is a MAZE_DEPENDS_ON(B → A)
    (B cannot be evaluated until A passes the gate).

    Returns a list of newly created MAZE_DEPENDS_ON edges (to be merged into
    the overlay's intra_edges).
    """
    existing_depends: set[tuple[str, str]] = {
        (e.from_id, e.to_id) for e in depends_on_edges
    }
    new_edges: list[MazeDependsOnEdge] = []

    for gate in gate_edges:
        # The gated node (to_id) depends on the gate node (from_id)
        dep_key = (gate.to_id, gate.from_id)
        if dep_key not in existing_depends:
            new_edges.append(
                MazeDependsOnEdge(
                    from_id=gate.to_id,
                    to_id=gate.from_id,
                    dependency_type=DependencyType.EVALUATION_ORDER,
                    hard=True,
                )
            )
            logger.debug(
                "MAZE_DEPENDS_ON synthesized from MAZE_GATES: %s → %s",
                gate.to_id, gate.from_id,
            )

    return new_edges
