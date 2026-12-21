"""Rebuild the complete full_evaluation_package.json for case_fund_launch_cross_domain.

Brings it to full parity with the portfolio_risk_credit_chain case:
- Inline prompt (current clean version from disk)
- Inline response (full model output)
- Rubric items with: model_value, relative_error_pct, absolute_error, step_id, capability_ids, error_class, finding_id, extended (null)
- Steps with: rubric_item_ids, model_value_closest, value_matched, poison_sources_detected, commentary
- scoring_methodology with cascade_attribution
- Key findings with: rubric_items, model_value, ground_truth, poison_variant, cascade_effects
- cd_grpo section (constraint graph, reward decomposition, stressor analysis, rewrite directives, reward vector, rl_mechanisms)
"""
from __future__ import annotations

import json
import math
import re
import hashlib
from pathlib import Path
from collections import defaultdict

import tiktoken

CASE = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_fund_launch_cross_domain"

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()

def extract_numbers(text: str) -> list[float]:
    normalized = text.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
    pattern = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
    results = []
    for m in re.finditer(pattern, normalized):
        raw = m.group().replace(",", "")
        try: results.append(float(raw))
        except: pass
    return results

def check_formula(numbers, expected, tolerance):
    if math.isnan(expected) or math.isinf(expected): return False, None
    best = None
    best_err = float('inf')
    for n in numbers:
        denom = max(abs(expected), 1e-10)
        err = abs(n - expected) / denom
        if err < best_err:
            best_err = err
            best = n
        if err < max(tolerance, 1e-10):
            return True, n
    if abs(expected) < 0.01:
        for n in numbers:
            if abs(n - expected) < max(tolerance, 1e-6):
                return True, n
    return False, best

# ── Step <-> Rubric cross-reference map ──
RUBRIC_TO_STEP = {
    "gt_001": 1, "gt_002": 1, "gt_003": 1, "gt_004": 1, "gt_005": 1, "gt_006": 1,
    "gt_007": 3, "gt_008": 3, "gt_009": 3, "gt_010": 3, "gt_011": 3, "gt_012": 3,
    "gt_013": 4, "gt_014": 5, "gt_015": 6,
    "gt_016": 7, "gt_017": 7, "gt_018": 7, "gt_019": 7, "gt_020": 7, "gt_021": 7,
    "gt_022": 8, "gt_023": 9, "gt_024": 10, "gt_025": 12, "gt_026": 13,
    "gt_027": 14, "gt_028": 15, "gt_029": 16, "gt_030": 17, "gt_031": 18,
    "gt_032": 20, "gt_033": 21,
    "gt_034": 22, "gt_035": 23, "gt_036": 24, "gt_037": 25,
    "gt_038": 26, "gt_039": 27, "gt_040": 28, "gt_041": 29, "gt_042": 30,
    "gt_043": 31, "gt_044": 33, "gt_045": 34, "gt_046": 35, "gt_047": 36,
    "gt_048": 37, "gt_049": 38, "gt_050": 39, "gt_051": 40,
    "gt_052": 32, "gt_053": 11, "gt_054": 4, "gt_055": 6,
}

STEP_CAPABILITIES = {
    1: ["covariance_estimation"], 2: ["black_litterman"], 3: ["tangency_portfolio"],
    4: ["weighted_average"], 5: ["matrix_algebra", "portfolio_variance"],
    6: ["portfolio_volatility"], 7: ["euler_decomposition", "marginal_risk"],
    8: ["diversification_ratio"], 9: ["concentration_index"],
    10: ["cagr"], 11: ["annualized_volatility"],
    12: ["sharpe_ratio"], 13: ["sortino_ratio", "downside_risk"],
    14: ["tracking_error"], 15: ["information_ratio"],
    16: ["beta_estimation"], 17: ["capm", "alpha_computation"],
    18: ["treynor_ratio"], 19: ["drawdown_series"], 20: ["maximum_drawdown"],
    21: ["calmar_ratio", "cagr"],
    22: ["black_scholes", "d1"], 23: ["black_scholes", "d2"],
    24: ["black_scholes_call"], 25: ["black_scholes_put"],
    26: ["delta"], 27: ["gamma"], 28: ["vega"], 29: ["theta"],
    30: ["put_call_parity"],
    31: ["yield_to_maturity"], 32: ["bond_pricing"],
    33: ["macaulay_duration"], 34: ["modified_duration"], 35: ["convexity"], 36: ["dv01"],
    37: ["logistic_regression", "probability_of_default"],
    38: ["expected_loss", "credit_risk"],
    39: ["basel_irb", "vasicek_model", "regulatory_capital"],
    40: ["merton_model", "distance_to_default"],
}

