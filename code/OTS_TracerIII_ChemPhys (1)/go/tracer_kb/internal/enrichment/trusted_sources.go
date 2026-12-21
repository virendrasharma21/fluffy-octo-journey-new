// Package enrichment implements the multi-pass enrichment pipeline:
// query rewriting, NotebookLM RAG, Perplexity fallback, semantic synthesis,
// and Claude Sonnet 4.6 gap-filling.
package enrichment

import "strings"

// TrustedSources is the allowlist of URL domain prefixes whose definitions
// may be stored in VariableNode.SourceURL and EquationNode provenance fields.
// Any URL not matching this list is discarded; the field is left empty and
// flagged for human review.
//
// Two categories:
//   - Definition authorities: used for VariableNode and TermNode definitions.
//   - Formula authorities: used for EquationNode formula sourcing.
var trustedDomains = []string{
	// XBRL / Regulatory taxonomies
	"xbrl.sec.gov",
	"data.sec.gov",
	"fasb.org",
	"ifrs.org",
	"xbrl.us",
	"sec.gov",
	// Statistical / macro
	"fred.stlouisfed.org",
	"api.stlouisfed.org",
	"sdmx.oecd.org",
	"data.oecd.org",
	"data-api.ecb.europa.eu",
	"data.ecb.europa.eu",
	"bis.org",
	// Pedagogical / academic
	"pages.stern.nyu.edu",   // Damodaran
	"people.stern.nyu.edu",
	// Reference implementations
	"github.com/numpy/numpy-financial",
	"github.com/lballabio/QuantLib",
	"github.com/domokane/FinancePy",
	"github.com/avhz/RustQuant",
	"quantlib.org",
	"numpy.org",
	// Docs
	"docs.sympy.org",
	// NotebookLM (internal source — always trusted)
	"notebooklm.google.com",
}

// IsTrusted returns true when url starts with one of the trusted domain prefixes.
// Both http and https are accepted. The match is prefix-based on the host component.
func IsTrusted(url string) bool {
	// Strip scheme for comparison
	trimmed := url
	for _, scheme := range []string{"https://", "http://"} {
		trimmed = strings.TrimPrefix(trimmed, scheme)
	}
	for _, domain := range trustedDomains {
		// Match on host (domain may be a path prefix like "github.com/numpy/numpy-financial")
		if strings.HasPrefix(trimmed, domain) {
			return true
		}
	}
	return false
}

// FilterTrusted returns only the URLs from candidates that pass IsTrusted.
func FilterTrusted(candidates []string) []string {
	out := make([]string, 0, len(candidates))
	for _, u := range candidates {
		if IsTrusted(u) {
			out = append(out, u)
		}
	}
	return out
}
