package enrichment

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"time"

	"go.uber.org/zap"
)

const (
	perplexityEndpoint = "https://api.perplexity.ai/chat/completions"
	// perplexityModel is the current Perplexity model for web-cited search.
	perplexityModel = "sonar-pro"
)

// perplexityRequest is the Perplexity chat completion request body.
// Perplexity uses an OpenAI-compatible chat format with web search built in.
type perplexityRequest struct {
	Model    string       `json:"model"`
	Messages []LLMMessage `json:"messages"`
}

// perplexityResponse is the relevant subset of the Perplexity response.
type perplexityResponse struct {
	Choices []struct {
		Message struct {
			Content string `json:"content"`
		} `json:"message"`
	} `json:"choices"`
	// Citations are returned at the top level by Perplexity.
	Citations []string `json:"citations"`
}

// PerplexityClient calls the Perplexity API for web-cited variable definitions.
// It is a fallback: called only for field slots where NotebookLM returned empty.
// Returned URLs are filtered against TrustedSources before being stored.
type PerplexityClient struct {
	httpClient *http.Client
	cache      *GroundedResultCache
	log        *zap.Logger
}

// NewPerplexityClient constructs a PerplexityClient.
func NewPerplexityClient(cache *GroundedResultCache, log *zap.Logger) *PerplexityClient {
	return &PerplexityClient{
		httpClient: &http.Client{Timeout: 60 * time.Second},
		cache:      cache,
		log:        log,
	}
}

// Search performs a web-cited search for query using the Perplexity API.
// Only URLs from the TrustedSources allowlist are retained in the result.
// Results are cached to avoid redundant calls.
func (p *PerplexityClient) Search(ctx context.Context, query string) (GroundedResult, error) {
	const sourceID = "perplexity"

	if r, ok := p.cache.Get(query, sourceID); ok {
		p.log.Debug("perplexity cache hit", zap.String("query", shorten(query)))
		return r, nil
	}

	apiKey := os.Getenv("PERPLEXITY_API_KEY")
	if apiKey == "" {
		return GroundedResult{}, fmt.Errorf("perplexity: PERPLEXITY_API_KEY is not set")
	}

	reqBody := perplexityRequest{
		Model: perplexityModel,
		Messages: []LLMMessage{
			{
				Role: "system",
				Content: "You are a financial domain expert. Answer concisely and cite authoritative " +
					"sources (regulatory bodies, XBRL taxonomies, academic textbooks). " +
					"Do not speculate; if unsure, say so.",
			},
			{Role: "user", Content: query},
		},
	}

	body, err := json.Marshal(reqBody)
	if err != nil {
		return GroundedResult{}, fmt.Errorf("perplexity: marshal request: %w", err)
	}

	httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost, perplexityEndpoint, bytes.NewReader(body))
	if err != nil {
		return GroundedResult{}, fmt.Errorf("perplexity: build request: %w", err)
	}
	httpReq.Header.Set("Content-Type", "application/json")
	httpReq.Header.Set("Authorization", "Bearer "+apiKey)

	start := time.Now()
	resp, err := p.httpClient.Do(httpReq)
	if err != nil {
		return GroundedResult{}, fmt.Errorf("perplexity: http: %w", err)
	}
	defer resp.Body.Close()

	rawBody, err := io.ReadAll(resp.Body)
	if err != nil {
		return GroundedResult{}, fmt.Errorf("perplexity: read body: %w", err)
	}
	p.log.Debug("perplexity search", zap.String("query", shorten(query)),
		zap.Duration("latency", time.Since(start)), zap.Int("status", resp.StatusCode))

	if resp.StatusCode != http.StatusOK {
		return GroundedResult{}, fmt.Errorf("perplexity: HTTP %d: %s",
			resp.StatusCode, strings.TrimSpace(string(rawBody)))
	}

	var pResp perplexityResponse
	if err := json.Unmarshal(rawBody, &pResp); err != nil {
		return GroundedResult{}, fmt.Errorf("perplexity: unmarshal: %w", err)
	}

	text := ""
	if len(pResp.Choices) > 0 {
		text = pResp.Choices[0].Message.Content
	}

	gr := GroundedResult{
		Text:      text,
		Citations: FilterTrusted(pResp.Citations),
		Source:    sourceID,
	}
	_ = p.cache.Set(query, sourceID, gr)
	return gr, nil
}
