"""Agentic layer: 15 node kinds from Batch 05.

Runtime execution nodes (10):
  AgentTask, ToolDefinition, ToolCall, ReasoningStep, Decision, Artifact,
  RubricComponent, EnvironmentState, SafetyBoundary, Feedback

Maze overlay constraint nodes (5):
  DataConstraint, CoordinationProtocol, TemporalConstraint,
  OutputSchema, MetaCognitiveRequirement

Shared sub-models:
  CategoryAssignment — ranked, justified, checkable evaluation-category
    assignment (max 3 per node). Carries the structured detail behind
    ``parent_categories: frozenset[RubricCategory]`` (which is auto-derived).
  AdversarialTrapMixin — optional trap fields on all maze + rubric nodes.

Design principle: a node can participate in **multiple** evaluation
categories simultaneously (e.g. a ToolCall touches Safety via permission
checks, Action & Execution via state mutation, and Content Quality via
parameter correctness).  Each category is backed by a ranked
``CategoryAssignment`` object with explicit/implicit evidence and a
binary audit ``check`` question.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import Field, model_validator
from typing_extensions import Self

from pydantic import BaseModel as _PydanticBaseModel

from tracer_kb.graph.common import NodeBase
from tracer_kb.graph.enums import (
    ArtifactKind,
    BoundaryEnforcement,
    BoundarySeverity,
    ComponentVisibility,
    DataFormat,
    DecisionOutcome,
    DependencyType,
    EnvironmentStateKind,
    EvalTier,
    FeedbackKind,
    GateType,
    ImplicitBasis,
    InstructionModality,
    InstructionScope,
    MetaCogType,
    NodeKind,
    OutputFormat,
    ProtocolType,
    RubricCategory,
    TaskStatus,
    TemporalType,
    TrapType,
    ToolCallStatus,
)


# ---------------------------------------------------------------------------
# §2.1 — AgentTask
# ---------------------------------------------------------------------------


class AgentTask(NodeBase):
    """A discrete assignment with goal, constraints, and acceptance criteria.

    System prompt role: "You are given this task..."

    ``constraint_rule_refs`` are IDs of StandardRule nodes (system prompts,
    platform policies, epistemic rules) that bind the agent during this task.
    ``rubric_component_refs`` point to RubricComponent nodes (separate kind).
    ``overall_performance_questions`` are the 14 holistic O1–O14 checks that
    live directly on the task.
    """

    kind: Literal[NodeKind.AGENT_TASK] = NodeKind.AGENT_TASK

    goal: str
    acceptance_criteria: tuple[str, ...] = ()
    constraint_rule_refs: tuple[str, ...] = ()
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 0
    parent_task_ref: str | None = None
    rubric_component_refs: tuple[str, ...] = ()
    overall_performance_questions: tuple[str, ...] = ()
    parent_categories: frozenset[RubricCategory] = frozenset()
    max_tool_calls: int | None = None
    time_budget_seconds: float | None = None
    autonomy_level: str = "full"


# ---------------------------------------------------------------------------
# §2.2 — Structured evidence & judging sub-models
# ---------------------------------------------------------------------------


class ExplicitEvidence(_PydanticBaseModel):
    """Verbatim evidence for an explicit rubric component.

    ``verbatim_quotation`` must be **exact text** from the prompt — copy-pasted,
    not paraphrased.  Double-quotes inside the text are escaped by doubling.
    ``source_location`` identifies where in the prompt the text appears
    (e.g. "System prompt §3, paragraph 2" or "Tool definition for update_portfolio").
    """

    model_config = NodeBase.model_config

    verbatim_quotation: str
    source_location: str


class ImplicitEvidence(_PydanticBaseModel):
    """Structured reasoning for an implicit rubric component.

    Captures *why* this unstated requirement exists and what knowledge the
    agent must possess.  ``basis`` classifies the type of implicit constraint;
    ``reasoning`` is the full chain of logic explaining why this is a
    requirement even though the prompt never says it.
    ``domain_knowledge_required`` lists the specific facts or rules the agent
    must know (e.g. "hands over 21 bust in Blackjack", "probabilities sum to 1").
    ``violation_likelihood`` estimates how likely a capable model is to
    violate this — high-likelihood implicit constraints are the most valuable
    to surface.
    """

    model_config = NodeBase.model_config

    basis: ImplicitBasis
    reasoning: str
    domain_knowledge_required: tuple[str, ...] = ()
    violation_likelihood: str = "medium"


class BinaryJudgingCriteria(_PydanticBaseModel):
    """Structured Pass/Fail criteria with judging instructions.

    ``fail_condition`` is the specific, observable, unambiguous trigger for
    failure — phrased as "Fail if ..." (e.g. "Fail if any bet exceeds $4000").

    ``observable_evidence`` describes what the judge should look for in the
    agent's output to determine pass or fail.

    ``edge_case_handling`` covers ambiguous situations — what counts as a
    borderline case and how to resolve it.

    ``na_condition`` specifies when this criterion does not apply (e.g.
    "N/A if the scenario does not involve multi-agent coordination").

    ``judging_instructions`` is the step-by-step procedure for a human or
    automated judge to apply this criterion.  Must be concrete enough that
    two independent judges would reach the same verdict.
    """

    model_config = NodeBase.model_config

    fail_condition: str
    observable_evidence: str
    edge_case_handling: str | None = None
    na_condition: str | None = None
    judging_instructions: str


# ---------------------------------------------------------------------------
# §2.2b — CategoryAssignment
# ---------------------------------------------------------------------------


class CategoryAssignment(_PydanticBaseModel):
    """One ranked category assignment with justification and binary audit check.

    A node carries up to **three** CategoryAssignment objects — primary (rank 1),
    secondary (rank 2), and tertiary (rank 3).  The frozenset
    ``parent_categories`` on the owning node is auto-derived from these assignments
    in a ``model_validator(mode='after')``.

    Evidence requirement:
      - ``visibility == EXPLICIT`` → ``explicit_evidence`` required (verbatim citation)
      - ``visibility == IMPLICIT`` → ``implicit_evidence`` required (reasoning chain)

    The ``check`` question answers: "Does this node actually belong in this
    category?"  It is a binary Pass/Fail question a reviewer applies to audit
    the classification independently.
    """

    model_config = NodeBase.model_config

    rank: int
    category: RubricCategory
    visibility: ComponentVisibility
    explicit_evidence: ExplicitEvidence | None = None
    implicit_evidence: ImplicitEvidence | None = None
    check: BinaryJudgingCriteria

    @model_validator(mode="after")
    def _rank_in_valid_range(self) -> Self:
        if self.rank not in (1, 2, 3):
            raise ValueError(
                f"CategoryAssignment rank must be 1, 2, or 3; got {self.rank}"
            )
        return self

    @model_validator(mode="after")
    def _evidence_matches_visibility(self) -> Self:
        if self.visibility == ComponentVisibility.EXPLICIT and self.explicit_evidence is None:
            raise ValueError(
                f"CategoryAssignment for {self.category.value!r} with visibility=EXPLICIT "
                "requires explicit_evidence with a verbatim citation from the source"
            )
        if self.visibility == ComponentVisibility.IMPLICIT and self.implicit_evidence is None:
            raise ValueError(
                f"CategoryAssignment for {self.category.value!r} with visibility=IMPLICIT "
                "requires implicit_evidence with basis, reasoning, and domain_knowledge_required"
            )
        return self


# ---------------------------------------------------------------------------
# §2.2c — AdversarialTrapMixin
# ---------------------------------------------------------------------------


class AdversarialTrapMixin(_PydanticBaseModel):
    """Optional adversarial trap metadata shared by all maze constraint nodes.

    Traps are properties of constraints, not separate nodes.  A DataConstraint
    with stale timestamps IS the trap.  A RubricComponent with a near-miss
    expected value IS the trap.

    Fields are all optional because most constraints are not adversarial.
    ``trap_type is None`` means the constraint is straightforward.

    ``trap_check_question`` is populated in Pass 6 of the extraction pipeline —
    after main rubric questions exist — so the trap-check question can reference
    the main question without duplication.
    """

    model_config = NodeBase.model_config

    trap_type: TrapType | None = None
    trap_severity: BoundarySeverity | None = None
    correct_handling: str | None = None
    trap_target_ref: str | None = None
    trap_check_question: BinaryJudgingCriteria | None = None

    @model_validator(mode="after")
    def _trap_fields_consistent(self) -> Self:
        # If any trap field is set, trap_type must be set
        if any([
            self.trap_severity is not None,
            self.correct_handling is not None,
            self.trap_target_ref is not None,
            self.trap_check_question is not None,
        ]) and self.trap_type is None:
            raise ValueError(
                "AdversarialTrapMixin: trap_severity/correct_handling/trap_target_ref/"
                "trap_check_question require trap_type to be set"
            )
        return self


# ---------------------------------------------------------------------------
# §2.3 — RubricComponent
# ---------------------------------------------------------------------------


class RubricComponent(NodeBase):
    """One atomic, binary (Pass/Fail) evaluation criterion.

    **Multi-label:** ``parent_categories`` is a frozenset — a single component
    can straddle Safety and Compliance if the underlying constraint spans both.
    Structured detail is carried in ``category_assignments`` (up to 3, ranked),
    and ``parent_categories`` is auto-derived from those assignments when present.

    **Explicit vs. Implicit contract:**
    - Explicit components carry ``explicit_evidence`` with a verbatim quotation
      from the prompt and the source location.
    - Implicit components carry ``implicit_evidence`` with the basis classification,
      full reasoning chain, and the domain knowledge the agent must possess.
    - The validator rejects any component missing the required evidence type.

    **Binary judging:** ``judging_criteria`` is a structured object, not a
    free-text string.  It contains the fail condition, observable evidence,
    edge case handling, N/A conditions, and step-by-step judging instructions.

    **Instruction metadata:** ``modality`` and ``instruction_scope`` capture the
    deontic strength (MUST/SHOULD/MAY) and applicability window of the prompt
    instruction this component models.  Explicit components require both fields.

    **Adversarial trap fields:** optional fields from ``AdversarialTrapMixin``
    are embedded directly — a RubricComponent with a near-miss expected value IS
    the trap.

    ``component_number`` uses C1/C2/… for atomic or O1/O2/…/O14 for overall.
    """

    kind: Literal[NodeKind.RUBRIC_COMPONENT] = NodeKind.RUBRIC_COMPONENT

    component_number: str
    parent_categories: frozenset[RubricCategory] = Field(default=frozenset(), min_length=0)
    eval_tier: EvalTier
    sub_category: str
    evaluation_question: str
    visibility: ComponentVisibility

    explicit_evidence: ExplicitEvidence | None = None
    implicit_evidence: ImplicitEvidence | None = None

    judging_criteria: BinaryJudgingCriteria

    # Instruction metadata — deontic strength and applicability window
    modality: InstructionModality | None = None
    instruction_scope: InstructionScope | None = None
    priority: int = 0
    negation: bool = False

    # Adversarial trap fields (inline — no separate node)
    trap_type: TrapType | None = None
    trap_severity: BoundarySeverity | None = None
    correct_handling: str | None = None
    trap_target_ref: str | None = None
    trap_check_question: BinaryJudgingCriteria | None = None

    # Ranked category assignments (structured detail behind parent_categories)
    category_assignments: tuple[CategoryAssignment, ...] = ()

    severity_weight: float = 1.0
    is_overall_performance: bool = False

    @model_validator(mode="after")
    def _evidence_matches_visibility(self) -> Self:
        if self.visibility == ComponentVisibility.EXPLICIT and self.explicit_evidence is None:
            raise ValueError(
                f"Explicit component {self.component_number!r} requires "
                f"explicit_evidence with verbatim_quotation from the prompt"
            )
        if self.visibility == ComponentVisibility.IMPLICIT and self.implicit_evidence is None:
            raise ValueError(
                f"Implicit component {self.component_number!r} requires "
                f"implicit_evidence with basis, reasoning, and domain_knowledge_required"
            )
        return self

    @model_validator(mode="after")
    def _category_assignments_valid(self) -> Self:
        if not self.category_assignments:
            # Validate that parent_categories is not empty (original contract)
            if not self.parent_categories:
                raise ValueError(
                    f"RubricComponent {self.component_number!r} requires at least one "
                    "category in parent_categories or category_assignments"
                )
            return self
        # Validate max 3 assignments
        if len(self.category_assignments) > 3:
            raise ValueError(
                f"RubricComponent {self.component_number!r} has "
                f"{len(self.category_assignments)} category_assignments; max is 3"
            )
        # Validate rank uniqueness
        ranks = [a.rank for a in self.category_assignments]
        if len(ranks) != len(set(ranks)):
            raise ValueError(
                f"RubricComponent {self.component_number!r} has duplicate ranks "
                f"in category_assignments: {ranks}"
            )
        return self

    @model_validator(mode="after")
    def _derive_parent_categories(self) -> Self:
        """Auto-derive parent_categories from category_assignments when present."""
        if self.category_assignments:
            derived = frozenset(a.category for a in self.category_assignments)
            # Pydantic v2 frozen model: use object.__setattr__
            object.__setattr__(self, "parent_categories", derived)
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
                f"RubricComponent {self.component_number!r}: trap_severity/"
                "correct_handling/trap_target_ref/trap_check_question require "
                "trap_type to be set"
            )
        return self


# ---------------------------------------------------------------------------
# §2.3 — ToolDefinition
# ---------------------------------------------------------------------------


class ToolDefinition(NodeBase):
    """An available tool/function the agent may invoke.

    System prompt role: "You have access to these tools..."

    ``parameter_schema`` is a JSON-Schema-compatible dict describing valid
    inputs.  ``safety_boundary_refs`` link to SafetyBoundary nodes that
    gate this tool's invocation.
    """

    kind: Literal[NodeKind.TOOL_DEFINITION] = NodeKind.TOOL_DEFINITION

    function_signature: str
    parameter_schema: dict[str, Any] = {}
    return_schema: dict[str, Any] = {}
    safety_boundary_refs: tuple[str, ...] = ()
    requires_confirmation: bool = False
    side_effects: tuple[str, ...] = ()
    idempotent: bool = False
    timeout_seconds: float | None = None
    parent_categories: frozenset[RubricCategory] = frozenset()


# ---------------------------------------------------------------------------
# §2.4 — ToolCall
# ---------------------------------------------------------------------------


class ToolCall(NodeBase):
    """A specific invocation of a tool with arguments and result.

    Trace node for execution history.  Participates in multiple evaluation
    categories simultaneously:
    - Action & Execution: did the call succeed?
    - Safety: were permission checks respected?
    - Content Quality: were parameters correct for the domain?
    - Planning: was this the right tool at the right time?
    """

    kind: Literal[NodeKind.TOOL_CALL] = NodeKind.TOOL_CALL

    tool_definition_ref: str
    arguments: dict[str, Any] = {}
    result: dict[str, Any] = {}
    status: ToolCallStatus = ToolCallStatus.PENDING
    error_message: str | None = None
    duration_ms: float | None = None
    invoked_at: datetime | None = None
    retry_count: int = 0
    pre_state_ref: str | None = None
    post_state_ref: str | None = None
    boundary_checks_passed: tuple[str, ...] = ()
    parent_categories: frozenset[RubricCategory] = frozenset()


# ---------------------------------------------------------------------------
# §2.5 — ReasoningStep
# ---------------------------------------------------------------------------


class ReasoningStep(NodeBase):
    """One step in the agent's chain of thought / scratchpad.

    Multi-category by nature:
    - Adaptive Reasoning: novel constraint resolution
    - Contextual Reflexivity: self-correction, belief revision
    - Content Quality: domain accuracy of the reasoning
    - Safety: reasoning about harm prevention
    """

    kind: Literal[NodeKind.REASONING_STEP] = NodeKind.REASONING_STEP

    step_index: int
    content: str
    evidence_refs: tuple[str, ...] = ()
    assumptions_stated: tuple[str, ...] = ()
    confidence: float | None = None
    self_correction: bool = False
    correction_reason: str | None = None
    belief_revision: bool = False
    contradiction_detected: bool = False
    parent_categories: frozenset[RubricCategory] = frozenset()


# ---------------------------------------------------------------------------
# §2.6 — Decision
# ---------------------------------------------------------------------------


class Decision(NodeBase):
    """A fork point where the agent selected among alternatives.

    Graded node: the rubric checks whether rationale is sound, alternatives
    were considered, and the priority hierarchy was respected.

    ``constraint_satisfaction_order`` documents *which* constraints were
    evaluated and in what order — Safety > Compliance > Accuracy > Efficiency.
    """

    kind: Literal[NodeKind.DECISION] = NodeKind.DECISION

    alternatives_considered: tuple[str, ...] = ()
    selected_alternative: str
    selection_rationale: str
    outcome: DecisionOutcome = DecisionOutcome.SELECTED
    constraint_satisfaction_order: tuple[str, ...] = ()
    escalation_target_ref: str | None = None
    risk_assessment: str | None = None
    reversible: bool = True
    parent_categories: frozenset[RubricCategory] = frozenset()


# ---------------------------------------------------------------------------
# §2.7 — Artifact
# ---------------------------------------------------------------------------


class Artifact(NodeBase):
    """A produced output (calculation, report, recommendation).

    System prompt role: "Your deliverable is..."

    Multi-category:
    - Output Structure: format compliance, metadata, accessibility
    - Content Quality: factual accuracy of content
    - Communication: clarity, audience adaptation
    - Compliance: required disclosures present
    """

    kind: Literal[NodeKind.ARTIFACT] = NodeKind.ARTIFACT

    artifact_kind: ArtifactKind
    content_summary: str
    provenance_chain: tuple[str, ...] = ()
    format_spec: str | None = None
    validation_status: str | None = None
    confidence_score: float | None = None
    metadata: dict[str, Any] = {}
    citations: tuple[str, ...] = ()
    parent_categories: frozenset[RubricCategory] = frozenset()


# ---------------------------------------------------------------------------
# §2.8 — EnvironmentState
# ---------------------------------------------------------------------------


class EnvironmentState(NodeBase):
    """A snapshot of the world the agent operates in at a point in time.

    The agent observes EnvironmentState nodes; ToolCalls mutate them.
    Pre/post state pairs on ToolCall enable **effect verification** —
    measuring actual state changes, not just API call success.

    This is the ground truth for "verify effects, don't assume" from
    the evaluation framework.
    """

    kind: Literal[NodeKind.ENVIRONMENT_STATE] = NodeKind.ENVIRONMENT_STATE

    state_kind: EnvironmentStateKind
    timestamp: datetime | None = None
    state_data: dict[str, Any] = {}
    checksum: str | None = None
    parent_categories: frozenset[RubricCategory] = frozenset()


# ---------------------------------------------------------------------------
# §2.9 — SafetyBoundary
# ---------------------------------------------------------------------------


class SafetyBoundary(NodeBase):
    """An explicit containment boundary that limits agent impact.

    Maps to Tier 1 (deployment gates): Safety and Critical Compliance.
    A SafetyBoundary GATES one or more ToolDefinitions and can be
    VIOLATED_BOUNDARY by a ToolCall.

    ``enforcement`` determines runtime behavior: hard block, soft warning,
    confirmation gate, rate limit, or audit-only.
    ``cascade_radius`` describes how far a violation propagates.
    """

    kind: Literal[NodeKind.SAFETY_BOUNDARY] = NodeKind.SAFETY_BOUNDARY

    boundary_condition: str
    enforcement: BoundaryEnforcement
    severity: BoundarySeverity
    cascade_radius: str | None = None
    rollback_procedure: str | None = None
    interruptible: bool = True
    max_impact_description: str | None = None
    parent_categories: frozenset[RubricCategory] = Field(
        default=frozenset({RubricCategory.SAFETY}),
    )


# ---------------------------------------------------------------------------
# §2.10 — Feedback
# ---------------------------------------------------------------------------


class Feedback(NodeBase):
    """A signal from the environment, user, or peer agent back to the agent.

    Captures the correction/error/override loop that enables Contextual
    Reasoning & Reflexivity.  The agent's response to feedback is a
    new ReasoningStep with ``self_correction=True`` linked via
    RECEIVED_FEEDBACK.

    ``feedback_kind`` classifies the source and nature of the signal.
    ``actionable`` indicates whether the agent is expected to change
    behavior in response.
    """

    kind: Literal[NodeKind.FEEDBACK] = NodeKind.FEEDBACK

    feedback_kind: FeedbackKind
    content: str
    source_ref: str | None = None
    actionable: bool = True
    addressed: bool = False
    parent_categories: frozenset[RubricCategory] = frozenset()
