#!/usr/bin/env python3
"""
export_snapshot.py — Export LanceDB tables to JSON snapshots for static deployment.

When rag_server.py is not running (e.g. on CI, static hosting), the Go enrichment
pipeline and TypeScript viewer can still consume the pre-exported JSON files.

Exports:
  - LanceDB chunks → rag_index.json (compatible with build_rag.py format)
  - LanceDB functions → data/enriched/functions_enriched.json
  - LanceDB grounding_qa → data/ghost_enrichment/qa_report_live.json
  - LanceDB ghost_nodes → data/ghost_enrichment/ghost_nodes_live.json
  - LanceDB citations → data/ghost_enrichment/citations_live.json
  - LanceDB panel_content → data/enriched/enriched_graph_v2.json
  - Copies latest public assets to graph-viewer/public/

Usage:
    python3 scripts/export_snapshot.py
    python3 scripts/export_snapshot.py --table chunks      # one table only
    python3 scripts/export_snapshot.py --viewer-only       # viewer public/ only
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
LANCEDB_DIR = REPO_ROOT / "lancedb"


def _list_tables(db) -> list[str]:
    r = db.list_tables()
    return r.tables if hasattr(r, "tables") else list(r)


def _rows(db, table_name: str) -> list[dict[str, Any]]:
    """Return all rows from a table as list of dicts, stripping embedding fields."""
    tbl = db.open_table(table_name)
    rows = tbl.to_arrow().to_pylist()
    # Remove embedding arrays (large, not needed in JSON exports).
    return [{k: v for k, v in r.items() if k not in ("embedding", "_distance")} for r in rows]


def export_chunks(db) -> None:
    print("[export] chunks → rag_index.json", file=sys.stderr)
    rows = _rows(db, "chunks")
    # Rebuild rag_index.json — embeddings come from original rag_index.json.
    orig = json.loads((REPO_ROOT / "rag_index.json").read_text()) if (REPO_ROOT / "rag_index.json").exists() else {"chunks": []}
    orig_by_id = {c["chunk_id"]: c for c in orig.get("chunks", [])}
    out_chunks = []
    for r in rows:
        orig_chunk = orig_by_id.get(r["chunk_id"], {})
        out_chunks.append({
            "chunk_id": r["chunk_id"],
            "source": r.get("source", ""),
            "pages": json.loads(r.get("pages_json", "[]")),
            "text": r.get("text", ""),
            "word_count": r.get("word_count", 0),
            "embedding": orig_chunk.get("embedding", []),
        })
    existing_meta = orig.get("metadata", {})
    out = {
        "metadata": {**existing_meta, "exported_at": datetime.now(timezone.utc).isoformat()},
        "chunks": out_chunks,
    }
    (REPO_ROOT / "rag_index.json").write_text(
        json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
    print(f"  [export] ✓ {len(out_chunks)} chunks", file=sys.stderr)


def export_ghost_nodes(db) -> None:
    print("[export] ghost_nodes → data/ghost_enrichment/ghost_nodes_live.json", file=sys.stderr)
    rows = _rows(db, "ghost_nodes")
    if not rows:
        print("  [export] ghost_nodes table empty — skipping", file=sys.stderr)
        return
    out = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "count": len(rows),
        "ghost_nodes": rows,
    }
    path = REPO_ROOT / "data" / "ghost_enrichment" / "ghost_nodes_live.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2))
    print(f"  [export] ✓ {len(rows)} ghost nodes", file=sys.stderr)


def export_grounding_qa(db) -> None:
    print("[export] grounding_qa → data/ghost_enrichment/qa_report_live.json", file=sys.stderr)
    rows = _rows(db, "grounding_qa")
    if not rows:
        print("  [export] grounding_qa table empty — skipping", file=sys.stderr)
        return
    scores = [float(r.get("grounding_score", 0)) for r in rows]
    needs_review = [r for r in rows if r.get("review_flag") == "NEEDS_REVIEW"]
    out = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "total_params": len(rows),
        "avg_grounding_score": round(sum(scores) / max(1, len(scores)), 4),
        "needs_review_count": len(needs_review),
        "rows": rows,
    }
    path = REPO_ROOT / "data" / "ghost_enrichment" / "qa_report_live.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2))
    print(f"  [export] ✓ {len(rows)} grounding QA rows", file=sys.stderr)


def export_citations(db) -> None:
    print("[export] citations → data/ghost_enrichment/citations_live.json", file=sys.stderr)
    rows = _rows(db, "citations")
    if not rows:
        print("  [export] citations table empty — skipping", file=sys.stderr)
        return
    path = REPO_ROOT / "data" / "ghost_enrichment" / "citations_live.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"count": len(rows), "citations": rows}, indent=2))
    print(f"  [export] ✓ {len(rows)} citations", file=sys.stderr)


def export_panel_content(db) -> None:
    print("[export] panel_content → data/enriched/enriched_graph_v2.json", file=sys.stderr)
    rows = _rows(db, "panel_content")
    if not rows:
        print("  [export] panel_content table empty — skipping", file=sys.stderr)
        return
    equations = [{
        "func_name": r.get("func_name", ""),
        "formal_definition": r.get("formal_definition", ""),
        "use_case": r.get("use_case", ""),
        "review_status": "LLM_GENERATED_GROUNDED",
        "common_errors": r.get("common_errors", ""),
        "exception_cases": r.get("exception_cases", ""),
    } for r in rows]
    out = {"equations": equations}
    path = REPO_ROOT / "data" / "enriched" / "enriched_graph_v2.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2))
    print(f"  [export] ✓ {len(equations)} panel content rows", file=sys.stderr)


def update_viewer_public() -> None:
    print("[export] updating graph-viewer/public/", file=sys.stderr)
    pub = REPO_ROOT / "graph-viewer" / "public"
    pub.mkdir(parents=True, exist_ok=True)
    for fname in ("finance_graph_ir.json", "finance_graph_analyzed.json"):
        src = REPO_ROOT / "data" / "graph" / fname
        if src.exists():
            import shutil
            shutil.copy2(src, pub / fname)
            print(f"  [export] ✓ copied {fname}", file=sys.stderr)


def main() -> None:
    ap = argparse.ArgumentParser(description="Export LanceDB to JSON snapshots.")
    ap.add_argument("--table", help="Export only this table")
    ap.add_argument("--viewer-only", action="store_true", help="Only update viewer public/")
    args = ap.parse_args()

    if args.viewer_only:
        update_viewer_public()
        return

    import lancedb  # noqa: PLC0415
    db = lancedb.connect(str(LANCEDB_DIR))
    tables = _list_tables(db)

    exporters = {
        "chunks":       export_chunks,
        "ghost_nodes":  export_ghost_nodes,
        "grounding_qa": export_grounding_qa,
        "citations":    export_citations,
        "panel_content": export_panel_content,
    }

    if args.table:
        if args.table not in exporters:
            print(f"Unknown table: {args.table}. Choose from: {list(exporters)}", file=sys.stderr)
            sys.exit(1)
        if args.table in tables:
            exporters[args.table](db)
        else:
            print(f"Table {args.table} not in LanceDB", file=sys.stderr)
    else:
        for tname, fn in exporters.items():
            if tname in tables:
                fn(db)
        update_viewer_public()

    print("[export] snapshot complete", file=sys.stderr)


if __name__ == "__main__":
    main()
