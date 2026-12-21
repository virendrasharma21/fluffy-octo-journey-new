#!/usr/bin/env python3
"""
ghost_pass2_regimes.py — Pass 2: BRANCH_CONDITION ghost nodes.

Parses computation_steps and implementation_python for all 803 functions,
extracts if/elif conditions, groups semantically similar conditions, then
calls claude-opus-4-6 to classify each group and create a BRANCH_CONDITION
ghost node grounded in RAG textbook citations.

Reuses existing regime_graph.json output when available.

Outputs:
    data/ghost_enrichment/ghost_pass2_regimes.json

Usage:
    python3 scripts/ghost_pass2_regimes.py
    python3 scripts/ghost_pass2_regimes.py --rebuild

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
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Add python dir to path
REPO_ROOT    = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT / "python"))
from python.tracer_kb.retrieval.retriever import Retriever


GHOST_DIR    = REPO_ROOT / "data" / "ghost_enrichment"
CKPT_DIR     = GHOST_DIR / "checkpoints" / "ghost_pass2"
LANCEDB_DIR  = REPO_ROOT / "lancedb"
REGIME_SRC   = GHOST_DIR / "regime_graph.json"
IR_PATH      = REPO_ROOT / "data" / "graph" / "finance_graph_ir.json"
ENRICH_DIRS  = [
    REPO_ROOT / "data" / "enrichment" / "checkpoints",
    REPO_ROOT / "data" / "enrichment" / "checkpoints_pass1",
]
OUTPUT = GHOST_DIR / "ghost_pass2_regimes.json"

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
# OR_EMBED_URL and prefixes moved to Retriever
LLM_MODEL     = "claude-opus-4-6"

# Threshold: a condition must appear in ≥ N functions to become a ghost node.
MIN_FUNC_COUNT = 2


# ─── HTTP helpers ─────────────────────────────────────────────────────────────

def _backoff(n: int) -> None:
    time.sleep(min(2 ** (n + 1), 8))


# _embed and _search_chunks removed, using Retriever instead
retriever = Retriever(repo_root=REPO_ROOT, lancedb_dir=LANCEDB_DIR)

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


# ─── LanceDB query ────────────────────────────────────────────────────────────

def _search_chunks(db: Any, vec: list[float], top_k: int = 5) -> list[dict[str, Any]]:
    try:
        tbl = db.open_table("chunks")
        results = (
            tbl.search(vec)
               .limit(top_k)
               .select(["source", "text"])
               .to_list()
        )
        return [{"source": r.get("source", ""), "text": r.get("text", "")}
                for r in results]
    except Exception as exc:
        print(f"  [warn] LanceDB search failed: {exc}", file=sys.stderr)
        return []


# ─── Condition extraction ─────────────────────────────────────────────────────

# Patterns that signal a regime / branch condition in computation steps.
_COND_RE = re.compile(
    r"(?:If|When|For|In case)\s+(.{10,200}?)(?:\.|,|then|:)", re.IGNORECASE
)
_CODE_IF_RE = re.compile(r"if\s+(.+?)(?:\s*:|\s+then)", re.IGNORECASE)


def _extract_conditions(item: dict[str, Any]) -> list[str]:
    """Return candidate condition strings from a function's enrichment item."""
    conditions: list[str] = []

    # From implicit_constraints with type 'regime' or 'instrument_scope'.
    for ic in item.get("implicit_constraints", []):
        ic_type = (ic.get("type") or "").lower()
        if ic_type in ("regime", "instrument_scope", "compounding_convention",
                       "distribution_assumption", "precondition"):
            c = ic.get("constraint", "")
            if c and len(c) > 15:
                conditions.append(c[:300])

    # From edge_case_behavior conditions.
    for ec in item.get("edge_case_behavior", []):
        if isinstance(ec, dict):
            c = ec.get("condition", "") or ec.get("behavior", "")
        else:
            c = str(ec)
        if c and len(c) > 15:
            conditions.append(str(c)[:300])

    return conditions


def _normalise(s: str) -> str:
    """Normalise whitespace and punctuation for grouping."""
    return re.sub(r"\s+", " ", s.strip().lower())


# ─── Grouping ─────────────────────────────────────────────────────────────────

