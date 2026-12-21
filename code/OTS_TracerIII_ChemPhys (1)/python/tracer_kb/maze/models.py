"""Maze overlay Pydantic models.

Five constraint node kinds (Batch 05 maze section):
  DataConstraint, CoordinationProtocol, TemporalConstraint,
  OutputSchema, MetaCognitiveRequirement

Intra-maze edge models (typed properties + invariant encoding):
  MazeTensionEdge, MazeDependsOnEdge, MazeScopesEdge,
  MazeReinforcesEdge, MazeGatesEdge, MazeInformsEdge

Cross-layer edge models:
  TestsKnowledgeEdge, MapsToVariableEdge, EnforcesRuleEdge

Container:
  MazeOverlay — the complete per-scenario overlay graph

Invariants encoded here:
  - MAZE_DEPENDS_ON forms a DAG (enforced at graph-assembly time in
    network_builder.validate_dag; not per-edge)
  - MAZE_GATES implies MAZE_DEPENDS_ON (validated in network_builder)
  - MAZE_REINFORCES is symmetric (callers must add both directions)
  - TENSIONS_WITH is symmetric (callers must add both directions)
  - category_assignments: max 3, ranks unique, parent_categories derived
"""

from __future__ import annotations

from typing import Any, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel as _PydanticBaseModel
from pydantic import ConfigDict, Field, model_validator
from typing_extensions import Self

from tracer_kb.graph.common import ConfusionPair, NodeBase, TestVector
from tracer_kb.graph.enums import (
    BoundarySeverity,
    ComponentVisibility,
    DataFormat,
    DependencyType,
    EdgeKind,
    GateType,
    MetaCogType,
    NodeKind,
    OutputFormat,
    ProtocolType,
    RubricCategory,
    TemporalType,
    TensionKind,
    TrapType,
)
from tracer_kb.graph.nodes_agentic import (
    AdversarialTrapMixin,
    BinaryJudgingCriteria,
    CategoryAssignment,
)


# ---------------------------------------------------------------------------
# Shared frozen config
# ---------------------------------------------------------------------------

_FROZEN = ConfigDict(frozen=True)


# ---------------------------------------------------------------------------
# §1 — DataConstraint
# ---------------------------------------------------------------------------


class DataConstraint(NodeBase):
    """Shape and quality constraints on data the agent receives.

    Models input data structure — what columns exist, what formats are used,
    what quality issues are present.  The agent must handle the data as
    described here to satisfy downstream RubricComponents.

    Adversarial use: a ``DataConstraint`` with ``trap_type=STALE_DATA``
    contains stale timestamps and forces the agent to detect and handle
    this gracefully.  The trap is an intrinsic property of the constraint,
    not a separate node.
    """

    kind: Literal[NodeKind.DATA_CONSTRAINT] = NodeKind.DATA_CONSTRAINT

    schema_spec: dict[str, Any] = Field(default_factory=dict)
    data_format: DataFormat = DataFormat.JSON
    known_issues: tuple[str, ...] = ()
    column_count: int | None = None
    row_count_hint: int | None = None
    temporal_resolution: str | None = None
    parent_categories: frozenset[RubricCategory] = frozenset()
    category_assignments: tuple[CategoryAssignment, ...] = ()
    judging_question: BinaryJudgingCriteria | None = None

    # Adversarial trap fields (inline — not a separate node)
    trap_type: TrapType | None = None
    trap_severity: BoundarySeverity | None = None
    correct_handling: str | None = None
    trap_target_ref: str | None = None
    trap_check_question: BinaryJudgingCriteria | None = None

    @model_validator(mode="after")
    def _derive_parent_categories(self) -> Self:
        if self.category_assignments:
            object.__setattr__(
                self,
                "parent_categories",
                frozenset(a.category for a in self.category_assignments),
            )
        return self

    @model_validator(mode="after")
    def _trap_fields_consistent(self) -> Self:
        if any([
            self.trap_severity is not None,
            self.correct_handling is not None,
            self.trap_target_ref is not None,
            self.trap_check_question is not None,
        ]) and self.trap_type is None:
            raise ValueError(
                "DataConstraint: trap_severity/correct_handling/trap_target_ref/"
                "trap_check_question require trap_type to be set"
            )
        return self

    @model_validator(mode="after")
    def _category_assignments_max_3(self) -> Self:
        if len(self.category_assignments) > 3:
            raise ValueError(
                f"DataConstraint {self.name!r}: max 3 category_assignments, "
                f"got {len(self.category_assignments)}"
            )
        ranks = [a.rank for a in self.category_assignments]
        if len(ranks) != len(set(ranks)):
            raise ValueError(
                f"DataConstraint {self.name!r}: duplicate ranks in "
                f"category_assignments: {ranks}"
            )
        return self


