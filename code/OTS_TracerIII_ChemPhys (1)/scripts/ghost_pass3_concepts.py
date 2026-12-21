#!/usr/bin/env python3
"""
ghost_pass3_concepts.py — Pass 3: GHOST_CONCEPT (TEXTBOOK_CONCEPT) ghost nodes.

For each of the unique financial domains in the IR, queries the LanceDB chunks
table for the top-20 most relevant textbook passages, then asks claude-opus-4-6
to identify canonical financial concepts that appear in those passages but have
no corresponding function in the corpus.

Each missing concept becomes a GHOST_CONCEPT node with:
  - formula extracted from the textbook context
  - textbook citation
  - semantic embedding via OpenRouter
  - nearest-neighbour equations from the functions table

Reuses output from ghost_protocol.py Pass 2 (ghost_nodes.json) for any domains
already processed.

Outputs:
    data/ghost_enrichment/ghost_pass3_concepts.json

Usage:
    python3 scripts/ghost_pass3_concepts.py
    python3 scripts/ghost_pass3_concepts.py --domains "fixed_income,derivatives"
    python3 scripts/ghost_pass3_concepts.py --rebuild

Requires: ANTHROPIC_API_KEY, OPENROUTER_API_KEY
"""
from __future__ import annotations

import argparse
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
CKPT_DIR    = GHOST_DIR / "checkpoints" / "ghost_pass3"
LANCEDB_DIR = REPO_ROOT / "lancedb"
IR_PATH     = REPO_ROOT / "data" / "graph" / "finance_graph_ir.json"
EXISTING_GN = GHOST_DIR / "ghost_nodes.json"   # from ghost_protocol.py Pass 2
OUTPUT      = GHOST_DIR / "ghost_pass3_concepts.json"

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
# OR_EMBED_URL and prefixes moved to Retriever
LLM_MODEL     = "claude-opus-4-6"

TOP_K_CHUNKS  = 20  # chunks per domain
TOP_K_NEIGHBORS = 5  # nearest equations per ghost concept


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


# ─── LanceDB helpers ──────────────────────────────────────────────────────────

def _search_chunks_by_domain(
    db: Any, or_key: str, domain: str, top_k: int = TOP_K_CHUNKS
) -> list[dict[str, Any]]:
    """Embed a domain query and retrieve top_k textbook chunks."""
    try:
        query = QUERY_PREFIX + f"financial concepts and formulas in {domain.replace('_', ' ')}"
        vecs  = _embed(or_key, [query])
        tbl   = db.open_table("chunks")
        results = (
            tbl.search(vecs[0])
               .limit(top_k)
               .select(["source", "pages_json", "text"])
               .to_list()
        )
        return [
            {
                "source": r.get("source", ""),
                "pages":  r.get("pages_json", "[]"),
                "text":   r.get("text", ""),
            }
            for r in results
        ]
    except Exception as exc:
        print(f"  [warn] chunk search failed for domain {domain}: {exc}",
              file=sys.stderr)
        return []


def _nearest_equations(
    db: Any, concept_vec: list[float], top_k: int = TOP_K_NEIGHBORS
) -> list[str]:
    """Return func_names of the nearest equations to a concept embedding."""
    try:
        tbl = db.open_table("functions")
        results = (
            tbl.search(concept_vec)
               .limit(top_k)
               .select(["func_name"])
               .to_list()
        )
        return [r["func_name"] for r in results]
    except Exception as exc:
        print(f"  [warn] nearest_equations failed: {exc}", file=sys.stderr)
        return []


# ─── LLM prompt ───────────────────────────────────────────────────────────────

