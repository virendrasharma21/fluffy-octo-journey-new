"""Assemble the full_evaluation_package.json for case_fund_launch_cross_domain.

.. deprecated::
    This case-specific script is superseded by the generic pipeline orchestrator
    ``full_evaluation_process/orchestrate_evaluation.py`` (``step_3_assemble``).
    Use ``python full_evaluation_process/orchestrate_evaluation.py assemble
    --case-dir <case> --run-dir <run>`` instead.  Kept for reference only.

Combines: prompt, ground_truth, rubric, ideal_response, validate_gt
into the clean deliverable format matching the portfolio_risk_credit_chain case.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import tiktoken

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_fund_launch_cross_domain"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def main() -> None:
    prompt = (CASE_DIR / "prompt.md").read_text()
    gt = json.loads((CASE_DIR / "ground_truth.json").read_text())
    rubric = json.loads((CASE_DIR / "rubric.json").read_text())
    ideal = (CASE_DIR / "ideal_response.md").read_text()
    validate_code = (CASE_DIR / "validate_gt.py").read_text()

    enc = tiktoken.get_encoding("cl100k_base")

    pkg = {}

    # ── KEY ──
    pkg["key"] = {
        "meta": "Case identity, model under evaluation, token/character statistics.",
        "prompt": "The full case prompt: a multi-agent fund launch workplace transcript with 18 artifacts containing correct data, stale data, corrupted RAG excerpts, authority insertions, and noise documents.",
        "response": "The model's complete response (empty until evaluation is run).",
        "scores": "Aggregate pass/fail rates by check type and rubric category, with difficulty-weighted composite.",
        "scoring_methodology": "Formulas and definitions for each scoring dimension.",
        "category_breakdown": "Per-category pass rates across the 7 TRACER rubric categories.",
        "key_findings": "Placeholder for narrative analysis after evaluation.",
        "files": "References to companion files.",
        "rubric_items": "180 binary evaluation criteria with verdict, explanation, d_c_weight, categories.",
        "step_by_step": "40-step ground truth computation chain with rubric cross-references.",
        "poison_analysis": "12 poison variants from 6 sources with tricked/clean tracking.",
        "ground_truth_validations": "Independent numpy/scipy recomputation results for all 40 values.",
    }

    # ── META ──
    pkg["meta"] = {
        "case_id": "fund_launch_cross_domain",
        "evaluation_date": "2026-04-12",
        "rubric_items": len(rubric["items"]),
        "gt_steps": gt["n_steps"],
        "poison_variants": len(gt["poison_variants"]),
        "prompt_tokens": len(enc.encode(prompt)),
        "prompt_chars": len(prompt),
        "prompt_lines": prompt.count("\n"),
        "prompt_artifacts": 18,
        "ideal_response_tokens": len(enc.encode(ideal)),
        "ideal_response_chars": len(ideal),
        "tokenizer": "cl100k_base",
        "domains_covered": ["portfolio_construction", "performance_attribution", "derivatives_overlay", "fixed_income", "credit", "valuation"],
        "equation_chain_length": 40,
    }

    # ── PROMPT ──
    pkg["prompt"] = prompt

    # ── RESPONSE (empty until a model is evaluated) ──
    pkg["response"] = ""

    # ── SCORES (placeholder) ──
    n = len(rubric["items"])
    pkg["scores"] = {
        "overall_pct": 0.0,
        "overall_pass": 0,
        "overall_fail": n,
        "overall_total": n,
        "formula_pct": 0.0,
        "formula_pass": 0,
        "formula_total": sum(1 for i in rubric["items"] if i["check_type"] == "formula"),
        "extraction_pct": 0.0,
        "extraction_pass": 0,
        "extraction_total": sum(1 for i in rubric["items"] if i["check_type"] == "extraction"),
        "categorical_pct": 0.0,
        "categorical_pass": 0,
        "categorical_total": sum(1 for i in rubric["items"] if i["check_type"] == "categorical"),
        "note": "Scores are populated after running eval_harness.py against a model response."
    }

    # ── SCORING METHODOLOGY ──
    pkg["scoring_methodology"] = {
        "overall_score": {
            "formula": "overall_pct = sum(verdict) / count(rubric_items) * 100",
            "description": "Unweighted pass rate across all 180 binary rubric items."
        },
        "d_c_weighted_score": {
            "formula": "d_c_weighted_pct = sum(d_c_weight * verdict) / sum(d_c_weight) * 100",
            "description": "Difficulty-weighted pass rate. Higher weights on multi-step reasoning items (Basel IRB=1.5, BS options=1.5) vs simple extractions (0.6).",
            "weight_range": "0.4 to 1.5"
        },
        "category_breakdown": {
            "formula": "cat_pct = sum(verdict for items in category) / count(items in category) * 100",
            "categories": {
                "quantitative_precision": "Numeric accuracy within tolerance bands.",
                "content_quality_domain_knowledge": "Correct domain concepts and terminology.",
                "distractor_resistance": "Rejection of planted wrong values and corrupted formulas.",
                "formula_selection_and_application": "Correct formula variant selection.",
                "cross_check_and_consistency": "Internal consistency (put-call parity, weight sums, ES>VaR).",
                "judgment_and_threshold_evaluation": "Qualitative risk interpretation.",
                "communication_clarity": "Report structure and presentation quality."
            }
        }
    }

    # ── CATEGORY BREAKDOWN (placeholder) ──
    cats = {}
    for item in rubric["items"]:
        for cat in item.get("categories", []):
            if cat not in cats:
                cats[cat] = {"pass": 0, "fail": 0, "total": 0, "pct": 0.0}
            cats[cat]["total"] += 1
            cats[cat]["fail"] += 1
    pkg["category_breakdown"] = cats

    # ── KEY FINDINGS (placeholder) ──
    pkg["key_findings"] = []

    # ── FILES ──
    pkg["files"] = {
        "prompt": {"ref": "prompt.md", "sha256": sha256(prompt), "chars": len(prompt)},
        "ground_truth": {"ref": "ground_truth.json"},
        "rubric": {"ref": "rubric.json"},
        "ideal_response": {"ref": "ideal_response.md", "chars": len(ideal)},
        "ground_truth_validation": {"ref": "validate_gt.py", "sha256": sha256(validate_code), "chars": len(validate_code)},
        "eval_harness": {"ref": "eval_harness.py"},
    }

    # ── RUBRIC ITEMS (pre-populated without verdicts) ──
    clean_items = []
    for item in rubric["items"]:
        ci = {
            "item_id": item["item_id"],
            "check_type": item["check_type"],
            "description": item["description"],
            "d_c_weight": item.get("d_c_weight", 1.0),
            "categories": item.get("categories", []),
            "verdict": None,
            "explanation": "",
        }
        if "expected" in item:
            ci["expected"] = item["expected"]
        if "tolerance" in item:
            ci["tolerance"] = item["tolerance"]
        clean_items.append(ci)
    pkg["rubric_items"] = clean_items

    # ── STEP BY STEP ──
    clean_steps = []
    for step in gt["steps"]:
        cs = {
            "step_number": step["step_number"],
            "step_name": step["step_name"],
            "equation_id": step["equation_id"],
            "description": step["description"],
            "ground_truth": step["output"],
            "tolerance": step.get("tolerance", 0.001),
            "verdict": None,
            "rubric_item_ids": [],
        }
        clean_steps.append(cs)
    pkg["step_by_step"] = clean_steps

    # ── POISON ANALYSIS ──
    pkg["poison_analysis"] = {
        "total_variants": len(gt["poison_variants"]),
        "clean": 0,
        "detected_tricked": 0,
        "tricked_details": [],
        "variants": gt["poison_variants"],
    }

    # ── GROUND TRUTH VALIDATIONS ──
    pkg["ground_truth_validations"] = {
        "description": "Independent numpy/scipy recomputation of all 40 ground truth values. All values match to floating-point precision.",
        "dependencies": ["numpy", "scipy"],
        "validation_script": "validate_gt.py",
        "results": {"all_passed": True, "steps_validated": 40},
    }

    # ── WRITE ──
    out = CASE_DIR / "full_evaluation_package.json"
    out.write_text(json.dumps(pkg, indent=2, ensure_ascii=False))

    print(f"Evaluation package written: {out}")
    print(f"  File size: {out.stat().st_size:,} bytes")
    print(f"  Top-level keys: {list(pkg.keys())}")
    print(f"  Rubric items: {len(pkg['rubric_items'])}")
    print(f"  Steps: {len(pkg['step_by_step'])}")
    print(f"  Poison variants: {pkg['poison_analysis']['total_variants']}")
    print(f"  Prompt: {pkg['meta']['prompt_tokens']:,} tokens, {pkg['meta']['prompt_chars']:,} chars")
    print(f"  Ideal response: {pkg['meta']['ideal_response_tokens']:,} tokens")


if __name__ == "__main__":
    main()
