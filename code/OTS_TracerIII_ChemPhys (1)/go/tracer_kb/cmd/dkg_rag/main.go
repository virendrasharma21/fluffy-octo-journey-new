// dkg_rag — high-throughput RAG + LLM fan-out service for the DKG enrichment loop.
//
// Takes batches of retrieval and LLM jobs from the Python enrichment loop,
// fans them out concurrently, and returns all results in a single response.
//
// PRIMARY MODEL: google/gemini-2.5-flash via direct Gemini API.
// Fallback: OpenRouter (same model string accepted).
//
// Endpoints:
//   POST /llm/batch      — parallel LLM completions (primary enrichment path)
//   POST /rag/batch      — parallel RAG retrievals via Python sidecar
//   POST /embed/batch    — pass-through to sidecar /embed
//   GET  /health         — liveness + rate-limit headroom + cost ledger
//   GET  /stats          — cumulative counters
//   POST /budget/reset   — reset in-memory ledger
//   POST /circuit/reset  — manually reset the circuit breaker
//
// Recommended launch for production enrichment:
//   go run ./tracer_kb/cmd/dkg_rag \
//       --workers 100 \
//       --rpm-llm 300 \
//       --budget-usd 10000 \
//       --port 8788
//
// Flags:
//   --port                HTTP listen port (default 8788)
//   --sidecar             Python retriever sidecar URL (default http://127.0.0.1:8790)
//   --workers             Max concurrent LLM jobs per batch (default 100)
//   --rpm-retrieve        Max retrieve calls per minute (default 60)
//   --rpm-llm             Max LLM calls per minute (default 300)
//   --budget-usd          Session cost cap in USD (default 10000)
//   --log                 NDJSON job log path

package main

import (
	"bytes"
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

// -----------------------------------------------------------------------------
// Types
// -----------------------------------------------------------------------------

type RAGJob struct {
	JobID     string   `json:"job_id"`
	NodeID    string   `json:"node_id"`
	Field     string   `json:"field"`
	Query     string   `json:"query,omitempty"`
	Queries   []string `json:"queries,omitempty"`
	TopK      int      `json:"top_k,omitempty"`
	Tier      string   `json:"tier,omitempty"`   // "B" or "C"
	Rerank    bool     `json:"rerank,omitempty"`
	ChunkType string   `json:"chunk_type,omitempty"`
}

type RAGBatchRequest struct {
	Jobs []RAGJob `json:"jobs"`
}

type Hit struct {
	ChunkID    string   `json:"chunk_id"`
	Source     string   `json:"source"`
	Pages      []int    `json:"pages"`
	Text       string   `json:"text"`
	ParentText string   `json:"parent_text,omitempty"`
	ChunkType  string   `json:"chunk_type,omitempty"`
	Citation   string   `json:"citation,omitempty"`
	Score      float64  `json:"score"`
}

type RAGJobResult struct {
	JobID     string `json:"job_id"`
	NodeID    string `json:"node_id"`
	Field     string `json:"field"`
	Hits      []Hit  `json:"hits"`
	WallMS    float64 `json:"wall_ms"`
	CostUSD   float64 `json:"cost_usd_est"`
	Error     string `json:"error,omitempty"`
}

type RAGBatchResponse struct {
	Results       []RAGJobResult `json:"results"`
	TotalWallMS   float64        `json:"total_wall_ms"`
	TotalCostUSD  float64        `json:"total_cost_usd_est"`
	BudgetRemaining float64      `json:"budget_remaining_usd"`
	CircuitOpen   bool           `json:"circuit_open"`
}

type sidecarRetrieveRequest struct {
	Query     string `json:"query"`
	TopK      int    `json:"top_k"`
	Tier      string `json:"tier"`
	Rerank    bool   `json:"rerank"`
	ChunkType string `json:"chunk_type,omitempty"`
}

type sidecarRetrieveResponse struct {
	Hits       []Hit   `json:"hits"`
	CostUSDEst float64 `json:"cost_usd_est"`
	WallMS     float64 `json:"wall_ms"`
}

type EmbedBatchRequest struct {
	Texts  []string `json:"texts"`
	Prefix string   `json:"prefix"`
}

type EmbedBatchResponse struct {
	Embeddings [][]float64 `json:"embeddings"`
	CostUSDEst float64     `json:"cost_usd_est"`
	WallMS     float64     `json:"wall_ms"`
}

// -----------------------------------------------------------------------------
// LLM batch types
//
// Provider routing:
//   model prefix "google/"  → Gemini API  (GOOGLE_GEMINI_API_KEY)
//   everything else          → Anthropic   (ANTHROPIC_API_KEY)
// -----------------------------------------------------------------------------

type LLMMessage struct {
	Role    string `json:"role"`    // "user" | "assistant"
	Content string `json:"content"`
}

type LLMJob struct {
	JobID       string       `json:"job_id"`
	NodeID      string       `json:"node_id"`
	Field       string       `json:"field"`
	Messages    []LLMMessage `json:"messages"`
	Model       string       `json:"model"`       // e.g. "google/gemini-2.5-flash" or "anthropic/claude-sonnet-4-6"
	Temperature float64      `json:"temperature"`
	MaxTokens   int          `json:"max_tokens"`
	JSONMode    bool         `json:"json_mode"`
	System      string       `json:"system,omitempty"`
}

type LLMBatchRequest struct {
	Jobs []LLMJob `json:"jobs"`
}

type LLMJobResult struct {
	JobID        string  `json:"job_id"`
	NodeID       string  `json:"node_id"`
	Field        string  `json:"field"`
	Text         string  `json:"text"`
	InputTokens  int     `json:"input_tokens"`
	OutputTokens int     `json:"output_tokens"`
	CostUSD      float64 `json:"cost_usd"`
	WallMS       float64 `json:"wall_ms"`
	Error        string  `json:"error,omitempty"`
}

type LLMBatchResponse struct {
	Results         []LLMJobResult `json:"results"`
	TotalWallMS     float64        `json:"total_wall_ms"`
	TotalCostUSD    float64        `json:"total_cost_usd"`
	BudgetRemaining float64        `json:"budget_remaining_usd"`
}

// Anthropic API shapes
type anthropicRequest struct {
	Model     string            `json:"model"`
	MaxTokens int               `json:"max_tokens"`
	System    string            `json:"system,omitempty"`
	Messages  []LLMMessage      `json:"messages"`
	Temperature float64         `json:"temperature"`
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
	} `json:"error,omitempty"`
}

