// DKG snapshot msgpack schema — TypeScript mirror of rust/src/bin/dkg_snapshot/schema.rs
//
// This file is hand-kept in sync with the Rust canonical schema and the
// Python Pydantic mirror at python/tracer_kb/pipeline/snapshot_schema.py.
// Any change here MUST be reflected in the Rust and Python mirrors and the
// fixture at tests/fixtures/dkg_tiny.json must still round-trip cleanly.
//
// Schema version: 1

export const CURRENT_SCHEMA_VERSION = 1;

// ---------------------------------------------------------------------------
// Top-level snapshot
// ---------------------------------------------------------------------------

export type Snapshot = {
  schema_version: number;
  generated_at: string;
  source_file: string;
  source_sha256: string;
  stats: SnapshotStats;
  variables: VariableNode[];
  equations: EquationNode[];
  models?: ModelNode[];
  model_clusters?: ModelClusterNode[];
  domains?: DomainNode[];
  domain_bridges?: DomainBridge[];
  conventions?: ConventionNode[];
  document_schemas?: DocumentSchemaNode[];
  regulatory_rules?: RegulatoryRuleNode[];
  regulatory_bodies?: RegulatoryBodyNode[];
  jurisdictions?: JurisdictionNode[];
  edges: Edge[];
  layouts: Layouts;
  analytics: Analytics;
  enrichment_log_index?: LogFileRef[];
};

export type SnapshotStats = {
  variable_count: number;
  equation_count: number;
  model_count: number;
  model_cluster_count: number;
  domain_count: number;
  edge_count: number;
  atomic_variables: number;
  composite_variables: number;
  max_decomposition_depth: number;
  variables_with_verified_definitions: number;
  equations_with_verified_definitions: number;
  equations_with_canonical_scenarios: number;
  inconsistent_field_count: number;
  difficulty_distribution: Record<string, number>;
};

// ---------------------------------------------------------------------------
// Provenance
// ---------------------------------------------------------------------------

export type ProvenanceStatus =
  | "verified"
  | "rag_grounded"
  | "llm_inferred"
  | "inconsistent"
  | "unpopulated";

export type Generator = "rag_v1" | "llm_v1" | "manual" | "legacy_import";

export type RetrievalStatus = "verified" | "ungrounded";

export type FieldProvenance = {
  status: ProvenanceStatus;
  source: string | null;
  citation: Citation | null;
  generated_at: string;
  generator: Generator;
  model_version: string | null;
  prompt_hash: string | null;
  rag_chunk_ids?: string[];
  warnings?: string[];
};

export type Citation = {
  author: string;
  title: string;
  year: number | null;
  publisher_or_journal: string | null;
  page: string | null;
  section: string | null;
  passage_id: string | null;
  isbn_or_doi: string | null;
  retrieval_status: RetrievalStatus;
};

// ---------------------------------------------------------------------------
// Shared text/value wrappers
// ---------------------------------------------------------------------------

export type ProvenancedText = {
  text: string;
  provenance: FieldProvenance;
};

export type ProvenancedValue = {
  value: unknown;
  provenance: FieldProvenance;
};

export type DefinitionEntry = {
  text: string;
  citation: Citation | null;
  provenance?: FieldProvenance | null;
};

export type Range = {
  min: number | null;
  max: number | null;
  range_note: string | null;
  provenance?: FieldProvenance | null;
};

export type BoundaryBehavior = {
  value: unknown;
  behavior: string;
  significance: string | null;
};

// ---------------------------------------------------------------------------
// Variable node
// ---------------------------------------------------------------------------

export type VariableType = "atomic" | "composite" | "intermediate";

export type AliasKind =
  | "canonical"
  | "abbreviation"
  | "acronym"
  | "informal"
  | "historical"
  | "symbolic";

export type AliasEntry = {
  name: string;
  kind: AliasKind;
  provenance: FieldProvenance;
};

export type IsNotEntry = {
  confused_with: string;
  distinction: string;
  consequence_if_confused: string | null;
  related_variable: string | null;
  provenance?: FieldProvenance | null;
};

export type ConfusableWithEntry = {
  variable_id: string;
  shared_names?: string[];
  distinction: string;
  cross_domain: boolean | null;
  domains?: string[];
  provenance?: FieldProvenance | null;
};

export type InheritedConfusion = {
  from_variable: string;
  confusion: string;
  relevance: string | null;
};

export type ProducedBy = {
  equation_id: string;
  method: string | null;
  note: string | null;
};

