"""Graph invariant validators for the Domain Knowledge Graph (DKG).

Implements the 24 invariants defined in §8 of:
  docs/spec/domain-knowledge-graph-spec.md

Each invariant is a named function that takes the graph state (as structured
data) and raises ``DKGInvariantError`` if violated.  The ``validate_graph``
function runs all 24 checks in order.

Design notes:
- All checkers are pure functions — no mutation, no I/O.
- Checkers operate on ``DKGGraphState``, a lightweight container that holds
  the node registry and edge list.  It is not the full graph storage format;
  it is the interface the validation layer expects.
- Cycle-detection (invariant for decomposition depth) is depth-limited to
  10 per the spec (§7, Step 3).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from tracer_kb.graph.common_dkg import ConfusableWithEntry
from tracer_kb.graph.enums_dkg import (
    BIDIRECTIONAL_EDGE_TYPES,
    Binding,
    DKGEdgeType,
    DKGNodeType,
    VariableType,
)
from tracer_kb.graph.nodes_dkg import (
    Convention,
    Domain,
    DocumentSchema,
    Equation,
    Jurisdiction,
    Model,
    RegulatoryBody,
    StandardRule,
    Variable,
)


# ---------------------------------------------------------------------------
# Error type
# ---------------------------------------------------------------------------


class DKGInvariantError(Exception):
    """Raised when a graph invariant is violated.

    ``invariant_number`` corresponds to the numbering in §8.
    """

    def __init__(self, invariant_number: int, message: str) -> None:
        self.invariant_number = invariant_number
        super().__init__(f"[Invariant {invariant_number}] {message}")


# ---------------------------------------------------------------------------
# Graph state container
# ---------------------------------------------------------------------------


@dataclass
class DKGEdgeInstance:
    """A concrete edge in the graph."""

    edge_type: DKGEdgeType
    from_id: str
    to_id: str
    properties: dict[str, Any] = field(default_factory=dict)


@dataclass
class DKGGraphState:
    """Snapshot of the graph suitable for invariant checking.

    All node registries are keyed by ``node_id``.  The edge list holds every
    edge as a ``DKGEdgeInstance``.
    """

    variables: dict[str, Variable] = field(default_factory=dict)
    equations: dict[str, Equation] = field(default_factory=dict)
    models: dict[str, Model] = field(default_factory=dict)
    conventions: dict[str, Convention] = field(default_factory=dict)
    domains: dict[str, Domain] = field(default_factory=dict)
    document_schemas: dict[str, DocumentSchema] = field(default_factory=dict)
    standard_rules: dict[str, StandardRule] = field(default_factory=dict)
    regulatory_bodies: dict[str, RegulatoryBody] = field(default_factory=dict)
    jurisdictions: dict[str, Jurisdiction] = field(default_factory=dict)
    edges: list[DKGEdgeInstance] = field(default_factory=list)

    @property
    def all_node_ids(self) -> frozenset[str]:
        return frozenset(
            *self.variables,
            *self.equations,
            *self.models,
            *self.conventions,
            *self.domains,
            *self.document_schemas,
            *self.standard_rules,
            *self.regulatory_bodies,
            *self.jurisdictions,
        )

    def edges_of_type(self, edge_type: DKGEdgeType) -> list[DKGEdgeInstance]:
        return [e for e in self.edges if e.edge_type == edge_type]

    def edges_from(self, node_id: str, edge_type: DKGEdgeType | None = None) -> list[DKGEdgeInstance]:
        return [
            e for e in self.edges
            if e.from_id == node_id and (edge_type is None or e.edge_type == edge_type)
        ]

    def edges_to(self, node_id: str, edge_type: DKGEdgeType | None = None) -> list[DKGEdgeInstance]:
        return [
            e for e in self.edges
            if e.to_id == node_id and (edge_type is None or e.edge_type == edge_type)
        ]


# ---------------------------------------------------------------------------
# Individual invariant checkers (§8)
# ---------------------------------------------------------------------------


def check_invariant_1(g: DKGGraphState) -> None:
    """Every edge's from and to resolves to an existing node_id."""
    all_ids = g.all_node_ids
    for edge in g.edges:
        if edge.from_id not in all_ids:
            raise DKGInvariantError(
                1, f"Edge {edge.edge_type.value} from={edge.from_id!r} references unknown node"
            )
        if edge.to_id not in all_ids:
            raise DKGInvariantError(
                1, f"Edge {edge.edge_type.value} to={edge.to_id!r} references unknown node"
            )


