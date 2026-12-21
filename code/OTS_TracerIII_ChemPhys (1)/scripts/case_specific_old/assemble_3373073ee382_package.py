#!/usr/bin/env python3
"""Assemble the full evaluation package for case 3373073ee382.

Reads all component files from the case folder and produces a single
self-contained JSON file suitable for distribution.

Usage:
    python scripts/assemble_3373073ee382_package.py
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

CASE_DIR = pathlib.Path("data/rlvr/factory/case_3373073ee382")
SHIP_DIR = pathlib.Path("data/rlvr/factory/full eval packages ready to ship")
OUT_NAME = "3373073ee382_full_evaluation_package.json"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def read_text(name: str) -> str:
    return (CASE_DIR / name).read_text(encoding="utf-8")


def read_json(name: str) -> dict | list:
    return json.loads((CASE_DIR / name).read_bytes())


def count_tokens_approx(text: str) -> int:
    """Rough cl100k_base approximation: ~4 chars per token."""
    return len(text) // 4


def main() -> None:
    prompt_text = read_text("prompt.md")
    response_text = read_text("response.txt")
    ideal_text = read_text("ideal_response.md")
    hidden_text = read_text("hidden_constraints.md")

    gt = read_json("ground_truth.json")
    rubric = read_json("rubric.json")
    metadata = read_json("case_metadata.json")
    eval_report = read_json("evaluation_report.json")
    eval_harness_src = read_text("eval_harness.py")

    exhibits: dict[str, dict] = {}
    for suffix in ("a", "b", "c", "d", "e", "f"):
        json_path = CASE_DIR / "exhibits" / f"exhibit_{suffix}.json"
        txt_path = CASE_DIR / "exhibits" / f"exhibit_{suffix}.txt"
        entry: dict = {}
        if json_path.exists():
            entry["structured"] = json.loads(json_path.read_bytes())
        if txt_path.exists():
            entry["text"] = txt_path.read_text(encoding="utf-8")
        exhibits[f"exhibit_{suffix}"] = entry

    file_hashes: dict[str, str] = {}
    for fname in [
        "prompt.md", "response.txt", "ideal_response.md",
        "ground_truth.json", "rubric.json", "hidden_constraints.md",
        "case_metadata.json", "eval_harness.py", "evaluation_report.json",
        "evaluation_report.md", "case_breakdown.md", "README.md",
    ]:
        p = CASE_DIR / fname
        if p.exists():
            file_hashes[fname] = sha256_file(p)

    for suffix in ("a", "b", "c", "d", "e", "f"):
        for ext in ("json", "txt"):
            rel = f"exhibits/exhibit_{suffix}.{ext}"
            p = CASE_DIR / rel
            if p.exists():
                file_hashes[rel] = sha256_file(p)

    summary = eval_report.get("summary", {})
    by_category = summary.get("by_category", {})

    scores = {
        "overall_pct": summary.get("pct_pass", 0.0),
        "overall_pass": summary.get("n_pass", 0),
        "overall_fail": summary.get("n_fail", 0),
        "overall_skip": summary.get("n_skip", 0),
        "overall_warn": summary.get("n_warn", 0),
        "overall_total": summary.get("n_total", 0),
        "weighted_score": summary.get("weighted_score", 0.0),
        "by_pass": summary.get("by_pass", eval_report.get("by_pass", {})),
    }

    category_breakdown = {}
    for cat_key, cat_data in by_category.items():
        category_breakdown[cat_key] = {
            "label": cat_data.get("label", cat_key),
            "pass": cat_data.get("pass", 0),
            "fail": cat_data.get("fail", 0),
            "skip": cat_data.get("skip", 0),
            "warn": cat_data.get("warn", 0),
            "weighted_pct": cat_data.get("weighted_pct", 0.0),
        }

    by_equation = summary.get("by_equation", {})

    step_by_step = []
    for step in gt.get("steps", []):
        eq_id = step["equation_id"]
        rubric_hits = [
            item["item_id"]
            for item in rubric.get("items", [])
            if item.get("equation_id") == eq_id
        ]
        eq_scores = by_equation.get(eq_id, {})
        step_by_step.append({
            "equation_id": eq_id,
            "func_name": step.get("func_name", ""),
            "inputs_used": step.get("inputs_used", {}),
            "output": step["output"],
            "tolerance": step.get("tolerance", 1e-6),
            "status": step.get("status", "ok"),
            "rubric_items": rubric_hits,
            "equation_scores": eq_scores,
        })

    trap_descriptions = metadata.get("trap_descriptions", [])
    unique_traps = list(dict.fromkeys(trap_descriptions))

    stressor_map = metadata.get("stressor_map", [])
    if not stressor_map:
        stressor_types = set()
        for trap in unique_traps:
            if "vs var:ni" in trap:
                stressor_types.add("EBIT_NI_CONFUSION")
            elif "vs var:contribution-margin" in trap:
                stressor_types.add("EBIT_CONTRIBUTION_MARGIN_CONFUSION")
            elif "vs var:gross-profit" in trap:
                stressor_types.add("EBIT_GROSS_PROFIT_CONFUSION")
            elif "vs var:wacc" in trap:
                stressor_types.add("EV_WACC_CONFUSION")
            elif "vs var:fcff" in trap:
                stressor_types.add("EBITDA_FCFF_CONFUSION")
        stressor_map = [
            {
                "type": "FORMULA_CONFUSION",
                "id": f"stressor_{st.lower()}",
                "description": st.replace("_", " ").title(),
            }
            for st in sorted(stressor_types)
        ]

    input_values = metadata.get("input_set", {}).get("values", {})

    key_findings = []

    failed_items = eval_report.get("failed_items", [])
    if not failed_items:
        by_item = eval_report.get("by_item", {})
        for item_id, item_data in by_item.items() if isinstance(by_item, dict) else []:
            if item_data.get("verdict") == "fail":
                failed_items.append(item_data)

    if by_equation:
        worst_eqs = sorted(
            by_equation.items(),
            key=lambda kv: kv[1].get("fail", 0),
            reverse=True,
        )[:5]
        for eq_id, eq_data in worst_eqs:
            if eq_data.get("fail", 0) > 0:
                gt_step = next(
                    (s for s in gt["steps"] if s["equation_id"] == eq_id), None
                )
                gt_val = gt_step["output"] if gt_step else None
                key_findings.append({
                    "id": len(key_findings) + 1,
                    "title": f"Failures in {eq_id}",
                    "severity": "high" if eq_data["fail"] >= 3 else "medium",
                    "equation_id": eq_id,
                    "ground_truth_value": gt_val,
                    "pass": eq_data.get("pass", 0),
                    "fail": eq_data.get("fail", 0),
                    "skip": eq_data.get("skip", 0),
                    "warn": eq_data.get("warn", 0),
                    "detail": f"Equation {eq_id} had {eq_data['fail']} failed rubric items out of {sum(eq_data.get(k, 0) for k in ('pass','fail','skip','warn'))} total.",
                    "training_signal": f"Model failed {eq_data['fail']} checks on {eq_id}. Investigate whether the model used wrong inputs, wrong formula, or cascaded from an upstream error.",
                })

    positive_eqs = [
        (eq_id, eq_data)
        for eq_id, eq_data in by_equation.items()
        if eq_data.get("fail", 0) == 0 and eq_data.get("pass", 0) > 0
    ]
    if positive_eqs:
        key_findings.append({
            "id": len(key_findings) + 1,
            "title": "Equations with perfect scores",
            "severity": "positive",
            "equations": [eq_id for eq_id, _ in positive_eqs],
            "detail": f"{len(positive_eqs)} equations had zero failures: {', '.join(eq_id for eq_id, _ in positive_eqs[:10])}{'...' if len(positive_eqs) > 10 else ''}.",
            "training_signal": "These represent well-learned computation patterns. Use as positive anchors in contrastive training.",
        })

    scoring_methodology = {
        "overall_score": {
            "formula": "overall_pct = n_pass / (n_pass + n_fail) * 100",
            "description": "Pass rate across all non-skipped rubric items.",
        },
        "weighted_score": {
            "formula": "weighted = sum(d_c_weight * verdict) / sum(d_c_weight)",
            "description": "Difficulty-weighted pass rate. d_c_weight reflects computational complexity and domain importance.",
            "weight_range": "0.3 to 1.0",
        },
        "check_types": {
            "formula": "Numeric value within tolerance of ground truth.",
            "extraction": "Correct value extracted from exhibits.",
            "categorical": "Keyword/concept presence check against response text.",
            "llm_judge": "Requires LLM judge for nuanced evaluation (skipped in deterministic harness).",
        },
    }

    cd_grpo = {
        "difficulty_vector": {
            "n_steps": metadata.get("n_steps", 22),
            "n_rubric_items": rubric.get("total_items", 317),
            "n_hidden_constraints": metadata.get("n_hidden_constraints", 76),
            "n_exhibits": metadata.get("n_exhibits", 6),
            "topology_class": metadata.get("slice_bundle", {}).get("topology_class", "deep_chain"),
            "stressor_budget": metadata.get("world", {}).get("stressor_budget", 0.72),
            "n_unique_traps": len(unique_traps),
            "composite_difficulty": metadata.get("difficulty", 0.0),
        },
        "constraint_graph": {
            "description": "317 rubric nodes across 22 equations. Cascade edges follow the execution_order: each equation's output feeds downstream equations that consume it as input.",
            "n_nodes": rubric.get("total_items", 317),
            "n_equations": len(gt.get("steps", [])),
            "execution_order": gt.get("execution_order", []),
        },
        "reward_decomposition": {
            "heads": list(category_breakdown.keys()),
            "per_head": category_breakdown,
        },
        "stressor_analysis": {
            "n_unique_traps": len(unique_traps),
            "trap_types": list(set(
                t.split(":")[0].strip() for t in unique_traps if ":" in t
            )) or ["FORMULA_CONFUSION"],
            "stressor_map": stressor_map,
        },
        "rl_mechanisms": [
            "Curriculum DAG: corrections applied in execution_order; wrong-branch variants as contrastive negatives.",
            "Information density ranking: rubric items ranked by d_c_weight per equation.",
            "Noise floor filtering: categorical-only failures excluded from RL reward to prevent gradient pollution.",
            "Topology-aware grouping: cascade-connected items batched in the same training example.",
        ],
    }

    package = {
        "key": {
            "meta": "Case identity, model under evaluation, token/character statistics, and file references.",
            "prompt": "The full case prompt delivered to the model: a 22-step financial analysis of Northstar Bancorp with 6 exhibits containing financial statements, market data, regulatory filings, and transaction terms.",
            "response": "The model's complete response to the prompt.",
            "ideal_response": "The gold-standard step-by-step solution that a perfect model should produce.",
            "scores": "Aggregate pass/fail/skip/warn rates by check type and by rubric category, with difficulty-weighted composite.",
            "scoring_methodology": "Formulas and definitions for each scoring dimension.",
            "category_breakdown": "Per-category pass rates across the rubric categories.",
            "key_findings": "Narrative analysis of root failures, positive signals, and training signal annotations.",
            "files": "SHA-256 hashes for all companion files.",
            "rubric_items": f"{rubric.get('total_items', 317)} evaluation criteria. Each has: check_type, d_c_weight, categories, equation cross-reference, and expected value.",
            "step_by_step": f"{len(gt.get('steps', []))}-step ground truth computation chain with rubric item cross-references and per-step verdicts.",
            "hidden_constraints": f"{metadata.get('n_hidden_constraints', 76)} never-stated obligations the model must satisfy.",
            "exhibits": "6 structured financial exhibits (A-F) with embedded values and noise distractors.",
            "cd_grpo": "Constraint-Driven GRPO training feedback: difficulty vector, constraint graph, reward decomposition, stressor analysis, and RL training mechanisms.",
        },
        "meta": {
            "case_id": "3373073ee382",
            "title": metadata.get("intent", "22-step financial reasoning chain"),
            "model": "response.txt (evaluated model)",
            "evaluation_date": "2026-04-13",
            "domain": metadata.get("domain", ""),
            "world": metadata.get("world", {}),
            "n_steps": metadata.get("n_steps", 22),
            "n_rubric_items": rubric.get("total_items", 317),
            "n_hidden_constraints": metadata.get("n_hidden_constraints", 76),
            "n_exhibits": metadata.get("n_exhibits", 6),
            "n_unique_traps": len(unique_traps),
            "prompt_chars": len(prompt_text),
            "prompt_lines": prompt_text.count("\n") + 1,
            "prompt_tokens_approx": count_tokens_approx(prompt_text),
            "response_chars": len(response_text),
            "response_lines": response_text.count("\n") + 1,
            "response_tokens_approx": count_tokens_approx(response_text),
            "ideal_response_chars": len(ideal_text),
            "ideal_response_lines": ideal_text.count("\n") + 1,
            "ideal_response_tokens_approx": count_tokens_approx(ideal_text),
            "tokenizer": "cl100k_base (approx)",
            "slice_bundle": metadata.get("slice_bundle", {}),
            "capability_tags": metadata.get("capability_tags", []),
            "sanity_warnings": metadata.get("sanity_warnings", []),
        },
        "prompt": prompt_text,
        "response": response_text,
        "ideal_response": ideal_text,
        "scores": scores,
        "scoring_methodology": scoring_methodology,
        "category_breakdown": category_breakdown,
        "equation_breakdown": by_equation,
        "key_findings": key_findings,
        "files": file_hashes,
        "rubric_items": rubric.get("items", []),
        "step_by_step": step_by_step,
        "ground_truth": gt,
        "hidden_constraints": hidden_text,
        "exhibits": exhibits,
        "input_set": metadata.get("input_set", {}),
        "trap_descriptions": unique_traps,
        "stressor_map": stressor_map,
        "cd_grpo": cd_grpo,
        "eval_harness_source": eval_harness_src,
    }

    out_case = CASE_DIR / "full_evaluation_package.json"
    out_case.write_text(
        json.dumps(package, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {out_case}  ({out_case.stat().st_size:,} bytes)")

    SHIP_DIR.mkdir(parents=True, exist_ok=True)
    out_ship = SHIP_DIR / OUT_NAME
    out_ship.write_text(
        json.dumps(package, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {out_ship}  ({out_ship.stat().st_size:,} bytes)")

    n_items = len(package["rubric_items"])
    n_steps = len(package["step_by_step"])
    n_exhibits = len(package["exhibits"])
    print(f"\nPackage summary:")
    print(f"  Rubric items:        {n_items}")
    print(f"  GT steps:            {n_steps}")
    print(f"  Exhibits:            {n_exhibits}")
    print(f"  Hidden constraints:  {metadata.get('n_hidden_constraints', 76)}")
    print(f"  Unique traps:        {len(unique_traps)}")
    print(f"  Key findings:        {len(key_findings)}")
    print(f"  File hashes:         {len(file_hashes)}")
    print(f"  Scores:              overall {scores['overall_pct']:.1f}%, weighted {scores['weighted_score']:.1%}")


if __name__ == "__main__":
    main()
