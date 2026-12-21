#!/usr/bin/env python3
"""
ghost_pass4_constraints.py — Pass 4: CONSTRAINT materialisation.

Extracts the 2851 implicit constraints from enrichment checkpoints, embeds
them with Qwen3 via OpenRouter, clusters by cosine similarity (threshold 0.85),
then calls claude-opus-4-6 to write a canonical constraint statement for each
cluster with ≥ 3 bound functions.

Each cluster becomes a typed CONSTRAINT ghost node; the binding relationship
is represented as REQUIRES edges (equation → constraint).

Constraint types (from enrichment schema):
  mathematical | convention | instrument_scope | regime |
  joint_parameter | precondition

Outputs:
    data/ghost_enrichment/ghost_pass4_constraints.json

Usage:
    python3 scripts/ghost_pass4_constraints.py
    python3 scripts/ghost_pass4_constraints.py --threshold 0.80
    python3 scripts/ghost_pass4_constraints.py --min-functions 3

Requires: ANTHROPIC_API_KEY, OPENROUTER_API_KEY
"""
from __future__ import annotations

import argparse
import asyncio
import glob
import json
import math
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT   = Path(__file__).resolve().parent.parent
GHOST_DIR   = REPO_ROOT / "data" / "ghost_enrichment"
CKPT_DIR    = GHOST_DIR / "checkpoints" / "ghost_pass4"
LANCEDB_DIR = REPO_ROOT / "lancedb"
ENRICH_DIRS = [
    REPO_ROOT / "data" / "enrichment" / "checkpoints",
    REPO_ROOT / "data" / "enrichment" / "checkpoints_pass1",
]
OUTPUT = GHOST_DIR / "ghost_pass4_constraints.json"

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
OR_EMBED_URL  = "https://openrouter.ai/api/v1/embeddings"
LLM_MODEL     = "claude-opus-4-6"
EMBED_MODEL   = "qwen/qwen3-embedding-8b"
EMBED_DIM     = 4096
EMBED_BATCH   = 64

DOC_PREFIX = (
    "Instruct: Represent this financial constraint for retrieval\nDocument: "
)

# Wire in unified Retriever for RAG grounding
sys.path.insert(0, str(REPO_ROOT / "python"))
try:
    from python.tracer_kb.retrieval.retriever import Retriever as _Retriever
    _retriever = _Retriever(repo_root=REPO_ROOT, lancedb_dir=LANCEDB_DIR)
    _HAS_RETRIEVER = True
except Exception as _e:
    _HAS_RETRIEVER = False
    print(f"[warn] Retriever unavailable: {_e}", file=sys.stderr)


# ─── HTTP helpers ─────────────────────────────────────────────────────────────

def _backoff(n: int) -> None:
    time.sleep(min(2 ** (n + 1), 8))


def _embed_batch(or_key: str, texts: list[str], retries: int = 3) -> list[list[float]]:
    import httpx
    headers = {"Authorization": f"Bearer {or_key}", "Content-Type": "application/json"}
    for attempt in range(retries):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(OR_EMBED_URL, headers=headers,
                           json={"model": EMBED_MODEL, "input": texts, "seed": 42})
                r.raise_for_status()
            items = sorted(r.json().get("data", []), key=lambda x: x.get("index", 0))
            return [item["embedding"] for item in items]
        except Exception as exc:
            if attempt < retries - 1:
                _backoff(attempt)
            else:
                raise RuntimeError(f"embed failed: {exc}") from exc
    return []


def _embed_all(or_key: str, texts: list[str]) -> list[list[float]]:
    result: list[list[float]] = []
    n_batches = (len(texts) + EMBED_BATCH - 1) // EMBED_BATCH
    for bi in range(n_batches):
        batch = texts[bi * EMBED_BATCH : (bi + 1) * EMBED_BATCH]
        if bi % 5 == 0 or bi == n_batches - 1:
            print(f"  [embed] batch {bi+1}/{n_batches}", file=sys.stderr)
        result.extend(_embed_batch(or_key, batch))
    return result


def _anthropic_complete(api_key: str, system: str, user: str,
                        max_tokens: int = 4096) -> str:
    import httpx
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": LLM_MODEL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    for attempt in range(4):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(ANTHROPIC_URL, headers=headers, json=body)
                r.raise_for_status()
            return r.json()["content"][0]["text"]
        except Exception as exc:
            if attempt < 3:
                _backoff(attempt)
            else:
                raise RuntimeError(f"anthropic call failed: {exc}") from exc
    return ""


