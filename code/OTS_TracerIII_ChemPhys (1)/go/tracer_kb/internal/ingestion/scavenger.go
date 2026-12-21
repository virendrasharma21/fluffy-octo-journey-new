package ingestion

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

// RawSource describes one authoritative source location to scavenge from.
type RawSource struct {
	// URI is the source URL (XBRL taxonomy endpoint, GitHub raw URL, etc.).
	URI string `json:"uri"`
	// Domain is the financial domain label (e.g. "Corporate Finance", "Lending").
	Domain string `json:"domain"`
	// SourceType classifies the source for provenance tagging.
	SourceType string `json:"source_type"` // "xbrl" | "github" | "fred" | "user_doc"
}

// RawFragment is one formula or term fragment extracted from a source.
type RawFragment struct {
	// URI is the parent source URI.
	URI string `json:"uri"`
	// Text is the raw text chunk containing a formula or definition.
	Text string `json:"text"`
	// Domain is inherited from RawSource.
	Domain string `json:"domain"`
	// NotebookLMRowContext is optional structured row text (e.g. full CSV row) passed through
	// to EquationNode and prepended to NotebookLM / Perplexity grounding and semantic queries.
	NotebookLMRowContext string `json:"notebooklm_row_context,omitempty"`

	// PreParsed, when non-nil, bypasses Pass 2 (LLM parse) entirely.
	// The loader already extracted formula, variables, domain, etc. from structured source data.
	PreParsed *PreParsedEquation `json:"pre_parsed,omitempty"`
}

// PreParsedEquation holds fully-extracted equation metadata from a structured source
// (e.g. Python docstrings). Pass 2 is skipped when this is present.
type PreParsedEquation struct {
	Name      string            `json:"name"`
	Formula   string            `json:"formula"`
	Variables []string          `json:"variables"`
	VarDescs  map[string]string `json:"var_descs,omitempty"` // name → description
	Domain    string            `json:"domain"`
	SubDomain string            `json:"sub_domain"`
}

// Scavenger discovers raw formula fragments from authoritative financial sources.
// Pass 1 in the pipeline — no LLM involved; HTTP + regex extraction only.
type Scavenger struct {
	client *http.Client
}

// NewScavenger creates a Scavenger with a reasonable HTTP timeout.
func NewScavenger() *Scavenger {
	return &Scavenger{
		client: &http.Client{Timeout: 30 * time.Second},
	}
}

// Scavenge fetches raw fragments from all provided sources.
// Each source type has a dedicated extraction strategy.
func (s *Scavenger) Scavenge(ctx context.Context, sources []RawSource) ([]RawFragment, error) {
	var all []RawFragment
	for _, src := range sources {
		frags, err := s.scavengeOne(ctx, src)
		if err != nil {
			// Non-fatal: log and continue. Partial results are better than nothing.
			_ = err
			continue
		}
		all = append(all, frags...)
	}
	return all, nil
}

func (s *Scavenger) scavengeOne(ctx context.Context, src RawSource) ([]RawFragment, error) {
	switch src.SourceType {
	case "xbrl":
		return s.scavengeXBRL(ctx, src)
	case "github":
		return s.scavengeGitHubRaw(ctx, src)
	case "fred":
		return s.scavengeFRED(ctx, src)
	case "user_doc":
		return s.scavengeHTTP(ctx, src)
	default:
		return s.scavengeHTTP(ctx, src)
	}
}

// scavengeHTTP fetches any HTTP/HTTPS URL and wraps the response body as one fragment.
func (s *Scavenger) scavengeHTTP(ctx context.Context, src RawSource) ([]RawFragment, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, src.URI, nil)
	if err != nil {
		return nil, fmt.Errorf("scavenger: build request %s: %w", src.URI, err)
	}
	req.Header.Set("User-Agent", "tracer-kb/0.1 (+https://github.com/tracer-iii)")

	resp, err := s.client.Do(req)
	if err != nil {
		return nil, fmt.Errorf("scavenger: fetch %s: %w", src.URI, err)
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(io.LimitReader(resp.Body, 1<<20)) // 1 MB max
	if err != nil {
		return nil, fmt.Errorf("scavenger: read %s: %w", src.URI, err)
	}

	return []RawFragment{{URI: src.URI, Text: string(body), Domain: src.Domain}}, nil
}

// scavengeXBRL fetches the XBRL taxonomy element definitions from the SEC EDGAR
// XBRL JSON API and extracts one fragment per concept with a documentation label.
func (s *Scavenger) scavengeXBRL(ctx context.Context, src RawSource) ([]RawFragment, error) {
	// SEC company concept pattern: https://data.sec.gov/api/xbrl/companyconcept/...
	// For taxonomy-level queries we use the labels/references endpoint.
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, src.URI, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("User-Agent", "tracer-kb/0.1 contact@tracer.io")
	resp, err := s.client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(io.LimitReader(resp.Body, 4<<20))
	if err != nil {
		return nil, err
	}

	// Parse JSON response — structure varies by endpoint.
	var raw map[string]any
	if err := json.Unmarshal(body, &raw); err != nil {
		// Fall back to plain text fragment.
		return []RawFragment{{URI: src.URI, Text: string(body), Domain: src.Domain}}, nil
	}

	// Extract any "description" or "documentation" fields.
	var frags []RawFragment
	extractTextFields(raw, src, &frags)
	if len(frags) == 0 {
		frags = []RawFragment{{URI: src.URI, Text: string(body), Domain: src.Domain}}
	}
	return frags, nil
}

// scavengeGitHubRaw fetches raw GitHub file content.
func (s *Scavenger) scavengeGitHubRaw(ctx context.Context, src RawSource) ([]RawFragment, error) {
	// Convert github.com/... URLs to raw.githubusercontent.com/...
	uri := src.URI
	uri = strings.Replace(uri, "https://github.com/", "https://raw.githubusercontent.com/", 1)
	uri = strings.Replace(uri, "/blob/", "/", 1)
	src.URI = uri
	return s.scavengeHTTP(ctx, src)
}

// scavengeFRED fetches FRED series metadata using the FRED REST API.
func (s *Scavenger) scavengeFRED(ctx context.Context, src RawSource) ([]RawFragment, error) {
	return s.scavengeHTTP(ctx, src)
}

// extractTextFields recursively walks a JSON object and appends any
// string values for "description", "documentation", "label", "definition" keys.
func extractTextFields(obj map[string]any, src RawSource, out *[]RawFragment) {
	textKeys := map[string]bool{"description": true, "documentation": true, "label": true, "definition": true}
	for k, v := range obj {
		if textKeys[strings.ToLower(k)] {
			if s, ok := v.(string); ok && s != "" {
				*out = append(*out, RawFragment{URI: src.URI, Text: s, Domain: src.Domain})
			}
		}
		if child, ok := v.(map[string]any); ok {
			extractTextFields(child, src, out)
		}
	}
}
