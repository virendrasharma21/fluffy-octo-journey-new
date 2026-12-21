#!/usr/bin/env python3
"""Phase I->eval bridge (physics): physics_graph_ir.json -> dkg_enriched_physics.json.

Physics twin of scripts/decompose_and_enrich.py. Emits the IDENTICAL dkg_v1
schema (same field NAMES the eval pipeline consumes) with physics VALUES:
  * economic_type slot HOLDS the quantity_kind value (energy|length|...) [Cluster A]
  * unit + dimensional_chain are FILLED from the F0 SI typing (finance left them null)
  * source_type in {measured|derived|defined|fundamental_constant}            [§7]
  * category_assignments use physics rationale (capability category enums kept) [G3]

Variable universe is DETERMINISTIC: built from the IR's unit-typed
parameter_nodes, deduped by (param_key, quantity_kind) -- the model-free graph
identity [B6]. The optional LLM enrichment (variable_enrichment_physics.json)
and F0 symmetry overlay are merged as LABELED OVERLAYS when present; the DKG is
fully valid WITHOUT them (deterministic-only), and an LLM Phase-D run later just
adds is_not / valid_range / canonical_names / implicit_constraints on top.

GROUND TRUTH note: '# check:' lines (if any) are NOT ground truth -- GT is the
function EXECUTED on fabricated inputs by the eval sandbox [Cluster D].
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

# Module-level physical constants in the corpus (params bound to these are
# fundamental_constant, not measured).
FUNDAMENTAL_CONSTANTS = {
    "c", "h", "hbar", "k_b", "k_boltzmann", "e_charge", "m_e", "m_p", "m_n",
    "n_a", "g", "epsilon_0", "mu_0", "sigma_sb", "r_gas", "alpha_fs", "a_0",
    "ry_ev", "mu_b", "mu_n", "phi_0", "ev", "g_grav",
}

_slug_re = re.compile(r"[^a-z0-9]+")


def slugify(s: str) -> str:
    out = _slug_re.sub("-", s.strip().lower()).strip("-")
    return out or "x"


def physics_category(domain: str, has_constraints: bool, is_output: bool) -> list[dict]:
    """Physics rubric category assignments (capability-category enums kept; physics
    rationale, NOT finance) [Cluster A / G3]."""
    cats = [{
        "category": "content_quality_domain_knowledge",
        "rationale": f"Tests correct application of physics in {domain or 'physics'}",
        "rank": 1,
    }]
    if is_output:
        cats.append({
            "category": "action_execution",
            "rationale": "Tests correct numeric output of the physical quantity",
            "rank": 2,
        })
    if has_constraints:
        cats.append({
            "category": "contextual_reasoning_reflexivity",
            "rationale": "Has never-stated physical constraints (regime / symmetry / units)",
            "rank": len(cats) + 1,
        })
    return cats[:3]


def _grounding_for(e: dict, grounding_map: dict) -> dict:
    """Per-equation grounding overlay (sources[] + formula_confirmed verdict + quote).
    Keyed by IR equation id first, func_name as fallback. Empty default keeps the
    DKG valid when grounding has not run (deterministic-only)."""
    g = grounding_map.get(e.get("id")) or grounding_map.get(e.get("func_name")) or {}
    return {
        "sources": g.get("sources", []),
        "formula_confirmed": g.get("formula_confirmed"),       # "yes" | "no" | None
        "verifying_quote": g.get("verifying_quote"),
        "grounding_status": g.get("grounding_status", "ungrounded"),
        "notes": g.get("notes", ""),
    }


def load_json(path: str | None):
    if not path:
        return None
    p = Path(path)
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(description="Physics DKG decompose (IR -> dkg_enriched_physics.json)")
    ap.add_argument("--ir", default="data/graph/physics_graph_ir.json")
    ap.add_argument("--enrichment", default="", help="optional variable_enrichment_physics.json (LLM overlay)")
    ap.add_argument("--symmetry", default="data/physics/symmetry_frame_metadata.json", help="optional F0 frame overlay")
    ap.add_argument("--grounding", default="", help="optional grounding_sources_physics.json overlay")
    ap.add_argument("--output", default="data/graph/dkg_enriched_physics.json")
    ap.add_argument("--limit", type=int, default=0, help="0 = all equations")
    args = ap.parse_args()

    ir = load_json(args.ir)
    if ir is None:
        print(f"ERROR: IR not found: {args.ir}")
        return 2
    enrich = load_json(args.enrichment)
    symmetry = load_json(args.symmetry)
    grounding = load_json(args.grounding)
    grounding_map = (grounding or {}).get("grounding", {}) if grounding else {}
    sym_funcs = (symmetry or {}).get("functions", {})
    enrich_funcs = (enrich or {}).get("functions", {}) if enrich else {}

    equations_ir = ir.get("equations", [])
    if args.limit > 0:
        equations_ir = equations_ir[: args.limit]
    eq_funcnames = {e["func_name"] for e in equations_ir}

    # ── reverse y_as_x => feeds_in_from ───────────────────────────────────
    feeds_in: dict[str, list[str]] = {}
    for e in equations_ir:
        for tgt in e.get("y_as_x") or []:
            if tgt in eq_funcnames:
                feeds_in.setdefault(tgt, []).append(e["func_name"])

    # ── deterministic variable universe from parameter_nodes ──────────────
    var_nodes: dict[str, dict] = {}

    def vid_for(param_key: str, qk: str) -> str:
        base = "var:" + slugify(param_key)
        if qk and qk not in ("", "unit_unknown"):
            base += "--" + slugify(qk)
        return base

    # index IR param typing by (func, param_name)
    param_typing: dict[tuple[str, str], dict] = {}
    for e in equations_ir:
        for p in e.get("params") or []:
            param_typing[(e["func_name"], p["name"])] = p

    eq_id_by_func = {e["func_name"]: f"eq:{slugify(e['func_name'])}" for e in equations_ir}

    def ensure_input_var(param_key: str, p: dict, eq_id: str, param_name: str, desc: str) -> str:
        qk = (p or {}).get("quantity_kind") or "unit_unknown"
        vid = vid_for(param_key, qk)
        node = var_nodes.get(vid)
        lk = param_key.lower()
        if node is None:
            src = "fundamental_constant" if lk in FUNDAMENTAL_CONSTANTS else "measured"
            node = {
                "node_id": vid, "node_type": "var",
                "canonical_name": param_key, "aliases": [], "symbol": None,
                "variable_type": "atomic", "source_type": src,
                "economic_type": qk,  # quantity_kind in the kept slot
                "unit": (p or {}).get("unit"),
                "domain": [], "sub_domain": None,
                "definitions": [], "precise_description": desc or "",
                "definition_short": None, "formal_definition": None,
                "how_obtained": None, "conventions": [], "data_sources": [],
                "common_errors": [], "valid_range": None, "edge_range": None,
                "invalid_conditions": [], "boundary_behaviors": [], "is_not": [],
                "confusable_with": [], "inherited_confusions": [], "produced_by": [],
                "components": [], "decomposition_depth": 0, "fully_expanded_atomics": [],
                "cycles": [], "dimensional_chain": (p or {}).get("dimension"),
                "appears_in": [], "model_memberships": [], "presentation_guidance": None,
                "stressor_affinity": [], "appears_in_count": 0, "consistency_degree": 0,
                "confusable_count": 0,
                "category_assignments": physics_category("", False, False),
                "difficulty_tier": 2,
                "provenance": {"origin": "deterministic_param_dedup", "overlay_enriched": False},
            }
            var_nodes[vid] = node
        node["appears_in"].append({
            "equation_id": eq_id, "role": "input",
            "param_name": param_name, "param_key": param_key,
            "local_description": desc or "",
        })
        return vid

    def ensure_output_var(func_name: str, ret_qk: str, ret_unit: str, ret_desc: str, eq_id: str) -> str:
        vid = "var:out--" + slugify(func_name)
        if vid not in var_nodes:
            var_nodes[vid] = {
                "node_id": vid, "node_type": "var",
                "canonical_name": func_name + " (output)", "aliases": [func_name], "symbol": None,
                "variable_type": "composite", "source_type": "derived",
                "economic_type": ret_qk or "unit_unknown", "unit": ret_unit or None,
                "domain": [], "sub_domain": None, "definitions": [],
                "precise_description": ret_desc or "", "definition_short": None,
                "formal_definition": None, "how_obtained": None, "conventions": [],
                "data_sources": [], "common_errors": [], "valid_range": None,
                "edge_range": None, "invalid_conditions": [], "boundary_behaviors": [],
                "is_not": [], "confusable_with": [], "inherited_confusions": [],
                "produced_by": [func_name], "components": [], "decomposition_depth": 1,
                "fully_expanded_atomics": [], "cycles": [], "dimensional_chain": None,
                "appears_in": [], "model_memberships": [], "presentation_guidance": None,
                "stressor_affinity": [], "appears_in_count": 0, "consistency_degree": 0,
                "confusable_count": 0,
                "category_assignments": physics_category("", False, True),
                "difficulty_tier": 2,
                "provenance": {"origin": "deterministic_output_var", "overlay_enriched": False},
            }
        var_nodes[vid]["appears_in"].append({
            "equation_id": eq_id, "role": "output", "param_name": "", "param_key": "",
            "local_description": ret_desc or "",
        })
        return vid

    # ── build equations[] ─────────────────────────────────────────────────
    eqs_out = []
    src_file = ir.get("source_py", "physics_functions.py")
    for e in equations_ir:
        fn = e["func_name"]
        eq_id = eq_id_by_func[fn]
        domain = e.get("domain") or ""
        ov = enrich_funcs.get(fn, {}) if enrich_funcs else {}
        sym = sym_funcs.get(fn, {}) if sym_funcs else {}

        input_vars = []
        for p in e.get("params") or []:
            pk = p["name"].lower().lstrip("*")
            if not pk or pk == "self":
                continue
            vid = ensure_input_var(pk, p, eq_id, p["name"], p.get("desc") or p.get("definition") or "")
            input_vars.append({
                "variable_id": vid, "param_name": p["name"], "param_key": pk,
                "role": "input", "how_used": p.get("desc") or p.get("definition") or "",
            })

        out_vid = ensure_output_var(fn, e.get("return_quantity_kind"), e.get("return_unit"),
                                    e.get("return_description"), eq_id)

        # branch conditions from computation steps
        branch = [s for s in (e.get("computation_steps") or [])
                  if re.match(r"^\s*(if |elif |else|while |for |match |case )", s)]

        # implicit constraints overlay (default verification=llm_judge per C1)
        impl_constraints = []
        for ic in (ov.get("implicit_constraints") or []):
            if isinstance(ic, dict):
                ic = dict(ic)
                ic.setdefault("verification", "llm_judge")
                impl_constraints.append(ic)

        code_body = e.get("implementation_python") or ""
        code = f"def {fn}(...):\n{code_body}" if code_body else f"def {fn}(...):\n    ...\n"

        eqs_out.append({
            "node_id": eq_id, "node_type": "eq", "func_name": fn,
            "human_name": e.get("human_name") or fn, "domain": [domain] if domain else [],
            "sub_domain": e.get("sub_domain") or None, "model_memberships": [],
            "definitions": [], "description": e.get("description") or "",
            "formal_definition": e.get("function_docstring") or ov.get("function_context") or (e.get("description") or None),
            "function_context": ov.get("function_context") or "",
            "use_case": e.get("dynamical_uses") or "",
            "review_status": "deterministic",
            "formula": e.get("formula") or "", "return_description": e.get("return_description") or "",
            "input_variables": input_vars,
            "output_variable": {"variable_id": out_vid, "description": e.get("return_description") or ""},
            "feeds_in_from": feeds_in.get(fn, []), "feeds_out_to": e.get("y_as_x") or [],
            "y_as_x": e.get("y_as_x") or [], "reasoning_trace": ov.get("function_context") or "",
            "dynamical_problem_other_group_members": dict(e.get("problem_group_members") or {}),
            "grounding": _grounding_for(e, grounding_map),
            "implementations": {
                "python": {"code": code, "dependencies": ["numpy", "scipy", "sympy"],
                           "precision": "float64", "tested": False},
                "julia": None, "r": None, "rust": None, "wolfram": None,
            },
            "cross_validation": {}, "edge_cases": ov.get("edge_case_behavior") or [],
            "overlays": [], "implicit_constraints": impl_constraints, "branch_conditions": branch,
            "scenario_archetypes": [], "stressor_targets": [],
            "orbit": 0, "d_c_score": 0.0, "scc_id": None, "is_cyclic": False,
            "in_degree": len(feeds_in.get(fn, [])), "out_degree": len(e.get("y_as_x") or []),
            "algorithm_scores": {}, "category_assignments": physics_category(domain, bool(impl_constraints), False),
            "difficulty_tier": 2,
            # physics-only labeled overlays (NOT formula-verified) [C5/C7]
            "formula_kind": e.get("formula_kind") or "scalar",
            "return_unit": e.get("return_unit") or None,
            "requires_data_file": e.get("requires_data_file") or [],
            "symmetry_class": sym.get("symmetry_class"),
            "preferred_coordinate_system": sym.get("preferred_coordinate_system"),
            "solve_frame": sym.get("solve_frame"), "report_frame": sym.get("report_frame"),
            "source_file": f"py://{Path(src_file).name}#{fn}", "start_line": e.get("start_line") or 0,
            "extraction_method": "deterministic_physics_ir", "enrichment_passes": [],
            "last_validated": None,
        })

    # ── merge LLM overlay onto variables (is_not / valid_range / canonical) ─
    if enrich_funcs:
        for fn, fres in enrich_funcs.items():
            for pname, pe in (fres.get("params") or {}).items():
                pk = pname.lower().lstrip("*")
                qk = pe.get("economic_type") or "unit_unknown"
                vid = vid_for(pk, qk)
                node = var_nodes.get(vid)
                if node is None:
                    continue
                node["provenance"]["overlay_enriched"] = True
                if pe.get("precise_description") and not node["precise_description"]:
                    node["precise_description"] = pe["precise_description"]
                for cn in pe.get("canonical_names") or []:
                    if cn not in node["aliases"]:
                        node["aliases"].append(cn)
                if pe.get("source_type"):
                    node["source_type"] = pe["source_type"]
                if pe.get("valid_range") and node["valid_range"] is None:
                    vr = pe["valid_range"]
                    node["valid_range"] = {"min": vr.get("min"), "max": vr.get("max"),
                                           "range_note": vr.get("note") or ""}
                if pe.get("is_not"):
                    for item in pe["is_not"]:
                        if isinstance(item, str):
                            node["is_not"].append({"confused_with": item, "distinction": item,
                                                   "consequence_if_confused": "", "related_variable": ""})
                        elif isinstance(item, dict):
                            node["is_not"].append(item)

    # finalize variable counts
    for v in var_nodes.values():
        v["appears_in_count"] = len(v["appears_in"])
        v["confusable_count"] = len(v["confusable_with"])

    vars_out = list(var_nodes.values())
    atomic = sum(1 for v in vars_out if v["variable_type"] == "atomic")
    tiers: dict[str, int] = {}
    for e in eqs_out:
        tiers[str(e["difficulty_tier"])] = tiers.get(str(e["difficulty_tier"]), 0) + 1

    out = {
        "meta": {"schema": "dkg_v1", "source": Path(args.ir).name, "limit": args.limit or None,
                 "domain": "physics", "deterministic_only": not bool(enrich_funcs)},
        "stats": {
            "variable_count": len(vars_out), "equation_count": len(eqs_out),
            "atomic_variables": atomic, "composite_variables": len(vars_out) - atomic,
            "max_decomposition_depth": 1,
            "variables_with_confusable": sum(1 for v in vars_out if v["confusable_with"]),
            "variables_with_enrichment": sum(1 for v in vars_out if v["provenance"].get("overlay_enriched")),
            "equation_difficulty_distribution": tiers,
            "units_filled": sum(1 for v in vars_out if v.get("unit")),
        },
        "variables": vars_out, "equations": eqs_out,
    }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out_path}")
    print(f"  variables={len(vars_out)} (units_filled={out['stats']['units_filled']}) equations={len(eqs_out)}")
    print(f"  overlay_enriched={out['stats']['variables_with_enrichment']} deterministic_only={out['meta']['deterministic_only']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
