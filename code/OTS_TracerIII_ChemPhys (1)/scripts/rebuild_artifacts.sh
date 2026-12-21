#!/usr/bin/env bash
# rebuild_artifacts.sh — Tracer III RAG God-Tier Rebuild Pipeline
#
# Runs all rebuild steps in order:
#   1. Install Python dependencies
#   2. Build Rust BM25+RRF extension (maturin)
#   3. Build Go OCR extractor binary
#   4. Rebuild LanceDB tables (chunks, functions, bm25_index.pkl)
#   5. Build RAPTOR hierarchical index
#   6. Extract propositions
#
# Usage:
#   bash scripts/rebuild_artifacts.sh [--skip-ocr]
#
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"

# ── 1. Python deps ──────────────────────────────────────────────────────────
echo "==> Installing Python dependencies..."
uv pip install -e ".[ontology]" \
  rank-bm25 rich umap-learn hdbscan networkx tiktoken \
  google-generativeai fastapi uvicorn httpx \
  --quiet

# ── 2. Rust BM25+RRF extension ───────────────────────────────────────────────
echo "==> Building Rust tracer_bm25 extension..."
if command -v maturin &>/dev/null; then
  cd rust/bm25_rrf
  maturin develop --release 2>&1
  cd "$REPO"
  echo "  tracer_bm25 extension built OK"
else
  echo "  [warn] maturin not found — BM25 will use Python fallback"
  echo "  Install: pip install maturin && maturin develop --release (in rust/bm25_rrf)"
fi

# ── 3. Go OCR extractor ──────────────────────────────────────────────────────
echo "==> Building Go OCR extractor..."
if command -v go &>/dev/null; then
  cd go
  go build -o tracer_kb/cmd/ocr_extractor/ocr_extractor ./tracer_kb/cmd/ocr_extractor/
  cd "$REPO"
  echo "  Go ocr_extractor built OK"
else
  echo "  [warn] go not found — NeMo OCR will use Python asyncio fallback"
fi

# ── 4. LanceDB tables + BM25 index ──────────────────────────────────────────
echo "==> Rebuilding LanceDB tables and BM25 index..."
uv run python3 scripts/build_lancedb.py --rebuild

# ── 5. RAPTOR hierarchical index ─────────────────────────────────────────────
echo "==> Building RAPTOR tree (UMAP → HDBSCAN → Gemini summaries)..."
uv run python3 -c "
import asyncio, sys
sys.path.insert(0, 'python')
from tracer_kb.retrieval.raptor import Raptor
asyncio.run(Raptor().build_raptor_index(rebuild=True))
"

# ── 6. Propositions ──────────────────────────────────────────────────────────
echo "==> Extracting propositions (Gemini 2.5 Flash → atomic claims)..."
uv run python3 -c "
import asyncio, sys
sys.path.insert(0, 'python')
from tracer_kb.retrieval.propositions import PropositionExtractor
asyncio.run(PropositionExtractor().build_propositions_table(rebuild=True))
"

echo ""
echo "==> Rebuild complete. Final LanceDB status:"
uv run python3 -c "
import sys, lancedb
sys.path.insert(0, 'python')
db = lancedb.connect('lancedb')
for t in sorted(db.list_tables()):
    try:
        n = db.open_table(t).count_rows()
        print(f'  {t:<25} {n:>7} rows')
    except Exception as e:
        print(f'  {t:<25} ERROR: {e}')
"

echo ""
echo "==> Test basic search:"
uv run python3 scripts/query_rag.py search "DSCR formula" --hybrid --top-k 3 --output citations
