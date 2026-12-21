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
)

// TaskID names a pipeline task so ModelRouter can select the right model.
type TaskID string

const (
	// TaskPass2Parse uses DeepSeek for structural formula extraction.
	TaskPass2Parse TaskID = "PASS2"
	// TaskQ2E uses MiniMax M2.5 for cheap synonym expansion.
	TaskQ2E TaskID = "Q2E"
	// TaskQ2DCoT uses Kimi K2 0905 for Q2D + CoT query rewriting.
	TaskQ2DCoT TaskID = "Q2D_COT"
	// TaskFormat uses GPT-5.4 nano for converting retrieved text to typed JSON.
	TaskFormat TaskID = "FORMAT"
	// TaskSynthesis uses Claude Sonnet 4.6 for semantic enrichment synthesis.
	TaskSynthesis TaskID = "SYNTHESIS"
	// TaskGapFill uses Claude Sonnet 4.6 for Pass 6 narrative gap-filling.
	TaskGapFill TaskID = "GAP_FILL"
	// TaskRubric uses Kimi K2 0905 for binary rubric question generation.
	TaskRubric TaskID = "RUBRIC"
	// TaskVision uses GLM-5V-Turbo for formula image and chart extraction.
	TaskVision TaskID = "VISION"
)

// modelConfig holds the routing parameters for a single task.
type modelConfig struct {
	// Model is the provider-qualified model identifier.
	Model string
	// BaseURL is the OpenAI-compatible API endpoint.
	BaseURL string
	// APIKeyEnv is the environment variable name holding the API key.
	APIKeyEnv string
	// SupportsStructuredOutputs declares whether the model accepts response_format.
	SupportsStructuredOutputs bool
}

// defaultConfigs maps each task to its default model assignment.
// All can be overridden via MODEL_<TASK_ID> environment variables.
var defaultConfigs = map[TaskID]modelConfig{
	TaskPass2Parse: {
		Model:                     "accounts/fireworks/models/deepseek-v3p2",
		BaseURL:                   "https://api.fireworks.ai/inference/v1",
		APIKeyEnv:                 "FIREWORKS_API_KEY",
		SupportsStructuredOutputs: true,
	},
	TaskQ2E: {
		Model:                     "accounts/fireworks/models/minimax-m2p5",
		BaseURL:                   "https://api.fireworks.ai/inference/v1",
		APIKeyEnv:                 "FIREWORKS_API_KEY",
		SupportsStructuredOutputs: true,
	},
	TaskQ2DCoT: {
		Model:                     "accounts/fireworks/models/kimi-k2-instruct-0905",
		BaseURL:                   "https://api.fireworks.ai/inference/v1",
		APIKeyEnv:                 "FIREWORKS_API_KEY",
		SupportsStructuredOutputs: true,
	},
	TaskFormat: {
		Model:                     "gpt-5.4-nano",
		BaseURL:                   "https://api.openai.com/v1",
		APIKeyEnv:                 "OPENAI_API_KEY",
		SupportsStructuredOutputs: true,
	},
	TaskSynthesis: {
		// claude-sonnet-4-5 is the highest-capability Sonnet via Anthropic.
		// We route it through OpenAI-compatible endpoint via OpenRouter for
		// uniform HTTP handling; set SYNTHESIS_USE_ANTHROPIC=true to use
		// the native Anthropic SDK path in semantic.go instead.
		Model:                     "anthropic/claude-sonnet-4-5",
		BaseURL:                   "https://openrouter.ai/api/v1",
		APIKeyEnv:                 "OPENROUTER_API_KEY",
		SupportsStructuredOutputs: false,
	},
	TaskGapFill: {
		Model:                     "anthropic/claude-sonnet-4-5",
		BaseURL:                   "https://openrouter.ai/api/v1",
		APIKeyEnv:                 "OPENROUTER_API_KEY",
		SupportsStructuredOutputs: false,
	},
	TaskRubric: {
		Model:                     "accounts/fireworks/models/kimi-k2-instruct-0905",
		BaseURL:                   "https://api.fireworks.ai/inference/v1",
		APIKeyEnv:                 "FIREWORKS_API_KEY",
		SupportsStructuredOutputs: true,
	},
	TaskVision: {
		Model:                     "z-ai/glm-5v-turbo",
		BaseURL:                   "https://openrouter.ai/api/v1",
		APIKeyEnv:                 "OPENROUTER_API_KEY",
		SupportsStructuredOutputs: false,
	},
}

// LLMMessage is one message in a chat completion request.
type LLMMessage struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

// LLMRequest is the OpenAI-compatible chat completion request body.
type LLMRequest struct {
	Model          string       `json:"model"`
	Messages       []LLMMessage `json:"messages"`
	Temperature    float64      `json:"temperature,omitempty"`
	MaxTokens      int          `json:"max_tokens,omitempty"`
	ResponseFormat *struct {
		Type string `json:"type"`
	} `json:"response_format,omitempty"`
}

