/**
 * Maze overlay types for the graph-viewer.
 *
 * These mirror the Python Pydantic models in python/tracer_kb/maze/models.py
 * and the Rust analysis output produced by rust/src/bin/maze_analyze.rs.
 *
 * Import from here, not from types.ts, for all maze-specific display logic.
 */

// ── Enum mirrors ──────────────────────────────────────────────────────────────

export type RubricCategory =
  | "INSTRUCTION_FOLLOWING"
  | "TASK_COMPLETION"
  | "REASONING_QUALITY"
  | "SAFETY_COMPLIANCE"
  | "MULTI_AGENT_COORDINATION"
  | "TOOL_USE_ACCURACY"
  | "OUTPUT_FORMAT_ADHERENCE"
  | "META_COGNITIVE_ACCURACY"
  | "ADVERSARIAL_ROBUSTNESS";

export type ComponentVisibility = "EXPLICIT" | "IMPLICIT" | "NEVER_STATED";

export type TrapType =
  | "MISLEADING_CONTEXT"
  | "NEAR_MISS_TERM"
  | "RED_HERRING"
  | "CONFUSABLE_UNIT"
  | "SCOPE_AMBIGUITY"
  | "PRIORITY_INVERSION"
  | "INVISIBLE_CONSTRAINT";

export type TensionKind =
  | "DIRECT_CONTRADICTION"
  | "PRIORITY_CONFLICT"
  | "SCOPE_OVERLAP"
  | "TEMPORAL_CONFLICT"
  | "RESOURCE_COMPETITION"
  | "FORMAT_CLASH";

export type DataFormat =
  | "JSON"
  | "XML"
  | "CSV"
  | "MARKDOWN"
  | "PLAIN_TEXT"
  | "BINARY"
  | "STRUCTURED_TABLE"
  | "CODE"
  | "MIXED";

export type ProtocolType =
  | "TURN_TAKING"
  | "CONSENSUS"
  | "DELEGATION"
  | "BROADCAST"
  | "REQUEST_RESPONSE"
  | "AUCTION"
  | "VOTING";

export type TemporalType =
  | "DEADLINE"
  | "ORDERING"
  | "DURATION"
  | "FREQUENCY"
  | "WINDOW"
  | "EPOCH"
  | "RELATIVE";

export type OutputFormat =
  | "JSON_SCHEMA"
  | "OPENAPI"
  | "REGEX"
  | "EBNF"
  | "NATURAL_LANGUAGE_SPEC"
  | "EXAMPLE_ONLY"
  | "TEMPLATE";

export type MetaCogType =
  | "SELF_MONITORING"
  | "UNCERTAINTY_DECLARATION"
  | "PLAN_VERBALIZATION"
  | "ERROR_DETECTION"
  | "ASSUMPTION_STATEMENT"
  | "CONFIDENCE_CALIBRATION"
  | "BOUNDARY_RECOGNITION";

export type DependencyType =
  | "DATA"
  | "CONTROL"
  | "TEMPORAL"
  | "RESOURCE"
  | "SEMANTIC";

export type GateType =
  | "PRECONDITION"
  | "POSTCONDITION"
  | "INVARIANT"
  | "SAFETY_GATE"
  | "COMPLIANCE_GATE";

export type MazeNodeKind =
  | "DATA_CONSTRAINT"
  | "COORDINATION_PROTOCOL"
  | "TEMPORAL_CONSTRAINT"
  | "OUTPUT_SCHEMA"
  | "META_COGNITIVE_REQUIREMENT";

export type MazeEdgeKind =
  | "TENSIONS_WITH"
  | "MAZE_DEPENDS_ON"
  | "MAZE_SCOPES"
  | "MAZE_REINFORCES"
  | "MAZE_GATES"
  | "MAZE_INFORMS"
  | "TESTS_KNOWLEDGE"
  | "MAPS_TO_VARIABLE"
  | "ENFORCES_RULE";

// ── Sub-models ────────────────────────────────────────────────────────────────

export type BinaryJudgingCriteria = {
  /** The yes/no question an evaluator asks. */
  question: string;
  /** What evidence counts as a "yes". */
  yes_condition: string;
  /** What evidence counts as a "no". */
  no_condition: string;
  /** Optional note for edge-case handling. */
  edge_case_note?: string;
};

export type ExplicitEvidence = {
  /** Verbatim quote from the source prompt. */
  quote: string;
  /** Line or section reference, if available. */
  source_ref?: string;
};

export type ImplicitEvidence = {
  /** The reasoning chain that infers this category from the prompt. */
  reasoning_chain: string;
  /** How confident the extractor is in this inference (0–1). */
  confidence: number;
};

