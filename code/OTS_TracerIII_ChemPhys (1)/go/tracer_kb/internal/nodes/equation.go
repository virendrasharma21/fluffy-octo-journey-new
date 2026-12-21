package nodes

// EquationNode is the primary output of the Universal Harvester Pipeline.
// One node per unique mathematical formula after SymPy isomorphism deduplication.
//
// Quality gate: a node must not be committed if Formula is empty, if both
// FormalDefinition and SimilarTermsDistinction are empty, or if any input
// variable's TypedParam.Description is empty while VariableDefinitions is also empty.
type EquationNode struct {
	// ItemID is a stable UUID assigned at parse time.
	ItemID string `json:"item_id"`
	// Formula is the canonical mathematical expression (e.g. "DTI = D / I").
	// Must never be empty at commit time.
	Formula string `json:"formula"`
	// Name is the human-readable label extracted from the source fragment.
	Name string `json:"name"`

	// --- Semantic content (populated by Pass 5 / NotebookLM + Claude) ---

	// FormalDefinition is a precise natural-language statement of what the formula computes.
	FormalDefinition string `json:"formal_definition,omitempty"`
	// UseCase describes the primary financial scenarios where this formula applies.
	UseCase string `json:"use_case,omitempty"`
	// SimilarTermsDistinction lists confusion pairs with authoritative distinctions.
	// Each entry must have all three fields non-empty to generate a TERM_CONFLICTS edge.
	SimilarTermsDistinction []SimilarTermDistinction `json:"similar_terms_distinction,omitempty"`
	// ExceptionCases lists boundary conditions where the formula is invalid.
	ExceptionCases []ExceptionCase `json:"exception_cases,omitempty"`
	// CommonErrors lists documented mistakes with all five required fields.
	CommonErrors []CommonError `json:"common_errors,omitempty"`

	// --- Domain classification ---

	Domain    string `json:"domain,omitempty"`
	SubDomain string `json:"sub_domain,omitempty"`

	// --- Variables ---

	// Variables is the ordered list of symbol names extracted by Pass 2 (DeepSeek).
	Variables []string `json:"variables,omitempty"`
	// VariableDefinitions maps symbol name → grounded definition.
	// Populated via VariableRegistry.GetOrGround during Pass 3.
	VariableDefinitions map[string]string `json:"variable_definitions,omitempty"`
	// Inputs carries typed metadata for each variable.
	Inputs []TypedParam `json:"inputs,omitempty"`

	// --- Provenance ---

	// ParentFragmentURI is the source URI from which this formula was scavenged.
	ParentFragmentURI string `json:"parent_fragment_uri,omitempty"`
	// NotebookLMRowContext is the full source row (e.g. CSV) prepended to every NotebookLM
	// query so retrieval targets that catalog entry, not only the parsed name/formula.
	NotebookLMRowContext string `json:"notebooklm_row_context,omitempty"`
	// IsAdversarialTrap is set true by the SymPy deduplicator when this node is
	// structurally identical to another formula (different surface form, same math).
	IsAdversarialTrap bool `json:"is_adversarial_trap"`
	ReviewStatus      ReviewStatus `json:"review_status"`
	Metadata          Metadata     `json:"metadata"`

	// --- Multi-language rendering (populated by Pass 6 / SymPy gRPC service) ---

	// Bundle is nil until the SymPy rendering service returns successfully.
	Bundle *MultiLangBundle `json:"bundle,omitempty"`

	// --- Rubric (populated by rubric generator) ---

	RubricQuestions []BinaryRubricQuestion `json:"rubric_questions,omitempty"`
}

// IsReadyForCommit returns true when the equation passes the minimum viable node gate.
func (e *EquationNode) IsReadyForCommit() bool {
	if e.Formula == "" {
		return false
	}
	if e.FormalDefinition == "" && len(e.SimilarTermsDistinction) == 0 && len(e.ExceptionCases) == 0 {
		return false
	}
	return true
}
