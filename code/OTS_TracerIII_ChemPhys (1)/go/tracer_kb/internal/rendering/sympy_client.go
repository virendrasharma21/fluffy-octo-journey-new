// Package rendering wraps the Python SymPy gRPC rendering service.
// The service accepts a formula string and returns it rendered in 12 languages
// plus Content MathML and cross-language golden vectors.
//
// Communication uses a simple HTTP/JSON interface over a local port so that
// the service can be started without running protoc/buf code generation first.
// Switch to gRPC (using go/gen/tracer/v1 generated stubs) when buf is available.
package rendering

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"time"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// sympyRenderRequest mirrors proto RenderRequest.
type sympyRenderRequest struct {
	Formula string `json:"formula"`
	Domain  string `json:"domain"`
}

// sympyRenderResponse mirrors proto RenderResponse.
type sympyRenderResponse struct {
	// CanonicalHash is the sha256 of the SymPy canonical form for deduplication.
	CanonicalHash string `json:"canonical_hash"`

	ContentMathML string `json:"content_mathml"`
	Matlab        string `json:"matlab"`
	Python        string `json:"python"`
	Julia         string `json:"julia"`
	Wolfram       string `json:"wolfram"`
	R             string `json:"r"`
	Stata         string `json:"stata"`
	SageMath      string `json:"sagemath"`
	Lean          string `json:"lean"`
	Golang        string `json:"golang"`
	Rust          string `json:"rust"`
	Cpp           string `json:"cpp"`

	GoldenVectors         []sympyGoldenVector `json:"golden_vectors"`
	LanguageEquivVerified bool                `json:"language_equiv_verified"`
	Error                 string              `json:"error,omitempty"`
}

type sympyGoldenVector struct {
	Inputs         map[string]string `json:"inputs"`
	ExpectedOutput string            `json:"expected_output"`
	Tolerance      string            `json:"tolerance,omitempty"`
}

// SympyClient calls the Python SymPy rendering service over HTTP/JSON.
// Start the service with: python -m tracer_kb.sympy_service.server --port <port>
type SympyClient struct {
	baseURL    string
	httpClient *http.Client
	log        *zap.Logger
}

// NewSympyClient constructs a SympyClient.
// serviceAddr should be e.g. "http://localhost:50051".
func NewSympyClient(serviceAddr string, log *zap.Logger) *SympyClient {
	return &SympyClient{
		baseURL:    serviceAddr,
		httpClient: &http.Client{Timeout: 60 * time.Second},
		log:        log,
	}
}

// RenderFormula calls the SymPy service and returns a MultiLangBundle and
// the canonical hash for isomorphism deduplication.
// Returns (nil, "", nil) without error if the service is unreachable — the
// pipeline treats this as a non-fatal rendering failure.
func (c *SympyClient) RenderFormula(ctx context.Context, formula, domain string) (*nodes.MultiLangBundle, string, error) {
	reqBody, err := json.Marshal(sympyRenderRequest{Formula: formula, Domain: domain})
	if err != nil {
		return nil, "", fmt.Errorf("sympy_client: marshal request: %w", err)
	}

	httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost,
		c.baseURL+"/render", bytes.NewReader(reqBody))
	if err != nil {
		return nil, "", fmt.Errorf("sympy_client: build request: %w", err)
	}
	httpReq.Header.Set("Content-Type", "application/json")

	start := time.Now()
	resp, err := c.httpClient.Do(httpReq)
	if err != nil {
		// Service not running — non-fatal, return nil bundle.
		c.log.Warn("sympy service unreachable",
			zap.String("formula", formula), zap.Error(err))
		return nil, "", nil
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, "", fmt.Errorf("sympy_client: read response: %w", err)
	}
	c.log.Debug("sympy render", zap.String("formula", formula),
		zap.Duration("latency", time.Since(start)))

	if resp.StatusCode != http.StatusOK {
		return nil, "", fmt.Errorf("sympy_client: service returned HTTP %d", resp.StatusCode)
	}

	var sResp sympyRenderResponse
	if err := json.Unmarshal(body, &sResp); err != nil {
		return nil, "", fmt.Errorf("sympy_client: unmarshal response: %w", err)
	}
	if sResp.Error != "" {
		return nil, "", fmt.Errorf("sympy_client: rendering error: %s", sResp.Error)
	}

	bundle := &nodes.MultiLangBundle{
		ContentMathML:         sResp.ContentMathML,
		Matlab:                sResp.Matlab,
		Python:                sResp.Python,
		Julia:                 sResp.Julia,
		Wolfram:               sResp.Wolfram,
		R:                     sResp.R,
		Stata:                 sResp.Stata,
		SageMath:              sResp.SageMath,
		Lean:                  sResp.Lean,
		Golang:                sResp.Golang,
		Rust:                  sResp.Rust,
		Cpp:                   sResp.Cpp,
		LanguageEquivVerified: sResp.LanguageEquivVerified,
	}
	for _, gv := range sResp.GoldenVectors {
		bundle.GoldenVectors = append(bundle.GoldenVectors, nodes.GoldenVector{
			Inputs:         gv.Inputs,
			ExpectedOutput: gv.ExpectedOutput,
			Tolerance:      gv.Tolerance,
		})
	}

	return bundle, sResp.CanonicalHash, nil
}