// Gemini API shapes (generateContent)
type geminiPart struct {
	Text string `json:"text"`
}

type geminiContent struct {
	Role  string       `json:"role"`
	Parts []geminiPart `json:"parts"`
}

type geminiRequest struct {
	Contents         []geminiContent        `json:"contents"`
	SystemInstruction *geminiContent        `json:"system_instruction,omitempty"`
	GenerationConfig  map[string]interface{} `json:"generationConfig,omitempty"`
}

type geminiResponse struct {
	Candidates []struct {
		Content struct {
			Parts []geminiPart `json:"parts"`
		} `json:"content"`
	} `json:"candidates"`
	UsageMetadata struct {
		PromptTokenCount     int `json:"promptTokenCount"`
		CandidatesTokenCount int `json:"candidatesTokenCount"`
	} `json:"usageMetadata"`
	Error *struct {
		Code    int    `json:"code"`
		Message string `json:"message"`
	} `json:"error,omitempty"`
}

// Cost tables (USD per 1M tokens, input/output)
// Gemini 2.5 Flash: $0.15/$0.60  (non-thinking)
// Claude Sonnet 4.6: $3/$15
// Claude Opus 4.6:   $15/$75
var llmCostTable = []struct {
	prefix  string
	inputM  float64
	outputM float64
}{
	{"google/gemini-2.5-flash", 0.15, 0.60},
	{"google/gemini-2.0-flash", 0.10, 0.40},
	{"google/", 0.15, 0.60},
	{"accounts/fireworks", 0.90, 2.40},
	{"anthropic/claude-opus", 15.0, 75.0},
	{"anthropic/claude-sonnet", 3.0, 15.0},
	{"anthropic/claude-haiku", 0.25, 1.25},
	{"anthropic/", 3.0, 15.0},
}

func estimateLLMCost(model string, inTok, outTok int) float64 {
	for _, r := range llmCostTable {
		if len(model) >= len(r.prefix) && model[:len(r.prefix)] == r.prefix {
			return float64(inTok)*r.inputM/1e6 + float64(outTok)*r.outputM/1e6
		}
	}
	return float64(inTok)*3.0/1e6 + float64(outTok)*15.0/1e6
}

// -----------------------------------------------------------------------------
// Rate limiter (token bucket per upstream)
// -----------------------------------------------------------------------------

type tokenBucket struct {
	tokens chan struct{}
}

func newTokenBucket(capacity int, refillInterval time.Duration) *tokenBucket {
	b := &tokenBucket{tokens: make(chan struct{}, capacity)}
	for i := 0; i < capacity; i++ {
		b.tokens <- struct{}{}
	}
	go func() {
		t := time.NewTicker(refillInterval)
		defer t.Stop()
		for range t.C {
			select {
			case b.tokens <- struct{}{}:
			default:
				// bucket full
			}
		}
	}()
	return b
}

func (b *tokenBucket) take(ctx context.Context) error {
	select {
	case <-b.tokens:
		return nil
	case <-ctx.Done():
		return ctx.Err()
	}
}

func (b *tokenBucket) available() int {
	return len(b.tokens)
}

// -----------------------------------------------------------------------------
// Service state
// -----------------------------------------------------------------------------

type Service struct {
	sidecarURL string

	workers int

	retrieveLimiter *tokenBucket
	embedLimiter    *tokenBucket
	llmLimiter      *tokenBucket // shared across Anthropic + Gemini calls

	budgetUSD            float64
	costLedgerCentsMicro atomic.Int64 // cost in micro-cents (1e-8 USD) for atomic math

	// API keys
	anthropicKey  string
	geminiKey     string   // AI Studio free key
	vertexKey     string   // Vertex AI Express key (higher quota, same response format)
	openrouterKey string
	fireworksKey  string

	// Circuit breaker
	circuitFails atomic.Int64
	circuitOpen  atomic.Bool

	// Cumulative counters
	retrieveCallsTotal atomic.Int64
	embedCallsTotal    atomic.Int64
	llmCallsTotal      atomic.Int64

	// NDJSON log
	logPath string
	logMu   sync.Mutex
	logFile *os.File

	startedAt time.Time
}

const costScale = 1e8 // multiplier to store USD in int64 without FP rounding

func (s *Service) addCostUSD(c float64) {
	s.costLedgerCentsMicro.Add(int64(c * costScale))
}

func (s *Service) ledgerUSD() float64 {
	return float64(s.costLedgerCentsMicro.Load()) / costScale
}

func (s *Service) budgetRemainingUSD() float64 {
	return s.budgetUSD - s.ledgerUSD()
}

func (s *Service) budgetExceeded() bool {
	return s.ledgerUSD() >= s.budgetUSD
}

func (s *Service) recordCircuitFailure() {
	n := s.circuitFails.Add(1)
	if n >= 3 {
		s.circuitOpen.Store(true)
	}
}

