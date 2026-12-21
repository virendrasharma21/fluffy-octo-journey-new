// ─── Panel enrichment ─────────────────────────────────────────────────────────

export type Enrichment = {
  formal_definition?: string;
  use_case?: string;
  dynamical_uses?: string;            // NEW (forward-compat)
  review_status?: string;
  common_errors?: string;            // deprecated, no longer rendered
  exception_cases?: string;          // deprecated, no longer rendered
};

// ─── Citation and grounding ───────────────────────────────────────────────────

export type Citation = {
  source: string;
  pages_json?: string;
  quote: string;
  similarity: number;
  field?: string;
};

export type GroundingScore = {
  func_name: string;
  param_name: string;
  grounding_score: number;
  review_flag: string;
  last_verified_at?: string;
};

// Per-equation source-grounding overlay (grounding_sources_physics.json).
export type GroundingSource = {
  title: string;
  author?: string;
  section?: string;
  url: string;
  license?: string;
  revision_id?: string;
  revision_date?: string; // ISO timestamp of the pinned Wikipedia oldid
  year?: string; // publication date
  publisher?: string;
  edition?: string;
  isbn?: string;
  page?: string;
  chapter?: string;
  journal?: string;
  volume?: string;
  doi?: string;
};
export type EquationGrounding = {
  sources: GroundingSource[];
  formula_confirmed?: "yes" | "no" | "uncertain" | null;
  approval_note?: string | null;
  grounding_status?: string;
  notes?: string;
};

// ─── Ghost nodes ─────────────────────────────────────────────────────────────

export type GhostNodeType =
  | "REGIME"
  | "THRESHOLD"
  | "TERM_DISTINCTION"
  | "COMMON_ERROR_AVOIDANCE"
  | "OVERLAY"
  | "BRANCH_CONDITION"
  | "CROSS_PROCEDURE";

export type GhostNode = {
  node_id: string;
  node_type: GhostNodeType;
  name: string;
  description: string;
  never_stated: boolean;
  bound_to_functions: string[];
  textbook_citations?: Citation[];
  activation_condition?: string;
};

// ─── Constraint graph edge types ─────────────────────────────────────────────

export type EdgeType =
  | "FEEDS_INTO"
  | "SHARED_INPUT"
  | "USES_PARAMETER"
  | "DEPENDENCY"
  | "CONSISTENCY"
  | "ENABLES"
  | "REQUIRES"
  | "CONFLICTS"
  | "OVERRIDES"
  | "TEMPORAL_BEFORE"
  | "EQUATION_CONTAINS"
  | "BLOCK_IMPLEMENTS";

// ─── IR types ─────────────────────────────────────────────────────────────────

export type VariableBindingIR = {
  id: string;
  equation_id: string;
  func_name: string;
  param_name: string;
  param_key: string;
  definition: string;
  doc_desc?: string;
};

export type EquationIR = {
  id: string;
  func_name: string;
  human_name: string;
  domain: string;
  sub_domain: string;
  description?: string;
  formula: string;
  return_description?: string;
  params: { name: string; desc?: string; definition?: string }[];
  y_as_x: string[];
  start_line: number;
  computation_steps?: string[];
  implementation_python?: string;
  julia_reference?: string;
  function_docstring?: string;                                      // NEW top-level (docstring function: field)
  dynamical_uses?: string;                                          // NEW top-level (Use case)
  dynamical_problem_other_group_members?: Record<string, string[]>; // NEW top-level (theme -> func_names)
  problem_group_members?: Record<string, string[]>;                 // raw-IR key for the same data
  grounding?: EquationGrounding;                                    // NEW (from grounding overlay, joined by id)
  enrichment?: Enrichment;
};

export type IR = {
  schema_version: string;
  equations: EquationIR[];
  /** First-class parameter vertices (preferred; schema ≥ 1.3.0). */
  parameter_nodes?: VariableBindingIR[];
  /** @deprecated Use parameter_nodes (legacy key in older IR). */
  variables?: VariableBindingIR[];
  edges: { from: string; to: string; edge_type: string }[];
  stats: {
    equation_count: number;
    parameter_node_count?: number;
    edge_count: number;
    feeds_into_count: number;
    shared_param_count: number;
    uses_parameter_edge_count?: number;
    dangling_y_as_x: number;
  };
};

// ─── Analyzed JSON (v1.5.0) ───────────────────────────────────────────────────

export type AlgorithmScores = {
  pagerank: Record<string, number>;
  katz: Record<string, number>;
  betweenness_undirected: Record<string, number>;
  out_degree: Record<string, number>;
  in_degree: Record<string, number>;
  eigenvector?: Record<string, number>;
  harmonic?: Record<string, number>;
  k_core?: Record<string, number>;
  burt_brokerage?: Record<string, number>;
};

/** One implicit constraint object from variable enrichment JSON. */
export type ImplicitConstraintItem = {
  type?: string;
  constraint?: string;
  binding?: string;
  variables_bound?: string[];
};

