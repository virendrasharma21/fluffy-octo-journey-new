#!/usr/bin/env python3
"""
ghost_merge.py — Ghost Protocol final merge.

Reads all five ghost pass output files and merges them into a single
`data/ghost_enrichment/ghost_nodes.json` that:

  1. Deduplicates on ghost_id (last pass wins for identical IDs).
  2. Collects all edge types across passes into a unified edges list.
  3. Annotates each node with its source pass.
  4. Writes summary statistics by node_type.
  5. Optionally extends the IR to v2.0.0 (--extend-ir flag).

Usage:
    python3 scripts/ghost_merge.py
    python3 scripts/ghost_merge.py --dry-run      # print stats, do not write
    python3 scripts/ghost_merge.py --extend-ir    # also update finance_graph_ir.json

Outputs:
    data/ghost_enrichment/ghost_nodes.json   (overwritten)
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
GHOST_DIR = REPO_ROOT / "data" / "ghost_enrichment"

# Ordered pass outputs — later passes' nodes take precedence on ghost_id collision.
PASS_FILES: list[tuple[str, Path]] = [
    ("ghost_pass1", GHOST_DIR / "ghost_pass1_term_distinction.json"),
    ("ghost_pass2", GHOST_DIR / "ghost_pass2_regimes.json"),
    ("ghost_pass3", GHOST_DIR / "ghost_pass3_concepts.json"),
    ("ghost_pass4", GHOST_DIR / "ghost_pass4_constraints.json"),
    ("ghost_pass5", GHOST_DIR / "ghost_pass5_traps.json"),
]

OUTPUT        = GHOST_DIR / "ghost_nodes.json"
IR_PATH       = REPO_ROOT / "data" / "graph" / "finance_graph_ir.json"
IR_SCHEMA_V2  = "2.0.0"


# ─── Node loading ──────────────────────────────────────────────────────────────

def _load_pass(pass_id: str, path: Path) -> tuple[list[dict[str, Any]],
                                                    list[dict[str, Any]]]:
    """
    Load nodes and edges from a pass output file.
    Returns (nodes, edges).
    """
    if not path.exists():
        print(f"  [{pass_id}] {path.name} not found — skipping", file=sys.stderr)
        return [], []

    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        print(f"  [{pass_id}] JSON parse error: {exc}", file=sys.stderr)
        return [], []

    if isinstance(data, list):
        return data, []

    nodes = data.get("ghost_nodes", [])
    # Collect any edge list present under common key names.
    edges: list[dict[str, Any]] = []
    for edge_key in ("requires_edges", "disambig_edges", "activation_edges",
                     "edges"):
        edges.extend(data.get(edge_key, []))

    print(f"  [{pass_id}] {len(nodes)} nodes, {len(edges)} edges loaded",
          file=sys.stderr)
    return nodes, edges


# ─── Deduplication ────────────────────────────────────────────────────────────

def _dedup_nodes(
    all_nodes: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Deduplicate on ghost_id; later entries override earlier ones.
    Nodes without a ghost_id are kept (assigned a synthetic ID).
    """
    by_id: dict[str, dict[str, Any]] = {}
    no_id: list[dict[str, Any]] = []
    for i, node in enumerate(all_nodes):
        gid = node.get("ghost_id", "")
        if not gid:
            # Assign synthetic ID to avoid silently dropping the node.
            node = dict(node)
            node["ghost_id"] = f"ghost:unnamed:{i}"
            no_id.append(node)
        else:
            by_id[gid] = node  # last write wins

    return list(by_id.values()) + no_id


def _dedup_edges(edges: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str, str]] = set()
    result: list[dict[str, Any]] = []
    for e in edges:
        key = (e.get("from", ""), e.get("to", ""), e.get("type", ""))
        if key in seen:
            continue
        seen.add(key)
        result.append(e)
    return result


# ─── IR extension ─────────────────────────────────────────────────────────────

