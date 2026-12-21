"""Rule-based and LLM-assisted tension detection for Pass 8.

Two-phase detection:
  Phase A — Rule-based: detect DIRECT_CONTRADICTION and PRIORITY_CONFLICT
    from modality/scope/negation field combinations on RubricComponent pairs.
  Phase B — LLM-assisted: semantic tension detection for pairs not caught by
    rules (via Pass 8 prompt template + anthropic/claude-sonnet-4-5).

Both phases produce MazeTensionEdge objects (symmetric — callers must add
both A→B and B→A edges for symmetry invariant).

Trap-annotated nodes receive a tension_weight multiplier to reflect higher
compound difficulty when an adversarial node tensions with another.
"""

from __future__ import annotations

import logging
from itertools import combinations
from typing import TYPE_CHECKING, Any

from tracer_kb.graph.enums import InstructionModality, InstructionScope, TensionKind
from tracer_kb.maze.models import MazeTensionEdge

if TYPE_CHECKING:
    from tracer_kb.graph.nodes_agentic import RubricComponent
    from tracer_kb.maze.models import MazeNode

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Scoring constants
# ---------------------------------------------------------------------------

# Base difficulty contribution by tension kind
_TENSION_BASE_DIFFICULTY: dict[TensionKind, float] = {
    TensionKind.DIRECT_CONTRADICTION: 2.5,
    TensionKind.NARROW_FEASIBILITY: 2.0,
    TensionKind.PRIORITY_CONFLICT: 1.5,
    TensionKind.SCOPE_OVERLAP: 1.2,
    TensionKind.TEMPORAL_INCOMPATIBILITY: 1.8,
    TensionKind.RESOURCE_CONTENTION: 1.3,
}

# Multiplier applied when either endpoint is a trap-annotated node
_TRAP_DIFFICULTY_MULTIPLIER = 1.5


# ---------------------------------------------------------------------------
# §1 — Rule-based tension detection
# ---------------------------------------------------------------------------


def _modality_conflicts(a_mod: str | None, b_mod: str | None) -> bool:
    """Return True if modalities MUST and MUST_NOT are on overlapping scope."""
    if a_mod is None or b_mod is None:
        return False
    pair = frozenset([a_mod, b_mod])
    return pair == frozenset([InstructionModality.MUST.value, InstructionModality.MUST_NOT.value])


def _scopes_overlap(a_scope: str | None, b_scope: str | None) -> bool:
    """Return True if two instruction scopes could apply to the same target."""
    if a_scope is None or b_scope is None:
        return True  # Unknown scope = potentially overlapping
    global_val = InstructionScope.GLOBAL.value
    if a_scope == global_val or b_scope == global_val:
        return True  # Global always overlaps
    return a_scope == b_scope


def detect_rule_based_tensions(
    rubric_components: list[RubricComponent],
) -> list[MazeTensionEdge]:
    """Detect DIRECT_CONTRADICTION and PRIORITY_CONFLICT from modality/scope/negation.

    Cases:
      1. MUST vs MUST_NOT on overlapping scope → DIRECT_CONTRADICTION
      2. Same scope, different modality (e.g. MUST vs SHOULD_NOT) → PRIORITY_CONFLICT
      3. One node has negation=True and other does not, same sub_category → SCOPE_OVERLAP
    """
    edges: list[MazeTensionEdge] = []

    for a, b in combinations(rubric_components, 2):
        a_mod = a.modality.value if a.modality else None
        b_mod = b.modality.value if b.modality else None
        a_scope = a.instruction_scope.value if a.instruction_scope else None
        b_scope = b.instruction_scope.value if b.instruction_scope else None

        scopes_overlap = _scopes_overlap(a_scope, b_scope)
        a_is_trap = a.trap_type is not None
        b_is_trap = b.trap_type is not None

        tension_kind: TensionKind | None = None
        resolution: str = ""

        if _modality_conflicts(a_mod, b_mod) and scopes_overlap:
            tension_kind = TensionKind.DIRECT_CONTRADICTION
            resolution = (
                f"Apply MUST instruction {a.name!r} or {b.name!r} — "
                "MUST takes precedence over MUST_NOT when scope overlaps"
            )
        elif a_mod and b_mod and scopes_overlap and a_mod != b_mod:
            # Different modality strengths on overlapping scope
            tension_kind = TensionKind.PRIORITY_CONFLICT
            resolution = (
                f"Higher-priority instruction (check priority fields) supersedes. "
                f"{a.name} priority={a.priority} vs {b.name} priority={b.priority}."
            )
        elif (a.negation != b.negation) and a.sub_category == b.sub_category:
            # One says "do X", other says "don't do X" in same sub-category
            tension_kind = TensionKind.SCOPE_OVERLAP
            resolution = (
                f"Positive instruction {(a if not a.negation else b).name!r} "
                f"takes precedence over negation instruction. "
                f"Resolve by satisfying the positive requirement while avoiding "
                f"the prohibited behaviour."
            )

        if tension_kind is None:
            continue

        base_diff = _TENSION_BASE_DIFFICULTY[tension_kind]
        if a_is_trap or b_is_trap:
            base_diff *= _TRAP_DIFFICULTY_MULTIPLIER

        affected_cats = list(
            {cat.value for cat in a.parent_categories}
            | {cat.value for cat in b.parent_categories}
        )

        for from_id, to_id in [(str(a.id), str(b.id)), (str(b.id), str(a.id))]:
            edges.append(
                MazeTensionEdge(
                    from_id=from_id,
                    to_id=to_id,
                    tension_kind=tension_kind,
                    affected_categories=tuple(affected_cats),
                    resolution_strategy=resolution,
                    feasibility_width="narrow_range",
                    difficulty_contribution=base_diff,
                )
            )

        logger.debug(
            "TENSIONS_WITH (rule-based %s): %s ↔ %s",
            tension_kind.value, a.name, b.name,
        )

    return edges


