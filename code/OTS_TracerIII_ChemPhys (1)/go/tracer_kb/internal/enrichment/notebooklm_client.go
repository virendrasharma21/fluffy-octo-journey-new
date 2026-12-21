package enrichment

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"
	"time"

	"github.com/mark3labs/mcp-go/client"
	"github.com/mark3labs/mcp-go/mcp"
	"go.uber.org/zap"
	"golang.org/x/time/rate"
)

// NotebookLMClient wraps the jacob-bd notebooklm-mcp-cli MCP server via stdio.
// It exposes two operations:
//   - Query: single cached lookup, used for variable grounding.
//   - BatchQuery: all semantic fields for one equation in one MCP call.
//
// The rate.Limiter is a courtesy throttle for NotebookLM Ultra (default: uncapped).
// Set NOTEBOOKLM_RPS env var to a positive float to impose a limit.
type NotebookLMClient struct {
	mcpClient  *client.Client
	notebookID string
	cache      *GroundedResultCache
	limiter    *rate.Limiter
	log        *zap.Logger
}

// NewNotebookLMClient starts the jacob-bd MCP server subprocess and connects to it.
// notebookID is the NotebookLM notebook ID (b4558f75-10ee-4525-8c16-1f9dd15cf210).
// configPath is the path to notebooklm-config.json.
// rps controls the courtesy throttle; 0 means uncapped.
func NewNotebookLMClient(
	ctx context.Context,
	notebookID string,
	configPath string,
	cache *GroundedResultCache,
	rps float64,
	log *zap.Logger,
) (*NotebookLMClient, error) {
	exe, prefixArgs, err := ResolveNotebookLMMCPExecutable()
	if err != nil {
		return nil, fmt.Errorf("notebooklm: %w", err)
	}
	args := append(append([]string{}, prefixArgs...), "--transport", "stdio")
	mcpCli, err := client.NewStdioMCPClient(exe, nil, args...)
	if err != nil {
		return nil, fmt.Errorf("notebooklm: start MCP server: %w", err)
	}

	// Initialise the MCP session.
	initReq := mcp.InitializeRequest{}
	initReq.Params.ProtocolVersion = mcp.LATEST_PROTOCOL_VERSION
	initReq.Params.ClientInfo = mcp.Implementation{Name: "tracer-kb", Version: "0.1.0"}
	if _, err := mcpCli.Initialize(ctx, initReq); err != nil {
		mcpCli.Close()
		return nil, fmt.Errorf("notebooklm: MCP initialize: %w", err)
	}

	var lim *rate.Limiter
	if rps > 0 {
		lim = rate.NewLimiter(rate.Limit(rps), 1)
	} else {
		// Effectively uncapped.
		lim = rate.NewLimiter(rate.Inf, 0)
	}

	return &NotebookLMClient{
		mcpClient:  mcpCli,
		notebookID: notebookID,
		cache:      cache,
		limiter:    lim,
		log:        log,
	}, nil
}

// Query sends a single question to the notebook and returns the result.
// Results are read from and written to the cache — repeated questions for the
// same query string are served locally.
func (c *NotebookLMClient) Query(ctx context.Context, query string) (GroundedResult, error) {
	// Check cache first.
	if r, ok := c.cache.Get(query, c.notebookID); ok {
		c.log.Debug("notebooklm cache hit", zap.String("query", shorten(query)))
		return r, nil
	}

	if err := c.limiter.Wait(ctx); err != nil {
		return GroundedResult{}, fmt.Errorf("notebooklm: rate limiter: %w", err)
	}

	start := time.Now()
	result, err := c.callTool(ctx, "notebook_query", map[string]any{
		"notebook_id": c.notebookID,
		"query":       query,
	})
	if err != nil {
		// Try refresh_auth on auth errors, then retry once.
		if isAuthError(err) {
			c.log.Warn("notebooklm auth expired, refreshing", zap.Error(err))
			if _, refreshErr := c.callTool(ctx, "refresh_auth", nil); refreshErr != nil {
				return GroundedResult{}, fmt.Errorf("notebooklm: refresh_auth: %w", refreshErr)
			}
			result, err = c.callTool(ctx, "notebook_query", map[string]any{
				"notebook_id": c.notebookID,
				"query":       query,
			})
			if err != nil {
				return GroundedResult{}, fmt.Errorf("notebooklm: query after re-auth: %w", err)
			}
		} else {
			return GroundedResult{}, fmt.Errorf("notebooklm: query: %w", err)
		}
	}
	c.log.Debug("notebooklm query", zap.String("query", shorten(query)),
		zap.Duration("latency", time.Since(start)))

	gr := parseQueryResult(result)
	_ = c.cache.Set(query, c.notebookID, gr)
	return gr, nil
}

