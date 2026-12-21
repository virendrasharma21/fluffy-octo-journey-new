"""Shared sub-models for the Domain Knowledge Graph (DKG) — Graph 1 of 4.

These are structural building blocks used by multiple node types. They are
frozen Pydantic v2 models — all instances are immutable after construction.

References: docs/spec/domain-knowledge-graph-spec.md §2.7–§2.11
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from typing_extensions import Self

from tracer_kb.graph.enums_dkg import (
    AssumptionViolationSeverity,
    Binding,
    ConstraintVisibility,
    DKGRubricCategory,
    EmpiricalEvidenceStatus,
    ImperfectionFrequency,
    ReasoningStepType,
    RetrievalStatus,
    VerificationMethod,
)

# ---------------------------------------------------------------------------
# Base config shared by all DKG sub-models
# ---------------------------------------------------------------------------

_DKG_CFG = ConfigDict(frozen=True, extra="forbid")


# ---------------------------------------------------------------------------
# §2.9 — Citation and grounded definitions
# ---------------------------------------------------------------------------


class Citation(BaseModel):
    """Authoritative source reference for a specific claim or definition (§2.9).

    Every enrichment field must carry a citation with a verified retrieval
    status or be explicitly flagged as ungrounded.
    """

    model_config = _DKG_CFG

    source: str = Field(
        description="Author, title, year, publisher or journal."
    )
    location: str | None = Field(
        default=None,
        description="Page, section, equation number, or URL fragment.",
    )
    retrieval_status: RetrievalStatus = Field(
        description="Whether the source was verified against the actual document."
    )


class GroundedDefinition(BaseModel):
    """One retrieved definition with its citation (§2.9).

    Invariant 17: retrieval_status is never null.
    """

    model_config = _DKG_CFG

    text: str
    citation: Citation

    @property
    def retrieval_status(self) -> RetrievalStatus:
        return self.citation.retrieval_status


# ---------------------------------------------------------------------------
# §2.7 — Numeric range / threshold
# ---------------------------------------------------------------------------


class NumericRange(BaseModel):
    """Bounded or half-bounded numeric range for a variable in one equation.

    ``None`` means unbounded in that direction.  When a variable appears in
    multiple equations, the effective threshold is the intersection of all
    per-equation NumericRange instances — see invariant 14.
    """

    model_config = _DKG_CFG

    min: float | None = None
    max: float | None = None
    range_note: str = Field(
        description="Explains why these bounds apply in the equation context."
    )

    @model_validator(mode="after")
    def _bounds_are_ordered(self) -> Self:
        if self.min is not None and self.max is not None and self.min >= self.max:
            raise ValueError(
                f"NumericRange requires min < max; got min={self.min}, max={self.max}"
            )
        return self

    def intersect(self, other: "NumericRange") -> "NumericRange":
        """Return the intersection range, raising ValueError if empty."""
        new_min = max(
            (x for x in (self.min, other.min) if x is not None),
            default=None,
        )
        new_max = min(
            (x for x in (self.max, other.max) if x is not None),
            default=None,
        )
        if new_min is not None and new_max is not None and new_min >= new_max:
            raise ValueError(
                f"Empty threshold intersection: [{self.min}, {self.max}] ∩ "
                f"[{other.min}, {other.max}]"
            )
        return NumericRange(
            min=new_min,
            max=new_max,
            range_note=f"Intersection of: {self.range_note!r} and {other.range_note!r}",
        )


class BoundaryBehavior(BaseModel):
    """What happens at a specific boundary value of a variable (§5.1.1)."""

    model_config = _DKG_CFG

    value: float | str  # numeric value or symbolic (e.g., "0", "inf")
    behavior: str
    significance: str


# ---------------------------------------------------------------------------
# §2.7 — Category assignment
# ---------------------------------------------------------------------------


class CategoryAssignment(BaseModel):
    """Maps a node to one of the nine rubric parent categories (§2.7, §2.8).

    Each node carries 1–3 assignments in ranked order.
    Invariant 15: every equation and variable has at least one.
    """

    model_config = _DKG_CFG

    category: DKGRubricCategory
    rationale: str = Field(
        description="Why this node's constraints belong to this category."
    )
    rank: int = Field(
        ge=1,
        le=3,
        description="1 = primary, 2 = secondary, 3 = tertiary.",
    )


# ---------------------------------------------------------------------------
# §2.7 — Constraint types (edge cases, overlays, implicit constraints, branch conditions)
# ---------------------------------------------------------------------------


class EdgeCase(BaseModel):
    """Boundary condition where standard computation behaves differently (§2.7).

    ``condition_evaluable`` is valid Python that can be eval'd against scenario
    parameters.  Example: ``"debt_value == 0"``
    """

    model_config = _DKG_CFG

    case_id: str
    condition_natural: str
    condition_evaluable: str
    behavior: str
    triggered_by: tuple[str, ...] = Field(
        default=(),
        description="variable_ids that trigger this edge case.",
    )
    verification: VerificationMethod
    visibility: ConstraintVisibility
    d_c_weight: float = Field(ge=0.0, le=1.0)


class Overlay(BaseModel):
    """Convention or domain constraint on how an equation should be applied (§2.7).

    Verified by LLM judge.  The ``judge_rubric`` is the specific binary
    question the judge must answer (yes = pass, no = fail).
    """

    model_config = _DKG_CFG

    overlay_id: str
    constraint_text: str
    constraint_type: str
    binding: Binding
    visibility: ConstraintVisibility
    verification: VerificationMethod
    judge_rubric: str = Field(
        description="Binary yes/no question for the LLM judge."
    )
    d_c_weight: float = Field(ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _judge_rubric_required_for_llm(self) -> Self:
        if self.verification == VerificationMethod.LLM_JUDGE and not self.judge_rubric:
            raise ValueError("Overlay with llm_judge verification requires a non-empty judge_rubric")
        return self


class ImplicitConstraint(BaseModel):
    """Hidden requirement the agent must satisfy without being told (§2.7).

    Invariant: ``never_stated`` overlays must not appear in rendered scenarios.
    """

    model_config = _DKG_CFG

    constraint_id: str
    type: str
    constraint: str
    binding: Binding
    variables_bound: tuple[str, ...] = ()
    verification: VerificationMethod
    condition_evaluable: str | None = None
    never_stated: bool
    activation_condition: str | None = None


class BranchCondition(BaseModel):
    """Conditional expression within an equation's computation (§2.7, §2.10)."""

    model_config = _DKG_CFG

    condition_id: str
    condition: str
    condition_evaluable: str
    step_index: int = Field(ge=0)
    verification: VerificationMethod


