// Package constraint defines the full TRACER-KB constraint graph schema:
// 8 node types, 12 edge types, visibility rules, and D_C weights.
package constraint

// NodeType enumerates the 8 constraint graph node types from docs/slice-algorithms.json.
type NodeType string

const (
	NodeProcedureStep         NodeType = "PROCEDURE_STEP"
	NodeBranchCondition       NodeType = "BRANCH_CONDITION"
	NodeEdgeCase              NodeType = "EDGE_CASE"
	NodeThreshold             NodeType = "THRESHOLD"
	NodeTermDistinction       NodeType = "TERM_DISTINCTION"
	NodeCrossProcedure        NodeType = "CROSS_PROCEDURE"
	NodeCommonErrorAvoidance  NodeType = "COMMON_ERROR_AVOIDANCE"
	NodeOverlay               NodeType = "OVERLAY"
)

// Visibility controls whether a node appears in rendered RLVR scenarios.
type Visibility string

const (
	VisibilityImplicit      Visibility = "implicit"
	VisibilityConfigurable  Visibility = "configurable"
	VisibilityStated        Visibility = "stated"
	VisibilityNeverStated   Visibility = "never_stated"
)

// Verification defines how the node's constraint is evaluated.
type Verification string

const (
	VerificationFormula   Verification = "formula"
	VerificationLLMJudge  Verification = "llm_judge"
)

// defaultVisibility returns the canonical visibility for each node type.
func defaultVisibility(nt NodeType) Visibility {
	switch nt {
	case NodeProcedureStep, NodeBranchCondition, NodeEdgeCase:
		return VisibilityImplicit
	case NodeThreshold:
		return VisibilityConfigurable
	case NodeTermDistinction, NodeCrossProcedure, NodeCommonErrorAvoidance:
		return VisibilityNeverStated
	case NodeOverlay:
		return VisibilityStated
	default:
		return VisibilityImplicit
	}
}

// defaultVerification returns formula vs llm_judge per node type.
func defaultVerification(nt NodeType) Verification {
	if nt == NodeOverlay {
		return VerificationLLMJudge
	}
	return VerificationFormula
}

// DCWeight returns the difficulty-contribution weight for each node type
// (from CLAUDE.md: conflict×0.40, cascade×0.25, consistency×0.20, overlay×0.15).
func DCWeight(nt NodeType) float64 {
	switch nt {
	case NodeProcedureStep:
		return 0.5
	case NodeBranchCondition:
		return 0.3
	case NodeEdgeCase:
		return 0.4
	case NodeThreshold:
		return 0.3
	case NodeTermDistinction:
		return 0.6 // high: disambiguation difficulty
	case NodeCrossProcedure:
		return 0.7 // high: cross-domain consistency obligation
	case NodeCommonErrorAvoidance:
		return 0.5
	case NodeOverlay:
		return 0.2
	default:
		return 0.3
	}
}

// EdgeType enumerates the 12 constraint graph edge types.
type EdgeType string

const (
	EdgeFeedsInto       EdgeType = "FEEDS_INTO"
	EdgeSharedInput     EdgeType = "SHARED_INPUT"
	EdgeUsesParameter   EdgeType = "USES_PARAMETER"
	EdgeDependency      EdgeType = "DEPENDENCY"
	EdgeConsistency     EdgeType = "CONSISTENCY"
	EdgeEnables         EdgeType = "ENABLES"
	EdgeRequires        EdgeType = "REQUIRES"
	EdgeConflicts       EdgeType = "CONFLICTS"
	EdgeOverrides       EdgeType = "OVERRIDES"
	EdgeTemporalBefore  EdgeType = "TEMPORAL_BEFORE"
	EdgeEquationContains EdgeType = "EQUATION_CONTAINS"
	EdgeBlockImplements EdgeType = "BLOCK_IMPLEMENTS"
)

// Node is one constraint graph node with full metadata.
type Node struct {
	ID           string     `json:"id"`
	NodeType     NodeType   `json:"node_type"`
	Visibility   Visibility `json:"visibility"`
	Verification Verification `json:"verification"`
	DCWeight     float64    `json:"d_c_weight"`
	NeverStated  bool       `json:"never_stated"`

	// PROCEDURE_STEP fields
	FuncName  string `json:"func_name,omitempty"`
	Domain    string `json:"domain,omitempty"`
	SubDomain string `json:"sub_domain,omitempty"`
	Orbit     int    `json:"orbit,omitempty"`

	// BRANCH_CONDITION fields
	ParentID  string `json:"parent_id,omitempty"`
	Condition string `json:"condition,omitempty"`
	StepIndex int    `json:"step_index,omitempty"`

	// EDGE_CASE fields
	Description string `json:"description,omitempty"`
	CaseIndex   int    `json:"case_index,omitempty"`

	// THRESHOLD fields
	ParamName string   `json:"param_name,omitempty"`
	MinValue  *float64 `json:"min_value,omitempty"`
	MaxValue  *float64 `json:"max_value,omitempty"`
	RangeNote string   `json:"range_note,omitempty"`

	// TERM_DISTINCTION / CROSS_PROCEDURE fields
	ParamKey string   `json:"param_key,omitempty"`
	Clusters []string `json:"clusters,omitempty"`

	// COMMON_ERROR_AVOIDANCE fields
	ErrorDesc        string `json:"error_desc,omitempty"`
	DetectionStrategy string `json:"detection_strategy,omitempty"`
	ErrorIndex       int    `json:"error_index,omitempty"`

	// OVERLAY fields
	ConstraintText string `json:"constraint_text,omitempty"`
	ConstraintType string `json:"constraint_type,omitempty"`
	Binding        string `json:"binding,omitempty"`
	ConstraintIdx  int    `json:"constraint_idx,omitempty"`
}

// Edge is one directed relationship with typed semantics.
type Edge struct {
	From      string   `json:"from"`
	To        string   `json:"to"`
	EdgeType  EdgeType `json:"edge_type"`
	Condition string   `json:"condition,omitempty"` // for CONFLICTS / ENABLES / OVERRIDES
	Binding   string   `json:"binding,omitempty"`   // hard | soft | conditional_activation
}

// ConstraintGraph is the v2.0 constraint graph IR.
type ConstraintGraph struct {
	SchemaVersion string  `json:"schema_version"`
	SourceIR      string  `json:"source_ir"`
	SourceEnrich  string  `json:"source_enrichment,omitempty"`
	GeneratedAt   string  `json:"generated_at"`
	Nodes         []Node  `json:"nodes"`
	Edges         []Edge  `json:"edges"`
	Stats         CGStats `json:"stats"`
}

// CGStats summarizes node and edge type counts.
type CGStats struct {
	TotalNodes            int            `json:"total_nodes"`
	TotalEdges            int            `json:"total_edges"`
	NodeTypeCounts        map[string]int `json:"node_type_counts"`
	EdgeTypeCounts        map[string]int `json:"edge_type_counts"`
	NeverStatedNodeCount  int            `json:"never_stated_count"`
}
