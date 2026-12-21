package main

import (
	"bytes"
	"compress/gzip"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"sync"
	"time"

	"github.com/fsnotify/fsnotify"
)

// Server holds all the server-side state: the config, the file watcher,
// the WebSocket hub, and a mutex for the cached snapshot etag.
type Server struct {
	cfg    *Config
	logger *log.Logger
	hub    *wsHub

	watcher *fsnotify.Watcher

	mu            sync.RWMutex
	snapshotEtag  string
	snapshotMtime time.Time

	closeOnce sync.Once
	closed    chan struct{}
}

// NewServer constructs a Server. It does not start goroutines; call
// StartWatcher separately.
func NewServer(cfg *Config, logger *log.Logger) (*Server, error) {
	s := &Server{
		cfg:    cfg,
		logger: logger,
		hub:    newWSHub(logger),
		closed: make(chan struct{}),
	}
	s.refreshSnapshotEtag()
	return s, nil
}

// Close shuts down the hub and the watcher.
func (s *Server) Close() {
	s.closeOnce.Do(func() {
		close(s.closed)
		s.hub.closeAll()
		if s.watcher != nil {
			_ = s.watcher.Close()
		}
	})
}

// Handler returns the http.Handler mux.
func (s *Server) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("/health", s.handleHealth)
	mux.HandleFunc("/snapshot", s.handleSnapshot)
	mux.HandleFunc("/snapshot/meta", s.handleSnapshotMeta)
	mux.HandleFunc("/snapshot/history", s.handleSnapshotHistory)
	mux.HandleFunc("/snapshot/history/", s.handleSnapshotHistoryItem)
	mux.HandleFunc("/enrichment-log", s.handleEnrichmentLogList)
	mux.HandleFunc("/enrichment-log/", s.handleEnrichmentLogItem)
	mux.HandleFunc("/staging/promote", s.handleStagingPromote)
	mux.HandleFunc("/staging/discard", s.handleStagingDiscard)
	mux.HandleFunc("/ws", s.handleWS)
	return corsMiddleware(mux)
}

// corsMiddleware adds permissive CORS headers (dev-only).
func corsMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Access-Control-Allow-Origin", "*")
		w.Header().Set("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
		w.Header().Set("Access-Control-Allow-Headers", "Content-Type, If-None-Match")
		w.Header().Set("Access-Control-Expose-Headers", "ETag")
		if r.Method == http.MethodOptions {
			w.WriteHeader(http.StatusNoContent)
			return
		}
		next.ServeHTTP(w, r)
	})
}

// ---------- etag helpers ----------

func fileSHA256(path string) (string, int64, time.Time, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", 0, time.Time{}, err
	}
	defer f.Close()
	st, err := f.Stat()
	if err != nil {
		return "", 0, time.Time{}, err
	}
	h := sha256.New()
	n, err := io.Copy(h, f)
	if err != nil {
		return "", 0, time.Time{}, err
	}
	return hex.EncodeToString(h.Sum(nil)), n, st.ModTime(), nil
}

// refreshSnapshotEtag recomputes the cached snapshot etag+mtime.
func (s *Server) refreshSnapshotEtag() {
	etag, _, mt, err := fileSHA256(s.cfg.Snapshot)
	if err != nil {
		s.mu.Lock()
		s.snapshotEtag = ""
		s.mu.Unlock()
		return
	}
	s.mu.Lock()
	s.snapshotEtag = etag
	s.snapshotMtime = mt
	s.mu.Unlock()
}

func (s *Server) getSnapshotEtag() string {
	s.mu.RLock()
	defer s.mu.RUnlock()
	return s.snapshotEtag
}

// ---------- handlers ----------