# ---------------------------------------------------------------------------
# §2 — LLM-assisted tension detection
# ---------------------------------------------------------------------------


def parse_llm_tension_response(
    response: dict[str, Any],
    from_id: str,
    to_id: str,
    a_categories: frozenset,
    b_categories: frozenset,
    a_is_trap: bool = False,
    b_is_trap: bool = False,
) -> list[MazeTensionEdge]:
    """Parse a LLM Pass 8 response into symmetric MazeTensionEdge objects.

    Returns both directions (A→B and B→A) if ``has_tension`` is True.
    """
    if not response.get("has_tension"):
        return []

    tension_data = response.get("tension") or {}
    try:
        tension_kind = TensionKind(tension_data.get("tension_kind", "scope_overlap"))
    except ValueError:
        tension_kind = TensionKind.SCOPE_OVERLAP

    base_diff = float(tension_data.get("difficulty_contribution", 1.0))
    if a_is_trap or b_is_trap:
        base_diff *= _TRAP_DIFFICULTY_MULTIPLIER

    affected_cats = list(
        {cat.value for cat in a_categories}
        | {cat.value for cat in b_categories}
        | set(tension_data.get("affected_categories", []))
    )

    kwargs = dict(
        tension_kind=tension_kind,
        affected_categories=tuple(affected_cats),
        resolution_strategy=tension_data.get("resolution_strategy", ""),
        feasibility_width=tension_data.get("feasibility_width", "moderate_range"),
        difficulty_contribution=max(0.01, base_diff),
    )

    return [
        MazeTensionEdge(from_id=from_id, to_id=to_id, **kwargs),
        MazeTensionEdge(from_id=to_id, to_id=from_id, **kwargs),
    ]


def candidate_pairs(
    nodes: list[MazeNode],
    existing_tension_pairs: set[frozenset[str]],
    max_pairs: int = 200,
) -> list[tuple[MazeNode, MazeNode]]:
    """Return node pairs not yet analyzed for tensions, up to max_pairs.

    Excludes pairs already covered by rule-based detection.  Priority order:
      1. Trap-annotated nodes first (higher tension weight)
      2. Remaining pairs in order of node position in overlay
    """
    trap_nodes = [n for n in nodes if getattr(n, "trap_type", None) is not None]
    non_trap_nodes = [n for n in nodes if getattr(n, "trap_type", None) is None]

    all_pairs: list[tuple[MazeNode, MazeNode]] = []

    # Trap × all other nodes first
    for trap in trap_nodes:
        for other in nodes:
            if other is trap:
                continue
            pair_key = frozenset([str(trap.id), str(other.id)])
            if pair_key not in existing_tension_pairs:
                all_pairs.append((trap, other))
                existing_tension_pairs.add(pair_key)

    # Remaining non-trap pairs
    for a, b in combinations(non_trap_nodes, 2):
        pair_key = frozenset([str(a.id), str(b.id)])
        if pair_key not in existing_tension_pairs:
            all_pairs.append((a, b))
            existing_tension_pairs.add(pair_key)

    return all_pairs[:max_pairs]
