// Package orchestrator is the Go orchestration layer for TRACER (concurrency, rate limits, LLM providers).
// For raw HTTP, prefer [net/http] from the standard library; Resty adds retries/middleware.
// Direct dependencies are registered here so `go mod tidy` retains them until call sites land.
package orchestrator

import (
	_ "github.com/apache/arrow-go/v18/arrow"
	_ "github.com/apache/arrow-go/v18/parquet"
	_ "github.com/go-resty/resty/v2"
	_ "github.com/google/flatbuffers/go"
	_ "github.com/invopop/jsonschema"
	_ "github.com/liushuangls/go-anthropic"
	_ "github.com/marcboeker/go-duckdb"
	_ "github.com/pelletier/go-toml/v2"
	_ "github.com/sashabaranov/go-openai"
	_ "github.com/sourcegraph/conc"

	// Stdlib-adjacent rate limiting (use golang.org/x/time/rate).
	_ "golang.org/x/time/rate"

	_ "google.golang.org/grpc"
	_ "google.golang.org/protobuf/reflect/protoreflect"
	_ "modernc.org/sqlite"
)
