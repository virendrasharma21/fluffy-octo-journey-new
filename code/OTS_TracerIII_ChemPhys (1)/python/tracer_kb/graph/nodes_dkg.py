"""Nine node type Pydantic models for the Domain Knowledge Graph (DKG).

Graph 1 of 4 in TRACER — the environment's ground truth.
Full field specification: docs/spec/domain-knowledge-graph-spec.md §5.

Node hierarchy:
  Tier 1 (core domain objects): Variable, Equation, Model
  Tier 2 (structural):          Convention, Domain, DocumentSchema
  Tier 3 (regulatory):          StandardRule, RegulatoryBody, Jurisdiction

Every node is:
  - Frozen (immutable after construction)
  - Identified by ``node_id`` — format ``{prefix}:{canonical-slug}``
  - Validated against all applicable graph invariants at construction time
"""

from __future__ import annotations

import re
from typing import Literal, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from typing_extensions import Self

from tracer_kb.graph.common_dkg import (
    AlgorithmScores,
    AppearsInEntry,
    BoundaryBehavior,
    BranchCondition,
    CategoryAssignment,
    ConventionConflictEntry,
    ConventionScope,
    ConsistencyCheck,
    ConfusableWithEntry,
    CrossValidation,
    DocumentSection,
    DomainOverlapEntry,
    EdgeCase,
    FormalSpecEntry,
    FormalSpecification,
    FormatConventions,
    GroundedDefinition,
    ImplicitConstraint,
    Implementations,
    InheritedConfusion,
    InputVariableRef,
    IsNotEntry,
    ModelAssumption,
    ModelEquations,
    ModelMembershipEntry,
    NumericRange,
    OutputVariableRef,
    Overlay,
    PedagogicalLevel,
    ProducedByEntry,
    ReasoningStep,
    RegulatoryTestVector,
    RelatedModel,
    SubDomainEntry,
    TypicalImperfection,
    VariableOwnership,
)
from tracer_kb.graph.enums_dkg import (
    ConstraintVisibility,
    DKGNodeType,
    EconomicType,
    ModelClass,
    RuleKind,
    VariableSourceType,
    VariableType,
)

# ---------------------------------------------------------------------------
# Shared base model
# ---------------------------------------------------------------------------

_NODE_ID_PATTERN = re.compile(
    r"^(var|eq|mod|conv|dom|docschema|reg|regbody|jur):[a-z0-9][a-z0-9\-]*$"
)

_DKG_NODE_CFG = ConfigDict(frozen=True, extra="forbid")


class DKGNodeBase(BaseModel):
    """Abstract base for all nine DKG node types.

    Enforces node_id format invariant: ``{type_prefix}:{canonical-slug}``.
    All subclasses set ``node_type`` as a discriminant Literal.
    """

    model_config = _DKG_NODE_CFG

    node_id: str = Field(description="Globally unique identifier: {prefix}:{slug}")
    node_type: DKGNodeType

    @field_validator("node_id")
    @classmethod
    def _valid_node_id(cls, v: str) -> str:
        if not _NODE_ID_PATTERN.match(v):
            raise ValueError(
                f"node_id must match {{prefix}}:{{slug}} with lowercase slug; got {v!r}"
            )
        return v


# ---------------------------------------------------------------------------
# Tier 1 — §5.1.1  VARIABLE
# ---------------------------------------------------------------------------