def _clean_json(s: str) -> str:
    s = re.sub(r"^```(?:json)?\s*", "", s.strip())
    s = re.sub(r"```\s*$", "", s.strip())
    return s.strip()


# ─── Cosine clustering ────────────────────────────────────────────────────────

def _cluster(
    records: list[dict[str, Any]],
    embeddings: list[list[float]],
    threshold: float,
) -> list[list[int]]:
    """
    Greedy single-pass clustering via numpy.

    Normalises all embeddings once, then computes cosine similarity against
    cluster centroids as a matrix-vector product. O(n * k) float32 ops where
    k grows with the number of distinct clusters — fast even for n=3000.
    """
    import numpy as np

    n = len(embeddings)
    dim = len(embeddings[0]) if embeddings else 1
    mat = np.array(embeddings, dtype=np.float32)  # (n, dim)

    # L2-normalise rows so dot product == cosine similarity.
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms = np.where(norms < 1e-12, 1.0, norms)
    mat /= norms

    clusters: list[list[int]] = []
    centroids: list[np.ndarray] = []  # each centroid is already unit-normed

    for i in range(n):
        if i % 200 == 0:
            print(f"  [cluster] {i}/{n} …", file=sys.stderr)

        row = mat[i]  # shape (dim,)

        if not centroids:
            clusters.append([i])
            centroids.append(row.copy())
            continue

        cent_mat = np.stack(centroids)           # (k, dim)
        sims     = cent_mat @ row                 # (k,)
        best_ci  = int(np.argmax(sims))
        best_sim = float(sims[best_ci])

        if best_sim >= threshold:
            clusters[best_ci].append(i)
            # Update centroid: running mean then re-normalise.
            k = len(clusters[best_ci])
            new_cent = centroids[best_ci] * (k - 1) / k + row / k
            norm = float(np.linalg.norm(new_cent))
            centroids[best_ci] = new_cent / (norm + 1e-12)
        else:
            clusters.append([i])
            centroids.append(row.copy())

    return clusters


# ─── Enrichment loading ───────────────────────────────────────────────────────

def _load_constraints() -> list[dict[str, Any]]:
    """
    Return a flat list of constraint records:
    {func_name, constraint_type, constraint_text, binding, variables_bound}
    """
    records: list[dict[str, Any]] = []
    seen_fn: dict[str, Any] = {}

    for d in ENRICH_DIRS:
        for cp in sorted(glob.glob(str(d / "*.json"))):
            try:
                items = json.loads(Path(cp).read_text())
                if not isinstance(items, list):
                    continue
            except Exception:
                continue
            for item in items:
                fn = item.get("function_name", "")
                if not fn or fn in seen_fn:
                    continue
                seen_fn[fn] = True
                for ic in item.get("implicit_constraints", []):
                    if not isinstance(ic, dict):
                        continue
                    text = ic.get("constraint", "")
                    if not text or len(text) < 10:
                        continue
                    records.append({
                        "func_name":       fn,
                        "constraint_type": ic.get("type", "mathematical"),
                        "constraint_text": text[:400],
                        "binding":         ic.get("binding", "hard"),
                        "variables_bound": ic.get("variables_bound", []),
                    })
    return records


# ─── LLM prompt ───────────────────────────────────────────────────────────────

