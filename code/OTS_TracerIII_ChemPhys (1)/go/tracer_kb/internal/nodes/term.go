package nodes

// TermNode represents a financial term definition sourced from KB FinancialType items.
// These are definition nodes, not computation nodes — they carry no formula.
// TERM_CONFLICTS edges are emitted between this node and each entry in DistinguishesFrom.
type TermNode struct {
	// TypeID is the stable graph key (e.g. "gross_profit", "net_income").
	TypeID string `json:"type_id"`
	// DisplayName is the human-readable term label.
	DisplayName string `json:"display_name"`
	// Definition is the grounded authoritative definition.
	// Populated via NotebookLM → FASB/IFRS → XBRL element match (Stage 1).
	Definition string `json:"definition,omitempty"`
	// DistinguishesFrom is the list of term IDs that this term is commonly confused with.
	// Each entry generates a TERM_CONFLICTS edge.
	DistinguishesFrom []string `json:"distinguishes_from,omitempty"`
	// Domain is the financial domain this term belongs to.
	Domain string `json:"domain,omitempty"`
	// XBRLElementID links to the taxonomy element if available.
	XBRLElementID string `json:"xbrl_element_id,omitempty"`
	// FASBReference is the ASC topic/subtopic paragraph (e.g. "ASC 606-10-25").
	FASBReference string `json:"fasb_reference,omitempty"`
	// IFRSReference is the IFRS standard paragraph (e.g. "IFRS 15.31").
	IFRSReference string `json:"ifrs_reference,omitempty"`

	ReviewStatus ReviewStatus `json:"review_status"`
	Metadata     Metadata     `json:"metadata"`
}
