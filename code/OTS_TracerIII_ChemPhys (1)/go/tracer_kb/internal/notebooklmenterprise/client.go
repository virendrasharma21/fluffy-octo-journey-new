package notebooklmenterprise

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"

	"golang.org/x/oauth2"
	"golang.org/x/oauth2/google"
)

// Config selects project, regional path segment, and API host.
// Host and Location must agree (e.g. locations/us with us-discoveryengine.googleapis.com).
type Config struct {
	ProjectNumber string
	Location      string
	// Host without scheme, e.g. discoveryengine.googleapis.com or us-discoveryengine.googleapis.com.
	Host string
}

// Client performs authenticated JSON calls to Discovery Engine NotebookLM endpoints.
type Client struct {
	cfg    Config
	http   *http.Client
	prefix string // https://host/v1alpha/projects/.../locations/.../notebooks
}

// NewClient uses Application Default Credentials with cloud-platform scope.
func NewClient(ctx context.Context, cfg Config) (*Client, error) {
	if strings.TrimSpace(cfg.ProjectNumber) == "" {
		return nil, fmt.Errorf("notebooklmenterprise: empty ProjectNumber")
	}
	loc := strings.TrimSpace(cfg.Location)
	if loc == "" {
		loc = "global"
	}
	host := strings.TrimSpace(cfg.Host)
	if host == "" {
		host = "discoveryengine.googleapis.com"
	}
	ts, err := google.DefaultTokenSource(ctx, "https://www.googleapis.com/auth/cloud-platform")
	if err != nil {
		return nil, fmt.Errorf("notebooklmenterprise: default credentials: %w", err)
	}
	hc := oauth2.NewClient(ctx, ts)
	hc.Timeout = 5 * time.Minute
	prefix := fmt.Sprintf("https://%s/v1alpha/projects/%s/locations/%s/notebooks",
		host, cfg.ProjectNumber, loc)
	return &Client{
		cfg: Config{
			ProjectNumber: cfg.ProjectNumber,
			Location:      loc,
			Host:          host,
		},
		http:   hc,
		prefix: prefix,
	}, nil
}

// TextSource is one userContent.textContent entry for sources:batchCreate.
type TextSource struct {
	DisplayName string
	Content     string
}

type batchCreateRequest struct {
	UserContents []batchUserContent `json:"userContents"`
}

type batchUserContent struct {
	TextContent *batchTextContent `json:"textContent,omitempty"`
}

type batchTextContent struct {
	SourceName string `json:"sourceName"`
	Content    string `json:"content"`
}

// BatchCreateSourcesResponse is a partial decode of the batchCreate response.
type BatchCreateSourcesResponse struct {
	Sources []CreatedSource `json:"sources"`
}

// CreatedSource holds identifiers returned for one created source.
type CreatedSource struct {
	SourceID struct {
		ID string `json:"id"`
	} `json:"sourceId"`
	Title string `json:"title"`
}

// BatchCreateTextSources calls POST .../notebooks/{id}/sources:batchCreate.
func (c *Client) BatchCreateTextSources(ctx context.Context, notebookID string, sources []TextSource) (*BatchCreateSourcesResponse, error) {
	if strings.TrimSpace(notebookID) == "" {
		return nil, fmt.Errorf("notebooklmenterprise: empty notebookID")
	}
	if len(sources) == 0 {
		return nil, fmt.Errorf("notebooklmenterprise: no sources")
	}
	var userContents []batchUserContent
	for _, s := range sources {
		name := strings.TrimSpace(s.DisplayName)
		if name == "" {
			return nil, fmt.Errorf("notebooklmenterprise: empty DisplayName")
		}
		userContents = append(userContents, batchUserContent{
			TextContent: &batchTextContent{
				SourceName: name,
				Content:    s.Content,
			},
		})
	}
	body, err := json.Marshal(batchCreateRequest{UserContents: userContents})
	if err != nil {
		return nil, err
	}
	url := fmt.Sprintf("%s/%s/sources:batchCreate", c.prefix, notebookID)
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, url, bytes.NewReader(body))
	if err != nil {
		return nil, err
	}
	req.Header.Set("Content-Type", "application/json")
	resp, err := c.http.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	raw, _ := io.ReadAll(resp.Body)
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return nil, fmt.Errorf("notebooklmenterprise: batchCreate %s: %s — %s", url, resp.Status, truncateForErr(raw, 2048))
	}
	var out BatchCreateSourcesResponse
	if err := json.Unmarshal(raw, &out); err != nil {
		return nil, fmt.Errorf("notebooklmenterprise: decode batchCreate response: %w (body: %s)", err, truncateForErr(raw, 512))
	}
	return &out, nil
}

func truncateForErr(b []byte, max int) string {
	s := string(b)
	if len(s) <= max {
		return s
	}
	return s[:max] + "…"
}
