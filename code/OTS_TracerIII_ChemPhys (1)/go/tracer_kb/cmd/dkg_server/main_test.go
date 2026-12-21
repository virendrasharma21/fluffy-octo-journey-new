package main

import (
	"context"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// newTestServer spins up a Server against a temp directory that contains
// a fake snapshot, a snapshot-meta json, and an empty enrichment log dir.
// It returns the server, the temp dir, and a cleanup func.
func newTestServer(t *testing.T) (*Server, *httptest.Server, string) {
	t.Helper()
	tmp := t.TempDir()
	snapshot := filepath.Join(tmp, "dkg_snapshot.msgpack")
	meta := filepath.Join(tmp, "dkg_snapshot.meta.json")
	history := filepath.Join(tmp, "snapshot_history")
	main := filepath.Join(tmp, "dkg_enriched.json")
	staging := filepath.Join(tmp, "dkg_enriched.staging.json")
	logdir := filepath.Join(tmp, "enrichment_log")

	for _, d := range []string{history, logdir} {
		if err := os.MkdirAll(d, 0o755); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.WriteFile(snapshot, []byte("fake-msgpack-bytes"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(meta, []byte(`{"schema_version":1}`), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(main, []byte(`{"variables":[]}`), 0o644); err != nil {
		t.Fatal(err)
	}

	cfg := &Config{
		Port:         0,
		Snapshot:     snapshot,
		SnapshotMeta: meta,
		HistoryDir:   history,
		MainDKG:      main,
		StagingDKG:   staging,
		LogDir:       logdir,
		Verbose:      false,
	}
	logger := log.New(io.Discard, "", 0)
	s, err := NewServer(cfg, logger)
	if err != nil {
		t.Fatal(err)
	}
	ts := httptest.NewServer(s.Handler())
	t.Cleanup(func() {
		ts.Close()
		s.Close()
	})
	return s, ts, tmp
}

func TestHealth(t *testing.T) {
	_, ts, _ := newTestServer(t)
	resp, err := http.Get(ts.URL + "/health")
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		t.Fatalf("want 200, got %d", resp.StatusCode)
	}
	var body map[string]any
	if err := json.NewDecoder(resp.Body).Decode(&body); err != nil {
		t.Fatal(err)
	}
	if body["status"] != "ok" {
		t.Fatalf("want status ok, got %v", body["status"])
	}
	if _, ok := body["snapshot_etag"]; !ok {
		t.Fatalf("missing snapshot_etag in %v", body)
	}
}

// rawClient returns an http.Client whose transport does not auto-decompress
// gzip responses. This keeps Content-Encoding visible to the test.
func rawClient() *http.Client {
	tr := &http.Transport{DisableCompression: true}
	return &http.Client{Transport: tr}
}

func TestSnapshotETagAndIfNoneMatch(t *testing.T) {
	_, ts, _ := newTestServer(t)
	c := rawClient()
	req, _ := http.NewRequest("GET", ts.URL+"/snapshot", nil)
	req.Header.Set("Accept-Encoding", "gzip")
	resp, err := c.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		t.Fatalf("want 200, got %d", resp.StatusCode)
	}
	if ct := resp.Header.Get("Content-Type"); ct != "application/x-msgpack" {
		t.Fatalf("want msgpack content-type, got %q", ct)
	}
	if ce := resp.Header.Get("Content-Encoding"); ce != "gzip" {
		t.Fatalf("want gzip, got %q", ce)
	}
	etag := resp.Header.Get("ETag")
	if etag == "" || !strings.HasPrefix(etag, `"`) {
		t.Fatalf("missing/unquoted etag: %q", etag)
	}

	// Second request with If-None-Match should yield 304.
	req2, _ := http.NewRequest("GET", ts.URL+"/snapshot", nil)
	req2.Header.Set("If-None-Match", etag)
	req2.Header.Set("Accept-Encoding", "gzip")
	resp2, err := c.Do(req2)
	if err != nil {
		t.Fatal(err)
	}
	defer resp2.Body.Close()
	if resp2.StatusCode != http.StatusNotModified {
		t.Fatalf("want 304, got %d", resp2.StatusCode)
	}
}

func TestGzipEncoding(t *testing.T) {
	_, ts, _ := newTestServer(t)
	c := rawClient()
	req, _ := http.NewRequest("GET", ts.URL+"/snapshot/meta", nil)
	req.Header.Set("Accept-Encoding", "gzip")
	resp, err := c.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.Header.Get("Content-Encoding") != "gzip" {
		t.Fatalf("want gzip, got %q", resp.Header.Get("Content-Encoding"))
	}
	b, _ := io.ReadAll(resp.Body)
	if len(b) < 2 || b[0] != 0x1f || b[1] != 0x8b {
		t.Fatalf("body does not look gzip-compressed; first bytes=%x", b[:min(4, len(b))])
	}
}

func TestStagingDiscardWithoutStaging(t *testing.T) {
	_, ts, _ := newTestServer(t)
	req, _ := http.NewRequest(http.MethodPost, ts.URL+"/staging/discard", nil)
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusBadRequest {
		t.Fatalf("want 400, got %d", resp.StatusCode)
	}
}

func TestStagingPromoteRoundTrip(t *testing.T) {
	_, ts, tmp := newTestServer(t)
	staging := filepath.Join(tmp, "dkg_enriched.staging.json")
	main := filepath.Join(tmp, "dkg_enriched.json")
	if err := os.WriteFile(staging, []byte(`{"variables":[{"id":"v1"}]}`), 0o644); err != nil {
		t.Fatal(err)
	}
	req, _ := http.NewRequest(http.MethodPost, ts.URL+"/staging/promote", nil)
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		t.Fatalf("want 200, got %d", resp.StatusCode)
	}
	if _, err := os.Stat(main + ".bak"); err != nil {
		t.Fatalf("expected backup to exist: %v", err)
	}
	if _, err := os.Stat(staging); !os.IsNotExist(err) {
		t.Fatalf("expected staging to be gone, got err=%v", err)
	}
}

func TestEnrichmentLogList(t *testing.T) {
	_, ts, tmp := newTestServer(t)
	logdir := filepath.Join(tmp, "enrichment_log")
	file := filepath.Join(logdir, "pass_2_2026-04-10T00-00-00Z.ndjson")
	body := `{"pass":2,"field":"definitions"}` + "\n" + `{"pass":2,"field":"aliases"}` + "\n"
	if err := os.WriteFile(file, []byte(body), 0o644); err != nil {
		t.Fatal(err)
	}
	resp, err := http.Get(ts.URL + "/enrichment-log")
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	var items []LogFileInfo
	if err := json.NewDecoder(resp.Body).Decode(&items); err != nil {
		t.Fatal(err)
	}
	if len(items) != 1 {
		t.Fatalf("want 1 log, got %d", len(items))
	}
	if items[0].Pass != 2 || items[0].EntryCount != 2 {
		t.Fatalf("bad log metadata: %+v", items[0])
	}
}

// TestWatcherBroadcast verifies that a filesystem change in the log dir
// produces a WebSocket broadcast.
func TestWatcherBroadcast(t *testing.T) {
	s, ts, tmp := newTestServer(t)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	if err := s.StartWatcher(ctx); err != nil {
		t.Fatal(err)
	}

	// Open a WebSocket connection.
	wsURL := "http://" + strings.TrimPrefix(ts.URL, "http://") + "/ws"
	conn, msgCh, err := dialTestWebSocket(wsURL)
	if err != nil {
		t.Fatalf("ws dial: %v", err)
	}
	defer conn.Close()

	// Drain the initial snapshot_updated greeting.
	select {
	case m := <-msgCh:
		var wm WSMessage
		if err := json.Unmarshal(m, &wm); err != nil {
			t.Fatalf("bad initial msg: %v (%s)", err, m)
		}
		if wm.Event != "snapshot_updated" {
			t.Fatalf("want initial snapshot_updated, got %s", wm.Event)
		}
	case <-time.After(2 * time.Second):
		t.Fatal("timeout waiting for initial ws message")
	}

	// Create a new log file in the watched directory.
	logdir := filepath.Join(tmp, "enrichment_log")
	file := filepath.Join(logdir, "pass_1_probe.ndjson")
	if err := os.WriteFile(file, []byte(`{"probe":true}`+"\n"), 0o644); err != nil {
		t.Fatal(err)
	}

	// Await a log_updated broadcast (debounced 100ms).
	deadline := time.After(3 * time.Second)
	for {
		select {
		case m := <-msgCh:
			var wm WSMessage
			if err := json.Unmarshal(m, &wm); err == nil && wm.Event == "log_updated" {
				return
			}
		case <-deadline:
			t.Fatal("timeout waiting for log_updated broadcast")
		}
	}
}

// ---------- minimal ws client helpers for the test ----------

// dialTestWebSocket performs a raw RFC 6455 handshake against the test
// server and returns a net.Conn plus a channel of decoded payloads.
func dialTestWebSocket(urlStr string) (net.Conn, chan []byte, error) {
	u := strings.TrimPrefix(urlStr, "http://")
	host, path, _ := strings.Cut(u, "/")
	if path == "" {
		path = "ws"
	}
	conn, err := net.Dial("tcp", host)
	if err != nil {
		return nil, nil, err
	}
	req := "GET /" + path + " HTTP/1.1\r\n" +
		"Host: " + host + "\r\n" +
		"Upgrade: websocket\r\n" +
		"Connection: Upgrade\r\n" +
		"Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n" +
		"Sec-WebSocket-Version: 13\r\n\r\n"
	if _, err := conn.Write([]byte(req)); err != nil {
		conn.Close()
		return nil, nil, err
	}
	// Read until we see the end of headers ("\r\n\r\n"). Anything after
	// that is frame bytes which we must preserve for the frame reader.
	headerBuf := make([]byte, 0, 4096)
	one := make([]byte, 1)
	for {
		if _, err := io.ReadFull(conn, one); err != nil {
			conn.Close()
			return nil, nil, err
		}
		headerBuf = append(headerBuf, one[0])
		if len(headerBuf) >= 4 && string(headerBuf[len(headerBuf)-4:]) == "\r\n\r\n" {
			break
		}
		if len(headerBuf) > 8192 {
			conn.Close()
			return nil, nil, fmt.Errorf("handshake headers too long")
		}
	}
	if !strings.Contains(string(headerBuf), "101") {
		conn.Close()
		return nil, nil, fmt.Errorf("handshake failed: %s", headerBuf)
	}
	ch := make(chan []byte, 8)
	go readTestFrames(conn, ch)
	return conn, ch, nil
}

func readTestFrames(conn net.Conn, ch chan<- []byte) {
	defer close(ch)
	for {
		hdr := make([]byte, 2)
		if _, err := io.ReadFull(conn, hdr); err != nil {
			return
		}
		opcode := hdr[0] & 0x0f
		plen := int64(hdr[1] & 0x7f)
		switch plen {
		case 126:
			ext := make([]byte, 2)
			if _, err := io.ReadFull(conn, ext); err != nil {
				return
			}
			plen = int64(binary.BigEndian.Uint16(ext))
		case 127:
			ext := make([]byte, 8)
			if _, err := io.ReadFull(conn, ext); err != nil {
				return
			}
			plen = int64(binary.BigEndian.Uint64(ext))
		}
		payload := make([]byte, plen)
		if _, err := io.ReadFull(conn, payload); err != nil {
			return
		}
		if opcode == 0x1 || opcode == 0x2 || opcode == 0x0 {
			ch <- payload
		}
	}
}

func min(a, b int) int {
	if a < b {
		return a
	}
	return b
}
