#!/usr/bin/env python3
"""
ghost_pass1_term_distinction.py — Pass 1: TERM_DISTINCTION ghost nodes.

For each top-collision parameter name (collision threshold ≥ 10 functions),
clusters the distinct economic meanings found across the corpus into named
TERM_DISTINCTION ghost nodes grounded in RAG textbook citations.

Reuses existing pass-3 checkpoints from ghost_protocol.py when present;
calls claude-opus-4-6 only for params not yet disambiguated.

Outputs:
    data/ghost_enrichment/ghost_pass1_term_distinction.json

Usage:
    python3 scripts/ghost_pass1_term_distinction.py
    python3 scripts/ghost_pass1_term_distinction.py --min-collisions 5
    python3 scripts/ghost_pass1_term_distinction.py --rebuild

Requires: ANTHROPIC_API_KEY, OPENROUTER_API_KEY
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import time
import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Add python dir to path
REPO_ROOT   = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT / "python"))
from python.tracer_kb.retrieval.retriever import Retriever


GHOST_DIR   = REPO_ROOT / "data" / "ghost_enrichment"
CKPT_P1     = GHOST_DIR / "checkpoints" / "ghost_pass1"
CKPT_P3     = GHOST_DIR / "checkpoints" / "pass3"  # reuse pass3 checkpoints
LANCEDB_DIR = REPO_ROOT / "lancedb"
ENRICH_DIRS = [
    REPO_ROOT / "data" / "enrichment" / "checkpoints",
    REPO_ROOT / "data" / "enrichment" / "checkpoints_pass1",
]
OUTPUT = GHOST_DIR / "ghost_pass1_term_distinction.json"

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
# OR_EMBED_URL and prefixes moved to Retriever
LLM_MODEL     = "claude-opus-4-6"


# ─── HTTP helpers ─────────────────────────────────────────────────────────────

def _backoff(n: int) -> None:
    time.sleep(min(2 ** (n + 1), 8))


# _embed and _search_chunks removed, using Retriever instead
retriever = Retriever(repo_root=REPO_ROOT, lancedb_dir=LANCEDB_DIR)

def _anthropic_complete(api_key: str, system: str, user: str,
                        max_tokens: int = 8192) -> str:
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


# ─── LanceDB query ────────────────────────────────────────────────────────────

def _search_chunks(db: Any, vec: list[float], top_k: int = 5) -> list[dict[str, Any]]:
    try:
        import pyarrow as pa  # noqa: F401
        tbl = db.open_table("chunks")
        results = (
            tbl.search(vec)
               .limit(top_k)
               .select(["chunk_id", "source", "pages_json", "text"])
               .to_list()
        )
        return [{"source": r.get("source", ""), "text": r.get("text", ""),
                 "pages": r.get("pages_json", "[]")} for r in results]
    except Exception as exc:
        print(f"  [warn] LanceDB search failed: {exc}", file=sys.stderr)
        return []


# ─── Enrichment loading ───────────────────────────────────────────────────────

def _load_enrichment() -> dict[str, Any]:
    """Merge all enrichment checkpoints into {func_name: item}."""
    all_items: list[Any] = []
    for d in ENRICH_DIRS:
        for cp in sorted(glob.glob(str(d / "*.json"))):
            try:
                items = json.loads(Path(cp).read_text())
                if isinstance(items, list):
                    all_items.extend(items)
            except Exception:
                pass
    seen: dict[str, Any] = {}
    for item in all_items:
        fn = item.get("function_name", "")
        if fn:
            seen[fn] = item
    return seen


# ─── Checkpoint helpers ───────────────────────────────────────────────────────

def _is_done(param_key: str) -> bool:
    return (CKPT_P1 / f"{param_key}.json").exists()


def _save(param_key: str, data: Any) -> None:
    CKPT_P1.mkdir(parents=True, exist_ok=True)
    (CKPT_P1 / f"{param_key}.json").write_text(json.dumps(data, indent=2))


def _load_ckpt(param_key: str) -> Any | None:
    p = CKPT_P1 / f"{param_key}.json"
    return json.loads(p.read_text()) if p.exists() else None


def _load_p3(param_key: str) -> Any | None:
    """Try loading an existing pass-3 (ghost_protocol.py) checkpoint."""
    p = CKPT_P3 / f"{param_key}.json"
    return json.loads(p.read_text()) if p.exists() else None


# ─── LLM prompt ───────────────────────────────────────────────────────────────

SYSTEM = """You are disambiguating overloaded variable names in a financial corpus.