export type AppearsIn = {
  equation_id: string;
  role: string;
  param_name: string;
  param_key: string | null;
  local_description: string | null;
  threshold: Range | null;
};

export type ModelMembership = {
  model_id: string;
  role: string | null;
  note: string | null;
};

export type ValueDistribution = {
  family: string;
  parameters: Record<string, unknown>;
  regime_dependent: boolean | null;
  empirical_source: Citation | null;
};

export type RegimeDependence = {
  regime: string;
  behavior: string;
  provenance?: FieldProvenance | null;
};

export type TeachingValue = "low" | "medium" | "high";

export type CategoryAssignment = {
  category: string;
  rationale: string;
};

export type VariableNode = {
  node_id: string;
  node_type: "var";
  canonical_name: string;
  aliases?: AliasEntry[];
  symbol: string | null;
  variable_type: VariableType;
  source_type: string | null;
  economic_type: string | null;
  unit: string | null;
  domain?: string[];
  sub_domain: string | null;

  definitions?: DefinitionEntry[];
  precise_description: ProvenancedText | null;
  definition_short: ProvenancedText | null;
  formal_definition: ProvenancedText | null;
  how_obtained: string | null;
  conventions?: string[];
  data_sources?: string[];
  common_errors?: ProvenancedText[];

  valid_range: Range | null;
  edge_range: Range | null;
  invalid_conditions?: string[];
  boundary_behaviors?: BoundaryBehavior[];

  is_not?: IsNotEntry[];
  confusable_with?: ConfusableWithEntry[];
  inherited_confusions?: InheritedConfusion[];

  produced_by?: ProducedBy[];
  components?: string[];
  decomposition_depth: number | null;
  fully_expanded_atomics?: string[];
  cycles?: string[];
  dimensional_chain: DimensionalChain | null;

  appears_in?: AppearsIn[];
  model_memberships?: ModelMembership[];

  value_distribution: ValueDistribution | null;
  typical_value: ProvenancedValue | null;
  representative_value: ProvenancedValue | null;
  observability_latency: string | null;
  regime_dependence?: RegimeDependence[];
  measurement_convention: string | null;
  teaching_value: TeachingValue | null;

  presentation_guidance: string | null;
  stressor_affinity?: string[];

  category_assignments?: CategoryAssignment[];
  difficulty_tier: number | null;
  appears_in_count: number | null;
  consistency_degree: number | null;
  confusable_count: number | null;

  provenance: FieldProvenance | null;
};

// ---------------------------------------------------------------------------
// Equation node
// ---------------------------------------------------------------------------

export type InputVariable = {
  variable_id: string;
  param_name: string;
  param_key: string | null;
  role: string | null;
  how_used: string | null;
};

export type OutputVariable = {
  variable_id: string;
  description: string | null;
};

export type FanOutBranch = {
  condition: string;
  condition_evaluable: string | null;
  outcome_type: string;
  reasoning: string | null;
  next_step: string | null;
};

export type ReasoningStep = {
  step_id: string;
  step_type: string;
  description: string;
  action: string | null;
  variable_refs?: string[];
  fan_out?: FanOutBranch[];
};

export type Implementation = {
  code: string;
  dependencies?: string[];
  precision: string | null;
  tested: boolean;
};

export type Implementations = {
  python: Implementation | null;
  julia: Implementation | null;
  r: Implementation | null;
  rust: Implementation | null;
  wolfram: Implementation | null;
};

export type TestVector = {
  inputs: Record<string, unknown>;
  expected_output: unknown;
  description: string | null;
};

export type CrossValidation = {
  test_vectors?: TestVector[];
  all_implementations_agree: boolean | null;
  max_discrepancy: number | null;
  symbolic_verified: boolean | null;
};

export type EdgeCase = {
  case_id: string;
  condition_natural: string;
  condition_evaluable: string | null;
  behavior: string;
  triggered_by: string | null;
  verification: string | null;
  visibility: string | null;
  d_c_weight: number | null;
  provenance?: FieldProvenance | null;
};

export type Overlay = {
  overlay_id: string;
  constraint_text: string;
  constraint_type: string | null;
  binding: string | null;
  visibility: string | null;
  verification: string | null;
  judge_rubric: string | null;
  d_c_weight: number | null;
  provenance?: FieldProvenance | null;
};

export type ImplicitConstraint = {
  constraint_id: string;
  constraint_type: string | null;
  constraint: string;
  binding: string | null;
  variables_bound?: string[];
  verification: string | null;
  condition_evaluable: string | null;
  never_stated: boolean | null;
  activation_condition: string | null;
  provenance?: FieldProvenance | null;
};

