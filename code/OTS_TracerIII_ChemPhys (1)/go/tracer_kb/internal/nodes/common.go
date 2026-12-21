// Package nodes defines the four knowledge-graph node types for Tracer KB:
// EquationNode, VariableNode, TermNode, and ConstraintNode.
//
// Every node carries stable identity, semantic richness for edge generation,
// and a provenance chain traceable back to an authoritative source URI.
package nodes

import "time"

// ReviewStatus tracks verification state across the enrichment pipeline.
// Only VERIFIED nodes are eligible as RLVR ground-truth sources.
type ReviewStatus int8

const (
	// DRAFT — node has been parsed but not yet enriched.
	ReviewDraft ReviewStatus = iota
	// NEEDS_GROUNDING — all grounded sources returned empty; awaiting human.
	ReviewNeedsGrounding
	// LLM_GENERATED — Pass 6 gap-fill populated at least one field; advisory only.
	ReviewLLMGenerated
	// VERIFIED — human has reviewed and promoted the node.
	ReviewVerified
)

func (r ReviewStatus) String() string {
	switch r {
	case ReviewDraft:
		return "DRAFT"
	case ReviewNeedsGrounding:
		return "NEEDS_GROUNDING"
	case ReviewLLMGenerated:
		return "LLM_GENERATED"
	case ReviewVerified:
		return "VERIFIED"
	default:
		return "UNKNOWN"
	}
}

// ConstraintVisibility controls whether a constraint appears in rendered scenarios.
type ConstraintVisibility int8

const (
	// IMPLICIT — constraint exists but is not explicitly stated to the model.
	VisibilityImplicit ConstraintVisibility = iota
	// CONFIGURABLE — can be shown or hidden depending on difficulty target.
	VisibilityConfigurable
	// STATED — explicitly included in the scenario prompt.
	VisibilityStated
	// NEVER_STATED — must never appear in scenario text; model must satisfy without being told.
	VisibilityNeverStated
)

func (v ConstraintVisibility) String() string {
	switch v {
	case VisibilityImplicit:
		return "IMPLICIT"
	case VisibilityConfigurable:
		return "CONFIGURABLE"
	case VisibilityStated:
		return "STATED"
	case VisibilityNeverStated:
		return "NEVER_STATED"
	default:
		return "UNKNOWN"
	}
}

// CommonError describes a documented mistake a model can make when applying a formula.
// All five fields are required; an incomplete CommonError fails the quality gate.
type CommonError struct {
	// Description names the error.
	Description string `json:"description"`
	// WhatGoesWrong explains the downstream consequence.
	WhatGoesWrong string `json:"what_goes_wrong"`
	// WrongValueDescription characterises the erroneous output.
	WrongValueDescription string `json:"wrong_value_description"`
	// DetectionStrategy describes how to catch this error in an evaluation.
	DetectionStrategy string `json:"detection_strategy"`
	// TestInputStrategy describes inputs that reliably trigger the error.
	TestInputStrategy string `json:"test_input_strategy"`
}

// IsComplete returns true when all five required fields are non-empty.
func (e CommonError) IsComplete() bool {
	return e.Description != "" && e.WhatGoesWrong != "" &&
		e.WrongValueDescription != "" && e.DetectionStrategy != "" &&
		e.TestInputStrategy != ""
}

// SimilarTermDistinction encodes a confusion pair with an explicit disambiguation.
type SimilarTermDistinction struct {
	// ThisTerm is the term this node defines.
	ThisTerm string `json:"this_term"`
	// ConfusedWith is the term that is frequently mistaken for ThisTerm.
	ConfusedWith string `json:"confused_with"`
	// Distinction is the authoritative explanation of the difference.
	Distinction string `json:"distinction"`
}

// ExceptionCase describes a boundary condition where the formula is invalid.
type ExceptionCase struct {
	// Condition describes when the formula breaks.
	Condition string `json:"condition"`
	// WhyInvalid explains the mathematical or domain reason.
	WhyInvalid string `json:"why_invalid"`
}

// TypedParam represents one input variable with domain metadata.
type TypedParam struct {
	// Name matches an entry in EquationNode.Variables.
	Name string `json:"name"`
	// Description is the grounded definition from NotebookLM / XBRL / Perplexity.
	Description string `json:"description"`
	// Unit is the measurement unit, if applicable.
	Unit string `json:"unit,omitempty"`
	// Domain constrains valid values (e.g. "positive", "0..1").
	Domain string `json:"domain,omitempty"`
}

// FieldProvenance records which pipeline pass populated each node field.
// Key: JSON field name. Value: pass identifier (e.g. "notebooklm:pass3", "perplexity:pass3").
type FieldProvenance map[string]string

// Metadata bundles version and timing information shared by all node types.
type Metadata struct {
	SchemaVersion int       `json:"schema_version"`
	CreatedAt     time.Time `json:"created_at"`
	// FieldProvenance maps each field to the source that populated it.
	FieldProvenance FieldProvenance `json:"field_provenance,omitempty"`
}

// GoldenVector is one test case for cross-language numerical equivalence validation.
type GoldenVector struct {
	// Inputs maps variable name to value (as string for precision preservation).
	Inputs map[string]string `json:"inputs"`
	// ExpectedOutput is the reference value computed by the mpmath high-precision pass.
	ExpectedOutput string `json:"expected_output"`
	// Tolerance is the maximum relative error; empty means exact match required.
	Tolerance string `json:"tolerance,omitempty"`
}

// MultiLangBundle stores the formula rendered into all 12 target languages
// plus Content MathML as the semantic interchange format.
// This struct is computed by the Python SymPy rendering service and stored on EquationNode.
type MultiLangBundle struct {
	ContentMathML string `json:"content_mathml"`
	Matlab        string `json:"matlab"`
	Python        string `json:"python"`
	Julia         string `json:"julia"`
	Wolfram       string `json:"wolfram"`
	R             string `json:"r"`
	Stata         string `json:"stata"`
	SageMath      string `json:"sagemath"`
	// Lean contains a proof stub or computable fragment, not a full theorem.
	Lean    string `json:"lean"`
	Golang  string `json:"golang"`
	Rust    string `json:"rust"`
	Cpp     string `json:"cpp"`
	// GoldenVectors are input→expected pairs for cross-language validation.
	GoldenVectors          []GoldenVector `json:"golden_vectors"`
	LanguageEquivVerified  bool           `json:"language_equiv_verified"`
}

// BinaryRubricQuestion is one evaluable criterion derived from an equation step.
// Every criterion reduces to a yes/no check or a scalar comparison against ExpectedValue.
type BinaryRubricQuestion struct {
	// Question is a binary question the model must answer correctly.
	Question string `json:"question"`
	// ExpectedValue is the ground-truth answer (scalar, expression, or "yes"/"no").
	ExpectedValue string `json:"expected_value"`
	// Tolerance is the maximum relative error for numeric comparisons; nil means exact.
	Tolerance *float64 `json:"tolerance,omitempty"`
	// Verification is "formula", "extraction_match", or "llm_judge".
	Verification string `json:"verification"`
	// SourceStep identifies which procedure step or formula component this covers.
	SourceStep string `json:"source_step"`
}