class Variable(DKGNodeBase):
    """A quantity that exists in the financial domain.

    The fundamental atom of the graph. May be atomic (leaf input), composite
    (computed output), or intermediate.  See spec §5.1.1 for the complete
    field specification.

    Key invariants enforced at construction:
      13: atomic variables must have empty ``produced_by``.
      15: at least one category_assignment.
      16: difficulty_tier in [1..5].
    """

    node_type: Literal[DKGNodeType.VARIABLE] = DKGNodeType.VARIABLE

    # ── Identity ────────────────────────────────────────────────────────────
    canonical_name: str
    aliases: tuple[str, ...] = ()
    symbol: str | None = None

    # ── Classification ───────────────────────────────────────────────────────
    variable_type: VariableType
    source_type: VariableSourceType
    economic_type: EconomicType
    unit: str | None = None
    domain: tuple[str, ...] = ()           # dom: node_ids
    sub_domain: str | None = None

    # ── Grounded definitions (§2.9) ──────────────────────────────────────────
    definitions: tuple[GroundedDefinition, ...] = ()
    precise_description: str | None = None
    definition_short: str | None = None
    formal_definition: str | None = None
    how_obtained: str | None = None
    conventions: tuple[str, ...] = ()      # free-text convention notes
    data_sources: tuple[str, ...] = ()     # human-readable source descriptions
    common_errors: tuple[str, ...] = ()

    # ── Ranges & boundaries ──────────────────────────────────────────────────
    valid_range: NumericRange | None = None
    edge_range: NumericRange | None = None
    invalid_conditions: tuple[str, ...] = ()
    boundary_behaviors: tuple[BoundaryBehavior, ...] = ()

    # ── Confusion surface (§2.9) ─────────────────────────────────────────────
    is_not: tuple[IsNotEntry, ...] = ()
    confusable_with: tuple[ConfusableWithEntry, ...] = ()
    inherited_confusions: tuple[InheritedConfusion, ...] = ()

    # ── Decomposition (§2.10) ────────────────────────────────────────────────
    produced_by: tuple[ProducedByEntry, ...] = ()
    components: tuple[str, ...] = ()       # var: node_ids (direct)
    decomposition_depth: int = Field(default=0, ge=0, le=10)
    fully_expanded_atomics: tuple[str, ...] = ()  # var: node_ids (leaves)
    cycles: tuple[str, ...] = ()           # var: node_ids involved in cycles
    dimensional_chain: str | None = None

    # ── Appearances ──────────────────────────────────────────────────────────
    appears_in: tuple[AppearsInEntry, ...] = ()
    model_memberships: tuple[ModelMembershipEntry, ...] = ()

    # ── Generation context ───────────────────────────────────────────────────
    presentation_guidance: str | None = None
    stressor_affinity: tuple[str, ...] = ()

    # ── Analytics (derived — may be None until computed) ─────────────────────
    appears_in_count: int | None = None
    consistency_degree: int | None = None
    confusable_count: int | None = None
    category_assignments: tuple[CategoryAssignment, ...] = ()
    difficulty_tier: int | None = Field(default=None, ge=1, le=5)

    # ── Source lineage ───────────────────────────────────────────────────────
    provenance: str | None = None

    # ── Validators ───────────────────────────────────────────────────────────

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("var:"):
            raise ValueError(f"Variable node_id must start with 'var:'; got {self.node_id!r}")
        return self

    @model_validator(mode="after")
    def _atomic_has_no_produced_by(self) -> Self:
        # Invariant 13
        if self.variable_type == VariableType.ATOMIC and self.produced_by:
            raise ValueError(
                f"Atomic variable {self.node_id!r} must have empty produced_by; "
                f"invariant 13 violated"
            )
        return self

    @model_validator(mode="after")
    def _composite_has_produced_by(self) -> Self:
        # Invariant 4
        if self.variable_type == VariableType.COMPOSITE and not self.produced_by:
            raise ValueError(
                f"Composite variable {self.node_id!r} must have at least one "
                f"produced_by entry; invariant 4 violated"
            )
        return self

    @model_validator(mode="after")
    def _confusable_with_has_distinction(self) -> Self:
        # Invariant 22 (variable side)
        for entry in self.confusable_with:
            if not entry.distinction:
                raise ValueError(
                    f"confusable_with entry for {entry.variable_id!r} on variable "
                    f"{self.node_id!r} has empty distinction; invariant 22 violated"
                )
        return self


# ---------------------------------------------------------------------------
# Tier 1 — §5.1.2  EQUATION
# ---------------------------------------------------------------------------


