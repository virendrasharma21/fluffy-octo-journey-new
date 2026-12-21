// Command ingest runs the Tracer KB node ingestion pipeline.
//
// Usage:
//
//	ingest [flags]
//
// Required environment variables:
//
//	ANTHROPIC_API_KEY   — Claude Sonnet 4.6 (semantic synthesis + gap-fill)
//	OPENAI_API_KEY      — GPT-5.4 nano (response formatting)
//	FIREWORKS_API_KEY   — DeepSeek V3.2, Kimi K2 0905, MiniMax M2.5
//	OPENROUTER_API_KEY  — Nemotron (query rewriting), GLM-5V-Turbo (vision)
//	PERPLEXITY_API_KEY  — Perplexity web search fallback
//	NEO4J_URI           — Neo4j bolt URI (e.g. bolt://localhost:7687)
//	NEO4J_USER          — Neo4j username
//	NEO4J_PASSWORD      — Neo4j password
//
//	NEO4J_SKIP=1        — skip Neo4j connection; graph writes are no-ops (local smoke runs)
//
// If variables above are unset, the binary loads repo-root .env when found (see internal/envbootstrap).
//
// Optional:
//
//	NOTEBOOKLM_NOTEBOOK_ID    — NotebookLM notebook ID (default from notebooklm-config.json)
//	NOTEBOOKLM_CONFIG         — Path to notebooklm-config.json (default: notebooklm-config.json)
//	NOTEBOOKLM_RPS            — Courtesy rate limit for NotebookLM (default: uncapped)
//	SYMPY_SERVICE_ADDR        — SymPy rendering service address (default: http://localhost:50051)
//	CHECKPOINT_DB             — DuckDB checkpoint path (default: pipeline_checkpoint.db)
//	CACHE_DB                  — DuckDB cache path (default: grounding_cache.db)
//	POOL_SIZE                 — Stage 2 goroutine pool size (default: 8)
//	MODEL_PASS2 etc.          — Override model selection per task
//
// Flags:
//
//	-csv path   — load finance_equations_subcategorized-style CSV (NotebookLM queries include each full row)
//	-limit N    — with -csv, process at most N data rows (0 = all)
package main

import (
	"context"
	"flag"
	"fmt"
	"os"
	"runtime"
	"strconv"
	"strings"

	"github.com/neo4j/neo4j-go-driver/v5/neo4j"
	"go.uber.org/zap"
	"golang.org/x/time/rate"

	"tracer-iii/orchestrator/tracer_kb/internal/enrichment"
	"tracer-iii/orchestrator/tracer_kb/internal/envbootstrap"
	"tracer-iii/orchestrator/tracer_kb/internal/graph"
	"tracer-iii/orchestrator/tracer_kb/internal/ingestion"
	"tracer-iii/orchestrator/tracer_kb/internal/rendering"
	"tracer-iii/orchestrator/tracer_kb/internal/rubric"
)

func main() {
	envbootstrap.LoadDotenv("")

	csvPath := flag.String("csv", "", "path to finance_equations_subcategorized-style CSV")
	pyPath := flag.String("py", "", "path to financial_functions_*.py (structured docstring functions)")
	limit := flag.Int("limit", 0, "max rows/functions to ingest (0 = all)")
	flag.Parse()

	log, err := zap.NewProduction()
	if err != nil {
		fmt.Fprintln(os.Stderr, "failed to init logger:", err)
		os.Exit(1)
	}
	defer log.Sync() //nolint:errcheck

	if err := run(log, *csvPath, *pyPath, *limit); err != nil {
		log.Fatal("pipeline failed", zap.Error(err))
	}
}

