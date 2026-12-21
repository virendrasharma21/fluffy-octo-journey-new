package nodes

// VariableNode represents one unique financial variable name across all equations.
// The Name field is the graph key — two equations that use "revenue" share one VariableNode.
// USES_VARIABLE edges connect every referencing EquationNode to this node.
// SHARED_VARIABLE edges are emitted when 2+ EquationNodes reference the same VariableNode.
type VariableNode struct {
	// Name is the unique graph key; normalised to snake_case before insertion.
	Name string `json:"name"`
	// Domain is inherited from the first EquationNode that references this variable.
	Domain string `json:"domain,omitempty"`
	// Definition is grounded via NotebookLM → XBRL → Perplexity (Pass 3).
	// Empty when no trusted source returned a result; node has ReviewNeedsGrounding status.
	Definition string `json:"definition,omitempty"`
	// SourceURL must be from the TrustedSources allowlist; empty if untrusted.
	SourceURL string `json:"source_url,omitempty"`
	// XBRLElementID is the SEC/IFRS taxonomy element name if this variable maps to a
	// reporting concept (e.g. "us-gaap:NetIncomeLoss").
	XBRLElementID string `json:"xbrl_element_id,omitempty"`

	ReviewStatus ReviewStatus `json:"review_status"`
	Metadata     Metadata     `json:"metadata"`
}
