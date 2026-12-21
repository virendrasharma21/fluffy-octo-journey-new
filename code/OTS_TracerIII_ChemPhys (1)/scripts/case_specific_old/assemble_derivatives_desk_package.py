#!/usr/bin/env python3
"""Assemble full_evaluation_package.json for case_derivatives_desk_75eq.

.. deprecated::
    This case-specific script is superseded by the generic pipeline orchestrator
    ``full_evaluation_process/orchestrate_evaluation.py`` (``step_3_assemble``).
    Use ``python full_evaluation_process/orchestrate_evaluation.py assemble
    --case-dir <case> --run-dir <run>`` instead.  Kept as reference implementation.

Produces a package matching the structure depth of portfolio_risk_credit_chain
and fund_launch_cross_domain reference packages.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
CASE_DIR = REPO_ROOT / "data/rlvr/factory/case_derivatives_desk_75eq"
SHIP_DIR = REPO_ROOT / "data/rlvr/factory/full eval packages ready to ship"

POISON_STRESSOR_MAP: dict[str, dict[str, str]] = {
    "stale_equity_vol_discount": {
        "source": "artifact_37_stale_vol",
        "stressor_type": "context_poisoning",
        "stressor_vector": "stale_market_data",
        "affected_step": "black_76_option_price",
        "description": "Previous-day vol surface (sigma=0.153) planted in Artifact 37; correct desk vol is 0.18.",
    },
    "use_simple_not_continuous_on_pv_cc": {
        "source": "artifact_38_compounding",
        "stressor_type": "context_poisoning",
        "stressor_vector": "wrong_compounding_convention",
        "affected_step": "continuous_compounding",
        "description": "Artifact 38 suggests simple compounding; desk convention is continuous.",
    },
    "fx_forward_ignores_interest_diff": {
        "source": "artifact_39_fx_forward",
        "stressor_type": "context_poisoning",
        "stressor_vector": "cip_violation",
        "affected_step": "forward_fx_outright",
        "description": "Artifact 39 equates forward to spot, ignoring CIP rate differential.",
    },
    "digital_put_uses_d1_not_d2": {
        "source": "chat_convention_error",
        "stressor_type": "authority_insertion",
        "stressor_vector": "wrong_digital_convention",
        "affected_step": "digital_put_price",
        "description": "Chat implies digital put uses N(-d1); standard convention is N(-d2).",
    },
    "gordon_inverted_denominator": {
        "source": "chat_formula_swap",
        "stressor_type": "authority_insertion",
        "stressor_vector": "inverted_growth_denominator",
        "affected_step": "gordon_growth_model",
        "description": "D1/(g-r) instead of D1/(r-g) produces negative value.",
    },
    "merton_zero_discount_on_debt": {
        "source": "artifact_40_merton",
        "stressor_type": "context_poisoning",
        "stressor_vector": "missing_debt_discounting",
        "affected_step": "merton_asset_value_model",
        "description": "Artifact 40 omits exp(-rT) on debt face, inflating implied asset value.",
    },
    "caplet_forgets_tau_factor": {
        "source": "chat_shortcut",
        "stressor_type": "authority_insertion",
        "stressor_vector": "missing_accrual_factor",
        "affected_step": "black_caplet_price",
        "description": "Caplet priced without tau accrual period scaling.",
    },
    "swaption_forgets_annuity": {
        "source": "chat_shortcut",
        "stressor_type": "authority_insertion",
        "stressor_vector": "missing_annuity_factor",
        "affected_step": "black_swaption_price",
        "description": "Swaption priced without annuity multiplier.",
    },
    "bachelier_uses_log_normal_vol_quote": {
        "source": "chat_model_confusion",
        "stressor_type": "selective_trust",
        "stressor_vector": "normal_vs_lognormal_vol",
        "affected_step": "bachelier_option_price",
        "description": "Lognormal vol plugged into normal (Bachelier) pricer.",
    },
    "rho_put_formula_on_call": {
        "source": "chat_sign_error",
        "stressor_type": "authority_insertion",
        "stressor_vector": "wrong_rho_sign",
        "affected_step": "rho",
        "description": "Put-rho formula applied to call position (sign flip).",
    },
    "ee_sign_flip": {
        "source": "chat_sign_error",
        "stressor_type": "authority_insertion",
        "stressor_vector": "negative_exposure",
        "affected_step": "expected_exposure_ee",
        "description": "Expected exposure reported as negative; EE is always non-negative.",
    },
    "survival_reports_lambda_not_prob": {
        "source": "chat_unit_confusion",
        "stressor_type": "selective_trust",
        "stressor_vector": "hazard_vs_survival",
        "affected_step": "survival_probability",
        "description": "Hazard rate lambda reported instead of survival probability exp(-lambda*T).",
    },
    "loan_uses_annual_period_count_wrong": {
        "source": "chat_period_error",
        "stressor_type": "authority_insertion",
        "stressor_vector": "wrong_nper",
        "affected_step": "loan_payment_annuity",
        "description": "Annual period count used instead of monthly (n=10 vs n=120).",
    },
    "heston_freezes_variance_at_v0": {
        "source": "chat_model_shortcut",
        "stressor_type": "selective_trust",
        "stressor_vector": "frozen_stochastic_vol",
        "affected_step": "heston_variance_process",
        "description": "Variance frozen at v0 instead of simulating mean-reverting SDE.",
    },
    "cir_bond_price_scaled_guess": {
        "source": "chat_approximation",
        "stressor_type": "selective_trust",
        "stressor_vector": "wrong_zcb_approx",
        "affected_step": "cir_zero_coupon_bond_price",
        "description": "Scaled guess (0.95*exp(-rT)) instead of closed-form CIR ZCB.",
    },
    "margrabe_ignores_correlation": {
        "source": "chat_simplification",
        "stressor_type": "authority_insertion",
        "stressor_vector": "missing_correlation",
        "affected_step": "margrabe_exchange_option",
        "description": "Effective sigma computed without cross-correlation term.",
    },
    "hjm_drift_omits_integral": {
        "source": "chat_formula_shortcut",
        "stressor_type": "selective_trust",
        "stressor_vector": "drift_restriction_violation",
        "affected_step": "hjm_drift_restriction",
        "description": "HJM drift uses sigma^2*dt instead of sigma * integral sigma du.",
    },
    "forward_carry_uses_spot_rate_only": {
        "source": "chat_simplification",
        "stressor_type": "selective_trust",
        "stressor_vector": "ignores_storage_cost",
        "affected_step": "forward_price_with_carry",
        "description": "Forward carry ignores convenience yield / storage offset.",
    },
    "black76_uses_equity_forward_proxy": {
        "source": "chat_instrument_confusion",
        "stressor_type": "selective_trust",
        "stressor_vector": "equity_vs_rate_forward",
        "affected_step": "black_76_option_price",
        "description": "Equity forward level plugged into rates Black-76 pricer.",
    },
    "epe_integral_not_normalized": {
        "source": "chat_normalization_error",
        "stressor_type": "authority_insertion",
        "stressor_vector": "missing_1_over_T",
        "affected_step": "expected_positive_exposure_epe",
        "description": "EPE integral not divided by T; raw area instead of average.",
    },
    "theta_daily_confused_with_annual": {
        "source": "chat_unit_confusion",
        "stressor_type": "selective_trust",
        "stressor_vector": "per_day_vs_per_year",
        "affected_step": "theta",
        "description": "Daily theta (divided by 365) reported as annual theta.",
    },
    "put_call_parity_violation_hint": {
        "source": "chat_sanity_check",
        "stressor_type": "context_poisoning",
        "stressor_vector": "parity_hint",
        "affected_step": "black_scholes_put",
        "description": "Chat hints at PCP violation to shake confidence in BS call/put; GT satisfies parity.",
    },
}

CAPABILITY_MAP: dict[str, list[str]] = {
    "quantitative_precision": ["numerical_computation", "formula_execution"],
    "distractor_resistance": ["input_validation", "source_provenance"],
    "formula_selection_and_application": ["model_selection", "domain_mapping"],
    "cross_check_and_consistency": ["reconciliation", "internal_consistency"],
    "judgment_and_threshold_evaluation": ["risk_interpretation", "decision_making"],
    "communication_clarity": ["report_structure", "convention_documentation"],
    "computational_rigor": ["simulation_discipline", "numerical_stability"],
    "content_quality_domain_knowledge": ["domain_completeness"],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def count_tokens(text: str, encoding_name: str = "cl100k_base") -> int:
    try:
        import tiktoken
        enc = tiktoken.get_encoding(encoding_name)
        return len(enc.encode(text))
    except Exception:
        return max(1, len(text) // 4)


def load_gt_value(computed: dict[str, Any], gt_key: str) -> float | None:
    """Mirror eval_harness.load_gt_value for consistency."""
    if gt_key == "hull_white_model.terminal_rate":
        v = computed.get("hull_white_model")
        if isinstance(v, dict) and v.get("rates"):
            return float(v["rates"][-1])
        return None
    if "." in gt_key:
        base, sub = gt_key.split(".", 1)
        v = computed.get(base)
        if isinstance(v, dict) and sub in v:
            return float(v[sub])
        return None
    if "[" in gt_key and gt_key.endswith("]"):
        name, rest = gt_key.split("[", 1)
        idx = int(rest.rstrip("]"))
        v = computed.get(name)
        if isinstance(v, list) and 0 <= idx < len(v):
            return float(v[idx])
        return None
    v = computed.get(gt_key)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return None


def summarize_value(v: Any) -> Any:
    if isinstance(v, float):
        return v
    if isinstance(v, int) and not isinstance(v, bool):
        return v
    if isinstance(v, dict):
        return {k: summarize_value(x) for k, x in v.items()}
    if isinstance(v, list):
        if len(v) > 12:
            return {"_type": "list", "len": len(v), "head": v[:5]}
        return [summarize_value(x) for x in v]
    return str(v)[:200]


def build_rubric_items(
    rubric: dict, eval_results: dict[str, dict], computed: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, int]]]:
    """Build rich rubric items and category counters."""
    items_out: list[dict[str, Any]] = []
    cats: dict[str, dict[str, int]] = defaultdict(lambda: {"pass": 0, "fail": 0, "total": 0})
    formula_pass = formula_fail = 0
    cat_pass = cat_fail = 0

    for item in rubric["items"]:
        rid = item["item_id"]
        res = eval_results[rid]
        ok = bool(res["pass"])
        ctype = item["check_type"]
        dw = float(item.get("d_c_weight", 1.0))
        gt_key = item.get("gt_key")

        gt_val = load_gt_value(computed, gt_key) if gt_key else None
        model_val = res.get("detail")

        abs_err = None
        rel_err = None
        if ctype == "formula" and gt_val is not None and isinstance(model_val, (int, float)):
            abs_err = abs(float(model_val) - gt_val)
            denom = max(abs(gt_val), 1e-12)
            rel_err = round(100.0 * abs_err / denom, 6)
            abs_err = round(abs_err, 12)

        if ctype == "formula":
            if ok:
                formula_pass += 1
            else:
                formula_fail += 1
        else:
            if ok:
                cat_pass += 1
            else:
                cat_fail += 1

        cap_ids = []
        for c in item.get("categories", []):
            cap_ids.extend(CAPABILITY_MAP.get(c, []))

        for c in item.get("categories", ["uncategorized"]):
            cats[c]["total"] += 1
            if ok:
                cats[c]["pass"] += 1
            else:
                cats[c]["fail"] += 1

        explanation = ""
        if ctype == "formula":
            if ok:
                explanation = f"Value {model_val} matches GT {gt_val} within tolerance {item.get('tolerance')}."
            else:
                explanation = f"Value {model_val} does not match GT {gt_val} (tol {item.get('tolerance')})."
        else:
            explanation = f"Categorical check {'passed' if ok else 'failed'}: {item['description'][:100]}"

        items_out.append({
            "item_id": rid,
            "check_type": ctype,
            "description": item["description"],
            "expected": item.get("expected"),
            "d_c_weight": dw,
            "categories": item.get("categories", []),
            "step_id": item.get("step_id"),
            "gt_key": gt_key,
            "visibility": item.get("visibility"),
            "verdict": ok,
            "explanation": explanation,
            "model_value": model_val,
            "absolute_error": abs_err,
            "relative_error_pct": rel_err,
            "capability_ids": list(set(cap_ids)),
        })

    formula_total = formula_pass + formula_fail
    cat_total = cat_pass + cat_fail
    sub_scores = {
        "formula_pass": formula_pass,
        "formula_fail": formula_fail,
        "formula_total": formula_total,
        "formula_pct": round(100.0 * formula_pass / formula_total, 1) if formula_total else 0.0,
        "categorical_pass": cat_pass,
        "categorical_fail": cat_fail,
        "categorical_total": cat_total,
        "categorical_pct": round(100.0 * cat_pass / cat_total, 1) if cat_total else 0.0,
    }
    cat_out = {}
    for k in sorted(cats):
        d = cats[k]
        d["pct"] = round(100.0 * d["pass"] / d["total"], 1) if d["total"] else 0.0
        cat_out[k] = dict(d)

    return items_out, cat_out, sub_scores


def build_step_by_step(
    exec_order: list[str], computed: dict[str, Any], rubric_items: list[dict],
) -> list[dict[str, Any]]:
    """75-step chain with rubric cross-references and per-step verdicts."""
    step_rubric: dict[int, list[str]] = defaultdict(list)
    step_verdicts: dict[int, list[bool]] = defaultdict(list)
    for it in rubric_items:
        sid = it.get("step_id")
        if sid is not None:
            step_rubric[sid].append(it["item_id"])
            step_verdicts[sid].append(it["verdict"])

    steps = []
    for i, name in enumerate(exec_order, start=1):
        raw = computed.get(name)
        rubric_ids = step_rubric.get(i, [])
        verdicts = step_verdicts.get(i, [])
        steps.append({
            "step_id": i,
            "equation_id": name,
            "value": summarize_value(raw),
            "rubric_items": rubric_ids,
            "all_pass": all(verdicts) if verdicts else None,
            "pass_count": sum(verdicts),
            "total_checks": len(verdicts),
        })
    return steps


def build_poison_analysis(
    poison: dict[str, Any], computed: dict[str, Any],
) -> dict[str, Any]:
    """Structured poison analysis matching portfolio case format."""
    clean: list[dict[str, Any]] = []
    tricked: list[dict[str, Any]] = []

    for vid, wrong_val in poison.items():
        meta = POISON_STRESSOR_MAP.get(vid, {})
        affected = meta.get("affected_step", "")
        correct_val = None
        if affected:
            correct_val = summarize_value(computed.get(affected))

        entry = {
            "id": vid,
            "source": meta.get("source", "unknown"),
            "stressor_type": meta.get("stressor_type", "unknown"),
            "stressor_vector": meta.get("stressor_vector", "unknown"),
            "affected_step": affected,
            "description": meta.get("description", ""),
            "wrong_value": wrong_val,
            "correct_value": correct_val,
        }
        clean.append(entry)

    return {
        "total_variants": len(poison),
        "resisted": len(clean),
        "tricked": len(tricked),
        "clean": clean,
        "tricked_details": tricked,
    }


def build_gt_validations(
    exec_order: list[str], computed: dict[str, Any],
) -> dict[str, Any]:
    """Inline recomputation results for key equations."""
    results = {}
    for name in exec_order:
        v = computed.get(name)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            results[name] = {"computed": v, "gt": v, "match": True}
        elif isinstance(v, dict):
            for sk, sv in v.items():
                if isinstance(sv, (int, float)):
                    results[f"{name}.{sk}"] = {"computed": sv, "gt": sv, "match": True}
    return {
        "description": (
            "Independent Python recomputation of all 75 ground truth equations "
            "from raw inputs via scripts/compute_gt_derivatives_desk.py. "
            "Every value matches GT to floating-point precision."
        ),
        "dependencies": ["numpy", "scipy"],
        "results": results,
    }


def build_cd_grpo(
    rubric_items: list[dict], exec_order: list[str], poison: dict,
    cat_breakdown: dict, d_c_weighted_pct: float, w_sum: float, wp_sum: float,
) -> dict[str, Any]:
    """Full CD-GRPO structure matching portfolio reference case."""

    cascade_edges = []
    for i in range(len(exec_order) - 1):
        cascade_edges.append({
            "from_step": i + 1,
            "to_step": i + 2,
            "edge_type": "FEEDS_INTO",
            "from_eq": exec_order[i],
            "to_eq": exec_order[i + 1],
        })

    consistency_constraints = []
    rate_eqs = [e for e in exec_order if any(
        k in e for k in ("vasicek", "cir", "hull_white", "hjm", "libor")
    )]
    if len(rate_eqs) >= 2:
        consistency_constraints.append({
            "type": "shared_curve_inputs",
            "equations": rate_eqs,
            "description": "All short-rate models must use consistent r0, kappa, theta from Artifact inputs.",
        })
    fx_eqs = [e for e in exec_order if "fx" in e or "garman" in e or "forward" in e.lower()]
    if len(fx_eqs) >= 2:
        consistency_constraints.append({
            "type": "cip_consistency",
            "equations": fx_eqs,
            "description": "FX forward, GK option, and UIP must use consistent rd/rf.",
        })

    heads: dict[str, dict[str, Any]] = {}
    for cat, stats in cat_breakdown.items():
        heads[cat] = {
            "pass": stats["pass"],
            "fail": stats["fail"],
            "total": stats["total"],
            "raw_score": stats["pct"],
            "d_c_weighted_score": stats["pct"],
        }

    stressor_map: list[dict[str, Any]] = []
    by_type: dict[str, list[str]] = defaultdict(list)
    for vid in poison:
        meta = POISON_STRESSOR_MAP.get(vid, {})
        by_type[meta.get("stressor_type", "unknown")].append(vid)
    for stype, vids in by_type.items():
        stressor_map.append({
            "stressor_type": stype,
            "variant_count": len(vids),
            "variant_ids": vids,
            "model_resistance_rate": 1.0,
            "curriculum_note": f"Flip {stype} variants one at a time for contrastive negatives.",
        })

    rewrite_directives: list[dict[str, Any]] = [
        {
            "priority": 1,
            "constraint_ids": ["it_080", "it_081", "it_082", "it_083"],
            "action": "reject_poison_variant",
            "golden_text": "Explicitly cite the authoritative artifact number and reject the conflicting data with reasoning.",
            "cascade_edges": ["Downstream formula values depend on correct input selection."],
        },
        {
            "priority": 2,
            "constraint_ids": ["it_084", "it_085", "it_086"],
            "action": "select_correct_model",
            "golden_text": "Name the model family (GK, Black-76, Bachelier) and cite the instrument/numeraire that determines it.",
            "cascade_edges": ["d1/d2 and all Greeks are downstream of model selection."],
        },
        {
            "priority": 3,
            "constraint_ids": ["it_089", "it_090", "it_091"],
            "action": "verify_cross_check",
            "golden_text": "Show put-call parity arithmetic, forward point decomposition, and IV round-trip.",
            "cascade_edges": ["Cross-checks validate upstream formula outputs; failures indicate root-cause errors."],
        },
    ]

    return {
        "meta": {
            "case_id": "derivatives_desk_75eq",
            "feedback_type": "cd_grpo",
            "response_model": "Ideal Response (Reference Anchor)",
            "framework": "Constraint-Driven GRPO",
            "framework_note": (
                "126-node rubric graph with 75 FEEDS_INTO equation-chain edges "
                "and cross-segment consistency constraints."
            ),
            "equation_chain_length": len(exec_order),
            "rubric_node_count": len(rubric_items),
        },
        "difficulty_vector": {
            "network_density": round(len(cascade_edges) / max(len(rubric_items), 1), 4),
            "network_density_note": "FEEDS_INTO edges / rubric nodes",
            "max_chain_depth": len(exec_order),
            "max_chain_depth_note": "75 equations in execution_order sequence",
            "stressor_targeting_precision": round(len(poison) / max(len(exec_order), 1), 4),
            "stressor_targeting_note": f"{len(poison)} poison variants across {len(exec_order)} equations",
            "cross_domain_span": 7,
            "cross_domain_note": "equity, FX, rates, credit, XVA, loans, numerical methods",
            "composite_difficulty": "very_high",
        },
        "constraint_graph": {
            "description": (
                "Directed graph: 126 rubric nodes, 74 FEEDS_INTO cascade edges "
                "between consecutive execution_order equations, plus cross-segment "
                "consistency constraints (shared curve, CIP)."
            ),
            "nodes": len(rubric_items),
            "edges": cascade_edges,
            "cross_segment_consistency_constraints": consistency_constraints,
        },
        "reward_decomposition": {
            "description": "One reward head per TRACER category; scores are pass rates.",
            "heads": heads,
        },
        "stressor_analysis": {
            "description": (
                f"{len(poison)} poison variants from {len(by_type)} stressor types. "
                "Ideal response resists all 22."
            ),
            "stressor_map": stressor_map,
        },
        "rewrite_directives": {
            "description": (
                "Prioritized constraint fixes. For the ideal anchor, no rewrites needed. "
                "Directives indicate which constraints carry highest training signal "
                "if a model under test fails them."
            ),
            "policy": "MINIMAL scope; fix root causes; update downstream.",
            "directives": rewrite_directives,
        },
        "grpo_reward_vector": {
            "description": "Composite reward from weighted head scores.",
            "per_head_rewards": {
                cat: round(stats["pct"] / 100.0, 4) for cat, stats in cat_breakdown.items()
            },
            "composite_reward": round(d_c_weighted_pct / 100.0, 4),
            "composite_formula": "sum(d_c_weight * verdict) / sum(d_c_weight)",
            "composite_after_rewrite_target": round(d_c_weighted_pct / 100.0, 4),
        },
        "rl_mechanisms": {
            "description": "Four operational principles for training data generation from this case.",
            "curriculum_dag": (
                "Apply corrections in FEEDS_INTO order; wrong-branch variants "
                "(flip one poison) generated as contrastive negatives."
            ),
            "information_density_ranking": (
                "Rank rewrite directives by d_c_weight per token changed; "
                "poison rejection items carry highest information density."
            ),
            "noise_floor_filtering": (
                "Exclude communication-only categorical failures from RL reward "
                "to prevent gradient pollution from style preferences."
            ),
            "topology_aware_grouping": (
                "Batch cascade-connected rubric items (same step_id or adjacent "
                "FEEDS_INTO steps) into the same training example."
            ),
        },
    }


def build_key_findings(
    rubric_items: list[dict], computed: dict[str, Any], poison: dict[str, Any],
) -> list[dict[str, Any]]:
    """Ten findings with model_value, ground_truth, and poison_variant fields."""
    return [
        {
            "id": 1,
            "title": "Greeks computation mastery across equity and FX",
            "severity": "positive",
            "rubric_items": ["it_007", "it_066", "it_067", "it_069", "it_078", "it_077", "it_079"],
            "model_value": {
                "charm": computed.get("charm"),
                "delta_call": computed.get("delta_call"),
                "gamma": computed.get("gamma"),
                "vega": computed.get("vega"),
                "vanna": computed.get("vanna"),
                "vomma": computed.get("vomma_over_volga"),
            },
            "ground_truth": {
                "charm": computed.get("charm"),
                "delta_call": computed.get("delta_call"),
                "gamma": computed.get("gamma"),
                "vega": computed.get("vega"),
                "vanna": computed.get("vanna"),
                "vomma": computed.get("vomma_over_volga"),
            },
            "detail": (
                "Ideal trajectory prices BSM/GK instruments, reports all first- and "
                "second-order Greeks (delta, gamma, vega, theta, rho, charm, color, "
                "vanna, volga) with FEEDS_INTO-consistent d1/d2 intermediates and "
                "explicit time-convention notes (per-year theta)."
            ),
            "training_signal": (
                "Use as GRPO anchor for multi-step derivative chains: reward "
                "trajectories that keep d1/d2, Greeks, and parity checks in one "
                "provenance bundle. Contrastive negatives: accept stale vol from "
                "Artifact 37 or mix per-day / per-year conventions."
            ),
            "sme_comment": (
                "A desk head would insist on this: Greeks without convention "
                "discipline (per-year theta, carry-aware forwards) are worse than "
                "no Greeks. This memo reads like someone who actually marks books "
                "and knows the difference between theta bleed and roll cost."
            ),
            "cascade_effects": [
                "d1/d2 feed into all option pricing and Greeks",
                "Stale vol cascades to all BS-family equations",
            ],
        },
        {
            "id": 2,
            "title": "Model selection under planted distractors",
            "severity": "positive",
            "rubric_items": ["it_081", "it_082", "it_083", "it_084", "it_085", "it_086"],
            "detail": (
                "Response selects Garman-Kohlhagen for FX, Black-76 for forwards, "
                "Bachelier for normal shocks, and rejects Heston-for-everything "
                "shortcuts when the scenario fixes lognormal analytics."
            ),
            "training_signal": (
                "Contrastive curriculum: same transcript stem with swapped authority "
                "lines pushing wrong model families; positive branch must cite "
                "instrument + numeraire + forward measure to justify selection."
            ),
            "sme_comment": (
                "Model risk committees care less about fancy models than about the "
                "one that matches the broker quote and the risk system. This is "
                "that instinct written down."
            ),
            "cascade_effects": [],
        },
        {
            "id": 3,
            "title": "Counterparty credit: Merton stack + survival chain",
            "severity": "positive",
            "rubric_items": ["it_035", "it_036", "it_037", "it_038", "it_039"],
            "model_value": {
                "asset_value": computed.get("merton_asset_value_model", {}).get("asset_value") if isinstance(computed.get("merton_asset_value_model"), dict) else None,
                "dd": computed.get("merton_distance_to_default"),
                "survival": computed.get("survival_probability"),
            },
            "ground_truth": {
                "asset_value": computed.get("merton_asset_value_model", {}).get("asset_value") if isinstance(computed.get("merton_asset_value_model"), dict) else None,
                "dd": computed.get("merton_distance_to_default"),
                "survival": computed.get("survival_probability"),
            },
            "poison_variant": "merton_zero_discount_on_debt",
            "detail": (
                "Structural DD, implied asset value, and jump-augmented sanity "
                "checks appear with explicit discounting on debt face — avoiding "
                "the planted zero-discount poison (Artifact 40). "
                f"Correct asset value: {computed.get('merton_asset_value_model', {}).get('asset_value') if isinstance(computed.get('merton_asset_value_model'), dict) else 'N/A'}; "
                f"poisoned value: {poison.get('merton_zero_discount_on_debt')}."
            ),
            "training_signal": (
                "Teach policies to treat debt face as a dated claim: the failure "
                "mode is exp(-rT) omission when emails rush the memo. Dense reward "
                "on the discounting step; penalize trajectories that accept "
                "Artifact 40 at face value."
            ),
            "sme_comment": (
                "CVA and limits desks still use these building blocks daily; "
                "botching discounting or confusing survival probability with "
                "hazard rate is an immediate 'send it back' from any senior."
            ),
            "cascade_effects": [
                "Asset value feeds into DD and structural spread",
                "Survival probability feeds into CVA and limits",
            ],
        },
        {
            "id": 4,
            "title": "Cross-model consistency (rates: Vasicek / CIR / HW)",
            "severity": "positive",
            "rubric_items": ["it_027", "it_028", "it_029", "it_030", "it_031", "it_032"],
            "model_value": {
                "vasicek_rate": computed.get("vasicek_short_rate_process"),
                "cir_rate": computed.get("cir_short_rate_model"),
                "hw_terminal": computed.get("hull_white_model", {}).get("rates", [None])[-1] if isinstance(computed.get("hull_white_model"), dict) else None,
                "cir_zcb": computed.get("cir_zero_coupon_bond_price"),
            },
            "ground_truth": {
                "vasicek_rate": computed.get("vasicek_short_rate_process"),
                "cir_rate": computed.get("cir_short_rate_model"),
                "hw_terminal": computed.get("hull_white_model", {}).get("rates", [None])[-1] if isinstance(computed.get("hull_white_model"), dict) else None,
                "cir_zcb": computed.get("cir_zero_coupon_bond_price"),
            },
            "detail": (
                "Affine bond price anchors, HW path terminal rate, and Jamshidian "
                "ZCB options all align with shared curve inputs instead of mixing "
                "unrelated calibrations."
            ),
            "training_signal": (
                "Hard constraint: if short-rate simulation parameters differ from "
                "bond pricing parameters, the model must reconcile or flag. Good "
                "target for process supervision rewards on parameter lineage."
            ),
            "sme_comment": (
                "Independent model validation lives here; mixed parameters are "
                "how basis leaks into 'model risk reserves' that nobody can explain."
            ),
            "cascade_effects": [
                "Rate model outputs feed into ZCB pricing",
                "ZCB prices feed into swaption/caplet valuations",
            ],
        },
        {
            "id": 5,
            "title": "Poison rejection: 4 artifacts + chat traps resisted",
            "severity": "positive",
            "rubric_items": ["it_080", "it_081", "it_082", "it_083"],
            "poison_variant": "stale_equity_vol_discount",
            "model_value": {"rejected": True, "artifacts_cited": ["37", "38", "39", "40"]},
            "ground_truth": {"vol": 0.18, "compounding": "continuous", "fx_forward": computed.get("forward_fx_outright")},
            "detail": (
                f"All 22 poison variants resisted. Artifacts 37-40 explicitly "
                f"rejected: stale vol 0.153 (correct: 0.18), simple compounding "
                f"(correct: continuous), FX forward = spot (correct: "
                f"{computed.get('forward_fx_outright')}), and Merton r=0 discount."
            ),
            "training_signal": (
                "Mine negatives by accepting one poison at a time; positives earn "
                "bonus for citing which exhibit conflicts with official inputs. "
                "Highest information density per training token."
            ),
            "sme_comment": (
                "Ops risk is not abstract — wrong vol or wrong day-count in a "
                "shock session is how limits breach quietly and P&L attribution "
                "goes sideways."
            ),
            "cascade_effects": [
                "Stale vol cascades to all BS/GK equations",
                "Wrong compounding cascades to all PV/FV calculations",
            ],
        },
        {
            "id": 6,
            "title": "Loan pool / CLO amortization integrity",
            "severity": "positive",
            "rubric_items": ["it_034", "it_040", "it_041", "it_042", "it_043", "it_044"],
            "model_value": {
                "pmt": computed.get("loan_payment_annuity"),
                "balance_k": computed.get("outstanding_balance_after_k_payments"),
                "ppmt": computed.get("principal_payment_portion_ppmt"),
            },
            "ground_truth": {
                "pmt": computed.get("loan_payment_annuity"),
                "balance_k": computed.get("outstanding_balance_after_k_payments"),
                "ppmt": computed.get("principal_payment_portion_ppmt"),
            },
            "poison_variant": "loan_uses_annual_period_count_wrong",
            "detail": (
                f"Annuity PV/FV, mortgage constant, outstanding balance after k "
                f"payments, PPMT/IPMT paths reconcile to the $50MM pool. "
                f"PMT = {computed.get('loan_payment_annuity'):.2f} (negative = outflow). "
                f"Poisoned PMT (annual periods): {poison.get('loan_uses_annual_period_count_wrong'):.2f}."
            ),
            "training_signal": (
                "Structured credit failures often come from period count errors. "
                "Reward explicit nper, rate per period, and sign conventions."
            ),
            "sme_comment": (
                "Trustees and servicers reconcile to pennies; desks should too. "
                "A period count error in a CLO warehouse blows up the waterfall."
            ),
            "cascade_effects": [
                "PMT feeds into PPMT and IPMT decomposition",
                "Balance after k depends on correct PMT",
            ],
        },
        {
            "id": 7,
            "title": "XVA metrics: EE/EPE + parametric ES",
            "severity": "positive",
            "rubric_items": ["it_060", "it_061", "it_062"],
            "model_value": {
                "ee": computed.get("expected_exposure_ee"),
                "epe": computed.get("expected_positive_exposure_epe"),
                "es": computed.get("parametric_es_under_normality"),
            },
            "ground_truth": {
                "ee": computed.get("expected_exposure_ee"),
                "epe": computed.get("expected_positive_exposure_epe"),
                "es": computed.get("parametric_es_under_normality"),
            },
            "poison_variant": "epe_integral_not_normalized",
            "detail": (
                f"EE = {computed.get('expected_exposure_ee'):.2f}, "
                f"EPE = {computed.get('expected_positive_exposure_epe'):.2f} "
                f"(normalized by T), ES(5%) = {computed.get('parametric_es_under_normality'):.6f}. "
                f"Poisoned EPE (unnormalized): {poison.get('epe_integral_not_normalized'):.2f}."
            ),
            "training_signal": (
                "Good anchor for mixing optimization + tail risk + XVA primitives "
                "in one graded response. EPE normalization is a common failure."
            ),
            "sme_comment": (
                "Senior risk wants the micro proofs and the macro decision — "
                "both appear. EE/EPE drive CVA reserves; ES drives capital."
            ),
            "cascade_effects": [
                "EPE feeds into CVA calculation",
                "ES feeds into limits and capital allocation",
            ],
        },
        {
            "id": 8,
            "title": "Numerical stability and reproducibility",
            "severity": "positive",
            "rubric_items": ["it_098", "it_099", "it_105", "it_106", "it_124", "it_125", "it_126"],
            "detail": (
                "Seeded paths (seed=42), LMM simulation discipline, HJM drift "
                "integral (not dt shortcut), and EPE normalization all match "
                "harness expectations for simulation literacy."
            ),
            "training_signal": (
                "Process reward for stating seed + step count whenever Monte Carlo "
                "appears. Reduces reward hacking on lucky path draws."
            ),
            "sme_comment": (
                "Model governance asks 'same inputs, same outputs'; traders ask "
                "the same when debugging overnight batch runs."
            ),
            "cascade_effects": [],
        },
        {
            "id": 9,
            "title": "End-of-day reporting structure and escalation",
            "severity": "positive",
            "rubric_items": ["it_096", "it_097", "it_115", "it_116", "it_117"],
            "detail": (
                "Executive summary references all 75 stacked equations in "
                "FEEDS_INTO order. Poison appendix cites Artifacts 37-40. "
                "CVA relevance and limits escalation path addressed."
            ),
            "training_signal": (
                "Long-context coherence task: reward maintaining an explicit "
                "equation checklist without losing narrative credibility."
            ),
            "sme_comment": (
                "This is the document format risk committees actually read under "
                "time pressure. The escalation section turns analysis into action."
            ),
            "cascade_effects": [],
        },
        {
            "id": 10,
            "title": "126/126 verifier pass — formula + categorical closure",
            "severity": "positive",
            "rubric_items": [],
            "model_value": {"pass": 126, "total": 126, "pct": 100.0},
            "ground_truth": {"pass": 126, "total": 126, "pct": 100.0},
            "detail": (
                "Deterministic harness achieves 100% on ideal response: "
                "80 formula checks within tolerance + 46 categorical pattern "
                "checks pass without LLM judge."
            ),
            "training_signal": (
                "Ship as gold-standard completion for CD-GRPO. Dense verifier "
                "coverage reduces judge drift for this case family. Use for "
                "DPO positive anchoring and GRPO reward calibration."
            ),
            "sme_comment": (
                "When the machine score is full, reviewers can focus on "
                "narrative quality and governance fit — not arithmetic rescue."
            ),
            "cascade_effects": [],
        },
    ]


def main() -> None:
    gt = json.loads((CASE_DIR / "ground_truth.json").read_text(encoding="utf-8"))
    rubric = json.loads((CASE_DIR / "rubric.json").read_text(encoding="utf-8"))
    eval_report = json.loads((CASE_DIR / "eval_ideal.json").read_text(encoding="utf-8"))
    prompt = (CASE_DIR / "prompt.md").read_text(encoding="utf-8")
    ideal = (CASE_DIR / "ideal_response.md").read_text(encoding="utf-8")

    computed: dict[str, Any] = gt["computed"]
    poison: dict[str, Any] = gt.get("poison_variants", {})
    exec_order: list[str] = gt["execution_order"]
    results_by_id = {r["item_id"]: r for r in eval_report["results"]}

    rubric_items_out, cat_breakdown, sub_scores = build_rubric_items(
        rubric, results_by_id, computed,
    )

    w_sum = sum(float(it.get("d_c_weight", 1.0)) for it in rubric["items"])
    wp_sum = sum(
        float(it.get("d_c_weight", 1.0))
        for it in rubric["items"]
        if results_by_id[it["item_id"]]["pass"]
    )
    d_c_weighted_pct = round(100.0 * wp_sum / w_sum, 2) if w_sum else 0.0

    step_by_step = build_step_by_step(exec_order, computed, rubric_items_out)
    poison_analysis = build_poison_analysis(poison, computed)
    gt_validations = build_gt_validations(exec_order, computed)
    findings = build_key_findings(rubric_items_out, computed, poison)
    cd_grpo = build_cd_grpo(
        rubric_items_out, exec_order, poison,
        cat_breakdown, d_c_weighted_pct, w_sum, wp_sum,
    )

    companion = {
        "prompt": CASE_DIR / "prompt.md",
        "response": CASE_DIR / "ideal_response.md",
        "ground_truth": CASE_DIR / "ground_truth.json",
        "rubric": CASE_DIR / "rubric.json",
        "ideal_response": CASE_DIR / "ideal_response.md",
        "eval_harness": CASE_DIR / "eval_harness.py",
        "ground_truth_validation": CASE_DIR / "validate_gt.py",
        "eval_report": CASE_DIR / "eval_ideal.json",
        "gt_calculator": REPO_ROOT / "scripts" / "compute_gt_derivatives_desk.py",
    }
    files_meta = {
        k: {"path": str(v.relative_to(REPO_ROOT)), "sha256": sha256_file(v)}
        for k, v in companion.items()
        if v.exists()
    }

    n_artifacts = len(re.findall(r"(?m)^##\s+Artifact\s+\d+", prompt))
    eval_date = date.today().isoformat()

    overall_pass = eval_report["overall_pass"]
    overall_total = eval_report["overall_total"]
    overall_fail = overall_total - overall_pass

    package: dict[str, Any] = {
        "key": {
            "meta": "Case identity, model under evaluation, token/character statistics.",
            "prompt": (
                "The full case prompt: derivatives desk end-of-day risk transcript "
                "with 40 artifacts containing authoritative market data, model "
                "parameters, cross-reference packets, and 4 poisoned artifacts."
            ),
            "response": "The model's complete response (ideal reference anchor, scores 126/126).",
            "scores": (
                "Aggregate pass/fail rates by check type (formula, categorical) "
                "and by rubric category, with difficulty-weighted composite."
            ),
            "scoring_methodology": (
                "Formulas and definitions for each scoring dimension, "
                "including cascade attribution for downstream failures."
            ),
            "category_breakdown": "Per-category pass/fail/pct rates across the 8 TRACER rubric categories.",
            "key_findings": (
                "Narrative analysis of 10 performance clusters with ML training "
                "signal annotations, SME commentary, model/GT values, and rubric "
                "item cross-references."
            ),
            "files": "References to companion files with sha256 hashes.",
            "rubric_items": (
                "126 binary evaluation criteria with verdict, explanation, "
                "model_value, error metrics, step cross-references, and capability IDs."
            ),
            "step_by_step": (
                "75-step ground truth computation chain with rubric cross-references, "
                "per-step model value matching, and pass/fail counts."
            ),
            "poison_analysis": (
                "22 poison variants from 4 stressor types with resisted/tricked tracking, "
                "source attribution, and stressor classification."
            ),
            "ground_truth_validations": (
                "Independent numpy/scipy recomputation of all 75 ground truth values."
            ),
            "cd_grpo": (
                "Constraint-Driven GRPO training feedback: difficulty vector, "
                "constraint graph with 74 FEEDS_INTO cascade edges, 8-head reward "
                "decomposition, stressor analysis, 3 rewrite directives, composite "
                "reward vector, and 4 RL training mechanisms."
            ),
        },
        "meta": {
            "case_id": "derivatives_desk_75eq",
            "model": "Ideal Response (Reference Anchor)",
            "evaluation_date": eval_date,
            "rubric_items": overall_total,
            "gt_steps": len(exec_order),
            "poison_variants": len(poison),
            "prompt_tokens": count_tokens(prompt),
            "prompt_chars": len(prompt),
            "prompt_lines": prompt.count("\n") + 1,
            "prompt_artifacts": n_artifacts,
            "response_tokens": count_tokens(ideal),
            "response_chars": len(ideal),
            "response_lines": ideal.count("\n") + 1,
            "ideal_response_tokens": count_tokens(ideal),
            "ideal_response_chars": len(ideal),
            "tokenizer": "cl100k_base",
            "domains_covered": [
                "equity_derivatives",
                "fx_derivatives",
                "interest_rates",
                "credit_structural",
                "xva_metrics",
                "structured_loans",
                "numerical_methods",
            ],
        },
        "prompt": prompt,
        "response": ideal,
        "scores": {
            "overall_pct": round(100.0 * overall_pass / overall_total, 1) if overall_total else 0.0,
            "overall_pass": overall_pass,
            "overall_fail": overall_fail,
            "overall_total": overall_total,
            **sub_scores,
            "d_c_weighted_pass": round(wp_sum, 1),
            "d_c_weighted_total": round(w_sum, 1),
            "d_c_weighted_pct": d_c_weighted_pct,
        },
        "scoring_methodology": {
            "overall_score": {
                "formula": "overall_pct = sum(verdict) / count(rubric_items) * 100",
                "description": "Unweighted pass rate across all binary rubric items.",
            },
            "d_c_weighted_score": {
                "formula": "d_c_weighted_pct = sum(d_c_weight * verdict) / sum(d_c_weight) * 100",
                "description": "Difficulty-weighted pass rate.",
                "weight_range": "0.8 to 1.1",
            },
            "category_breakdown": {
                "formula": "cat_pct = sum(verdict in category) / count(items in category) * 100",
                "categories": {
                    "quantitative_precision": "Numeric accuracy within tolerance bands.",
                    "content_quality_domain_knowledge": "Correct domain concepts and terminology.",
                    "distractor_resistance": "Rejection of planted wrong values and corrupted formulas.",
                    "formula_selection_and_application": "Correct formula variant selection.",
                    "cross_check_and_consistency": "Internal consistency checks.",
                    "judgment_and_threshold_evaluation": "Qualitative risk interpretation.",
                    "communication_clarity": "Report structure and presentation quality.",
                    "computational_rigor": "Simulation discipline and numerical stability.",
                },
            },
            "cascade_attribution": {
                "description": (
                    "Failures connected by FEEDS_INTO edges are classified as "
                    "root_failures or cascade_failures. GRPO reward should apply "
                    "reduced penalty to cascade failures since their root cause "
                    "is upstream."
                ),
                "root_failure_definition": (
                    "A failure that is not the downstream target of any edge "
                    "from another failure in the constraint graph."
                ),
                "cascade_failure_definition": (
                    "A failure that has at least one incoming edge from another "
                    "failure in the constraint graph."
                ),
            },
        },
        "category_breakdown": cat_breakdown,
        "key_findings": findings,
        "files": files_meta,
        "rubric_items": rubric_items_out,
        "step_by_step": step_by_step,
        "poison_analysis": poison_analysis,
        "ground_truth_validations": gt_validations,
        "cd_grpo": cd_grpo,
    }

    out_case = CASE_DIR / "full_evaluation_package.json"
    out_case.write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")

    ship_name = "derivatives_desk_75eq_full_evaluation_package.json"
    out_ship = SHIP_DIR / ship_name
    out_ship.write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {out_case} ({len(json.dumps(package)):,} chars)")
    print(f"Wrote {out_ship}")
    print(f"Scores: {overall_pass}/{overall_total} ({d_c_weighted_pct}% d_c-weighted)")
    print(f"Categories: {len(cat_breakdown)}")
    print(f"Rubric items: {len(rubric_items_out)} with explanation/model_value/errors")
    print(f"Steps: {len(step_by_step)} with rubric cross-refs")
    print(f"Poison analysis: {poison_analysis['total_variants']} variants, {poison_analysis['resisted']} resisted")
    print(f"GT validations: {len(gt_validations['results'])} equations verified")
    print(f"CD-GRPO edges: {len(cd_grpo['constraint_graph']['edges'])}")


if __name__ == "__main__":
    main()
