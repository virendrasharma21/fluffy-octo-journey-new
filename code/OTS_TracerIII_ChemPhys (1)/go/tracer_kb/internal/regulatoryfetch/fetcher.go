// Package regulatoryfetch provides concurrent HTTP fetching from official
// regulatory source APIs (eCFR, EUR-Lex, legislation.gov.uk) with rate
// limiting, retry, and provenance metadata stamping.
package regulatoryfetch

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"sync"
	"time"

	"go.uber.org/zap"
	"golang.org/x/time/rate"
)

// Source identifies which regulatory API to fetch from.
type Source string

const (
	SourceECFR          Source = "ecfr"
	SourceEURLex        Source = "eurlex"
	SourceLegislationUK Source = "legislation_uk"
)

// FetchRequest describes a single regulatory document to fetch.
type FetchRequest struct {
	RuleID      string `json:"rule_id"`
	Source      Source `json:"source"`
	URL         string `json:"url"`
	Description string `json:"description"`
}

// FetchResult is the output per request, written as JSON to the output dir.
type FetchResult struct {
	RuleID        string    `json:"rule_id"`
	Source        Source    `json:"source"`
	URL           string    `json:"url"`
	FetchedAt     time.Time `json:"fetched_at"`
	HTTPStatus    int       `json:"http_status"`
	ContentHash   string    `json:"content_hash"`
	ContentLength int       `json:"content_length"`
	RawTextPath   string    `json:"raw_text_path"`
	Error         string    `json:"error,omitempty"`
}

// Fetcher orchestrates concurrent downloads with per-source rate limiting.
type Fetcher struct {
	client   *http.Client
	log      *zap.Logger
	outputDir string
	limiters map[Source]*rate.Limiter
}

// NewFetcher creates a Fetcher writing to outputDir.
func NewFetcher(outputDir string, log *zap.Logger) *Fetcher {
	return &Fetcher{
		client:   &http.Client{Timeout: 60 * time.Second},
		log:      log,
		outputDir: outputDir,
		limiters: map[Source]*rate.Limiter{
			SourceECFR:          rate.NewLimiter(rate.Every(time.Second), 1),
			SourceEURLex:        rate.NewLimiter(rate.Every(2*time.Second), 1),
			SourceLegislationUK: rate.NewLimiter(rate.Every(2*time.Second), 1),
		},
	}
}

// FetchAll processes requests concurrently (one goroutine per source to honor rate limits).
func (f *Fetcher) FetchAll(ctx context.Context, requests []FetchRequest) []FetchResult {
	bySource := make(map[Source][]FetchRequest)
	for _, r := range requests {
		bySource[r.Source] = append(bySource[r.Source], r)
	}

	var mu sync.Mutex
	var results []FetchResult
	var wg sync.WaitGroup

	for src, reqs := range bySource {
		wg.Add(1)
		go func(src Source, reqs []FetchRequest) {
			defer wg.Done()
			lim := f.limiters[src]
			if lim == nil {
				lim = rate.NewLimiter(rate.Every(time.Second), 1)
			}
			for _, req := range reqs {
				if err := lim.Wait(ctx); err != nil {
					mu.Lock()
					results = append(results, FetchResult{
						RuleID: req.RuleID, Source: src, URL: req.URL,
						FetchedAt: time.Now().UTC(), Error: err.Error(),
					})
					mu.Unlock()
					continue
				}
				res := f.fetchOne(ctx, req)
				mu.Lock()
				results = append(results, res)
				mu.Unlock()
			}
		}(src, reqs)
	}
	wg.Wait()
	return results
}

func (f *Fetcher) fetchOne(ctx context.Context, req FetchRequest) FetchResult {
	result := FetchResult{
		RuleID:    req.RuleID,
		Source:    req.Source,
		URL:       req.URL,
		FetchedAt: time.Now().UTC(),
	}

	httpReq, err := http.NewRequestWithContext(ctx, http.MethodGet, req.URL, nil)
	if err != nil {
		result.Error = fmt.Sprintf("bad request: %v", err)
		return result
	}
	httpReq.Header.Set("User-Agent", "Tracer-III/1.0 (regulatory-research)")
	httpReq.Header.Set("Accept", "text/html, application/xhtml+xml, application/xml;q=0.9, text/plain;q=0.8")

	resp, err := f.client.Do(httpReq)
	if err != nil {
		result.Error = fmt.Sprintf("fetch failed: %v", err)
		return result
	}
	defer resp.Body.Close()

	result.HTTPStatus = resp.StatusCode
	body, err := io.ReadAll(io.LimitReader(resp.Body, 10<<20))
	if err != nil {
		result.Error = fmt.Sprintf("read failed: %v", err)
		return result
	}

	h := sha256.Sum256(body)
	result.ContentHash = hex.EncodeToString(h[:])
	result.ContentLength = len(body)

	if err := os.MkdirAll(f.outputDir, 0o755); err != nil {
		result.Error = fmt.Sprintf("mkdir: %v", err)
		return result
	}

	textPath := filepath.Join(f.outputDir, req.RuleID+".txt")
	if err := os.WriteFile(textPath, body, 0o644); err != nil {
		result.Error = fmt.Sprintf("write: %v", err)
		return result
	}
	result.RawTextPath = textPath

	metaPath := filepath.Join(f.outputDir, req.RuleID+".meta.json")
	meta, _ := json.MarshalIndent(result, "", "  ")
	_ = os.WriteFile(metaPath, meta, 0o644)

	f.log.Info("fetched", zap.String("rule_id", req.RuleID), zap.Int("status", resp.StatusCode), zap.Int("bytes", len(body)))
	return result
}