Given all uses of a parameter name across different functions, group them into
distinct economic meanings and provide authoritative textbook definitions for
each cluster.

Return valid JSON (no markdown fences):
{
  "param_key": "<name>",
  "clusters": [
    {
      "cluster_name": "Short descriptive label",
      "canonical_term": "Precise canonical term",
      "economic_type": "rate | time | price | ratio | quantity | return | spread | other",
      "functions": ["func1", "func2"],
      "description": "One sentence defining this meaning.",
      "citation": "Hull (2018) p.245 or similar textbook reference"
    }
  ]
}"""


def _disambiguate(param_key: str, uses: list[dict[str, Any]],
                  rag_text: str, anthropic_key: str) -> dict[str, Any]:
    user = (
        f"Parameter: '{param_key}' (appears in {len(uses)} functions)\n\n"
        f"Uses (sample of {min(25, len(uses))}):\n"
        f"{json.dumps(uses[:25], indent=2)}\n\n"
        f"Textbook context:\n{rag_text[:2500]}\n\n"
        "Group these uses into distinct economic meanings."
    )
    raw = _anthropic_complete(anthropic_key, SYSTEM, user, max_tokens=4096)
    result = json.loads(_clean_json(raw))
    result["param_key"] = param_key
    result["total_uses"] = len(uses)
    return result


# ─── Node conversion ──────────────────────────────────────────────────────────

def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _clusters_to_nodes(param_key: str,
                        clusters: list[dict[str, Any]],
                        all_funcs: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert LLM-produced clusters to TERM_DISTINCTION ghost nodes."""
    nodes: list[dict[str, Any]] = []
    for cl in clusters:
        name = cl.get("canonical_term") or cl.get("cluster_name", param_key)
        ghost_id = f"ghost:term:{_slug(param_key)}:{_slug(name)}"
        funcs = cl.get("functions", [])

        # Infer domain_scope from function domains
        domain_scope: list[str] = []
        for fn in funcs:
            item = all_funcs.get(fn, {})
            # domain may not be in enrichment; try IR later, just leave list
        # Deduplicate
        domain_scope = list(dict.fromkeys(domain_scope)) or ["finance"]

        nodes.append({
            "ghost_id":          ghost_id,
            "node_type":         "TERM_DISTINCTION",
            "canonical_name":    name,
            "param_key":         param_key,
            "economic_type":     cl.get("economic_type", ""),
            "domain_scope":      domain_scope,
            "textbook_citation": cl.get("citation", ""),
            "formula_context":   cl.get("description", ""),
            "bound_functions":   funcs,
            "cluster_name":      cl.get("cluster_name", ""),
            "never_stated":      True,
            "created_by_pass":   "ghost_pass1",
            "created_at":        datetime.now(timezone.utc).isoformat(),
        })
    return nodes


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Pass 1 — TERM_DISTINCTION ghost nodes for collision params.")
    ap.add_argument("--min-collisions", type=int, default=10,
                    help="Only process params with at least N function uses (default: 10)")
    ap.add_argument("--rebuild", action="store_true",
                    help="Ignore existing checkpoints and rerun all params")
    args = ap.parse_args()

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
    or_key        = os.environ.get("OPENROUTER_API_KEY", "")
    if not anthropic_key or not or_key:
        print("FATAL: ANTHROPIC_API_KEY and OPENROUTER_API_KEY required", file=sys.stderr)
        sys.exit(1)

    print("[Pass 1] Loading enrichment checkpoints …", file=sys.stderr)
    all_funcs = _load_enrichment()
    print(f"  {len(all_funcs)} functions loaded", file=sys.stderr)

    # Count param collisions (normalise to lowercase stripped).
    collision: dict[str, int] = {}
    param_uses: dict[str, list[dict[str, Any]]] = {}
    for fn, item in all_funcs.items():
        params = item.get("params", {})
        if not isinstance(params, dict):
            continue
        for pk, pv in params.items():
            nk = pk.lower().rstrip("*")
            collision[nk] = collision.get(nk, 0) + 1
            if not isinstance(pv, dict):
                continue
            param_uses.setdefault(nk, []).append({
                "func_name":    fn,
                "canonical":    (pv.get("canonical_names") or [""])[0],
                "economic_type": pv.get("economic_type", ""),
                "description":  pv.get("precise_description", "")[:200],
            })

    target = [(k, v) for k, v in sorted(collision.items(), key=lambda x: -x[1])
              if v >= args.min_collisions]
    print(f"  {len(target)} params with ≥{args.min_collisions} collisions: "
          f"{[k for k,_ in target[:8]]} …", file=sys.stderr)

    all_nodes: list[dict[str, Any]] = []
    raw_clusters: list[dict[str, Any]] = []
    done_count = 0
    new_count  = 0

    for param_key, count in target:
        uses = param_uses.get(param_key, [])

        # 1. Use existing ghost_pass1 checkpoint.
        if not args.rebuild and _is_done(param_key):
            ckpt = _load_ckpt(param_key)
            clusters = ckpt.get("clusters", []) if ckpt else []
            raw_clusters.append(ckpt or {})
            all_nodes.extend(_clusters_to_nodes(param_key, clusters, all_funcs))
            done_count += 1
            continue

        # 2. Reuse pass3 checkpoint from ghost_protocol.py if available.
        if not args.rebuild:
            p3 = _load_p3(param_key)
            if p3 and p3.get("clusters"):
                result = dict(p3)
                result["total_uses"] = count
                _save(param_key, result)
                raw_clusters.append(result)
                all_nodes.extend(_clusters_to_nodes(param_key, result["clusters"], all_funcs))
                done_count += 1
                print(f"  [{param_key}] reused pass-3 checkpoint "
                      f"({len(result['clusters'])} clusters)", file=sys.stderr)
                continue

        # 3. Call LLM.
        print(f"  [{param_key}] running LLM disambiguation ({count} uses) …",
              file=sys.stderr)

        rag_text = "(no RAG context)"
        try:
            # Use unified Retriever for grounding
            hits = asyncio.run(retriever.search_chunks(f"what does '{param_key}' mean in finance?", top_k=5, threshold=0.4))
            rag_text = "\n\n".join([f"[{h.source}]\n{h.text[:400]}" for h in hits])
        except Exception as exc:
            print(f"  [warn] RAG search failed: {exc}", file=sys.stderr)

        try:
            result = _disambiguate(param_key, uses, rag_text, anthropic_key)
            _save(param_key, result)
            raw_clusters.append(result)
            all_nodes.extend(_clusters_to_nodes(param_key, result.get("clusters", []),
                                                 all_funcs))
            new_count += 1
            print(f"  [{param_key}] → {len(result.get('clusters', []))} clusters",
                  file=sys.stderr)
        except Exception as exc:
            print(f"  [{param_key}] ERROR: {exc}", file=sys.stderr)

    # Write output.
    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    output: dict[str, Any] = {
        "pass":         "ghost_pass1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "params_processed": len(target),
        "params_done_from_cache": done_count,
        "params_new":   new_count,
        "ghost_nodes":  all_nodes,
        "raw_clusters": raw_clusters,
        "stats": {
            "total_nodes":       len(all_nodes),
            "total_params":      len(target),
        },
    }
    OUTPUT.write_text(json.dumps(output, indent=2))
    print(f"\n[Pass 1] ✓ {len(all_nodes)} TERM_DISTINCTION nodes "
          f"→ {OUTPUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
