#!/usr/bin/env python3
"""
ghost_pass5_traps.py — Pass 5: CONFUSION_TRAP ghost nodes.

The `is_not` fields in each parameter's enrichment record encode the top 3–5
most plausible confusions for that parameter. This pass:

  1. Extracts all is_not entries from enrichment checkpoints (8,700+ entries).
  2. Groups by (param_key, is_not_value) pair to find recurring traps.
  3. For each group with ≥ 2 bound functions, calls claude-opus-4-6 to write a
     canonical disambiguation statement and produce a CONFUSION_TRAP node.

Edge type: DISAMBIGUATES (confusion_trap → equation)

Outputs:
    data/ghost_enrichment/ghost_pass5_traps.json

Usage:
    python3 scripts/ghost_pass5_traps.py
    python3 scripts/ghost_pass5_traps.py --min-functions 2
    python3 scripts/ghost_pass5_traps.py --rebuild

Requires: ANTHROPIC_API_KEY
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT   = Path(__file__).resolve().parent.parent
GHOST_DIR   = REPO_ROOT / "data" / "ghost_enrichment"
CKPT_DIR    = GHOST_DIR / "checkpoints" / "ghost_pass5"
LANCEDB_DIR = REPO_ROOT / "lancedb"
ENRICH_DIRS = [
    REPO_ROOT / "data" / "enrichment" / "checkpoints",
    REPO_ROOT / "data" / "enrichment" / "checkpoints_pass1",
]
OUTPUT = GHOST_DIR / "ghost_pass5_traps.json"

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
LLM_MODEL     = "claude-opus-4-6"

# Minimum number of distinct functions that reference the same confusion before
# we materialise a ghost node.
DEFAULT_MIN_FUNCS = 2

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


def _anthropic_complete(api_key: str, system: str, user: str,
                        max_tokens: int = 2048) -> str:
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
            with httpx.Client(timeout=90.0) as h:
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


# ─── Enrichment loading ───────────────────────────────────────────────────────

def _load_is_not_records() -> list[dict[str, Any]]:
    """
    Return flat list of is_not records:
    {func_name, param_key, is_not_value, canonical_name, description}
    """
    records: list[dict[str, Any]] = []
    seen_fn: set[str] = set()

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
                seen_fn.add(fn)
                params = item.get("params", {})
                if not isinstance(params, dict):
                    continue
                for pk, pv in params.items():
                    if not isinstance(pv, dict):
                        continue
                    is_not = pv.get("is_not", [])
                    if not isinstance(is_not, list):
                        is_not = [str(is_not)] if is_not else []
                    for isnot_val in is_not:
                        if not isnot_val or len(str(isnot_val)) < 5:
                            continue
                        records.append({
                            "func_name":    fn,
                            "param_key":    pk.lower().rstrip("*"),
                            "is_not_value": str(isnot_val)[:200],
                            "canonical_name": (pv.get("canonical_names") or [""])[0],
                            "description":  pv.get("precise_description", "")[:200],
                        })
    return records


# ─── Grouping ─────────────────────────────────────────────────────────────────

def _normalise(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())[:80]


def _group_traps(
    records: list[dict[str, Any]],
    min_funcs: int,
) -> list[dict[str, Any]]:
    """
    Group by (param_key, normalised is_not_value).
    Return groups with ≥ min_funcs distinct bound functions.
    """
    groups: dict[tuple[str, str], dict[str, Any]] = {}

    for rec in records:
        key = (rec["param_key"], _normalise(rec["is_not_value"]))
        if key not in groups:
            groups[key] = {
                "param_key":        rec["param_key"],
                "canonical_is_not": rec["is_not_value"],
                "functions":        [],
                "canonical_names":  [],
                "descriptions":     [],
                "raw_values":       [],
            }
        g = groups[key]
        if rec["func_name"] not in g["functions"]:
            g["functions"].append(rec["func_name"])
        g["raw_values"].append(rec["is_not_value"])
        if rec["canonical_name"] and rec["canonical_name"] not in g["canonical_names"]:
            g["canonical_names"].append(rec["canonical_name"])
        if rec["description"] and rec["description"] not in g["descriptions"]:
            g["descriptions"].append(rec["description"])

    return [
        g for g in groups.values()
        if len(g["functions"]) >= min_funcs
    ]


# ─── LLM prompt ───────────────────────────────────────────────────────────────

SYSTEM = """You are creating a CONFUSION_TRAP ghost node for a financial formula corpus.

A CONFUSION_TRAP captures a frequently made substitution error: using the wrong
variable where a specific one is required.

