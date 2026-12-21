#!/usr/bin/env python3
"""
Read finance_graph_ir.json (the Go-generated IR), derive batches from layers,
build a query per batch, embed with Qwen3 8B via OpenRouter.

Usage:
    python embed_queries.py \
      --ir data/graph/finance_graph_ir.json \
      --output batch_queries.json

Requires: OPENROUTER_API_KEY
Install:  pip install httpx
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/embeddings"
QUERY_PREFIX = (
    "Instruct: Represent this query to find relevant textbook passages about "
    "financial models and their parameters\nQuery: "
)
EMBED_MODEL = "qwen/qwen3-embedding-8b"
MAX_BATCH_SIZE = 8  # ≤8 functions → ~12k output tokens, safely fits 16k max_tokens
EMBED_BATCH = 32


# ──────────────────────────────────────────────────────────────────────────────
# Embed
# ──────────────────────────────────────────────────────────────────────────────

def _backoff(attempt: int) -> None:
    time.sleep(min(2 ** (attempt + 1), 8))


def _embed_batch(api_key: str, texts: list[str], max_retries: int = 3) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {"model": EMBED_MODEL, "input": texts, "seed": 42}
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(OPENROUTER_URL, headers=headers, json=body)
                r.raise_for_status()
            items = r.json().get("data") or []
            items.sort(key=lambda x: x.get("index", 0))
            vecs = [item["embedding"] for item in items]
            if len(vecs) != len(texts):
                raise RuntimeError(f"embedding count mismatch: {len(vecs)} vs {len(texts)}")
            return vecs
        except Exception as exc:  # noqa: BLE001
            last_err = exc
        if attempt < max_retries - 1:
            _backoff(attempt)
    raise RuntimeError(f"OpenRouter embed failed: {last_err}")


# ──────────────────────────────────────────────────────────────────────────────
# Batch construction
# ──────────────────────────────────────────────────────────────────────────────

def _sanitize(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    return s.strip("_") or "batch"


def _make_batch_id(domain: str, subdomain: str, used: dict[str, int]) -> str:
    dom = _sanitize(domain)[:60]
    sub = _sanitize(subdomain)[:60]  # cap each segment to keep filenames ≤200 chars
    base = f"{dom}__{sub}"
    used[base] = used.get(base, 0) + 1
    n = used[base]
    return base if n == 1 else f"{base}_{n}"


def _extract_func_name(member_id: str) -> str:
    return member_id.split("#")[-1] if "#" in member_id else member_id


def build_batches(layers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Group IR layers into enrichment batches:
    - Merge same-domain layers until batch reaches MAX_BATCH_SIZE.
    - Split layers larger than MAX_BATCH_SIZE into sub-batches.
    """
    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for layer in layers:
        by_domain[layer["domain"]].append(layer)

    used_ids: dict[str, int] = {}
    batches: list[dict[str, Any]] = []

    for domain in sorted(by_domain):
        domain_layers = sorted(by_domain[domain], key=lambda l: len(l["members"]), reverse=True)

        cur_funcs: list[str] = []
        cur_subdomains: list[str] = []

        def flush() -> None:
            nonlocal cur_funcs, cur_subdomains
            if not cur_funcs:
                return
            subdomain_str = ", ".join(dict.fromkeys(cur_subdomains))  # unique order-preserving
            batch_id = _make_batch_id(domain, subdomain_str, used_ids)
            batches.append({
                "batch_id": batch_id,
                "domain": domain,
                "sub_domain": subdomain_str,
                "equation_func_names": list(cur_funcs),
            })
            cur_funcs = []
            cur_subdomains = []

        for layer in domain_layers:
            funcs = [_extract_func_name(m) for m in layer["members"] if "#" in m]
            if not funcs:
                continue

            if len(funcs) > MAX_BATCH_SIZE:
                flush()
                for i in range(0, len(funcs), MAX_BATCH_SIZE):
                    chunk = funcs[i : i + MAX_BATCH_SIZE]
                    batch_id = _make_batch_id(domain, layer["sub_domain"], used_ids)
                    batches.append({
                        "batch_id": batch_id,
                        "domain": domain,
                        "sub_domain": layer["sub_domain"],
                        "equation_func_names": chunk,
                    })
                continue

            if len(cur_funcs) + len(funcs) > MAX_BATCH_SIZE:
                flush()

            cur_funcs.extend(funcs)
            cur_subdomains.append(layer["sub_domain"])

        flush()

    return batches


# ──────────────────────────────────────────────────────────────────────────────
# Query building
# ──────────────────────────────────────────────────────────────────────────────

def build_query(batch: dict[str, Any], eq_map: dict[str, dict[str, Any]]) -> str:
    parts = [f"Financial models in {batch['domain']}, specifically {batch['sub_domain']}."]
    for fname in batch["equation_func_names"]:
        eq = eq_map.get(fname)
        if not eq:
            continue
        parts.append(f"{eq['func_name']}: {eq.get('description', '')}")
        for p in (eq.get("params") or [])[:5]:
            name = p.get("name", "")
            desc = p.get("desc", "") or p.get("definition", "")
            if name:
                parts.append(f"  - {name}: {desc}")
    query = "\n".join(parts)
    words = query.split()
    if len(words) > 1000:
        query = " ".join(words[:1000])
    return query


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(description="Embed batch queries from finance_graph_ir.json.")
    ap.add_argument("--ir", required=True, help="Path to finance_graph_ir.json")
    ap.add_argument("--output", required=True, help="Output batch_queries.json")
    args = ap.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        print("FATAL: OPENROUTER_API_KEY required", file=sys.stderr)
        sys.exit(1)

    ir_raw = Path(args.ir).read_text(encoding="utf-8")
    ir: dict[str, Any] = json.loads(ir_raw)
    equations: list[dict[str, Any]] = ir.get("equations") or []
    layers: list[dict[str, Any]] = ir.get("layers") or []

    eq_map: dict[str, dict[str, Any]] = {eq["func_name"]: eq for eq in equations}
    print(
        f"IR loaded: {len(equations)} equations, {len(layers)} layers",
        file=sys.stderr,
    )

    batches = build_batches(layers)
    print(f"Built {len(batches)} batches", file=sys.stderr)

    # Build query texts
    query_texts: list[tuple[str, str]] = [
        (b["batch_id"], build_query(b, eq_map)) for b in batches
    ]

    # Embed in batches of EMBED_BATCH
    embed_dim = 0
    queries_out: dict[str, list[float]] = {}
    n_emb_batches = (len(query_texts) + EMBED_BATCH - 1) // EMBED_BATCH

    for bi in range(n_emb_batches):
        chunk = query_texts[bi * EMBED_BATCH : (bi + 1) * EMBED_BATCH]
        ids = [c[0] for c in chunk]
        texts = [QUERY_PREFIX + c[1] for c in chunk]
        print(f"  embedding batch {bi+1}/{n_emb_batches}", file=sys.stderr)
        vecs = _embed_batch(api_key, texts)
        if not embed_dim and vecs:
            embed_dim = len(vecs[0])
        for bid, vec in zip(ids, vecs):
            queries_out[bid] = vec

    out: dict[str, Any] = {
        "metadata": {
            "built_at": datetime.now(timezone.utc).isoformat(),
            "embedding_model": EMBED_MODEL,
            "embedding_dim": embed_dim,
            "batch_count": len(batches),
            "source_ir": str(args.ir),
        },
        "batches": batches,
        "queries": queries_out,
    }
    Path(args.output).write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"batch_count={len(batches)} embedding_dim={embed_dim} output={args.output}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
