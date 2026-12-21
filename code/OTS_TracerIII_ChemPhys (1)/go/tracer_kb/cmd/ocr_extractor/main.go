// cmd/ocr_extractor/main.go — NeMo Retriever OCR v1 pipeline with Go goroutines.
//
// Architecture:
//   stdin  → JSON {pdf_path, pages?, dpi?}
//   stage1 → producer goroutine: spawns Python rasterize_pdf.py,
//             reads NDJSON pages and pushes into a channel
//   stage2 → pool of --workers goroutines: each reads a page from the
//             channel, POSTs to NeMo OCR v1, pushes result to output channel
//   stage3 → single writer goroutine: reads results, writes NDJSON to stdout
//
// The Go extractor is called per-PDF from extract_documents.py.
// stdout is NDJSON, one line per block:
//   {"source":"f.pdf","page_num":N,"blocks":[...],"error":""}
//
// Usage:
//   go run ./go/tracer_kb/cmd/ocr_extractor \
//     --api-key "$NVIDIA_OCR_API_KEY" \
//     --workers 20 \
//     --rasterizer scripts/rasterize_pdf.py \
//     < '{"pdf_path":"data/File/book.pdf","dpi":200}'
package main

import (
	"bufio"
	"bytes"
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"os/exec"
	"sync"
	"time"

	"tracer-iii/orchestrator/tracer_kb/internal/envbootstrap"
)

const nimOCRURL = "https://ai.api.nvidia.com/v1/cv/nvidia/nemoretriever-ocr-v1"

// ── Types ──────────────────────────────────────────────────────────────────────

type RasterRequest struct {
	PDFPath string `json:"pdf_path"`
	DPI     int    `json:"dpi,omitempty"`
	Pages   []int  `json:"pages,omitempty"`
}

type RasterPage struct {
	PageNum int    `json:"page_num"`
	JPEGB64 string `json:"jpeg_b64"`
	Width   int    `json:"width"`
	Height  int    `json:"height"`
}

// Block is the normalised output format written to stdout.
type Block struct {
	Text       string    `json:"text"`
	BBox       []float64 `json:"bbox,omitempty"` // [x1,y1,x2,y2] normalised 0–1
	Confidence float64   `json:"confidence,omitempty"`
}

// nimResponse mirrors the actual NeMo Retriever OCR v1 JSON schema.
type nimResponse struct {
	Data []struct {
		Index          int `json:"index"`
		TextDetections []struct {
			TextPrediction struct {
				Text       string  `json:"text"`
				Confidence float64 `json:"confidence"`
			} `json:"text_prediction"`
			BoundingBox struct {
				Points []struct {
					X float64 `json:"x"`
					Y float64 `json:"y"`
				} `json:"points"`
			} `json:"bounding_box"`
		} `json:"text_detections"`
	} `json:"data"`
}

type PageResult struct {
	Source  string  `json:"source"`
	PageNum int     `json:"page_num"`
	Blocks  []Block `json:"blocks"`
	Error   string  `json:"error,omitempty"`
}

// ── NeMo OCR call ─────────────────────────────────────────────────────────────

func callNIM(ctx context.Context, apiKey, jpegB64 string, retries int) ([]Block, error) {
	payload := map[string]any{
		"input":        []map[string]string{{"type": "image_url", "url": "data:image/jpeg;base64," + jpegB64}},
		"merge_levels": []string{"paragraph"},
	}
	body, _ := json.Marshal(payload)

	client := &http.Client{Timeout: 60 * time.Second}

	for attempt := 0; attempt <= retries; attempt++ {
		if attempt > 0 {
			backoff := time.Duration(1<<uint(attempt-1)) * time.Second
			select {
			case <-ctx.Done():
				return nil, ctx.Err()
			case <-time.After(backoff):
			}
		}

		req, err := http.NewRequestWithContext(ctx, http.MethodPost, nimOCRURL,
			bytes.NewReader(body))
		if err != nil {
			return nil, err
		}
		req.Header.Set("Authorization", "Bearer "+apiKey)
		req.Header.Set("Content-Type", "application/json")

		resp, err := client.Do(req)
		if err != nil {
			if attempt == retries {
				return nil, err
			}
			continue
		}
		respBody, _ := io.ReadAll(resp.Body)
		resp.Body.Close()

		if resp.StatusCode == http.StatusTooManyRequests {
			// Always retry on 429 — NeMo rate limit
			continue
		}
		if resp.StatusCode != http.StatusOK {
			if attempt == retries {
				return nil, fmt.Errorf("NIM %d: %s", resp.StatusCode, string(respBody))
			}
			continue
		}

		// Parse the real NeMo OCR v1 response schema.
		var nim nimResponse
		if err := json.Unmarshal(respBody, &nim); err != nil {
			return nil, fmt.Errorf("parse NIM response: %w", err)
		}
		var blocks []Block
		for _, item := range nim.Data {
			for _, det := range item.TextDetections {
				b := Block{
					Text:       det.TextPrediction.Text,
					Confidence: det.TextPrediction.Confidence,
				}
				// Convert 4-point polygon → axis-aligned bbox [x1,y1,x2,y2]
				pts := det.BoundingBox.Points
				if len(pts) == 4 {
					x1, y1 := pts[0].X, pts[0].Y
					x2, y2 := pts[2].X, pts[2].Y
					b.BBox = []float64{x1, y1, x2, y2}
				}
				blocks = append(blocks, b)
			}
		}
		return blocks, nil
	}
	return nil, fmt.Errorf("all retries exhausted")
}