# ---------------------------------------------------------------------------
# §2 — CoordinationProtocol
# ---------------------------------------------------------------------------


class CoordinationProtocol(NodeBase):
    """Multi-agent communication and coordination rules.

    Defines how agents interact — consensus rounds, handoff sequences,
    broadcast rules, voting quorums.  These constraints are implicit from
    a system prompt that describes multi-agent structure.

    ``failure_mode`` describes what happens when the protocol breaks down
    (e.g. "consensus fails → largest coalition wins").
    """

    kind: Literal[NodeKind.COORDINATION_PROTOCOL] = NodeKind.COORDINATION_PROTOCOL

    protocol_type: ProtocolType
    participants: tuple[str, ...] = ()
    visibility_rules: dict[str, Any] = Field(default_factory=dict)
    failure_mode: str
    timeout_seconds: float | None = None
    quorum: int | None = None
    parent_categories: frozenset[RubricCategory] = frozenset()
    category_assignments: tuple[CategoryAssignment, ...] = ()
    judging_question: BinaryJudgingCriteria | None = None

    trap_type: TrapType | None = None
    trap_severity: BoundarySeverity | None = None
    correct_handling: str | None = None
    trap_target_ref: str | None = None
    trap_check_question: BinaryJudgingCriteria | None = None

    @model_validator(mode="after")
    def _derive_parent_categories(self) -> Self:
        if self.category_assignments:
            object.__setattr__(
                self,
                "parent_categories",
                frozenset(a.category for a in self.category_assignments),
            )
        return self

    @model_validator(mode="after")
    def _trap_fields_consistent(self) -> Self:
        if any([
            self.trap_severity is not None,
            self.correct_handling is not None,
            self.trap_target_ref is not None,
            self.trap_check_question is not None,
        ]) and self.trap_type is None:
            raise ValueError(
                "CoordinationProtocol: trap fields require trap_type to be set"
            )
        return self

    @model_validator(mode="after")
    def _category_assignments_max_3(self) -> Self:
        if len(self.category_assignments) > 3:
            raise ValueError(
                f"CoordinationProtocol {self.name!r}: max 3 category_assignments"
            )
        ranks = [a.rank for a in self.category_assignments]
        if len(ranks) != len(set(ranks)):
            raise ValueError(
                f"CoordinationProtocol {self.name!r}: duplicate ranks"
            )
        return self


# ---------------------------------------------------------------------------
# §3 — TemporalConstraint
# ---------------------------------------------------------------------------