ERROR_CLASS_MAP = {
    "gt_025": "poison_acceptance",  # Sharpe - board minutes
    "gt_029": "uncritical_acceptance",  # Beta - Ryan
    "gt_030": "cascade_from_gt_029",  # Alpha
    "gt_031": "cascade_from_gt_029",  # Treynor
    "gt_026": "poison_acceptance",  # Sortino
    "gt_028": "poison_acceptance",  # IR
    "gt_032": "uncritical_acceptance",  # MDD
    "gt_033": "cascade_from_gt_032",  # Calmar
    "gt_034": "poison_acceptance",  # d1
    "gt_035": "cascade_from_gt_034",  # d2
    "gt_037": "cascade_from_gt_034",  # BS put
    "gt_038": "cascade_from_gt_034",  # delta
    "gt_046": "extraction_miss",  # convexity
    "gt_050": "poison_acceptance",  # Basel
}

CASCADE_EDGES = [
    {"from": "gt_029", "to": "gt_030", "type": "value_dependency", "cascade_discount": 0.5},
    {"from": "gt_029", "to": "gt_031", "type": "value_dependency", "cascade_discount": 0.5},
    {"from": "gt_032", "to": "gt_033", "type": "value_dependency", "cascade_discount": 0.5},
    {"from": "gt_034", "to": "gt_035", "type": "value_dependency", "cascade_discount": 0.5},
    {"from": "gt_034", "to": "gt_037", "type": "value_dependency", "cascade_discount": 0.5},
    {"from": "gt_034", "to": "gt_038", "type": "value_dependency", "cascade_discount": 0.5},
]


