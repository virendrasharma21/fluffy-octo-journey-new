"""Edge catalog for the Domain Knowledge Graph (DKG) — Graph 1 of 4.

Implements §6 of docs/spec/domain-knowledge-graph-spec.md.

Each ``DKGEdgeRow`` declares the legal ``(edge_type, from_type, to_types)``
triple.  Use ``validate_dkg_edge`` at graph-build time to verify that a proposed
edge conforms to the catalog.

Bidirectional edge types are listed once with ``bidirectional=True``.  A
graph-build pass must ensure that both directions exist (invariant 24).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from tracer_kb.graph.enums_dkg import BIDIRECTIONAL_EDGE_TYPES, DKGEdgeType, DKGNodeType

ET = DKGEdgeType
NT = DKGNodeType


def _s(*types: DKGNodeType) -> frozenset[DKGNodeType]:
    return frozenset(types)


@dataclass(frozen=True)
class DKGEdgeRow:
    """One entry in the DKG edge catalog.

    ``to_types`` is a frozenset to accommodate union targets (e.g.,
    BELONGS_TO_DOMAIN accepts equation, variable, or model as source).
    ``edge_properties`` lists property names carried on edge instances.
    """

    edge_type: DKGEdgeType
    from_types: frozenset[DKGNodeType]
    to_types: frozenset[DKGNodeType]
    definition: str
    bidirectional: bool = False
    edge_properties: tuple[str, ...] = field(default_factory=tuple)


# ---------------------------------------------------------------------------
# §6.1 — Variable ↔ Equation edges
# ---------------------------------------------------------------------------

_VAR_EQ: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.INPUT_TO,
        _s(NT.VARIABLE),
        _s(NT.EQUATION),
        "Variable is a required input to the equation. "
        "Appears in the equation's input_variables array.",
    ),
    DKGEdgeRow(
        ET.OUTPUT_OF,
        _s(NT.EQUATION),
        _s(NT.VARIABLE),
        "Equation produces this variable as its output. "
        "The variable's produced_by array references this equation.",
    ),
)

# ---------------------------------------------------------------------------
# §6.2 — Equation ↔ Equation edges
# ---------------------------------------------------------------------------

_EQ_EQ: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.FEEDS_INTO,
        _s(NT.EQUATION),
        _s(NT.EQUATION),
        "Output variable of the from-equation is an input to the to-equation. "
        "Defines the primary computation DAG.",
    ),
    DKGEdgeRow(
        ET.CONSISTENCY,
        _s(NT.EQUATION),
        _s(NT.EQUATION),
        "Both equations share at least one input variable. "
        "When both are in a slice, the shared variable must have the same value.",
        bidirectional=True,
    ),
    DKGEdgeRow(
        ET.CONFLICTS,
        _s(NT.EQUATION),
        _s(NT.EQUATION),
        "The two equations impose mutually incompatible constraints. "
        "Satisfying one requires violating the other.",
        bidirectional=True,
    ),
    DKGEdgeRow(
        ET.TEMPORAL_BEFORE,
        _s(NT.EQUATION),
        _s(NT.EQUATION),
        "The from-equation must be computed before the to-equation. "
        "An ordering constraint beyond what FEEDS_INTO implies.",
    ),
    DKGEdgeRow(
        ET.DEPENDENCY,
        _s(NT.EQUATION),
        _s(NT.EQUATION),
        "Selecting the to-equation in a slice requires also selecting the from-equation. "
        "A selection dependency, not a data dependency.",
    ),
)

# ---------------------------------------------------------------------------
# §6.3 — Variable ↔ Variable edges
# ---------------------------------------------------------------------------

_VAR_VAR: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.DECOMPOSES_INTO,
        _s(NT.VARIABLE),
        _s(NT.VARIABLE),
        "The from (composite) variable has the to-variable as a direct component. "
        "Derived from equation structure: eq output V1 → V1 DECOMPOSES_INTO each input.",
    ),
    DKGEdgeRow(
        ET.CONFUSABLE_WITH,
        _s(NT.VARIABLE),
        _s(NT.VARIABLE),
        "The two variables share a name, symbol, or param_key but have different meanings. "
        "Subsumes TERM_DISTINCTION from the legacy graph.",
        bidirectional=True,
        edge_properties=("shared_names", "distinction", "cross_domain", "domains"),
    ),
)

# ---------------------------------------------------------------------------
# §6.4 — Model edges
# ---------------------------------------------------------------------------

_MODEL: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.CONTAINS_EQUATION,
        _s(NT.MODEL),
        _s(NT.EQUATION),
        "This equation is a member of this model.",
    ),
    DKGEdgeRow(
        ET.CONTAINS_VARIABLE,
        _s(NT.MODEL),
        _s(NT.VARIABLE),
        "This variable is central to or specific to this model.",
    ),
    DKGEdgeRow(
        ET.GENERALIZES,
        _s(NT.MODEL),
        _s(NT.MODEL),
        "The from-model relaxes one or more assumptions of the to-model. "
        "The to-model is a special case of the from-model.",
    ),
    DKGEdgeRow(
        ET.EXTENDS,
        _s(NT.MODEL),
        _s(NT.MODEL),
        "The from-model adds capabilities to the to-model without removing assumptions.",
    ),
    DKGEdgeRow(
        ET.SPECIAL_CASE_OF,
        _s(NT.MODEL),
        _s(NT.MODEL),
        "The from-model is a restricted version of the to-model. Inverse of GENERALIZES.",
    ),
    DKGEdgeRow(
        ET.COMPETES_WITH,
        _s(NT.MODEL),
        _s(NT.MODEL),
        "The two models are alternative approaches to the same problem.",
        bidirectional=True,
    ),
)

# ---------------------------------------------------------------------------
# §6.5 — Domain edges
# ---------------------------------------------------------------------------

_DOMAIN: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.BELONGS_TO_DOMAIN,
        _s(NT.EQUATION, NT.VARIABLE, NT.MODEL),
        _s(NT.DOMAIN),
        "The node is a member of this domain.",
    ),
    DKGEdgeRow(
        ET.DOMAIN_OVERLAPS,
        _s(NT.DOMAIN),
        _s(NT.DOMAIN),
        "The two domains share variables and/or equations.",
        bidirectional=True,
        edge_properties=("shared_variables_count", "shared_equations_count", "nature"),
    ),
)

# ---------------------------------------------------------------------------
# §6.6 — Convention edges
# ---------------------------------------------------------------------------

_CONVENTION: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.APPLIES_CONVENTION,
        _s(NT.EQUATION),
        _s(NT.CONVENTION),
        "This equation requires or references this convention.",
    ),
    DKGEdgeRow(
        ET.CONVENTION_CONFLICTS,
        _s(NT.CONVENTION),
        _s(NT.CONVENTION),
        "The two conventions are mutually exclusive for the same instrument or context.",
        bidirectional=True,
    ),
)

# ---------------------------------------------------------------------------
# §6.7 — Document schema edges
# ---------------------------------------------------------------------------

_DOCSCHEMA: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.SCHEMA_CONTAINS,
        _s(NT.DOCUMENT_SCHEMA),
        _s(NT.VARIABLE),
        "This document type includes this variable as a line item or field.",
    ),
    DKGEdgeRow(
        ET.SCHEMA_USES_CONVENTION,
        _s(NT.DOCUMENT_SCHEMA),
        _s(NT.CONVENTION),
        "This document type applies this formatting or calculation convention.",
    ),
)

# ---------------------------------------------------------------------------
# §6.8 — Regulatory edges
# ---------------------------------------------------------------------------

_REGULATORY: tuple[DKGEdgeRow, ...] = (
    DKGEdgeRow(
        ET.GOVERNS,
        _s(NT.STANDARD_RULE),
        _s(NT.EQUATION),
        "This rule governs the domain or instrument type that this equation operates in. "
        "Invariant 23: must not be a self-loop.",
    ),
    DKGEdgeRow(
        ET.REGULATES_VARIABLE,
        _s(NT.STANDARD_RULE),
        _s(NT.VARIABLE),
        "This rule directly constrains this variable's acceptable values or ranges.",
    ),
    DKGEdgeRow(
        ET.ISSUES,
        _s(NT.REGULATORY_BODY),
        _s(NT.STANDARD_RULE),
        "This body publishes or mandates this rule.",
    ),
    DKGEdgeRow(
        ET.ENFORCES,
        _s(NT.REGULATORY_BODY),
        _s(NT.STANDARD_RULE),
        "This body actively enforces compliance with this rule.",
    ),
    DKGEdgeRow(
        ET.APPLIES_IN,
        _s(NT.STANDARD_RULE),
        _s(NT.JURISDICTION),
        "This rule applies within this jurisdiction.",
    ),
    DKGEdgeRow(
        ET.OPERATES_IN,
        _s(NT.REGULATORY_BODY),
        _s(NT.JURISDICTION),
        "This body operates within this jurisdiction.",
    ),
    DKGEdgeRow(
        ET.DERIVED_FROM,
        _s(NT.STANDARD_RULE),
        _s(NT.STANDARD_RULE),
        "This rule is derived from, extends, or refines the other rule.",
    ),
    DKGEdgeRow(
        ET.CONFLICTS_WITH,
        _s(NT.STANDARD_RULE),
        _s(NT.STANDARD_RULE),
        "The two rules impose conflicting requirements.",
        bidirectional=True,
    ),
    DKGEdgeRow(
        ET.SUPERSEDES,
        _s(NT.STANDARD_RULE),
        _s(NT.STANDARD_RULE),
        "This rule replaces the other rule.",
    ),
    DKGEdgeRow(
        ET.SUPPLEMENTS,
        _s(NT.STANDARD_RULE),
        _s(NT.STANDARD_RULE),
        "This rule adds requirements to the other rule.",
    ),
    DKGEdgeRow(
        ET.COMPLEMENTS,
        _s(NT.STANDARD_RULE),
        _s(NT.STANDARD_RULE),
        "This rule is compatible with and enhances the other rule.",
    ),
)

# ---------------------------------------------------------------------------
# Unified catalog
# ---------------------------------------------------------------------------

DKG_EDGE_CATALOG: tuple[DKGEdgeRow, ...] = (
    *_VAR_EQ,
    *_EQ_EQ,
    *_VAR_VAR,
    *_MODEL,
    *_DOMAIN,
    *_CONVENTION,
    *_DOCSCHEMA,
    *_REGULATORY,
)

#: Fast lookup: edge_type → DKGEdgeRow
_CATALOG_BY_TYPE: dict[DKGEdgeType, DKGEdgeRow] = {
    row.edge_type: row for row in DKG_EDGE_CATALOG
}


# ---------------------------------------------------------------------------
# Validation helper
# ---------------------------------------------------------------------------


def validate_dkg_edge(
    edge_type: DKGEdgeType,
    from_type: DKGNodeType,
    to_type: DKGNodeType,
    from_id: str,
    to_id: str,
) -> None:
    """Raise ValueError if the proposed edge violates the catalog.

    Checks:
      - edge_type exists in the catalog
      - from_type is legal for this edge_type
      - to_type is legal for this edge_type
      - GOVERNS edges are not self-loops (invariant 23)
      - CONFUSABLE_WITH edges are not self-loops (invariant 10)
    """
    row = _CATALOG_BY_TYPE.get(edge_type)
    if row is None:
        raise ValueError(f"Unknown DKG edge type: {edge_type!r}")

    if from_type not in row.from_types:
        raise ValueError(
            f"Edge {edge_type.value}: from_type {from_type.value!r} is not legal; "
            f"expected one of {sorted(t.value for t in row.from_types)}"
        )

    if to_type not in row.to_types:
        raise ValueError(
            f"Edge {edge_type.value}: to_type {to_type.value!r} is not legal; "
            f"expected one of {sorted(t.value for t in row.to_types)}"
        )

    # Invariant 23: GOVERNS must not be a self-loop.
    if edge_type == ET.GOVERNS and from_id == to_id:
        raise ValueError(
            f"GOVERNS edge self-loop detected: {from_id!r} → {to_id!r}; "
            "invariant 23 violated"
        )

    # CONFUSABLE_WITH self-loop would be nonsensical.
    if edge_type == ET.CONFUSABLE_WITH and from_id == to_id:
        raise ValueError(
            f"CONFUSABLE_WITH self-loop detected: {from_id!r}; edge must connect "
            "two distinct variable nodes"
        )


def is_bidirectional(edge_type: DKGEdgeType) -> bool:
    """Return True if this edge type is semantically bidirectional (invariant 24)."""
    return edge_type in BIDIRECTIONAL_EDGE_TYPES
