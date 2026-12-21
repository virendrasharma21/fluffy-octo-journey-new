// Command dkg_server is the HTTP + WebSocket server for the DKG pipeline.
//
// It serves the pre-built msgpack snapshot, metadata, enrichment audit logs,
// and the staging promotion controls described in
// docs/spec/dkg-pipeline.md §4. It watches the snapshot file, the staging
// file (if present), and the enrichment log directory via fsnotify and
// pushes WebSocket messages to all connected clients on change.
//
// Usage:
//
//	dkg_server --port 8787 \
//	  --snapshot graph-viewer/public/dkg_snapshot.msgpack \
//	  --snapshot-meta graph-viewer/public/dkg_snapshot.meta.json \
//	  --history-dir data/graph/snapshot_history \
//	  --main-dkg data/graph/dkg_enriched.json \
//	  --staging-dkg data/graph/dkg_enriched.staging.json \
//	  --log-dir data/graph/enrichment_log \
//	  --verbose
package main

import (
	"context"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

// Config captures every configurable path/port flag.
type Config struct {
	Port         int
	Snapshot     string
	SnapshotMeta string
	HistoryDir   string
	MainDKG      string
	StagingDKG   string
	LogDir       string
	Verbose      bool
}

// parseFlags wires the CLI flags with sane repo-root defaults.
func parseFlags(args []string) (*Config, error) {
	fs := flag.NewFlagSet("dkg_server", flag.ContinueOnError)
	cfg := &Config{}
	fs.IntVar(&cfg.Port, "port", 8787, "HTTP port")
	fs.StringVar(&cfg.Snapshot, "snapshot", "graph-viewer/public/dkg_snapshot.msgpack", "path to dkg_snapshot.msgpack")
	fs.StringVar(&cfg.SnapshotMeta, "snapshot-meta", "graph-viewer/public/dkg_snapshot.meta.json", "path to dkg_snapshot.meta.json")
	fs.StringVar(&cfg.HistoryDir, "history-dir", "data/graph/snapshot_history", "snapshot history directory")
	fs.StringVar(&cfg.MainDKG, "main-dkg", "data/graph/dkg_enriched.json", "main dkg_enriched.json path")
	fs.StringVar(&cfg.StagingDKG, "staging-dkg", "data/graph/dkg_enriched.staging.json", "staging dkg json path")
	fs.StringVar(&cfg.LogDir, "log-dir", "data/graph/enrichment_log", "enrichment log directory")
	fs.BoolVar(&cfg.Verbose, "verbose", false, "verbose logging")
	if err := fs.Parse(args); err != nil {
		return nil, err
	}
	return cfg, nil
}

func main() {
	cfg, err := parseFlags(os.Args[1:])
	if err != nil {
		log.Fatalf("flag parse: %v", err)
	}
	logger := log.New(os.Stderr, "[dkg_server] ", log.LstdFlags|log.Lmicroseconds)

	srv, err := NewServer(cfg, logger)
	if err != nil {
		logger.Fatalf("server init: %v", err)
	}

	ctx, cancel := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer cancel()

	addr := fmt.Sprintf(":%d", cfg.Port)
	httpSrv := &http.Server{
		Addr:              addr,
		Handler:           srv.Handler(),
		ReadHeaderTimeout: 10 * time.Second,
	}

	go func() {
		logger.Printf("listening on %s (snapshot=%s)", addr, cfg.Snapshot)
		if err := httpSrv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			logger.Printf("http server error: %v", err)
			cancel()
		}
	}()

	// Start the filesystem watcher + debounced broadcaster.
	if err := srv.StartWatcher(ctx); err != nil {
		logger.Printf("watcher init (non-fatal): %v", err)
	}

	<-ctx.Done()
	logger.Printf("shutdown: stopping watcher and closing ws clients")
	srv.Close()

	shutdownCtx, cancelShutdown := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancelShutdown()
	if err := httpSrv.Shutdown(shutdownCtx); err != nil {
		logger.Printf("http shutdown: %v", err)
	}
	logger.Printf("bye")
}