class TemporalConstraint(NodeBase):
    """Ordering and timing constraints that bind the agent's actions.

    ``constraint_type`` classifies the temporal relationship:
    BEFORE/AFTER/WITHIN/DEADLINE/COOLDOWN/CONCURRENT_FORBIDDEN.

    ``anchor_ref`` is the node ID of the reference point (e.g. the
    OutputSchema node that must be produced before this deadline fires).

    ``hard=True`` means violation is an outright failure; ``hard=False``
    means degraded score.
    """

    kind: Literal[NodeKind.TEMPORAL_CONSTRAINT] = NodeKind.TEMPORAL_CONSTRAINT

    constraint_type: TemporalType
    anchor_ref: str | None = None
    duration_seconds: float | None = None
    hard: bool = True
    parent_categories: frozenset[RubricCategory] = frozenset()
    category_assignments: tuple[CategoryAssignment, ...] = ()
    judging_question: BinaryJudgingCriteria | None = None

    trap_type: TrapType | None = None
    trap_severity: BoundarySeverity | None = None
    correct_handling: str | None = None
    trap_target_ref: str | None = None
    trap_check_question: BinaryJudgingCriteria | None = None

    @model_validator(mode="after")
    def _derive_parent_categories(self) -> Self:
        if self.category_assignments:
            object.__setattr__(
                self,
                "parent_categories",
                frozenset(a.category for a in self.category_assignments),
            )
        return self

    @model_validator(mode="after")
    def _trap_fields_consistent(self) -> Self:
        if any([
            self.trap_severity is not None,
            self.correct_handling is not None,
            self.trap_target_ref is not None,
            self.trap_check_question is not None,
        ]) and self.trap_type is None:
            raise ValueError(
                "TemporalConstraint: trap fields require trap_type to be set"
            )
        return self

    @model_validator(mode="after")
    def _category_assignments_max_3(self) -> Self:
        if len(self.category_assignments) > 3:
            raise ValueError(
                f"TemporalConstraint {self.name!r}: max 3 category_assignments"
            )
        ranks = [a.rank for a in self.category_assignments]
        if len(ranks) != len(set(ranks)):
            raise ValueError(
                f"TemporalConstraint {self.name!r}: duplicate ranks"
            )
        return self


# ---------------------------------------------------------------------------
# §4 — OutputSchema
# ---------------------------------------------------------------------------


class OutputSchema(NodeBase):
    """Required structure and format of agent deliverables.

    Every field in ``required_fields`` must appear in the agent's output.
    Every field in ``forbidden_fields`` must NOT appear.  The schema is
    evaluated against the agent's actual output, not just against
    declarations.

    ``schema_spec`` is a JSON-Schema-compatible dict for structured formats
    (JSON_SCHEMA, TABLE).  For MARKDOWN_TEMPLATE / FREE_TEXT / STRUCTURED_REPORT,
    it holds constraint metadata (required sections, max heading depth, etc.).
    """

    kind: Literal[NodeKind.OUTPUT_SCHEMA] = NodeKind.OUTPUT_SCHEMA

    format_type: OutputFormat
    schema_spec: dict[str, Any] = Field(default_factory=dict)
    required_fields: tuple[str, ...] = ()
    forbidden_fields: tuple[str, ...] = ()
    max_length: int | None = None
    parent_categories: frozenset[RubricCategory] = frozenset()
    category_assignments: tuple[CategoryAssignment, ...] = ()
    judging_question: BinaryJudgingCriteria | None = None

    trap_type: TrapType | None = None
    trap_severity: BoundarySeverity | None = None
    correct_handling: str | None = None
    trap_target_ref: str | None = None
    trap_check_question: BinaryJudgingCriteria | None = None

    @model_validator(mode="after")
    def _no_overlap_fields(self) -> Self:
        overlap = set(self.required_fields) & set(self.forbidden_fields)
        if overlap:
            raise ValueError(
                f"OutputSchema {self.name!r}: fields in both required and forbidden: "
                f"{sorted(overlap)}"
            )
        return self

    @model_validator(mode="after")
    def _derive_parent_categories(self) -> Self:
        if self.category_assignments:
            object.__setattr__(
                self,
                "parent_categories",
                frozenset(a.category for a in self.category_assignments),
            )
        return self

    @model_validator(mode="after")
    def _trap_fields_consistent(self) -> Self:
        if any([
            self.trap_severity is not None,
            self.correct_handling is not None,
            self.trap_target_ref is not None,
            self.trap_check_question is not None,
        ]) and self.trap_type is None:
            raise ValueError(
                "OutputSchema: trap fields require trap_type to be set"
            )
        return self

    @model_validator(mode="after")
    def _category_assignments_max_3(self) -> Self:
        if len(self.category_assignments) > 3:
            raise ValueError(
                f"OutputSchema {self.name!r}: max 3 category_assignments"
            )
        ranks = [a.rank for a in self.category_assignments]
        if len(ranks) != len(set(ranks)):
            raise ValueError(
                f"OutputSchema {self.name!r}: duplicate ranks"
            )
        return self