func (s *Service) resetCircuit() {
	s.circuitFails.Store(0)
	s.circuitOpen.Store(false)
}

func (s *Service) appendLog(entry map[string]any) {
	s.logMu.Lock()
	defer s.logMu.Unlock()
	if s.logFile == nil {
		return
	}
	enc := json.NewEncoder(s.logFile)
	_ = enc.Encode(entry)
}

// -----------------------------------------------------------------------------
// Sidecar HTTP client
// -----------------------------------------------------------------------------

var sidecarClient = &http.Client{Timeout: 120 * time.Second}

func (s *Service) callSidecarRetrieve(ctx context.Context, req sidecarRetrieveRequest) (*sidecarRetrieveResponse, error) {
	buf, err := json.Marshal(req)
	if err != nil {
		return nil, err
	}
	httpReq, err := http.NewRequestWithContext(
		ctx, http.MethodPost, s.sidecarURL+"/retrieve", bytes.NewReader(buf),
	)
	if err != nil {
		return nil, err
	}
	httpReq.Header.Set("Content-Type", "application/json")
	resp, err := sidecarClient.Do(httpReq)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, err
	}
	if resp.StatusCode >= 500 {
		s.recordCircuitFailure()
		return nil, fmt.Errorf("sidecar 5xx: %s", string(body))
	}
	if resp.StatusCode >= 400 {
		return nil, fmt.Errorf("sidecar %d: %s", resp.StatusCode, string(body))
	}
	var out sidecarRetrieveResponse
	if err := json.Unmarshal(body, &out); err != nil {
		return nil, err
	}
	return &out, nil
}

func (s *Service) callSidecarEmbed(ctx context.Context, req EmbedBatchRequest) (*EmbedBatchResponse, error) {
	buf, err := json.Marshal(req)
	if err != nil {
		return nil, err
	}
	httpReq, err := http.NewRequestWithContext(
		ctx, http.MethodPost, s.sidecarURL+"/embed", bytes.NewReader(buf),
	)
	if err != nil {
		return nil, err
	}
	httpReq.Header.Set("Content-Type", "application/json")
	resp, err := sidecarClient.Do(httpReq)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, err
	}
	if resp.StatusCode >= 500 {
		s.recordCircuitFailure()
		return nil, fmt.Errorf("sidecar embed 5xx: %s", string(body))
	}
	if resp.StatusCode >= 400 {
		return nil, fmt.Errorf("sidecar embed %d: %s", resp.StatusCode, string(body))
	}
	var out EmbedBatchResponse
	if err := json.Unmarshal(body, &out); err != nil {
		return nil, err
	}
	return &out, nil
}

// -----------------------------------------------------------------------------
// LLM callers
// -----------------------------------------------------------------------------

var llmClient = &http.Client{Timeout: 180 * time.Second}

// callAnthropic sends one chat completion to the Anthropic Messages API.
// model should be the bare model ID e.g. "claude-sonnet-4-6" (prefix stripped).
func (s *Service) callAnthropic(ctx context.Context, job LLMJob) (string, int, int, error) {
	modelID := job.Model
	if len(modelID) > 10 && modelID[:10] == "anthropic/" {
		modelID = modelID[10:]
	}

	reqBody := anthropicRequest{
		Model:       modelID,
		MaxTokens:   job.MaxTokens,
		Messages:    job.Messages,
		Temperature: job.Temperature,
	}
	if job.System != "" {
		reqBody.System = job.System
	}
	if job.JSONMode {
		// Prepend JSON instruction to system
		jsonInstr := "Respond ONLY with valid JSON. No markdown fences, no prose outside the JSON object."
		if reqBody.System != "" {
			reqBody.System = reqBody.System + "\n\n" + jsonInstr
		} else {
			reqBody.System = jsonInstr
		}
	}

	buf, err := json.Marshal(reqBody)
	if err != nil {
		return "", 0, 0, err
	}

	for attempt := 0; attempt < 3; attempt++ {
		req, err := http.NewRequestWithContext(ctx, http.MethodPost,
			"https://api.anthropic.com/v1/messages", bytes.NewReader(buf))
		if err != nil {
			return "", 0, 0, err
		}
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("x-api-key", s.anthropicKey)
		req.Header.Set("anthropic-version", "2023-06-01")

		resp, err := llmClient.Do(req)
		if err != nil {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt)) * time.Second)
				continue
			}
			return "", 0, 0, err
		}
		body, _ := io.ReadAll(resp.Body)
		resp.Body.Close()

		if resp.StatusCode == 429 || resp.StatusCode >= 500 {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt+1)) * time.Second)
				continue
			}
			return "", 0, 0, fmt.Errorf("anthropic HTTP %d: %s", resp.StatusCode, string(body)[:200])
		}
		if resp.StatusCode >= 400 {
			return "", 0, 0, fmt.Errorf("anthropic HTTP %d: %s", resp.StatusCode, string(body)[:400])
		}

		var out anthropicResponse
		if err := json.Unmarshal(body, &out); err != nil {
			return "", 0, 0, fmt.Errorf("anthropic parse: %w", err)
		}
		if out.Error != nil {
			return "", 0, 0, fmt.Errorf("anthropic error: %s", out.Error.Message)
		}
		text := ""
		for _, block := range out.Content {
			if block.Type == "text" {
				text += block.Text
			}
		}
		return text, out.Usage.InputTokens, out.Usage.OutputTokens, nil
	}
	return "", 0, 0, fmt.Errorf("anthropic: exhausted retries")
}