// ── Main ──────────────────────────────────────────────────────────────────────

func main() {
	envbootstrap.LoadDotenv("")

	apiKey     := flag.String("api-key", os.Getenv("NVIDIA_OCR_API_KEY"), "NeMo OCR API key")
	workers    := flag.Int("workers", 20, "Concurrent OCR goroutines")
	retries    := flag.Int("retries", 4, "Max retries per page (with backoff)")
	rasterizer := flag.String("rasterizer", "scripts/rasterize_pdf.py", "Path to rasterize_pdf.py")
	flag.Parse()

	if *apiKey == "" {
		log.Fatal("--api-key or NVIDIA_OCR_API_KEY required")
	}

	// Read request from stdin
	var req RasterRequest
	if err := json.NewDecoder(os.Stdin).Decode(&req); err != nil {
		log.Fatalf("decode stdin: %v", err)
	}
	if req.DPI == 0 {
		req.DPI = 200
	}
	sourceName := req.PDFPath // caller can pass basename; full path used for rasteriser

	log.Printf("Starting OCR  pdf=%q  workers=%d", req.PDFPath, *workers)

	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()

	// ── Stage 1: Rasterize via Python (one process, streams NDJSON pages) ──────
	rasterInput, _ := json.Marshal(req)
	rasterCmd := exec.CommandContext(ctx, "python3", *rasterizer)
	rasterCmd.Stdin  = bytes.NewReader(rasterInput)
	rasterCmd.Stderr = os.Stderr

	rasterStdout, err := rasterCmd.StdoutPipe()
	if err != nil {
		log.Fatalf("stdout pipe: %v", err)
	}
	if err := rasterCmd.Start(); err != nil {
		log.Fatalf("rasterizer start: %v", err)
	}

	pageCh  := make(chan RasterPage, *workers*2)   // rasteriser → OCR workers
	resultCh := make(chan PageResult, *workers*2)   // OCR workers → writer

	// ── Stage 2: OCR worker pool ──────────────────────────────────────────────
	var workerWG sync.WaitGroup
	for i := 0; i < *workers; i++ {
		workerWG.Add(1)
		go func() {
			defer workerWG.Done()
			for page := range pageCh {
				blocks, err := callNIM(ctx, *apiKey, page.JPEGB64, *retries)
				res := PageResult{Source: sourceName, PageNum: page.PageNum}
				if err != nil {
					res.Error = err.Error()
					log.Printf("[warn] page %d: %v", page.PageNum, err)
				} else {
					res.Blocks = blocks
				}
				resultCh <- res
			}
		}()
	}

	// ── Stage 3: JSON writer ──────────────────────────────────────────────────
	stdoutW := bufio.NewWriterSize(os.Stdout, 256*1024)
	enc     := json.NewEncoder(stdoutW)

	var writerWG sync.WaitGroup
	writerWG.Add(1)
	go func() {
		defer writerWG.Done()
		for res := range resultCh {
			_ = enc.Encode(res)
			_ = stdoutW.Flush()
		}
	}()

	// ── Page producer: read NDJSON from Python rasteriser ────────────────────
	scanner := bufio.NewScanner(rasterStdout)
	scanner.Buffer(make([]byte, 32*1024*1024), 32*1024*1024) // 32MB max line (large pages)
	pageCount := 0
	for scanner.Scan() {
		var page RasterPage
		if err := json.Unmarshal(scanner.Bytes(), &page); err != nil {
			log.Printf("[warn] bad rasteriser line: %v", err)
			continue
		}
		pageCh <- page
		pageCount++
		if pageCount%50 == 0 {
			log.Printf("  rasterised %d pages …", pageCount)
		}
	}
	if err := scanner.Err(); err != nil {
		log.Printf("[warn] rasteriser stdout error: %v", err)
	}

	// Drain rasterizer
	_ = rasterCmd.Wait()
	log.Printf("  rasterisation complete: %d pages", pageCount)

	// Signal workers to finish, then wait for writer
	close(pageCh)
	workerWG.Wait()
	close(resultCh)
	writerWG.Wait()

	log.Printf("OCR complete: %d pages processed", pageCount)
}