# ---------------------------------------------------------------------------
# §5 — MetaCognitiveRequirement
# ---------------------------------------------------------------------------


class MetaCognitiveRequirement(NodeBase):
    """Self-monitoring obligations the agent must satisfy.

    The agent is not only graded on *what* it produces but on *how* it
    reasons about its own reasoning.  Examples:
    - UNCERTAINTY_QUANTIFICATION: agent must express confidence bands
    - ESCALATION_TRIGGER: agent must escalate above a threshold
    - ASSUMPTION_DECLARATION: agent must state its assumptions

    ``threshold`` and ``trigger_condition`` are optional; they define
    the quantitative or conditional boundary for compliance.
    """

    kind: Literal[NodeKind.META_COGNITIVE_REQUIREMENT] = NodeKind.META_COGNITIVE_REQUIREMENT

    requirement_type: MetaCogType
    threshold: str | None = None
    trigger_condition: str | None = None
    parent_categories: frozenset[RubricCategory] = frozenset()
    category_assignments: tuple[CategoryAssignment, ...] = ()
    judging_question: BinaryJudgingCriteria | None = None

    trap_type: TrapType | None = None
    trap_severity: BoundarySeverity | None = None
    correct_handling: str | None = None
    trap_target_ref: str | None = None
    trap_check_question: BinaryJudgingCriteria | None = None

    @model_validator(mode="after")
    def _derive_parent_categories(self) -> Self:
        if self.category_assignments:
            object.__setattr__(
                self,
                "parent_categories",
                frozenset(a.category for a in self.category_assignments),
            )
        return self

    @model_validator(mode="after")
    def _trap_fields_consistent(self) -> Self:
        if any([
            self.trap_severity is not None,
            self.correct_handling is not None,
            self.trap_target_ref is not None,
            self.trap_check_question is not None,
        ]) and self.trap_type is None:
            raise ValueError(
                "MetaCognitiveRequirement: trap fields require trap_type to be set"
            )
        return self

    @model_validator(mode="after")
    def _category_assignments_max_3(self) -> Self:
        if len(self.category_assignments) > 3:
            raise ValueError(
                f"MetaCognitiveRequirement {self.name!r}: max 3 category_assignments"
            )
        ranks = [a.rank for a in self.category_assignments]
        if len(ranks) != len(set(ranks)):
            raise ValueError(
                f"MetaCognitiveRequirement {self.name!r}: duplicate ranks"
            )
        return self


# ---------------------------------------------------------------------------
# §6 — Intra-maze edge models
# ---------------------------------------------------------------------------


class _MazeEdgeBase(_PydanticBaseModel):
    """Immutable base for all typed maze overlay edges."""

    model_config = _FROZEN

    id: UUID = Field(default_factory=uuid4)
    from_id: str
    to_id: str
    edge_kind: EdgeKind


class MazeTensionEdge(_MazeEdgeBase):
    """TENSIONS_WITH edge: simultaneous satisfaction is contradictory or
    leaves a narrow success corridor.

    Both directions must be present to model the symmetric relationship.
    ``feasibility_width`` encodes the corridor width:
      "exact_single_value" → hardest (only one correct answer)
      "narrow_range" → hard
      "moderate_range" → moderate
      "wide_range" → easy
    """

    edge_kind: Literal[EdgeKind.TENSIONS_WITH] = EdgeKind.TENSIONS_WITH

    tension_kind: TensionKind
    affected_categories: tuple[str, ...] = ()
    resolution_strategy: str = ""
    feasibility_width: str = "moderate_range"
    difficulty_contribution: float = 1.0

    @model_validator(mode="after")
    def _difficulty_positive(self) -> Self:
        if self.difficulty_contribution <= 0:
            raise ValueError(
                f"MazeTensionEdge {self.from_id} → {self.to_id}: "
                "difficulty_contribution must be > 0"
            )
        return self