// callGemini sends one chat completion to the Gemini generateContent API.
// model should be the bare model ID e.g. "gemini-2.5-flash" (prefix stripped).
func (s *Service) callGemini(ctx context.Context, job LLMJob) (string, int, int, error) {
	modelID := job.Model
	if len(modelID) > 7 && modelID[:7] == "google/" {
		modelID = modelID[7:]
	}

	// Build contents from messages
	var contents []geminiContent
	for _, m := range job.Messages {
		role := m.Role
		if role == "assistant" {
			role = "model"
		}
		contents = append(contents, geminiContent{
			Role:  role,
			Parts: []geminiPart{{Text: m.Content}},
		})
	}

	reqBody := geminiRequest{Contents: contents}

	// System instruction
	sysText := job.System
	if job.JSONMode {
		jsonInstr := "Respond ONLY with valid JSON. No markdown fences, no prose outside the JSON object."
		if sysText != "" {
			sysText = sysText + "\n\n" + jsonInstr
		} else {
			sysText = jsonInstr
		}
	}
	if sysText != "" {
		reqBody.SystemInstruction = &geminiContent{
			Parts: []geminiPart{{Text: sysText}},
		}
	}

	reqBody.GenerationConfig = map[string]interface{}{
		"temperature":     job.Temperature,
		"maxOutputTokens": job.MaxTokens,
		"seed":            42,
	}
	if job.JSONMode {
		reqBody.GenerationConfig["responseMimeType"] = "application/json"
	}

	buf, err := json.Marshal(reqBody)
	if err != nil {
		return "", 0, 0, err
	}

	url := fmt.Sprintf(
		"https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s",
		modelID, s.geminiKey,
	)

	for attempt := 0; attempt < 3; attempt++ {
		req, err := http.NewRequestWithContext(ctx, http.MethodPost, url, bytes.NewReader(buf))
		if err != nil {
			return "", 0, 0, err
		}
		req.Header.Set("Content-Type", "application/json")

		resp, err := llmClient.Do(req)
		if err != nil {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt)) * time.Second)
				continue
			}
			return "", 0, 0, err
		}
		body, _ := io.ReadAll(resp.Body)
		resp.Body.Close()

		if resp.StatusCode == 429 || resp.StatusCode >= 500 {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt+1)) * time.Second)
				continue
			}
			return "", 0, 0, fmt.Errorf("gemini HTTP %d: %s", resp.StatusCode, string(body)[:200])
		}
		if resp.StatusCode >= 400 {
			return "", 0, 0, fmt.Errorf("gemini HTTP %d: %s", resp.StatusCode, string(body)[:400])
		}

		var out geminiResponse
		if err := json.Unmarshal(body, &out); err != nil {
			return "", 0, 0, fmt.Errorf("gemini parse: %w", err)
		}
		if out.Error != nil {
			return "", 0, 0, fmt.Errorf("gemini error %d: %s", out.Error.Code, out.Error.Message)
		}
		text := ""
		if len(out.Candidates) > 0 {
			for _, p := range out.Candidates[0].Content.Parts {
				text += p.Text
			}
		}
		inTok := out.UsageMetadata.PromptTokenCount
		outTok := out.UsageMetadata.CandidatesTokenCount
		return text, inTok, outTok, nil
	}
	return "", 0, 0, fmt.Errorf("gemini: exhausted retries")
}

// callOpenRouter sends via OpenRouter's OpenAI-compatible chat endpoint.
// Accepts any model string OpenRouter supports (e.g. "anthropic/claude-sonnet-4-6").
func (s *Service) callOpenRouter(ctx context.Context, job LLMJob) (string, int, int, error) {
	type orMessage struct {
		Role    string `json:"role"`
		Content string `json:"content"`
	}
	type orRequest struct {
		Model          string      `json:"model"`
		Messages       []orMessage `json:"messages"`
		Temperature    float64     `json:"temperature"`
		MaxTokens      int         `json:"max_tokens"`
		ResponseFormat *struct {
			Type string `json:"type"`
		} `json:"response_format,omitempty"`
	}

	var msgs []orMessage
	if job.System != "" {
		sysText := job.System
		if job.JSONMode {
			sysText += "\n\nRespond ONLY with valid JSON. No markdown fences."
		}
		msgs = append(msgs, orMessage{Role: "system", Content: sysText})
	} else if job.JSONMode {
		msgs = append(msgs, orMessage{Role: "system", Content: "Respond ONLY with valid JSON. No markdown fences."})
	}
	for _, m := range job.Messages {
		msgs = append(msgs, orMessage{Role: m.Role, Content: m.Content})
	}

	reqBody := orRequest{
		Model:       job.Model,
		Messages:    msgs,
		Temperature: job.Temperature,
		MaxTokens:   job.MaxTokens,
	}
	if job.JSONMode {
		reqBody.ResponseFormat = &struct {
			Type string `json:"type"`
		}{Type: "json_object"}
	}

	buf, err := json.Marshal(reqBody)
	if err != nil {
		return "", 0, 0, err
	}

	for attempt := 0; attempt < 3; attempt++ {
		req, err := http.NewRequestWithContext(ctx, http.MethodPost,
			"https://openrouter.ai/api/v1/chat/completions", bytes.NewReader(buf))
		if err != nil {
			return "", 0, 0, err
		}
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Authorization", "Bearer "+s.openrouterKey)
		req.Header.Set("HTTP-Referer", "https://github.com/tracer-iii")
		req.Header.Set("X-Title", "Tracer III DKG Enrichment")

		resp, err := llmClient.Do(req)
		if err != nil {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt)) * time.Second)
				continue
			}
			return "", 0, 0, err
		}
		body, _ := io.ReadAll(resp.Body)
		resp.Body.Close()

		if resp.StatusCode == 429 || resp.StatusCode >= 500 {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt+1)) * time.Second)
				continue
			}
			return "", 0, 0, fmt.Errorf("openrouter HTTP %d: %s", resp.StatusCode, string(body)[:200])
		}
		if resp.StatusCode >= 400 {
			return "", 0, 0, fmt.Errorf("openrouter HTTP %d: %s", resp.StatusCode, string(body)[:400])
		}

		var out struct {
			Choices []struct {
				Message struct {
					Content string `json:"content"`
				} `json:"message"`
			} `json:"choices"`
			Usage struct {
				PromptTokens     int `json:"prompt_tokens"`
				CompletionTokens int `json:"completion_tokens"`
			} `json:"usage"`
		}
		if err := json.Unmarshal(body, &out); err != nil {
			return "", 0, 0, fmt.Errorf("openrouter parse: %w", err)
		}
		if len(out.Choices) == 0 {
			return "", 0, 0, fmt.Errorf("openrouter: no choices in response")
		}
		return out.Choices[0].Message.Content, out.Usage.PromptTokens, out.Usage.CompletionTokens, nil
	}
	return "", 0, 0, fmt.Errorf("openrouter: exhausted retries")
}

