"""Build a variable-centric graph JSON from tracer_kb_graph_physics_full.json.

Reads the unified export (equations + analysis.variable_candidates + ir_edges)
and writes a new artifact whose primary nodes are canonical variables, with
explicit edges for equation↔variable bindings, FEEDS_INTO (equation level), and
SHARED_INPUT (equation pairs + resolved variable when param_key matches).

Input:  data/graph/tracer_kb_graph_physics_full.json
Output: data/graph/tracer_kb_variable_graph_physics.json

Usage:
    python scripts/build_variable_graph.py
    python scripts/build_variable_graph.py --limit 100
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = REPO_ROOT / "data" / "graph" / "tracer_kb_graph_physics_full.json"
DEFAULT_OUTPUT = REPO_ROOT / "data" / "graph" / "tracer_kb_variable_graph_physics.json"

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _slug(s: str) -> str:
    return _SLUG_RE.sub("-", s.lower().strip()).strip("-")


def _eq_func_name(eq_id: str) -> str:
    return eq_id.rsplit("#", 1)[-1]


def _build_alias_maps(
    variable_candidates: list[dict],
) -> tuple[dict[str, str], dict[str, dict]]:
    alias_to_cid: dict[str, str] = {}
    cid_to_candidate: dict[str, dict] = {}
    for vc in variable_candidates:
        cid = vc["candidate_id"]
        cid_to_candidate[cid] = vc
        for alias in vc.get("aliases", []):
            alias_to_cid[alias] = cid
        alias_to_cid[_slug(vc["canonical_name"])] = cid
    return alias_to_cid, cid_to_candidate


def _output_var_mapping(
    equations: list[dict],
    variable_candidates: list[dict],
) -> dict[str, str]:
    eq_func_names = {
        eq.get("func_name") or _eq_func_name(eq.get("id", "")) for eq in equations
    }
    func_name_to_output_cid: dict[str, str] = {}

    for vc in variable_candidates:
        cid = vc["candidate_id"]
        matched_func = None
        for alias in vc.get("aliases", []):
            if alias in eq_func_names:
                matched_func = alias
                break
        if matched_func is None:
            slug = _slug(vc["canonical_name"])
            if slug in eq_func_names:
                matched_func = slug
            elif slug.replace("-", "_") in eq_func_names:
                matched_func = slug.replace("-", "_")
        if matched_func:
            func_name_to_output_cid[matched_func] = cid

    for eq in equations:
        fn = eq.get("func_name") or _eq_func_name(eq.get("id", ""))
        if fn not in func_name_to_output_cid:
            func_name_to_output_cid[fn] = f"var:{_slug(fn)}"

    return func_name_to_output_cid


def _param_key_to_cid(param_key: str, alias_to_cid: dict[str, str]) -> str:
    if param_key in alias_to_cid:
        return alias_to_cid[param_key]
    return f"var:{_slug(param_key)}"


def _merge_enrichment(dst: dict, param_data: dict | None) -> None:
    if not param_data:
        return
    if dst.get("precise_description") is None and param_data.get("precise_description"):
        dst["precise_description"] = param_data["precise_description"]
    if dst.get("source_type") is None and param_data.get("source_type"):
        dst["source_type"] = param_data["source_type"]
    if dst.get("economic_type") is None and param_data.get("economic_type"):
        dst["economic_type"] = param_data["economic_type"]
    for cn in param_data.get("canonical_names", []):
        if cn not in dst["canonical_names"]:
            dst["canonical_names"].append(cn)


def build_variable_graph(data: dict) -> dict:
    equations: list[dict] = list(data.get("equations") or [])
    variable_candidates: list[dict] = list(
        (data.get("analysis") or {}).get("variable_candidates") or []
    )
    ir_edges: dict[str, list] = dict(data.get("ir_edges") or {})

    alias_to_cid, cid_to_candidate = _build_alias_maps(variable_candidates)
    func_out = _output_var_mapping(equations, variable_candidates)
    output_var_ids = set(func_out.values())

    eq_by_id: dict[str, dict] = {eq["id"]: eq for eq in equations}

    variables: dict[str, dict] = defaultdict(
        lambda: {
            "id": "",
            "canonical_name": None,
            "aliases": [],
            "from_variable_candidate": False,
            "variable_type": "atomic",
            "precise_description": None,
            "source_type": None,
            "economic_type": None,
            "canonical_names": [],
            "input_bindings": [],
            "output_bindings": [],
        }
    )

    edges: list[dict] = []

    def ensure(vid: str) -> dict:
        v = variables[vid]
        v["id"] = vid
        v["variable_type"] = "composite" if vid in output_var_ids else "atomic"
        if cid_to_candidate.get(vid):
            vc = cid_to_candidate[vid]
            v["from_variable_candidate"] = True
            v["canonical_name"] = v["canonical_name"] or vc.get("canonical_name")
            for a in vc.get("aliases", []):
                if a not in v["aliases"]:
                    v["aliases"].append(a)
        return v

    for eq in equations:
        eq_id = eq["id"]
        fn = eq.get("func_name") or _eq_func_name(eq_id)
        out_cid = func_out[fn]
        ov = ensure(out_cid)
        ov["output_bindings"].append({"equation_id": eq_id, "func_name": fn})
        edges.append(
            {
                "edge_type": "EQUATION_OUTPUTS_VARIABLE",
                "equation_id": eq_id,
                "func_name": fn,
                "variable_id": out_cid,
            }
        )

        ec_params = (eq.get("enrichment_checkpoint") or {}).get("params") or {}
        for pn in eq.get("parameter_nodes") or []:
            pk = pn.get("param_key") or pn.get("param_name") or ""
            if not pk:
                continue
            vid = _param_key_to_cid(pk, alias_to_cid)
            iv = ensure(vid)
            iv["input_bindings"].append(
                {
                    "equation_id": eq_id,
                    "func_name": fn,
                    "param_key": pk,
                    "param_name": pn.get("param_name"),
                }
            )
            _merge_enrichment(iv, ec_params.get(pk))
            edges.append(
                {
                    "edge_type": "EQUATION_INPUTS_VARIABLE",
                    "equation_id": eq_id,
                    "func_name": fn,
                    "variable_id": vid,
                    "param_key": pk,
                }
            )

    for vid, row in variables.items():
        if row["canonical_name"] is None:
            row["canonical_name"] = vid.replace("var:", "").replace("-", " ")

    eq_id_set = {eq["id"] for eq in equations}

    for e in ir_edges.get("FEEDS_INTO", []):
        if e["from"] not in eq_id_set or e["to"] not in eq_id_set:
            continue
        edges.append(
            {
                "edge_type": "FEEDS_INTO",
                "from_equation_id": e["from"],
                "to_equation_id": e["to"],
            }
        )

    for e in ir_edges.get("SHARED_INPUT", []):
        if e["from"] not in eq_id_set or e["to"] not in eq_id_set:
            continue
        ea = eq_by_id.get(e["from"])
        eb = eq_by_id.get(e["to"])
        if not ea or not eb:
            edges.append(
                {
                    "edge_type": "SHARED_INPUT",
                    "equation_id_a": e["from"],
                    "equation_id_b": e["to"],
                    "param_key": None,
                    "variable_id": None,
                }
            )
            continue
        keys_a = {
            (p.get("param_key") or p.get("param_name") or "")
            for p in ea.get("parameter_nodes") or []
        }
        keys_b = {
            (p.get("param_key") or p.get("param_name") or "")
            for p in eb.get("parameter_nodes") or []
        }
        common = {k for k in keys_a & keys_b if k}
        if len(common) == 1:
            pk = next(iter(common))
            vid = _param_key_to_cid(pk, alias_to_cid)
        else:
            pk = sorted(common)[0] if common else None
            vid = _param_key_to_cid(pk, alias_to_cid) if pk else None

        edges.append(
            {
                "edge_type": "SHARED_INPUT",
                "equation_id_a": e["from"],
                "equation_id_b": e["to"],
                "param_key": pk,
                "variable_id": vid,
                "shared_param_keys": sorted(common) if common else [],
            }
        )

    var_list = sorted(variables.values(), key=lambda x: x["id"])
    edge_counts: dict[str, int] = defaultdict(int)
    for ed in edges:
        edge_counts[ed["edge_type"]] += 1

    return {
        "meta": {
            "schema": "tracer_variable_graph_v1",
            "source_graph": "tracer_kb_graph_physics_full.json",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "equation_count": len(equations),
            "variable_node_count": len(var_list),
            "variable_candidates_source": len(variable_candidates),
        },
        "stats": {
            "variable_node_count": len(var_list),
            "variables_from_candidate": sum(
                1 for v in var_list if v["from_variable_candidate"]
            ),
            "composite_variables": sum(
                1 for v in var_list if v["variable_type"] == "composite"
            ),
            "edge_counts": dict(edge_counts),
        },
        "variables": var_list,
        "edges": edges,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    ap.add_argument(
        "--limit",
        type=int,
        default=0,
        help="if >0, only first N equations (smoke test)",
    )
    args = ap.parse_args()

    print(f"Loading {args.input} …", flush=True)
    with args.input.open(encoding="utf-8") as fh:
        data = json.load(fh)

    if args.limit > 0:
        data = dict(data)
        data["equations"] = data["equations"][: args.limit]

    out = build_variable_graph(data)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    print(
        f"Wrote {args.output} — {out['stats']['variable_node_count']} variables, "
        f"{len(out['edges'])} edges",
        flush=True,
    )


if __name__ == "__main__":
    main()