// BatchQuery issues one notebook_query per uncached slot. The notebooklm-mcp-cli server
// (v0.3.x) does not support a batch tool — each query is a separate MCP round-trip.
// Results are cache-checked first and cache-written after each call.
func (c *NotebookLMClient) BatchQuery(ctx context.Context, queries []string) ([]GroundedResult, error) {
	results := make([]GroundedResult, len(queries))
	for i, q := range queries {
		if r, ok := c.cache.Get(q, c.notebookID); ok {
			results[i] = r
			continue
		}
		r, err := c.Query(ctx, q)
		if err != nil {
			c.log.Warn("batch slot query failed", zap.Int("slot", i), zap.Error(err))
			continue
		}
		results[i] = r
	}
	return results, nil
}

// Close shuts down the MCP subprocess.
func (c *NotebookLMClient) Close() {
	if c.mcpClient != nil {
		c.mcpClient.Close()
	}
}

// callTool sends a tool call to the MCP server and returns the raw content string.
func (c *NotebookLMClient) callTool(ctx context.Context, toolName string, args map[string]any) (string, error) {
	req := mcp.CallToolRequest{}
	req.Params.Name = toolName
	if args != nil {
		req.Params.Arguments = args
	}
	resp, err := c.mcpClient.CallTool(ctx, req)
	if err != nil {
		return "", err
	}
	if resp.IsError {
		msg := "tool error"
		if len(resp.Content) > 0 {
			if tc, ok := resp.Content[0].(mcp.TextContent); ok {
				msg = tc.Text
			}
		}
		return "", fmt.Errorf("MCP tool %q: %s", toolName, msg)
	}
	if len(resp.Content) == 0 {
		return "", nil
	}
	if tc, ok := resp.Content[0].(mcp.TextContent); ok {
		return tc.Text, nil
	}
	return "", nil
}

// parseQueryResult converts the raw MCP tool response into a GroundedResult.
//
// The notebooklm-mcp-cli v0.3.x response shape is:
//
//	{"status":"success","value":{"answer":"...","conversation_id":"...","sources_used":[...]}}
//
// Or on error:
//
//	{"status":"error","error":"..."}
func parseQueryResult(raw string) GroundedResult {
	if raw == "" {
		return GroundedResult{Source: "notebooklm"}
	}

	// Primary shape: {"status":"success","value":{"answer":"..."}}
	var v03 struct {
		Status string `json:"status"`
		Error  string `json:"error"`
		Value  struct {
			Answer         string   `json:"answer"`
			ConversationID string   `json:"conversation_id"`
			SourcesUsed    []string `json:"sources_used"`
		} `json:"value"`
	}
	if err := json.Unmarshal([]byte(raw), &v03); err == nil {
		if v03.Status == "error" {
			return GroundedResult{Source: "notebooklm"}
		}
		if v03.Value.Answer != "" {
			return GroundedResult{
				Text:      v03.Value.Answer,
				Citations: FilterTrusted(v03.Value.SourcesUsed),
				Source:    "notebooklm",
			}
		}
	}

	// Fallback: flat {"answer":"..."} or {"text":"..."}
	var flat struct {
		Text      string   `json:"text"`
		Answer    string   `json:"answer"`
		Citations []string `json:"citations"`
		Sources   []string `json:"sources"`
	}
	if err := json.Unmarshal([]byte(raw), &flat); err == nil {
		text := flat.Text
		if text == "" {
			text = flat.Answer
		}
		if text != "" {
			cits := append(flat.Citations, flat.Sources...)
			return GroundedResult{Text: text, Citations: FilterTrusted(cits), Source: "notebooklm"}
		}
	}

	// Plain text fallback.
	return GroundedResult{Text: strings.TrimSpace(raw), Source: "notebooklm"}
}

// isAuthError returns true when the error message indicates an expired session.
func isAuthError(err error) bool {
	if err == nil {
		return false
	}
	msg := strings.ToLower(err.Error())
	return strings.Contains(msg, "auth") || strings.Contains(msg, "login") ||
		strings.Contains(msg, "unauthorized") || strings.Contains(msg, "401")
}

// shorten truncates a string to 60 chars for log messages.
func shorten(s string) string {
	if len(s) <= 60 {
		return s
	}
	return s[:57] + "..."
}