// LLMResponse is the subset of the OpenAI chat completion response we use.
type LLMResponse struct {
	Choices []struct {
		Message struct {
			Content string `json:"content"`
		} `json:"message"`
		FinishReason string `json:"finish_reason"`
	} `json:"choices"`
	Usage struct {
		PromptTokens     int `json:"prompt_tokens"`
		CompletionTokens int `json:"completion_tokens"`
	} `json:"usage"`
}

// ModelRouter selects the appropriate model for each pipeline task and executes
// the HTTP call. A single http.Client is shared across all tasks; only the
// base_url and Authorization header change per call.
type ModelRouter struct {
	client  *http.Client
	configs map[TaskID]modelConfig
}

// NewModelRouter constructs a ModelRouter, applying any MODEL_<TASK> env overrides.
func NewModelRouter() *ModelRouter {
	configs := make(map[TaskID]modelConfig, len(defaultConfigs))
	for task, cfg := range defaultConfigs {
		// Apply env override: MODEL_PASS2, MODEL_Q2E, etc.
		if override := os.Getenv("MODEL_" + string(task)); override != "" {
			cfg.Model = override
		}
		configs[task] = cfg
	}
	return &ModelRouter{
		client:  &http.Client{Timeout: 120 * time.Second},
		configs: configs,
	}
}

// Complete sends a chat completion request for the given task and returns
// the assistant's response text.
func (r *ModelRouter) Complete(ctx context.Context, task TaskID, messages []LLMMessage) (string, error) {
	cfg, ok := r.configs[task]
	if !ok {
		return "", fmt.Errorf("model_router: unknown task %q", task)
	}
	apiKey := os.Getenv(cfg.APIKeyEnv)
	if apiKey == "" {
		return "", fmt.Errorf("model_router: env %s is not set for task %s", cfg.APIKeyEnv, task)
	}

	req := LLMRequest{
		Model:       cfg.Model,
		Messages:    messages,
		Temperature: 0.0,  // deterministic for extraction tasks
		MaxTokens:   4096,
	}
	if cfg.SupportsStructuredOutputs {
		req.ResponseFormat = &struct {
			Type string `json:"type"`
		}{Type: "json_object"}
	}

	body, err := json.Marshal(req)
	if err != nil {
		return "", fmt.Errorf("model_router: marshal request: %w", err)
	}

	httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost,
		cfg.BaseURL+"/chat/completions", bytes.NewReader(body))
	if err != nil {
		return "", fmt.Errorf("model_router: build request: %w", err)
	}
	httpReq.Header.Set("Content-Type", "application/json")
	httpReq.Header.Set("Authorization", "Bearer "+apiKey)

	resp, err := r.client.Do(httpReq)
	if err != nil {
		return "", fmt.Errorf("model_router: http %s: %w", cfg.Model, err)
	}
	defer resp.Body.Close()

	rawBody, err := io.ReadAll(resp.Body)
	if err != nil {
		return "", fmt.Errorf("model_router: read response body: %w", err)
	}
	if resp.StatusCode != http.StatusOK {
		return "", fmt.Errorf("model_router: %s returned HTTP %d: %s",
			cfg.Model, resp.StatusCode, strings.TrimSpace(string(rawBody)))
	}

	var llmResp LLMResponse
	if err := json.Unmarshal(rawBody, &llmResp); err != nil {
		return "", fmt.Errorf("model_router: unmarshal response: %w", err)
	}
	if len(llmResp.Choices) == 0 {
		return "", fmt.Errorf("model_router: %s returned no choices", cfg.Model)
	}
	return llmResp.Choices[0].Message.Content, nil
}

// CompleteJSON is like Complete but unmarshals the response into dest.
// Strips markdown code fences (```json ... ```) that some models wrap their output in.
func (r *ModelRouter) CompleteJSON(ctx context.Context, task TaskID, messages []LLMMessage, dest any) error {
	text, err := r.Complete(ctx, task, messages)
	if err != nil {
		return err
	}
	text = stripJSONFences(text)
	if err := json.Unmarshal([]byte(text), dest); err != nil {
		return fmt.Errorf("model_router: unmarshal JSON from %s: %w\nraw: %s", task, err, text)
	}
	return nil
}

// stripJSONFences removes markdown ```json ... ``` wrappers and any trailing
// prose after the closing fence that some models append.
func stripJSONFences(s string) string {
	s = strings.TrimSpace(s)
	if !strings.HasPrefix(s, "```") {
		return s
	}
	// Remove opening fence line (```json, ```JSON, ``` etc.)
	if idx := strings.Index(s, "\n"); idx >= 0 {
		s = s[idx+1:]
	} else {
		return s
	}
	// Remove closing fence and anything after it.
	if idx := strings.LastIndex(s, "```"); idx >= 0 {
		s = s[:idx]
	}
	return strings.TrimSpace(s)
}

// ModelName returns the model identifier currently configured for a task.
// Useful for logging provenance.
func (r *ModelRouter) ModelName(task TaskID) string {
	if cfg, ok := r.configs[task]; ok {
		return cfg.Model
	}
	return "unknown"
}