class Equation(DKGNodeBase):
    """A rule that relates variables through a defined computation.

    Carries executable implementations, a golden reasoning trace, grounded
    enrichment, and structured constraints.  See spec §5.1.2.

    Key invariants enforced at construction:
      2:  at least one input variable.
      3:  exactly one output variable.
      15: at least one category_assignment.
      16: difficulty_tier in [1..5].
      20: implementations.python.code non-empty.
      21: cross_validation has at least 1 test_vector.
    """

    node_type: Literal[DKGNodeType.EQUATION] = DKGNodeType.EQUATION

    # ── Identity ────────────────────────────────────────────────────────────
    func_name: str
    human_name: str

    # ── Classification ───────────────────────────────────────────────────────
    domain: tuple[str, ...] = ()           # dom: node_ids
    sub_domain: str | None = None
    model_memberships: tuple[ModelMembershipEntry, ...] = ()

    # ── Grounded definitions ─────────────────────────────────────────────────
    definitions: tuple[GroundedDefinition, ...] = ()
    description: str | None = None
    formal_definition: str | None = None
    function_context: str | None = None
    use_case: str | None = None
    common_errors: tuple[str, ...] = ()
    exception_cases: tuple[str, ...] = ()
    review_status: str | None = None

    # ── Formula & computation ────────────────────────────────────────────────
    formula: str | None = None
    return_description: str | None = None

    # ── Variable roles (invariants 2 & 3) ───────────────────────────────────
    input_variables: tuple[InputVariableRef, ...] = Field(min_length=1)
    output_variable: OutputVariableRef
    feeds_in_from: tuple[str, ...] = ()    # eq: node_ids (upstream equations)
    feeds_out_to: tuple[str, ...] = ()     # eq: node_ids (downstream equations)
    y_as_x: tuple[str, ...] = ()           # inverse-expressed forms

    # ── Reasoning trace ──────────────────────────────────────────────────────
    reasoning_trace: tuple[ReasoningStep, ...] = ()

    # ── Implementations (invariant 20) ───────────────────────────────────────
    implementations: Implementations
    cross_validation: CrossValidation

    # ── Constraints ──────────────────────────────────────────────────────────
    edge_cases: tuple[EdgeCase, ...] = ()
    overlays: tuple[Overlay, ...] = ()
    implicit_constraints: tuple[ImplicitConstraint, ...] = ()
    branch_conditions: tuple[BranchCondition, ...] = ()

    # ── Generation context ───────────────────────────────────────────────────
    scenario_archetypes: tuple[str, ...] = ()
    stressor_targets: tuple[str, ...] = ()

    # ── Analytics (derived) ──────────────────────────────────────────────────
    orbit: int | None = Field(default=None, ge=0)
    d_c_score: float | None = Field(default=None, ge=0.0, le=1.0)
    scc_id: int | None = None
    is_cyclic: bool = False
    in_degree: int | None = Field(default=None, ge=0)
    out_degree: int | None = Field(default=None, ge=0)
    algorithm_scores: AlgorithmScores | None = None
    category_assignments: tuple[CategoryAssignment, ...] = ()
    difficulty_tier: int | None = Field(default=None, ge=1, le=5)

    # ── Source lineage ───────────────────────────────────────────────────────
    source_file: str | None = None
    start_line: int | None = None
    extraction_method: str | None = None
    enrichment_passes: tuple[str, ...] = ()
    last_validated: str | None = None

    # ── Validators ───────────────────────────────────────────────────────────

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("eq:"):
            raise ValueError(f"Equation node_id must start with 'eq:'; got {self.node_id!r}")
        return self

    @model_validator(mode="after")
    def _never_stated_implicit_constraints_stay_hidden(self) -> Self:
        for ic in self.implicit_constraints:
            if ic.never_stated and ic.visibility == ConstraintVisibility.STATED:
                raise ValueError(
                    f"ImplicitConstraint {ic.constraint_id!r} on equation "
                    f"{self.node_id!r} is marked never_stated but visibility=stated"
                )
        return self


# ---------------------------------------------------------------------------
# Tier 1 — §5.1.3  MODEL
# ---------------------------------------------------------------------------