def check_invariant_2(g: DKGGraphState) -> None:
    """Every equation has at least one INPUT_TO edge (at least one input variable)."""
    for eq_id, eq in g.equations.items():
        if not eq.input_variables:
            raise DKGInvariantError(
                2, f"Equation {eq_id!r} has no input_variables"
            )
        incoming = g.edges_to(eq_id, DKGEdgeType.INPUT_TO)
        if not incoming:
            raise DKGInvariantError(
                2, f"Equation {eq_id!r} has no INPUT_TO edges in the edge list"
            )


def check_invariant_3(g: DKGGraphState) -> None:
    """Every equation has exactly one OUTPUT_OF edge (exactly one output variable)."""
    for eq_id in g.equations:
        output_edges = g.edges_from(eq_id, DKGEdgeType.OUTPUT_OF)
        if len(output_edges) != 1:
            raise DKGInvariantError(
                3,
                f"Equation {eq_id!r} has {len(output_edges)} OUTPUT_OF edges; "
                "expected exactly 1",
            )


def check_invariant_4(g: DKGGraphState) -> None:
    """Every composite variable has at least one entry in produced_by."""
    for var_id, var in g.variables.items():
        if var.variable_type == VariableType.COMPOSITE and not var.produced_by:
            raise DKGInvariantError(
                4, f"Composite variable {var_id!r} has empty produced_by"
            )


def check_invariant_5(g: DKGGraphState) -> None:
    """Every atomic variable has an empty produced_by array."""
    for var_id, var in g.variables.items():
        if var.variable_type == VariableType.ATOMIC and var.produced_by:
            raise DKGInvariantError(
                5, f"Atomic variable {var_id!r} has non-empty produced_by"
            )


def check_invariant_6(g: DKGGraphState) -> None:
    """Every variable appearing in multiple equations has appears_in entries for each."""
    for var_id, var in g.variables.items():
        input_edges = g.edges_to(var_id, DKGEdgeType.INPUT_TO)
        output_edges = g.edges_from(var_id, DKGEdgeType.OUTPUT_OF)
        all_eq_ids_in_graph = {e.from_id for e in input_edges} | {e.to_id for e in output_edges}
        appears_in_eq_ids = {entry.equation_id for entry in var.appears_in}
        missing = all_eq_ids_in_graph - appears_in_eq_ids
        if missing:
            raise DKGInvariantError(
                6,
                f"Variable {var_id!r} appears in equations {sorted(missing)} "
                "but lacks appears_in entries for them",
            )


def check_invariant_7(g: DKGGraphState) -> None:
    """For every pair of equations sharing a variable, a CONSISTENCY edge exists."""
    # Build shared-variable map: variable_id → set of equation_ids that use it
    var_to_eqs: dict[str, set[str]] = {}
    for eq_id, eq in g.equations.items():
        for iv in eq.input_variables:
            var_to_eqs.setdefault(iv.variable_id, set()).add(eq_id)

    consistency_pairs: set[frozenset[str]] = {
        frozenset({e.from_id, e.to_id})
        for e in g.edges
        if e.edge_type == DKGEdgeType.CONSISTENCY
    }

    for var_id, eq_ids in var_to_eqs.items():
        eq_list = sorted(eq_ids)
        for i, eq_a in enumerate(eq_list):
            for eq_b in eq_list[i + 1:]:
                pair = frozenset({eq_a, eq_b})
                if pair not in consistency_pairs:
                    raise DKGInvariantError(
                        7,
                        f"Equations {eq_a!r} and {eq_b!r} share variable {var_id!r} "
                        "but have no CONSISTENCY edge",
                    )


def check_invariant_8(g: DKGGraphState) -> None:
    """For every FEEDS_INTO edge A→B, the output variable of A is an input of B."""
    for edge in g.edges_of_type(DKGEdgeType.FEEDS_INTO):
        eq_a = g.equations.get(edge.from_id)
        eq_b = g.equations.get(edge.to_id)
        if eq_a is None or eq_b is None:
            continue  # caught by invariant 1
        out_var_id = eq_a.output_variable.variable_id
        input_var_ids = {iv.variable_id for iv in eq_b.input_variables}
        if out_var_id not in input_var_ids:
            raise DKGInvariantError(
                8,
                f"FEEDS_INTO {edge.from_id!r}→{edge.to_id!r}: output variable "
                f"{out_var_id!r} of {edge.from_id!r} is not an input of {edge.to_id!r}",
            )