export type BranchCondition = {
  condition_id: string;
  condition: string;
  condition_evaluable: string | null;
  step_index: number | null;
  verification: string | null;
};

export type CanonicalScenario = {
  scenario_id: string;
  narrative: string;
  inputs: Record<string, unknown>;
  reasoning_steps?: string[];
  output: unknown;
  source_citation: Citation | null;
  difficulty: number | null;
  capability_tags?: string[];
  provenance?: FieldProvenance | null;
};

export type InputGenerationStrategy = {
  description: string;
  variable_strategies?: Record<string, string>;
  provenance?: FieldProvenance | null;
};

export type Composability = {
  equation_id: string;
  composition_type: string;
  note: string | null;
  provenance?: FieldProvenance | null;
};

export type FailureMode = {
  mode: string;
  condition: string;
  consequence: string;
  alternative_cluster_or_model: string | null;
  provenance?: FieldProvenance | null;
};

export type ProvenanceChain = {
  source_lib: string | null;
  textbook: Citation | null;
  original_paper: Citation | null;
  historical_first_appearance: Citation | null;
};

export type DimensionalStep = {
  expression: string;
  dimension: string;
  explanation: string;
};

export type DimensionalChain = {
  steps: DimensionalStep[];
  output_dimension: string;
  balanced: boolean;
  notes: string | null;
};

export type DimensionalChainStatus =
  | "confirmed_from_text"
  | "inferred_ok"
  | "inconsistent"
  | "not_computed";

export type AlgorithmScores = {
  pagerank: number | null;
  katz: number | null;
  betweenness_undirected: number | null;
  eigenvector: number | null;
  harmonic: number | null;
  k_core: number | null;
  burt_brokerage: number | null;
  in_degree: number | null;
  out_degree: number | null;
};

export type EquationNode = {
  node_id: string;
  node_type: "eq";
  func_name: string;
  human_name: string | null;
  domain?: string[];
  sub_domain: string | null;
  model_memberships?: ModelMembership[];

  definitions?: DefinitionEntry[];
  description: ProvenancedText | null;
  formal_definition: ProvenancedText | null;
  function_context: ProvenancedText | null;
  use_case: ProvenancedText | null;
  common_errors?: ProvenancedText[];
  exception_cases?: ProvenancedText[];
  review_status: string | null;

  formula: string | null;
  return_description: string | null;
  input_variables?: InputVariable[];
  output_variable: OutputVariable | null;
  feeds_in_from?: string[];
  feeds_out_to?: string[];

  reasoning_trace?: ReasoningStep[];
  implementations: Implementations | null;
  cross_validation: CrossValidation | null;

  edge_cases?: EdgeCase[];
  overlays?: Overlay[];
  implicit_constraints?: ImplicitConstraint[];
  branch_conditions?: BranchCondition[];

  canonical_scenarios?: CanonicalScenario[];
  input_generation_strategy: InputGenerationStrategy | null;
  composability_with?: Composability[];
  failure_modes?: FailureMode[];
  pedagogical_prerequisites?: string[];
  provenance_chain: ProvenanceChain | null;
  dual_formulation: string | null;
  dimensional_chain: DimensionalChain | null;
  dimensional_chain_status: DimensionalChainStatus | null;
  teaching_value: TeachingValue | null;

  orbit: number | null;
  d_c_score: number | null;
  scc_id: number | null;
  is_cyclic: boolean | null;
  in_degree: number | null;
  out_degree: number | null;
  difficulty_tier: number | null;
  algorithm_scores: AlgorithmScores | null;
  category_assignments?: CategoryAssignment[];

  scenario_archetypes?: string[];
  stressor_targets?: string[];

  source_file: string | null;
  start_line: number | null;
  extraction_method: string | null;
  enrichment_passes?: string[];
  last_validated: string | null;
  provenance: FieldProvenance | null;
};

// ---------------------------------------------------------------------------
// Model and cluster nodes
// ---------------------------------------------------------------------------

export type AssumptionRef = {
  statement: string;
  citation: Citation | null;
};

export type ClusterMember = {
  model_id: string;
  distinguishing_characteristic: string;
  provenance?: FieldProvenance | null;
};

export type EvolutionEntry = {
  step_index: number;
  model_id: string;
  problem_solved: string;
  year: number | null;
  source: Citation | null;
};

export type ClusterFailureMode = {
  condition: string;
  consequence: string;
  alternative_cluster_id: string | null;
  source: Citation | null;
};