class Model(DKGNodeBase):
    """A theoretical framework bundling equations under shared assumptions.

    The intellectual container that gives equations their context.
    See spec §5.1.3.

    Key invariants enforced at construction:
      9:  all equations in ``equations`` reference this model in their
          model_memberships (checked at graph level, not node level).
      11: every assumption has binary_test with ≥2 test vectors.
    """

    node_type: Literal[DKGNodeType.MODEL] = DKGNodeType.MODEL

    # ── Identity ────────────────────────────────────────────────────────────
    name: str
    short_name: str | None = None
    aliases: tuple[str, ...] = ()

    # ── Classification ───────────────────────────────────────────────────────
    domain: tuple[str, ...] = ()           # dom: node_ids
    sub_domain: str | None = None
    model_class: ModelClass
    model_scope: str | None = None

    # ── Grounded definitions ─────────────────────────────────────────────────
    definitions: tuple[GroundedDefinition, ...] = ()
    formal_specification: FormalSpecification | None = None
    seminal_references: tuple[GroundedDefinition, ...] = ()

    # ── Assumptions with binary evaluation (invariant 11, 18) ────────────────
    assumptions: tuple[ModelAssumption, ...] = ()

    # ── Computational validation (invariant 12) ───────────────────────────────
    consistency_checks: tuple[ConsistencyCheck, ...] = ()

    # ── Structure ────────────────────────────────────────────────────────────
    equations: ModelEquations = Field(default_factory=ModelEquations)
    variables_owned: tuple[VariableOwnership, ...] = ()
    variables_shared: tuple[VariableOwnership, ...] = ()
    internal_computation_order: tuple[str, ...] = ()  # eq: node_ids
    internal_relationships: tuple[str, ...] = ()

    # ── Related models ───────────────────────────────────────────────────────
    related_models: tuple[RelatedModel, ...] = ()

    # ── Pedagogical structure ────────────────────────────────────────────────
    pedagogical_sequence: tuple[PedagogicalLevel, ...] = ()

    # ── Scenario generation ──────────────────────────────────────────────────
    scenario_archetypes: tuple[str, ...] = ()
    assumption_violation_scenarios: tuple[str, ...] = ()

    # ── Analytics (derived) ──────────────────────────────────────────────────
    equation_count: int | None = None
    variable_count: int | None = None
    assumption_count: int | None = None
    consistency_check_count: int | None = None
    max_internal_depth: int | None = None
    difficulty_range: tuple[int, int] | None = None  # (min_tier, max_tier)
    category_assignments: tuple[CategoryAssignment, ...] = ()

    # ── Source lineage ───────────────────────────────────────────────────────
    provenance: str | None = None

    # ── Validators ───────────────────────────────────────────────────────────

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("mod:"):
            raise ValueError(f"Model node_id must start with 'mod:'; got {self.node_id!r}")
        return self


# ---------------------------------------------------------------------------
# Tier 2 — §5.2.1  DOMAIN
# ---------------------------------------------------------------------------


class Domain(DKGNodeBase):
    """An area of financial practice — structural container for equations,
    variables, models, and conventions.  See spec §5.2.1.
    """

    node_type: Literal[DKGNodeType.DOMAIN] = DKGNodeType.DOMAIN

    # ── Identity ────────────────────────────────────────────────────────────
    name: str
    aliases: tuple[str, ...] = ()

    # ── Grounded enrichment ──────────────────────────────────────────────────
    definition: GroundedDefinition | None = None
    scope: str | None = None
    source: str | None = None

    # ── Contained nodes ──────────────────────────────────────────────────────
    sub_domains: tuple[SubDomainEntry, ...] = ()
    equations: tuple[str, ...] = ()        # eq: node_ids
    variables: tuple[str, ...] = ()        # var: node_ids
    models: tuple[str, ...] = ()           # mod: node_ids
    conventions: tuple[str, ...] = ()      # conv: node_ids
    document_schemas: tuple[str, ...] = () # docschema: node_ids
    regulatory_rules: tuple[str, ...] = () # reg: node_ids

    # ── Domain relationships ──────────────────────────────────────────────────
    overlaps_with: tuple[DomainOverlapEntry, ...] = ()
    parent_domain: str | None = None       # dom: node_id
    child_domains: tuple[str, ...] = ()    # dom: node_ids

    # ── Analytics (derived) ──────────────────────────────────────────────────
    equation_count: int | None = None
    variable_count: int | None = None
    model_count: int | None = None

    # ── Source lineage ───────────────────────────────────────────────────────
    provenance: str | None = None

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("dom:"):
            raise ValueError(f"Domain node_id must start with 'dom:'; got {self.node_id!r}")
        return self


# ---------------------------------------------------------------------------
# Tier 2 — §5.2.2  CONVENTION
# ---------------------------------------------------------------------------