func run(log *zap.Logger, csvPath, pyPath string, limit int) error {
	ctx := context.Background()

	// --- Configuration ---
	skipNeo := strings.EqualFold(strings.TrimSpace(os.Getenv("NEO4J_SKIP")), "1") ||
		strings.EqualFold(strings.TrimSpace(os.Getenv("NEO4J_SKIP")), "true")

	checkpointDB := envOr("CHECKPOINT_DB", "pipeline_checkpoint.db")
	cacheDB := envOr("CACHE_DB", "grounding_cache.db")
	sympyAddr := envOr("SYMPY_SERVICE_ADDR", "http://localhost:50051")
	nlmConfig := envOr("NOTEBOOKLM_CONFIG", "notebooklm-config.json")
	notebookID := strings.TrimSpace(os.Getenv("NOTEBOOKLM_NOTEBOOK_ID"))
	if notebookID == "" {
		if cfgAbs, err := enrichment.ResolveNotebookLMConfigPath(nlmConfig); err == nil {
			if id, err := enrichment.LoadNotebookIDFromConfig(cfgAbs); err == nil {
				notebookID = id
			}
		}
	}
	if notebookID == "" {
		notebookID = "b4558f75-10ee-4525-8c16-1f9dd15cf210"
	}
	poolSize := envInt("POOL_SIZE", runtime.NumCPU()*2)
	nlmRPS := envFloat("NOTEBOOKLM_RPS", 0) // 0 = uncapped (Ultra tier)

	log.Info("tracer-kb ingest starting",
		zap.Bool("neo4j_skip", skipNeo),
		zap.Int("pool_size", poolSize),
		zap.String("sympy_addr", sympyAddr),
		zap.String("notebooklm_notebook_id", notebookID),
		zap.String("csv_path", csvPath),
		zap.String("py_path", pyPath),
		zap.Int("limit", limit))

	// --- Infrastructure ---
	var neoCloser func(context.Context) error
	var graphBridge graph.Neo4jWriter
	if skipNeo {
		log.Warn("NEO4J_SKIP enabled — Neo4j writes discarded")
		noop := graph.NewNoopNeo4jBridge(log)
		graphBridge = noop
		neoCloser = noop.Close
	} else {
		neo4jURI := requireEnv("NEO4J_URI")
		neo4jUser := requireEnv("NEO4J_USER")
		neo4jPassword := requireEnv("NEO4J_PASSWORD")
		log.Info("neo4j", zap.String("uri", neo4jURI))
		neo4jBridge, err := graph.NewNeo4jBridge(ctx,
			neo4jURI,
			neo4j.BasicAuth(neo4jUser, neo4jPassword, ""),
			log,
		)
		if err != nil {
			return fmt.Errorf("neo4j: %w", err)
		}
		graphBridge = neo4jBridge
		neoCloser = neo4jBridge.Close
	}
	if neoCloser != nil {
		defer func() { _ = neoCloser(ctx) }()
	}

	registry, err := graph.NewNodeRegistry(ctx, checkpointDB, log)
	if err != nil {
		return fmt.Errorf("registry: %w", err)
	}
	defer registry.Close() //nolint:errcheck

	emitter := graph.NewEdgeEmitter(registry, graphBridge, log)

	cache, err := enrichment.NewGroundedResultCache(cacheDB)
	if err != nil {
		return fmt.Errorf("cache: %w", err)
	}
	defer cache.Close() //nolint:errcheck

	// --- Enrichment clients ---
	router := enrichment.NewModelRouter()

	nlmClient, err := enrichment.NewNotebookLMClient(ctx, notebookID, nlmConfig, cache,
		nlmRPS, log)
	if err != nil {
		// NotebookLM is optional — log a warning and continue with Perplexity + gap-fill.
		log.Warn("NotebookLM MCP unavailable — falling back to Perplexity only", zap.Error(err))
		nlmClient = nil
	}
	if nlmClient != nil {
		defer nlmClient.Close()
	}

	plxClient := enrichment.NewPerplexityClient(cache, log)
	rewriter := enrichment.NewQueryRewriter(router, log)
	grounder := enrichment.NewGrounder(nlmClient, plxClient, rewriter, log)

	sympyClient := rendering.NewSympyClient(sympyAddr, log)

	semantic := enrichment.NewSemanticEnricher(nlmClient, plxClient, rewriter, router, log)
	gapFiller := enrichment.NewGapFiller(router, 0, log)
	rubricGen := rubric.NewGenerator(router, log)

	// --- Ingestion pipeline ---
	varRegistry := ingestion.NewVariableRegistry(grounder, emitter, log)
	parser := ingestion.NewParser(router, log)
	deduplicator := ingestion.NewDeduplicator(sympyClient, log)
	scavenger := ingestion.NewScavenger()

	pipeline := ingestion.NewPipeline(
		ingestion.Config{
			PoolSize:         poolSize,
			RunID:            "run-001",
			NotebookLMConfig: nlmConfig,
			CheckpointDBPath: checkpointDB,
			CacheDBPath:      cacheDB,
		},
		scavenger, parser, deduplicator, varRegistry,
		emitter, semantic, gapFiller, rubricGen,
		log,
	)

	var result graph.BuildResult
	if pyPath != "" {
		frags, lerr := ingestion.LoadFinancePyFunctions(pyPath, limit)
		if lerr != nil {
			return fmt.Errorf("load py: %w", lerr)
		}
		if len(frags) == 0 {
			return fmt.Errorf("py produced zero fragments: %s", pyPath)
		}
		log.Info("loaded py fragments", zap.Int("count", len(frags)))
		br, rerr := pipeline.RunWithFragments(ctx, frags, nil, nil)
		if rerr != nil {
			return fmt.Errorf("pipeline run: %w", rerr)
		}
		result = *br
	} else if csvPath != "" {
		frags, lerr := ingestion.LoadFinanceEquationsCSV(csvPath, limit)
		if lerr != nil {
			return fmt.Errorf("load csv: %w", lerr)
		}
		if len(frags) == 0 {
			return fmt.Errorf("csv produced zero fragments: %s", csvPath)
		}
		log.Info("loaded csv fragments", zap.Int("count", len(frags)))
		br, rerr := pipeline.RunWithFragments(ctx, frags, nil, nil)
		if rerr != nil {
			return fmt.Errorf("pipeline run: %w", rerr)
		}
		result = *br
	} else {
		sources := []ingestion.RawSource{
			{
				URI:        "https://data.sec.gov/api/xbrl/frames/us-gaap/NetIncomeLoss/USD/CY2023Q4I.json",
				Domain:     "Corporate Finance",
				SourceType: "xbrl",
			},
			{
				URI:        "https://raw.githubusercontent.com/numpy/numpy-financial/main/numpy_financial/_financial.py",
				Domain:     "Capital Markets",
				SourceType: "github",
			},
		}
		br, rerr := pipeline.Run(ctx, sources, nil, nil)
		if rerr != nil {
			return fmt.Errorf("pipeline run: %w", rerr)
		}
		result = *br
	}

	log.Info("ingestion complete",
		zap.Int("equations", result.EquationCount),
		zap.Int("variables", result.VariableCount),
		zap.Int("terms", result.TermCount),
		zap.Int("constraints", result.ConstraintCount))
	return nil
}

// --- Helper functions ---

func requireEnv(key string) string {
	v := os.Getenv(key)
	if v == "" {
		fmt.Fprintf(os.Stderr, "required env var %s is not set\n", key)
		os.Exit(1)
	}
	return v
}

func envOr(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

func envInt(key string, fallback int) int {
	if v := os.Getenv(key); v != "" {
		if n, err := strconv.Atoi(v); err == nil {
			return n
		}
	}
	return fallback
}

func envFloat(key string, fallback float64) float64 {
	if v := os.Getenv(key); v != "" {
		if f, err := strconv.ParseFloat(v, 64); err == nil {
			return f
		}
	}
	return fallback
}

// Ensure rate is used (it's used in NewNotebookLMClient).
var _ = rate.NewLimiter