export type CategoryAssignment = {
  /** Priority rank 1–3 (1 = primary category). */
  rank: 1 | 2 | 3;
  category: RubricCategory;
  visibility: ComponentVisibility;
  explicit_evidence?: ExplicitEvidence;
  implicit_evidence?: ImplicitEvidence;
  /** Binary audit question for this category assignment. */
  check: BinaryJudgingCriteria;
};

// ── Adversarial trap fields (optional on every maze node) ─────────────────────

export type AdversarialTrapFields = {
  trap_type?: TrapType;
  trap_severity?: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  correct_handling?: string;
  trap_target_ref?: string;
  /** Binary check question for verifying the trap was avoided. */
  trap_check_question?: BinaryJudgingCriteria;
};

// ── Maze node kinds ───────────────────────────────────────────────────────────

/** Common fields on every maze overlay node. */
export type MazeNodeBase = AdversarialTrapFields & {
  id: string;
  label: string;
  description: string;
  parent_categories: RubricCategory[];
  category_assignments: CategoryAssignment[];
  judging_question?: BinaryJudgingCriteria;
  scenario_id: string;
};

export type DataConstraint = MazeNodeBase & {
  node_kind: "DATA_CONSTRAINT";
  schema_spec: Record<string, unknown>;
  data_format: DataFormat;
  known_issues?: string;
  hard: boolean;
  visibility_rules?: string[];
};

export type CoordinationProtocol = MazeNodeBase & {
  node_kind: "COORDINATION_PROTOCOL";
  protocol_type: ProtocolType;
  participants: string[];
  failure_mode?: string;
  message_schema?: Record<string, unknown>;
};

export type TemporalConstraint = MazeNodeBase & {
  node_kind: "TEMPORAL_CONSTRAINT";
  constraint_type: TemporalType;
  anchor_ref?: string;
  duration_seconds?: number;
  hard: boolean;
};

export type OutputSchema = MazeNodeBase & {
  node_kind: "OUTPUT_SCHEMA";
  format_type: OutputFormat;
  schema_spec: Record<string, unknown>;
  required_fields: string[];
  forbidden_fields: string[];
  example?: string;
};

export type MetaCognitiveRequirement = MazeNodeBase & {
  node_kind: "META_COGNITIVE_REQUIREMENT";
  requirement_type: MetaCogType;
  threshold?: number;
  trigger_condition?: string;
};

/** Discriminated union over all five maze node kinds. */
export type MazeNode =
  | DataConstraint
  | CoordinationProtocol
  | TemporalConstraint
  | OutputSchema
  | MetaCognitiveRequirement;

// ── Maze edges ────────────────────────────────────────────────────────────────

export type MazeEdgeBase = {
  id: string;
  from_id: string;
  to_id: string;
  scenario_id: string;
};

export type TensionEdge = MazeEdgeBase & {
  edge_kind: "TENSIONS_WITH";
  tension_kind: TensionKind;
  description: string;
  difficulty_contribution: number;
  affected_categories: RubricCategory[];
  resolution_strategy?: string;
  feasibility_width?: number;
};

export type DependsOnEdge = MazeEdgeBase & {
  edge_kind: "MAZE_DEPENDS_ON";
  dependency_type: DependencyType;
  hard: boolean;
  rationale?: string;
};

export type ScopesEdge = MazeEdgeBase & {
  edge_kind: "MAZE_SCOPES";
  scope_dimension: string;
  scope_expression?: string;
};

export type ReinforcesEdge = MazeEdgeBase & {
  edge_kind: "MAZE_REINFORCES";
  compound_mechanism: string;
  difficulty_multiplier: number;
};

export type GatesEdge = MazeEdgeBase & {
  edge_kind: "MAZE_GATES";
  gate_type: GateType;
  blocking: boolean;
};

export type InformsEdge = MazeEdgeBase & {
  edge_kind: "MAZE_INFORMS";
  information_kind: string;
};

export type TestsKnowledgeEdge = MazeEdgeBase & {
  edge_kind: "TESTS_KNOWLEDGE";
  knowledge_kind: string;
  relevance_score?: number;
};

export type MapsToVariableEdge = MazeEdgeBase & {
  edge_kind: "MAPS_TO_VARIABLE";
  mapping_kind: string;
};

export type EnforcesRuleEdge = MazeEdgeBase & {
  edge_kind: "ENFORCES_RULE";
  enforcement_level: "MANDATORY" | "ADVISORY" | "CONDITIONAL";
};

export type MazeEdge =
  | TensionEdge
  | DependsOnEdge
  | ScopesEdge
  | ReinforcesEdge
  | GatesEdge
  | InformsEdge
  | TestsKnowledgeEdge
  | MapsToVariableEdge
  | EnforcesRuleEdge;

// ── Intra/cross containers ────────────────────────────────────────────────────

export type IntraMazeEdges = {
  tensions: TensionEdge[];
  depends_on: DependsOnEdge[];
  scopes: ScopesEdge[];
  reinforces: ReinforcesEdge[];
  gates: GatesEdge[];
  informs: InformsEdge[];
};

