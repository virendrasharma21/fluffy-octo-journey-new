// Command maze_overlay ingests a MazeOverlay JSON file produced by the Python
// extraction pipeline into a Neo4j graph database, then optionally runs
// analysis Cypher queries and outputs metrics to stdout.
//
// Usage:
//
//	maze_overlay -overlay maze_overlay.json \
//	             -neo4j bolt://localhost:7687 \
//	             -user neo4j -password secret \
//	             [-checkpoint /tmp/maze_ckpt] \
//	             [-concurrency 8] \
//	             [-script-only] \
//	             [-script-out /tmp/maze_merge.cypher]
package main

import (
	"context"
	"flag"
	"fmt"
	"log/slog"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/neo4j/neo4j-go-driver/v5/neo4j"

	"tracer-iii/orchestrator/tracer_kb/internal/envbootstrap"
	"tracer-iii/orchestrator/tracer_kb/internal/maze"
)

func main() {
	if err := run(); err != nil {
		slog.Error("maze_overlay failed", "err", err)
		os.Exit(1)
	}
}

func run() error {
	envbootstrap.LoadDotenv("")

	// ── Flags ─────────────────────────────────────────────────────────────
	overlayPath := flag.String("overlay", "", "Path to maze_overlay.json (required)")
	neo4jURI := flag.String("neo4j", "bolt://localhost:7687", "Neo4j bolt URI")
	neo4jUser := flag.String("user", "neo4j", "Neo4j username")
	neo4jPass := flag.String("password", "", "Neo4j password (or set NEO4J_PASSWORD env var)")
	concurrency := flag.Int("concurrency", 8, "Max concurrent Neo4j goroutines")
	checkpointDir := flag.String("checkpoint", "", "Directory for resume checkpoints (optional)")
	scriptOnly := flag.Bool("script-only", false, "Generate Cypher script, do not write to Neo4j")
	scriptOut := flag.String("script-out", "", "Write generated Cypher to this file (requires -script-only)")
	timeoutSec := flag.Int("timeout", 300, "Total pipeline timeout in seconds")
	flag.Parse()

	if *overlayPath == "" {
		flag.Usage()
		return fmt.Errorf("--overlay is required")
	}

	// Prefer env var for password to avoid shell history leakage.
	password := *neo4jPass
	if env := os.Getenv("NEO4J_PASSWORD"); env != "" {
		password = env
	}

	// ── Context with graceful shutdown ─────────────────────────────────────
	ctx, cancel := context.WithTimeout(context.Background(), time.Duration(*timeoutSec)*time.Second)
	defer cancel()

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, os.Interrupt, syscall.SIGTERM)
	go func() {
		<-sigCh
		slog.Warn("interrupt received, cancelling pipeline")
		cancel()
	}()

	// ── Load and validate overlay ──────────────────────────────────────────
	slog.Info("loading maze overlay", "path", *overlayPath)
	overlay, err := maze.Load(*overlayPath)
	if err != nil {
		return fmt.Errorf("load overlay: %w", err)
	}
	slog.Info("overlay loaded",
		"scenario_id", overlay.ScenarioID,
		"nodes", len(overlay.Nodes),
		"pipeline_version", overlay.PipelineVersion)

	// ── Script-only mode ───────────────────────────────────────────────────
	if *scriptOnly {
		script, err := maze.BuildCypherMergeScript(overlay)
		if err != nil {
			return fmt.Errorf("build script: %w", err)
		}
		if *scriptOut != "" {
			if err := os.WriteFile(*scriptOut, []byte(script), 0o644); err != nil {
				return fmt.Errorf("write script: %w", err)
			}
			slog.Info("Cypher script written", "path", *scriptOut)
		} else {
			fmt.Println(script)
		}
		return nil
	}

	// ── Neo4j connection ───────────────────────────────────────────────────
	driver, err := neo4j.NewDriverWithContext(*neo4jURI,
		neo4j.BasicAuth(*neo4jUser, password, ""))
	if err != nil {
		return fmt.Errorf("neo4j driver: %w", err)
	}
	defer func() { _ = driver.Close(ctx) }()

	if err := driver.VerifyConnectivity(ctx); err != nil {
		return fmt.Errorf("neo4j connectivity: %w", err)
	}

	sessionFactory := func() maze.Neo4jSession {
		return driver.NewSession(ctx, neo4j.SessionConfig{AccessMode: neo4j.AccessModeWrite})
	}

	// ── Phase 1–3: Write nodes + intra + cross-layer edges ────────────────
	writer := maze.NewMazeWriter(sessionFactory, *concurrency, *checkpointDir)
	if err := writer.Write(ctx, overlay); err != nil {
		return fmt.Errorf("writer: %w", err)
	}

	// ── Phase 4: Cross-layer linking verification ─────────────────────────
	slog.Info("verifying cross-layer edge targets")
	linker := maze.NewCrossLayerLinker(sessionFactory)
	if err := linker.VerifyAndLink(ctx, overlay); err != nil {
		return fmt.Errorf("linker: %w", err)
	}

	// ── Phase 5: Diff report ───────────────────────────────────────────────
	slog.Info("running diff report")
	report, err := linker.Diff(ctx, overlay)
	if err != nil {
		return fmt.Errorf("diff: %w", err)
	}
	if len(report.MissingNodes) > 0 {
		slog.Warn("nodes still missing in graph", "count", len(report.MissingNodes))
		for _, id := range report.MissingNodes {
			slog.Debug("missing node", "id", id)
		}
	}
	if len(report.UnresolvableCrossIDs) > 0 {
		slog.Warn("unresolvable cross-layer targets", "count", len(report.UnresolvableCrossIDs))
		for _, id := range report.UnresolvableCrossIDs {
			slog.Debug("unresolvable", "id", id)
		}
	}

	// ── Phase 6: Analysis Cypher queries ──────────────────────────────────
	sess := sessionFactory()
	slog.Info("computing maze difficulty score")
	if err := runAnalysisQuery(ctx, sess, "difficulty_score",
		maze.CypherMazeDifficultyScore, map[string]any{"scenario_id": overlay.ScenarioID}); err != nil {
		slog.Warn("difficulty score query failed", "err", err)
	}

	if err := runAnalysisQuery(ctx, sess, "narrowest_corridor",
		maze.CypherNarrowestCorridor, map[string]any{"scenario_id": overlay.ScenarioID}); err != nil {
		slog.Warn("narrowest corridor query failed", "err", err)
	}

	if err := runAnalysisQuery(ctx, sess, "gate_coverage",
		maze.CypherGateCoverage, map[string]any{"scenario_id": overlay.ScenarioID}); err != nil {
		slog.Warn("gate coverage query failed", "err", err)
	}

	slog.Info("maze_overlay ingestion complete", "scenario_id", overlay.ScenarioID)
	return nil
}

// runAnalysisQuery executes one of the Cypher analysis constants and logs the
// first record to stdout as a diagnostic summary.
func runAnalysisQuery(ctx context.Context, sess maze.Neo4jSession, name, cypher string, params map[string]any) error {
	result, err := sess.Run(ctx, cypher, params)
	if err != nil {
		return err
	}
	if result.Next(ctx) {
		rec := result.Record()
		slog.Info("analysis result", "query", name, "record", rec.AsMap())
	}
	return result.Err()
}
