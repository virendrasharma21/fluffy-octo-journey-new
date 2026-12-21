#!/usr/bin/env python3
"""Phase E (physics): synthesize NEVER_STATED ghost nodes from the enriched DKG.

No books, no new LLM calls. Phase D already produced the LLM disambiguation
(per-variable ``is_not``, per-equation ``implicit_constraints``); the unit typing
already reveals overloaded terms (one ``param_key`` mapped to >1 ``quantity_kind``).
This builder deterministically turns those into the four ghost node families the
finance ghost passes produced — replacing the book-grounded ghost_pass{1,2,4,5}
+ ghost_merge stack for the no-books physics corpus:

  TERM_DISTINCTION  (≈ ghost_pass1)  one param_key carrying >1 quantity_kind across
                                     functions — a genuine wrong-quantity confusion.
  CONFUSION_TRAP    (≈ ghost_pass5)  a variable's ``is_not`` entries (wrong quantity /
                                     frame / gauge / coordinate-vs-physical).
  CONSTRAINT        (≈ ghost_pass4)  implicit_constraints of type symmetry /
                                     conservation_law / boundary_condition / dimensional.
  REGIME            (≈ ghost_pass2)  implicit_constraints of type regime /
                                     domain_of_validity / conditional_activation.

All nodes are ``never_stated: true`` and carry the Phase-D ``verification`` (default
llm_judge). Output: data/ghost_enrichment_physics/ghost_nodes.json — the NEVER_STATED
set the slicer injects post-selection (must never appear in rendered scenario text).
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

REGIME_TYPES = {"regime", "domain_of_validity", "conditional_activation", "precondition", "instrument_scope"}


def slug(s: str) -> str:
    import re
    return re.sub(r"[^a-z0-9]+", "-", s.lower().strip()).strip("-") or "x"


def build(dkg: dict) -> list[dict]:
    variables = dkg["variables"]
    equations = dkg["equations"]
    nodes: list[dict] = []

    # ── TERM_DISTINCTION: param_key (canonical_name) carrying >1 quantity_kind ──
    by_key: dict[str, dict[str, dict]] = defaultdict(dict)  # param_key -> qk -> var
    for v in variables:
        if v.get("node_type") != "var" or v.get("variable_type") != "atomic":
            continue
        key = (v.get("canonical_name") or "").strip().lower()
        qk = v.get("economic_type") or "unit_unknown"
        if key:
            by_key[key][qk] = v
    for key, qmap in sorted(by_key.items()):
        kinds = sorted(k for k in qmap if k not in ("unit_unknown", ""))
        if len(kinds) < 2:
            continue
        funcs = sorted({ai["equation_id"] for qk in qmap for ai in (qmap[qk].get("appears_in") or [])})
        nodes.append({
            "node_id": f"ghost:term_distinction:{slug(key)}",
            "node_type": "TERM_DISTINCTION",
            "never_stated": True,
            "verification": "formula",  # quantity_kind/dimension is code-true (deterministic)
            "param_key": key,
            "quantity_kinds": kinds,
            "units": sorted({qmap[k].get("unit") or "" for k in qmap if qmap[k].get("unit")}),
            "description": (f"The symbol '{key}' is OVERLOADED across the corpus: it denotes "
                            f"different physical quantities ({', '.join(kinds)}). The model must use "
                            f"the quantity_kind/unit dictated by each function's context, not assume one meaning."),
            "bound_to_functions": funcs[:50],
            "cluster_size": len(funcs),
            "created_by": "ghost_physics_term_distinction",
        })

    # ── CONFUSION_TRAP: per variable with is_not ──────────────────────────────
    for v in variables:
        is_not = v.get("is_not") or []
        if not is_not:
            continue
        confusions = []
        for it in is_not:
            if isinstance(it, dict):
                confusions.append(it.get("confused_with") or it.get("distinction") or "")
            elif isinstance(it, str):
                confusions.append(it)
        confusions = [c for c in confusions if c]
        if not confusions:
            continue
        nodes.append({
            "node_id": f"ghost:trap:{v['node_id'].replace('var:', '')}",
            "node_type": "CONFUSION_TRAP",
            "never_stated": True,
            "verification": "llm_judge",
            "judge_rubric": f"Did the answer avoid confusing '{v.get('canonical_name')}' with: {confusions[0]}? yes/no",
            "target_variable": v["node_id"],
            "param_key": v.get("canonical_name"),
            "quantity_kind": v.get("economic_type"),
            "confusions": confusions[:5],
            "description": f"Confusion trap for '{v.get('canonical_name')}' ({v.get('economic_type')}): " + "; ".join(confusions[:3]),
            "created_by": "ghost_physics_trap",
        })

    # ── CONSTRAINT / REGIME: from equations' implicit_constraints ─────────────
    for e in equations:
        for i, ic in enumerate(e.get("implicit_constraints") or []):
            if not isinstance(ic, dict):
                continue
            ctype = (ic.get("type") or "").lower()
            family = "REGIME" if ctype in REGIME_TYPES else "CONSTRAINT"
            nodes.append({
                "node_id": f"ghost:{family.lower()}:{slug(e['func_name'])}:{i}",
                "node_type": family,
                "never_stated": True,
                "verification": ic.get("verification") or "llm_judge",
                "condition_evaluable": ic.get("condition_evaluable") or "",
                "judge_rubric": ic.get("judge_rubric") or "",
                "constraint_type": ctype or "mathematical",
                "constraint": ic.get("constraint") or "",
                "binding": ic.get("binding") or "hard",
                "source_equation": e["node_id"],
                "func_name": e["func_name"],
                "variables_bound": ic.get("variables_bound") or [],
                "description": ic.get("constraint") or "",
                "created_by": "ghost_physics_constraint",
            })
    return nodes


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase E physics: NEVER_STATED ghost nodes from the enriched DKG (no books, no LLM)")
    ap.add_argument("--dkg", default="data/graph/dkg_enriched_physics.json")
    ap.add_argument("--output", default="data/ghost_enrichment_physics/ghost_nodes.json")
    args = ap.parse_args()

    dkg = json.loads(Path(args.dkg).read_text(encoding="utf-8"))
    nodes = build(dkg)

    counts: dict[str, int] = defaultdict(int)
    for n in nodes:
        counts[n["node_type"]] += 1
    out = {
        "schema": "ghost_nodes_physics_v1",
        "source_dkg": Path(args.dkg).name,
        "n_nodes": len(nodes),
        "node_type_counts": dict(sorted(counts.items())),
        "never_stated_note": "These nodes must NEVER appear in rendered scenario text; the model must satisfy them unprompted.",
        "nodes": nodes,
    }
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out_path}")
    print(f"  ghost nodes: {len(nodes)} | by type: {dict(sorted(counts.items()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