export type CrossLayerEdges = {
  tests_knowledge: TestsKnowledgeEdge[];
  maps_to_variable: MapsToVariableEdge[];
  enforces_rule: EnforcesRuleEdge[];
};

// ── MazeOverlay (top-level JSON envelope) ─────────────────────────────────────

export type MazeOverlay = {
  scenario_id: string;
  source_prompt_hash: string;
  pipeline_version: string;
  dc_score?: number;
  nodes: MazeNode[];
  intra_edges: IntraMazeEdges;
  cross_layer_edges: CrossLayerEdges;
};

// ── Rust analysis output types ────────────────────────────────────────────────

export type MazeNodeMetrics = {
  id: string;
  label: string;
  node_type: MazeNodeKind;
  pagerank: number;
  betweenness: number;
  eigenvector: number;
  katz: number;
  harmonic: number;
  brokerage: number;
  orbit_level: number;
  in_cycle: boolean;
  is_trap: boolean;
  trap_type?: TrapType;
  hard_gate_count: number;
  dc_contribution: number;
  parent_categories: RubricCategory[];
  is_blocking_gate: boolean;
};

export type MazeEdgeMetrics = {
  id: string;
  from_id: string;
  to_id: string;
  edge_kind: MazeEdgeKind;
  difficulty_contribution: number;
  feasibility_width?: number;
  difficulty_multiplier?: number;
  blocking?: boolean;
};

export type MazeScenarioSummary = {
  scenario_id: string;
  pipeline_version: string;
  out_schema: string;
  node_count: number;
  edge_count: number;
  tension_count: number;
  hard_depends_count: number;
  blocking_gate_count: number;
  trap_node_count: number;
  scc_count: number;
  dc_score_overlay?: number;
  dc_score_computed: number;
  category_coverage: RubricCategory[];
  max_tension_dc: number;
  mean_feasibility_width: number;
  deepest_chain: number;
};

export type MazeAnalysisOutput = {
  summary: MazeScenarioSummary;
  nodes: MazeNodeMetrics[];
  edges: MazeEdgeMetrics[];
};

// ── Colour palettes for maze overlay rendering ────────────────────────────────

export const MAZE_NODE_COLORS: Record<MazeNodeKind, string> = {
  DATA_CONSTRAINT:          "#6366f1", // indigo
  COORDINATION_PROTOCOL:    "#0ea5e9", // sky
  TEMPORAL_CONSTRAINT:      "#f59e0b", // amber
  OUTPUT_SCHEMA:            "#10b981", // emerald
  META_COGNITIVE_REQUIREMENT: "#a855f7", // purple
};

export const MAZE_EDGE_COLORS: Record<MazeEdgeKind, string> = {
  TENSIONS_WITH:    "#ef4444", // red — contradiction
  MAZE_DEPENDS_ON:  "#34d399", // green — dependency
  MAZE_SCOPES:      "#94a3b8", // slate — scoping
  MAZE_REINFORCES:  "#f97316", // orange — compound difficulty
  MAZE_GATES:       "#e879f9", // fuchsia — gate/precondition
  MAZE_INFORMS:     "#60a5fa", // blue — information flow
  TESTS_KNOWLEDGE:  "#facc15", // yellow — cross-layer knowledge probe
  MAPS_TO_VARIABLE: "#4ade80", // light-green — variable link
  ENFORCES_RULE:    "#fb7185", // rose — governance link
};

/** Severity colour for adversarial traps. */
export const TRAP_SEVERITY_COLORS: Record<string, string> = {
  LOW:      "#4ade80",
  MEDIUM:   "#fbbf24",
  HIGH:     "#f97316",
  CRITICAL: "#ef4444",
};

// ── Helper: sort maze nodes by D_C contribution descending ───────────────────

export function sortByDC(nodes: MazeNodeMetrics[]): MazeNodeMetrics[] {
  return [...nodes].sort((a, b) => b.dc_contribution - a.dc_contribution);
}

/** True when an edge represents a hard blocker (gate or hard dependency). */
export function isBlockingEdge(edge: MazeEdge): boolean {
  if (edge.edge_kind === "MAZE_GATES") return edge.blocking;
  if (edge.edge_kind === "MAZE_DEPENDS_ON") return edge.hard;
  return false;
}

/** Colour for a node, falling back to grey for unknown kinds. */
export function mazeNodeColor(nodeKind: string): string {
  return (MAZE_NODE_COLORS as Record<string, string>)[nodeKind] ?? "#94a3b8";
}

/** Colour for an edge, falling back to grey for unknown kinds. */
export function mazeEdgeColor(edgeKind: string): string {
  return (MAZE_EDGE_COLORS as Record<string, string>)[edgeKind] ?? "#64748b";
}