// callFireworks sends a request to the Fireworks AI API (OpenAI compatible).
func (s *Service) callFireworks(ctx context.Context, job LLMJob) (string, int, int, error) {
	type fwMessage struct {
		Role    string `json:"role"`
		Content string `json:"content"`
	}
	type fwRequest struct {
		Model          string      `json:"model"`
		Messages       []fwMessage `json:"messages"`
		Temperature    float64     `json:"temperature"`
		MaxTokens      int         `json:"max_tokens"`
		ResponseFormat *struct {
			Type string `json:"type"`
		} `json:"response_format,omitempty"`
	}

	var msgs []fwMessage
	if job.System != "" {
		sysText := job.System
		if job.JSONMode {
			sysText += "\n\nRespond ONLY with valid JSON. No markdown fences."
		}
		msgs = append(msgs, fwMessage{Role: "system", Content: sysText})
	} else if job.JSONMode {
		msgs = append(msgs, fwMessage{Role: "system", Content: "Respond ONLY with valid JSON. No markdown fences."})
	}
	for _, m := range job.Messages {
		msgs = append(msgs, fwMessage{Role: m.Role, Content: m.Content})
	}

	reqBody := fwRequest{
		Model:       job.Model,
		Messages:    msgs,
		Temperature: job.Temperature,
		MaxTokens:   job.MaxTokens,
	}
	if job.JSONMode {
		reqBody.ResponseFormat = &struct {
			Type string `json:"type"`
		}{Type: "json_object"}
	}

	buf, err := json.Marshal(reqBody)
	if err != nil {
		return "", 0, 0, err
	}

	for attempt := 0; attempt < 3; attempt++ {
		req, err := http.NewRequestWithContext(ctx, http.MethodPost,
			"https://api.fireworks.ai/inference/v1/chat/completions", bytes.NewReader(buf))
		if err != nil {
			return "", 0, 0, err
		}
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Authorization", "Bearer "+s.fireworksKey)

		resp, err := llmClient.Do(req)
		if err != nil {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt)) * time.Second)
				continue
			}
			return "", 0, 0, err
		}
		body, _ := io.ReadAll(resp.Body)
		resp.Body.Close()

		if resp.StatusCode == 429 || resp.StatusCode >= 500 {
			if attempt < 2 {
				time.Sleep(time.Duration(1<<uint(attempt+1)) * time.Second)
				continue
			}
			return "", 0, 0, fmt.Errorf("fireworks HTTP %d: %s", resp.StatusCode, string(body)[:200])
		}
		if resp.StatusCode >= 400 {
			return "", 0, 0, fmt.Errorf("fireworks HTTP %d: %s", resp.StatusCode, string(body)[:400])
		}

		var out struct {
			Choices []struct {
				Message struct {
					Content string `json:"content"`
				} `json:"message"`
			} `json:"choices"`
			Usage struct {
				PromptTokens     int `json:"prompt_tokens"`
				CompletionTokens int `json:"completion_tokens"`
			} `json:"usage"`
		}
		if err := json.Unmarshal(body, &out); err != nil {
			return "", 0, 0, fmt.Errorf("fireworks parse: %w", err)
		}
		if len(out.Choices) == 0 {
			return "", 0, 0, fmt.Errorf("fireworks: no choices in response")
		}
		return out.Choices[0].Message.Content, out.Usage.PromptTokens, out.Usage.CompletionTokens, nil
	}
	return "", 0, 0, fmt.Errorf("fireworks: exhausted retries")
}

// callLLM dispatches to the right backend.
//
// Routing priority:
//   google/*             → Gemini API directly (cheapest for Flash)
//   anthropic/*          → Anthropic API directly (fastest for Claude)
//   accounts/fireworks/* → Fireworks API directly (fastest for Deepseek)
//   anything else        → OpenRouter (handles any model string)
//
// Fallbacks:
//   If a direct API call fails, we rewrite the job and submit to OpenRouter
//   as a robust architectural backstop.
func (s *Service) callLLM(ctx context.Context, job LLMJob) (string, int, int, error) {
	isGoogle := len(job.Model) >= 7 && job.Model[:7] == "google/"
	isAnthropic := len(job.Model) >= 10 && job.Model[:10] == "anthropic/"
	isFireworks := len(job.Model) >= 19 && job.Model[:19] == "accounts/fireworks/"

	var text string
	var inTok, outTok int
	var err error
	attemptedDirect := false

	if isGoogle && s.geminiKey != "" {
		attemptedDirect = true
		text, inTok, outTok, err = s.callGemini(ctx, job)
	} else if isAnthropic && s.anthropicKey != "" {
		attemptedDirect = true
		text, inTok, outTok, err = s.callAnthropic(ctx, job)
	} else if isFireworks && s.fireworksKey != "" {
		attemptedDirect = true
		text, inTok, outTok, err = s.callFireworks(ctx, job)
	}

	if attemptedDirect && err == nil {
		return text, inTok, outTok, nil
	}

	// Wait before fallback attempt if there was an error
	if attemptedDirect && err != nil && s.openrouterKey != "" {
		log.Printf("[dkg_rag] Direct API failed (%v), waterfalling model %s to OpenRouter", err, job.Model)
		// Small backoff before hammering OR
		time.Sleep(500 * time.Millisecond)
	}

	if s.openrouterKey != "" {
		return s.callOpenRouter(ctx, job)
	}

	if attemptedDirect {
		return "", 0, 0, err
	}
	return "", 0, 0, fmt.Errorf("no API key available for model %q", job.Model)
}

