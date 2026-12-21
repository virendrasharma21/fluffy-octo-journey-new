"""Decompose and enrich existing graph nodes into DKG-spec compliant Variable
and Equation representations.

Reads: data/graph/tracer_kb_graph_full.json
Writes: data/graph/dkg_enriched.json

Pipeline:
  1. Build equation registry from existing 803 equations.
  2. Disambiguate parameters: aggregate enrichment_checkpoint.params across
     all equations into canonical Variable nodes using candidate_id as key.
  3. Classify variable types (ATOMIC vs COMPOSITE) from FEEDS_INTO edges.
  4. Decompose composite variables: trace full dependency trees, compute
     decomposition_depth, fully_expanded_atomics, components, detect cycles.
  5. Emit per-equation DKG Equation objects with all structured constraint fields.
  6. Compute cross-variable confusion surface from SHARED_INPUT edges.
  7. Write DKG-format JSON with ``variables`` and ``equations`` arrays.

Usage:
    python scripts/decompose_and_enrich.py
    python scripts/decompose_and_enrich.py --limit 50  # subset for testing
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = REPO_ROOT / "data" / "graph" / "tracer_kb_graph_full.json"
OUTPUT_PATH = REPO_ROOT / "data" / "graph" / "dkg_enriched.json"

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _slug(s: str) -> str:
    """Convert any string to a lowercase hyphen-separated slug."""
    return _SLUG_RE.sub("-", s.lower().strip()).strip("-")


def _eq_func_name(eq_id: str) -> str:
    """Extract func_name from an equation id like 'path#func_name'."""
    return eq_id.rsplit("#", 1)[-1]


def _citation(source: str, retrieval_status: str = "ungrounded") -> dict:
    return {"source": source, "location": None, "retrieval_status": retrieval_status}


def _grounded_def(text: str, source: str) -> dict:
    return {"text": text, "citation": _citation(source, "ungrounded")}


def _numeric_range(d: dict | None) -> dict | None:
    if d is None:
        return None
    return {
        "min": d.get("min"),
        "max": d.get("max"),
        "range_note": d.get("note", ""),
    }


def _category_assignments(eq_domain: str) -> list[dict]:
    """Heuristic: assign rubric categories based on domain and constraint count."""
    return [
        {
            "category": "content_quality_domain_knowledge",
            "rationale": f"Tests correct application of financial formulas in {eq_domain}",
            "rank": 1,
        }
    ]


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------


def load_graph(path: Path) -> dict:
    print(f"Loading {path} ...", flush=True)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Step 1: Build equation registry
# ---------------------------------------------------------------------------


def build_equation_registry(equations: list[dict]) -> dict[str, dict]:
    """Index equations by func_name for fast lookup."""
    registry: dict[str, dict] = {}
    for eq in equations:
        fn = eq.get("func_name") or _eq_func_name(eq.get("id", ""))
        registry[fn] = eq
    return registry


# ---------------------------------------------------------------------------
# Step 2: Aggregate variable enrichment from enrichment_checkpoint.params
# ---------------------------------------------------------------------------


def aggregate_variable_enrichment(
    equations: list[dict],
    variable_candidates: list[dict],
) -> dict[str, dict]:
    """Merge per-param enrichment across all equations into per-variable records.

    Key: ``candidate_id`` (e.g. ``var:weighted-average-cost-of-capital-wacc``)
    Value: merged enrichment dict with all fields from the spec.
    """
    # Build alias → candidate_id lookup from variable_candidates
    alias_to_cid: dict[str, str] = {}
    cid_to_candidate: dict[str, dict] = {}
    for vc in variable_candidates:
        cid = vc["candidate_id"]
        cid_to_candidate[cid] = vc
        # aliases list contains param_keys
        for alias in vc.get("aliases", []):
            alias_to_cid[alias] = cid
        # canonical_name slug might also match
        alias_to_cid[_slug(vc["canonical_name"])] = cid

    # enrichment_data: cid → merged enrichment dict
    enrichment_data: dict[str, dict] = {}

    for eq in equations:
        ec = eq.get("enrichment_checkpoint") or {}
        params_enrich = ec.get("params") or {}
        for param_key, param_data in params_enrich.items():
            cid = alias_to_cid.get(param_key)
            if cid is None:
                # Fall back: try slug of canonical_names
                for cn in param_data.get("canonical_names", []):
                    cid = alias_to_cid.get(_slug(cn))
                    if cid:
                        break
            if cid is None:
                # Create a synthetic cid for unrecognized params
                cid = f"var:{_slug(param_key)}"
                alias_to_cid[param_key] = cid

            if cid not in enrichment_data:
                enrichment_data[cid] = {
                    "canonical_names": [],
                    "precise_description": None,
                    "source_type": None,
                    "economic_type": None,
                    "is_not": [],
                    "valid_range": None,
                    "edge_range": None,
                    "invalid_conditions": [],
                }

            ed = enrichment_data[cid]

            # Merge canonical_names (deduplicate)
            for cn in param_data.get("canonical_names", []):
                if cn not in ed["canonical_names"]:
                    ed["canonical_names"].append(cn)

            # First non-null precise_description wins
            if ed["precise_description"] is None and param_data.get("precise_description"):
                ed["precise_description"] = param_data["precise_description"]

            # source_type / economic_type: take first consistent value
            if ed["source_type"] is None and param_data.get("source_type"):
                ed["source_type"] = param_data["source_type"]
            if ed["economic_type"] is None and param_data.get("economic_type"):
                ed["economic_type"] = param_data["economic_type"]

            # Merge is_not (deduplicated by text representation)
            existing_is_not: set[str] = {
                e if isinstance(e, str) else (e.get("confused_with") or str(e))
                for e in ed["is_not"]
            }
            for entry in param_data.get("is_not", []):
                key = entry if isinstance(entry, str) else (
                    entry.get("confused_with") or str(entry) if isinstance(entry, dict) else str(entry)
                )
                if key not in existing_is_not:
                    ed["is_not"].append(entry)
                    existing_is_not.add(key)

            # valid_range / edge_range: first available
            if ed["valid_range"] is None and param_data.get("valid_range"):
                ed["valid_range"] = param_data["valid_range"]
            if ed["edge_range"] is None and param_data.get("edge_range"):
                ed["edge_range"] = param_data["edge_range"]

            # invalid_conditions (deduplicate)
            existing_ic = set(ed["invalid_conditions"])
            for ic in param_data.get("invalid_conditions", []):
                if ic not in existing_ic:
                    ed["invalid_conditions"].append(ic)
                    existing_ic.add(ic)

    return enrichment_data, alias_to_cid, cid_to_candidate


# ---------------------------------------------------------------------------
# Step 3: Classify variable types using FEEDS_INTO edges
# ---------------------------------------------------------------------------


def classify_variable_types(
    equations: list[dict],
    feeds_into: list[dict],
    variable_candidates: list[dict],
    alias_to_cid: dict[str, str],
) -> tuple[set[str], dict[str, str]]:
    """Return (composite_cids, func_name_to_output_cid).

    A variable is COMPOSITE if its candidate_id appears as the func_name slug
    (i.e., some equation produces it). A variable is ATOMIC otherwise.

    ``func_name_to_output_cid`` maps each equation's func_name to the
    candidate_id of its output variable.
    """
    # All func_names that appear as FROM in FEEDS_INTO → they have outputs
    from_funcs: set[str] = {_eq_func_name(e["from"]) for e in feeds_into}
    # All func_names in equations (even leaf equations produce one output var)
    eq_func_names: set[str] = {
        eq.get("func_name") or _eq_func_name(eq.get("id", ""))
        for eq in equations
    }

    func_name_to_output_cid: dict[str, str] = {}
    composite_cids: set[str] = set()

    for vc in variable_candidates:
        cid = vc["candidate_id"]
        aliases = set(vc.get("aliases", []))

        # Check if any alias matches an equation func_name
        matched_func = None
        for alias in aliases:
            if alias in eq_func_names:
                matched_func = alias
                break
        # Also check slug of canonical_name against eq func_names
        if matched_func is None:
            slug = _slug(vc["canonical_name"])
            if slug in eq_func_names or slug.replace("-", "_") in eq_func_names:
                matched_func = slug.replace("-", "_") if slug.replace("-", "_") in eq_func_names else slug

        if matched_func:
            composite_cids.add(cid)
            func_name_to_output_cid[matched_func] = cid

    # For equations whose output variable wasn't found via alias matching,
    # create a synthetic variable candidate
    for fn in eq_func_names:
        if fn not in func_name_to_output_cid:
            synthetic_cid = f"var:{_slug(fn)}"
            func_name_to_output_cid[fn] = synthetic_cid
            composite_cids.add(synthetic_cid)

    return composite_cids, func_name_to_output_cid


# ---------------------------------------------------------------------------
# Step 4: Decompose composite variables
# ---------------------------------------------------------------------------


def decompose_variables(
    equations: list[dict],
    func_name_to_output_cid: dict[str, str],
    alias_to_cid: dict[str, str],
    composite_cids: set[str],
    feeds_into: list[dict],
) -> dict[str, dict]:
    """Compute decomposition tree for every composite variable.

    Returns: cid → {components, decomposition_depth, fully_expanded_atomics, cycles}
    """
    # Build equation → input variable cid list
    eq_to_input_cids: dict[str, list[str]] = {}
    for eq in equations:
        fn = eq.get("func_name") or _eq_func_name(eq.get("id", ""))
        input_cids: list[str] = []
        for param in eq.get("params") or []:
            pk = param.get("name") or param.get("param_name") or param.get("param_key", "")
            cid = alias_to_cid.get(pk) or f"var:{_slug(pk)}"
            if cid not in input_cids:
                input_cids.append(cid)
        eq_to_input_cids[fn] = input_cids

    # For each composite variable (output of some equation), compute decomposition
    decomp: dict[str, dict] = {}

    def _expand(
        cid: str,
        path: list[str],
        max_depth: int = 10,
    ) -> tuple[list[str], list[str], list[str], int]:
        """Returns (direct_components, all_atomics, cycles, max_depth_reached)."""
        if cid in path:
            # Cycle detected
            return [], [], [cid], 0

        if len(path) >= max_depth:
            return [], [cid], [], 0

        # Find which equation produces this cid
        producing_fn = None
        for fn, out_cid in func_name_to_output_cid.items():
            if out_cid == cid:
                producing_fn = fn
                break

        if producing_fn is None or cid not in composite_cids:
            # Atomic
            return [], [cid], [], 0

        direct_inputs = eq_to_input_cids.get(producing_fn, [])
        all_atomics: list[str] = []
        all_cycles: list[str] = []
        max_depth_reached = 0

        for inp_cid in direct_inputs:
            _, sub_atomics, sub_cycles, sub_depth = _expand(
                inp_cid, path + [cid], max_depth
            )
            all_atomics.extend(a for a in sub_atomics if a not in all_atomics)
            all_cycles.extend(c for c in sub_cycles if c not in all_cycles)
            max_depth_reached = max(max_depth_reached, sub_depth + 1)

        return direct_inputs, all_atomics, all_cycles, max_depth_reached

    for fn, out_cid in func_name_to_output_cid.items():
        direct_inputs = eq_to_input_cids.get(fn, [])
        _, atomics, cycles, depth = _expand(out_cid, [])
        decomp[out_cid] = {
            "components": direct_inputs,
            "decomposition_depth": depth,
            "fully_expanded_atomics": atomics,
            "cycles": cycles,
        }

    return decomp


# ---------------------------------------------------------------------------
# Step 5: Build DKG Variable nodes
# ---------------------------------------------------------------------------


def build_variable_nodes(
    variable_candidates: list[dict],
    enrichment_data: dict[str, dict],
    cid_to_candidate: dict[str, dict],
    composite_cids: set[str],
    func_name_to_output_cid: dict[str, str],
    decomp: dict[str, dict],
    equations: list[dict],
    alias_to_cid: dict[str, str],
    algorithm_scores: dict[str, dict],
) -> list[dict]:
    """Emit one DKG Variable node per candidate_id."""

    # Build appears_in index: cid → list of {equation_id, role, param_name, param_key, threshold}
    appears_in: dict[str, list[dict]] = defaultdict(list)
    # cid → set of model mentions
    model_mentions: dict[str, set[str]] = defaultdict(set)

    for eq in equations:
        fn = eq.get("func_name") or _eq_func_name(eq.get("id", ""))
        eq_node_id = f"eq:{_slug(fn)}"
        out_cid = func_name_to_output_cid.get(fn)
        ec = eq.get("enrichment_checkpoint") or {}
        domain = eq.get("domain", "")

        # Output variable appearance
        if out_cid:
            appears_in[out_cid].append({
                "equation_id": eq_node_id,
                "role": "output",
                "param_name": fn,
                "param_key": fn,
                "local_description": eq.get("return_description"),
                "threshold": None,
            })

        # Input variable appearances (with thresholds from constraint_graph)
        cg = eq.get("constraint_graph") or {}
        satellites = cg.get("satellites") or []
        threshold_map: dict[str, dict] = {}
        for sat in satellites:
            if sat.get("node_type") == "THRESHOLD":
                pk = sat.get("param_name", "")
                threshold_map[pk] = {
                    "min": sat.get("min_value"),
                    "max": sat.get("max_value"),
                    "range_note": sat.get("range_note", ""),
                }

        params_enrich = ec.get("params") or {}
        for param in eq.get("params") or []:
            pk = (param.get("name") or param.get("param_name")
                  or param.get("param_key") or "")
            if not pk:
                continue
            cid = alias_to_cid.get(pk) or f"var:{_slug(pk)}"

            param_data = params_enrich.get(pk) or {}
            valid_range_raw = param_data.get("valid_range") or threshold_map.get(pk)
            threshold = _numeric_range(valid_range_raw)

            appears_in[cid].append({
                "equation_id": eq_node_id,
                "role": "input",
                "param_name": pk,
                "param_key": pk,
                "local_description": (
                    param_data.get("precise_description")
                    or param.get("desc")
                    or param.get("definition")
                ),
                "threshold": threshold,
            })
            if domain:
                model_mentions[cid].add(domain)

    # Compute appears_in_count (unique equations)
    def _eq_count(cid: str) -> int:
        return len({e["equation_id"] for e in appears_in.get(cid, [])})

    # Build final variable nodes
    nodes: list[dict] = []
    seen_cids: set[str] = set()

    for vc in variable_candidates:
        cid = vc["candidate_id"]
        if cid in seen_cids:
            continue
        seen_cids.add(cid)

        ed = enrichment_data.get(cid) or {}
        d = decomp.get(cid) or {}
        is_composite = cid in composite_cids

        # Canonical name from enrichment or candidate
        canonical_name = vc.get("canonical_name") or ""
        aliases = list(vc.get("aliases") or [])
        for cn in (ed.get("canonical_names") or []):
            if cn not in aliases and cn != canonical_name:
                aliases.append(cn)

        # Variable type
        if is_composite:
            variable_type = "composite"
        else:
            variable_type = "atomic"

        # Source / economic type
        source_type = ed.get("source_type") or vc.get("source_type") or "assumed"
        economic_type = ed.get("economic_type") or vc.get("economic_type") or "other"

        # Definitions from precise_description
        definitions = []
        if ed.get("precise_description"):
            definitions.append(
                _grounded_def(
                    ed["precise_description"],
                    "LLM-generated enrichment (review_status: LLM_GENERATED)",
                )
            )

        # Confusion surface
        is_not_raw = ed.get("is_not") or []
        is_not_entries = []
        for entry in is_not_raw:
            if isinstance(entry, str):
                is_not_entries.append({
                    "confused_with": entry,
                    "distinction": entry,
                    "consequence_if_confused": "Incorrect variable substitution",
                    "related_variable": None,
                })
            elif isinstance(entry, dict):
                is_not_entries.append({
                    "confused_with": entry.get("confused_with", str(entry)),
                    "distinction": entry.get("distinction", str(entry)),
                    "consequence_if_confused": entry.get(
                        "consequence_if_confused", "Incorrect variable substitution"
                    ),
                    "related_variable": entry.get("related_variable"),
                })

        # Ranges
        valid_range = _numeric_range(ed.get("valid_range"))
        edge_range = _numeric_range(ed.get("edge_range"))

        # ProducedBy (for composite variables)
        produced_by = []
        if is_composite:
            fn_for_cid = next(
                (fn for fn, oc in func_name_to_output_cid.items() if oc == cid),
                None,
            )
            if fn_for_cid:
                produced_by.append({
                    "equation_id": f"eq:{_slug(fn_for_cid)}",
                    "method": "computed",
                    "note": None,
                })

        # Category assignments (heuristic based on economic_type)
        categories = []
        if economic_type in ("rate", "volatility", "ratio"):
            categories.append({
                "category": "content_quality_domain_knowledge",
                "rationale": "Tests correct computation of financial rate/ratio/volatility",
                "rank": 1,
            })
        elif economic_type in ("price", "currency"):
            categories.append({
                "category": "action_execution",
                "rationale": "Tests correct numeric output of price computation",
                "rank": 1,
            })
        else:
            categories.append({
                "category": "content_quality_domain_knowledge",
                "rationale": "Tests domain knowledge of financial variable",
                "rank": 1,
            })

        node: dict = {
            "node_id": cid,
            "node_type": "var",
            # Identity
            "canonical_name": canonical_name,
            "aliases": aliases,
            "symbol": None,
            # Classification
            "variable_type": variable_type,
            "source_type": source_type,
            "economic_type": economic_type,
            "unit": None,
            "domain": list(model_mentions.get(cid, set())),
            "sub_domain": None,
            # Enrichment
            "definitions": definitions,
            "precise_description": ed.get("precise_description"),
            "definition_short": canonical_name,
            "formal_definition": None,
            "how_obtained": source_type,
            "conventions": [],
            "data_sources": [],
            "common_errors": [],
            # Ranges
            "valid_range": valid_range,
            "edge_range": edge_range,
            "invalid_conditions": list(ed.get("invalid_conditions") or []),
            "boundary_behaviors": [],
            # Confusion surface
            "is_not": is_not_entries,
            "confusable_with": [],
            "inherited_confusions": [],
            # Decomposition
            "produced_by": produced_by,
            "components": d.get("components") or [],
            "decomposition_depth": d.get("decomposition_depth") or 0,
            "fully_expanded_atomics": d.get("fully_expanded_atomics") or [],
            "cycles": d.get("cycles") or [],
            "dimensional_chain": None,
            # Appearances
            "appears_in": appears_in.get(cid) or [],
            "model_memberships": [],
            # Generation context
            "presentation_guidance": None,
            "stressor_affinity": [],
            # Analytics
            "appears_in_count": _eq_count(cid),
            "consistency_degree": None,
            "confusable_count": len(is_not_entries),
            "category_assignments": categories,
            "difficulty_tier": _difficulty_tier_from_depth(d.get("decomposition_depth") or 0),
            # Source
            "provenance": "tracer_kb_graph_full.json / variable_candidates",
        }
        nodes.append(node)

    return nodes


def _difficulty_tier_from_depth(depth: int) -> int:
    """Heuristic: map decomposition depth to difficulty tier 1–5."""
    if depth == 0:
        return 1
    elif depth <= 1:
        return 2
    elif depth <= 2:
        return 3
    elif depth <= 4:
        return 4
    return 5


# ---------------------------------------------------------------------------
# Step 6: Build DKG Equation nodes
# ---------------------------------------------------------------------------


def build_equation_nodes(
    equations: list[dict],
    func_name_to_output_cid: dict[str, str],
    alias_to_cid: dict[str, str],
    algorithm_scores: dict[str, dict],
    feeds_into: list[dict],
) -> list[dict]:
    """Emit one DKG Equation node per equation."""

    # Build feeds_in_from and feeds_out_to maps (func_name level)
    feeds_out_to_map: dict[str, list[str]] = defaultdict(list)
    feeds_in_from_map: dict[str, list[str]] = defaultdict(list)
    for edge in feeds_into:
        fn_from = _eq_func_name(edge["from"])
        fn_to = _eq_func_name(edge["to"])
        feeds_out_to_map[fn_from].append(f"eq:{_slug(fn_to)}")
        feeds_in_from_map[fn_to].append(f"eq:{_slug(fn_from)}")

    nodes: list[dict] = []
    for eq in equations:
        fn = eq.get("func_name") or _eq_func_name(eq.get("id", ""))
        eq_id = f"eq:{_slug(fn)}"
        domain = eq.get("domain") or ""
        sub_domain = eq.get("sub_domain") or ""
        ec = eq.get("enrichment_checkpoint") or {}
        enr = eq.get("enrichment") or {}
        cg = eq.get("constraint_graph") or {}
        analysis = eq.get("analysis") or {}
        satellites = cg.get("satellites") or []

        # output variable
        out_cid = func_name_to_output_cid.get(fn) or f"var:{_slug(fn)}"
        output_var = {
            "variable_id": out_cid,
            "description": eq.get("return_description"),
        }

        # input variables
        input_vars = []
        params_enrich = ec.get("params") or {}
        for param in eq.get("params") or []:
            pk = (param.get("name") or param.get("param_name")
                  or param.get("param_key") or "")
            if not pk:
                continue
            cid = alias_to_cid.get(pk) or f"var:{_slug(pk)}"
            pd = params_enrich.get(pk) or {}
            input_vars.append({
                "variable_id": cid,
                "param_name": pk,
                "param_key": pk,
                "role": "input",
                "how_used": pd.get("precise_description") or param.get("desc") or "",
            })

        # Definitions
        definitions = []
        if enr.get("formal_definition"):
            definitions.append(
                _grounded_def(enr["formal_definition"], "LLM-generated (review_status: LLM_GENERATED)")
            )

        # Implementations
        impl_python_code = eq.get("implementation_python") or ""
        if impl_python_code and not impl_python_code.strip().startswith("def "):
            impl_python_code = f"def {fn}(...):\n{impl_python_code}"
        implementations = {
            "python": {
                "code": impl_python_code or f"# implementation pending for {fn}",
                "dependencies": [],
                "precision": "float64",
                "tested": False,
            },
            "julia": None,
            "r": None,
            "rust": None,
            "wolfram": None,
        }
        # Attach julia reference if present
        julia_ref = eq.get("julia_reference")
        if julia_ref:
            implementations["julia"] = {
                "code": julia_ref,
                "dependencies": [],
                "precision": "Float64",
                "tested": False,
            }

        # Cross-validation placeholder
        cross_validation = {
            "test_vectors": [],
            "all_implementations_agree": None,
            "max_discrepancy": None,
            "symbolic_verified": False,
        }

        # Edge cases from constraint_graph satellites
        edge_cases = []
        for i, sat in enumerate(satellites):
            if sat.get("node_type") != "EDGE_CASE":
                continue
            edge_cases.append({
                "case_id": sat.get("id") or f"ec:{fn}#{i}",
                "condition_natural": sat.get("description") or "",
                "condition_evaluable": "",  # not available in current data
                "behavior": sat.get("description") or "",
                "triggered_by": [],
                "verification": sat.get("verification") or "formula",
                "visibility": sat.get("visibility") or "implicit",
                "d_c_weight": sat.get("d_c_weight") or 0.4,
            })

        # Overlays from constraint_graph satellites
        overlays = []
        for i, sat in enumerate(satellites):
            if sat.get("node_type") != "OVERLAY":
                continue
            overlays.append({
                "overlay_id": sat.get("id") or f"ov:{fn}#{i}",
                "constraint_text": sat.get("constraint_text") or "",
                "constraint_type": sat.get("constraint_type") or "convention",
                "binding": sat.get("binding") or "soft",
                "visibility": sat.get("visibility") or "stated",
                "verification": sat.get("verification") or "llm_judge",
                "judge_rubric": (
                    f"Did the agent correctly apply: {sat.get('constraint_text', '')[:200]}?"
                ),
                "d_c_weight": sat.get("d_c_weight") or 0.2,
            })

        # Implicit constraints
        implicit_constraints = []
        for i, ic in enumerate(analysis.get("implicit_constraints") or []):
            implicit_constraints.append({
                "constraint_id": f"ic:{fn}#{i}",
                "type": ic.get("type") or "mathematical",
                "constraint": ic.get("constraint") or "",
                "binding": ic.get("binding") or "hard",
                "variables_bound": list(ic.get("variables_bound") or []),
                "verification": "formula",
                "condition_evaluable": None,
                "never_stated": True,
                "activation_condition": None,
            })

        # Algorithm scores
        def _score(metric: str) -> float | None:
            m = algorithm_scores.get(metric)
            if m is None:
                return None
            return m.get(fn)

        algo_scores = {
            "pagerank": _score("pagerank"),
            "katz": _score("katz"),
            "betweenness_undirected": _score("betweenness_undirected"),
            "eigenvector": _score("eigenvector"),
            "harmonic": _score("harmonic"),
            "k_core": None,
            "burt_brokerage": None,
            "in_degree": analysis.get("in_degree"),
            "out_degree": analysis.get("out_degree"),
        }

        # Category assignments (heuristic)
        cat_assignments = _category_assignments(domain)
        if implicit_constraints:
            cat_assignments.append({
                "category": "contextual_reasoning_reflexivity",
                "rationale": "Has never-stated constraints requiring implicit domain knowledge",
                "rank": 2,
            })

        d_c_score = analysis.get("d_c_score")
        diff_tier = _difficulty_tier_from_dc(d_c_score)

        node: dict = {
            "node_id": eq_id,
            "node_type": "eq",
            # Identity
            "func_name": fn,
            "human_name": eq.get("human_name") or fn,
            # Classification
            "domain": [domain] if domain else [],
            "sub_domain": sub_domain or None,
            "model_memberships": [],
            # Enrichment
            "definitions": definitions,
            "description": eq.get("description"),
            "formal_definition": enr.get("formal_definition"),
            "function_context": ec.get("function_context"),
            "use_case": enr.get("use_case"),
            "common_errors": _parse_numbered_list(enr.get("common_errors") or ""),
            "exception_cases": _parse_numbered_list(enr.get("exception_cases") or ""),
            "review_status": enr.get("review_status"),
            # Formula
            "formula": eq.get("formula"),
            "return_description": eq.get("return_description"),
            # Variable roles
            "input_variables": input_vars,
            "output_variable": output_var,
            "feeds_in_from": feeds_in_from_map.get(fn) or [],
            "feeds_out_to": feeds_out_to_map.get(fn) or [],
            "y_as_x": (
                [eq["y_as_x"]] if eq.get("y_as_x") else []
            ),
            # Reasoning trace (placeholder — populated by separate pass)
            "reasoning_trace": [],
            # Implementations
            "implementations": implementations,
            "cross_validation": cross_validation,
            # Constraints
            "edge_cases": edge_cases,
            "overlays": overlays,
            "implicit_constraints": implicit_constraints,
            "branch_conditions": [],
            # Generation context
            "scenario_archetypes": [],
            "stressor_targets": [],
            # Analytics
            "orbit": analysis.get("orbit"),
            "d_c_score": d_c_score,
            "scc_id": analysis.get("scc_id"),
            "is_cyclic": analysis.get("is_cyclic") or False,
            "in_degree": analysis.get("in_degree"),
            "out_degree": analysis.get("out_degree"),
            "algorithm_scores": algo_scores,
            "category_assignments": cat_assignments,
            "difficulty_tier": diff_tier,
            # Source lineage
            "source_file": eq.get("id"),
            "start_line": eq.get("start_line"),
            "extraction_method": "python_corpus_extraction",
            "enrichment_passes": (
                [enr["review_status"]] if enr.get("review_status") else []
            ),
            "last_validated": None,
        }
        nodes.append(node)

    return nodes


def _difficulty_tier_from_dc(d_c_score: float | None) -> int:
    """Map d_c_score ∈ [0,1] to difficulty tier 1–5."""
    if d_c_score is None:
        return 1
    if d_c_score < 0.05:
        return 1
    elif d_c_score < 0.12:
        return 2
    elif d_c_score < 0.20:
        return 3
    elif d_c_score < 0.35:
        return 4
    return 5


def _parse_numbered_list(text: str) -> list[str]:
    """Parse a numbered string like '1. foo\n2. bar' into ['foo', 'bar']."""
    if not text:
        return []
    lines = text.strip().split("\n")
    result = []
    for line in lines:
        line = re.sub(r"^\d+\.\s*", "", line).strip()
        if line:
            result.append(line)
    return result


# ---------------------------------------------------------------------------
# Step 7: Confusable_with surface from SHARED_INPUT edges
# ---------------------------------------------------------------------------


def enrich_confusion_surface(
    variables: list[dict],
    shared_input: list[dict],
    func_name_to_output_cid: dict[str, str],
) -> None:
    """Add CONFUSABLE_WITH edges derived from SHARED_INPUT pairs.

    Variables that are shared inputs to two equations that also appear
    as output of different equations at the same orbit are CONFUSABLE_WITH
    each other.
    """
    cid_to_var: dict[str, dict] = {v["node_id"]: v for v in variables}

    # shared_input: [{from, to}] where both from and to are equation ids
    # The equations share at least one input parameter
    # We mark the shared input variables as confusable with each other
    # when they have different canonical names but same param_key
    for edge in shared_input:
        fn_a = _eq_func_name(edge["from"])
        fn_b = _eq_func_name(edge["to"])
        oc_a = func_name_to_output_cid.get(fn_a)
        oc_b = func_name_to_output_cid.get(fn_b)
        if oc_a and oc_b and oc_a != oc_b:
            var_a = cid_to_var.get(oc_a)
            var_b = cid_to_var.get(oc_b)
            if var_a and var_b:
                # Add confusable_with in both directions if not already present
                existing_b = {e.get("variable_id") for e in var_a.get("confusable_with", [])}
                if oc_b not in existing_b:
                    var_a.setdefault("confusable_with", []).append({
                        "variable_id": oc_b,
                        "shared_names": [],
                        "distinction": (
                            f"{var_a['canonical_name']} and {var_b['canonical_name']} "
                            f"appear as outputs of equations that share inputs"
                        ),
                        "cross_domain": var_a.get("domain") != var_b.get("domain"),
                        "domains": list(
                            set(var_a.get("domain") or []) | set(var_b.get("domain") or [])
                        ),
                    })

                existing_a = {e.get("variable_id") for e in var_b.get("confusable_with", [])}
                if oc_a not in existing_a:
                    var_b.setdefault("confusable_with", []).append({
                        "variable_id": oc_a,
                        "shared_names": [],
                        "distinction": (
                            f"{var_b['canonical_name']} and {var_a['canonical_name']} "
                            f"appear as outputs of equations that share inputs"
                        ),
                        "cross_domain": var_a.get("domain") != var_b.get("domain"),
                        "domains": list(
                            set(var_a.get("domain") or []) | set(var_b.get("domain") or [])
                        ),
                    })


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------


def build_summary_stats(variables: list[dict], equations: list[dict]) -> dict:
    atomic = sum(1 for v in variables if v["variable_type"] == "atomic")
    composite = sum(1 for v in variables if v["variable_type"] == "composite")
    max_depth = max((v["decomposition_depth"] for v in variables), default=0)
    confusable = sum(1 for v in variables if v.get("confusable_with"))
    with_enrichment = sum(1 for v in variables if v.get("precise_description"))

    tier_dist: dict[int, int] = {}
    for eq in equations:
        t = eq.get("difficulty_tier") or 0
        tier_dist[t] = tier_dist.get(t, 0) + 1

    return {
        "variable_count": len(variables),
        "equation_count": len(equations),
        "atomic_variables": atomic,
        "composite_variables": composite,
        "max_decomposition_depth": max_depth,
        "variables_with_confusable": confusable,
        "variables_with_enrichment": with_enrichment,
        "equation_difficulty_distribution": tier_dist,
    }


def run(limit: int | None = None) -> None:
    g = load_graph(INPUT_PATH)

    equations_raw = g["equations"]
    if limit:
        equations_raw = equations_raw[:limit]
        print(f"[LIMIT] Processing first {limit} equations", flush=True)

    variable_candidates = g["analysis"].get("variable_candidates") or []
    feeds_into = g["ir_edges"].get("FEEDS_INTO") or []
    shared_input = g["ir_edges"].get("SHARED_INPUT") or []
    algorithm_scores = g["analysis"].get("algorithm_scores") or {}

    print(
        f"  Equations: {len(equations_raw)}, Variable candidates: {len(variable_candidates)}, "
        f"FEEDS_INTO edges: {len(feeds_into)}, SHARED_INPUT edges: {len(shared_input)}",
        flush=True,
    )

    # ── Step 1: equation registry ──
    print("Step 1: Building equation registry ...", flush=True)
    eq_registry = build_equation_registry(equations_raw)

    # ── Step 2: aggregate enrichment ──
    print("Step 2: Aggregating variable enrichment ...", flush=True)
    enrichment_data, alias_to_cid, cid_to_candidate = aggregate_variable_enrichment(
        equations_raw, variable_candidates
    )
    print(f"  Enriched {len(enrichment_data)} variable candidates", flush=True)

    # ── Step 3: classify variable types ──
    print("Step 3: Classifying variable types ...", flush=True)
    composite_cids, func_name_to_output_cid = classify_variable_types(
        equations_raw, feeds_into, variable_candidates, alias_to_cid
    )
    print(
        f"  Composite: {len(composite_cids)}, "
        f"Equation→output mappings: {len(func_name_to_output_cid)}",
        flush=True,
    )

    # ── Step 4: decompose ──
    print("Step 4: Computing decomposition trees ...", flush=True)
    decomp = decompose_variables(
        equations_raw, func_name_to_output_cid, alias_to_cid, composite_cids, feeds_into
    )
    depths = [d["decomposition_depth"] for d in decomp.values() if d["decomposition_depth"] > 0]
    if depths:
        print(
            f"  Decomposed {len(decomp)} composites, max depth: {max(depths)}, "
            f"avg depth: {sum(depths)/len(depths):.2f}",
            flush=True,
        )

    # ── Step 5: build variable nodes ──
    print("Step 5: Building DKG Variable nodes ...", flush=True)
    variable_nodes = build_variable_nodes(
        variable_candidates,
        enrichment_data,
        cid_to_candidate,
        composite_cids,
        func_name_to_output_cid,
        decomp,
        equations_raw,
        alias_to_cid,
        algorithm_scores,
    )
    print(f"  Built {len(variable_nodes)} variable nodes", flush=True)

    # ── Step 6: build equation nodes ──
    print("Step 6: Building DKG Equation nodes ...", flush=True)
    equation_nodes = build_equation_nodes(
        equations_raw,
        func_name_to_output_cid,
        alias_to_cid,
        algorithm_scores,
        feeds_into,
    )
    print(f"  Built {len(equation_nodes)} equation nodes", flush=True)

    # ── Step 7: confusable_with surface ──
    print("Step 7: Enriching confusion surface ...", flush=True)
    enrich_confusion_surface(variable_nodes, shared_input, func_name_to_output_cid)
    confusable_count = sum(1 for v in variable_nodes if v.get("confusable_with"))
    print(f"  {confusable_count} variables have confusable_with entries", flush=True)

    # ── Write output ──
    stats = build_summary_stats(variable_nodes, equation_nodes)

    output = {
        "meta": {
            "schema": "dkg_v1",
            "source": str(INPUT_PATH.name),
            "limit": limit,
        },
        "stats": stats,
        "variables": variable_nodes,
        "equations": equation_nodes,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"Writing to {OUTPUT_PATH} ...", flush=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print("\n=== Summary ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print(f"\nOutput written to: {OUTPUT_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Decompose and enrich graph nodes into DKG format")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of equations (for testing)")
    args = parser.parse_args()
    run(limit=args.limit)