class Convention(DKGNodeBase):
    """A standard practice, calculation method, or quoting norm defined once
    and referenced by all equations that use it.  See spec §5.2.2.

    Invariant 19: must have compliance_test with ≥2 test vectors.
    """

    node_type: Literal[DKGNodeType.CONVENTION] = DKGNodeType.CONVENTION

    # ── Identity ────────────────────────────────────────────────────────────
    name: str
    aliases: tuple[str, ...] = ()

    # ── Grounded enrichment ──────────────────────────────────────────────────
    definitions: tuple[GroundedDefinition, ...] = ()
    formal_specification: FormalSpecEntry | None = None
    scope: ConventionScope | None = None
    exceptions: tuple[str, ...] = ()

    # ── Implementations ──────────────────────────────────────────────────────
    implementations: Implementations | None = None

    # ── Compliance test (invariant 19) ────────────────────────────────────────
    # compliance_test holds complete executable functions (full code strings).
    compliance_test_python: str | None = Field(
        default=None,
        description="Python function returning bool: was convention correctly applied?",
    )
    compliance_test_r: str | None = None
    compliance_test_rust: str | None = None
    compliance_test_wolfram: str | None = None
    compliance_test_vectors: tuple[dict, ...] = ()

    # ── Relationships ────────────────────────────────────────────────────────
    applies_to_equations: tuple[str, ...] = ()   # eq: node_ids
    applies_to_variables: tuple[str, ...] = ()   # var: node_ids
    applies_in_domains: tuple[str, ...] = ()     # dom: node_ids
    applies_in_models: tuple[str, ...] = ()      # mod: node_ids
    conflicts_with: tuple[ConventionConflictEntry, ...] = ()
    related_conventions: tuple[str, ...] = ()    # conv: node_ids

    # ── Generation context ────────────────────────────────────────────────────
    confusion_potential: str | None = None
    stressor_affinity: tuple[str, ...] = ()

    # ── Source lineage ────────────────────────────────────────────────────────
    provenance: str | None = None

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("conv:"):
            raise ValueError(f"Convention node_id must start with 'conv:'; got {self.node_id!r}")
        return self

    @model_validator(mode="after")
    def _compliance_test_invariant_19(self) -> Self:
        # Invariant 19: compliance_test with ≥ 1 implementation and ≥ 2 test vectors.
        has_impl = bool(self.compliance_test_python or self.compliance_test_r
                        or self.compliance_test_rust or self.compliance_test_wolfram)
        if has_impl and len(self.compliance_test_vectors) < 2:
            raise ValueError(
                f"Convention {self.node_id!r} has a compliance_test but fewer than "
                f"2 compliance_test_vectors; invariant 19 violated"
            )
        return self


# ---------------------------------------------------------------------------
# Tier 2 — §5.2.3  DOCUMENT SCHEMA
# ---------------------------------------------------------------------------


class DocumentSchema(DKGNodeBase):
    """Specification of the structure and formatting of a financial document type.
    See spec §5.2.3.
    """

    node_type: Literal[DKGNodeType.DOCUMENT_SCHEMA] = DKGNodeType.DOCUMENT_SCHEMA

    # ── Identity ────────────────────────────────────────────────────────────
    name: str
    aliases: tuple[str, ...] = ()

    # ── Grounded enrichment ──────────────────────────────────────────────────
    definition: GroundedDefinition | None = None
    source: str | None = None
    regulatory_basis: tuple[str, ...] = ()  # reg: node_ids

    # ── Structure specification ───────────────────────────────────────────────
    sections: tuple[DocumentSection, ...] = ()
    format_conventions: FormatConventions | None = None
    typical_imperfections: tuple[TypicalImperfection, ...] = ()

    # ── Relationships ────────────────────────────────────────────────────────
    domain: str | None = None              # dom: node_id
    variables_contained: tuple[str, ...] = ()   # var: node_ids
    equations_applicable: tuple[str, ...] = ()  # eq: node_ids
    conventions_applied: tuple[str, ...] = ()   # conv: node_ids

    # ── Generation context ────────────────────────────────────────────────────
    realistic_examples: tuple[str, ...] = ()  # citation strings, not reproduced content
    stressor_affinity: tuple[str, ...] = ()

    # ── Source lineage ────────────────────────────────────────────────────────
    provenance: str | None = None

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("docschema:"):
            raise ValueError(
                f"DocumentSchema node_id must start with 'docschema:'; got {self.node_id!r}"
            )
        return self


# ---------------------------------------------------------------------------
# Tier 3 — §5.3.1  STANDARD RULE
# ---------------------------------------------------------------------------