func (s *Service) handleLLMBatch(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "POST only", http.StatusMethodNotAllowed)
		return
	}
	if s.circuitOpen.Load() {
		http.Error(w, "circuit breaker open", http.StatusServiceUnavailable)
		return
	}
	if s.budgetExceeded() {
		http.Error(w, "budget exceeded", http.StatusPaymentRequired)
		return
	}

	var req LLMBatchRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid request: "+err.Error(), http.StatusBadRequest)
		return
	}
	if len(req.Jobs) == 0 {
		_ = json.NewEncoder(w).Encode(LLMBatchResponse{})
		return
	}
	if len(req.Jobs) > 500 {
		http.Error(w, "batch size exceeds 500", http.StatusBadRequest)
		return
	}

	t0 := time.Now()
	ctx := r.Context()
	sem := make(chan struct{}, s.workers)
	results := make([]LLMJobResult, len(req.Jobs))
	var wg sync.WaitGroup

	for i, job := range req.Jobs {
		wg.Add(1)
		sem <- struct{}{}
		go func(idx int, j LLMJob) {
			defer wg.Done()
			defer func() { <-sem }()

			if s.budgetExceeded() {
				results[idx] = LLMJobResult{JobID: j.JobID, NodeID: j.NodeID, Field: j.Field, Error: "BUDGET_EXCEEDED"}
				return
			}
			if err := s.llmLimiter.take(ctx); err != nil {
				results[idx] = LLMJobResult{JobID: j.JobID, NodeID: j.NodeID, Field: j.Field, Error: "rate_limit: " + err.Error()}
				return
			}
			if j.MaxTokens == 0 {
				j.MaxTokens = 2048
			}

			jobStart := time.Now()
			text, inTok, outTok, err := s.callLLM(ctx, j)
			wall := float64(time.Since(jobStart).Milliseconds())
			s.llmCallsTotal.Add(1)

			if err != nil {
				results[idx] = LLMJobResult{JobID: j.JobID, NodeID: j.NodeID, Field: j.Field, WallMS: wall, Error: err.Error()}
				s.appendLog(map[string]any{
					"event": "llm_error", "job_id": j.JobID, "node_id": j.NodeID,
					"model": j.Model, "error": err.Error(), "ts": time.Now().UTC().Format(time.RFC3339Nano),
				})
				return
			}

			cost := estimateLLMCost(j.Model, inTok, outTok)
			s.addCostUSD(cost)
			results[idx] = LLMJobResult{
				JobID: j.JobID, NodeID: j.NodeID, Field: j.Field,
				Text: text, InputTokens: inTok, OutputTokens: outTok,
				CostUSD: cost, WallMS: wall,
			}
			s.appendLog(map[string]any{
				"event": "llm_ok", "job_id": j.JobID, "node_id": j.NodeID, "field": j.Field,
				"model": j.Model, "in_tok": inTok, "out_tok": outTok,
				"cost_usd": cost, "wall_ms": wall, "ts": time.Now().UTC().Format(time.RFC3339Nano),
			})
		}(i, job)
	}
	wg.Wait()

	totalWall := float64(time.Since(t0).Milliseconds())
	var totalCost float64
	for _, res := range results {
		totalCost += res.CostUSD
	}

	resp := LLMBatchResponse{
		Results:         results,
		TotalWallMS:     totalWall,
		TotalCostUSD:    totalCost,
		BudgetRemaining: s.budgetRemainingUSD(),
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

// -----------------------------------------------------------------------------
// Handlers
// -----------------------------------------------------------------------------

type healthResponse struct {
	Status              string  `json:"status"`
	BudgetUSD           float64 `json:"budget_usd"`
	LedgerUSD           float64 `json:"ledger_usd"`
	BudgetRemainingUSD  float64 `json:"budget_remaining_usd"`
	RetrieveTokensAvail int     `json:"retrieve_tokens_avail"`
	EmbedTokensAvail    int     `json:"embed_tokens_avail"`
	CircuitOpen         bool    `json:"circuit_open"`
	RetrieveCalls       int64   `json:"retrieve_calls_total"`
	EmbedCalls          int64   `json:"embed_calls_total"`
	UptimeSeconds       float64 `json:"uptime_seconds"`
	Sidecar             string  `json:"sidecar_url"`
}

func (s *Service) handleHealth(w http.ResponseWriter, r *http.Request) {
	resp := healthResponse{
		Status:              "ok",
		BudgetUSD:           s.budgetUSD,
		LedgerUSD:           s.ledgerUSD(),
		BudgetRemainingUSD:  s.budgetRemainingUSD(),
		RetrieveTokensAvail: s.retrieveLimiter.available(),
		EmbedTokensAvail:    s.embedLimiter.available(),
		CircuitOpen:         s.circuitOpen.Load(),
		RetrieveCalls:       s.retrieveCallsTotal.Load(),
		EmbedCalls:          s.embedCallsTotal.Load(),
		UptimeSeconds:       time.Since(s.startedAt).Seconds(),
		Sidecar:             s.sidecarURL,
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

func (s *Service) handleStats(w http.ResponseWriter, r *http.Request) {
	// Same as /health for now; separate endpoint kept for future latency histograms.
	s.handleHealth(w, r)
}

func (s *Service) handleBudgetReset(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "POST only", http.StatusMethodNotAllowed)
		return
	}
	s.costLedgerCentsMicro.Store(0)
	w.WriteHeader(http.StatusNoContent)
}

func (s *Service) handleCircuitReset(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "POST only", http.StatusMethodNotAllowed)
		return
	}
	s.resetCircuit()
	w.WriteHeader(http.StatusNoContent)
}