# ---------------------------------------------------------------------------
# §2.10 — Implementations (multi-language executable code)
# ---------------------------------------------------------------------------


class LanguageImpl(BaseModel):
    """Executable implementation of an equation or test in one language (§2.10)."""

    model_config = _DKG_CFG

    code: str = Field(description="Complete executable source code.")
    dependencies: tuple[str, ...] = Field(
        default=(),
        description="Package/module names required by this implementation.",
    )
    precision: str | None = Field(
        default=None,
        description="Numeric precision guarantee, e.g. 'float64', '1e-10'.",
    )
    tested: bool = False

    @field_validator("code")
    @classmethod
    def _code_non_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Implementation code must be non-empty")
        return v


class Implementations(BaseModel):
    """Multi-language implementations for one equation or check (§2.10).

    Invariant 20: python.code must be non-null and non-empty.
    At least one additional language is required for cross-validation.
    """

    model_config = _DKG_CFG

    python: LanguageImpl
    julia: LanguageImpl | None = None
    r: LanguageImpl | None = None
    rust: LanguageImpl | None = None
    wolfram: LanguageImpl | None = None

    @model_validator(mode="after")
    def _requires_secondary_language(self) -> Self:
        secondary = [self.julia, self.r, self.rust, self.wolfram]
        if not any(impl is not None for impl in secondary):
            raise ValueError(
                "Implementations requires at least one secondary language "
                "(julia, r, rust, or wolfram) for cross-validation"
            )
        return self


class BinaryTestImpl(BaseModel):
    """Multi-language binary test functions for model assumption checks (§2.11).

    Invariant 11, 18: hard/soft assumptions need python + one additional language.
    """

    model_config = _DKG_CFG

    python: str = Field(description="Complete Python function returning bool.")
    r: str | None = None
    rust: str | None = None
    wolfram: str | None = None

    @field_validator("python")
    @classmethod
    def _python_non_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Binary test python implementation must be non-empty")
        return v

    @model_validator(mode="after")
    def _requires_secondary(self) -> Self:
        if not any([self.r, self.rust, self.wolfram]):
            raise ValueError(
                "BinaryTestImpl requires at least one secondary language "
                "(r, rust, or wolfram)"
            )
        return self


