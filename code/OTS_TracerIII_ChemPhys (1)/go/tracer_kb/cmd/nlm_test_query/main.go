// Smoke test: spawn the NotebookLM MCP subprocess, send one query, print the result.
package main

import (
	"context"
	"encoding/json"
	"fmt"
	"os"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/enrichment"
)

func main() {
	log, _ := zap.NewDevelopment()
	ctx := context.Background()

	cacheDB := "/tmp/nlm_test_cache.db"
	cache, err := enrichment.NewGroundedResultCache(cacheDB)
	if err != nil {
		log.Fatal("cache", zap.Error(err))
	}
	defer cache.Close()

	notebookID := "b4558f75-10ee-4525-8c16-1f9dd15cf210"
	if id := os.Getenv("NOTEBOOKLM_NOTEBOOK_ID"); id != "" {
		notebookID = id
	}

	log.Info("connecting to NotebookLM MCP...", zap.String("notebook", notebookID))
	client, err := enrichment.NewNotebookLMClient(ctx, notebookID, "", cache, 0, log)
	if err != nil {
		log.Fatal("client", zap.Error(err))
	}
	defer client.Close()

	query := "Define the after-tax cost of debt formula and its components."
	if len(os.Args) > 1 {
		query = os.Args[1]
	}

	log.Info("sending query", zap.String("query", query))
	result, err := client.Query(ctx, query)
	if err != nil {
		log.Fatal("query", zap.Error(err))
	}

	out, _ := json.MarshalIndent(result, "", "  ")
	fmt.Println(string(out))
	log.Info("done", zap.Int("text_len", len(result.Text)))
}