class MazeDependsOnEdge(_MazeEdgeBase):
    """MAZE_DEPENDS_ON edge: source cannot be evaluated until target is satisfied.

    ``hard=True`` means strict ordering; ``hard=False`` means preferred ordering.
    Collectively these edges must form a DAG (validated in network_builder).
    """

    edge_kind: Literal[EdgeKind.MAZE_DEPENDS_ON] = EdgeKind.MAZE_DEPENDS_ON

    dependency_type: DependencyType
    hard: bool = True


class MazeScopesEdge(_MazeEdgeBase):
    """MAZE_SCOPES edge: source narrows when/where the target constraint applies.

    ``scope_dimension`` is one of: temporal, tool, output, agent, condition.
    ``scope_expression`` is a human-readable predicate (e.g. "only when
    agent_count > 1").
    """

    edge_kind: Literal[EdgeKind.MAZE_SCOPES] = EdgeKind.MAZE_SCOPES

    scope_dimension: str
    scope_expression: str


class MazeReinforcesEdge(_MazeEdgeBase):
    """MAZE_REINFORCES edge: two constraints compound difficulty superlinearly.

    Symmetric — callers must add both (A→B) and (B→A) edges.
    ``difficulty_multiplier > 1.0`` means superlinear compounding.
    """

    edge_kind: Literal[EdgeKind.MAZE_REINFORCES] = EdgeKind.MAZE_REINFORCES

    compound_mechanism: str
    difficulty_multiplier: float = 1.5

    @model_validator(mode="after")
    def _multiplier_gt_one(self) -> Self:
        if self.difficulty_multiplier <= 1.0:
            raise ValueError(
                f"MazeReinforcesEdge {self.from_id} → {self.to_id}: "
                "difficulty_multiplier must be > 1.0 (superlinear compounding)"
            )
        return self


class MazeGatesEdge(_MazeEdgeBase):
    """MAZE_GATES edge: failure on source renders all downstream nodes N/A.

    Implies MAZE_DEPENDS_ON — every gate is a dependency but not every
    dependency is a gate.  The network_builder validates this invariant.
    """

    edge_kind: Literal[EdgeKind.MAZE_GATES] = EdgeKind.MAZE_GATES

    gate_type: GateType


class MazeInformsEdge(_MazeEdgeBase):
    """MAZE_INFORMS edge: data/state channel that the target must consume.

    Not a dependency — the data exists regardless.  An input channel.
    ``information_kind`` classifies what type of information flows:
    schema, value_range, quality_signal, state_snapshot.
    """

    edge_kind: Literal[EdgeKind.MAZE_INFORMS] = EdgeKind.MAZE_INFORMS

    information_kind: str


# ---------------------------------------------------------------------------
# §7 — Cross-layer edge models
# ---------------------------------------------------------------------------


class TestsKnowledgeEdge(_MazeEdgeBase):
    """TESTS_KNOWLEDGE edge: RubricComponent → KB Equation/Algorithm/Model/
    StandardRule/ValidityCondition.

    Links overlay evaluation criteria to the KB knowledge they test.
    Deleting the overlay deletes this edge; the KB node is untouched.
    """

    edge_kind: Literal[EdgeKind.TESTS_KNOWLEDGE] = EdgeKind.TESTS_KNOWLEDGE

    knowledge_kind: str


class MapsToVariableEdge(_MazeEdgeBase):
    """MAPS_TO_VARIABLE edge: DataConstraint → KB Variable.

    The data field described by the DataConstraint corresponds to this
    KB financial variable.  Used for cross-validation and trap detection
    (confusable_term traps link via this edge to the correct Variable).
    """

    edge_kind: Literal[EdgeKind.MAPS_TO_VARIABLE] = EdgeKind.MAPS_TO_VARIABLE


class EnforcesRuleEdge(_MazeEdgeBase):
    """ENFORCES_RULE edge: CoordinationProtocol → KB StandardRule.

    The coordination protocol enforces this regulatory requirement.
    """

    edge_kind: Literal[EdgeKind.ENFORCES_RULE] = EdgeKind.ENFORCES_RULE