export type CalibrationRequirement = {
  requirement: string;
  data_needed: string[];
  provenance?: FieldProvenance | null;
};

export type KnownFailure = {
  episode: string;
  date: string | null;
  failure_description: string;
  source: Citation | null;
  lesson: string | null;
};

export type ProductionUsage = {
  regime_or_instrument: string;
  status: "production" | "historical" | "niche" | "deprecated";
  notes: string | null;
};

export type DataFootprint = {
  description: string;
  required_data_series: string[];
  typical_lookback: string | null;
};

export type ViolationConsequence = {
  statement: string;
  source: Citation | null;
  severity: string;
};

export type EmpiricalEvidence = {
  status: string;
  source: Citation | null;
  finding: string | null;
};

export type ModelAssumption = {
  assumption_id: string;
  statement: string;
  formal: string | null;
  source: Citation | null;
  category: string | null;
  binding: string | null;
  binary_test: Record<string, string> | null;
  test_vectors?: TestVector[];
  violation_consequence: ViolationConsequence | null;
  alternative_models_on_violation?: string[];
  empirical_evidence: EmpiricalEvidence | null;
};

export type ConsistencyCheck = {
  check_id: string;
  name: string;
  statement: string;
  source: Citation | null;
  implementations: Record<string, string> | null;
  test_vectors?: TestVector[];
};

export type FormalBlock = {
  statement: string;
  latex: string | null;
  source: Citation | null;
  equation_ref: string | null;
};

export type FormalSpecification = {
  dynamics: FormalBlock | null;
  pricing_formulas: FormalBlock[] | null;
  key_relations: FormalBlock[] | null;
};

export type VariableSharedEntry = {
  variable_id: string;
  role_in_model: string | null;
  also_in?: string[];
};

export type RelatedModel = {
  model_id: string;
  relationship: string;
  assumptions_relaxed?: string[];
  shared_variables?: string[];
  note_source: Citation | null;
};

export type PedagogicalLevel = {
  level: number;
  topic: string;
  equations?: string[];
  source: Citation | null;
};

export type ModelNode = {
  node_id: string;
  node_type: "mod";
  name: string;
  short_name: string | null;
  aliases?: string[];
  domain?: string[];
  sub_domain: string | null;
  model_class: string | null;
  model_scope: string | null;
  definitions?: DefinitionEntry[];
  formal_specification: FormalSpecification | null;
  seminal_references?: Citation[];
  assumptions?: ModelAssumption[];
  consistency_checks?: ConsistencyCheck[];
  equations?: string[];
  variables_owned?: string[];
  variables_shared?: VariableSharedEntry[];
  related_models?: RelatedModel[];
  pedagogical_sequence?: PedagogicalLevel[];
  scenario_archetypes?: string[];
  assumption_violation_scenarios?: string[];
  calibration_requirements?: CalibrationRequirement[];
  known_failures?: KnownFailure[];
  production_usage_status?: ProductionUsage[];
  minimum_data_footprint: DataFootprint | null;
  member_of_clusters?: string[];
  provenance: FieldProvenance | null;
};

export type ModelClusterNode = {
  node_id: string;
  node_type: "modcluster";
  name: string;
  aliases?: string[];
  defining_assumptions?: AssumptionRef[];
  mathematical_core: ProvenancedText | null;
  members?: ClusterMember[];
  evolution_chronology?: EvolutionEntry[];
  common_calibration: ProvenancedText | null;
  cluster_level_test_cases?: CanonicalScenario[];
  cluster_failure_modes?: ClusterFailureMode[];
  production_usage_status: string | null;
  domain?: string[];
  provenance: FieldProvenance | null;
};

// ---------------------------------------------------------------------------
// Domain and bridge nodes
// ---------------------------------------------------------------------------

export type SubDomainEntry = {
  name: string;
  definition: string | null;
  source: Citation | null;
};

export type DomainOverlap = {
  domain_id: string;
  shared_variables_count: number;
  shared_equations_count: number;
  nature: string | null;
};

export type DomainNode = {
  node_id: string;
  node_type: "dom";
  name: string;
  aliases?: string[];
  definition: ProvenancedText | null;
  scope: string | null;
  parent_domain: string | null;
  child_domains?: string[];
  sub_domains?: SubDomainEntry[];
  equations?: string[];
  variables?: string[];
  models?: string[];
  conventions?: string[];
  document_schemas?: string[];
  regulatory_rules?: string[];
  overlaps_with?: DomainOverlap[];
  equation_count: number | null;
  variable_count: number | null;
  model_count: number | null;
  provenance: FieldProvenance | null;
};