# ---------------------------------------------------------------------------
# §2.10 — Test vectors
# ---------------------------------------------------------------------------


class DKGTestVector(BaseModel):
    """Input/output pair for validating an implementation or check (§2.10).

    Every executable function in the graph must have at least 2 test vectors.
    """

    model_config = _DKG_CFG

    description: str
    inputs: dict[str, Any]
    expected_output: Any
    reasoning: str | None = None


# ---------------------------------------------------------------------------
# §2.10 — Cross-validation
# ---------------------------------------------------------------------------


class CrossValidation(BaseModel):
    """Results of multi-language cross-validation for an equation (§2.10).

    Invariant 21: at least 1 test_vector required.
    """

    model_config = _DKG_CFG

    test_vectors: tuple[DKGTestVector, ...] = Field(min_length=1)
    all_implementations_agree: bool | None = None
    max_discrepancy: float | None = None
    symbolic_verified: bool = False


# ---------------------------------------------------------------------------
# §2.10 — Reasoning trace
# ---------------------------------------------------------------------------


class FanOutBranch(BaseModel):
    """One branch in a reasoning step's fan-out (§2.10)."""

    model_config = _DKG_CFG

    condition: str
    condition_evaluable: str
    outcome_type: str
    reasoning: str
    next_step: str | None = None


class ReasoningStep(BaseModel):
    """One step in an equation's golden reasoning trace (§2.10).

    The trace is the source for SFT golden demonstrations.  The reward
    function checks the agent's reasoning process against this structure.
    """

    model_config = _DKG_CFG

    step_id: str
    step_type: ReasoningStepType
    description: str
    action: str
    variable_refs: tuple[str, ...] = ()
    fan_out: tuple[FanOutBranch, ...] = ()


# ---------------------------------------------------------------------------
# §2.11 — Model assumption and consistency check
# ---------------------------------------------------------------------------


class ViolationConsequence(BaseModel):
    """What happens when a model assumption is violated (§2.11)."""

    model_config = _DKG_CFG

    statement: str
    source: Citation
    severity: AssumptionViolationSeverity


class EmpiricalEvidence(BaseModel):
    """Empirical track record of a model assumption (§2.11)."""

    model_config = _DKG_CFG

    status: EmpiricalEvidenceStatus
    source: Citation
    finding: str


class ModelAssumption(BaseModel):
    """A premise that a model's equations require to be valid (§2.11).

    Invariants 11, 18: hard/soft assumptions require binary_test with
    python + one secondary language, and at least 2 passing test vectors.
    """

    model_config = _DKG_CFG

    assumption_id: str
    statement: str
    formal: str | None = Field(
        default=None,
        description="Mathematical statement where applicable.",
    )
    source: Citation
    category: str
    binding: Binding
    binary_test: BinaryTestImpl
    test_vectors: tuple[DKGTestVector, ...] = Field(min_length=2)
    violation_consequence: ViolationConsequence
    alternative_models_on_violation: tuple[str, ...] = Field(
        default=(),
        description="model_ids to use when this assumption is violated.",
    )
    empirical_evidence: EmpiricalEvidence


class ConsistencyCheck(BaseModel):
    """Computational coherence verification within a model (§2.11).

    Example: put-call parity in BSM.
    Invariant 12: requires python + one secondary language, ≥2 test vectors.
    """

    model_config = _DKG_CFG

    check_id: str
    name: str
    statement: str
    source: Citation
    implementations: Implementations
    test_vectors: tuple[DKGTestVector, ...] = Field(min_length=2)


# ---------------------------------------------------------------------------
# §2.12 — Document schema sub-models
# ---------------------------------------------------------------------------


class FormatConventions(BaseModel):
    """Formatting norms for a specific document type (§2.12)."""

    model_config = _DKG_CFG

    number_format: str | None = None      # e.g. "$1,234.56"
    date_format: str | None = None        # e.g. "MM/DD/YYYY"
    currency_display: str | None = None   # e.g. "USD symbol prefix"
    negative_convention: str | None = None  # e.g. "parentheses" or "minus sign"
    rounding: str | None = None