SYSTEM = """You are creating a canonical CONSTRAINT ghost node for a financial computation corpus.

Given a cluster of similar implicit constraints from multiple functions, write a
canonical constraint statement and classify it.

Return valid JSON (no markdown fences):
{
  "ghost_id": "ghost:constraint:<slug>",
  "node_type": "CONSTRAINT",
  "constraint_type": "mathematical | convention | instrument_scope | regime | joint_parameter | precondition",
  "canonical_statement": "Single authoritative constraint statement.",
  "description": "One sentence explaining why this constraint exists.",
  "textbook_citation": "Author (year) p.N or equivalent (may be empty)",
  "hardness": "hard | soft | conditional",
  "bound_variables": ["var1", "var2"],
  "never_stated": true
}"""


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def _make_node(
    cluster_records: list[dict[str, Any]],
    anthropic_key: str,
) -> dict[str, Any] | None:
    sample_texts = list(dict.fromkeys(r["constraint_text"] for r in cluster_records))[:8]
    funcs        = list(dict.fromkeys(r["func_name"] for r in cluster_records))
    c_types      = list(dict.fromkeys(r["constraint_type"] for r in cluster_records))
    bindings     = list(dict.fromkeys(r["binding"] for r in cluster_records))

    # RAG grounding: hybrid_search for formula chunks + proposition search
    textbook_citations: list[str] = []
    rag_context = ""
    if _HAS_RETRIEVER and sample_texts:
        constraint_query = sample_texts[0][:200]
        try:
            hits = asyncio.run(_retriever.hybrid_search(
                constraint_query, top_k=5, chunk_type="formula"
            ))
            prop_hits = asyncio.run(_retriever.search_propositions(
                constraint_query, top_k=3
            ))
            rag_lines = [f"[{h.citation}]\n{h.text[:300]}" for h in hits]
            rag_lines += [f"[{p.citation}]\n{p.text}" for p in prop_hits]
            rag_context = "\n\n".join(rag_lines)
            textbook_citations = list({h.citation for h in hits} | {p.citation for p in prop_hits})
        except Exception as exc:
            print(f"  [warn] RAG grounding failed: {exc}", file=sys.stderr)

    user = (
        f"Constraint cluster ({len(cluster_records)} instances across "
        f"{len(funcs)} functions)\n\n"
        f"Constraint type(s): {c_types}\n"
        f"Binding(s): {bindings}\n"
        f"Functions: {funcs[:20]}\n\n"
        f"Sample constraint texts:\n"
        + "\n".join(f"  - {t}" for t in sample_texts)
        + (f"\n\nTextbook context (for citation accuracy):\n{rag_context}" if rag_context else "")
        + "\n\nCreate a canonical CONSTRAINT ghost node."
    )
    try:
        raw  = _anthropic_complete(anthropic_key, SYSTEM, user)
        node = json.loads(_clean_json(raw))
        node.setdefault("ghost_id", f"ghost:constraint:{_slug(sample_texts[0])}")
        node["bound_functions"]    = funcs
        node["instance_count"]     = len(cluster_records)
        node["never_stated"]       = True
        node["created_by_pass"]    = "ghost_pass4"
        node["created_at"]         = datetime.now(timezone.utc).isoformat()
        node["textbook_citations"]  = textbook_citations  # RAG-grounded citations
        return node
    except Exception as exc:
        print(f"  [warn] make_node failed: {exc}", file=sys.stderr)
        return None


# ─── Checkpoint helpers ───────────────────────────────────────────────────────

def _ckpt_key(i: int) -> str:
    return f"cluster_{i:04d}"


def _is_done(i: int) -> bool:
    return (CKPT_DIR / f"{_ckpt_key(i)}.json").exists()


def _save_ckpt(i: int, node: dict[str, Any]) -> None:
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    (CKPT_DIR / f"{_ckpt_key(i)}.json").write_text(json.dumps(node, indent=2))


def _load_ckpt(i: int) -> dict[str, Any] | None:
    p = CKPT_DIR / f"{_ckpt_key(i)}.json"
    return json.loads(p.read_text()) if p.exists() else None


# ─── Embedding cache ──────────────────────────────────────────────────────────

_EMBED_CACHE = GHOST_DIR / "checkpoints" / "ghost_pass4" / "_embeddings.json"


def _load_embed_cache() -> dict[str, list[float]]:
    if _EMBED_CACHE.exists():
        return json.loads(_EMBED_CACHE.read_text())
    return {}