def _extend_ir(nodes: list[dict[str, Any]], edges: list[dict[str, Any]]) -> None:
    """
    Add a `ghost_nodes` section to finance_graph_ir.json and bump
    schema_version to v2.0.0.
    """
    if not IR_PATH.exists():
        print(f"  [extend-ir] {IR_PATH} not found — skipping", file=sys.stderr)
        return

    ir = json.loads(IR_PATH.read_text())
    ir["schema_version"] = IR_SCHEMA_V2
    ir["ghost_nodes"]     = nodes
    ir["ghost_edges"]     = edges
    ir["ghost_generated_at"] = datetime.now(timezone.utc).isoformat()

    IR_PATH.write_text(json.dumps(ir, indent=2))
    print(f"  [extend-ir] ✓ IR updated to v{IR_SCHEMA_V2} with {len(nodes)} ghost nodes",
          file=sys.stderr)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Ghost Protocol final merge — combine all pass outputs.")
    ap.add_argument("--dry-run",    action="store_true",
                    help="Print statistics without writing output files")
    ap.add_argument("--extend-ir",  action="store_true",
                    help="Also extend finance_graph_ir.json to schema v2.0.0")
    args = ap.parse_args()

    print("[Ghost Merge] Loading pass outputs …", file=sys.stderr)

    all_nodes: list[dict[str, Any]] = []
    all_edges: list[dict[str, Any]] = []

    for pass_id, path in PASS_FILES:
        nodes, edges = _load_pass(pass_id, path)
        all_nodes.extend(nodes)
        all_edges.extend(edges)

    deduped_nodes = _dedup_nodes(all_nodes)
    deduped_edges = _dedup_edges(all_edges)

    # ── Statistics ────────────────────────────────────────────────────────────
    by_type: dict[str, int] = {}
    by_pass: dict[str, int] = {}
    never_stated_count = 0
    for n in deduped_nodes:
        nt = n.get("node_type", "UNKNOWN")
        by_type[nt] = by_type.get(nt, 0) + 1
        bp = n.get("created_by_pass", "unknown")
        by_pass[bp] = by_pass.get(bp, 0) + 1
        if n.get("never_stated"):
            never_stated_count += 1

    by_edge_type: dict[str, int] = {}
    for e in deduped_edges:
        et = e.get("type", "UNKNOWN")
        by_edge_type[et] = by_edge_type.get(et, 0) + 1

    print(f"\n[Ghost Merge] Summary", file=sys.stderr)
    print(f"  Total nodes:  {len(deduped_nodes)}", file=sys.stderr)
    print(f"  Total edges:  {len(deduped_edges)}", file=sys.stderr)
    print(f"  Never-stated: {never_stated_count}", file=sys.stderr)
    print(f"  By node type:", file=sys.stderr)
    for nt, cnt in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"    {nt:<30} {cnt}", file=sys.stderr)
    print(f"  By edge type:", file=sys.stderr)
    for et, cnt in sorted(by_edge_type.items(), key=lambda x: -x[1]):
        print(f"    {et:<30} {cnt}", file=sys.stderr)

    if args.dry_run:
        print("\n[Ghost Merge] --dry-run: no files written.", file=sys.stderr)
        return

    # ── Write output ──────────────────────────────────────────────────────────
    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    output: dict[str, Any] = {
        "schema_version": "ghost_v1.0",
        "generated_at":   datetime.now(timezone.utc).isoformat(),
        "ghost_nodes":    deduped_nodes,
        "ghost_edges":    deduped_edges,
        "stats": {
            "total_nodes":      len(deduped_nodes),
            "total_edges":      len(deduped_edges),
            "never_stated":     never_stated_count,
            "by_node_type":     by_type,
            "by_source_pass":   by_pass,
            "by_edge_type":     by_edge_type,
        },
    }
    OUTPUT.write_text(json.dumps(output, indent=2))
    print(f"\n[Ghost Merge] ✓ {len(deduped_nodes)} nodes, "
          f"{len(deduped_edges)} edges → {OUTPUT}", file=sys.stderr)

    if args.extend_ir:
        _extend_ir(deduped_nodes, deduped_edges)


if __name__ == "__main__":
    main()
