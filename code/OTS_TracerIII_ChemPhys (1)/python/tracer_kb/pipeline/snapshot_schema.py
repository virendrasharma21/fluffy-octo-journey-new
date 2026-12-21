"""DKG snapshot schema — Pydantic v2 mirror of rust/src/bin/dkg_snapshot/schema.rs.

This file is hand-kept in sync with the Rust canonical schema and the
TypeScript mirror at graph-viewer/src/dkg/snapshot.ts. Any change here MUST
be reflected in the Rust and TypeScript mirrors, and the fixture at
tests/fixtures/dkg_tiny.json must still round-trip cleanly.

Schema version: 1

Use this module for:
- Writing `dkg_snapshot.msgpack` from Python (tests, tools, prototypes)
- Reading snapshots emitted by the Rust binary
- Validating `dkg_enriched.json` against the enrichment contract
- Building test fixtures
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

CURRENT_SCHEMA_VERSION: int = 1


class _Base(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------


class ProvenanceStatus(str, Enum):
    VERIFIED = "verified"
    RAG_GROUNDED = "rag_grounded"
    LLM_INFERRED = "llm_inferred"
    INCONSISTENT = "inconsistent"
    UNPOPULATED = "unpopulated"


class Generator(str, Enum):
    RAG_V1 = "rag_v1"
    LLM_V1 = "llm_v1"
    MANUAL = "manual"
    LEGACY_IMPORT = "legacy_import"


class RetrievalStatus(str, Enum):
    VERIFIED = "verified"
    UNGROUNDED = "ungrounded"


class Citation(_Base):
    author: str
    title: str
    year: int | None = None
    publisher_or_journal: str | None = None
    page: str | None = None
    section: str | None = None
    passage_id: str | None = None
    isbn_or_doi: str | None = None
    retrieval_status: RetrievalStatus


class FieldProvenance(_Base):
    status: ProvenanceStatus
    source: str | None = None
    citation: Citation | None = None
    generated_at: str
    generator: Generator
    model_version: str | None = None
    prompt_hash: str | None = None
    rag_chunk_ids: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Shared wrappers
# ---------------------------------------------------------------------------


class ProvenancedText(_Base):
    text: str
    provenance: FieldProvenance


class ProvenancedValue(_Base):
    value: Any
    provenance: FieldProvenance


class DefinitionEntry(_Base):
    text: str
    citation: Citation | None = None
    provenance: FieldProvenance | None = None


class Range(_Base):
    min: float | None = None
    max: float | None = None
    range_note: str | None = None
    provenance: FieldProvenance | None = None


class BoundaryBehavior(_Base):
    value: Any
    behavior: str
    significance: str | None = None


# ---------------------------------------------------------------------------
# Variables
# ---------------------------------------------------------------------------


class VariableType(str, Enum):
    ATOMIC = "atomic"
    COMPOSITE = "composite"
    INTERMEDIATE = "intermediate"


class AliasKind(str, Enum):
    CANONICAL = "canonical"
    ABBREVIATION = "abbreviation"
    ACRONYM = "acronym"
    INFORMAL = "informal"
    HISTORICAL = "historical"
    SYMBOLIC = "symbolic"


class AliasEntry(_Base):
    name: str
    kind: AliasKind
    provenance: FieldProvenance


class IsNotEntry(_Base):
    confused_with: str
    distinction: str
    consequence_if_confused: str | None = None
    related_variable: str | None = None
    provenance: FieldProvenance | None = None


class ConfusableWithEntry(_Base):
    variable_id: str
    shared_names: list[str] = Field(default_factory=list)
    distinction: str
    cross_domain: bool | None = None
    domains: list[str] = Field(default_factory=list)
    provenance: FieldProvenance | None = None


class InheritedConfusion(_Base):
    from_variable: str
    confusion: str
    relevance: str | None = None


class ProducedBy(_Base):
    equation_id: str
    method: str | None = None
    note: str | None = None


class AppearsIn(_Base):
    equation_id: str
    role: str
    param_name: str
    param_key: str | None = None
    local_description: str | None = None
    threshold: Range | None = None


class ModelMembership(_Base):
    model_id: str
    role: str | None = None
    note: str | None = None


class ValueDistribution(_Base):
    family: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    regime_dependent: bool | None = None
    empirical_source: Citation | None = None


class RegimeDependence(_Base):
    regime: str
    behavior: str
    provenance: FieldProvenance | None = None


class TeachingValue(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class CategoryAssignment(_Base):
    category: str
    rationale: str


class VariableNode(_Base):
    node_id: str
    node_type: str = "var"
    canonical_name: str
    aliases: list[AliasEntry] = Field(default_factory=list)
    symbol: str | None = None
    variable_type: VariableType
    source_type: str | None = None
    economic_type: str | None = None
    unit: str | None = None
    domain: list[str] = Field(default_factory=list)
    sub_domain: str | None = None

    definitions: list[DefinitionEntry] = Field(default_factory=list)
    precise_description: ProvenancedText | None = None
    definition_short: ProvenancedText | None = None
    formal_definition: ProvenancedText | None = None
    how_obtained: str | None = None
    conventions: list[str] = Field(default_factory=list)
    data_sources: list[str] = Field(default_factory=list)
    common_errors: list[ProvenancedText] = Field(default_factory=list)

    valid_range: Range | None = None
    edge_range: Range | None = None
    invalid_conditions: list[str] = Field(default_factory=list)
    boundary_behaviors: list[BoundaryBehavior] = Field(default_factory=list)

    is_not: list[IsNotEntry] = Field(default_factory=list)
    confusable_with: list[ConfusableWithEntry] = Field(default_factory=list)
    inherited_confusions: list[InheritedConfusion] = Field(default_factory=list)

    produced_by: list[ProducedBy] = Field(default_factory=list)
    components: list[str] = Field(default_factory=list)
    decomposition_depth: int | None = None
    fully_expanded_atomics: list[str] = Field(default_factory=list)
    cycles: list[str] = Field(default_factory=list)
    dimensional_chain: "DimensionalChain | None" = None

    appears_in: list[AppearsIn] = Field(default_factory=list)
    model_memberships: list[ModelMembership] = Field(default_factory=list)

    value_distribution: ValueDistribution | None = None
    typical_value: ProvenancedValue | None = None
    representative_value: ProvenancedValue | None = None
    observability_latency: str | None = None
    regime_dependence: list[RegimeDependence] = Field(default_factory=list)
    measurement_convention: str | None = None
    teaching_value: TeachingValue | None = None

    presentation_guidance: str | None = None
    stressor_affinity: list[str] = Field(default_factory=list)

    category_assignments: list[CategoryAssignment] = Field(default_factory=list)
    difficulty_tier: int | None = None
    appears_in_count: int | None = None
    consistency_degree: int | None = None
    confusable_count: int | None = None

    provenance: FieldProvenance | None = None


# ---------------------------------------------------------------------------
# Equations
# ---------------------------------------------------------------------------


class InputVariable(_Base):
    variable_id: str
    param_name: str
    param_key: str | None = None
    role: str | None = None
    how_used: str | None = None


class OutputVariable(_Base):
    variable_id: str
    description: str | None = None


class FanOutBranch(_Base):
    condition: str
    condition_evaluable: str | None = None
    outcome_type: str
    reasoning: str | None = None
    next_step: str | None = None


class ReasoningStep(_Base):
    step_id: str
    step_type: str
    description: str
    action: str | None = None
    variable_refs: list[str] = Field(default_factory=list)
    fan_out: list[FanOutBranch] = Field(default_factory=list)


class Implementation(_Base):
    code: str
    dependencies: list[str] = Field(default_factory=list)
    precision: str | None = None
    tested: bool = False


class Implementations(_Base):
    python: Implementation | None = None
    julia: Implementation | None = None
    r: Implementation | None = None
    rust: Implementation | None = None
    wolfram: Implementation | None = None


class TestVector(_Base):
    inputs: dict[str, Any]
    expected_output: Any
    description: str | None = None


class CrossValidation(_Base):
    test_vectors: list[TestVector] = Field(default_factory=list)
    all_implementations_agree: bool | None = None
    max_discrepancy: float | None = None
    symbolic_verified: bool | None = None


class EdgeCase(_Base):
    case_id: str
    condition_natural: str
    condition_evaluable: str | None = None
    behavior: str
    triggered_by: str | None = None
    verification: str | None = None
    visibility: str | None = None
    d_c_weight: float | None = None
    provenance: FieldProvenance | None = None


class Overlay(_Base):
    overlay_id: str
    constraint_text: str
    constraint_type: str | None = None
    binding: str | None = None
    visibility: str | None = None
    verification: str | None = None
    judge_rubric: str | None = None
    d_c_weight: float | None = None
    provenance: FieldProvenance | None = None


class ImplicitConstraint(_Base):
    constraint_id: str
    constraint_type: str | None = None
    constraint: str
    binding: str | None = None
    variables_bound: list[str] = Field(default_factory=list)
    verification: str | None = None
    condition_evaluable: str | None = None
    never_stated: bool | None = None
    activation_condition: str | None = None
    provenance: FieldProvenance | None = None


class BranchCondition(_Base):
    condition_id: str
    condition: str
    condition_evaluable: str | None = None
    step_index: int | None = None
    verification: str | None = None


class CanonicalScenario(_Base):
    scenario_id: str
    narrative: str
    inputs: dict[str, Any]
    reasoning_steps: list[str] = Field(default_factory=list)
    output: Any
    source_citation: Citation | None = None
    difficulty: int | None = None
    capability_tags: list[str] = Field(default_factory=list)
    provenance: FieldProvenance | None = None


class InputGenerationStrategy(_Base):
    description: str
    variable_strategies: dict[str, str] = Field(default_factory=dict)
    provenance: FieldProvenance | None = None


class Composability(_Base):
    equation_id: str
    composition_type: str
    note: str | None = None
    provenance: FieldProvenance | None = None


class FailureMode(_Base):
    mode: str
    condition: str
    consequence: str
    alternative_cluster_or_model: str | None = None
    provenance: FieldProvenance | None = None


class ProvenanceChain(_Base):
    source_lib: str | None = None
    textbook: Citation | None = None
    original_paper: Citation | None = None
    historical_first_appearance: Citation | None = None


class DimensionalStep(_Base):
    expression: str
    dimension: str
    explanation: str


class DimensionalChain(_Base):
    steps: list[DimensionalStep]
    output_dimension: str
    balanced: bool
    notes: str | None = None


class DimensionalChainStatus(str, Enum):
    CONFIRMED_FROM_TEXT = "confirmed_from_text"
    INFERRED_OK = "inferred_ok"
    INCONSISTENT = "inconsistent"
    NOT_COMPUTED = "not_computed"


class AlgorithmScores(_Base):
    pagerank: float | None = None
    katz: float | None = None
    betweenness_undirected: float | None = None
    eigenvector: float | None = None
    harmonic: float | None = None
    k_core: int | None = None
    burt_brokerage: float | None = None
    in_degree: int | None = None
    out_degree: int | None = None


class EquationNode(_Base):
    node_id: str
    node_type: str = "eq"
    func_name: str
    human_name: str | None = None
    domain: list[str] = Field(default_factory=list)
    sub_domain: str | None = None
    model_memberships: list[ModelMembership] = Field(default_factory=list)

    definitions: list[DefinitionEntry] = Field(default_factory=list)
    description: ProvenancedText | None = None
    formal_definition: ProvenancedText | None = None
    function_context: ProvenancedText | None = None
    use_case: ProvenancedText | None = None
    common_errors: list[ProvenancedText] = Field(default_factory=list)
    exception_cases: list[ProvenancedText] = Field(default_factory=list)
    review_status: str | None = None

    formula: str | None = None
    return_description: str | None = None
    input_variables: list[InputVariable] = Field(default_factory=list)
    output_variable: OutputVariable | None = None
    feeds_in_from: list[str] = Field(default_factory=list)
    feeds_out_to: list[str] = Field(default_factory=list)

    reasoning_trace: list[ReasoningStep] = Field(default_factory=list)
    implementations: Implementations | None = None
    cross_validation: CrossValidation | None = None

    edge_cases: list[EdgeCase] = Field(default_factory=list)
    overlays: list[Overlay] = Field(default_factory=list)
    implicit_constraints: list[ImplicitConstraint] = Field(default_factory=list)
    branch_conditions: list[BranchCondition] = Field(default_factory=list)

    canonical_scenarios: list[CanonicalScenario] = Field(default_factory=list)
    input_generation_strategy: InputGenerationStrategy | None = None
    composability_with: list[Composability] = Field(default_factory=list)
    failure_modes: list[FailureMode] = Field(default_factory=list)
    pedagogical_prerequisites: list[str] = Field(default_factory=list)
    provenance_chain: ProvenanceChain | None = None
    dual_formulation: str | None = None
    dimensional_chain: DimensionalChain | None = None
    dimensional_chain_status: DimensionalChainStatus | None = None
    teaching_value: TeachingValue | None = None

    orbit: int | None = None
    d_c_score: float | None = None
    scc_id: int | None = None
    is_cyclic: bool | None = None
    in_degree: int | None = None
    out_degree: int | None = None
    difficulty_tier: int | None = None
    algorithm_scores: AlgorithmScores | None = None
    category_assignments: list[CategoryAssignment] = Field(default_factory=list)

    scenario_archetypes: list[str] = Field(default_factory=list)
    stressor_targets: list[str] = Field(default_factory=list)

    source_file: str | None = None
    start_line: int | None = None
    extraction_method: str | None = None
    enrichment_passes: list[str] = Field(default_factory=list)
    last_validated: str | None = None
    provenance: FieldProvenance | None = None


# ---------------------------------------------------------------------------
# Models, clusters, domains
# ---------------------------------------------------------------------------


class AssumptionRef(_Base):
    statement: str
    citation: Citation | None = None


class ClusterMember(_Base):
    model_id: str
    distinguishing_characteristic: str
    provenance: FieldProvenance | None = None


class EvolutionEntry(_Base):
    step_index: int
    model_id: str
    problem_solved: str
    year: int | None = None
    source: Citation | None = None


class ClusterFailureMode(_Base):
    condition: str
    consequence: str
    alternative_cluster_id: str | None = None
    source: Citation | None = None


class CalibrationRequirement(_Base):
    requirement: str
    data_needed: list[str]
    provenance: FieldProvenance | None = None


class KnownFailure(_Base):
    episode: str
    date: str | None = None
    failure_description: str
    source: Citation | None = None
    lesson: str | None = None


class ProductionUsage(_Base):
    regime_or_instrument: str
    status: str
    notes: str | None = None


class DataFootprint(_Base):
    description: str
    required_data_series: list[str]
    typical_lookback: str | None = None


class ViolationConsequence(_Base):
    statement: str
    source: Citation | None = None
    severity: str


class EmpiricalEvidence(_Base):
    status: str
    source: Citation | None = None
    finding: str | None = None


class ModelAssumption(_Base):
    assumption_id: str
    statement: str
    formal: str | None = None
    source: Citation | None = None
    category: str | None = None
    binding: str | None = None
    binary_test: dict[str, str] | None = None
    test_vectors: list[TestVector] = Field(default_factory=list)
    violation_consequence: ViolationConsequence | None = None
    alternative_models_on_violation: list[str] = Field(default_factory=list)
    empirical_evidence: EmpiricalEvidence | None = None


class ConsistencyCheck(_Base):
    check_id: str
    name: str
    statement: str
    source: Citation | None = None
    implementations: dict[str, str] | None = None
    test_vectors: list[TestVector] = Field(default_factory=list)


class FormalBlock(_Base):
    statement: str
    latex: str | None = None
    source: Citation | None = None
    equation_ref: str | None = None


class FormalSpecification(_Base):
    dynamics: FormalBlock | None = None
    pricing_formulas: list[FormalBlock] | None = None
    key_relations: list[FormalBlock] | None = None


class VariableSharedEntry(_Base):
    variable_id: str
    role_in_model: str | None = None
    also_in: list[str] = Field(default_factory=list)


class RelatedModel(_Base):
    model_id: str
    relationship: str
    assumptions_relaxed: list[str] = Field(default_factory=list)
    shared_variables: list[str] = Field(default_factory=list)
    note_source: Citation | None = None


class PedagogicalLevel(_Base):
    level: int
    topic: str
    equations: list[str] = Field(default_factory=list)
    source: Citation | None = None


class ModelNode(_Base):
    node_id: str
    node_type: str = "mod"
    name: str
    short_name: str | None = None
    aliases: list[str] = Field(default_factory=list)
    domain: list[str] = Field(default_factory=list)
    sub_domain: str | None = None
    model_class: str | None = None
    model_scope: str | None = None
    definitions: list[DefinitionEntry] = Field(default_factory=list)
    formal_specification: FormalSpecification | None = None
    seminal_references: list[Citation] = Field(default_factory=list)
    assumptions: list[ModelAssumption] = Field(default_factory=list)
    consistency_checks: list[ConsistencyCheck] = Field(default_factory=list)
    equations: list[str] = Field(default_factory=list)
    variables_owned: list[str] = Field(default_factory=list)
    variables_shared: list[VariableSharedEntry] = Field(default_factory=list)
    related_models: list[RelatedModel] = Field(default_factory=list)
    pedagogical_sequence: list[PedagogicalLevel] = Field(default_factory=list)
    scenario_archetypes: list[str] = Field(default_factory=list)
    assumption_violation_scenarios: list[str] = Field(default_factory=list)
    calibration_requirements: list[CalibrationRequirement] = Field(default_factory=list)
    known_failures: list[KnownFailure] = Field(default_factory=list)
    production_usage_status: list[ProductionUsage] = Field(default_factory=list)
    minimum_data_footprint: DataFootprint | None = None
    member_of_clusters: list[str] = Field(default_factory=list)
    provenance: FieldProvenance | None = None


class ModelClusterNode(_Base):
    node_id: str
    node_type: str = "modcluster"
    name: str
    aliases: list[str] = Field(default_factory=list)
    defining_assumptions: list[AssumptionRef] = Field(default_factory=list)
    mathematical_core: ProvenancedText | None = None
    members: list[ClusterMember] = Field(default_factory=list)
    evolution_chronology: list[EvolutionEntry] = Field(default_factory=list)
    common_calibration: ProvenancedText | None = None
    cluster_level_test_cases: list[CanonicalScenario] = Field(default_factory=list)
    cluster_failure_modes: list[ClusterFailureMode] = Field(default_factory=list)
    production_usage_status: str | None = None
    domain: list[str] = Field(default_factory=list)
    provenance: FieldProvenance | None = None


class SubDomainEntry(_Base):
    name: str
    definition: str | None = None
    source: Citation | None = None


class DomainOverlap(_Base):
    domain_id: str
    shared_variables_count: int
    shared_equations_count: int
    nature: str | None = None


class DomainNode(_Base):
    node_id: str
    node_type: str = "dom"
    name: str
    aliases: list[str] = Field(default_factory=list)
    definition: ProvenancedText | None = None
    scope: str | None = None
    parent_domain: str | None = None
    child_domains: list[str] = Field(default_factory=list)
    sub_domains: list[SubDomainEntry] = Field(default_factory=list)
    equations: list[str] = Field(default_factory=list)
    variables: list[str] = Field(default_factory=list)
    models: list[str] = Field(default_factory=list)
    conventions: list[str] = Field(default_factory=list)
    document_schemas: list[str] = Field(default_factory=list)
    regulatory_rules: list[str] = Field(default_factory=list)
    overlaps_with: list[DomainOverlap] = Field(default_factory=list)
    equation_count: int | None = None
    variable_count: int | None = None
    model_count: int | None = None
    provenance: FieldProvenance | None = None


class DomainBridge(_Base):
    bridge_id: str
    domain_a: str
    domain_b: str
    bridge_topic: str
    required_equations: list[str] = Field(default_factory=list)
    required_concepts: list[str] = Field(default_factory=list)
    typical_problems: list[ProvenancedText] = Field(default_factory=list)
    difficulty_level: int | None = None
    provenance: FieldProvenance | None = None


# ---------------------------------------------------------------------------
# Supporting nodes
# ---------------------------------------------------------------------------


class ConventionNode(_Base):
    node_id: str
    node_type: str = "conv"
    name: str
    aliases: list[str] = Field(default_factory=list)
    definition: ProvenancedText | None = None
    provenance: FieldProvenance | None = None


class DocumentSchemaNode(_Base):
    node_id: str
    node_type: str = "docschema"
    name: str
    definition: ProvenancedText | None = None
    provenance: FieldProvenance | None = None


class RegulatoryRuleNode(_Base):
    node_id: str
    node_type: str = "reg"
    rule_name: str
    rule_identifier: str | None = None
    description: ProvenancedText | None = None
    provenance: FieldProvenance | None = None


class RegulatoryBodyNode(_Base):
    node_id: str
    node_type: str = "regbody"
    name: str
    description: ProvenancedText | None = None
    provenance: FieldProvenance | None = None


class JurisdictionNode(_Base):
    node_id: str
    node_type: str = "jur"
    name: str
    description: ProvenancedText | None = None
    provenance: FieldProvenance | None = None


# ---------------------------------------------------------------------------
# Edges, layouts, analytics
# ---------------------------------------------------------------------------


EDGE_TYPES = {
    "INPUT_TO",
    "OUTPUT_OF",
    "FEEDS_INTO",
    "CONSISTENCY",
    "CONFLICTS",
    "TEMPORAL_BEFORE",
    "DEPENDENCY",
    "DECOMPOSES_INTO",
    "CONFUSABLE_WITH",
    "CONTAINS_EQUATION",
    "CONTAINS_VARIABLE",
    "GENERALIZES",
    "EXTENDS",
    "SPECIAL_CASE_OF",
    "COMPETES_WITH",
    "BELONGS_TO_DOMAIN",
    "DOMAIN_OVERLAPS",
    "APPLIES_CONVENTION",
    "CONVENTION_CONFLICTS",
    "SCHEMA_CONTAINS",
    "SCHEMA_USES_CONVENTION",
    "GOVERNS",
    "REGULATES_VARIABLE",
    "ISSUES",
    "ENFORCES",
    "APPLIES_IN",
    "OPERATES_IN",
    "DERIVED_FROM",
    "CONFLICTS_WITH",
    "SUPERSEDES",
    "SUPPLEMENTS",
    "COMPLEMENTS",
    "MEMBER_OF_CLUSTER",
    "CLUSTER_EVOLUTION",
    "CLUSTER_COMPETES_WITH",
    "CLUSTER_PREREQUISITE",
    "DOMAIN_BRIDGE",
}


class Edge(_Base):
    edge_id: str
    edge_type: str
    from_: str = Field(alias="from")
    to: str
    metadata: dict[str, Any] | None = None


class NodeCoord(_Base):
    node_id: str
    x: float
    y: float


class Layouts(_Base):
    force_atlas2: list[NodeCoord] = Field(default_factory=list)
    sugiyama: list[NodeCoord] = Field(default_factory=list)
    tree: list[NodeCoord] = Field(default_factory=list)


class Analytics(_Base):
    pagerank: dict[str, float] = Field(default_factory=dict)
    katz: dict[str, float] = Field(default_factory=dict)
    betweenness: dict[str, float] = Field(default_factory=dict)
    eigenvector: dict[str, float] = Field(default_factory=dict)
    harmonic: dict[str, float] = Field(default_factory=dict)
    k_core: dict[str, int] = Field(default_factory=dict)
    burt_brokerage: dict[str, float] = Field(default_factory=dict)
    scc_id: dict[str, int] = Field(default_factory=dict)
    in_degree: dict[str, int] = Field(default_factory=dict)
    out_degree: dict[str, int] = Field(default_factory=dict)


class LogFileRef(_Base):
    filename: str
    pass_: int = Field(alias="pass")
    start_timestamp: str
    entry_count: int
    size_bytes: int


class SnapshotStats(_Base):
    variable_count: int = 0
    equation_count: int = 0
    model_count: int = 0
    model_cluster_count: int = 0
    domain_count: int = 0
    edge_count: int = 0
    atomic_variables: int = 0
    composite_variables: int = 0
    max_decomposition_depth: int = 0
    variables_with_verified_definitions: int = 0
    equations_with_verified_definitions: int = 0
    equations_with_canonical_scenarios: int = 0
    inconsistent_field_count: int = 0
    difficulty_distribution: dict[str, int] = Field(default_factory=dict)


class Snapshot(_Base):
    schema_version: int = CURRENT_SCHEMA_VERSION
    generated_at: str
    source_file: str
    source_sha256: str
    stats: SnapshotStats
    variables: list[VariableNode] = Field(default_factory=list)
    equations: list[EquationNode] = Field(default_factory=list)
    models: list[ModelNode] = Field(default_factory=list)
    model_clusters: list[ModelClusterNode] = Field(default_factory=list)
    domains: list[DomainNode] = Field(default_factory=list)
    domain_bridges: list[DomainBridge] = Field(default_factory=list)
    conventions: list[ConventionNode] = Field(default_factory=list)
    document_schemas: list[DocumentSchemaNode] = Field(default_factory=list)
    regulatory_rules: list[RegulatoryRuleNode] = Field(default_factory=list)
    regulatory_bodies: list[RegulatoryBodyNode] = Field(default_factory=list)
    jurisdictions: list[JurisdictionNode] = Field(default_factory=list)
    edges: list[Edge] = Field(default_factory=list)
    layouts: Layouts = Field(default_factory=Layouts)
    analytics: Analytics = Field(default_factory=Analytics)
    enrichment_log_index: list[LogFileRef] = Field(default_factory=list)


# Resolve forward refs
VariableNode.model_rebuild()


__all__ = [
    "CURRENT_SCHEMA_VERSION",
    "EDGE_TYPES",
    "AliasEntry",
    "AliasKind",
    "AlgorithmScores",
    "Analytics",
    "AppearsIn",
    "AssumptionRef",
    "BoundaryBehavior",
    "BranchCondition",
    "CalibrationRequirement",
    "CanonicalScenario",
    "CategoryAssignment",
    "Citation",
    "ClusterFailureMode",
    "ClusterMember",
    "Composability",
    "ConfusableWithEntry",
    "ConsistencyCheck",
    "ConventionNode",
    "CrossValidation",
    "DataFootprint",
    "DefinitionEntry",
    "DimensionalChain",
    "DimensionalChainStatus",
    "DimensionalStep",
    "DocumentSchemaNode",
    "DomainBridge",
    "DomainNode",
    "DomainOverlap",
    "Edge",
    "EdgeCase",
    "EmpiricalEvidence",
    "EquationNode",
    "EvolutionEntry",
    "FailureMode",
    "FanOutBranch",
    "FieldProvenance",
    "FormalBlock",
    "FormalSpecification",
    "Generator",
    "Implementation",
    "Implementations",
    "ImplicitConstraint",
    "InheritedConfusion",
    "InputGenerationStrategy",
    "InputVariable",
    "IsNotEntry",
    "JurisdictionNode",
    "KnownFailure",
    "Layouts",
    "LogFileRef",
    "ModelAssumption",
    "ModelClusterNode",
    "ModelMembership",
    "ModelNode",
    "NodeCoord",
    "OutputVariable",
    "Overlay",
    "PedagogicalLevel",
    "ProducedBy",
    "ProductionUsage",
    "ProvenanceChain",
    "ProvenanceStatus",
    "ProvenancedText",
    "ProvenancedValue",
    "Range",
    "ReasoningStep",
    "RegimeDependence",
    "RegulatoryBodyNode",
    "RegulatoryRuleNode",
    "RelatedModel",
    "RetrievalStatus",
    "Snapshot",
    "SnapshotStats",
    "SubDomainEntry",
    "TeachingValue",
    "TestVector",
    "ValueDistribution",
    "VariableNode",
    "VariableSharedEntry",
    "VariableType",
    "ViolationConsequence",
]
