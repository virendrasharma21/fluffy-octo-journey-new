//! DKG snapshot msgpack schema — single source of truth for the wire format.
//!
//! This module is shared by `dkg_snapshot.rs` (Rust writer) and mirrored by
//! hand in [`graph-viewer/src/dkg/snapshot.ts`] and
//! [`python/tracer_kb/pipeline/snapshot_schema.py`]. Any change here MUST be
//! reflected in both mirrors and the fixture at [`tests/fixtures/dkg_tiny.json`].
//!
//! Serialization uses rmp-serde (MessagePack). Unknown fields are silently
//! skipped by deserializers, so additive schema changes within a major
//! version do not require a migration.
//!
//! Schema version: 1

#![allow(dead_code)]

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

pub const CURRENT_SCHEMA_VERSION: u32 = 1;

// ---------------------------------------------------------------------------
// Top-level snapshot
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Snapshot {
    pub schema_version: u32,
    pub generated_at: String,
    pub source_file: String,
    pub source_sha256: String,
    pub stats: SnapshotStats,
    pub variables: Vec<VariableNode>,
    pub equations: Vec<EquationNode>,
    #[serde(default)]
    pub models: Vec<ModelNode>,
    #[serde(default)]
    pub model_clusters: Vec<ModelClusterNode>,
    #[serde(default)]
    pub domains: Vec<DomainNode>,
    #[serde(default)]
    pub domain_bridges: Vec<DomainBridge>,
    #[serde(default)]
    pub conventions: Vec<ConventionNode>,
    #[serde(default)]
    pub document_schemas: Vec<DocumentSchemaNode>,
    #[serde(default)]
    pub regulatory_rules: Vec<RegulatoryRuleNode>,
    #[serde(default)]
    pub regulatory_bodies: Vec<RegulatoryBodyNode>,
    #[serde(default)]
    pub jurisdictions: Vec<JurisdictionNode>,
    pub edges: Vec<Edge>,
    pub layouts: Layouts,
    pub analytics: Analytics,
    #[serde(default)]
    pub enrichment_log_index: Vec<LogFileRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SnapshotStats {
    pub variable_count: u32,
    pub equation_count: u32,
    pub model_count: u32,
    pub model_cluster_count: u32,
    pub domain_count: u32,
    pub edge_count: u32,
    pub atomic_variables: u32,
    pub composite_variables: u32,
    pub max_decomposition_depth: u32,
    pub variables_with_verified_definitions: u32,
    pub equations_with_verified_definitions: u32,
    pub equations_with_canonical_scenarios: u32,
    pub inconsistent_field_count: u32,
    // String keys (not u32) so the map round-trips through Python msgpack,
    // which rejects integer map keys by default.
    pub difficulty_distribution: BTreeMap<String, u32>,
}

// ---------------------------------------------------------------------------
// Provenance
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FieldProvenance {
    pub status: ProvenanceStatus,
    pub source: Option<String>,
    pub citation: Option<Citation>,
    pub generated_at: String,
    pub generator: Generator,
    pub model_version: Option<String>,
    pub prompt_hash: Option<String>,
    #[serde(default)]
    pub rag_chunk_ids: Vec<String>,
    #[serde(default)]
    pub warnings: Vec<String>,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum ProvenanceStatus {
    Verified,
    RagGrounded,
    LlmInferred,
    Inconsistent,
    Unpopulated,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Generator {
    RagV1,
    LlmV1,
    Manual,
    LegacyImport,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Citation {
    pub author: String,
    pub title: String,
    pub year: Option<u32>,
    pub publisher_or_journal: Option<String>,
    pub page: Option<String>,
    pub section: Option<String>,
    pub passage_id: Option<String>,
    pub isbn_or_doi: Option<String>,
    pub retrieval_status: RetrievalStatus,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum RetrievalStatus {
    Verified,
    Ungrounded,
}

// ---------------------------------------------------------------------------
// Variable node
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VariableNode {
    pub node_id: String,
    pub node_type: String, // "var"
    pub canonical_name: String,
    #[serde(default)]
    pub aliases: Vec<AliasEntry>,
    pub symbol: Option<String>,
    pub variable_type: VariableType,
    pub source_type: Option<String>,
    pub economic_type: Option<String>,
    pub unit: Option<String>,
    #[serde(default)]
    pub domain: Vec<String>,
    pub sub_domain: Option<String>,

    // Enrichment — narrative
    #[serde(default)]
    pub definitions: Vec<DefinitionEntry>,
    pub precise_description: Option<ProvenancedText>,
    pub definition_short: Option<ProvenancedText>,
    pub formal_definition: Option<ProvenancedText>,
    pub how_obtained: Option<String>,
    #[serde(default)]
    pub conventions: Vec<String>,
    #[serde(default)]
    pub data_sources: Vec<String>,
    #[serde(default)]
    pub common_errors: Vec<ProvenancedText>,

    // Ranges
    pub valid_range: Option<Range>,
    pub edge_range: Option<Range>,
    #[serde(default)]
    pub invalid_conditions: Vec<String>,
    #[serde(default)]
    pub boundary_behaviors: Vec<BoundaryBehavior>,

    // Confusion surface
    #[serde(default)]
    pub is_not: Vec<IsNotEntry>,
    #[serde(default)]
    pub confusable_with: Vec<ConfusableWithEntry>,
    #[serde(default)]
    pub inherited_confusions: Vec<InheritedConfusion>,

    // Decomposition
    #[serde(default)]
    pub produced_by: Vec<ProducedBy>,
    #[serde(default)]
    pub components: Vec<String>,
    pub decomposition_depth: Option<u32>,
    #[serde(default)]
    pub fully_expanded_atomics: Vec<String>,
    #[serde(default)]
    pub cycles: Vec<String>,
    pub dimensional_chain: Option<DimensionalChain>,

    // Appearances
    #[serde(default)]
    pub appears_in: Vec<AppearsIn>,
    #[serde(default)]
    pub model_memberships: Vec<ModelMembership>,

    // God-tier additions
    pub value_distribution: Option<ValueDistribution>,
    pub typical_value: Option<ProvenancedValue>,
    pub representative_value: Option<ProvenancedValue>,
    pub observability_latency: Option<String>,
    #[serde(default)]
    pub regime_dependence: Vec<RegimeDependence>,
    pub measurement_convention: Option<String>,
    pub teaching_value: Option<TeachingValue>,

    pub presentation_guidance: Option<String>,
    #[serde(default)]
    pub stressor_affinity: Vec<String>,

    #[serde(default)]
    pub category_assignments: Vec<CategoryAssignment>,
    pub difficulty_tier: Option<u32>,
    pub appears_in_count: Option<u32>,
    pub consistency_degree: Option<u32>,
    pub confusable_count: Option<u32>,

    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum VariableType {
    Atomic,
    Composite,
    Intermediate,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AliasEntry {
    pub name: String,
    pub kind: AliasKind,
    pub provenance: FieldProvenance,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum AliasKind {
    Canonical,
    Abbreviation,
    Acronym,
    Informal,
    Historical,
    Symbolic,
}

// ---------------------------------------------------------------------------
// Equation node
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EquationNode {
    pub node_id: String,
    pub node_type: String, // "eq"
    pub func_name: String,
    pub human_name: Option<String>,
    #[serde(default)]
    pub domain: Vec<String>,
    pub sub_domain: Option<String>,
    #[serde(default)]
    pub model_memberships: Vec<ModelMembership>,

    // Enrichment — narrative
    #[serde(default)]
    pub definitions: Vec<DefinitionEntry>,
    pub description: Option<ProvenancedText>,
    pub formal_definition: Option<ProvenancedText>,
    pub function_context: Option<ProvenancedText>,
    pub use_case: Option<ProvenancedText>,
    #[serde(default)]
    pub common_errors: Vec<ProvenancedText>,
    #[serde(default)]
    pub exception_cases: Vec<ProvenancedText>,
    pub review_status: Option<String>,

    // Formula and variables
    pub formula: Option<String>,
    pub return_description: Option<String>,
    #[serde(default)]
    pub input_variables: Vec<InputVariable>,
    pub output_variable: Option<OutputVariable>,
    #[serde(default)]
    pub feeds_in_from: Vec<String>,
    #[serde(default)]
    pub feeds_out_to: Vec<String>,

    // Reasoning trace
    #[serde(default)]
    pub reasoning_trace: Vec<ReasoningStep>,

    // Implementations
    pub implementations: Option<Implementations>,
    pub cross_validation: Option<CrossValidation>,

    // Structured constraints
    #[serde(default)]
    pub edge_cases: Vec<EdgeCase>,
    #[serde(default)]
    pub overlays: Vec<Overlay>,
    #[serde(default)]
    pub implicit_constraints: Vec<ImplicitConstraint>,
    #[serde(default)]
    pub branch_conditions: Vec<BranchCondition>,

    // God-tier additions
    #[serde(default)]
    pub canonical_scenarios: Vec<CanonicalScenario>,
    pub input_generation_strategy: Option<InputGenerationStrategy>,
    #[serde(default)]
    pub composability_with: Vec<Composability>,
    #[serde(default)]
    pub failure_modes: Vec<FailureMode>,
    #[serde(default)]
    pub pedagogical_prerequisites: Vec<String>,
    pub provenance_chain: Option<ProvenanceChain>,
    pub dual_formulation: Option<String>,
    pub dimensional_chain: Option<DimensionalChain>,
    pub dimensional_chain_status: Option<DimensionalChainStatus>,
    pub teaching_value: Option<TeachingValue>,

    // Analytics
    pub orbit: Option<u32>,
    pub d_c_score: Option<f32>,
    pub scc_id: Option<u32>,
    pub is_cyclic: Option<bool>,
    pub in_degree: Option<u32>,
    pub out_degree: Option<u32>,
    pub difficulty_tier: Option<u32>,
    pub algorithm_scores: Option<AlgorithmScores>,
    #[serde(default)]
    pub category_assignments: Vec<CategoryAssignment>,

    // Generation context
    #[serde(default)]
    pub scenario_archetypes: Vec<String>,
    #[serde(default)]
    pub stressor_targets: Vec<String>,

    // Source lineage
    pub source_file: Option<String>,
    pub start_line: Option<u32>,
    pub extraction_method: Option<String>,
    #[serde(default)]
    pub enrichment_passes: Vec<String>,
    pub last_validated: Option<String>,
    pub provenance: Option<FieldProvenance>,
}

// ---------------------------------------------------------------------------
// Model and cluster nodes
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModelNode {
    pub node_id: String,
    pub node_type: String, // "mod"
    pub name: String,
    pub short_name: Option<String>,
    #[serde(default)]
    pub aliases: Vec<String>,
    #[serde(default)]
    pub domain: Vec<String>,
    pub sub_domain: Option<String>,
    pub model_class: Option<String>,
    pub model_scope: Option<String>,
    #[serde(default)]
    pub definitions: Vec<DefinitionEntry>,
    pub formal_specification: Option<FormalSpecification>,
    #[serde(default)]
    pub seminal_references: Vec<Citation>,
    #[serde(default)]
    pub assumptions: Vec<ModelAssumption>,
    #[serde(default)]
    pub consistency_checks: Vec<ConsistencyCheck>,
    #[serde(default)]
    pub equations: Vec<String>,
    #[serde(default)]
    pub variables_owned: Vec<String>,
    #[serde(default)]
    pub variables_shared: Vec<VariableSharedEntry>,
    #[serde(default)]
    pub related_models: Vec<RelatedModel>,
    #[serde(default)]
    pub pedagogical_sequence: Vec<PedagogicalLevel>,
    #[serde(default)]
    pub scenario_archetypes: Vec<String>,
    #[serde(default)]
    pub assumption_violation_scenarios: Vec<String>,

    // God-tier additions
    #[serde(default)]
    pub calibration_requirements: Vec<CalibrationRequirement>,
    #[serde(default)]
    pub known_failures: Vec<KnownFailure>,
    #[serde(default)]
    pub production_usage_status: Vec<ProductionUsage>,
    pub minimum_data_footprint: Option<DataFootprint>,
    #[serde(default)]
    pub member_of_clusters: Vec<String>,

    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModelClusterNode {
    pub node_id: String,
    pub node_type: String, // "modcluster"
    pub name: String,
    #[serde(default)]
    pub aliases: Vec<String>,
    #[serde(default)]
    pub defining_assumptions: Vec<AssumptionRef>,
    pub mathematical_core: Option<ProvenancedText>,
    #[serde(default)]
    pub members: Vec<ClusterMember>,
    #[serde(default)]
    pub evolution_chronology: Vec<EvolutionEntry>,
    pub common_calibration: Option<ProvenancedText>,
    #[serde(default)]
    pub cluster_level_test_cases: Vec<CanonicalScenario>,
    #[serde(default)]
    pub cluster_failure_modes: Vec<ClusterFailureMode>,
    pub production_usage_status: Option<String>,
    #[serde(default)]
    pub domain: Vec<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DomainNode {
    pub node_id: String,
    pub node_type: String, // "dom"
    pub name: String,
    #[serde(default)]
    pub aliases: Vec<String>,
    pub definition: Option<ProvenancedText>,
    pub scope: Option<String>,
    pub parent_domain: Option<String>,
    #[serde(default)]
    pub child_domains: Vec<String>,
    #[serde(default)]
    pub sub_domains: Vec<SubDomainEntry>,
    #[serde(default)]
    pub equations: Vec<String>,
    #[serde(default)]
    pub variables: Vec<String>,
    #[serde(default)]
    pub models: Vec<String>,
    #[serde(default)]
    pub conventions: Vec<String>,
    #[serde(default)]
    pub document_schemas: Vec<String>,
    #[serde(default)]
    pub regulatory_rules: Vec<String>,
    #[serde(default)]
    pub overlaps_with: Vec<DomainOverlap>,
    pub equation_count: Option<u32>,
    pub variable_count: Option<u32>,
    pub model_count: Option<u32>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DomainBridge {
    pub bridge_id: String,
    pub domain_a: String,
    pub domain_b: String,
    pub bridge_topic: String,
    #[serde(default)]
    pub required_equations: Vec<String>,
    #[serde(default)]
    pub required_concepts: Vec<String>,
    #[serde(default)]
    pub typical_problems: Vec<ProvenancedText>,
    pub difficulty_level: Option<u32>,
    pub provenance: Option<FieldProvenance>,
}

// ---------------------------------------------------------------------------
// Supporting node types (minimal stubs; fill out as enrichment reaches them)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConventionNode {
    pub node_id: String,
    pub node_type: String, // "conv"
    pub name: String,
    #[serde(default)]
    pub aliases: Vec<String>,
    pub definition: Option<ProvenancedText>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DocumentSchemaNode {
    pub node_id: String,
    pub node_type: String, // "docschema"
    pub name: String,
    pub definition: Option<ProvenancedText>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RegulatoryRuleNode {
    pub node_id: String,
    pub node_type: String, // "reg"
    pub rule_name: String,
    pub rule_identifier: Option<String>,
    pub description: Option<ProvenancedText>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RegulatoryBodyNode {
    pub node_id: String,
    pub node_type: String, // "regbody"
    pub name: String,
    pub description: Option<ProvenancedText>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct JurisdictionNode {
    pub node_id: String,
    pub node_type: String, // "jur"
    pub name: String,
    pub description: Option<ProvenancedText>,
    pub provenance: Option<FieldProvenance>,
}

// ---------------------------------------------------------------------------
// Edges
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Edge {
    pub edge_id: String,
    pub edge_type: EdgeType,
    pub from: String,
    pub to: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub metadata: Option<BTreeMap<String, serde_json::Value>>,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum EdgeType {
    InputTo,
    OutputOf,
    FeedsInto,
    Consistency,
    Conflicts,
    TemporalBefore,
    Dependency,
    DecomposesInto,
    ConfusableWith,
    ContainsEquation,
    ContainsVariable,
    Generalizes,
    Extends,
    SpecialCaseOf,
    CompetesWith,
    BelongsToDomain,
    DomainOverlaps,
    AppliesConvention,
    ConventionConflicts,
    SchemaContains,
    SchemaUsesConvention,
    Governs,
    RegulatesVariable,
    Issues,
    Enforces,
    AppliesIn,
    OperatesIn,
    DerivedFrom,
    ConflictsWith,
    Supersedes,
    Supplements,
    Complements,
    MemberOfCluster,
    ClusterEvolution,
    ClusterCompetesWith,
    ClusterPrerequisite,
    DomainBridge,
}

// ---------------------------------------------------------------------------
// Layouts and analytics
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Layouts {
    pub force_atlas2: Vec<NodeCoord>,
    pub sugiyama: Vec<NodeCoord>,
    pub tree: Vec<NodeCoord>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NodeCoord {
    pub node_id: String,
    pub x: f32,
    pub y: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Analytics {
    pub pagerank: BTreeMap<String, f32>,
    pub katz: BTreeMap<String, f32>,
    pub betweenness: BTreeMap<String, f32>,
    pub eigenvector: BTreeMap<String, f32>,
    pub harmonic: BTreeMap<String, f32>,
    pub k_core: BTreeMap<String, u32>,
    pub burt_brokerage: BTreeMap<String, f32>,
    pub scc_id: BTreeMap<String, u32>,
    pub in_degree: BTreeMap<String, u32>,
    pub out_degree: BTreeMap<String, u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AlgorithmScores {
    pub pagerank: Option<f32>,
    pub katz: Option<f32>,
    pub betweenness_undirected: Option<f32>,
    pub eigenvector: Option<f32>,
    pub harmonic: Option<f32>,
    pub k_core: Option<u32>,
    pub burt_brokerage: Option<f32>,
    pub in_degree: Option<u32>,
    pub out_degree: Option<u32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LogFileRef {
    pub filename: String,
    pub pass: u32,
    pub start_timestamp: String,
    pub entry_count: u32,
    pub size_bytes: u64,
}

// ---------------------------------------------------------------------------
// Nested/supporting structures
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProvenancedText {
    pub text: String,
    pub provenance: FieldProvenance,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProvenancedValue {
    pub value: serde_json::Value,
    pub provenance: FieldProvenance,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DefinitionEntry {
    pub text: String,
    pub citation: Option<Citation>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Range {
    pub min: Option<f64>,
    pub max: Option<f64>,
    pub range_note: Option<String>,
    #[serde(default)]
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BoundaryBehavior {
    pub value: serde_json::Value,
    pub behavior: String,
    pub significance: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct IsNotEntry {
    pub confused_with: String,
    pub distinction: String,
    pub consequence_if_confused: Option<String>,
    pub related_variable: Option<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConfusableWithEntry {
    pub variable_id: String,
    #[serde(default)]
    pub shared_names: Vec<String>,
    pub distinction: String,
    pub cross_domain: Option<bool>,
    #[serde(default)]
    pub domains: Vec<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InheritedConfusion {
    pub from_variable: String,
    pub confusion: String,
    pub relevance: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProducedBy {
    pub equation_id: String,
    pub method: Option<String>,
    pub note: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AppearsIn {
    pub equation_id: String,
    pub role: String,
    pub param_name: String,
    pub param_key: Option<String>,
    pub local_description: Option<String>,
    pub threshold: Option<Range>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModelMembership {
    pub model_id: String,
    pub role: Option<String>,
    pub note: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InputVariable {
    pub variable_id: String,
    pub param_name: String,
    pub param_key: Option<String>,
    pub role: Option<String>,
    pub how_used: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OutputVariable {
    pub variable_id: String,
    pub description: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ReasoningStep {
    pub step_id: String,
    pub step_type: String,
    pub description: String,
    pub action: Option<String>,
    #[serde(default)]
    pub variable_refs: Vec<String>,
    #[serde(default)]
    pub fan_out: Vec<FanOutBranch>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FanOutBranch {
    pub condition: String,
    pub condition_evaluable: Option<String>,
    pub outcome_type: String,
    pub reasoning: Option<String>,
    pub next_step: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Implementations {
    pub python: Option<Implementation>,
    pub julia: Option<Implementation>,
    pub r: Option<Implementation>,
    pub rust: Option<Implementation>,
    pub wolfram: Option<Implementation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Implementation {
    pub code: String,
    #[serde(default)]
    pub dependencies: Vec<String>,
    pub precision: Option<String>,
    pub tested: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CrossValidation {
    #[serde(default)]
    pub test_vectors: Vec<TestVector>,
    pub all_implementations_agree: Option<bool>,
    pub max_discrepancy: Option<f64>,
    pub symbolic_verified: Option<bool>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TestVector {
    pub inputs: BTreeMap<String, serde_json::Value>,
    pub expected_output: serde_json::Value,
    pub description: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EdgeCase {
    pub case_id: String,
    pub condition_natural: String,
    pub condition_evaluable: Option<String>,
    pub behavior: String,
    pub triggered_by: Option<String>,
    pub verification: Option<String>,
    pub visibility: Option<String>,
    pub d_c_weight: Option<f32>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Overlay {
    pub overlay_id: String,
    pub constraint_text: String,
    pub constraint_type: Option<String>,
    pub binding: Option<String>,
    pub visibility: Option<String>,
    pub verification: Option<String>,
    pub judge_rubric: Option<String>,
    pub d_c_weight: Option<f32>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ImplicitConstraint {
    pub constraint_id: String,
    pub constraint_type: Option<String>,
    pub constraint: String,
    pub binding: Option<String>,
    #[serde(default)]
    pub variables_bound: Vec<String>,
    pub verification: Option<String>,
    pub condition_evaluable: Option<String>,
    pub never_stated: Option<bool>,
    pub activation_condition: Option<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BranchCondition {
    pub condition_id: String,
    pub condition: String,
    pub condition_evaluable: Option<String>,
    pub step_index: Option<u32>,
    pub verification: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CategoryAssignment {
    pub category: String,
    pub rationale: String,
}

// ---------------------------------------------------------------------------
// God-tier enrichment types
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CanonicalScenario {
    pub scenario_id: String,
    pub narrative: String,
    pub inputs: BTreeMap<String, serde_json::Value>,
    #[serde(default)]
    pub reasoning_steps: Vec<String>,
    pub output: serde_json::Value,
    pub source_citation: Option<Citation>,
    pub difficulty: Option<u32>,
    #[serde(default)]
    pub capability_tags: Vec<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InputGenerationStrategy {
    pub description: String,
    #[serde(default)]
    pub variable_strategies: BTreeMap<String, String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Composability {
    pub equation_id: String,
    pub composition_type: String,
    pub note: Option<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FailureMode {
    pub mode: String,
    pub condition: String,
    pub consequence: String,
    pub alternative_cluster_or_model: Option<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProvenanceChain {
    pub source_lib: Option<String>,
    pub textbook: Option<Citation>,
    pub original_paper: Option<Citation>,
    pub historical_first_appearance: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DimensionalChain {
    pub steps: Vec<DimensionalStep>,
    pub output_dimension: String,
    pub balanced: bool,
    pub notes: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DimensionalStep {
    pub expression: String,
    pub dimension: String,
    pub explanation: String,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum DimensionalChainStatus {
    ConfirmedFromText,
    InferredOk,
    Inconsistent,
    NotComputed,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ValueDistribution {
    pub family: String,
    pub parameters: BTreeMap<String, serde_json::Value>,
    pub regime_dependent: Option<bool>,
    pub empirical_source: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RegimeDependence {
    pub regime: String,
    pub behavior: String,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum TeachingValue {
    Low,
    Medium,
    High,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CalibrationRequirement {
    pub requirement: String,
    pub data_needed: Vec<String>,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct KnownFailure {
    pub episode: String,
    pub date: Option<String>,
    pub failure_description: String,
    pub source: Option<Citation>,
    pub lesson: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProductionUsage {
    pub regime_or_instrument: String,
    pub status: String, // "production" | "historical" | "niche" | "deprecated"
    pub notes: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DataFootprint {
    pub description: String,
    pub required_data_series: Vec<String>,
    pub typical_lookback: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AssumptionRef {
    pub statement: String,
    pub citation: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ClusterMember {
    pub model_id: String,
    pub distinguishing_characteristic: String,
    pub provenance: Option<FieldProvenance>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EvolutionEntry {
    pub step_index: u32,
    pub model_id: String,
    pub problem_solved: String,
    pub year: Option<u32>,
    pub source: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ClusterFailureMode {
    pub condition: String,
    pub consequence: String,
    pub alternative_cluster_id: Option<String>,
    pub source: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModelAssumption {
    pub assumption_id: String,
    pub statement: String,
    pub formal: Option<String>,
    pub source: Option<Citation>,
    pub category: Option<String>,
    pub binding: Option<String>,
    pub binary_test: Option<BTreeMap<String, String>>,
    #[serde(default)]
    pub test_vectors: Vec<TestVector>,
    pub violation_consequence: Option<ViolationConsequence>,
    #[serde(default)]
    pub alternative_models_on_violation: Vec<String>,
    pub empirical_evidence: Option<EmpiricalEvidence>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ViolationConsequence {
    pub statement: String,
    pub source: Option<Citation>,
    pub severity: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EmpiricalEvidence {
    pub status: String,
    pub source: Option<Citation>,
    pub finding: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConsistencyCheck {
    pub check_id: String,
    pub name: String,
    pub statement: String,
    pub source: Option<Citation>,
    pub implementations: Option<BTreeMap<String, String>>,
    #[serde(default)]
    pub test_vectors: Vec<TestVector>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FormalSpecification {
    pub dynamics: Option<FormalBlock>,
    pub pricing_formulas: Option<Vec<FormalBlock>>,
    pub key_relations: Option<Vec<FormalBlock>>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FormalBlock {
    pub statement: String,
    pub latex: Option<String>,
    pub source: Option<Citation>,
    pub equation_ref: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VariableSharedEntry {
    pub variable_id: String,
    pub role_in_model: Option<String>,
    #[serde(default)]
    pub also_in: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RelatedModel {
    pub model_id: String,
    pub relationship: String,
    #[serde(default)]
    pub assumptions_relaxed: Vec<String>,
    #[serde(default)]
    pub shared_variables: Vec<String>,
    pub note_source: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PedagogicalLevel {
    pub level: u32,
    pub topic: String,
    #[serde(default)]
    pub equations: Vec<String>,
    pub source: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SubDomainEntry {
    pub name: String,
    pub definition: Option<String>,
    pub source: Option<Citation>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DomainOverlap {
    pub domain_id: String,
    pub shared_variables_count: u32,
    pub shared_equations_count: u32,
    pub nature: Option<String>,
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use std::path::PathBuf;

    fn repo_root() -> PathBuf {
        // CARGO_MANIFEST_DIR is the repo root because this bin is part of the
        // top-level tracer_iii crate.
        PathBuf::from(env!("CARGO_MANIFEST_DIR"))
    }

    #[test]
    fn schema_version_is_one() {
        assert_eq!(CURRENT_SCHEMA_VERSION, 1);
    }

    // Cross-language fixture decode test. The fixture is written by the Python
    // snapshot_schema mirror at python/tracer_kb/pipeline/snapshot_schema.py.
    //
    // Python's `msgpack` library and Rust's `rmp-serde` agree on the logical
    // JSON-like shape but differ on some tag choices (integer widths, str vs
    // bin). To test schema compatibility without getting tangled in those
    // details, we go through a `serde_json::Value` intermediate. This is the
    // same path the Rust snapshot builder uses if it ever needs to read a
    // Python-written file. The primary write-then-read path (Rust → Rust) is
    // covered by `empty_snapshot_serializes_round_trip`.
    #[test]
    fn fixture_msgpack_decodes() {
        let path = repo_root().join("tests/fixtures/dkg_tiny.msgpack");
        if !path.exists() {
            eprintln!(
                "skipping: {} not present (run Python fixture writer first)",
                path.display()
            );
            return;
        }
        let bytes = fs::read(&path).expect("read fixture");
        // First decode to serde_json::Value to confirm msgpack is well-formed.
        let as_value: serde_json::Value =
            rmp_serde::from_slice(&bytes).expect("decode fixture as Value");

        // Go via serde_json Value directly — this strips msgpack-specific types
        // and tests that our Snapshot struct matches the logical JSON shape.
        let snap: Snapshot = serde_json::from_value(as_value).unwrap_or_else(|e| {
            panic!("decode via Value: {e}");
        });
        assert_eq!(snap.schema_version, CURRENT_SCHEMA_VERSION);
        assert_eq!(snap.variables.len(), 5);
        assert_eq!(snap.equations.len(), 3);
        assert_eq!(snap.models.len(), 1);
        assert_eq!(snap.model_clusters.len(), 1);
        assert_eq!(snap.domains.len(), 1);
        assert_eq!(snap.edges.len(), 11);

        // Re-encode and decode again to confirm round-trip stability.
        let re = rmp_serde::to_vec_named(&snap).expect("re-encode");
        let snap2: Snapshot = rmp_serde::from_slice(&re).expect("decode re-encoded");
        assert_eq!(snap2.variables.len(), snap.variables.len());
        assert_eq!(snap2.edges.len(), snap.edges.len());
    }

    #[test]
    fn empty_snapshot_serializes_round_trip() {
        let snap = Snapshot {
            schema_version: CURRENT_SCHEMA_VERSION,
            generated_at: "2026-04-10T00:00:00Z".into(),
            source_file: "test".into(),
            source_sha256: "0".into(),
            stats: SnapshotStats {
                variable_count: 0,
                equation_count: 0,
                model_count: 0,
                model_cluster_count: 0,
                domain_count: 0,
                edge_count: 0,
                atomic_variables: 0,
                composite_variables: 0,
                max_decomposition_depth: 0,
                variables_with_verified_definitions: 0,
                equations_with_verified_definitions: 0,
                equations_with_canonical_scenarios: 0,
                inconsistent_field_count: 0,
                difficulty_distribution: BTreeMap::new(),
            },
            variables: vec![],
            equations: vec![],
            models: vec![],
            model_clusters: vec![],
            domains: vec![],
            domain_bridges: vec![],
            conventions: vec![],
            document_schemas: vec![],
            regulatory_rules: vec![],
            regulatory_bodies: vec![],
            jurisdictions: vec![],
            edges: vec![],
            layouts: Layouts {
                force_atlas2: vec![],
                sugiyama: vec![],
                tree: vec![],
            },
            analytics: Analytics {
                pagerank: BTreeMap::new(),
                katz: BTreeMap::new(),
                betweenness: BTreeMap::new(),
                eigenvector: BTreeMap::new(),
                harmonic: BTreeMap::new(),
                k_core: BTreeMap::new(),
                burt_brokerage: BTreeMap::new(),
                scc_id: BTreeMap::new(),
                in_degree: BTreeMap::new(),
                out_degree: BTreeMap::new(),
            },
            enrichment_log_index: vec![],
        };
        let encoded = rmp_serde::to_vec_named(&snap).expect("encode");
        let decoded: Snapshot = rmp_serde::from_slice(&encoded).expect("decode");
        assert_eq!(decoded.schema_version, CURRENT_SCHEMA_VERSION);
    }
}