export type DomainBridge = {
  bridge_id: string;
  domain_a: string;
  domain_b: string;
  bridge_topic: string;
  required_equations?: string[];
  required_concepts?: string[];
  typical_problems?: ProvenancedText[];
  difficulty_level: number | null;
  provenance: FieldProvenance | null;
};

// ---------------------------------------------------------------------------
// Supporting node types
// ---------------------------------------------------------------------------

export type ConventionNode = {
  node_id: string;
  node_type: "conv";
  name: string;
  aliases?: string[];
  definition: ProvenancedText | null;
  provenance: FieldProvenance | null;
};

export type DocumentSchemaNode = {
  node_id: string;
  node_type: "docschema";
  name: string;
  definition: ProvenancedText | null;
  provenance: FieldProvenance | null;
};

export type RegulatoryRuleNode = {
  node_id: string;
  node_type: "reg";
  rule_name: string;
  rule_identifier: string | null;
  description: ProvenancedText | null;
  provenance: FieldProvenance | null;
};

export type RegulatoryBodyNode = {
  node_id: string;
  node_type: "regbody";
  name: string;
  description: ProvenancedText | null;
  provenance: FieldProvenance | null;
};

export type JurisdictionNode = {
  node_id: string;
  node_type: "jur";
  name: string;
  description: ProvenancedText | null;
  provenance: FieldProvenance | null;
};

// ---------------------------------------------------------------------------
// Edges
// ---------------------------------------------------------------------------

export type EdgeType =
  | "INPUT_TO"
  | "OUTPUT_OF"
  | "FEEDS_INTO"
  | "CONSISTENCY"
  | "CONFLICTS"
  | "TEMPORAL_BEFORE"
  | "DEPENDENCY"
  | "DECOMPOSES_INTO"
  | "CONFUSABLE_WITH"
  | "CONTAINS_EQUATION"
  | "CONTAINS_VARIABLE"
  | "GENERALIZES"
  | "EXTENDS"
  | "SPECIAL_CASE_OF"
  | "COMPETES_WITH"
  | "BELONGS_TO_DOMAIN"
  | "DOMAIN_OVERLAPS"
  | "APPLIES_CONVENTION"
  | "CONVENTION_CONFLICTS"
  | "SCHEMA_CONTAINS"
  | "SCHEMA_USES_CONVENTION"
  | "GOVERNS"
  | "REGULATES_VARIABLE"
  | "ISSUES"
  | "ENFORCES"
  | "APPLIES_IN"
  | "OPERATES_IN"
  | "DERIVED_FROM"
  | "CONFLICTS_WITH"
  | "SUPERSEDES"
  | "SUPPLEMENTS"
  | "COMPLEMENTS"
  | "MEMBER_OF_CLUSTER"
  | "CLUSTER_EVOLUTION"
  | "CLUSTER_COMPETES_WITH"
  | "CLUSTER_PREREQUISITE"
  | "DOMAIN_BRIDGE";

export type Edge = {
  edge_id: string;
  edge_type: EdgeType;
  from: string;
  to: string;
  metadata?: Record<string, unknown>;
};

// ---------------------------------------------------------------------------
// Layouts and analytics
// ---------------------------------------------------------------------------

export type NodeCoord = {
  node_id: string;
  x: number;
  y: number;
};

export type Layouts = {
  force_atlas2: NodeCoord[];
  sugiyama: NodeCoord[];
  tree: NodeCoord[];
};

export type Analytics = {
  pagerank: Record<string, number>;
  katz: Record<string, number>;
  betweenness: Record<string, number>;
  eigenvector: Record<string, number>;
  harmonic: Record<string, number>;
  k_core: Record<string, number>;
  burt_brokerage: Record<string, number>;
  scc_id: Record<string, number>;
  in_degree: Record<string, number>;
  out_degree: Record<string, number>;
};

export type LogFileRef = {
  filename: string;
  pass: number;
  start_timestamp: string;
  entry_count: number;
  size_bytes: number;
};

// ---------------------------------------------------------------------------
// Discriminated union helper
// ---------------------------------------------------------------------------

export type AnyNode =
  | VariableNode
  | EquationNode
  | ModelNode
  | ModelClusterNode
  | DomainNode
  | ConventionNode
  | DocumentSchemaNode
  | RegulatoryRuleNode
  | RegulatoryBodyNode
  | JurisdictionNode;

export function nodeIdOf(node: AnyNode): string {
  return node.node_id;
}

export function nodeTypeOf(node: AnyNode): string {
  return node.node_type;
}