def _save_embed_cache(cache: dict[str, list[float]]) -> None:
    _EMBED_CACHE.parent.mkdir(parents=True, exist_ok=True)
    _EMBED_CACHE.write_text(json.dumps(cache))


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Pass 4 — CONSTRAINT ghost nodes from implicit constraint clusters.")
    ap.add_argument("--threshold",     type=float, default=0.85,
                    help="Cosine similarity threshold for clustering (default: 0.85)")
    ap.add_argument("--min-functions", type=int,   default=3,
                    help="Minimum bound functions per cluster (default: 3)")
    ap.add_argument("--rebuild",       action="store_true",
                    help="Ignore checkpoints")
    ap.add_argument("--skip-embed",    action="store_true",
                    help="Load embeddings from cache only (skip API calls)")
    args = ap.parse_args()

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
    or_key        = os.environ.get("OPENROUTER_API_KEY", "")
    if not anthropic_key:
        print("FATAL: ANTHROPIC_API_KEY required", file=sys.stderr)
        sys.exit(1)
    if not or_key and not args.skip_embed:
        print("FATAL: OPENROUTER_API_KEY required (or use --skip-embed)",
              file=sys.stderr)
        sys.exit(1)

    # ── Load constraints ───────────────────────────────────────────────────────
    print("[Pass 4] Loading implicit constraints …", file=sys.stderr)
    records = _load_constraints()
    print(f"  {len(records)} constraint records loaded", file=sys.stderr)

    # ── Embed constraints ──────────────────────────────────────────────────────
    cache = _load_embed_cache() if not args.rebuild else {}
    texts = [DOC_PREFIX + r["constraint_text"] for r in records]
    keys  = [r["constraint_text"][:120] for r in records]

    missing_idx  = [i for i, k in enumerate(keys) if k not in cache]
    print(f"  {len(missing_idx)} constraints need embedding ({len(records) - len(missing_idx)} cached)",
          file=sys.stderr)

    if missing_idx and not args.skip_embed and or_key:
        missing_texts = [texts[i] for i in missing_idx]
        new_vecs = _embed_all(or_key, missing_texts)
        for idx, vec in zip(missing_idx, new_vecs):
            cache[keys[idx]] = vec
        _save_embed_cache(cache)

    embeddings: list[list[float]] = []
    for k in keys:
        emb = cache.get(k, [0.0] * EMBED_DIM)
        embeddings.append(emb)

    # ── Cluster ────────────────────────────────────────────────────────────────
    print(f"[Pass 4] Clustering with threshold={args.threshold} …",
          file=sys.stderr)
    clusters = _cluster(records, embeddings, threshold=args.threshold)
    qualifying = [c for c in clusters
                  if len({records[i]["func_name"] for i in c}) >= args.min_functions]
    print(f"  {len(clusters)} total clusters; {len(qualifying)} with ≥{args.min_functions} functions",
          file=sys.stderr)

    # ── Build ghost nodes ──────────────────────────────────────────────────────
    all_nodes: list[dict[str, Any]] = []
    requires_edges: list[dict[str, Any]] = []
    new_count  = 0
    done_count = 0

    for ci, cluster_idxs in enumerate(qualifying):
        cluster_recs = [records[i] for i in cluster_idxs]

        if not args.rebuild and _is_done(ci):
            node = _load_ckpt(ci)
            if node:
                all_nodes.append(node)
                for fn in node.get("bound_functions", []):
                    requires_edges.append({
                        "from":  fn,
                        "to":    node["ghost_id"],
                        "type":  "REQUIRES",
                        "hardness": node.get("hardness", "hard"),
                    })
            done_count += 1
            continue

        print(f"  [cluster {ci}] {len(cluster_recs)} instances, "
              f"{len({r['func_name'] for r in cluster_recs})} funcs …",
              file=sys.stderr)
        node = _make_node(cluster_recs, anthropic_key)
        if node:
            _save_ckpt(ci, node)
            all_nodes.append(node)
            for fn in node.get("bound_functions", []):
                requires_edges.append({
                    "from":     fn,
                    "to":       node["ghost_id"],
                    "type":     "REQUIRES",
                    "hardness": node.get("hardness", "hard"),
                })
            new_count += 1

    print(f"[Pass 4] {done_count} cached, {new_count} new LLM calls",
          file=sys.stderr)

    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    output: dict[str, Any] = {
        "pass":          "ghost_pass4",
        "generated_at":  datetime.now(timezone.utc).isoformat(),
        "clustering": {
            "threshold":          args.threshold,
            "min_functions":      args.min_functions,
            "total_constraints":  len(records),
            "total_clusters":     len(clusters),
            "qualifying_clusters": len(qualifying),
        },
        "ghost_nodes":    all_nodes,
        "requires_edges": requires_edges,
        "stats": {
            "total_nodes":  len(all_nodes),
            "total_edges":  len(requires_edges),
            "by_type":      _count_by(all_nodes, "constraint_type"),
        },
    }
    OUTPUT.write_text(json.dumps(output, indent=2))
    print(f"\n[Pass 4] ✓ {len(all_nodes)} CONSTRAINT nodes, "
          f"{len(requires_edges)} REQUIRES edges → {OUTPUT}", file=sys.stderr)


def _count_by(nodes: list[dict[str, Any]], field: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for n in nodes:
        k = n.get(field, "unknown")
        counts[k] = counts.get(k, 0) + 1
    return counts


if __name__ == "__main__":
    main()
