#!/usr/bin/env python3
"""Export the new KB constraint graph + RLVR cases to graph-viewer format.

Produces:
1. constraint_graph_ir.json — matches the existing viewer schema (schema_version 2.0.0)
2. rlvr_cases_overlay.json — optional overlay showing the 5 God-tier case slices

Usage:
    python scripts/export_constraint_graph_viewer.py [--dkg data/graph/dkg_enriched_physics.json]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dkg", default="data/graph/dkg_enriched_physics.json")
    parser.add_argument("--output-cg", default="graph-viewer/public/constraint_graph_ir_physics.json")
    parser.add_argument("--output-rlvr", default="graph-viewer/public/rlvr_cases_overlay_physics.json")
    parser.add_argument("--cases", default="data/rlvr_physics/cases.json")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

    print("Loading DKG and building constraint graph...")
    from python.tracer_kb.kb.graph.constraint_source import ConstraintGraphSource
    cgs = ConstraintGraphSource().load(args.dkg)
    cg = cgs.constraint_graph
    kb = cgs.kb

    nodes = _export_nodes(cg, cgs)
    edges = _export_edges(cg)
    stats = _compute_stats(nodes, edges)

    payload = {
        "schema_version": "2.0.0",
        "source_ir": args.dkg,
        "source_enrichment": "kb/populate.py auto-populated",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "nodes": nodes,
        "edges": edges,
        "stats": stats,
    }

    out_cg = Path(args.output_cg)
    out_cg.parent.mkdir(parents=True, exist_ok=True)
    with open(out_cg, "w") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(nodes)} nodes + {len(edges)} edges to {out_cg} ({out_cg.stat().st_size:,} bytes)")

    cases_path = Path(args.cases)
    if cases_path.exists():
        _export_rlvr_overlay(cases_path, Path(args.output_rlvr))

    return 0


def _export_nodes(cg, cgs) -> list[dict]:
    """Convert constraint nodes to viewer format."""
    nodes: list[dict] = []

    for nid, node in cg.nodes.items():
        eq_id = node.source_equation_id or ""
        eq_data = {}
        if eq_id:
            try:
                eq_data = cgs.node_data(eq_id)
            except KeyError:
                pass

        entry: dict = {
            "id": nid,
            "node_type": node.node_type.value.upper(),
            "visibility": node.visibility.value,
            "verification": node.verification.value,
            "d_c_weight": node.d_c_weight,
            "never_stated": node.visibility.value == "never_stated",
            "description": node.description,
        }

        if eq_data:
            entry["func_name"] = eq_data.get("func_name", "")
            entry["human_name"] = eq_data.get("human_name", "")
            entry["domain"] = (eq_data.get("domain") or [""])[0] if eq_data.get("domain") else ""
            entry["sub_domain"] = eq_data.get("sub_domain", "")
            entry["difficulty_tier"] = eq_data.get("difficulty_tier")
            entry["source_equation_id"] = eq_id

        if node.source_procedure_id:
            entry["source_procedure_id"] = node.source_procedure_id
        if node.source_block_id:
            entry["source_block_id"] = node.source_block_id
        if node.condition_evaluable:
            entry["condition_evaluable"] = node.condition_evaluable

        nodes.append(entry)

    return nodes


def _export_edges(cg) -> list[dict]:
    """Convert constraint edges to viewer format."""
    edges: list[dict] = []
    for edge in cg.edges:
        entry = {
            "from": edge.from_id,
            "to": edge.to_id,
            "edge_type": edge.edge_type.value.upper(),
        }
        if edge.metadata:
            entry["metadata"] = edge.metadata
        edges.append(entry)
    return edges


def _compute_stats(nodes: list[dict], edges: list[dict]) -> dict:
    node_types: dict[str, int] = {}
    for n in nodes:
        t = n.get("node_type", "?")
        node_types[t] = node_types.get(t, 0) + 1

    edge_types: dict[str, int] = {}
    for e in edges:
        t = e.get("edge_type", "?")
        edge_types[t] = edge_types.get(t, 0) + 1

    return {
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "node_type_counts": dict(sorted(node_types.items())),
        "edge_type_counts": dict(sorted(edge_types.items())),
    }


def _export_rlvr_overlay(cases_path: Path, output: Path) -> None:
    """Export RLVR test case slices as a viewer overlay."""
    with open(cases_path) as f:
        data = json.load(f)

    cases_out = []
    for c in data.get("cases", []):
        case_entry = {
            "case_id": c["case_id"],
            "domain": c["domain"],
            "difficulty": c["difficulty"],
            "world": {
                "regime": c.get("world", {}).get("regime"),
                "limit": c.get("world", {}).get("limit"),
                "frame": c.get("world", {}).get("frame"),
                "unit_system": c.get("world", {}).get("unit_system"),
            },
            "equation_ids": list(c["slice_bundle"]["eq_ids"]),
            "variable_ids": list(c["slice_bundle"]["var_ids"]),
            "n_steps": len(c["canonical"]["ground_truth"]["steps"]),
            "n_rubric_items": len(c["canonical"]["rubric"]["items"]),
            "n_exhibits": len(c["observed"]["exhibits"]),
            "n_hidden_constraints": len(c["canonical"]["hidden_constraints"]),
            "gt_chain": [
                {
                    "equation_id": s["equation_id"],
                    "func_name": s["func_name"],
                    "output": s["output"],
                    "status": s["status"],
                }
                for s in c["canonical"]["ground_truth"]["steps"]
            ],
        }
        cases_out.append(case_entry)

    overlay = {
        "schema_version": "1.0.0",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "n_cases": len(cases_out),
        "cases": cases_out,
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w") as f:
        json.dump(overlay, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(cases_out)} RLVR case overlays to {output} ({output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    raise SystemExit(main())
