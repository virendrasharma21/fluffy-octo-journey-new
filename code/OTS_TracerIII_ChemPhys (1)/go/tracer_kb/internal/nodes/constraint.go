package nodes

// ConstraintSource identifies which KB item type produced the constraint.
type ConstraintSource int8

const (
	SourceProcedureRoot ConstraintSource = iota
	SourceProcedureStep
	SourceBranchCondition
	SourceThreshold
	SourceEdgeCase
	SourceTermDistinction
	SourceCommonErrorAvoidance
	SourceCrossProcedure
	SourceOverlay
)

func (s ConstraintSource) String() string {
	switch s {
	case SourceProcedureRoot:
		return "PROCEDURE_ROOT"
	case SourceProcedureStep:
		return "PROCEDURE_STEP"
	case SourceBranchCondition:
		return "BRANCH_CONDITION"
	case SourceThreshold:
		return "THRESHOLD"
	case SourceEdgeCase:
		return "EDGE_CASE"
	case SourceTermDistinction:
		return "TERM_DISTINCTION"
	case SourceCommonErrorAvoidance:
		return "COMMON_ERROR_AVOIDANCE"
	case SourceCrossProcedure:
		return "CROSS_PROCEDURE"
	case SourceOverlay:
		return "OVERLAY"
	default:
		return "UNKNOWN"
	}
}

// defaultVisibility returns the canonical visibility for each source type.
// NEVER_STATED constraints must not appear in rendered scenario text.
func defaultVisibility(s ConstraintSource) ConstraintVisibility {
	switch s {
	case SourceProcedureRoot, SourceProcedureStep, SourceBranchCondition, SourceEdgeCase:
		return VisibilityImplicit
	case SourceThreshold:
		return VisibilityConfigurable
	case SourceTermDistinction, SourceCommonErrorAvoidance, SourceCrossProcedure:
		return VisibilityNeverStated
	case SourceOverlay:
		return VisibilityStated
	default:
		return VisibilityImplicit
	}
}

// ConstraintNode represents one evaluable obligation — a testable claim that
// a model must satisfy to pass a test case.
type ConstraintNode struct {
	// ConstraintID is a stable UUID.
	ConstraintID string `json:"constraint_id"`
	// SourceType identifies which KB item type produced this constraint.
	SourceType ConstraintSource `json:"source_type"`
	// Description is the human-readable obligation statement.
	Description string `json:"description"`
	// Visibility controls whether this constraint appears in rendered scenarios.
	Visibility ConstraintVisibility `json:"visibility"`
	// BinaryQuestion is a yes/no formulation used by the evaluation harness.
	// Populated post-build.
	BinaryQuestion string `json:"binary_question,omitempty"`
	// Verification is "formula", "llm_judge", or "extraction_match".
	Verification string `json:"verification"`
	// Derivation explains how GraphBuilder inferred this constraint.
	Derivation string `json:"derivation"`

	// --- Provenance links back to the source KB item ---

	KBItemID      string `json:"kb_item_id,omitempty"`
	KBProcedureID string `json:"kb_procedure_id,omitempty"`
	KBStepID      string `json:"kb_step_id,omitempty"`
	KBBlockID     string `json:"kb_block_id,omitempty"`
	KBTermID      string `json:"kb_term_id,omitempty"`

	ReviewStatus ReviewStatus `json:"review_status"`
	Metadata     Metadata     `json:"metadata"`
}

// NewConstraintNode creates a ConstraintNode with visibility set to the
// canonical default for the given source type.
func NewConstraintNode(id string, src ConstraintSource, desc, verification, derivation string) *ConstraintNode {
	return &ConstraintNode{
		ConstraintID: id,
		SourceType:   src,
		Description:  desc,
		Visibility:   defaultVisibility(src),
		Verification: verification,
		Derivation:   derivation,
		ReviewStatus: ReviewDraft,
	}
}
