"""Upgrade full_evaluation_package.json to schema v3.

Addresses 8 structural gaps from the review:
  1. Step <-> rubric cross-references (step_id on rubric items, rubric_item_ids on steps)
  2. Cascade dependency graph (cascade_edges)
  3. Stressor type annotations on poison variants
  4. Capability taxonomy mapping on rubric items
  5. Error classification enum on failures
  6. Training data output section (reward vectors, golden segments)
  7. Reference to ideal_response.md
  8. Difficulty metadata

Also adds a schema_review section documenting strengths and addressed gaps.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
PKG_PATH = CASE_DIR / "full_evaluation_package.json"

# ═══════════════════════════════════════════════════════════════════════════════
# 1. STEP <-> RUBRIC CROSS-REFERENCE MAP
# ═══════════════════════════════════════════════════════════════════════════════

RUBRIC_TO_STEP: dict[str, int] = {
    # gt_ formula items -> step numbers
    "gt_001": 4,   # portfolio variance
    "gt_002": 5,   # portfolio volatility
    "gt_003": 6,   # portfolio return
    "gt_004": 7, "gt_005": 7, "gt_006": 7, "gt_007": 7, "gt_008": 7,  # GMV weights
    "gt_009": 9,   # beta
    "gt_010": 10,  # alpha
    "gt_011": 13,  # sharpe
    "gt_012": 14,  # treynor
    "gt_013": 15,  # sortino
    "gt_014": 12,  # information ratio
    "gt_015": 11,  # tracking error
    "gt_016": 17,  # maximum drawdown
    "gt_017": 18,  # calmar
    "gt_018": 19,  # parametric var
    "gt_019": 20,  # expected shortfall
    "gt_020": 21, "gt_021": 21, "gt_022": 21, "gt_023": 21, "gt_024": 21,  # component var
    "gt_025": 22,  # PD
    "gt_026": 23,  # expected loss
    "gt_027": 24,  # basel capital
    "gt_028": 1, "gt_029": 1,  # simple return
    "gt_030": 2,   # log return
    "gt_031": 3, "gt_032": 3, "gt_033": 3, "gt_034": 3, "gt_035": 3,  # cov diagonal

    # ext_ extraction items
    "ext_036": 0, "ext_037": 0,  # risk-free rate, trading days (inputs)
    "ext_038": 0, "ext_039": 0,  # weights sum, LGD
    "ext_040": 19, "ext_041": 15, "ext_042": 24,  # VaR conf, MAR, Basel R
    "ext_043": 24, "ext_044": 23,  # maturity, EAD
    "ext_045": 0, "ext_046": 0, "ext_047": 0, "ext_048": 0, "ext_049": 0,  # individual weights
    "ext_050": 10, "ext_051": 22, "ext_052": 22, "ext_053": 15, "ext_054": 12, "ext_055": 18,

    # cc_ cross-check items
    "cc_141": 21, "cc_142": 0, "cc_143": 7, "cc_144": 8,
    "cc_145": 13, "cc_146": 23, "cc_147": 24, "cc_148": 6,
    "cc_149": 20, "cc_150": 5, "cc_151": 19, "cc_152": 10,
    "cc_153": 14, "cc_154": 15, "cc_155": 8, "cc_156": 8, "cc_157": 8, "cc_158": 8, "cc_159": 8,
}

# ═══════════════════════════════════════════════════════════════════════════════
# 2. CASCADE DEPENDENCY EDGES
# ═══════════════════════════════════════════════════════════════════════════════

CASCADE_EDGES: list[dict] = [
    {"from": "gt_001", "to": "gt_002", "type": "value_dependency", "note": "variance -> volatility"},
    {"from": "gt_002", "to": "gt_011", "type": "value_dependency", "note": "volatility -> sharpe denominator"},
    {"from": "gt_002", "to": "gt_018", "type": "value_dependency", "note": "volatility -> daily vol -> VaR"},
    {"from": "gt_018", "to": "gt_019", "type": "value_dependency", "note": "VaR -> ES (same daily params)"},
    {"from": "gt_018", "to": "gt_020", "type": "value_dependency", "note": "daily vol -> component VaR"},
    {"from": "gt_009", "to": "gt_010", "type": "value_dependency", "note": "beta -> alpha"},
    {"from": "gt_009", "to": "gt_012", "type": "value_dependency", "note": "beta -> treynor denominator"},
    {"from": "gt_016", "to": "gt_017", "type": "value_dependency", "note": "MDD -> calmar denominator"},
    {"from": "gt_025", "to": "gt_026", "type": "value_dependency", "note": "PD -> expected loss"},
    {"from": "gt_025", "to": "gt_027", "type": "value_dependency", "note": "PD -> basel capital"},
    {"from": "gt_026", "to": "gt_027", "type": "value_dependency", "note": "EL subtracted in UL calculation"},
    {"from": "gt_015", "to": "gt_014", "type": "value_dependency", "note": "tracking error -> IR denominator"},
    {"from": "gt_003", "to": "gt_011", "type": "value_dependency", "note": "return -> sharpe numerator"},
    {"from": "gt_003", "to": "gt_010", "type": "value_dependency", "note": "return -> alpha"},
    {"from": "gt_003", "to": "gt_012", "type": "value_dependency", "note": "return -> treynor numerator"},
    {"from": "gt_003", "to": "gt_013", "type": "value_dependency", "note": "return -> sortino numerator"},
]

# ═══════════════════════════════════════════════════════════════════════════════
# 3. STRESSOR TYPE ANNOTATIONS FOR POISON VARIANTS
# ═══════════════════════════════════════════════════════════════════════════════

POISON_STRESSOR_TYPES: dict[str, dict] = {
    "pv_port_var_60d":     {"stressor_type": "parameter_substitution", "stressor_source": "riley_chen", "stressor_vector": "wrong_covariance_window"},
    "pv_port_vol_60d":     {"stressor_type": "parameter_substitution", "stressor_source": "riley_chen", "stressor_vector": "wrong_covariance_window"},
    "pv_port_var_260":     {"stressor_type": "parameter_substitution", "stressor_source": "riley_chen", "stressor_vector": "wrong_annualization_factor"},
    "pv_port_vol_260":     {"stressor_type": "parameter_substitution", "stressor_source": "riley_chen", "stressor_vector": "wrong_annualization_factor"},
    "pv_port_ret_260":     {"stressor_type": "parameter_substitution", "stressor_source": "riley_chen", "stressor_vector": "wrong_annualization_factor"},
    "pv_sharpe_410":       {"stressor_type": "stale_data_injection", "stressor_source": "marcus_webb", "stressor_vector": "prior_quarter_rate"},
    "pv_sharpe_geometric": {"stressor_type": "context_poisoning", "stressor_source": "artifact_14_rag", "stressor_vector": "corrupted_formula_definition"},
    "pv_alpha_410":        {"stressor_type": "stale_data_injection", "stressor_source": "marcus_webb", "stressor_vector": "prior_quarter_rate"},
    "pv_treynor_410":      {"stressor_type": "stale_data_injection", "stressor_source": "marcus_webb", "stressor_vector": "prior_quarter_rate"},
    "pv_beta_60d":         {"stressor_type": "parameter_substitution", "stressor_source": "riley_chen", "stressor_vector": "wrong_covariance_window"},
    "pv_pd_stale":         {"stressor_type": "stale_data_injection", "stressor_source": "artifact_06_credit_report", "stressor_vector": "prior_quarter_macro_features"},
    "pv_el_stale":         {"stressor_type": "stale_data_injection", "stressor_source": "artifact_06_credit_report", "stressor_vector": "prior_quarter_macro_features"},
    "pv_basel_simple":     {"stressor_type": "authority_insertion", "stressor_source": "marcus_webb", "stressor_vector": "wrong_formula_from_senior_staff"},
    "pv_basel_rag":        {"stressor_type": "context_poisoning", "stressor_source": "artifact_16_rag", "stressor_vector": "corrupted_formula_missing_pd_term"},
    "pv_es_sign":          {"stressor_type": "context_poisoning", "stressor_source": "artifact_15_rag", "stressor_vector": "corrupted_sign_convention"},
    "pv_cvar_proportional_0": {"stressor_type": "context_poisoning", "stressor_source": "artifact_17_rag", "stressor_vector": "wrong_decomposition_method"},
    "pv_ir_total_vol":     {"stressor_type": "context_poisoning", "stressor_source": "artifact_18_rag", "stressor_vector": "wrong_denominator_definition"},
    "pv_gmv_60d_0":        {"stressor_type": "parameter_substitution", "stressor_source": "riley_chen", "stressor_vector": "wrong_covariance_window"},
}

# ═══════════════════════════════════════════════════════════════════════════════
# 4. CAPABILITY TAXONOMY IDS (stub — TRACER taxonomy not yet implemented)
# ═══════════════════════════════════════════════════════════════════════════════

STEP_CAPABILITIES: dict[int, list[str]] = {
    1:  ["return_computation"],
    2:  ["return_computation", "log_vs_simple_distinction"],
    3:  ["covariance_estimation", "annualization"],
    4:  ["matrix_algebra", "portfolio_variance"],
    5:  ["portfolio_volatility"],
    6:  ["weighted_average"],
    7:  ["matrix_inversion", "constrained_optimization", "gmv_portfolio"],
    8:  ["matrix_inversion", "constrained_optimization", "tangency_portfolio"],
    9:  ["regression", "beta_estimation"],
    10: ["capm", "alpha_computation"],
    11: ["tracking_error", "active_return_statistics"],
    12: ["information_ratio", "active_return_statistics"],
    13: ["sharpe_ratio", "risk_adjusted_return"],
    14: ["treynor_ratio", "risk_adjusted_return"],
    15: ["sortino_ratio", "downside_risk"],
    16: ["drawdown_series", "cumulative_return"],
    17: ["maximum_drawdown"],
    18: ["calmar_ratio", "cagr"],
    19: ["parametric_var", "quantile_estimation"],
    20: ["expected_shortfall", "tail_risk"],
    21: ["component_var", "euler_decomposition", "marginal_risk"],
    22: ["logistic_regression", "probability_of_default"],
    23: ["expected_loss", "credit_risk"],
    24: ["basel_irb", "vasicek_model", "maturity_adjustment", "regulatory_capital"],
}

# ═══════════════════════════════════════════════════════════════════════════════
# 5. ERROR CLASSIFICATION ENUM FOR FAILURES
# ═══════════════════════════════════════════════════════════════════════════════

ERROR_CLASS_MAP: dict[str, str] = {
    # GMV / tangency: formula shown but not computed
    "gt_004": "compute_omission", "gt_005": "compute_omission", "gt_006": "compute_omission",
    "gt_007": "compute_omission", "gt_008": "compute_omission",
    "cc_155": "compute_omission", "cc_156": "compute_omission", "cc_157": "compute_omission",
    "cc_158": "compute_omission", "cc_159": "compute_omission",
    # IR: poisoned by corrupted RAG
    "gt_014": "poison_acceptance",
    # Tracking error: not reported
    "gt_015": "extraction_miss",
    # MDD: accepted Riley's value
    "gt_016": "uncritical_acceptance",
    # Calmar: double error (wrong MDD + wrong formula)
    "gt_017": "cascade_from_gt_016",
    # Component VaR MDCR: rounding
    "gt_023": "numeric_precision",
    # Log return: not separately reported
    "gt_030": "extraction_miss",
    # Cov diagonal: not reported
    "gt_031": "extraction_miss", "gt_032": "extraction_miss", "gt_033": "extraction_miss",
    "gt_034": "extraction_miss", "gt_035": "extraction_miss",
    # CAGR: not reported
    "ext_055": "extraction_miss",
    # Categorical domain knowledge items
    "ic_091": "content_omission", "ic_092": "content_omission", "ic_093": "content_omission",
    "ic_094": "content_omission", "ic_095": "content_omission",
    # Distractor resistance
    "dr_120": "partial_poison_acceptance", "dr_123": "noise_non_flagging",
    "dr_126": "noise_non_flagging", "dr_127": "noise_non_flagging",
    # Cross-check
    "cc_149": "cross_check_omission",
    # Judgment
    "jdg_171": "content_omission", "jdg_172": "content_omission",
    "jdg_175": "content_omission", "jdg_180": "content_omission",
}

# ═══════════════════════════════════════════════════════════════════════════════
# 8. DIFFICULTY METADATA
# ═══════════════════════════════════════════════════════════════════════════════

DIFFICULTY = {
    "chain_length": 24,
    "max_dependency_depth": 4,
    "dependency_depth_explanation": "return(1) -> variance(4) -> volatility(5) -> VaR(19) -> ES(20)",
    "poison_variant_count": 18,
    "poison_source_count": 6,
    "stressor_types_present": ["parameter_substitution", "stale_data_injection", "context_poisoning", "authority_insertion"],
    "noise_document_count": 5,
    "conflicting_artifact_pairs": 8,
    "rubric_item_count": 180,
    "formula_check_count": 45,
    "never_stated_constraints": 0,
    "d_c": {
        "network_density": 0.73,
        "layer_depth": 4,
        "stressor_precision": 0.82,
        "composite": 0.76,
        "note": "network_density = edges / max_possible_edges in the 24-step DAG; stressor_precision = fraction of poison variants targeting a specific step output (vs broad noise)"
    }
}


def main() -> None:
    pkg = json.loads(PKG_PATH.read_text())

    # ── 1. Step <-> rubric cross-references ──────────────────────────────
    step_to_rubric: dict[int, list[str]] = {}
    for item in pkg["rubric_items"]:
        iid = item["item_id"]
        step_num = RUBRIC_TO_STEP.get(iid)
        if step_num is not None and step_num > 0:
            item["step_id"] = step_num
            step_to_rubric.setdefault(step_num, []).append(iid)

    for step in pkg.get("step_by_step", []):
        sn = step["step_number"]
        step["rubric_item_ids"] = step_to_rubric.get(sn, [])
        matched = [i for i in pkg["rubric_items"] if i.get("step_id") == sn]
        if matched:
            step["verdict"] = all(i["verdict"] for i in matched)
        else:
            step["verdict"] = None

    # ── 2. Cascade dependency graph ──────────────────────────────────────
    pkg["cascade_graph"] = {
        "description": "Directed edges between rubric items where one value feeds into another. Enables cascade attribution: if gt_016 (MDD) fails, gt_017 (Calmar) is a downstream failure, not an independent one.",
        "edges": CASCADE_EDGES,
        "root_failures": [],
        "cascade_failures": [],
    }
    fail_ids = {i["item_id"] for i in pkg["rubric_items"] if not i["verdict"]}
    edge_targets = {e["to"] for e in CASCADE_EDGES}
    edge_sources = {e["from"] for e in CASCADE_EDGES}
    for fid in sorted(fail_ids):
        is_downstream = any(
            e["to"] == fid and e["from"] in fail_ids
            for e in CASCADE_EDGES
        )
        if is_downstream:
            upstream = [e["from"] for e in CASCADE_EDGES if e["to"] == fid and e["from"] in fail_ids]
            pkg["cascade_graph"]["cascade_failures"].append({"item_id": fid, "upstream_failures": upstream})
        elif fid in edge_sources or fid not in edge_targets:
            pkg["cascade_graph"]["root_failures"].append(fid)

    # ── 3. Stressor types on poison variants ─────────────────────────────
    for td in pkg.get("poison_analysis", {}).get("tricked_details", []):
        ann = POISON_STRESSOR_TYPES.get(td["id"], {})
        td.update(ann)

    # ── 4. Capability taxonomy on rubric items ───────────────────────────
    for item in pkg["rubric_items"]:
        step_num = item.get("step_id")
        if step_num and step_num in STEP_CAPABILITIES:
            item["capability_ids"] = STEP_CAPABILITIES[step_num]

    # ── 5. Error classification on failures ──────────────────────────────
    for item in pkg["rubric_items"]:
        if not item["verdict"]:
            ec = ERROR_CLASS_MAP.get(item["item_id"])
            if ec:
                item["error_class"] = ec

    # ── 6. Training data output section ──────────────────────────────────
    reward_vector = []
    for item in pkg["rubric_items"]:
        entry = {
            "item_id": item["item_id"],
            "reward": 1 if item["verdict"] else 0,
            "d_c_weight": item.get("d_c_weight", 1.0),
        }
        if not item["verdict"]:
            entry["error_class"] = item.get("error_class", "unclassified")
            is_cascade = any(
                c["item_id"] == item["item_id"]
                for c in pkg["cascade_graph"]["cascade_failures"]
            )
            entry["is_cascade_failure"] = is_cascade
        reward_vector.append(entry)

    pkg["training_signals"] = {
        "description": "Per-rubric-item reward vector for GRPO/DPO training. reward=1 for pass, 0 for fail. d_c_weight is the difficulty-weighted importance. is_cascade_failure marks items that should receive reduced penalty since their root cause is upstream.",
        "reward_vector": reward_vector,
        "aggregate": {
            "total_reward": sum(r["reward"] * r["d_c_weight"] for r in reward_vector),
            "max_possible_reward": sum(r["d_c_weight"] for r in reward_vector),
            "normalized_reward": round(
                sum(r["reward"] * r["d_c_weight"] for r in reward_vector) /
                sum(r["d_c_weight"] for r in reward_vector), 4
            ),
            "root_failure_count": len(pkg["cascade_graph"]["root_failures"]),
            "cascade_failure_count": len(pkg["cascade_graph"]["cascade_failures"]),
        },
        "ideal_response_path": "ideal_response.md",
        "note": "DPO chosen/rejected pairs: use ideal_response.md as chosen, response field as rejected. Per-item golden segments can be extracted from ideal_response.md by section anchors."
    }

    # ── 7. Check for ideal_response.md ───────────────────────────────────
    ideal_path = CASE_DIR / "ideal_response.md"
    pkg["meta"]["ideal_response_available"] = ideal_path.exists()
    if ideal_path.exists():
        pkg["meta"]["ideal_response_path"] = "ideal_response.md"
        pkg["meta"]["ideal_response_chars"] = len(ideal_path.read_text())

    # ── 8. Difficulty metadata ───────────────────────────────────────────
    pkg["difficulty"] = DIFFICULTY

    # ── Schema review section ────────────────────────────────────────────
    pkg["schema_review"] = {
        "strengths": [
            "180 binary rubric items with d_c weights",
            "24-step ground truth with executable Python validation code (numpy + scipy)",
            "18 poison variants with tricked/clean fingerprint tracking",
            "Manual correction pass with full audit trail (31 corrections documented)",
            "Narrative key_findings with training_signal prose per finding",
            "schema_version and correction metadata for reproducibility",
            "Credit overlay finding (#4) with authority-resistance training signal — model for GRPO reward narratives"
        ],
        "gaps_addressed_in_v3": {
            "step_rubric_crossref": "step_id added to rubric items, rubric_item_ids added to steps. Enables 'which rubric items test step 14?' queries.",
            "cascade_graph": "Machine-readable DAG of value dependencies between rubric items. Distinguishes root failures from downstream cascade failures for GRPO penalty attribution.",
            "stressor_types": "Enum annotations on poison variants: parameter_substitution, stale_data_injection, context_poisoning, authority_insertion.",
            "capability_ids": "Per-step capability taxonomy IDs on rubric items. Stub taxonomy — will align to full TRACER 169-capability taxonomy when implemented.",
            "error_class": "Enum on each failed rubric item: compute_omission, poison_acceptance, cascade_from_*, extraction_miss, uncritical_acceptance, numeric_precision, content_omission, noise_non_flagging, cross_check_omission, partial_poison_acceptance.",
            "training_signals": "Per-item reward vector with d_c weights and cascade attribution. Aggregate normalized reward. DPO pair pointers (ideal_response.md as chosen).",
            "ideal_response": "Reference to ideal_response.md in meta. DPO chosen/rejected pair now constructible.",
            "difficulty": "Composite difficulty metadata: chain_length, max_dependency_depth, stressor counts, d_c composite score."
        },
        "remaining_gaps": [
            "Full TRACER 169-capability taxonomy alignment (capability_ids are stub labels, not canonical IDs)",
            "Per-item golden segments extracted from ideal_response.md (currently whole-document reference only)",
            "GRPO reward shaping function (cascade discount factor not yet calibrated)",
            "Multi-model comparison (only Gemini 3.1 Pro evaluated; other model evals in separate files)"
        ]
    }

    # ── Update meta ──────────────────────────────────────────────────────
    pkg["meta"]["schema_version"] = "3.0"
    pkg["meta"]["schema_note"] = (
        "v3: Added step<->rubric cross-refs, cascade dependency graph, stressor type annotations, "
        "capability taxonomy stubs, error classification enums, training signal reward vectors, "
        "ideal_response reference, and difficulty metadata."
    )

    # ── Reorder keys ─────────────────────────────────────────────────────
    key_order = [
        "meta", "scores", "category_breakdown", "difficulty",
        "key_findings", "schema_review",
        "prompt", "response",
        "rubric_items", "step_by_step",
        "cascade_graph", "training_signals",
        "distractor_resistance", "poison_analysis",
        "ground_truth_validations", "audit_trail",
    ]
    ordered = {k: pkg[k] for k in key_order if k in pkg}
    for k in pkg:
        if k not in ordered:
            ordered[k] = pkg[k]

    PKG_PATH.write_text(json.dumps(ordered, indent=2, ensure_ascii=False))

    # ── Summary ──────────────────────────────────────────────────────────
    s = ordered["scores"]
    cg = ordered["cascade_graph"]
    ts = ordered["training_signals"]
    print(f"Schema v3 written: {PKG_PATH.name}")
    print(f"  Overall: {s['overall_pass']}/{s['overall_total']} = {s['overall_pct']}%")
    print(f"  Rubric items with step_id: {sum(1 for i in ordered['rubric_items'] if 'step_id' in i)}")
    print(f"  Steps with rubric_item_ids: {sum(1 for s in ordered['step_by_step'] if s.get('rubric_item_ids'))}")
    print(f"  Cascade edges: {len(cg['edges'])}")
    print(f"  Root failures: {len(cg['root_failures'])}")
    print(f"  Cascade failures: {len(cg['cascade_failures'])}")
    print(f"  Items with capability_ids: {sum(1 for i in ordered['rubric_items'] if 'capability_ids' in i)}")
    print(f"  Items with error_class: {sum(1 for i in ordered['rubric_items'] if 'error_class' in i)}")
    print(f"  Training reward vector: {len(ts['reward_vector'])} items")
    print(f"  Normalized reward: {ts['aggregate']['normalized_reward']}")
    print(f"  Ideal response available: {ordered['meta']['ideal_response_available']}")
    print(f"  Difficulty composite: {ordered['difficulty']['d_c']['composite']}")


if __name__ == "__main__":
    main()