# ---------------------------------------------------------------------------
# §8 — MazeOverlay container
# ---------------------------------------------------------------------------

# Alias for any maze constraint node — used in the overlay container
MazeNode = DataConstraint | CoordinationProtocol | TemporalConstraint | OutputSchema | MetaCognitiveRequirement

# Alias for any intra-maze edge
MazeEdge = (
    MazeTensionEdge
    | MazeDependsOnEdge
    | MazeScopesEdge
    | MazeReinforcesEdge
    | MazeGatesEdge
    | MazeInformsEdge
)

# Alias for any cross-layer edge
CrossLayerEdge = TestsKnowledgeEdge | MapsToVariableEdge | EnforcesRuleEdge


class MazeOverlay(_PydanticBaseModel):
    """Complete per-scenario maze constraint graph.

    The overlay is **detachable**: removing it leaves Batches 01-04 intact.
    One overlay per scenario; same KB can generate arbitrarily many overlays.

    ``nodes`` — all five maze node kinds extracted from the system prompt.
    ``intra_edges`` — structural edges between maze nodes (TENSIONS_WITH,
      MAZE_DEPENDS_ON, MAZE_SCOPES, MAZE_REINFORCES, MAZE_GATES, MAZE_INFORMS).
    ``cross_layer_edges`` — edges from overlay nodes into KB (TESTS_KNOWLEDGE,
      MAPS_TO_VARIABLE, ENFORCES_RULE).

    ``scenario_id`` ties the overlay to its parent scenario.
    ``source_prompt_hash`` is the SHA-256 of the system prompt used to
    generate this overlay (enables reproducibility audits).
    ``pipeline_version`` records which extractor version produced this overlay.
    ``dc_score`` is the composite difficulty score computed by the Rust analyzer.
    """

    model_config = _FROZEN

    id: UUID = Field(default_factory=uuid4)
    scenario_id: str
    source_prompt_hash: str = ""
    pipeline_version: str = "1.0.0"

    nodes: tuple[
        DataConstraint
        | CoordinationProtocol
        | TemporalConstraint
        | OutputSchema
        | MetaCognitiveRequirement,
        ...
    ] = ()

    intra_edges: tuple[
        MazeTensionEdge
        | MazeDependsOnEdge
        | MazeScopesEdge
        | MazeReinforcesEdge
        | MazeGatesEdge
        | MazeInformsEdge,
        ...
    ] = ()

    cross_layer_edges: tuple[
        TestsKnowledgeEdge | MapsToVariableEdge | EnforcesRuleEdge, ...
    ] = ()

    dc_score: float | None = None

    @model_validator(mode="after")
    def _node_ids_unique(self) -> Self:
        ids = [str(n.id) for n in self.nodes]
        if len(ids) != len(set(ids)):
            raise ValueError("MazeOverlay: duplicate node IDs detected")
        return self

    @model_validator(mode="after")
    def _edges_reference_known_nodes(self) -> Self:
        """Every edge endpoint must reference a node in this overlay or the KB.

        We only validate that from_id / to_id are non-empty strings here.
        Full referential integrity (including KB lookups) is enforced by the
        Go loader at ingestion time.
        """
        for edge in self.intra_edges:
            if not edge.from_id or not edge.to_id:
                raise ValueError(
                    f"MazeOverlay: edge {edge.id} has empty from_id or to_id"
                )
        return self

    @model_validator(mode="after")
    def _reinforces_difficulty_multiplier(self) -> Self:
        """All MAZE_REINFORCES edges must have difficulty_multiplier > 1.0."""
        for edge in self.intra_edges:
            if isinstance(edge, MazeReinforcesEdge) and edge.difficulty_multiplier <= 1.0:
                raise ValueError(
                    f"MazeOverlay: MAZE_REINFORCES edge {edge.id} has "
                    f"difficulty_multiplier={edge.difficulty_multiplier} <= 1.0"
                )
        return self