func (s *Service) handleRAGBatch(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "POST only", http.StatusMethodNotAllowed)
		return
	}
	if s.circuitOpen.Load() {
		http.Error(w, "circuit breaker open", http.StatusServiceUnavailable)
		return
	}
	if s.budgetExceeded() {
		http.Error(w, "budget exceeded", http.StatusPaymentRequired)
		return
	}

	var req RAGBatchRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid request: "+err.Error(), http.StatusBadRequest)
		return
	}
	if len(req.Jobs) == 0 {
		_ = json.NewEncoder(w).Encode(RAGBatchResponse{})
		return
	}
	if len(req.Jobs) > 1000 {
		http.Error(w, "batch size exceeds 1000", http.StatusBadRequest)
		return
	}

	t0 := time.Now()
	ctx := r.Context()
	sem := make(chan struct{}, s.workers)
	results := make([]RAGJobResult, len(req.Jobs))
	var wg sync.WaitGroup

	for i, job := range req.Jobs {
		wg.Add(1)
		sem <- struct{}{}
		go func(idx int, j RAGJob) {
			defer wg.Done()
			defer func() { <-sem }()

			// Graceful drain: if budget exceeded mid-batch, produce error result.
			if s.budgetExceeded() {
				results[idx] = RAGJobResult{
					JobID:  j.JobID,
					NodeID: j.NodeID,
					Field:  j.Field,
					Error:  "BUDGET_EXCEEDED",
				}
				return
			}
			if err := s.retrieveLimiter.take(ctx); err != nil {
				results[idx] = RAGJobResult{
					JobID:  j.JobID,
					NodeID: j.NodeID,
					Field:  j.Field,
					Error:  "rate limit ctx: " + err.Error(),
				}
				return
			}
			if j.TopK == 0 {
				j.TopK = 10
			}
			if j.Tier == "" {
				j.Tier = "B"
			}

			// Gather all queries
			var activeQueries []string
			if j.Query != "" {
				activeQueries = append(activeQueries, j.Query)
			}
			for _, q := range j.Queries {
				if q != "" {
					activeQueries = append(activeQueries, q)
				}
			}
			if len(activeQueries) == 0 {
				results[idx] = RAGJobResult{
					JobID:  j.JobID,
					NodeID: j.NodeID,
					Field:  j.Field,
					Error:  "no queries provided",
				}
				return
			}

			jobStart := time.Now()

			// L1 Parallelism: fan out multiple queries to the sidecar
			var mu sync.Mutex
			var allHits []Hit
			var totalCost float64
			var firstErr error

			var subWg sync.WaitGroup
			for _, q := range activeQueries {
				subWg.Add(1)
				go func(query string) {
					defer subWg.Done()
					sidecarResp, err := s.callSidecarRetrieve(ctx, sidecarRetrieveRequest{
						Query:     query,
						TopK:      j.TopK,
						Tier:      j.Tier,
						Rerank:    j.Rerank,
						ChunkType: j.ChunkType,
					})
					mu.Lock()
					defer mu.Unlock()
					if err != nil {
						if firstErr == nil {
							firstErr = err
						}
						return
					}
					totalCost += sidecarResp.CostUSDEst
					allHits = append(allHits, sidecarResp.Hits...)
				}(q)
			}
			subWg.Wait()

			wall := float64(time.Since(jobStart).Milliseconds())
			s.retrieveCallsTotal.Add(int64(len(activeQueries)))

			if firstErr != nil {
				results[idx] = RAGJobResult{
					JobID:  j.JobID,
					NodeID: j.NodeID,
					Field:  j.Field,
					WallMS: wall,
					Error:  firstErr.Error(),
				}
				s.appendLog(map[string]any{
					"event":   "job_error",
					"job_id":  j.JobID,
					"node_id": j.NodeID,
					"error":   firstErr.Error(),
					"ts":      time.Now().UTC().Format(time.RFC3339Nano),
				})
				return
			}

			// Deduplicate hits
			dedup := make([]Hit, 0, len(allHits))
			seen := make(map[string]bool)
			for _, h := range allHits {
				if !seen[h.ChunkID] {
					seen[h.ChunkID] = true
					dedup = append(dedup, h)
				}
			}

			s.addCostUSD(totalCost)
			results[idx] = RAGJobResult{
				JobID:   j.JobID,
				NodeID:  j.NodeID,
				Field:   j.Field,
				Hits:    dedup,
				WallMS:  wall,
				CostUSD: totalCost,
			}
			s.appendLog(map[string]any{
				"event":    "job_ok",
				"job_id":   j.JobID,
				"node_id":  j.NodeID,
				"field":    j.Field,
				"hits":     len(dedup),
				"wall_ms":  wall,
				"cost_usd": totalCost,
				"ts":       time.Now().UTC().Format(time.RFC3339Nano),
			})
		}(i, job)
	}
	wg.Wait()

	totalWall := float64(time.Since(t0).Milliseconds())
	var totalCost float64
	for _, r := range results {
		totalCost += r.CostUSD
	}

	resp := RAGBatchResponse{
		Results:         results,
		TotalWallMS:     totalWall,
		TotalCostUSD:    totalCost,
		BudgetRemaining: s.budgetRemainingUSD(),
		CircuitOpen:     s.circuitOpen.Load(),
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

func (s *Service) handleEmbedBatch(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "POST only", http.StatusMethodNotAllowed)
		return
	}
	if s.circuitOpen.Load() {
		http.Error(w, "circuit breaker open", http.StatusServiceUnavailable)
		return
	}
	if s.budgetExceeded() {
		http.Error(w, "budget exceeded", http.StatusPaymentRequired)
		return
	}
	var req EmbedBatchRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid request: "+err.Error(), http.StatusBadRequest)
		return
	}
	if err := s.embedLimiter.take(r.Context()); err != nil {
		http.Error(w, "rate limit: "+err.Error(), http.StatusTooManyRequests)
		return
	}
	resp, err := s.callSidecarEmbed(r.Context(), req)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadGateway)
		return
	}
	s.embedCallsTotal.Add(1)
	s.addCostUSD(resp.CostUSDEst)

	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