SYSTEM = """You are identifying gaps in a financial formula corpus by comparing it against textbook content.

Given the known functions in a domain and the textbook passages for that domain, identify canonical
financial concepts / formulas that:
  1. Appear in the textbook passages with a clear formula or definition.
  2. Are NOT already represented in the known function list.

Return valid JSON array (no markdown fences):
[
  {
    "name": "Capital Asset Pricing Model",
    "slug": "capm",
    "formula": "E(R_i) = R_f + β_i * (E(R_m) - R_f)",
    "description": "One sentence definition.",
    "textbook_citation": "Source title, page N",
    "domain": "asset_pricing"
  }
]

Rules:
- Only include concepts with an identifiable formula or computable procedure.
- Do NOT include concepts that are mere definitions or verbal descriptions.
- Return an empty array [] if no gaps are found.
- Return at most 8 concepts per domain."""


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def _find_gaps(
    domain: str,
    chunks: list[dict[str, Any]],
    known_funcs: list[str],
    anthropic_key: str,
) -> list[dict[str, Any]]:
    chunk_text = "\n\n".join(
        f"[{c['source']}]\n{c['text'][:600]}" for c in chunks[:15]
    )
    known_sample = known_funcs[:60]
    user = (
        f"Domain: {domain}\n\n"
        f"Known functions ({len(known_funcs)} total, first {len(known_sample)} shown):\n"
        f"{json.dumps(known_sample, indent=2)}\n\n"
        f"Textbook passages ({len(chunks)} chunks):\n{chunk_text[:4000]}\n\n"
        "Identify formula gaps (concepts in textbook but not in known functions)."
    )
    raw  = _anthropic_complete(anthropic_key, SYSTEM, user, max_tokens=4096)
    data = json.loads(_clean_json(raw))
    if not isinstance(data, list):
        return []
    for item in data:
        item["domain"] = domain
    return data


# ─── Checkpoint helpers ───────────────────────────────────────────────────────

def _is_done(domain: str) -> bool:
    return (CKPT_DIR / f"{domain}.json").exists()


def _save_ckpt(domain: str, nodes: list[dict[str, Any]]) -> None:
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    (CKPT_DIR / f"{domain}.json").write_text(json.dumps(nodes, indent=2))