Return valid JSON (no markdown fences):
{
  "ghost_id": "ghost:trap:<param_key>:<slug>",
  "node_type": "CONFUSION_TRAP",
  "param_key": "r",
  "confused_with": "Precise description of what people mistakenly use",
  "canonical_statement": "'{param}' is NOT {confused_with}. Use {correct} instead.",
  "why_wrong": "One sentence explaining the conceptual error.",
  "correct_usage": "What the parameter actually represents in this context.",
  "bound_functions": ["func1", "func2"],
  "never_stated": true
}"""


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def _make_trap_node(
    group: dict[str, Any],
    anthropic_key: str,
) -> dict[str, Any] | None:
    import asyncio
    param_key        = group["param_key"]
    canonical_is_not = group["canonical_is_not"]
    sample_vals      = list(dict.fromkeys(group["raw_values"]))[:6]

    # RAG grounding: retrieve IS/IS-NOT definition propositions
    textbook_citations: list[str] = []
    rag_context = ""
    if _HAS_RETRIEVER:
        query = f"{param_key} definition: what it IS and IS NOT {canonical_is_not}"
        try:
            prop_hits = asyncio.run(_retriever.search_propositions(query, top_k=3))
            def_hits  = asyncio.run(_retriever.search_chunks(
                query, top_k=3, chunk_type="definition", threshold=0.4
            ))
            lines = [f"[{p.citation}]\n{p.text}" for p in prop_hits]
            lines += [f"[{h.citation}]\n{h.text[:300]}" for h in def_hits]
            rag_context = "\n\n".join(lines)
            textbook_citations = list(
                {p.citation for p in prop_hits} | {h.citation for h in def_hits}
            )
        except Exception as exc:
            print(f"  [warn] RAG grounding failed: {exc}", file=sys.stderr)

    user = (
        f"Parameter: '{param_key}' (appears in {len(group['functions'])} functions)\n"
        f"Confused with: {canonical_is_not}\n\n"
        f"Sample raw is_not values:\n"
        + "\n".join(f"  - {v}" for v in sample_vals)
        + f"\n\nCanonical names for this param: {group['canonical_names'][:5]}\n"
        f"Sample descriptions: {group['descriptions'][:3]}\n"
        f"Bound functions: {group['functions'][:20]}\n"
        + (f"\n\nTextbook definitions (IS / IS-NOT grounding):\n{rag_context}" if rag_context else "")
        + "\n\nCreate a CONFUSION_TRAP ghost node."
    )
    try:
        raw  = _anthropic_complete(anthropic_key, SYSTEM, user)
        node = json.loads(_clean_json(raw))
        node.setdefault(
            "ghost_id",
            f"ghost:trap:{_slug(param_key)}:{_slug(canonical_is_not)}",
        )
        node["bound_functions"]   = group["functions"]
        node["instance_count"]    = len(group["raw_values"])
        node["never_stated"]      = True
        node["created_by_pass"]   = "ghost_pass5"
        node["created_at"]        = datetime.now(timezone.utc).isoformat()
        node["textbook_citations"] = textbook_citations  # RAG-grounded
        return node
    except Exception as exc:
        print(f"  [warn] make_trap_node failed: {exc}", file=sys.stderr)
        return None


# ─── Checkpoint helpers ───────────────────────────────────────────────────────

def _ckpt_key(group: dict[str, Any]) -> str:
    pk = _slug(group["param_key"])
    cn = _slug(group["canonical_is_not"])
    return f"{pk}__{cn}"


def _is_done(key: str) -> bool:
    return (CKPT_DIR / f"{key}.json").exists()


def _save_ckpt(key: str, node: dict[str, Any]) -> None:
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    (CKPT_DIR / f"{key}.json").write_text(json.dumps(node, indent=2))


def _load_ckpt(key: str) -> dict[str, Any] | None:
    p = CKPT_DIR / f"{key}.json"
    return json.loads(p.read_text()) if p.exists() else None


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Pass 5 — CONFUSION_TRAP ghost nodes from is_not fields.")
    ap.add_argument("--min-functions", type=int, default=DEFAULT_MIN_FUNCS,
                    help=f"Min bound functions per trap (default: {DEFAULT_MIN_FUNCS})")
    ap.add_argument("--rebuild", action="store_true",
                    help="Ignore checkpoints and rerun all groups")
    args = ap.parse_args()

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not anthropic_key:
        print("FATAL: ANTHROPIC_API_KEY required", file=sys.stderr)
        sys.exit(1)

    print("[Pass 5] Loading is_not records …", file=sys.stderr)
    records = _load_is_not_records()
    print(f"  {len(records)} is_not entries loaded", file=sys.stderr)

    groups = _group_traps(records, args.min_functions)
    groups_sorted = sorted(groups, key=lambda g: -len(g["functions"]))
    print(f"  {len(groups_sorted)} trap groups with ≥{args.min_functions} functions",
          file=sys.stderr)

    all_nodes: list[dict[str, Any]] = []
    disambig_edges: list[dict[str, Any]] = []
    new_count  = 0
    done_count = 0

    for group in groups_sorted:
        key = _ckpt_key(group)

        if not args.rebuild and _is_done(key):
            node = _load_ckpt(key)
            if node:
                all_nodes.append(node)
                for fn in node.get("bound_functions", []):
                    disambig_edges.append({
                        "from": node["ghost_id"],
                        "to":   fn,
                        "type": "DISAMBIGUATES",
                    })
            done_count += 1
            continue

        print(f"  [{group['param_key']}≠{group['canonical_is_not'][:40]}] "
              f"{len(group['functions'])} fns …", file=sys.stderr)
        node = _make_trap_node(group, anthropic_key)
        if node:
            _save_ckpt(key, node)
            all_nodes.append(node)
            for fn in node.get("bound_functions", []):
                disambig_edges.append({
                    "from": node["ghost_id"],
                    "to":   fn,
                    "type": "DISAMBIGUATES",
                })
            new_count += 1

    print(f"[Pass 5] {done_count} cached, {new_count} new LLM calls",
          file=sys.stderr)

    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    output: dict[str, Any] = {
        "pass":          "ghost_pass5",
        "generated_at":  datetime.now(timezone.utc).isoformat(),
        "ghost_nodes":   all_nodes,
        "disambig_edges": disambig_edges,
        "stats": {
            "total_records":  len(records),
            "total_groups":   len(groups),
            "qualifying":     len(groups_sorted),
            "nodes_produced": len(all_nodes),
            "edges_produced": len(disambig_edges),
        },
    }
    OUTPUT.write_text(json.dumps(output, indent=2))
    print(f"\n[Pass 5] ✓ {len(all_nodes)} CONFUSION_TRAP nodes, "
          f"{len(disambig_edges)} DISAMBIGUATES edges → {OUTPUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
