package physicsenrich

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"sync"
	"time"
)

const anthropicAPI = "https://api.anthropic.com/v1/messages"

// Client calls the Anthropic Messages API with retries and token accounting.
type Client struct {
	apiKey     string
	model      string
	httpClient *http.Client
	mu         sync.Mutex
	totalIn    int
	totalOut   int
}

// NewClient reads ANTHROPIC_API_KEY and constructs a client with a 120s timeout.
func NewClient(model string) (*Client, error) {
	key := strings.TrimSpace(os.Getenv("ANTHROPIC_API_KEY"))
	if key == "" {
		return nil, fmt.Errorf("enrich: ANTHROPIC_API_KEY is not set")
	}
	if model == "" {
		model = "claude-opus-4-6"
	}
	return &Client{
		apiKey: key,
		model:  model,
		httpClient: &http.Client{
			Timeout: 300 * time.Second, // large batches can take 3-4 min at 16k output tokens
		},
	}, nil
}

type anthropicRequest struct {
	Model     string             `json:"model"`
	MaxTokens int                `json:"max_tokens"`
	System    string             `json:"system"`
	Messages  []anthropicMessage `json:"messages"`
	// NOTE: temperature is intentionally omitted -- opus-4-8 deprecated the
	// `temperature` parameter (HTTP 400). The model default is fine for extraction.
}

type anthropicMessage struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type anthropicResponse struct {
	Content []struct {
		Type string `json:"type"`
		Text string `json:"text"`
	} `json:"content"`
	Usage struct {
		InputTokens  int `json:"input_tokens"`
		OutputTokens int `json:"output_tokens"`
	} `json:"usage"`
	Error *struct {
		Type    string `json:"type"`
		Message string `json:"message"`
	} `json:"error"`
}

// Complete sends one user message and returns assistant text (cleaned).
func (c *Client) Complete(ctx context.Context, system, user string, maxTokens int) (string, error) {
	if maxTokens <= 0 {
		maxTokens = 8192
	}
	body := anthropicRequest{
		Model:     c.model,
		MaxTokens: maxTokens,
		System:    system,
		Messages: []anthropicMessage{
			{Role: "user", Content: user},
		},
	}
	payload, err := json.Marshal(body)
	if err != nil {
		return "", err
	}

	var lastErr error
	for attempt := 0; attempt < 4; attempt++ {
		if attempt > 0 {
			time.Sleep(time.Duration(1<<uint(attempt)) * time.Second) // 2s, 4s, 8s before retries
		}
		req, err := http.NewRequestWithContext(ctx, http.MethodPost, anthropicAPI, bytes.NewReader(payload))
		if err != nil {
			return "", err
		}
		req.Header.Set("x-api-key", c.apiKey)
		req.Header.Set("anthropic-version", "2023-06-01")
		req.Header.Set("content-type", "application/json")

		resp, err := c.httpClient.Do(req)
		if err != nil {
			lastErr = err
			if attempt < 3 {
				continue
			}
			return "", err
		}
		rb, readErr := io.ReadAll(resp.Body)
		resp.Body.Close()
		if readErr != nil {
			lastErr = readErr
			if attempt < 3 {
				continue
			}
			return "", readErr
		}

		code := resp.StatusCode
		if code == http.StatusBadRequest || code == http.StatusUnauthorized {
			return "", fmt.Errorf("anthropic HTTP %d: %s", code, truncate(string(rb), 512))
		}
		if code != http.StatusOK {
			lastErr = fmt.Errorf("anthropic HTTP %d: %s", code, truncate(string(rb), 512))
			if attempt < 3 && shouldRetryHTTP(code) {
				continue
			}
			return "", lastErr
		}

		var ar anthropicResponse
		if err := json.Unmarshal(rb, &ar); err != nil {
			return "", fmt.Errorf("anthropic decode: %w", err)
		}
		if ar.Error != nil {
			return "", fmt.Errorf("anthropic error: %s", ar.Error.Message)
		}
		var text string
		for _, block := range ar.Content {
			if block.Type == "text" {
				text += block.Text
			}
		}
		c.mu.Lock()
		c.totalIn += ar.Usage.InputTokens
		c.totalOut += ar.Usage.OutputTokens
		c.mu.Unlock()

		return cleanJSONResponse(text), nil
	}
	return "", lastErr
}

func shouldRetryHTTP(code int) bool {
	switch code {
	case 429, 500, 502, 503, 529:
		return true
	default:
		return false
	}
}

func truncate(s string, n int) string {
	if len(s) <= n {
		return s
	}
	return s[:n] + "…"
}

// cleanJSONResponse strips BOM, whitespace, and markdown fences.
func cleanJSONResponse(s string) string {
	s = strings.TrimSpace(s)
	if len(s) >= 3 && s[0] == 0xEF && s[1] == 0xBB && s[2] == 0xBF {
		s = s[3:]
		s = strings.TrimSpace(s)
	}
	s = strings.TrimPrefix(s, "```json")
	s = strings.TrimPrefix(s, "```JSON")
	s = strings.TrimPrefix(s, "```")
	s = strings.TrimSpace(s)
	if idx := strings.LastIndex(s, "```"); idx >= 0 {
		s = strings.TrimSpace(s[:idx])
	}
	s = strings.TrimSpace(s)
	return s
}

// TokenUsage returns accumulated input and output token counts.
func (c *Client) TokenUsage() (inputTokens, outputTokens int) {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.totalIn, c.totalOut
}