def _load_ckpt(domain: str) -> list[dict[str, Any]] | None:
    p = CKPT_DIR / f"{domain}.json"
    return json.loads(p.read_text()) if p.exists() else None


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Pass 3 — GHOST_CONCEPT nodes from textbook gaps.")
    ap.add_argument("--domains",  default="",
                    help="Comma-separated domains to process (default: all)")
    ap.add_argument("--rebuild",  action="store_true",
                    help="Ignore checkpoints and rerun all domains")
    args = ap.parse_args()

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
    or_key        = os.environ.get("OPENROUTER_API_KEY", "")
    if not anthropic_key or not or_key:
        print("FATAL: ANTHROPIC_API_KEY and OPENROUTER_API_KEY required",
              file=sys.stderr)
        sys.exit(1)

    # ── Load IR ────────────────────────────────────────────────────────────────
    print("[Pass 3] Loading IR …", file=sys.stderr)
    ir = json.loads(IR_PATH.read_text())
    eqs = ir.get("equations", [])

    # Build domain → [func_names] map and collect unique domains.
    domain_funcs: dict[str, list[str]] = {}
    for eq in eqs:
        d = eq.get("domain", "unknown")
        domain_funcs.setdefault(d, []).append(eq["func_name"])

    domains_all = sorted(domain_funcs.keys())
    if args.domains:
        domains_all = [d.strip() for d in args.domains.split(",") if d.strip()]
    print(f"  {len(domain_funcs)} domains in IR; processing {len(domains_all)}",
          file=sys.stderr)

    # ── Load existing ghost nodes from ghost_protocol.py pass 2 ───────────────
    seed_nodes: list[dict[str, Any]] = []
    if EXISTING_GN.exists():
        gn_data = json.loads(EXISTING_GN.read_text())
        # May be {ghost_nodes: [...]} or a list.
        if isinstance(gn_data, dict):
            seed_nodes = gn_data.get("ghost_nodes", [])
        elif isinstance(gn_data, list):
            seed_nodes = gn_data
        print(f"  Seeding with {len(seed_nodes)} nodes from ghost_nodes.json",
              file=sys.stderr)

    # Build set of ghost concepts already in seed data.
    seed_names = {n.get("name", "").lower() for n in seed_nodes
                  if n.get("node_type") in ("GHOST_CONCEPT", "TEXTBOOK_CONCEPT")}

    # ── Open LanceDB ──────────────────────────────────────────────────────────
    try:
        import lancedb  # noqa: PLC0415
        db = lancedb.connect(str(LANCEDB_DIR))
    except Exception as exc:
        print(f"FATAL: LanceDB unavailable: {exc}", file=sys.stderr)
        sys.exit(1)

    # ── Process domains ────────────────────────────────────────────────────────
    all_nodes: list[dict[str, Any]] = list(seed_nodes)
    new_count  = 0
    done_count = 0

    for domain in domains_all:
        known_funcs = domain_funcs.get(domain, [])

        if not args.rebuild and _is_done(domain):
            cached = _load_ckpt(domain)
            if cached:
                all_nodes.extend(cached)
            done_count += 1
            continue

        print(f"  [{domain}] querying chunks …", file=sys.stderr)
        try:
            # Use unified Retriever for grounding
            hits = asyncio.run(retriever.search_chunks(f"core concepts in {domain}", top_k=TOP_K_CHUNKS, threshold=0.4))
            chunks = [{"source": h.source, "text": h.text} for h in hits]
        except Exception as exc:
            print(f"  [warn] RAG search failed: {exc}", file=sys.stderr)
            chunks = []

        if not chunks:
            print(f"  [{domain}] no chunks found — skipping", file=sys.stderr)
            continue

        print(f"  [{domain}] {len(chunks)} chunks — asking LLM …", file=sys.stderr)
        try:
            gaps = _find_gaps(domain, chunks, known_funcs, anthropic_key)
        except Exception as exc:
            print(f"  [{domain}] LLM failed: {exc}", file=sys.stderr)
            gaps = []

        domain_nodes: list[dict[str, Any]] = []
        for gap in gaps:
            name = gap.get("name", "")
            if name.lower() in seed_names:
                continue  # already in seed

            # Embed concept text for nearest-neighbour search.
            concept_vec: list[float] = []
            neighbors: list[str] = []
            try:
                concept_text = DOC_PREFIX + f"{name}: {gap.get('description', '')} Formula: {gap.get('formula', '')}"
                vecs = _embed(or_key, [concept_text])
                concept_vec = vecs[0]
                neighbors   = _nearest_equations(db, concept_vec)
            except Exception as exc:
                print(f"  [warn] embed/neighbor failed for {name}: {exc}",
                      file=sys.stderr)

            node: dict[str, Any] = {
                "ghost_id":           f"ghost:concept:{domain}:{_slug(name)}",
                "node_type":          "GHOST_CONCEPT",
                "name":               name,
                "slug":               gap.get("slug", _slug(name)),
                "formula":            gap.get("formula", ""),
                "description":        gap.get("description", ""),
                "textbook_citation":  gap.get("textbook_citation", ""),
                "domain":             domain,
                "semantic_neighbors": neighbors,
                "embedding":          concept_vec[:16],  # store head for inspection
                "never_stated":       False,
                "created_by_pass":    "ghost_pass3",
                "created_at":         datetime.now(timezone.utc).isoformat(),
            }
            domain_nodes.append(node)
            seed_names.add(name.lower())

        _save_ckpt(domain, domain_nodes)
        all_nodes.extend(domain_nodes)
        new_count += 1
        print(f"  [{domain}] → {len(domain_nodes)} ghost concepts", file=sys.stderr)

    print(f"[Pass 3] {done_count} domains from cache, {new_count} new",
          file=sys.stderr)

    # Deduplicate on ghost_id.
    seen_ids: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for n in all_nodes:
        gid = n.get("ghost_id", "")
        if gid and gid in seen_ids:
            continue
        seen_ids.add(gid)
        deduped.append(n)

    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    output: dict[str, Any] = {
        "pass":         "ghost_pass3",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "ghost_nodes":  deduped,
        "stats": {
            "total_nodes":     len(deduped),
            "domains_covered": len(domains_all),
        },
    }
    OUTPUT.write_text(json.dumps(output, indent=2))
    print(f"\n[Pass 3] ✓ {len(deduped)} GHOST_CONCEPT nodes → {OUTPUT}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
