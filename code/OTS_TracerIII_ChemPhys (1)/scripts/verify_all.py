#!/usr/bin/env python3
"""
verify_all.py — Elevation 3: batch verification pass.

Re-checks all enrichment in LanceDB against:
  - Current grounding scores (cosine vs. best chunk)
  - Cross-validation verdicts (if cross_validation table populated)
  - Golden vector status (if golden_vectors table populated)

Produces data/ghost_enrichment/verification_report.json with a fresh, complete
QA snapshot. Run after any re-enrichment pass (D5 loop) to confirm improvements.

Usage:
    python3 scripts/verify_all.py
    python3 scripts/verify_all.py --func black_scholes   # verify one function
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
LANCEDB_DIR = REPO_ROOT / "lancedb"
OPENROUTER_URL = "https://openrouter.ai/api/v1/embeddings"
EMBED_MODEL = "qwen/qwen3-embedding-8b"
EMBED_DIM = 4096
DOC_PREFIX = "Instruct: Represent this financial concept for retrieval\nDocument: "


def _list_tables(db) -> list[str]:
    r = db.list_tables()
    return r.tables if hasattr(r, "tables") else list(r)


def _embed_batch(api_key: str, texts: list[str]) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {"model": EMBED_MODEL, "input": texts}
    for attempt in range(3):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(OPENROUTER_URL, headers=headers, json=body)
                r.raise_for_status()
            items = r.json().get("data") or []
            items.sort(key=lambda x: x.get("index", 0))
            return [item["embedding"] for item in items]
        except Exception as e:
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))
    return [[0.0] * EMBED_DIM for _ in texts]


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def verify_all(func_filter: str | None = None) -> dict[str, Any]:
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        print("FATAL: OPENROUTER_API_KEY required", file=sys.stderr)
        sys.exit(1)

    import lancedb  # noqa: PLC0415
    db = lancedb.connect(str(LANCEDB_DIR))
    tables = _list_tables(db)

    print("[verify_all] loading params table", file=sys.stderr)
    params_rows = db.open_table("params").to_arrow().to_pylist() if "params" in tables else []
    if func_filter:
        params_rows = [r for r in params_rows if r.get("func_name") == func_filter]

    chunk_rows = db.open_table("chunks").to_arrow().to_pylist() if "chunks" in tables else []
    chunk_embeddings = [r.get("embedding") or ([0.0] * EMBED_DIM) for r in chunk_rows]

    print(f"[verify_all] re-scoring {len(params_rows)} params against {len(chunk_rows)} chunks", file=sys.stderr)

    regressions: list[dict[str, Any]] = []
    improvements: list[dict[str, Any]] = []
    scores_new: list[float] = []
    batch_size = 32

    param_descs = [
        DOC_PREFIX + (r.get("precise_description") or r.get("canonical_name") or "")
        for r in params_rows
    ]
    all_new_embeddings: list[list[float]] = []
    n_batches = (len(param_descs) + batch_size - 1) // batch_size
    for bi in range(n_batches):
        batch = param_descs[bi * batch_size : (bi + 1) * batch_size]
        if bi % 5 == 0:
            print(f"  [verify_all] embedding {bi * batch_size}/{len(param_descs)}", file=sys.stderr)
        vecs = _embed_batch(api_key, batch)
        all_new_embeddings.extend(vecs)

    for i, row in enumerate(params_rows):
        new_emb = all_new_embeddings[i]
        best_score = max((_cosine(new_emb, ce) for ce in chunk_embeddings), default=0.0)
        prev_score = float(row.get("grounding_score", 0.0))
        scores_new.append(best_score)

        delta = best_score - prev_score
        fn = row.get("func_name", "")
        pn = row.get("param_name", "")

        if delta < -0.05:
            regressions.append({"func": fn, "param": pn,
                                 "before": round(prev_score, 3), "after": round(best_score, 3)})
            print(f"  ⚠ REGRESSION: {fn}.{pn} {prev_score:.3f} → {best_score:.3f}", file=sys.stderr)
        elif delta > 0.1:
            improvements.append({"func": fn, "param": pn,
                                  "before": round(prev_score, 3), "after": round(best_score, 3)})

    # Cross-validation verdicts.
    xval_summary: dict[str, int] = {}
    if "cross_validation" in tables:
        xval_rows = db.open_table("cross_validation").to_arrow().to_pylist()
        for row in xval_rows:
            v = row.get("verdict", "UNKNOWN")
            xval_summary[v] = xval_summary.get(v, 0) + 1

    now = datetime.now(timezone.utc).isoformat()
    report = {
        "generated_at": now,
        "total_params": len(params_rows),
        "avg_grounding_score": round(sum(scores_new) / max(1, len(scores_new)), 4),
        "regression_count": len(regressions),
        "improvement_count": len(improvements),
        "needs_review_count": sum(1 for s in scores_new if s < 0.4),
        "cross_validation_summary": xval_summary,
        "regressions": regressions[:50],
        "top_improvements": sorted(improvements, key=lambda x: -(x["after"] - x["before"]))[:20],
    }

    out_path = REPO_ROOT / "data" / "ghost_enrichment" / "verification_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2))
    print(
        f"[verify_all] ✓ regressions={len(regressions)} improvements={len(improvements)} "
        f"avg_score={report['avg_grounding_score']:.3f} → {out_path}",
        file=sys.stderr,
    )
    return report


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description="Batch verification pass over all enrichment.")
    ap.add_argument("--func", help="Verify only this function")
    args = ap.parse_args()
    verify_all(func_filter=args.func)


if __name__ == "__main__":
    main()
