#!/usr/bin/env bash
# Build finance graph IR (Go), run Rust centrality, sync artifacts for the TypeScript viewer.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/go"
go build -o "$ROOT/bin/financegraph" ./tracer_kb/cmd/financegraph
PY="${1:-$ROOT/data/File/financial_functions_03-04-2026_1 (4).py}"
ENR="${2:-$ROOT/data/enriched/enriched_graph.json}"
mkdir -p "$ROOT/data/graph" "$ROOT/graph-viewer/public"
"$ROOT/bin/financegraph" -py "$PY" -enriched "$ENR" -out "$ROOT/data/graph/finance_graph_ir.json"
ENRICHMENT="${3:-$ROOT/variable_enrichment_with_rag.json}"
if [ -f "$ENRICHMENT" ]; then
  echo "Using enrichment: $ENRICHMENT"
  cargo run --quiet --bin finance_graph_analyze -- \
    "$ROOT/data/graph/finance_graph_ir.json" \
    "$ENRICHMENT" \
    "$ROOT/data/graph/finance_graph_analyzed.json"
else
  echo "No enrichment file found; running without enrichment"
  cargo run --quiet --bin finance_graph_analyze -- \
    "$ROOT/data/graph/finance_graph_ir.json" \
    "$ROOT/data/graph/finance_graph_analyzed.json"
fi
cp "$ROOT/data/graph/finance_graph_ir.json" "$ROOT/graph-viewer/public/"
cp "$ROOT/data/graph/finance_graph_analyzed.json" "$ROOT/graph-viewer/public/"
cp "$ROOT/assets/branding/innodata-wordmark.svg" "$ROOT/graph-viewer/public/"
echo "Artifacts → $ROOT/data/graph/ and $ROOT/graph-viewer/public/"
echo "Viewer: cd graph-viewer && npm run dev"