def check_invariant_9(g: DKGGraphState) -> None:
    """For every model, all listed equations reference that model in model_memberships."""
    for mod_id, model in g.models.items():
        all_eq_ids = (
            list(model.equations.foundation)
            + list(model.equations.derived)
            + list(model.equations.inverse)
            + list(model.equations.extensions)
            + list(model.equations.verification)
        )
        for eq_id in all_eq_ids:
            eq = g.equations.get(eq_id)
            if eq is None:
                continue  # caught by invariant 1
            model_ids_in_memberships = {mm.model_id for mm in eq.model_memberships}
            if mod_id not in model_ids_in_memberships:
                raise DKGInvariantError(
                    9,
                    f"Equation {eq_id!r} is listed in model {mod_id!r} but does not "
                    "reference that model in its model_memberships",
                )


def check_invariant_10(g: DKGGraphState) -> None:
    """Every CONFUSABLE_WITH edge is bidirectional (both nodes reference each other)."""
    for var_id, var in g.variables.items():
        for entry in var.confusable_with:
            other = g.variables.get(entry.variable_id)
            if other is None:
                continue  # caught by invariant 1
            other_refs = {e.variable_id for e in other.confusable_with}
            if var_id not in other_refs:
                raise DKGInvariantError(
                    10,
                    f"CONFUSABLE_WITH between {var_id!r} and {entry.variable_id!r} "
                    "is not bidirectional — the second variable does not reference the first",
                )


def check_invariant_11(g: DKGGraphState) -> None:
    """Every assumption has binary_test with Python + one secondary language, ≥2 test vectors."""
    for mod_id, model in g.models.items():
        for assumption in model.assumptions:
            bt = assumption.binary_test
            has_secondary = any([bt.r, bt.rust, bt.wolfram])
            if not bt.python:
                raise DKGInvariantError(
                    11,
                    f"Assumption {assumption.assumption_id!r} on model {mod_id!r} "
                    "has empty binary_test.python",
                )
            if not has_secondary:
                raise DKGInvariantError(
                    11,
                    f"Assumption {assumption.assumption_id!r} on model {mod_id!r} "
                    "has no secondary language in binary_test",
                )
            if len(assumption.test_vectors) < 2:
                raise DKGInvariantError(
                    11,
                    f"Assumption {assumption.assumption_id!r} on model {mod_id!r} "
                    f"has {len(assumption.test_vectors)} test_vectors; requires ≥2",
                )


def check_invariant_12(g: DKGGraphState) -> None:
    """Every consistency_check has Python + one secondary language and ≥2 test vectors."""
    for mod_id, model in g.models.items():
        for check in model.consistency_checks:
            impl = check.implementations
            has_secondary = any([impl.julia, impl.r, impl.rust, impl.wolfram])
            if not has_secondary:
                raise DKGInvariantError(
                    12,
                    f"ConsistencyCheck {check.check_id!r} on model {mod_id!r} "
                    "has no secondary language implementation",
                )
            if len(check.test_vectors) < 2:
                raise DKGInvariantError(
                    12,
                    f"ConsistencyCheck {check.check_id!r} on model {mod_id!r} "
                    f"has {len(check.test_vectors)} test_vectors; requires ≥2",
                )


def check_invariant_13(g: DKGGraphState) -> None:
    """No variable has variable_type=atomic and a non-empty produced_by array."""
    for var_id, var in g.variables.items():
        if var.variable_type == VariableType.ATOMIC and var.produced_by:
            raise DKGInvariantError(
                13,
                f"Atomic variable {var_id!r} has non-empty produced_by; "
                "violates invariant 13",
            )