export type Analyzed = {
  schema_version: string;
  pagerank: Record<string, number>;
  in_degree: Record<string, number>;
  out_degree: Record<string, number>;
  algorithm_scores?: AlgorithmScores;
  weakly_connected_components: number;
  top_by_pagerank: [string, number][];
  neighbors_feeds_out?: Record<string, string[]>;
  neighbors_feeds_in?: Record<string, string[]>;
  // v1.5.0 additions
  orbit_by_func?: Record<string, number>;
  scc_id_by_func?: Record<string, number>;
  scc_count?: number;
  cyclic_funcs?: string[];
  top_by_orbit?: [string, number][];
  d_c_score?: Record<string, number>;
  top_by_d_c?: [string, number][];
  function_contexts?: Record<string, string>;
  implicit_constraint_counts?: Record<string, number>;
  edge_case_counts?: Record<string, number>;
  /** v1.5.1: structured constraints from enrichment (per function_name). */
  implicit_constraints_by_func?: Record<string, ImplicitConstraintItem[]>;
  /** v1.5.1: edge-case lines from enrichment. */
  edge_case_behavior_by_func?: Record<string, string[]>;
  param_economic_types?: Record<string, Record<string, string>>;
  param_canonical_primary?: Record<string, Record<string, string>>;
  variable_candidates?: Array<{
    candidate_id: string;
    canonical_name: string;
    economic_type: string;
    source_type: string;
    aliases: string[];
    bound_to_functions: string[];
    leaf: boolean;
    orbit: number;
    defining_equations?: Record<string, {
      formula: string;
      description?: string;
      return_description?: string;
      computation_steps?: string[];
      domain?: string;
    }>;
  }>;
  orbit_counts?: Record<string, number>;
  top_by_constraint_density?: [string, number][];
  shared_param_collision_counts?: Record<string, number>;
  function_domain?: Record<string, string>;
  function_sub_domain?: Record<string, string>;
};

// ─── D_C score + constraint density display types ─────────────────────────────

export type DCScore = {
  func_name: string;
  d_c_score: number;
  orbit: number;
  scc_id: number;
  is_cyclic: boolean;
};

// Edge type colour palette (matched to graph renderer).
export const EDGE_COLORS: Partial<Record<EdgeType, string>> = {
  FEEDS_INTO:        "#5eb0ff",
  SHARED_INPUT:      "#9b8fff",
  CONSISTENCY:       "#a78bfa",
  DEPENDENCY:        "#34d399",
  CONFLICTS:         "#f87171",
  ENABLES:           "#4ade80",
  REQUIRES:          "#fbbf24",
  TEMPORAL_BEFORE:   "#f472b6",
  EQUATION_CONTAINS: "#94a3b8",
  BLOCK_IMPLEMENTS:  "#64748b",
  OVERRIDES:         "#fb923c",
  USES_PARAMETER:    "#6b7280",
};

// Grounding score → colour.
export function groundingColor(score: number): string {
  if (score >= 0.7) return "#4ade80";  // green
  if (score >= 0.4) return "#fbbf24";  // yellow
  return "#f87171";                     // red
}

// ─── Constraint graph (constraint_graph_ir.json) ─────────────────────────────

export type ConstraintNodeType =
  | "PROCEDURE_STEP"
  | "EDGE_CASE"
  | "THRESHOLD"
  | "OVERLAY"
  | "BRANCH_CONDITION"
  | "TERM_DISTINCTION"
  | "CROSS_PROCEDURE"
  | "STANDARD_RULE"
  | "REGULATORY_BODY"
  | "JURISDICTION";

export type ConstraintNodeIR = {
  id: string;
  node_type: ConstraintNodeType;
  never_stated?: boolean;
  d_c_weight?: number;
  func_name?: string;
  parent_id?: string;
  domain?: string;
  sub_domain?: string;
  // EDGE_CASE
  description?: string;
  // THRESHOLD
  param_name?: string;
  min_value?: number;
  max_value?: number;
  range_note?: string;
  // OVERLAY
  constraint_text?: string;
  constraint_type?: string;
  binding?: string;
  constraint_idx?: number;
  // BRANCH_CONDITION
  condition?: string;
  step_index?: number;
  // TERM_DISTINCTION / CROSS_PROCEDURE
  param_key?: string;
  clusters?: string[];
  // STANDARD_RULE
  rule_name?: string;
  rule_identifier?: string;
  rule_kind?: string;
  effective_date?: string;
  jurisdiction_scope?: string[];
  tier_5_layperson_summary?: string;
  // REGULATORY_BODY
  name?: string;
  full_name?: string;
  mandate_scope?: string[];
  jurisdiction?: string;
  // JURISDICTION
  geographic_scope?: string;
  applicable_accounting_standard?: string;
};

export type ConstraintEdgeIR = {
  from: string;
  to: string;
  edge_type: string;
};

export type ConstraintGraphIR = {
  schema_version: string;
  nodes: ConstraintNodeIR[];
  edges: ConstraintEdgeIR[];
  stats?: Record<string, unknown>;
};

// ─── Variable graph (scripts/build_variable_graph.py → tracer_kb_variable_graph.json)

export type VariableBindingRef = {
  equation_id: string;
  func_name: string;
  param_key?: string;
  param_name?: string;
};

export type VariableNodeIR = {
  id: string;
  canonical_name: string | null;
  aliases: string[];
  from_variable_candidate: boolean;
  variable_type: string;
  precise_description: string | null;
  source_type: string | null;
  economic_type: string | null;
  canonical_names: string[];
  input_bindings: VariableBindingRef[];
  output_bindings: VariableBindingRef[];
};

/** Edge rows from tracer_variable_graph_v1 (discriminated by edge_type). */
export type VariableGraphEdgeIR = {
  edge_type: string;
  equation_id?: string;
  func_name?: string;
  variable_id?: string;
  param_key?: string;
  from_equation_id?: string;
  to_equation_id?: string;
  equation_id_a?: string;
  equation_id_b?: string;
  shared_param_keys?: string[];
};

export type VariableGraphIR = {
  meta: Record<string, unknown>;
  stats: Record<string, unknown>;
  variables: VariableNodeIR[];
  edges: VariableGraphEdgeIR[];
};