class LineItem(BaseModel):
    """One data point in a financial document (§2.12)."""

    model_config = _DKG_CFG

    name: str
    variable_ref: str | None = None  # var: node_id, if mapped
    required: bool = True
    source: str | None = None


class DocumentSection(BaseModel):
    """A structural division of a financial document (§2.12)."""

    model_config = _DKG_CFG

    section_name: str
    required: bool = True
    subsections: tuple["DocumentSubsection", ...] = ()


class DocumentSubsection(BaseModel):
    """A sub-division of a document section, containing line items (§2.12)."""

    model_config = _DKG_CFG

    name: str
    line_items: tuple[LineItem, ...] = ()


# Required for self-referential annotation resolution
DocumentSection.model_rebuild()


class TypicalImperfection(BaseModel):
    """A realistic defect found in real-world document instances (§2.12)."""

    model_config = _DKG_CFG

    imperfection: str
    frequency: ImperfectionFrequency
    source: str | None = None


# ---------------------------------------------------------------------------
# §5.1.1 Variable node sub-types (confusion surface, decomposition, appearances)
# ---------------------------------------------------------------------------


class IsNotEntry(BaseModel):
    """What this variable is NOT — primary ammunition for context poisoning (§2.9)."""

    model_config = _DKG_CFG

    confused_with: str
    distinction: str
    consequence_if_confused: str
    related_variable: str | None = None  # var: node_id


class ConfusableWithEntry(BaseModel):
    """Another variable that shares a name but has different meaning (§2.7, §2.15)."""

    model_config = _DKG_CFG

    variable_id: str  # var: node_id
    shared_names: tuple[str, ...] = Field(min_length=1)
    distinction: str
    cross_domain: bool = False
    domains: tuple[str, ...] = ()  # dom: node_ids


class InheritedConfusion(BaseModel):
    """Confusion risk inherited from a component variable (§2.9)."""

    model_config = _DKG_CFG

    from_variable: str  # var: node_id
    confusion: str
    relevance: str


class ProducedByEntry(BaseModel):
    """Maps a composite variable to one of its producing equations (§5.1.1)."""

    model_config = _DKG_CFG

    equation_id: str  # eq: node_id
    method: str | None = None
    note: str | None = None


class AppearsInEntry(BaseModel):
    """Records one equation appearance with per-equation threshold (§5.1.1)."""

    model_config = _DKG_CFG

    equation_id: str  # eq: node_id
    role: str  # "input" or "output"
    param_name: str
    param_key: str
    local_description: str | None = None
    threshold: NumericRange | None = None


class ModelMembershipEntry(BaseModel):
    """Records a variable's or equation's membership in a Model (§5.1.1, §5.1.2)."""

    model_config = _DKG_CFG

    model_id: str  # mod: node_id
    role: str
    note: str | None = None


# ---------------------------------------------------------------------------
# §5.1.2 Equation node sub-types (variable roles)
# ---------------------------------------------------------------------------


class InputVariableRef(BaseModel):
    """One input variable to an equation with its role and param metadata (§5.1.2)."""

    model_config = _DKG_CFG

    variable_id: str  # var: node_id
    param_name: str
    param_key: str
    role: str
    how_used: str


class OutputVariableRef(BaseModel):
    """The single output variable of an equation (§5.1.2)."""

    model_config = _DKG_CFG

    variable_id: str  # var: node_id
    description: str


# ---------------------------------------------------------------------------
# §5.1.3 Model node sub-types (formal spec, structure, pedagogical sequence)
# ---------------------------------------------------------------------------


class FormalSpecItem(BaseModel):
    """One element of a model's formal mathematical specification (§5.1.3)."""

    model_config = _DKG_CFG

    statement: str
    latex: str | None = None
    source: Citation
    equation_ref: str | None = None  # eq: node_id


class FormalSpecification(BaseModel):
    """A model's formal mathematical structure (§5.1.3)."""

    model_config = _DKG_CFG

    dynamics: FormalSpecItem | None = None
    pricing_formulas: tuple[FormalSpecItem, ...] = ()
    key_relations: tuple[FormalSpecItem, ...] = ()


class VariableOwnership(BaseModel):
    """A variable that is central to or specific to a model (§5.1.3)."""

    model_config = _DKG_CFG

    variable_id: str  # var: node_id
    role_in_model: str
    also_in: tuple[str, ...] = ()  # mod: node_ids (for shared variables)