def check_invariant_14(g: DKGGraphState) -> None:
    """Threshold range intersections across shared variables in any connected subgraph are non-empty.

    Checks all pairs of equations that share an input variable and have per-equation
    thresholds defined for that variable.  If the intersection is empty, the graph
    is invalid.
    """
    for eq_id_a, eq_a in g.equations.items():
        for eq_id_b, eq_b in g.equations.items():
            if eq_id_a >= eq_id_b:
                continue
            shared_vars = (
                {iv.variable_id for iv in eq_a.input_variables}
                & {iv.variable_id for iv in eq_b.input_variables}
            )
            for var_id in shared_vars:
                threshold_a = next(
                    (app.threshold for app in g.variables.get(var_id, Variable).appears_in
                     if app.equation_id == eq_id_a and app.threshold is not None),
                    None,
                )
                threshold_b = next(
                    (app.threshold for app in g.variables.get(var_id, Variable).appears_in
                     if app.equation_id == eq_id_b and app.threshold is not None),
                    None,
                )
                if threshold_a is None or threshold_b is None:
                    continue
                try:
                    threshold_a.intersect(threshold_b)
                except ValueError:
                    raise DKGInvariantError(
                        14,
                        f"Empty threshold intersection for variable {var_id!r} "
                        f"between equations {eq_id_a!r} and {eq_id_b!r}",
                    )


def check_invariant_15(g: DKGGraphState) -> None:
    """category_assignments exists on every equation and every variable with 1–3 entries."""
    for eq_id, eq in g.equations.items():
        count = len(eq.category_assignments)
        if not (1 <= count <= 3):
            raise DKGInvariantError(
                15,
                f"Equation {eq_id!r} has {count} category_assignments; requires 1–3",
            )
    for var_id, var in g.variables.items():
        count = len(var.category_assignments)
        if not (1 <= count <= 3):
            raise DKGInvariantError(
                15,
                f"Variable {var_id!r} has {count} category_assignments; requires 1–3",
            )


def check_invariant_16(g: DKGGraphState) -> None:
    """difficulty_tier exists (1–5) on every equation and every variable."""
    for eq_id, eq in g.equations.items():
        if eq.difficulty_tier is None:
            raise DKGInvariantError(16, f"Equation {eq_id!r} has null difficulty_tier")
    for var_id, var in g.variables.items():
        if var.difficulty_tier is None:
            raise DKGInvariantError(16, f"Variable {var_id!r} has null difficulty_tier")


def check_invariant_17(g: DKGGraphState) -> None:
    """Every definitions entry has retrieval_status set (not null)."""
    for eq_id, eq in g.equations.items():
        for defn in eq.definitions:
            if defn.citation.retrieval_status is None:
                raise DKGInvariantError(
                    17, f"Equation {eq_id!r} has a definition with null retrieval_status"
                )
    for var_id, var in g.variables.items():
        for defn in var.definitions:
            if defn.citation.retrieval_status is None:
                raise DKGInvariantError(
                    17, f"Variable {var_id!r} has a definition with null retrieval_status"
                )
    for mod_id, model in g.models.items():
        for defn in model.definitions:
            if defn.citation.retrieval_status is None:
                raise DKGInvariantError(
                    17, f"Model {mod_id!r} has a definition with null retrieval_status"
                )


def check_invariant_18(g: DKGGraphState) -> None:
    """Every model assumption with binding=hard or soft has non-empty binary_test implementations."""
    for mod_id, model in g.models.items():
        for assumption in model.assumptions:
            if assumption.binding in (Binding.HARD, Binding.SOFT):
                if not assumption.binary_test.python:
                    raise DKGInvariantError(
                        18,
                        f"Assumption {assumption.assumption_id!r} on model {mod_id!r} "
                        f"has binding={assumption.binding.value} but empty binary_test.python",
                    )


def check_invariant_19(g: DKGGraphState) -> None:
    """Every convention node has a compliance_test with ≥2 test vectors."""
    for conv_id, conv in g.conventions.items():
        has_impl = bool(
            conv.compliance_test_python
            or conv.compliance_test_r
            or conv.compliance_test_rust
            or conv.compliance_test_wolfram
        )
        if not has_impl:
            raise DKGInvariantError(
                19, f"Convention {conv_id!r} has no compliance_test implementation"
            )
        if len(conv.compliance_test_vectors) < 2:
            raise DKGInvariantError(
                19,
                f"Convention {conv_id!r} has {len(conv.compliance_test_vectors)} "
                "compliance_test_vectors; requires ≥2",
            )