def _group_conditions(
    func_conditions: dict[str, list[str]],
) -> list[dict[str, Any]]:
    """
    Lightweight exact-normalisation grouping: identical conditions are merged;
    remaining singletons are kept for LLM classification.
    Returns list of groups: {canonical, functions, condition_texts}.
    """
    groups: dict[str, dict[str, Any]] = {}

    for fn, conds in func_conditions.items():
        for cond in conds:
            key = _normalise(cond)[:120]  # truncate to stable key length
            if key not in groups:
                groups[key] = {"canonical": cond, "functions": [], "condition_texts": []}
            if fn not in groups[key]["functions"]:
                groups[key]["functions"].append(fn)
            groups[key]["condition_texts"].append(cond[:200])

    # Keep only groups with ≥ MIN_FUNC_COUNT functions.
    return [g for g in groups.values() if len(g["functions"]) >= MIN_FUNC_COUNT]


# ─── LLM classification ───────────────────────────────────────────────────────

SYSTEM = """You are classifying financial regime / branch conditions into typed ghost nodes.

For each condition group, classify and return a single BRANCH_CONDITION ghost node.

Return valid JSON (no markdown fences):
{
  "ghost_id": "ghost:regime:<slug>",
  "node_type": "BRANCH_CONDITION",
  "regime_class": "instrument_scope | regime | compounding_convention | distribution_assumption | edge_case",
  "canonical_condition": "Short canonical statement of the condition",
  "description": "One-sentence explanation of what changes when this condition activates.",
  "textbook_citation": "Author (year) p.N or equivalent",
  "bound_functions": ["func1", "func2"],
  "activation_condition": "Exact condition predicate (code-like)",
  "never_stated": true
}"""


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def _classify_group(
    group: dict[str, Any],
    rag_text: str,
    anthropic_key: str,
) -> dict[str, Any] | None:
    sample_conds = list(dict.fromkeys(group["condition_texts"]))[:6]
    user = (
        f"Condition group (appears in {len(group['functions'])} functions):\n\n"
        f"Sample conditions:\n"
        + "\n".join(f"  - {c}" for c in sample_conds)
        + f"\n\nFunctions: {group['functions'][:20]}\n\n"
        f"Textbook context:\n{rag_text[:1500]}\n\n"
        "Produce a BRANCH_CONDITION ghost node for this group."
    )
    try:
        raw  = _anthropic_complete(anthropic_key, SYSTEM, user)
        node = json.loads(_clean_json(raw))
        # Ensure required fields.
        node.setdefault("ghost_id", f"ghost:regime:{_slug(group['canonical'])}")
        node.setdefault("bound_functions", group["functions"])
        node["never_stated"]   = True
        node["created_by_pass"] = "ghost_pass2"
        node["created_at"]      = datetime.now(timezone.utc).isoformat()
        return node
    except Exception as exc:
        print(f"  [warn] classify_group failed: {exc}", file=sys.stderr)
        return None


# ─── Checkpoint helpers ───────────────────────────────────────────────────────

def _ckpt_key(group: dict[str, Any]) -> str:
    return _slug(group["canonical"])


def _is_done(key: str) -> bool:
    return (CKPT_DIR / f"{key}.json").exists()


def _save_ckpt(key: str, node: dict[str, Any]) -> None:
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    (CKPT_DIR / f"{key}.json").write_text(json.dumps(node, indent=2))


def _load_ckpt(key: str) -> dict[str, Any] | None:
    p = CKPT_DIR / f"{key}.json"
    return json.loads(p.read_text()) if p.exists() else None


# ─── Convert existing regime_graph.json ───────────────────────────────────────