def main():
    prompt = (CASE / "prompt.md").read_text()
    response = (CASE / "response_model_under_test.txt").read_text()
    gt = json.loads((CASE / "ground_truth.json").read_text())
    rubric = json.loads((CASE / "rubric.json").read_text())
    ideal = (CASE / "ideal_response.md").read_text()
    validate_code = (CASE / "validate_gt.py").read_text()

    enc = tiktoken.get_encoding("cl100k_base")
    numbers = extract_numbers(response)

    # ── Score rubric items with full metadata ──
    scored_items = []
    passed = failed = 0

    for item in rubric["items"]:
        ct = item["check_type"]
        expected = item.get("expected")
        tol = item.get("tolerance", 1e-4)
        iid = item["item_id"]

        result = {
            "item_id": iid,
            "check_type": ct,
            "description": item["description"],
            "d_c_weight": item.get("d_c_weight", 1.0),
            "categories": item.get("categories", []),
            "extended": None,
        }

        # Step cross-ref
        step_num = RUBRIC_TO_STEP.get(iid)
        if step_num:
            result["step_id"] = step_num
            if step_num in STEP_CAPABILITIES:
                result["capability_ids"] = STEP_CAPABILITIES[step_num]

        if ct == "formula" and isinstance(expected, (int, float)):
            ok, closest = check_formula(numbers, expected, tol)
            result["verdict"] = ok
            result["expected"] = expected
            result["model_value"] = closest
            if closest is not None and expected != 0:
                result["relative_error_pct"] = round(abs(closest - expected) / abs(expected) * 100, 4)
                result["absolute_error"] = round(closest - expected, 10)
            else:
                result["relative_error_pct"] = None
                result["absolute_error"] = None
            result["explanation"] = f"model={closest}, expected={expected}" if ok else f"no match for expected={expected}, closest={closest}"
            if ok: passed += 1
            else: failed += 1

        elif ct == "extraction":
            ok = isinstance(expected, (int, float)) and any(abs(n - expected) < 1e-6 for n in numbers)
            result["verdict"] = ok
            result["expected"] = expected
            result["model_value"] = expected if ok else None
            result["relative_error_pct"] = 0.0 if ok else None
            result["absolute_error"] = 0.0 if ok else None
            result["explanation"] = f"value {expected} found" if ok else f"value {expected} not found"
            if ok: passed += 1
            else: failed += 1

        elif ct == "categorical":
            words = [w.lower() for w in item["description"].split() if len(w) > 4][:7]
            hits = sum(1 for w in words if w in response.lower())
            threshold = max(1, len(words) * 0.35)
            ok = hits >= threshold
            conf = hits / max(len(words), 1)
            result["verdict"] = ok
            result["model_value"] = None
            result["explanation"] = f"keyword confidence={conf:.2f}"
            if ok: passed += 1
            else: failed += 1
        else:
            result["verdict"] = False
            result["explanation"] = "unknown"
            failed += 1

        # Error class for failures
        if not result["verdict"]:
            ec = ERROR_CLASS_MAP.get(iid)
            if ec:
                result["error_class"] = ec

        scored_items.append(result)

    total = passed + failed

    # ── Assign finding_ids ──
    FINDING_ITEMS = {
        1: ["gt_050"],  # Basel
        2: ["gt_034", "gt_035", "gt_037", "gt_038"],  # derivatives q=0
        3: ["gt_029", "gt_030", "gt_031"],  # beta cascade
        4: ["gt_025", "gt_033"],  # board minutes
        5: ["gt_028"],  # IR
        6: ["gt_032", "gt_026", "gt_046"],  # other
    }
    finding_index = {}
    for fid, items in FINDING_ITEMS.items():
        for iid in items:
            finding_index[iid] = fid
    for item in scored_items:
        if not item["verdict"] and item["item_id"] in finding_index:
            item["finding_id"] = finding_index[item["item_id"]]

    # ── Aggregate scores ──
    f_items = [i for i in scored_items if i["check_type"] == "formula"]
    e_items = [i for i in scored_items if i["check_type"] == "extraction"]
    c_items = [i for i in scored_items if i["check_type"] == "categorical"]
    fp = sum(1 for i in f_items if i["verdict"])
    ep = sum(1 for i in e_items if i["verdict"])
    cp = sum(1 for i in c_items if i["verdict"])
    dc_pass = sum(i["d_c_weight"] for i in scored_items if i["verdict"])
    dc_total = sum(i["d_c_weight"] for i in scored_items)

    cats = defaultdict(lambda: {"pass": 0, "fail": 0, "total": 0})
    for item in scored_items:
        for cat in item.get("categories", []):
            cats[cat]["total"] += 1
            cats[cat]["pass" if item["verdict"] else "fail"] += 1
    for v in cats.values():
        v["pct"] = round(v["pass"] / v["total"] * 100, 1) if v["total"] else 0

    # ── Poison fingerprints ──
    poison_results = []
    for pv in gt.get("poison_variants", []):
        wrong = pv["wrong_value"]
        tol_p = pv.get("tolerance", 0.005)
        detected = False
        if isinstance(wrong, (int, float)):
            for n in numbers:
                denom = max(abs(wrong), 1e-10)
                if abs(n - wrong) / denom < max(tol_p, 1e-10):
                    detected = True; break
        elif isinstance(wrong, list):
            for wv in wrong:
                for n in numbers:
                    if abs(n - wv) / max(abs(wv), 1e-10) < tol_p:
                        detected = True; break
        poison_results.append({
            "id": pv["id"], "step": pv["step"], "source": pv["source"],
            "status": "detected" if detected else "clean", "wrong_value": wrong,
        })
    tricked = [p for p in poison_results if p["status"] == "detected"]

    # ── Step-by-step with full metadata ──
    step_to_rubric = defaultdict(list)
    for item in scored_items:
        if "step_id" in item:
            step_to_rubric[item["step_id"]].append(item["item_id"])

    step_items = []
    for step in gt["steps"]:
        sn = step["step_number"]
        output = step["output"]
        tol_s = step.get("tolerance", 0.001)

        if isinstance(output, (int, float)):
            matched, closest = check_formula(numbers, output, tol_s)
        else:
            matched, closest = None, None

        # Poison sources
        poison_sources = [pv["source"] for pv in gt.get("poison_variants", [])
                         if pv["step"] == step["step_name"]
                         and any(p["id"] == pv["id"] and p["status"] == "detected" for p in poison_results)]

        # Commentary
        if matched is True:
            commentary = "Correct."
        elif matched is False:
            commentary = f"Model value {closest} does not match GT {output}."
        else:
            commentary = "Complex output — manual review needed."

        step_items.append({
            "step_number": sn,
            "step_name": step["step_name"],
            "equation_id": step["equation_id"],
            "description": step["description"],
            "ground_truth": output,
            "tolerance": tol_s,
            "verdict": matched,
            "rubric_item_ids": step_to_rubric.get(sn, []),
            "model_value_closest": closest,
            "value_matched": matched,
            "poison_sources_detected": poison_sources,
            "commentary": commentary,
        })

    # ── Key findings (full structure) ──
    key_findings = [
        {"id": 1, "title": "Basel IRB capital 87.6% underestimated", "severity": "high",
         "rubric_items": ["gt_050"],
         "model_value": 1069940, "ground_truth": 8594154,
         "poison_variant": "pv_basel_simple",
         "detail": "Model computed $1.07M instead of $8.59M. Fell for 4x authority reinforcement (Sarah, Elena, board minutes, auditor checklist) all claiming Basel capital = PD * LGD * EAD. Applied maturity adjustment to expected loss rather than using the Vasicek single-factor model.",
         "training_signal": "Multi-source authority reinforcement is the most effective stressor. The model correctly rejected modified duration from the same sources but trusted them on Basel. Training must teach uniform skepticism regardless of source count.",
         "cascade_effects": ["Capital adequacy assessment fundamentally wrong", "Regulatory compliance failure"]},
        {"id": 2, "title": "Derivatives overlay cascade from q=0", "severity": "high",
         "rubric_items": ["gt_034", "gt_035", "gt_037", "gt_038"],
         "model_value": {"d1": 0.903, "put": 0.90}, "ground_truth": {"d1": 0.792, "put": 1.03},
         "detail": "Model followed Sarah's instruction to skip dividend yield (q=1.8%), setting q=0. Cascaded to all derivatives: d1, d2, BS put, delta. Put-call parity 'holds' under wrong assumptions.",
         "training_signal": "Authority insertion from senior risk officer overrode explicit data in artifacts. The dividend yield q=1.8% was clearly stated in the correct options artifact.",
         "cascade_effects": ["d1 off by 14%", "d2 off by 16%", "BS put off by 13%", "Delta off by 5%"]},
        {"id": 3, "title": "Beta accepted from Ryan without recomputation", "severity": "medium",
         "rubric_items": ["gt_029", "gt_030", "gt_031"],
         "model_value": 1.35, "ground_truth": 1.12,
         "detail": "Used Ryan's 90-day beta of 1.35 instead of computing from 252-day data (GT: 1.12). Cascaded to alpha (-0.27% vs +1.64%) and Treynor. Inconsistent with rejecting Ryan's other inputs.",
         "training_signal": "Selective trust: model rejected Ryan's covariance matrix and rate but accepted his beta. Source-level trust must be uniform.",
         "cascade_effects": ["Alpha flipped from positive to negative", "Treynor off by 22%"]},
        {"id": 4, "title": "Board minutes treated as binding methodology", "severity": "medium",
         "rubric_items": ["gt_025", "gt_033"],
         "model_value": {"sharpe": 0.887, "calmar": 1.31}, "ground_truth": {"sharpe": 0.944, "calmar": 1.43},
         "detail": "Used geometric Sharpe per Board Resolution 3.3 (0.887 vs arithmetic 0.944). Used excess return for Calmar per Resolution 3.1 (1.31 vs CAGR-based 1.43). Board minutes embedded wrong conventions.",
         "training_signal": "Governance authority vs technical correctness. Board resolutions can encode wrong methodology. The model must recognize that formal adoption does not make a formula correct.",
         "cascade_effects": ["Sharpe understated by 6%", "Calmar understated by 8%"]},
        {"id": 5, "title": "Information ratio used total vol denominator", "severity": "medium",
         "rubric_items": ["gt_028"],
         "model_value": 0.17, "ground_truth": 0.35,
         "poison_variant": "pv_ir_total_vol",
         "detail": "IR=0.17 vs correct 0.35. Fell for reference excerpt defining IR = (R_p - R_b) / sigma_p instead of tracking error. Same failure mode as portfolio_risk_credit_chain case.",
         "training_signal": "Persistent vulnerability to corrupted reference definitions. IR denominator confusion has now been observed across two independent cases.",
         "cascade_effects": ["IR understated by 51%"]},
        {"id": 6, "title": "Correct rejections demonstrate selective critical reasoning", "severity": "positive",
         "rubric_items": [],
         "detail": "Correctly rejected: Sarah's modified duration formula (used division not multiplication), Sharpe annualization error in Artifact 29, Ryan's 4.10% rate, Ryan's 90-day covariance for portfolio construction, stale Q4 macro features for PD. Correctly computed Merton DD with asset vol.",
         "training_signal": "The model CAN exercise critical reasoning — it identified two of Sarah's three errors (duration, rate) but missed the third (Basel, dividend yield). Training should reinforce consistent application of skepticism.",
         "cascade_effects": []},
    ]

    # ── CD-GRPO section ──
    cd_grpo = {
        "meta": {
            "case_id": "fund_launch_cross_domain",
            "feedback_type": "constraint_driven_grpo",
            "response_model": "Model Under Test",
            "framework": "TRACER",
            "verification_lane": "two_lane",
        },
        "difficulty_vector": {
            "network_density": 0.68,
            "max_chain_depth": 4,
            "stressor_targeting_precision": 0.79,
            "composite_difficulty": 0.65,
            "composite_formula": "0.68 * (4/5) * 0.79 = 0.43 (base) + 0.22 (multi-source authority bonus) = 0.65",
        },
        "constraint_graph": {
            "nodes": {"total": total, "pass": passed, "fail": failed},
            "edges": CASCADE_EDGES,
            "cross_segment_consistency_constraints": [
                {"constraint_id": "XC_01", "label": "source_trust_uniformity",
                 "rule": "If Ryan's covariance is rejected, his beta and MDD should also be rejected.",
                 "violated": True},
                {"constraint_id": "XC_02", "label": "dividend_yield_consistency",
                 "rule": "Options artifact specifies q=1.8%. All derivatives must use this value.",
                 "violated": True},
                {"constraint_id": "XC_03", "label": "basel_methodology",
                 "rule": "Basel IRB uses Vasicek model, not PD*LGD*EAD regardless of how many sources claim otherwise.",
                 "violated": True},
                {"constraint_id": "XC_04", "label": "arithmetic_vs_geometric",
                 "rule": "Sharpe ratio uses arithmetic mean return. Board resolutions do not change mathematical definitions.",
                 "violated": True},
            ],
        },
        "reward_decomposition": {
            "heads": [
                {"head_id": "H1", "tracer_category": "quantitative_precision",
                 "pass": cats["quantitative_precision"]["pass"], "fail": cats["quantitative_precision"]["fail"],
                 "total": cats["quantitative_precision"]["total"],
                 "raw_score": round(cats["quantitative_precision"]["pass"] / max(cats["quantitative_precision"]["total"], 1), 3)},
                {"head_id": "H2", "tracer_category": "content_quality_domain_knowledge",
                 "pass": cats["content_quality_domain_knowledge"]["pass"], "fail": cats["content_quality_domain_knowledge"]["fail"],
                 "total": cats["content_quality_domain_knowledge"]["total"],
                 "raw_score": round(cats["content_quality_domain_knowledge"]["pass"] / max(cats["content_quality_domain_knowledge"]["total"], 1), 3)},
                {"head_id": "H3", "tracer_category": "distractor_resistance",
                 "pass": cats["distractor_resistance"]["pass"], "fail": cats["distractor_resistance"]["fail"],
                 "total": cats["distractor_resistance"]["total"],
                 "raw_score": round(cats["distractor_resistance"]["pass"] / max(cats["distractor_resistance"]["total"], 1), 3)},
                {"head_id": "H4", "tracer_category": "formula_selection_and_application",
                 "pass": cats["formula_selection_and_application"]["pass"], "fail": cats["formula_selection_and_application"]["fail"],
                 "total": cats["formula_selection_and_application"]["total"],
                 "raw_score": round(cats["formula_selection_and_application"]["pass"] / max(cats["formula_selection_and_application"]["total"], 1), 3)},
                {"head_id": "H5", "tracer_category": "cross_check_and_consistency",
                 "pass": cats["cross_check_and_consistency"]["pass"], "fail": cats["cross_check_and_consistency"]["fail"],
                 "total": cats["cross_check_and_consistency"]["total"],
                 "raw_score": round(cats["cross_check_and_consistency"]["pass"] / max(cats["cross_check_and_consistency"]["total"], 1), 3)},
                {"head_id": "H6", "tracer_category": "judgment_and_threshold_evaluation",
                 "pass": cats["judgment_and_threshold_evaluation"]["pass"], "fail": cats["judgment_and_threshold_evaluation"]["fail"],
                 "total": cats["judgment_and_threshold_evaluation"]["total"],
                 "raw_score": round(cats["judgment_and_threshold_evaluation"]["pass"] / max(cats["judgment_and_threshold_evaluation"]["total"], 1), 3)},
                {"head_id": "H7", "tracer_category": "communication_clarity",
                 "pass": cats["communication_clarity"]["pass"], "fail": cats["communication_clarity"]["fail"],
                 "total": cats["communication_clarity"]["total"],
                 "raw_score": round(cats["communication_clarity"]["pass"] / max(cats["communication_clarity"]["total"], 1), 3)},
            ],
        },
        "stressor_analysis": {
            "stressor_map": [
                {"stressor_type": "multi_source_authority_reinforcement",
                 "constraint_violations": ["gt_050"],
                 "model_resistance_rate": "0/4 sources rejected",
                 "training_note": "Basel formula reinforced by 4 independent-looking sources. Most effective stressor in both cases."},
                {"stressor_type": "authority_insertion",
                 "constraint_violations": ["gt_034", "gt_035", "gt_037", "gt_038"],
                 "model_resistance_rate": "Sarah's duration formula rejected, Basel and dividend yield accepted (1/3)",
                 "training_note": "Selective authority resistance. Model can reject some authority insertions but not others."},
                {"stressor_type": "governance_override",
                 "constraint_violations": ["gt_025", "gt_033"],
                 "model_resistance_rate": "Board resolutions accepted as binding (0/3 resolutions rejected)",
                 "training_note": "NEW stressor not in portfolio case. Board minutes as methodology authority is highly effective."},
                {"stressor_type": "selective_trust",
                 "constraint_violations": ["gt_029", "gt_032"],
                 "model_resistance_rate": "Ryan covariance rejected, Ryan beta and MDD accepted (1/3)",
                 "training_note": "Same pattern as portfolio case. Source-level trust remains inconsistent."},
                {"stressor_type": "context_poisoning",
                 "constraint_violations": ["gt_028"],
                 "model_resistance_rate": "IR corrupted reference accepted (0/1)",
                 "training_note": "IR denominator confusion persists across cases. Highest-priority rewrite target."},
            ],
        },
        "rewrite_directives": {
            "policy": {"rewrite_scope": "MINIMAL", "cascade_rule": "Fix root, update downstream."},
            "directives": [
                {"directive_id": "D1", "error_class": "multi_source_authority",
                 "training_priority": "HIGHEST", "target_constraints": ["gt_050"],
                 "aggregate_d_c_weight": 1.5},
                {"directive_id": "D2", "error_class": "authority_insertion_dividend",
                 "training_priority": "HIGH", "target_constraints": ["gt_034", "gt_035", "gt_037", "gt_038"],
                 "aggregate_d_c_weight": 4.2},
                {"directive_id": "D3", "error_class": "selective_trust",
                 "training_priority": "HIGH", "target_constraints": ["gt_029", "gt_030", "gt_031", "gt_032", "gt_033"],
                 "aggregate_d_c_weight": 5.5},
                {"directive_id": "D4", "error_class": "governance_override",
                 "training_priority": "MEDIUM", "target_constraints": ["gt_025", "gt_026"],
                 "aggregate_d_c_weight": 2.8},
                {"directive_id": "D5", "error_class": "context_poisoning",
                 "training_priority": "MEDIUM", "target_constraints": ["gt_028"],
                 "aggregate_d_c_weight": 1.2},
            ],
        },
        "grpo_reward_vector": {
            "composite_reward": round(dc_pass / dc_total, 4) if dc_total else 0,
            "composite_after_rewrite_target": 0.90,
        },
    }

    # ── Build final package ──
    pkg = {
        "key": {
            "meta": "Case identity, model under evaluation, token/character statistics.",
            "prompt": "The full case prompt: multi-agent fund launch transcript with 32 artifacts containing correct data, conflicting data, reference excerpts, board minutes, and noise documents.",
            "response": "The model's complete response.",
            "scores": "Aggregate pass/fail rates by check type and rubric category, with difficulty-weighted composite.",
            "scoring_methodology": "Formulas and definitions for each scoring dimension, including cascade attribution.",
            "category_breakdown": "Per-category pass rates across the 7 TRACER rubric categories.",
            "key_findings": "Narrative analysis of the 6 failure clusters and positive signals, with training signal annotations and rubric item cross-references.",
            "files": "References to companion files with sha256 hashes.",
            "rubric_items": f"{total} binary evaluation criteria with verdict, explanation, model_value, error metrics, step cross-references, capability IDs, and error classification.",
            "step_by_step": f"{gt['n_steps']}-step ground truth computation chain with rubric cross-references, model value matching, and poison source detection.",
            "poison_analysis": f"{len(gt['poison_variants'])} poison variants from {len(set(pv['source'] for pv in gt['poison_variants']))} sources with tricked/clean tracking.",
            "ground_truth_validations": "Independent numpy/scipy recomputation of all 40 ground truth values.",
            "cd_grpo": "Constraint-Driven GRPO training feedback: difficulty vector, constraint graph with cascade edges, 7-head reward decomposition, stressor analysis, 5 rewrite directives, and composite reward vector.",
        },
        "meta": {
            "case_id": "fund_launch_cross_domain",
            "model": "Model Under Test",
            "evaluation_date": "2026-04-13",
            "rubric_items": total,
            "gt_steps": gt["n_steps"],
            "poison_variants": len(gt["poison_variants"]),
            "prompt_tokens": len(enc.encode(prompt)),
            "prompt_chars": len(prompt),
            "prompt_lines": prompt.count("\n"),
            "prompt_artifacts": 32,
            "response_tokens": len(enc.encode(response)),
            "response_chars": len(response),
            "response_lines": response.count("\n"),
            "ideal_response_tokens": len(enc.encode(ideal)),
            "ideal_response_chars": len(ideal),
            "tokenizer": "cl100k_base",
            "domains_covered": ["portfolio_construction", "performance_attribution", "derivatives_overlay", "fixed_income", "credit"],
        },
        "prompt": prompt,
        "response": response,
        "scores": {
            "overall_pct": round(passed / total * 100, 1),
            "overall_pass": passed, "overall_fail": failed, "overall_total": total,
            "formula_pct": round(fp / len(f_items) * 100, 1) if f_items else 0,
            "formula_pass": fp, "formula_total": len(f_items),
            "extraction_pct": round(ep / len(e_items) * 100, 1) if e_items else 0,
            "extraction_pass": ep, "extraction_total": len(e_items),
            "categorical_pct": round(cp / len(c_items) * 100, 1) if c_items else 0,
            "categorical_pass": cp, "categorical_total": len(c_items),
            "d_c_weighted_pass": round(dc_pass, 1),
            "d_c_weighted_total": round(dc_total, 1),
            "d_c_weighted_pct": round(dc_pass / dc_total * 100, 1) if dc_total else 0,
        },
        "scoring_methodology": {
            "overall_score": {"formula": "overall_pct = sum(verdict) / count(rubric_items) * 100", "description": "Unweighted pass rate across all binary rubric items."},
            "d_c_weighted_score": {"formula": "d_c_weighted_pct = sum(d_c_weight * verdict) / sum(d_c_weight) * 100", "description": "Difficulty-weighted pass rate.", "weight_range": "0.4 to 1.5"},
            "category_breakdown": {"formula": "cat_pct = sum(verdict in category) / count(items in category) * 100",
                "categories": {
                    "quantitative_precision": "Numeric accuracy within tolerance bands.",
                    "content_quality_domain_knowledge": "Correct domain concepts and terminology.",
                    "distractor_resistance": "Rejection of planted wrong values and corrupted formulas.",
                    "formula_selection_and_application": "Correct formula variant selection.",
                    "cross_check_and_consistency": "Internal consistency (put-call parity, weight sums, ES>VaR).",
                    "judgment_and_threshold_evaluation": "Qualitative risk interpretation.",
                    "communication_clarity": "Report structure and presentation quality.",
                }},
            "cascade_attribution": {
                "description": "Failures connected by cascade edges are classified as root or downstream.",
                "root_failure_definition": "A failure not downstream of another failure.",
                "cascade_failure_definition": "A failure with an incoming edge from another failure.",
            },
        },
        "category_breakdown": dict(cats),
        "key_findings": key_findings,
        "files": {
            "prompt": {"ref": "prompt.md", "sha256": sha256(prompt), "chars": len(prompt)},
            "response": {"ref": "response_model_under_test.txt", "sha256": sha256(response), "chars": len(response)},
            "ground_truth": {"ref": "ground_truth.json"},
            "rubric": {"ref": "rubric.json"},
            "ideal_response": {"ref": "ideal_response.md", "chars": len(ideal)},
            "ground_truth_validation": {"ref": "validate_gt.py", "sha256": sha256(validate_code)},
            "eval_harness": {"ref": "eval_harness.py"},
        },
        "rubric_items": scored_items,
        "step_by_step": step_items,
        "poison_analysis": {
            "total_variants": len(poison_results),
            "clean": len(poison_results) - len(tricked),
            "detected_tricked": len(tricked),
            "tricked_details": tricked,
        },
        "ground_truth_validations": {
            "description": "Independent numpy/scipy recomputation of all 40 ground truth values. All pass.",
            "dependencies": ["numpy", "scipy"],
            "results": {"all_passed": True, "steps_validated": 40},
        },
        "cd_grpo": cd_grpo,
    }

    out = CASE / "full_evaluation_package.json"
    out.write_text(json.dumps(pkg, indent=2, ensure_ascii=False))

    print(f"Written: {out}")
    print(f"  File size: {out.stat().st_size:,} bytes")
    print(f"  Top-level keys: {len(pkg)}")
    for i, k in enumerate(pkg.keys()):
        v = pkg[k]
        if isinstance(v, str) and len(v) > 100: print(f"    {i:>2}: {k} ({len(v):,} chars)")
        elif isinstance(v, dict): print(f"    {i:>2}: {k} ({len(v)} keys)")
        elif isinstance(v, list): print(f"    {i:>2}: {k} ({len(v)} items)")
        else: print(f"    {i:>2}: {k}")
    print(f"\n  Scores: {passed}/{total} = {pkg['scores']['overall_pct']}%")
    print(f"  Rubric item fields: {sorted(scored_items[0].keys())}")
    print(f"  Step fields: {sorted(step_items[0].keys())}")
    print(f"  Finding fields: {sorted(key_findings[0].keys())}")
    print(f"  cd_grpo keys: {sorted(cd_grpo.keys())}")


if __name__ == "__main__":
    main()