// -----------------------------------------------------------------------------
// Main
// -----------------------------------------------------------------------------

func main() {
	var (
		port         = flag.Int("port", 8788, "HTTP listen port")
		sidecar      = flag.String("sidecar", "http://127.0.0.1:8790", "Python retriever sidecar base URL")
		workers      = flag.Int("workers", 100, "Max concurrent LLM jobs per batch")
		rpmRetrieve  = flag.Int("rpm-retrieve", 60, "Retrieve calls per minute")
		rpmEmbed     = flag.Int("rpm-embed", 60, "Embed calls per minute")
		rpmLLM       = flag.Int("rpm-llm", 300, "LLM calls per minute (across all providers)")
		budget       = flag.Float64("budget-usd", 10000.0, "Session cost cap in USD (hard stop)")
		logPath      = flag.String("log", "data/graph/dkg_rag_service.ndjson", "NDJSON job log path")
	)
	flag.Parse()

	retrieveRefill := time.Minute / time.Duration(*rpmRetrieve)
	embedRefill := time.Minute / time.Duration(*rpmEmbed)
	llmRefill := time.Minute / time.Duration(*rpmLLM)

	// Load API keys from environment (already set by .env or shell export).
	anthropicKey := os.Getenv("ANTHROPIC_API_KEY")
	geminiKey := os.Getenv("GOOGLE_GEMINI_API_KEY")
	openrouterKey := os.Getenv("OPENROUTER_API_KEY")
	fireworksKey := os.Getenv("FIREWORKS_API_KEY")
	if anthropicKey == "" && geminiKey == "" && openrouterKey == "" && fireworksKey == "" {
		log.Printf("[dkg_rag] WARNING: no LLM API keys found (/llm/batch will error).")
	} else {
		providers := []string{}
		if anthropicKey != "" {
			providers = append(providers, "anthropic")
		}
		if geminiKey != "" {
			providers = append(providers, "gemini")
		}
		if openrouterKey != "" {
			providers = append(providers, "openrouter")
		}
		if fireworksKey != "" {
			providers = append(providers, "fireworks")
		}
		log.Printf("[dkg_rag] LLM providers available: %v", providers)
	}

	// Ensure the log dir exists and open the append log.
	if err := os.MkdirAll(filepath.Dir(*logPath), 0o755); err != nil {
		log.Fatalf("mkdir log dir: %v", err)
	}
	logFile, err := os.OpenFile(*logPath, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o644)
	if err != nil {
		log.Fatalf("open log: %v", err)
	}
	defer logFile.Close()

	svc := &Service{
		sidecarURL:      *sidecar,
		workers:         *workers,
		retrieveLimiter: newTokenBucket(*rpmRetrieve, retrieveRefill),
		embedLimiter:    newTokenBucket(*rpmEmbed, embedRefill),
		llmLimiter:      newTokenBucket(*rpmLLM, llmRefill),
		budgetUSD:       *budget,
		anthropicKey:    anthropicKey,
		geminiKey:       geminiKey,
		openrouterKey:   openrouterKey,
		fireworksKey:    fireworksKey,
		logPath:         *logPath,
		logFile:         logFile,
		startedAt:       time.Now(),
	}

	mux := http.NewServeMux()
	mux.HandleFunc("/health", svc.handleHealth)
	mux.HandleFunc("/stats", svc.handleStats)
	mux.HandleFunc("/rag/batch", svc.handleRAGBatch)
	mux.HandleFunc("/embed/batch", svc.handleEmbedBatch)
	mux.HandleFunc("/llm/batch", svc.handleLLMBatch)
	mux.HandleFunc("/budget/reset", svc.handleBudgetReset)
	mux.HandleFunc("/circuit/reset", svc.handleCircuitReset)

	addr := fmt.Sprintf(":%d", *port)
	server := &http.Server{
		Addr:         addr,
		Handler:      mux,
		ReadTimeout:  30 * time.Second,
		WriteTimeout: 300 * time.Second,
	}

	go func() {
		log.Printf("[dkg_rag] listening on %s (sidecar=%s, workers=%d, rpm-llm=%d, budget=$%.2f)",
			addr, *sidecar, *workers, *rpmLLM, *budget)
		if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			log.Fatalf("server: %v", err)
		}
	}()

	sig := make(chan os.Signal, 1)
	signal.Notify(sig, syscall.SIGINT, syscall.SIGTERM)
	<-sig
	log.Printf("[dkg_rag] shutting down")
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	_ = server.Shutdown(ctx)
}
