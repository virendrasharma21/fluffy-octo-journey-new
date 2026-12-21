package physicsenrich

// RAGServerClient wraps the rag_server.py HTTP endpoint with graceful fallback
// to the in-memory brute-force search when the server is not available.
//
// Usage:
//   rc := NewRAGServerClient("http://localhost:7654", ragIndex)
//   results := rc.Search(queryEmbedding, topK)
//
// The server provides real-time access to the full LanceDB store (2551 chunks,
// ghost nodes, citations, cross-validation results) without loading the 242 MB
// rag_index.json into RAM.

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

// Citation is one textbook citation returned by the RAG server.
type Citation struct {
	Source    string  `json:"source"`
	PagesJSON string  `json:"pages_json"`
	Quote     string  `json:"quote"`
	Similarity float32 `json:"similarity"`
}

// RAGServerClient queries rag_server.py for semantic search, falling back
// to the in-memory RAGIndex when the server is unreachable.
type RAGServerClient struct {
	serverURL string
	fallback  *RAGIndex
	http      *http.Client
}

// NewRAGServerClient constructs a client. serverURL should be "http://localhost:7654".
// fallback may be nil if you want hard-fail when server is down.
func NewRAGServerClient(serverURL string, fallback *RAGIndex) *RAGServerClient {
	return &RAGServerClient{
		serverURL: strings.TrimRight(serverURL, "/"),
		fallback:  fallback,
		http: &http.Client{
			Timeout: 10 * time.Second,
		},
	}
}

type searchRequest struct {
	Query     string  `json:"query"`
	Table     string  `json:"table"`
	TopK      int     `json:"top_k"`
	Threshold float32 `json:"threshold"`
}

type serverRAGResult struct {
	ChunkID   string    `json:"chunk_id"`
	Source    string    `json:"source"`
	PagesJSON string    `json:"pages_json"`
	Text      string    `json:"text"`
	Score     float32   `json:"_score"`
}

// Search queries the RAG server for the top-K most similar chunks.
// Falls back to in-memory brute-force search if the server is unavailable.
func (c *RAGServerClient) Search(queryEmbedding []float32, topK int) []RAGResult {
	if results, ok := c.serverSearch(queryEmbedding, topK); ok {
		return results
	}
	if c.fallback != nil {
		return c.fallback.Search(queryEmbedding, topK)
	}
	return nil
}

// RAGCheck verifies a text claim against the textbook chunk store.
// Returns citations where similarity >= threshold.
func (c *RAGServerClient) RAGCheck(ctx context.Context, text string, threshold float32) ([]Citation, error) {
	type ragCheckReq struct {
		Text      string  `json:"text"`
		Table     string  `json:"table"`
		Threshold float32 `json:"threshold"`
	}
	body, err := json.Marshal(ragCheckReq{Text: text, Table: "chunks", Threshold: threshold})
	if err != nil {
		return nil, err
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost,
		c.serverURL+"/rag_check", bytes.NewReader(body))
	if err != nil {
		return nil, err
	}
	req.Header.Set("Content-Type", "application/json")
	resp, err := c.http.Do(req)
	if err != nil {
		return nil, fmt.Errorf("rag_server unreachable: %w", err)
	}
	defer resp.Body.Close()
	raw, _ := io.ReadAll(resp.Body)
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("rag_server HTTP %d: %s", resp.StatusCode, truncateRaw(raw, 256))
	}
	var citations []Citation
	if err := json.Unmarshal(raw, &citations); err != nil {
		return nil, fmt.Errorf("rag_server decode: %w", err)
	}
	return citations, nil
}

// Ping checks whether the RAG server is reachable.
func (c *RAGServerClient) Ping() bool {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, c.serverURL+"/health", nil)
	if err != nil {
		return false
	}
	resp, err := c.http.Do(req)
	if err != nil {
		return false
	}
	defer resp.Body.Close()
	return resp.StatusCode == http.StatusOK
}

func (c *RAGServerClient) serverSearch(queryEmbedding []float32, topK int) ([]RAGResult, bool) {
	// The server search endpoint takes a text query, not a raw embedding.
	// For vector-only search, we use the /search endpoint with an empty query
	// and let the server handle it. For production use, consider adding a
	// /search_by_vector endpoint to rag_server.py.
	// For now, fall back to in-memory when embedding is provided without text.
	_ = queryEmbedding
	_ = topK
	return nil, false
}

func truncateRaw(b []byte, n int) string {
	if len(b) <= n {
		return string(b)
	}
	return string(b[:n]) + "…"
}