func (s *Server) handleHealth(w http.ResponseWriter, r *http.Request) {
	resp := map[string]any{
		"status":        "ok",
		"snapshot_etag": s.getSnapshotEtag(),
		"clients":       s.hub.clientCount(),
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

// serveFileWithETag streams `path` with gzip + etag + If-None-Match support.
func serveFileWithETag(w http.ResponseWriter, r *http.Request, path, contentType string) {
	etag, _, _, err := fileSHA256(path)
	if err != nil {
		http.Error(w, fmt.Sprintf("stat %s: %v", filepath.Base(path), err), http.StatusNotFound)
		return
	}
	quoted := `"` + etag + `"`
	if match := r.Header.Get("If-None-Match"); match != "" && strings.Contains(match, etag) {
		w.Header().Set("ETag", quoted)
		w.WriteHeader(http.StatusNotModified)
		return
	}
	raw, err := os.ReadFile(path)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	var buf bytes.Buffer
	gz := gzip.NewWriter(&buf)
	if _, err := gz.Write(raw); err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	_ = gz.Close()
	w.Header().Set("Content-Type", contentType)
	w.Header().Set("Content-Encoding", "gzip")
	w.Header().Set("ETag", quoted)
	w.Header().Set("Cache-Control", "no-cache")
	w.Header().Set("Content-Length", fmt.Sprintf("%d", buf.Len()))
	w.WriteHeader(http.StatusOK)
	_, _ = w.Write(buf.Bytes())
}

func (s *Server) handleSnapshot(w http.ResponseWriter, r *http.Request) {
	serveFileWithETag(w, r, s.cfg.Snapshot, "application/x-msgpack")
}

func (s *Server) handleSnapshotMeta(w http.ResponseWriter, r *http.Request) {
	serveFileWithETag(w, r, s.cfg.SnapshotMeta, "application/json")
}

// HistoryEntry describes one archived snapshot for /snapshot/history.
type HistoryEntry struct {
	Timestamp    string `json:"timestamp"`
	Etag         string `json:"etag"`
	SourceSHA256 string `json:"source_sha256"`
	SizeBytes    int64  `json:"size_bytes"`
}

func (s *Server) handleSnapshotHistory(w http.ResponseWriter, r *http.Request) {
	entries := []HistoryEntry{}
	if st, err := os.Stat(s.cfg.HistoryDir); err == nil && st.IsDir() {
		walkErr := filepath.WalkDir(s.cfg.HistoryDir, func(path string, d os.DirEntry, err error) error {
			if err != nil || d.IsDir() {
				return nil
			}
			name := d.Name()
			if !strings.HasSuffix(name, ".msgpack") {
				return nil
			}
			ts := strings.TrimSuffix(name, ".msgpack")
			etag, size, _, err := fileSHA256(path)
			if err != nil {
				return nil
			}
			entries = append(entries, HistoryEntry{
				Timestamp:    ts,
				Etag:         etag,
				SourceSHA256: etag, // best-effort; rust builder should co-locate a sidecar, not yet present
				SizeBytes:    size,
			})
			return nil
		})
		if walkErr != nil && s.cfg.Verbose {
			s.logger.Printf("history walk: %v", walkErr)
		}
	}
	sort.Slice(entries, func(i, j int) bool { return entries[i].Timestamp > entries[j].Timestamp })
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(entries)
}

func (s *Server) handleSnapshotHistoryItem(w http.ResponseWriter, r *http.Request) {
	ts := strings.TrimPrefix(r.URL.Path, "/snapshot/history/")
	if ts == "" || strings.Contains(ts, "/") || strings.Contains(ts, "..") {
		http.Error(w, "bad timestamp", http.StatusBadRequest)
		return
	}
	path := filepath.Join(s.cfg.HistoryDir, ts+".msgpack")
	if _, err := os.Stat(path); err != nil {
		http.Error(w, "not found", http.StatusNotFound)
		return
	}
	serveFileWithETag(w, r, path, "application/x-msgpack")
}

// LogFileInfo describes one enrichment log file.
type LogFileInfo struct {
	Filename       string `json:"filename"`
	Pass           int    `json:"pass"`
	StartTimestamp string `json:"start_timestamp"`
	EntryCount     int    `json:"entry_count"`
	SizeBytes      int64  `json:"size_bytes"`
}

// parseLogFilename parses pass_<N>_<start_timestamp>.ndjson.
func parseLogFilename(name string) (pass int, ts string, ok bool) {
	base := strings.TrimSuffix(name, ".ndjson")
	if !strings.HasPrefix(base, "pass_") {
		return 0, "", false
	}
	parts := strings.SplitN(strings.TrimPrefix(base, "pass_"), "_", 2)
	if len(parts) != 2 {
		return 0, "", false
	}
	if _, err := fmt.Sscanf(parts[0], "%d", &pass); err != nil {
		return 0, "", false
	}
	return pass, parts[1], true
}

// countLines returns the number of newline-terminated (or unterminated final)
// lines in a file. Used for enrichment log entry_count.
func countLines(path string) (int, error) {
	f, err := os.Open(path)
	if err != nil {
		return 0, err
	}
	defer f.Close()
	buf := make([]byte, 32*1024)
	count := 0
	hasData := false
	lastByte := byte(0)
	for {
		n, err := f.Read(buf)
		if n > 0 {
			hasData = true
			for i := 0; i < n; i++ {
				if buf[i] == '\n' {
					count++
				}
			}
			lastByte = buf[n-1]
		}
		if err == io.EOF {
			break
		}
		if err != nil {
			return 0, err
		}
	}
	if hasData && lastByte != '\n' {
		count++
	}
	return count, nil
}

func (s *Server) handleEnrichmentLogList(w http.ResponseWriter, r *http.Request) {
	out := []LogFileInfo{}
	if st, err := os.Stat(s.cfg.LogDir); err == nil && st.IsDir() {
		entries, _ := os.ReadDir(s.cfg.LogDir)
		for _, e := range entries {
			if e.IsDir() || !strings.HasSuffix(e.Name(), ".ndjson") {
				continue
			}
			pass, ts, ok := parseLogFilename(e.Name())
			if !ok {
				continue
			}
			info, err := e.Info()
			if err != nil {
				continue
			}
			full := filepath.Join(s.cfg.LogDir, e.Name())
			lines, _ := countLines(full)
			out = append(out, LogFileInfo{
				Filename:       e.Name(),
				Pass:           pass,
				StartTimestamp: ts,
				EntryCount:     lines,
				SizeBytes:      info.Size(),
			})
		}
	}
	sort.Slice(out, func(i, j int) bool {
		if out[i].Pass != out[j].Pass {
			return out[i].Pass < out[j].Pass
		}
		return out[i].StartTimestamp > out[j].StartTimestamp
	})
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(out)
}

func (s *Server) handleEnrichmentLogItem(w http.ResponseWriter, r *http.Request) {
	name := strings.TrimPrefix(r.URL.Path, "/enrichment-log/")
	if name == "" || strings.Contains(name, "/") || strings.Contains(name, "..") {
		http.Error(w, "bad filename", http.StatusBadRequest)
		return
	}
	path := filepath.Join(s.cfg.LogDir, name)
	if _, err := os.Stat(path); err != nil {
		http.Error(w, "not found", http.StatusNotFound)
		return
	}
	serveFileWithETag(w, r, path, "application/x-ndjson")
}

func (s *Server) handleStagingPromote(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
		return
	}
	if _, err := os.Stat(s.cfg.StagingDKG); err != nil {
		writeJSONError(w, http.StatusBadRequest, "no staging file")
		return
	}
	backup := s.cfg.MainDKG + ".bak"
	// If main exists, move it to .bak; otherwise skip.
	if _, err := os.Stat(s.cfg.MainDKG); err == nil {
		_ = os.Remove(backup) // overwrite prior backup
		if err := os.Rename(s.cfg.MainDKG, backup); err != nil {
			writeJSONError(w, http.StatusInternalServerError, fmt.Sprintf("backup main: %v", err))
			return
		}
	}
	if err := os.Rename(s.cfg.StagingDKG, s.cfg.MainDKG); err != nil {
		writeJSONError(w, http.StatusInternalServerError, fmt.Sprintf("promote staging: %v", err))
		return
	}
	resp := map[string]any{
		"promoted":    true,
		"backup_path": backup,
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

func (s *Server) handleStagingDiscard(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
		return
	}
	if _, err := os.Stat(s.cfg.StagingDKG); err != nil {
		writeJSONError(w, http.StatusBadRequest, "no staging file")
		return
	}
	if err := os.Remove(s.cfg.StagingDKG); err != nil {
		writeJSONError(w, http.StatusInternalServerError, fmt.Sprintf("remove staging: %v", err))
		return
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(map[string]any{"discarded": true})
}

func writeJSONError(w http.ResponseWriter, code int, msg string) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(map[string]any{"error": msg})
}

// ---------- WebSocket handler ----------

func (s *Server) handleWS(w http.ResponseWriter, r *http.Request) {
	conn, err := upgradeWebSocket(w, r)
	if err != nil {
		s.logger.Printf("ws upgrade: %v", err)
		return
	}
	client := s.hub.register(conn)
	defer s.hub.unregister(client)

	// Send initial state as the first message.
	initial := WSMessage{
		Event:     "snapshot_updated",
		Path:      filepath.Base(s.cfg.Snapshot),
		Etag:      "sha256:" + s.getSnapshotEtag(),
		Timestamp: time.Now().UTC().Format(time.RFC3339),
		Source:    "main",
	}
	b, _ := json.Marshal(initial)
	_ = conn.WriteText(b)

	// Read pump — we discard all inbound frames but must read to detect close.
	for {
		if _, err := conn.ReadMessage(); err != nil {
			return
		}
	}
}

// ---------- Watcher ----------

// StartWatcher launches the fsnotify watcher on a goroutine. It watches
// the snapshot file, the staging file (best-effort), and the enrichment
// log directory. Changes are debounced and broadcast to the hub.
func (s *Server) StartWatcher(ctx context.Context) error {
	w, err := fsnotify.NewWatcher()
	if err != nil {
		return err
	}
	s.watcher = w

	addPath := func(p string) {
		if p == "" {
			return
		}
		if _, err := os.Stat(p); err == nil {
			if err := w.Add(p); err != nil && s.cfg.Verbose {
				s.logger.Printf("watch %s: %v", p, err)
			}
		}
	}
	// Watch parent dirs for the snapshot + staging so we catch atomic renames.
	addPath(filepath.Dir(s.cfg.Snapshot))
	addPath(filepath.Dir(s.cfg.StagingDKG))
	addPath(s.cfg.LogDir)

	go s.watchLoop(ctx)
	return nil
}

func (s *Server) watchLoop(ctx context.Context) {
	if s.watcher == nil {
		return
	}
	const debounce = 100 * time.Millisecond
	type pendingKey struct {
		event  string
		source string
		path   string
	}
	pending := map[pendingKey]*time.Timer{}
	var pendingMu sync.Mutex

	fire := func(k pendingKey) {
		// Refresh snapshot etag if event is snapshot_updated.
		if k.event == "snapshot_updated" {
			s.refreshSnapshotEtag()
		}
		etag := s.getSnapshotEtag()
		if k.event != "snapshot_updated" {
			if e, _, _, err := fileSHA256(k.path); err == nil {
				etag = e
			} else {
				etag = ""
			}
		}
		msg := WSMessage{
			Event:     k.event,
			Path:      filepath.Base(k.path),
			Etag:      "sha256:" + etag,
			Timestamp: time.Now().UTC().Format(time.RFC3339),
			Source:    k.source,
		}
		b, _ := json.Marshal(msg)
		s.hub.broadcast(b)
		pendingMu.Lock()
		delete(pending, k)
		pendingMu.Unlock()
	}

	classify := func(path string) (event, source string, ok bool) {
		cleanPath := filepath.Clean(path)
		if cleanPath == filepath.Clean(s.cfg.Snapshot) {
			return "snapshot_updated", "main", true
		}
		if cleanPath == filepath.Clean(s.cfg.StagingDKG) {
			return "staging_updated", "staging", true
		}
		if strings.HasPrefix(cleanPath, filepath.Clean(s.cfg.LogDir)+string(filepath.Separator)) {
			return "log_updated", "main", true
		}
		return "", "", false
	}

	for {
		select {
		case <-ctx.Done():
			return
		case <-s.closed:
			return
		case ev, ok := <-s.watcher.Events:
			if !ok {
				return
			}
			if ev.Op&(fsnotify.Write|fsnotify.Create|fsnotify.Rename|fsnotify.Remove) == 0 {
				continue
			}
			event, source, matched := classify(ev.Name)
			if !matched {
				continue
			}
			k := pendingKey{event: event, source: source, path: ev.Name}
			pendingMu.Lock()
			if t, exists := pending[k]; exists {
				t.Stop()
			}
			pending[k] = time.AfterFunc(debounce, func() { fire(k) })
			pendingMu.Unlock()
		case err, ok := <-s.watcher.Errors:
			if !ok {
				return
			}
			if s.cfg.Verbose {
				s.logger.Printf("watcher error: %v", err)
			}
		}
	}
}
