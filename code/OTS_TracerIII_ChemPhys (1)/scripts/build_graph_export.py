"""
Build a single, perfectly-organized JSON export of the full TRACER KB graph.

Sources
-------
  IR              data/graph/finance_graph_ir.json
  Analyzed        data/graph/finance_graph_analyzed.json
  Constraint CG   graph-viewer/public/constraint_graph_ir.json

Output
------
  data/graph/tracer_kb_graph_full.json

Structure
---------
  meta            → provenance, schema versions, counts
  equations       → every equation node, enriched with per-function analysis,
                    parameter bindings, CG procedure-step node, and all CG
                    satellite nodes (edge-cases, thresholds, overlays, …)
  parameter_nodes → all VariableBindingIR records, cross-referenced to equation
  ir_edges        → all IR edges grouped by edge_type
  constraint_nodes→ all non-PROCEDURE_STEP CG nodes, grouped by node_type
  cg_edges        → all CG edges grouped by edge_type
  analysis        → graph-topology summary, ranked lists, algorithm scores,
                    variable candidates
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────

ROOT = Path(__file__).parent.parent
IR_PATH           = ROOT / "data" / "graph" / "finance_graph_ir.json"
ANALYZED_PATH     = ROOT / "data" / "graph" / "finance_graph_analyzed.json"
CG_PATH           = ROOT / "graph-viewer" / "public" / "constraint_graph_ir.json"
ENRICH_DIR        = ROOT / "data" / "enrichment" / "checkpoints"
ENRICH_PASS1_DIR  = ROOT / "data" / "enrichment" / "checkpoints_pass1"
OUT_PATH          = ROOT / "data" / "graph" / "tracer_kb_graph_full.json"

# ── Load ───────────────────────────────────────────────────────────────────────

def load(path: Path) -> dict:
    print(f"  loading {path.name} ({path.stat().st_size / 1_048_576:.1f} MB)…")
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)

print("Loading source files…")
ir       = load(IR_PATH)
analyzed = load(ANALYZED_PATH)
cg       = load(CG_PATH)

# ── Load and merge enrichment checkpoints ─────────────────────────────────────
# Strategy: pass1 is the baseline enrichment run; checkpoints is the later
# (richer) pass.  For each function we start with pass1 and then overlay the
# checkpoints record on top so the richer data wins field-by-field.

def _load_checkpoint_dir(directory: Path) -> dict[str, dict]:
    """Return func_name → record for every JSON file in the directory."""
    out: dict[str, dict] = {}
    if not directory.is_dir():
        return out
    for jf in sorted(directory.glob("*.json")):
        try:
            recs = json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(recs, list):
            continue
        for rec in recs:
            fn = rec.get("function_name")
            if fn:
                out[fn] = rec
    return out

def _merge_params(base: dict, overlay: dict) -> dict:
    """Merge two param dicts (func_name → param_name → fields).
    overlay values win field-by-field over base; lists are unioned."""
    merged: dict[str, dict] = dict(base)
    for pname, pdata in overlay.items():
        if pname not in merged:
            merged[pname] = dict(pdata)
        else:
            m = dict(merged[pname])
            for k, v in pdata.items():
                if k not in m or m[k] is None:
                    m[k] = v
                elif isinstance(v, list) and isinstance(m[k], list):
                    # union by value identity
                    existing_set = {json.dumps(x, sort_keys=True) for x in m[k]}
                    for item in v:
                        if json.dumps(item, sort_keys=True) not in existing_set:
                            m[k].append(item)
                else:
                    m[k] = v  # overlay wins
            merged[pname] = m
    return merged

def _merge_enrich_records(base: dict | None, overlay: dict | None) -> dict | None:
    """Merge two enrichment records; overlay wins scalar fields, lists are unioned."""
    if base is None and overlay is None:
        return None
    if base is None:
        return dict(overlay)  # type: ignore[arg-type]
    if overlay is None:
        return dict(base)
    merged = dict(base)
    for k, v in overlay.items():
        if k == "params":
            merged["params"] = _merge_params(base.get("params") or {}, v or {})
        elif k in ("implicit_constraints", "edge_case_behavior"):
            existing = merged.get(k) or []
            existing_set = {json.dumps(x, sort_keys=True) for x in existing}
            for item in (v or []):
                if json.dumps(item, sort_keys=True) not in existing_set:
                    existing.append(item)
            merged[k] = existing
        else:
            # scalar or object: overlay wins if non-null
            if v is not None:
                merged[k] = v
    return merged

print("Loading enrichment checkpoints…")
enrich_pass1 = _load_checkpoint_dir(ENRICH_PASS1_DIR)
enrich_main  = _load_checkpoint_dir(ENRICH_DIR)

# Union of all function names; overlay main on top of pass1
all_enrich_fns = set(enrich_pass1) | set(enrich_main)
enrich_by_fn: dict[str, dict] = {}
for fn in all_enrich_fns:
    enrich_by_fn[fn] = _merge_enrich_records(enrich_pass1.get(fn), enrich_main.get(fn))  # type: ignore[arg-type]

print(f"  enrichment records: {len(enrich_by_fn)} functions "
      f"({len(enrich_pass1)} pass1, {len(enrich_main)} main, "
      f"{len(set(enrich_pass1) & set(enrich_main))} in both)")

# ── Index helpers ──────────────────────────────────────────────────────────────

eq_by_id: dict[str, dict]   = {e["id"]: e for e in ir["equations"]}
eq_by_fn: dict[str, dict]   = {e["func_name"]: e for e in ir["equations"]}

# CG: func_name → PROCEDURE_STEP node (one per function)
cg_proc_by_fn: dict[str, dict] = {}
# CG: func_name → list of satellite constraint nodes attached to that function
cg_sat_by_fn: dict[str, list[dict]] = defaultdict(list)

for node in cg["nodes"]:
    fn = node.get("func_name")
    if node["node_type"] == "PROCEDURE_STEP":
        if fn:
            cg_proc_by_fn[fn] = node
    else:
        if fn:
            cg_sat_by_fn[fn].append(node)

# parameter nodes indexed by equation id
params_by_eq: dict[str, list[dict]] = defaultdict(list)
for p in ir.get("parameter_nodes") or ir.get("variables") or []:
    params_by_eq[p["equation_id"]].append(p)

# Analysis per-function accessors (all dict-keyed by func_name)
def a_get(key: str, fn: str, default=None):
    return analyzed.get(key, {}).get(fn, default)

# algorithm_scores sub-dict
algo_scores_global: dict[str, dict[str, float]] = analyzed.get("algorithm_scores") or {}

def per_func_algo(fn: str) -> dict[str, float]:
    """Return all algorithm scores for a single function, keyed by algorithm name."""
    result: dict[str, float] = {}
    for algo_name, scores in algo_scores_global.items():
        if isinstance(scores, dict) and fn in scores:
            result[algo_name] = scores[fn]
    return result

# ── Build equations section ────────────────────────────────────────────────────

print("Building equations section…")

def build_equation(eq: dict) -> dict:
    fn = eq["func_name"]
    eid = eq["id"]

    out: dict = {
        # ── Identity ──
        "id":               eid,
        "func_name":        fn,
        "human_name":       eq.get("human_name", ""),
        "domain":           eq.get("domain", ""),
        "sub_domain":       eq.get("sub_domain", ""),
        # ── Mathematics ──
        "formula":          eq.get("formula", ""),
        "return_description": eq.get("return_description", ""),
        "description":      eq.get("description", ""),
        "params":           eq.get("params", []),
        "y_as_x":           eq.get("y_as_x", []),
        "start_line":       eq.get("start_line"),
        "computation_steps": eq.get("computation_steps", []),
        "implementation_python": eq.get("implementation_python", ""),
        "julia_reference":  eq.get("julia_reference", ""),
        # ── IR enrichment (formal_definition, use_case, common_errors, exception_cases) ──
        "enrichment":       eq.get("enrichment"),
        # ── Deep enrichment (merged from both checkpoint passes) ──
        "enrichment_checkpoint": enrich_by_fn.get(fn),
        # ── Parameter bindings ──
        "parameter_nodes":  params_by_eq.get(eid, []),
        # ── Constraint graph attachment ──
        "constraint_graph": {
            "procedure_step": cg_proc_by_fn.get(fn),
            "satellites":     cg_sat_by_fn.get(fn, []),
        },
        # ── Per-function graph analysis ──
        "analysis": {
            "pagerank":                  a_get("pagerank", fn),
            "in_degree":                 a_get("in_degree", fn),
            "out_degree":                a_get("out_degree", fn),
            "orbit":                     a_get("orbit_by_func", fn),
            "scc_id":                    a_get("scc_id_by_func", fn),
            "is_cyclic":                 fn in (analyzed.get("cyclic_funcs") or []),
            "d_c_score":                 a_get("d_c_score", fn),
            "context":                   a_get("function_contexts", fn),
            "implicit_constraint_count": a_get("implicit_constraint_counts", fn, 0),
            "edge_case_count":           a_get("edge_case_counts", fn, 0),
            "feeds_out_to":              a_get("neighbors_feeds_out", fn, []),
            "feeds_in_from":             a_get("neighbors_feeds_in", fn, []),
            "implicit_constraints":      a_get("implicit_constraints_by_func", fn, []),
            "edge_case_behaviors":       a_get("edge_case_behavior_by_func", fn, []),
            "shared_param_collision_count": a_get("shared_param_collision_counts", fn, 0),
            "param_economic_types":      a_get("param_economic_types", fn),
            "param_canonical_primary":   a_get("param_canonical_primary", fn),
            "param_precise_descriptions": analyzed.get("param_precise_descriptions", {}).get(fn),
            "algorithm_scores":          per_func_algo(fn),
        },
    }
    return out

equations_out = [build_equation(eq) for eq in ir["equations"]]

# ── Build edges sections ───────────────────────────────────────────────────────

print("Building edges sections…")

ir_edges_by_type: dict[str, list[dict]] = defaultdict(list)
for e in ir["edges"]:
    ir_edges_by_type[e["edge_type"]].append({"from": e["from"], "to": e["to"]})

cg_edges_by_type: dict[str, list[dict]] = defaultdict(list)
for e in cg["edges"]:
    cg_edges_by_type[e["edge_type"]].append({"from": e["from"], "to": e["to"]})

# ── Build constraint nodes section ────────────────────────────────────────────

print("Building constraint nodes section…")

cg_nodes_by_type: dict[str, list[dict]] = defaultdict(list)
for node in cg["nodes"]:
    cg_nodes_by_type[node["node_type"]].append(node)

# ── Build analysis section ─────────────────────────────────────────────────────

print("Building analysis section…")

analysis_out: dict = {
    "graph_topology": {
        "weakly_connected_components": analyzed.get("weakly_connected_components"),
        "scc_count":                   analyzed.get("scc_count"),
        "cyclic_funcs":                analyzed.get("cyclic_funcs", []),
        "orbit_counts":                analyzed.get("orbit_counts", {}),
    },
    "top_lists": {
        "top_by_pagerank":          analyzed.get("top_by_pagerank", []),
        "top_by_orbit":             analyzed.get("top_by_orbit", []),
        "top_by_d_c":               analyzed.get("top_by_d_c", []),
        "top_by_constraint_density": analyzed.get("top_by_constraint_density", []),
    },
    "algorithm_scores":   algo_scores_global,
    "variable_candidates": analyzed.get("variable_candidates", []),
}

# ── Build meta section ────────────────────────────────────────────────────────

cg_stats = cg.get("stats") or {}
cg_node_type_counts = {nt: len(ns) for nt, ns in cg_nodes_by_type.items()}
ir_edge_type_counts  = {et: len(es) for et, es in ir_edges_by_type.items()}
cg_edge_type_counts  = {et: len(es) for et, es in cg_edges_by_type.items()}

enrich_covered   = sum(1 for e in ir["equations"] if e["func_name"] in enrich_by_fn)
enrich_pass1_cnt = len(enrich_pass1)
enrich_main_cnt  = len(enrich_main)
enrich_both_cnt  = len(set(enrich_pass1) & set(enrich_main))

meta_out: dict = {
    "export_generated_at": datetime.now(timezone.utc).isoformat(),
    "sources": {
        "ir": {
            "file":           IR_PATH.name,
            "schema_version": ir.get("schema_version"),
            "generated_at":   ir.get("generated_at"),
            "source_py":      ir.get("source_py"),
            "enriched_from":  ir.get("enriched_from"),
        },
        "analyzed": {
            "file":            ANALYZED_PATH.name,
            "schema_version":  analyzed.get("schema_version"),
            "source_ir":       analyzed.get("source_ir"),
            "source_enrichment": analyzed.get("source_enrichment"),
        },
        "constraint_graph": {
            "file":                      CG_PATH.name,
            "schema_version":            cg.get("schema_version"),
            "source_ir":                 cg.get("source_ir"),
            "source_enrichment":         cg.get("source_enrichment"),
            "generated_at":              cg.get("generated_at"),
            "regulatory_merged_at":      cg.get("regulatory_subgraph_merged_at"),
        },
        "enrichment_checkpoints": {
            "pass1_dir":        str(ENRICH_PASS1_DIR.relative_to(ROOT)),
            "main_dir":         str(ENRICH_DIR.relative_to(ROOT)),
            "pass1_files":      len(list(ENRICH_PASS1_DIR.glob("*.json"))) if ENRICH_PASS1_DIR.is_dir() else 0,
            "main_files":       len(list(ENRICH_DIR.glob("*.json"))) if ENRICH_DIR.is_dir() else 0,
            "pass1_functions":  enrich_pass1_cnt,
            "main_functions":   enrich_main_cnt,
            "both_passes":      enrich_both_cnt,
            "merged_total":     len(enrich_by_fn),
            "equations_covered": enrich_covered,
        },
    },
    "counts": {
        "equations":                 len(ir["equations"]),
        "parameter_nodes":           len(ir.get("parameter_nodes") or ir.get("variables") or []),
        "ir_edges_total":            ir["stats"].get("edge_count"),
        "ir_edges_by_type":          ir_edge_type_counts,
        "cg_nodes_total":            len(cg["nodes"]),
        "cg_nodes_by_type":          cg_node_type_counts,
        "cg_edges_total":            len(cg["edges"]),
        "cg_edges_by_type":          cg_edge_type_counts,
        "enrichment_records_total":  len(enrich_by_fn),
        "enrichment_coverage":       f"{enrich_covered}/{len(ir['equations'])} equations",
        "ir_stats":                  ir["stats"],
        "cg_stats":                  cg_stats,
    },
}

# ── Field definitions dictionary ─────────────────────────────────────────────

FIELD_DEFINITIONS: dict = {
    "_about": (
        "Complete field-level schema for every key that appears anywhere in this document. "
        "Every field is defined exactly once here; subsequent sections reference these names. "
        "Types use JSON Schema vocabulary: string, number, integer, boolean, array, object, null."
    ),

    # ── Document sections ──────────────────────────────────────────────────────
    "document_sections": {
        "field_definitions":  "This section. Authoritative definition of every field in the document.",
        "meta":               "Provenance, source-file metadata, schema versions, and aggregate counts.",
        "equations":          "Array of 803 equation nodes. Each node is the canonical record for one financial function, enriched with parameter bindings, constraint-graph attachments, per-function graph-analysis scores, and both enrichment layers (IR enrichment + deep checkpoint enrichment).",
        "parameter_nodes":    "Flat array of all 2 325 VariableBinding records. Each record represents one named parameter slot bound to a specific equation.",
        "ir_edges":           "IR graph edges grouped by edge_type. Keys are edge-type strings; values are arrays of {from, to} objects.",
        "constraint_nodes":   "Constraint-graph nodes grouped by node_type. Keys are node-type strings; values are arrays of constraint node objects.",
        "cg_edges":           "Constraint-graph edges grouped by edge_type. Keys are edge-type strings; values are arrays of {from, to} objects.",
        "enrichment_records": "Top-level lookup table keyed by func_name. Each value is the merged enrichment_checkpoint record for that function (pass1 + main pass). Mirrors the enrichment_checkpoint field on each equation for O(1) lookup without scanning the equations array.",
        "analysis":           "Graph-topology summary, all ranked top-N lists, algorithm_scores lookup tables, and variable_candidates.",
    },

    # ── meta section ──────────────────────────────────────────────────────────
    "meta": {
        "export_generated_at": "ISO-8601 UTC timestamp of when this file was produced by build_graph_export.py.",
        "sources": {
            "_about":   "Provenance records for each of the three source files merged here.",
            "ir": {
                "file":           "Filename of the Intermediate Representation source (finance_graph_ir.json).",
                "schema_version": "Semantic version of the IR JSON schema.",
                "generated_at":   "ISO-8601 timestamp recorded inside the IR file at generation time.",
                "source_py":      "Path(s) to the Python financial-functions file(s) the IR was extracted from.",
                "enriched_from":  "Path(s) to the enrichment checkpoint files merged into the IR.",
            },
            "analyzed": {
                "file":             "Filename of the graph-analysis output (finance_graph_analyzed.json).",
                "schema_version":   "Semantic version of the analyzed JSON schema.",
                "source_ir":        "IR file the analyzer consumed to produce this output.",
                "source_enrichment":"Enrichment checkpoint(s) the analyzer merged.",
            },
            "constraint_graph": {
                "file":              "Filename of the constraint-graph IR (constraint_graph_ir.json).",
                "schema_version":    "Semantic version of the constraint-graph schema.",
                "source_ir":         "IR file the constraint-graph builder consumed.",
                "source_enrichment": "Enrichment checkpoint(s) merged into the constraint graph.",
                "generated_at":      "ISO-8601 timestamp from the constraint-graph file.",
                "regulatory_merged_at": "ISO-8601 timestamp of when the regulatory sub-graph (STANDARD_RULE / REGULATORY_BODY / JURISDICTION nodes) was merged in.",
            },
            "enrichment_checkpoints": {
                "_about":             "Provenance for the two-pass LLM enrichment pipeline.",
                "pass1_dir":          "Relative path to the first-pass enrichment checkpoint directory.",
                "main_dir":           "Relative path to the main (second-pass, richer) enrichment checkpoint directory.",
                "pass1_files":        "Number of JSON files in the pass1 directory (integer).",
                "main_files":         "Number of JSON files in the main directory (integer).",
                "pass1_functions":    "Number of unique function records in pass1 (integer).",
                "main_functions":     "Number of unique function records in the main pass (integer).",
                "both_passes":        "Number of functions enriched in both passes (integer). These were merged field-by-field.",
                "merged_total":       "Total unique functions after merging both passes (integer).",
                "equations_covered":  "Number of IR equations that have at least one enrichment checkpoint record (integer).",
            },
        },
        "counts": {
            "_about":                    "Aggregate counts of every entity type across all four source datasets.",
            "equations":                 "Total number of equation nodes (integer).",
            "parameter_nodes":           "Total number of VariableBinding parameter-node records (integer).",
            "ir_edges_total":            "Total IR edge count as recorded in the IR stats block (integer).",
            "ir_edges_by_type":          "Object mapping each IR edge_type string to its count (integer).",
            "cg_nodes_total":            "Total constraint-graph node count (integer).",
            "enrichment_records_total":  "Total unique enrichment_checkpoint records after merging both passes (integer).",
            "enrichment_coverage":       "String summary of how many equations have enrichment_checkpoint data (e.g. '803/803 equations').",
            "cg_nodes_by_type":    "Object mapping each CG node_type string to its count (integer).",
            "cg_edges_total":      "Total constraint-graph edge count (integer).",
            "cg_edges_by_type":    "Object mapping each CG edge_type string to its count (integer).",
            "ir_stats":            "Verbatim stats block from the IR file. See ir_stats fields below.",
            "cg_stats":            "Verbatim stats block from the constraint-graph file. See cg_stats fields below.",
        },
        "ir_stats": {
            "equation_count":          "Number of equation objects in the IR (integer).",
            "parameter_node_count":    "Number of VariableBinding parameter-node objects in the IR (integer).",
            "edge_count":              "Total edges across all edge types in the IR (integer).",
            "feeds_into_count":        "Number of FEEDS_INTO edges (integer).",
            "shared_param_count":      "Number of SHARED_INPUT edges (integer).",
            "uses_parameter_edge_count":"Number of USES_PARAMETER edges linking equations to their parameter nodes (integer).",
            "dangling_y_as_x":         "Number of y_as_x references that point to a func_name not present in the IR (integer). Non-zero indicates a missing equation or naming inconsistency.",
        },
        "cg_stats": {
            "total_nodes":        "Total constraint-graph node count (integer).",
            "total_edges":        "Total constraint-graph edge count (integer).",
            "node_type_counts":   "Object mapping each node_type to its count (integer).",
            "edge_type_counts":   "Object mapping each edge_type to its count (integer).",
            "never_stated_count": "Count of nodes where never_stated == true. These nodes must never appear in rendered scenario text (integer).",
        },
    },

    # ── equations[*] fields ────────────────────────────────────────────────────
    "equation_node": {
        "_about": "One record in the equations array. Represents a single financial function extracted from the source Python file, fully enriched.",
        "id":                   "Globally unique URI-style identifier for this equation node. Format: py://<source_file>#<func_name>. Used as the primary key in IR edge from/to fields.",
        "func_name":            "Python function name as it appears in the source file. Used as the join key across IR, analyzed, and constraint-graph data.",
        "human_name":           "Human-readable display name for the function (e.g. 'Abnormal Earnings Growth').",
        "domain":               "Top-level financial domain (e.g. 'Equity valuation & asset pricing').",
        "sub_domain":           "More specific sub-domain within the domain (e.g. 'Earnings-based models').",
        "formula":              "Mathematical formula string describing the computation (LaTeX-style or plain text).",
        "return_description":   "Description of what the function returns (the dependent variable).",
        "description":          "Free-text summary of the function's purpose and typical use.",
        "params":               "Array of parameter descriptor objects. Each has: name (string), desc (string | null — docstring fragment), definition (string | null — enriched definition).",
        "y_as_x":               "Array of func_name strings for which this function can serve as an input. Represents inverse/rearranged forms.",
        "start_line":           "Line number in the source Python file where this function is defined (integer).",
        "computation_steps":    "Ordered array of strings describing the intermediate computation steps extracted from the function body.",
        "implementation_python":"Full Python source code of the function as a string.",
        "julia_reference":      "Julia reference implementation with doc-comment preamble (includes docstring header followed by function definition).",
        "enrichment":            "IR-layer enrichment sub-object (formal_definition, use_case, common_errors, exception_cases). See enrichment fields below.",
        "enrichment_checkpoint": "Deep enrichment record merged from both checkpoint passes (checkpoints_pass1 + checkpoints). Contains function_context, per-param enriched_param objects, implicit_constraints, and edge_case_behavior. See enrichment_checkpoint fields below. Null when no checkpoint data exists.",
        "parameter_nodes":       "Array of VariableBinding records scoped to this equation. Subset of the top-level parameter_nodes array where equation_id == this equation's id.",
        "constraint_graph":      "Constraint-graph attachment sub-object. See constraint_graph fields below.",
        "analysis":              "Per-function graph-analysis sub-object. See analysis (per-function) fields below.",
    },

    "enrichment": {
        "_about":           "IR-layer enrichment attached inline to an equation. Produced during the IR build step. All fields are optional strings.",
        "formal_definition":"Formal mathematical or financial definition of the concept.",
        "use_case":         "Typical use case(s) and context where this function is applied.",
        "review_status":    "Human or automated review status tag (e.g. 'verified', 'needs_review').",
        "common_errors":    "Newline-separated list of common implementation or conceptual mistakes.",
        "exception_cases":  "Newline-separated list of exception conditions or edge cases noted during enrichment.",
    },

    "enrichment_checkpoint": {
        "_about": (
            "Deep enrichment record produced by the two-pass LLM enrichment pipeline "
            "(checkpoints_pass1 + checkpoints). The two passes are merged field-by-field: "
            "the main pass (checkpoints/) wins on scalar conflicts; lists (implicit_constraints, "
            "edge_case_behavior, param.is_not) are unioned. "
            "Null when a function has no checkpoint record."
        ),
        "function_name":      "Python function name. Matches the parent equation's func_name and serves as the join key.",
        "function_context":   "Rich free-text summary of what the function computes, including mathematical identity, textbook convention references, and relationships to related functions. Produced by the main pass; longer and more precise than the IR description field.",
        "params":             "Object mapping param_name → enriched_param object. Keys are the raw parameter names from the function signature. See enriched_param fields below.",
        "implicit_constraints": "Array of ImplicitConstraint objects representing hidden rules the function must satisfy that are not explicit in its signature or formula. See implicit_constraint fields below.",
        "edge_case_behavior": "Array of strings. Each string describes what happens at a boundary or degenerate input (e.g. 'If average_inventory = 0, DIO = 0'). Ordered from most to least common.",
    },

    "enriched_param": {
        "_about":              "One entry in enrichment_checkpoint.params. Fully describes a single parameter across eight dimensions.",
        "precise_description": "Precise financial/mathematical description of what this parameter represents, including measurement conventions, data-source guidance, and common pitfalls. Longer and more authoritative than the IR params[*].definition field.",
        "canonical_names":     "Array of strings: standard financial names for this quantity (e.g. ['Average Inventory', 'Mean Inventory Balance']). Used for cross-function variable matching.",
        "source_type":         "How the value of this parameter is typically obtained. Enum: 'directly_observed' (market price, disclosed figure), 'derived_from_convention' (computed per a formula convention), 'estimated_or_modeled' (requires assumption or model), 'regulatory_defined' (prescribed by rule), 'user_specified' (free input).",
        "economic_type":       "Broad economic/financial type of the quantity. Common values: 'currency', 'rate', 'ratio', 'count', 'price', 'duration', 'probability', 'spread', 'factor', 'index', 'flag', 'date'.",
        "is_not":              "Array of strings. Each entry states what this parameter is NOT — i.e. common confusions or look-alike quantities that must not be substituted. Format: 'Not X (because Y)'.",
        "valid_range": {
            "_about": "The theoretically valid numeric range for this parameter.",
            "min":    "Minimum valid value (number). Null means no lower bound.",
            "max":    "Maximum valid value (number). Null means no upper bound.",
            "note":   "Free-text explanation of why this range applies and any important boundary cases.",
        },
        "edge_range": {
            "_about": "The range of values that constitute 'edge' or boundary inputs worth testing.",
            "min":    "Lower edge boundary (number).",
            "max":    "Upper edge boundary (number).",
            "note":   "What makes values near these boundaries special or problematic.",
        },
        "invalid_conditions":  "Array of strings. Each entry describes an input condition that renders the parameter invalid and should be rejected before computation (e.g. 'Negative inventory value', 'Non-numeric input').",
    },

    "implicit_constraint": {
        "_about":         "One hidden constraint on a function's computation that must hold for the result to be valid but is not stated in the function signature.",
        "type":           "Constraint category. Common values: 'convention' (a calculation convention that must be applied consistently), 'mathematical' (a mathematical identity or inequality that must hold), 'domain' (a valid-input domain restriction), 'sign' (a sign or direction constraint), 'ordering' (a temporal or logical ordering requirement), 'regulatory' (a rule-imposed requirement), 'unit' (a unit-consistency requirement).",
        "constraint":     "Natural-language or formula string stating the constraint.",
        "binding":        "How strictly the constraint must hold. Values: 'hard' (violation always produces an invalid result), 'soft' (violation produces a non-standard result that may still be acceptable in some contexts), 'advisory' (best-practice guidance, not a correctness requirement).",
        "variables_bound":"Array of param_name strings identifying which parameters of the function this constraint applies to.",
    },

    "equation_constraint_graph": {
        "_about":         "Constraint-graph nodes directly associated with this equation.",
        "procedure_step": "The single PROCEDURE_STEP constraint node for this function, or null if none was generated. See constraint_node fields.",
        "satellites":     "Array of all non-PROCEDURE_STEP constraint nodes whose func_name matches this equation (EDGE_CASE, THRESHOLD, OVERLAY, BRANCH_CONDITION, TERM_DISTINCTION, CROSS_PROCEDURE nodes). See constraint_node fields.",
    },

    "equation_analysis": {
        "_about":                    "Per-function graph-analysis scores and relationships derived by the Rust analyzer.",
        "pagerank":                  "PageRank centrality score over the FEEDS_INTO + DEPENDENCY sub-graph (float). Higher = more other equations feed into or depend on this one.",
        "in_degree":                 "Number of incoming edges in the full IR graph (integer).",
        "out_degree":                "Number of outgoing edges in the full IR graph (integer).",
        "orbit":                     "Topological orbit level (integer). 0 = root (no dependencies), higher = further downstream. Derived from BFS/layering over FEEDS_INTO.",
        "scc_id":                    "Strongly-connected component identifier (integer). Functions in the same SCC are mutually recursive.",
        "is_cyclic":                 "True if this function is part of a cyclic SCC (boolean).",
        "d_c_score":                 "Difficulty-of-constraint score in [0, 1] (float). Composite of conflict density, cascade depth, consistency cluster size, and overlay count. Higher = harder case to satisfy.",
        "context":                   "Free-text context string generated by the analyzer summarizing this function's graph role.",
        "implicit_constraint_count": "Number of implicit constraints extracted from enrichment for this function (integer).",
        "edge_case_count":           "Number of edge-case behavior strings extracted from enrichment for this function (integer).",
        "feeds_out_to":              "Array of func_name strings this function directly feeds into via FEEDS_INTO edges.",
        "feeds_in_from":             "Array of func_name strings that feed into this function via FEEDS_INTO edges.",
        "implicit_constraints":      "Array of ImplicitConstraintItem objects. Each has: type (string | null), constraint (string | null), binding (string | null), variables_bound (array of strings | null).",
        "edge_case_behaviors":       "Array of strings, each describing one edge-case behavior from enrichment.",
        "shared_param_collision_count":"Number of parameters this function shares with other functions via SHARED_INPUT edges (integer). High count = high CONSISTENCY obligation load.",
        "param_economic_types":      "Object mapping param_name → economic type string (e.g. 'rate', 'price', 'ratio'). Null if not analyzed.",
        "param_canonical_primary":   "Object mapping param_name → canonical variable name string. Null if not analyzed.",
        "param_precise_descriptions": "Object mapping param_name → precise enriched description string. Null if not analyzed.",
        "algorithm_scores":          "Object mapping algorithm name → score (float). Algorithms present: pagerank, katz, betweenness_undirected, out_degree, in_degree, eigenvector, harmonic, k_core, burt_brokerage. A key is absent if the analyzer did not compute that algorithm for this function.",
    },

    # ── parameter_nodes[*] fields ─────────────────────────────────────────────
    "parameter_node": {
        "_about":      "One VariableBinding record. Represents a single named parameter slot in one equation.",
        "id":          "Globally unique URI-style identifier. Format: py://<source_file>#<func_name>::param:<param_key>.",
        "equation_id": "id of the parent equation node this parameter belongs to.",
        "func_name":   "func_name of the parent equation.",
        "param_name":  "Raw parameter name as it appears in the function signature.",
        "param_key":   "Normalized parameter key (lowercase, underscored). Used as the join key for SHARED_INPUT collision analysis.",
        "definition":  "Enriched definition string for this parameter.",
        "doc_desc":    "Docstring-sourced description fragment (may differ from the enriched definition). Optional.",
    },

    # ── ir_edges / cg_edges fields ────────────────────────────────────────────
    "edge": {
        "_about": "One directed edge record.",
        "from":   "id of the source node.",
        "to":     "id of the target node.",
    },

    # ── IR edge types ─────────────────────────────────────────────────────────
    "ir_edge_types": {
        "FEEDS_INTO":     "Directed data-flow edge. The source equation's output is consumed as an input by the target equation. Defines the primary computation DAG.",
        "SHARED_INPUT":   "Two equations share a parameter with the same normalized param_key. Signals a CONSISTENCY obligation: the shared value must be coherent across both procedures.",
        "USES_PARAMETER": "Links an equation node to one of its VariableBinding parameter nodes. One edge per parameter slot.",
    },

    # ── CG edge types ─────────────────────────────────────────────────────────
    "cg_edge_types": {
        "FEEDS_INTO":       "Same semantics as IR FEEDS_INTO. Reproduced in the CG for completeness.",
        "SHARED_INPUT":     "Same semantics as IR SHARED_INPUT. Reproduced in the CG.",
        "USES_PARAMETER":   "Same semantics as IR USES_PARAMETER. Reproduced in the CG.",
        "EQUATION_CONTAINS":"A PROCEDURE_STEP node contains (owns) a satellite constraint node such as EDGE_CASE, THRESHOLD, or OVERLAY. Structural containment.",
        "REQUIRES":         "Hard pull-through: selecting a PROCEDURE_STEP always includes the REQUIRES target (typically a THRESHOLD node).",
        "CONSISTENCY":      "Signals that two nodes must produce or consume consistent values. The densest edge type; drives the CONSISTENCY cluster component of D_C.",
        "ENABLES":          "Soft pull-through: one node optionally enables another. Used for OVERLAY nodes attached to PROCEDURE_STEPs.",
        "CONFLICTS":        "Two nodes produce logically incompatible outputs or make contradictory assumptions. Minefield signal; raises D_C and stressor load.",
        "TEMPORAL_BEFORE":  "Ordering constraint. The source node must be computed before the target node.",
        "DEPENDENCY":       "Hard dependency: selecting a node requires its DEPENDENCY predecessors to also be selected.",
        "ISSUES":           "A REGULATORY_BODY issues (publishes / mandates) a STANDARD_RULE.",
        "ENFORCES":         "A REGULATORY_BODY actively enforces compliance with a STANDARD_RULE.",
        "APPLIES_IN":       "A STANDARD_RULE applies within a JURISDICTION.",
        "OPERATES_IN":      "A REGULATORY_BODY operates within a JURISDICTION.",
        "DERIVED_FROM":     "A STANDARD_RULE is derived from (extends or refines) another STANDARD_RULE.",
        "CONFLICTS_WITH":   "Two STANDARD_RULE nodes are in conflict (jurisdiction overlap or contradictory requirements).",
        "GOVERNS":          "A STANDARD_RULE or REGULATORY_BODY governs a PROCEDURE_STEP or domain.",
        "SUPERSEDES":       "A STANDARD_RULE supersedes (replaces) a prior STANDARD_RULE.",
        "SUPPLEMENTS":      "A STANDARD_RULE supplements (adds requirements to) another STANDARD_RULE.",
        "COMPLEMENTS":      "A STANDARD_RULE complements (is compatible with and enhances) another STANDARD_RULE.",
    },

    # ── constraint_node fields ────────────────────────────────────────────────
    "constraint_node": {
        "_about":        "One node in the constraint graph. The shape varies by node_type; optional fields are only populated for the relevant type.",
        "id":            "Unique constraint-graph node identifier. May differ in format from IR equation ids.",
        "node_type":     "One of: PROCEDURE_STEP, EDGE_CASE, THRESHOLD, OVERLAY, BRANCH_CONDITION, TERM_DISTINCTION, CROSS_PROCEDURE, STANDARD_RULE, REGULATORY_BODY, JURISDICTION.",
        "visibility":    "Visibility class: 'stated' (may appear in scenario text), 'configurable' (author decides), or 'never_stated' (must never appear in rendered scenario).",
        "verification":  "How this node's constraint is verified: 'formula' (algebraic / numeric comparison to GT) or 'llm_judge' (binary checklist item assessed by a constrained LLM judge).",
        "d_c_weight":    "This node's contribution weight to the D_C difficulty score (float in [0, 1]).",
        "never_stated":  "Boolean. True means this constraint is a hidden requirement: the model must satisfy it without being told it exists.",
        "func_name":     "func_name of the parent equation (PROCEDURE_STEP) or the equation this satellite is attached to.",
        "parent_id":     "Constraint-graph id of the PROCEDURE_STEP node that owns this satellite. Null for PROCEDURE_STEP nodes themselves.",
        "domain":        "Financial domain string, matching the parent equation's domain.",
        "sub_domain":    "Financial sub-domain string.",
        "description":   "(EDGE_CASE) Free-text description of the edge case.",
        "param_name":    "(THRESHOLD) Name of the parameter this threshold constrains.",
        "min_value":     "(THRESHOLD) Minimum allowed value (number). Null means no lower bound.",
        "max_value":     "(THRESHOLD) Maximum allowed value (number). Null means no upper bound.",
        "range_note":    "(THRESHOLD) Free-text annotation explaining the range or its source.",
        "constraint_text": "(OVERLAY) The constraint statement as a natural-language or formula string.",
        "constraint_type": "(OVERLAY) Category of the constraint (e.g. 'domain', 'sign', 'ordering').",
        "binding":         "(OVERLAY / REGULATORY) How tightly binding: 'hard', 'soft', 'advisory', or a jurisdiction-specific term.",
        "constraint_idx":  "(OVERLAY) Index among overlays for the same parent equation (integer).",
        "condition":       "(BRANCH_CONDITION) The branching condition expression string.",
        "step_index":      "(BRANCH_CONDITION) Index of the computation step that evaluates this condition (integer).",
        "param_key":       "(TERM_DISTINCTION / CROSS_PROCEDURE) Normalized parameter key that is the source of confusion or cross-procedure collision.",
        "clusters":        "(TERM_DISTINCTION / CROSS_PROCEDURE) Array of func_name strings that share this parameter key and form the confusion/collision cluster.",
        "rule_name":       "(STANDARD_RULE) Short display name of the regulation (e.g. 'Basel III CET1 minimum').",
        "rule_identifier": "(STANDARD_RULE) Official identifier string (e.g. 'BCBS 189', 'IFRS 9').",
        "rule_kind":       "(STANDARD_RULE) Category: 'capital_adequacy', 'disclosure', 'valuation', 'conduct', etc.",
        "effective_date":  "(STANDARD_RULE) ISO-8601 date from which the rule is effective.",
        "jurisdiction_scope": "(STANDARD_RULE) Array of jurisdiction strings where the rule applies.",
        "tier_5_layperson_summary": "(STANDARD_RULE) Plain-language one-sentence summary of the rule.",
        "name":            "(REGULATORY_BODY / JURISDICTION) Short name (e.g. 'BIS', 'EU').",
        "full_name":       "(REGULATORY_BODY) Full legal name (e.g. 'Bank for International Settlements').",
        "mandate_scope":   "(REGULATORY_BODY) Array of strings describing what the body mandates (e.g. ['capital adequacy', 'liquidity']).",
        "jurisdiction":    "(REGULATORY_BODY) Primary jurisdiction string (country / region code).",
        "geographic_scope":          "(JURISDICTION) Geographic description string.",
        "applicable_accounting_standard": "(JURISDICTION) Accounting standard in force in this jurisdiction (e.g. 'IFRS', 'US GAAP').",
    },

    # ── CG node types ─────────────────────────────────────────────────────────
    "cg_node_types": {
        "PROCEDURE_STEP":    "The primary selectable unit. Represents one financial function (equation) in the constraint graph. One-to-one with IR equation nodes.",
        "EDGE_CASE":         "A special-case condition or boundary behavior attached to a PROCEDURE_STEP. Pulled in selectively during slicing; raises D_C when included.",
        "THRESHOLD":         "A numeric range constraint on a specific parameter of a PROCEDURE_STEP. Always included when the parent PROCEDURE_STEP is selected via a REQUIRES edge.",
        "OVERLAY":           "An explicit constraint statement (domain, sign, ordering, etc.) overlaid on a PROCEDURE_STEP. Pulled in via ENABLES edges.",
        "BRANCH_CONDITION":  "A conditional branching check within a PROCEDURE_STEP's computation. Always pulled in when its parent PROCEDURE_STEP is selected.",
        "TERM_DISTINCTION":  "A never-stated node flagging a confusion pair: two different param_keys that are commonly conflated. Injected post-selection; must not appear in scenario text.",
        "CROSS_PROCEDURE":   "A never-stated node flagging a shared-input collision across two or more procedures. Injected when multiple PROCEDURE_STEPs sharing a param_key are both selected.",
        "STANDARD_RULE":     "A regulatory rule node (e.g. a Basel III capital requirement). Part of the regulatory sub-graph merged separately.",
        "REGULATORY_BODY":   "An institution that issues and enforces regulatory rules (e.g. BIS, ESMA, SEC).",
        "JURISDICTION":      "A geographic/legal jurisdiction in which regulatory rules apply (e.g. EU, US, UK).",
    },

    # ── analysis section ──────────────────────────────────────────────────────
    "analysis_section": {
        "graph_topology": {
            "_about":                    "Global topology metrics for the full IR equation graph.",
            "weakly_connected_components":"Number of weakly-connected components (integer). 1 = fully connected graph.",
            "scc_count":                 "Number of strongly-connected components (integer). SCCs > size 1 indicate mutual recursion.",
            "cyclic_funcs":              "Array of func_name strings that belong to a cyclic SCC (size > 1).",
            "orbit_counts":              "Object mapping orbit level (as string key) to the number of functions at that level (integer). Orbit 0 = roots.",
        },
        "top_lists": {
            "_about":                 "Pre-ranked lists of functions for quick lookup. Each entry is a [func_name, score] pair.",
            "top_by_pagerank":        "Functions ranked by PageRank score descending.",
            "top_by_orbit":           "Functions ranked by orbit level descending (deepest downstream first).",
            "top_by_d_c":             "Functions ranked by D_C score descending (hardest to constrain first).",
            "top_by_constraint_density":"Functions ranked by constraint density descending.",
        },
        "algorithm_scores": {
            "_about":               "Full lookup tables for every graph-centrality algorithm. Each key is an algorithm name; each value is an object mapping func_name → score (float).",
            "pagerank":             "PageRank over FEEDS_INTO + DEPENDENCY sub-graph.",
            "katz":                 "Katz centrality (dampened path-count). Stable on sparse graphs.",
            "betweenness_undirected":"Betweenness centrality treating the graph as undirected. Identifies bridge functions.",
            "out_degree":           "Raw out-degree count per function.",
            "in_degree":            "Raw in-degree count per function.",
            "eigenvector":          "Eigenvector centrality (recursive influence). May be absent for disconnected graphs.",
            "harmonic":             "Harmonic centrality (average inverse distance to all other nodes). Robust for disconnected graphs.",
            "k_core":               "K-core decomposition number. Functions in the k-core are part of a dense subgraph where every node has at least k neighbors.",
            "burt_brokerage":       "Burt structural-hole brokerage score over CONSISTENCY + SHARED_INPUT edges. High score = function brokers between otherwise-disconnected clusters.",
        },
        "variable_candidates": {
            "_about":              "Array of canonical variable objects assembled by the analyzer. Represents the KB-level variable ontology derived from parameter analysis.",
            "candidate_id":        "Unique string identifier for this canonical variable.",
            "canonical_name":      "Normalized canonical name for the variable (e.g. 'risk_free_rate').",
            "economic_type":       "Economic type classification (e.g. 'rate', 'price', 'ratio', 'count', 'flag').",
            "source_type":         "How the candidate was derived: 'param_key_cluster', 'y_as_x_target', or 'enrichment_extraction'.",
            "aliases":             "Array of raw param_name strings that map to this canonical variable.",
            "bound_to_functions":  "Array of func_name strings where this variable appears as a parameter.",
            "leaf":                "Boolean. True if this variable has no outgoing FEEDS_INTO edges (a terminal output, not re-used as input).",
            "orbit":               "Maximum orbit level among functions this variable is bound to (integer).",
            "defining_equations":  "Object mapping func_name → equation summary object for equations where this variable is the primary output. Summary fields: formula, description, return_description, computation_steps, domain.",
        },
    },
}

# ── Assemble and write ────────────────────────────────────────────────────────

print("Assembling output…")

output: dict = {
    "field_definitions": FIELD_DEFINITIONS,
    "meta":               meta_out,
    "equations":          equations_out,
    "parameter_nodes":    ir.get("parameter_nodes") or ir.get("variables") or [],
    "ir_edges":           dict(ir_edges_by_type),
    "constraint_nodes":   dict(cg_nodes_by_type),
    "cg_edges":           dict(cg_edges_by_type),
    "enrichment_records": enrich_by_fn,
    "analysis":           analysis_out,
}

print(f"Writing {OUT_PATH}…")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with OUT_PATH.open("w", encoding="utf-8") as fh:
    json.dump(output, fh, ensure_ascii=False, indent=2)

size_mb = OUT_PATH.stat().st_size / 1_048_576
print(f"\nDone. Output: {OUT_PATH}")
print(f"  Size:      {size_mb:.1f} MB")
print(f"  Equations: {len(equations_out)}")
print(f"  CG nodes:  {len(cg['nodes'])} ({', '.join(f'{t}: {c}' for t, c in sorted(cg_node_type_counts.items()))})")
print(f"  IR edges:  {sum(ir_edge_type_counts.values())} across {len(ir_edge_type_counts)} types")
print(f"  CG edges:  {sum(cg_edge_type_counts.values())} across {len(cg_edge_type_counts)} types")