class RelatedModel(BaseModel):
    """A model relationship entry (§5.1.3, §2.11)."""

    model_config = _DKG_CFG

    model_id: str  # mod: node_id
    relationship: str  # ModelRelationshipType value
    assumptions_relaxed: tuple[str, ...] = ()
    shared_variables: tuple[str, ...] = ()
    note_source: str | None = None


class PedagogicalLevel(BaseModel):
    """One level in a model's teaching sequence (§2.11)."""

    model_config = _DKG_CFG

    level: int = Field(ge=1)
    topic: str
    equations: tuple[str, ...] = ()  # eq: node_ids
    source: Citation


class ModelEquations(BaseModel):
    """Equations organized by role within a model (§5.1.3)."""

    model_config = _DKG_CFG

    foundation: tuple[str, ...] = ()   # eq: node_ids
    derived: tuple[str, ...] = ()
    inverse: tuple[str, ...] = ()
    extensions: tuple[str, ...] = ()
    verification: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# §2.14 — Algorithm scores (derived analytics)
# ---------------------------------------------------------------------------


class AlgorithmScores(BaseModel):
    """Graph-theoretic centrality measures for an equation node (§2.14).

    All values are derived from graph topology and recomputable.
    None means the score has not been computed yet.
    """

    model_config = _DKG_CFG

    pagerank: float | None = None
    katz: float | None = None
    betweenness_undirected: float | None = None
    eigenvector: float | None = None
    harmonic: float | None = None
    k_core: int | None = None
    burt_brokerage: float | None = None
    in_degree: int | None = None
    out_degree: int | None = None


# ---------------------------------------------------------------------------
# §6.3 — Edge payload types
# ---------------------------------------------------------------------------


class ConfusableWithEdge(BaseModel):
    """Properties carried on a CONFUSABLE_WITH edge (§6.3).

    Invariant 22: distinction must be non-empty.
    """

    model_config = _DKG_CFG

    from_id: str  # var: node_id
    to_id: str    # var: node_id
    shared_names: tuple[str, ...] = Field(min_length=1)
    distinction: str = Field(min_length=1)
    cross_domain: bool = False
    domains: tuple[str, ...] = ()


class DomainOverlapEdge(BaseModel):
    """Properties carried on a DOMAIN_OVERLAPS edge (§6.5)."""

    model_config = _DKG_CFG

    from_id: str   # dom: node_id
    to_id: str     # dom: node_id
    shared_variables_count: int = Field(ge=0)
    shared_equations_count: int = Field(ge=0)
    nature: str | None = None


# ---------------------------------------------------------------------------
# §5.2.1 Domain node sub-types
# ---------------------------------------------------------------------------


class SubDomainEntry(BaseModel):
    """A named sub-domain with its definition (§5.2.1)."""

    model_config = _DKG_CFG

    name: str
    definition: str
    source: str | None = None


class DomainOverlapEntry(BaseModel):
    """Records overlap with another domain (§5.2.1)."""

    model_config = _DKG_CFG

    domain_id: str  # dom: node_id
    shared_variables_count: int = Field(ge=0)
    shared_equations_count: int = Field(ge=0)
    nature: str | None = None


# ---------------------------------------------------------------------------
# §5.2.2 Convention node sub-types
# ---------------------------------------------------------------------------


class ConventionScope(BaseModel):
    """What instruments or contexts a convention applies to (§5.2.2)."""

    model_config = _DKG_CFG

    description: str
    source: Citation


class ConventionConflictEntry(BaseModel):
    """Records a conflict with another convention (§5.2.2)."""

    model_config = _DKG_CFG

    convention_id: str  # conv: node_id
    nature: str
    resolution: str


class FormalSpecEntry(BaseModel):
    """The formal specification of a convention (§5.2.2)."""

    model_config = _DKG_CFG

    statement: str
    formal: str | None = None
    source: Citation


# ---------------------------------------------------------------------------
# §5.3.1 Standard Rule node sub-types
# ---------------------------------------------------------------------------


class RegulatoryTestVector(BaseModel):
    """Test vector for a regulatory rule's computational verification (§5.3.1)."""

    model_config = _DKG_CFG

    description: str
    inputs: dict[str, Any]
    expected_outcome: str
    reasoning: str
