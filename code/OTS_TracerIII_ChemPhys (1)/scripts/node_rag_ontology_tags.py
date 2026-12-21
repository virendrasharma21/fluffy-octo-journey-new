#!/usr/bin/env python3
"""Build ``node_rag_ontology_tags.json`` — three-stage pipeline:
  Stage 1  Harvest: deterministic tags from enrichment + IR domain/constraints
  Stage 2  Embed-filter: cosine candidates from ontology prototypes
  Stage 3  LLM-classify: Gemini Flash primary, Claude Opus arbiter

Requires: OPENROUTER_API_KEY (embed + Gemini), ANTHROPIC_API_KEY (Claude arbiter).
Install:  pip install -e ".[ontology]"

Example:
  python scripts/node_rag_ontology_tags.py \\
    --ir data/graph/finance_graph_ir.json \\
    --enrichment variable_enrichment_with_rag.json \\
    --lancedb lancedb \\
    --constraint-graph constraint_graph_ir.json \\
    --out data/graph/node_rag_ontology_tags.json
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "python"))

from python.tracer_kb.ontology.rag_ontology_bridge import run_ontology_rag_pipeline  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description="Three-stage ontology tag pipeline.")
    ap.add_argument("--ir", type=Path, default=REPO_ROOT / "data/graph/finance_graph_ir.json")
    ap.add_argument("--enrichment", type=Path, default=REPO_ROOT / "variable_enrichment_with_rag.json")
    ap.add_argument("--lancedb", type=Path, default=REPO_ROOT / "lancedb")
    ap.add_argument("--constraint-graph", type=Path, default=REPO_ROOT / "constraint_graph_ir.json")
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "data/graph/node_rag_ontology_tags.json")
    ap.add_argument("--cache-dir", type=Path, default=None)
    ap.add_argument("--ontology-threshold", type=float, default=0.42)
    ap.add_argument("--ir-layer-threshold", type=float, default=0.38)
    ap.add_argument("--rag-top-k", type=int, default=8)
    ap.add_argument("--embed-top-n", type=int, default=6, help="Max embedding candidates per category sent to LLM")
    ap.add_argument("--ir-layer-top-n", type=int, default=24)
    ap.add_argument("--llm-batch-size", type=int, default=10, help="Equations per LLM batch (for progress logging)")
    ap.add_argument("--no-constraint-graph", action="store_true")
    ap.add_argument("--skip-llm", action="store_true", help="Use harvest+embed only (no LLM calls)")
    ap.add_argument("--no-enrichment", action="store_true")
    args = ap.parse_args()

    cg = None if args.no_constraint_graph else args.constraint_graph
    en = None if args.no_enrichment else args.enrichment

    run_ontology_rag_pipeline(
        ir_path=args.ir.resolve(),
        lancedb_dir=args.lancedb.resolve(),
        enrichment_path=en.resolve() if en else None,
        constraint_graph_path=cg.resolve() if cg else None,
        out_path=args.out.resolve(),
        ontology_threshold=args.ontology_threshold,
        ir_layer_threshold=args.ir_layer_threshold,
        rag_top_k=args.rag_top_k,
        embed_top_n=args.embed_top_n,
        ir_layer_top_n=args.ir_layer_top_n,
        cache_dir=args.cache_dir.resolve() if args.cache_dir else None,
        llm_batch_size=args.llm_batch_size,
        skip_llm=args.skip_llm,
        log_line=lambda m: print(m, file=sys.stderr),
    )


if __name__ == "__main__":
    main()