def _convert_regime_graph(rg: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Convert regime_graph.json nodes (from ghost_protocol.py Pass 5) to the
    BRANCH_CONDITION ghost node format used by this pass.
    """
    nodes: list[dict[str, Any]] = []
    for rn in rg.get("regime_nodes", []):
        old_id = rn.get("node_id", "")
        slug   = _slug(rn.get("condition", old_id)[:80])
        node   = {
            "ghost_id":           f"ghost:regime:{slug}",
            "node_type":          "BRANCH_CONDITION",
            "regime_class":       "regime",
            "canonical_condition": rn.get("condition", "")[:300],
            "description":        rn.get("condition", ""),
            "textbook_citation":  "",
            "bound_functions":    [rn.get("source_function", "")],
            "activation_condition": rn.get("condition", "")[:200],
            "binding":            rn.get("binding", "soft"),
            "never_stated":       True,
            "created_by_pass":    "ghost_pass2",
            "created_at":         datetime.now(timezone.utc).isoformat(),
            "_source":            "regime_graph_v1",
        }
        nodes.append(node)
    return nodes


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Pass 2 — BRANCH_CONDITION ghost nodes from regime conditions.")
    ap.add_argument("--rebuild", action="store_true",
                    help="Ignore checkpoints and rerun all groups")
    ap.add_argument("--no-llm", action="store_true",
                    help="Only convert regime_graph.json, skip new LLM calls")
    args = ap.parse_args()

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
    or_key        = os.environ.get("OPENROUTER_API_KEY", "")

    all_nodes: list[dict[str, Any]] = []

    # ── Layer 1: convert existing regime_graph.json ───────────────────────────
    if REGIME_SRC.exists():
        rg = json.loads(REGIME_SRC.read_text())
        converted = _convert_regime_graph(rg)
        print(f"[Pass 2] Converted {len(converted)} nodes from regime_graph.json",
              file=sys.stderr)
        all_nodes.extend(converted)
        # Deduplicate: build a set of canonical conditions already present.
        existing_conds = {_normalise(n["canonical_condition"])[:80]
                          for n in all_nodes}
    else:
        print("[Pass 2] regime_graph.json not found; building from scratch",
              file=sys.stderr)
        existing_conds: set[str] = set()

    if args.no_llm:
        print("[Pass 2] --no-llm: skipping corpus scan and LLM calls",
              file=sys.stderr)
        _write(all_nodes)
        return

    if not anthropic_key or not or_key:
        print("FATAL: ANTHROPIC_API_KEY and OPENROUTER_API_KEY required for LLM pass",
              file=sys.stderr)
        sys.exit(1)

    # ── Layer 2: extract new conditions from enrichment checkpoints ────────────
    print("[Pass 2] Loading enrichment …", file=sys.stderr)
    all_items: list[Any] = []
    for d in ENRICH_DIRS:
        for cp in sorted(glob.glob(str(d / "*.json"))):
            try:
                items = json.loads(Path(cp).read_text())
                if isinstance(items, list):
                    all_items.extend(items)
            except Exception:
                pass
    func_map: dict[str, Any] = {i["function_name"]: i for i in all_items
                                 if i.get("function_name")}
    print(f"  {len(func_map)} functions loaded", file=sys.stderr)

    func_conditions: dict[str, list[str]] = {}
    for fn, item in func_map.items():
        conds = _extract_conditions(item)
        if conds:
            func_conditions[fn] = conds

    groups = _group_conditions(func_conditions)
    # Filter: skip groups whose canonical condition is already captured.
    new_groups = [
        g for g in groups
        if _normalise(g["canonical"])[:80] not in existing_conds
    ]
    print(f"[Pass 2] {len(groups)} condition groups; {len(new_groups)} new "
          f"(not in regime_graph)", file=sys.stderr)

    # ── LLM classify new groups ────────────────────────────────────────────────
    new_count  = 0
    done_count = 0

    for group in new_groups:
        key = _ckpt_key(group)

        if not args.rebuild and _is_done(key):
            node = _load_ckpt(key)
            if node:
                all_nodes.append(node)
            done_count += 1
            continue

        rag_text = "(no RAG context)"
        try:
            # Use unified Retriever for grounding
            query = f"financial condition: {group['canonical'][:100]}"
            hits = asyncio.run(retriever.search_chunks(query, top_k=5, threshold=0.4))
            rag_text = "\n\n".join([f"[{h.source}]\n{h.text[:400]}" for h in hits])
        except Exception as exc:
            print(f"  [warn] RAG search failed: {exc}", file=sys.stderr)

        node = _classify_group(group, rag_text, anthropic_key)
        if node:
            _save_ckpt(key, node)
            all_nodes.append(node)
            new_count += 1
            print(f"  ✓ {node.get('ghost_id','?')} "
                  f"({len(group['functions'])} fns)", file=sys.stderr)

    print(f"[Pass 2] {done_count} cached, {new_count} new LLM calls",
          file=sys.stderr)
    _write(all_nodes)


def _write(nodes: list[dict[str, Any]]) -> None:
    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    output: dict[str, Any] = {
        "pass":         "ghost_pass2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "ghost_nodes":  nodes,
        "stats": {
            "total_nodes":   len(nodes),
            "by_class":      _count_by(nodes, "regime_class"),
        },
    }
    OUTPUT.write_text(json.dumps(output, indent=2))
    print(f"\n[Pass 2] ✓ {len(nodes)} BRANCH_CONDITION nodes → {OUTPUT}",
          file=sys.stderr)


def _count_by(nodes: list[dict[str, Any]], field: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for n in nodes:
        k = n.get(field, "unknown")
        counts[k] = counts.get(k, 0) + 1
    return counts


if __name__ == "__main__":
    main()