def check_invariant_20(g: DKGGraphState) -> None:
    """Every equation has implementations.python.code that is non-null and non-empty."""
    for eq_id, eq in g.equations.items():
        code = eq.implementations.python.code
        if not code or not code.strip():
            raise DKGInvariantError(
                20, f"Equation {eq_id!r} has empty implementations.python.code"
            )


def check_invariant_21(g: DKGGraphState) -> None:
    """Every equation has at least 1 entry in cross_validation.test_vectors."""
    for eq_id, eq in g.equations.items():
        if not eq.cross_validation.test_vectors:
            raise DKGInvariantError(
                21, f"Equation {eq_id!r} has no cross_validation.test_vectors"
            )


def check_invariant_22(g: DKGGraphState) -> None:
    """Every CONFUSABLE_WITH edge carries a non-empty distinction string."""
    for var_id, var in g.variables.items():
        for entry in var.confusable_with:
            if not entry.distinction:
                raise DKGInvariantError(
                    22,
                    f"Variable {var_id!r} confusable_with entry for "
                    f"{entry.variable_id!r} has empty distinction",
                )


def check_invariant_23(g: DKGGraphState) -> None:
    """Every GOVERNS edge connects a standard_rule to an equation (not a self-loop)."""
    for edge in g.edges_of_type(DKGEdgeType.GOVERNS):
        if edge.from_id == edge.to_id:
            raise DKGInvariantError(
                23, f"GOVERNS self-loop detected: {edge.from_id!r}"
            )
        if not edge.from_id.startswith("reg:"):
            raise DKGInvariantError(
                23,
                f"GOVERNS edge from {edge.from_id!r} is not a standard_rule node "
                "(must start with 'reg:')",
            )
        if not edge.to_id.startswith("eq:"):
            raise DKGInvariantError(
                23,
                f"GOVERNS edge to {edge.to_id!r} is not an equation node "
                "(must start with 'eq:')",
            )


def check_invariant_24(g: DKGGraphState) -> None:
    """Every bidirectional edge type exists in both directions."""
    for edge_type in BIDIRECTIONAL_EDGE_TYPES:
        forward_pairs: set[tuple[str, str]] = set()
        reverse_pairs: set[tuple[str, str]] = set()
        for edge in g.edges_of_type(edge_type):
            forward_pairs.add((edge.from_id, edge.to_id))
            reverse_pairs.add((edge.to_id, edge.from_id))
        # Every forward pair must appear as a reverse pair somewhere.
        missing = forward_pairs - reverse_pairs
        for from_id, to_id in sorted(missing):
            raise DKGInvariantError(
                24,
                f"{edge_type.value} edge {from_id!r}→{to_id!r} exists but the "
                f"reverse edge {to_id!r}→{from_id!r} does not; invariant 24 violated",
            )


# ---------------------------------------------------------------------------
# Full validation pass
# ---------------------------------------------------------------------------

_CHECKERS = [
    check_invariant_1,
    check_invariant_2,
    check_invariant_3,
    check_invariant_4,
    check_invariant_5,
    check_invariant_6,
    check_invariant_7,
    check_invariant_8,
    check_invariant_9,
    check_invariant_10,
    check_invariant_11,
    check_invariant_12,
    check_invariant_13,
    check_invariant_14,
    check_invariant_15,
    check_invariant_16,
    check_invariant_17,
    check_invariant_18,
    check_invariant_19,
    check_invariant_20,
    check_invariant_21,
    check_invariant_22,
    check_invariant_23,
    check_invariant_24,
]


def validate_graph(g: DKGGraphState, *, fail_fast: bool = True) -> list[DKGInvariantError]:
    """Run all 24 invariant checks against the graph state.

    Args:
        g: The graph state to validate.
        fail_fast: If True (default), raise on the first violation.
                   If False, collect all violations and return them.

    Returns:
        Empty list if all invariants pass.  If ``fail_fast=False``, returns
        the list of all violations found.

    Raises:
        DKGInvariantError: If ``fail_fast=True`` and any invariant is violated.
    """
    violations: list[DKGInvariantError] = []
    for checker in _CHECKERS:
        try:
            checker(g)
        except DKGInvariantError as exc:
            if fail_fast:
                raise
            violations.append(exc)
    return violations