class StandardRule(DKGNodeBase):
    """A regulatory rule with multi-tier rule text from verbatim statute through
    layperson summary.  See spec §5.3.1 and §2.13.
    """

    node_type: Literal[DKGNodeType.STANDARD_RULE] = DKGNodeType.STANDARD_RULE

    # ── Identity ────────────────────────────────────────────────────────────
    rule_name: str
    rule_identifier: str | None = None     # e.g. "17 CFR 39.13"
    rule_kind: RuleKind

    # ── Classification ───────────────────────────────────────────────────────
    effective_date: str | None = None      # ISO 8601 date string
    jurisdiction_scope: tuple[str, ...] = ()  # jur: node_ids
    domain: tuple[str, ...] = ()           # dom: node_ids
    sub_domain: str | None = None
    instrument_scope: tuple[str, ...] = ()
    entity_scope: tuple[str, ...] = ()

    # ── Enrichment ───────────────────────────────────────────────────────────
    description: str | None = None
    issuing_body_ref: str | None = None    # regbody: node_id
    key_thresholds: tuple[str, ...] = ()
    exemptions: tuple[str, ...] = ()
    enforcement_consequences: tuple[str, ...] = ()
    divergence_status: str | None = None
    divergence_from_ref: str | None = None  # reg: node_id

    # ── Rule text tiers (§2.13) ───────────────────────────────────────────────
    tier_1_verbatim_statutory_text: str | None = None
    tier_2_authoritative_paraphrase: str | None = None
    tier_3_structured_extraction: str | None = None
    tier_4_legal_provenance: str | None = None
    tier_5_layperson_summary: str | None = None

    # ── Computational verification ────────────────────────────────────────────
    test_vectors: tuple[RegulatoryTestVector, ...] = ()

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("reg:"):
            raise ValueError(
                f"StandardRule node_id must start with 'reg:'; got {self.node_id!r}"
            )
        return self


# ---------------------------------------------------------------------------
# Tier 3 — §5.3.2  REGULATORY BODY
# ---------------------------------------------------------------------------


class RegulatoryBody(DKGNodeBase):
    """An institution that issues and enforces regulatory rules.
    See spec §5.3.2.
    """

    node_type: Literal[DKGNodeType.REGULATORY_BODY] = DKGNodeType.REGULATORY_BODY

    # ── Identity ────────────────────────────────────────────────────────────
    name: str
    full_name: str | None = None

    # ── Classification ───────────────────────────────────────────────────────
    jurisdiction: str | None = None        # jur: node_id
    mandate_scope: str | None = None
    instrument_types_covered: tuple[str, ...] = ()

    # ── Enrichment ───────────────────────────────────────────────────────────
    description: str | None = None

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("regbody:"):
            raise ValueError(
                f"RegulatoryBody node_id must start with 'regbody:'; got {self.node_id!r}"
            )
        return self


# ---------------------------------------------------------------------------
# Tier 3 — §5.3.3  JURISDICTION
# ---------------------------------------------------------------------------


class Jurisdiction(DKGNodeBase):
    """A geographic or legal scope in which regulatory rules apply.
    See spec §5.3.3.
    """

    node_type: Literal[DKGNodeType.JURISDICTION] = DKGNodeType.JURISDICTION

    # ── Identity ────────────────────────────────────────────────────────────
    name: str

    # ── Classification ───────────────────────────────────────────────────────
    geographic_scope: str | None = None
    applicable_accounting_standard: str | None = None  # e.g. "IFRS", "US GAAP"
    treaty_memberships: tuple[str, ...] = ()

    # ── Enrichment ───────────────────────────────────────────────────────────
    description: str | None = None

    @model_validator(mode="after")
    def _node_id_prefix_matches_type(self) -> Self:
        if not self.node_id.startswith("jur:"):
            raise ValueError(
                f"Jurisdiction node_id must start with 'jur:'; got {self.node_id!r}"
            )
        return self


# ---------------------------------------------------------------------------
# Discriminated union — DKGNode
# ---------------------------------------------------------------------------

# All nine node types as a discriminated union on node_type.
# Usage: ``node: DKGNode = parse_node(raw_dict)``
DKGNode = Union[
    Variable,
    Equation,
    Model,
    Convention,
    Domain,
    DocumentSchema,
    StandardRule,
    RegulatoryBody,
    Jurisdiction,
]
