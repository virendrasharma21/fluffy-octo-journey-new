package enrichment

import (
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"strings"
	"sync"
	"time"

	_ "github.com/marcboeker/go-duckdb" // DuckDB driver registration
)

// GroundedResult is the output of one NotebookLM or Perplexity query.
type GroundedResult struct {
	// Text is the retrieved passage or definition.
	Text string `json:"text"`
	// Citations are source URLs returned alongside the text.
	Citations []string `json:"citations,omitempty"`
	// Source identifies which system produced this result.
	Source string `json:"source"` // "notebooklm" | "perplexity" | "xbrl"
}

// GroundedResultCache is a DuckDB-backed persistent cache for RAG query results.
// Its purpose is performance — eliminating redundant network calls on pipeline
// restarts and across equations that share variables.
// NotebookLM Ultra has no meaningful daily cap, so this is not a quota guard.
type GroundedResultCache struct {
	mu sync.Mutex
	db *sql.DB
}

// NewGroundedResultCache opens (or creates) a DuckDB database at dbPath and
// ensures the cache schema exists.
func NewGroundedResultCache(dbPath string) (*GroundedResultCache, error) {
	db, err := sql.Open("duckdb", dbPath)
	if err != nil {
		return nil, fmt.Errorf("cache: open duckdb %q: %w", dbPath, err)
	}
	if _, err := db.Exec(`
		CREATE TABLE IF NOT EXISTS grounded_result_cache (
			query_hash  TEXT PRIMARY KEY,
			source      TEXT NOT NULL,
			text        TEXT NOT NULL,
			citations   TEXT NOT NULL DEFAULT '[]',
			created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
		)
	`); err != nil {
		db.Close()
		return nil, fmt.Errorf("cache: create schema: %w", err)
	}
	return &GroundedResultCache{db: db}, nil
}

// hashKey produces a stable cache key from the normalised query and source identifier.
func hashKey(query, sourceID string) string {
	// Normalise: lowercase, collapse whitespace
	q := strings.Join(strings.Fields(strings.ToLower(query)), " ")
	h := sha256.Sum256([]byte(q + "|" + sourceID))
	return hex.EncodeToString(h[:])
}

// Get returns a cached result and true, or zero value and false if not found.
func (c *GroundedResultCache) Get(query, sourceID string) (GroundedResult, bool) {
	c.mu.Lock()
	defer c.mu.Unlock()

	key := hashKey(query, sourceID)
	var text, source, citJSON string
	err := c.db.QueryRow(
		`SELECT text, source, citations FROM grounded_result_cache WHERE query_hash = ?`, key,
	).Scan(&text, &source, &citJSON)
	if err != nil {
		return GroundedResult{}, false
	}
	var cits []string
	_ = json.Unmarshal([]byte(citJSON), &cits)
	return GroundedResult{Text: text, Citations: cits, Source: source}, true
}

// Set stores a result in the cache. Existing entries are replaced.
func (c *GroundedResultCache) Set(query, sourceID string, r GroundedResult) error {
	c.mu.Lock()
	defer c.mu.Unlock()

	key := hashKey(query, sourceID)
	citJSON, _ := json.Marshal(r.Citations)
	_, err := c.db.Exec(`
		INSERT INTO grounded_result_cache (query_hash, source, text, citations, created_at)
		VALUES (?, ?, ?, ?, ?)
		ON CONFLICT (query_hash) DO UPDATE SET
			source     = excluded.source,
			text       = excluded.text,
			citations  = excluded.citations,
			created_at = excluded.created_at
	`, key, r.Source, r.Text, string(citJSON), time.Now())
	if err != nil {
		return fmt.Errorf("cache: set %q: %w", key[:8], err)
	}
	return nil
}

// Close releases the DuckDB connection.
func (c *GroundedResultCache) Close() error {
	return c.db.Close()
}
