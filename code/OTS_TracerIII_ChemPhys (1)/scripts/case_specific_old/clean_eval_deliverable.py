"""Produce the clean deliverable version of full_evaluation_package.json.

Removes:
  - Internal harness metadata (go_url, mistake_explanation_*, correction_pass details)
  - Schema migration archaeology (schema_review.gaps_addressed_in_v3/v3.1/v3.2, schema_note)
  - Duplicate sections (cascade_graph superseded by cd_grpo.constraint_graph,
    difficulty superseded by cd_grpo.difficulty_vector,
    training_signals superseded by cd_grpo.grpo_reward_vector + rl_mechanisms)
  - distractor_resistance summary (items already in rubric_items with distractor_test flag)
  - audit_trail (internal QA, not client-facing)
  - schema_review (internal, not client-facing)

Restructures:
  - Adds top-level key explaining every section
  - Cleans meta to only client-relevant fields
  - Orders sections logically: summary -> case materials -> evaluation -> training
"""
from __future__ import annotations

import json
from pathlib import Path

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
SRC = CASE_DIR / "full_evaluation_package.json"
DST = CASE_DIR / "full_evaluation_package.json"


def main() -> None:
    pkg = json.loads(SRC.read_text())

    clean: dict = {}

    # ── KEY ──────────────────────────────────────────────────────────────
    clean["key"] = {
        "meta": "Case identity, model under evaluation, and file references.",
        "scores": "Aggregate pass/fail rates by check type (formula, extraction, categorical) and by rubric category, with difficulty-weighted composite.",
        "scoring_methodology": "Formulas and definitions for each scoring dimension, including cascade attribution for downstream failures.",
        "category_breakdown": "Per-category pass rates across the 7 TRACER rubric categories.",
        "key_findings": "Narrative analysis of the 11 thematic failure clusters and positive signals, with training signal annotations and rubric item cross-references.",
        "files": "References to companion files (prompt, response, ground truth, rubric, ideal response, validation code, training generator).",
        "rubric_items": "180 binary evaluation criteria. Each has: verdict (bool), explanation, check_type, d_c_weight, categories, step cross-reference, capability IDs, and (for 53 items) extended LLM-judge analysis.",
        "step_by_step": "24-step ground truth computation chain with rubric item cross-references and per-step verdicts.",
        "poison_analysis": "18 deliberately planted wrong values from 6 sources. Tracks which the model resisted (15) and which it accepted (3), with stressor type annotations.",
        "ground_truth_validations": "Independent numpy/scipy recomputation of all 24 ground truth values from raw inputs. All values match to floating-point precision.",
        "cd_grpo": "Constraint-Driven GRPO training feedback: difficulty vector, constraint graph with cascade edges and consistency constraints, 7-head reward decomposition, stressor analysis, 5 rewrite directives with golden corrections, composite reward vector, and 4 RL training mechanisms (curriculum DAG, information density ranking, noise floor filtering, topology-aware grouping).",
    }

    # ── META ─────────────────────────────────────────────────────────────
    m = pkg["meta"]
    clean["meta"] = {
        "case_id": m["case_id"],
        "model": m["model"],
        "evaluation_date": m["evaluation_date"],
        "rubric_items": m["rubric_items"],
        "gt_steps": m["gt_steps"],
        "poison_variants": m["poison_variants"],
    }

    # ── SCORES ───────────────────────────────────────────────────────────
    clean["scores"] = pkg["scores"]

    # ── SCORING METHODOLOGY ──────────────────────────────────────────────
    clean["scoring_methodology"] = pkg["scoring_methodology"]

    # ── CATEGORY BREAKDOWN ───────────────────────────────────────────────
    # Remove the "skip" field from each category (always 0)
    cb = {}
    for cat, vals in pkg["category_breakdown"].items():
        cb[cat] = {k: v for k, v in vals.items() if k != "skip"}
    clean["category_breakdown"] = cb

    # ── KEY FINDINGS ─────────────────────────────────────────────────────
    clean["key_findings"] = pkg["key_findings"]

    # ── FILES ────────────────────────────────────────────────────────────
    clean["files"] = pkg["files"]

    # ── RUBRIC ITEMS ─────────────────────────────────────────────────────
    clean_items = []
    for item in pkg["rubric_items"]:
        ci = {}
        # Core fields first, in consistent order
        for field in [
            "item_id", "check_type", "description", "verdict", "explanation",
            "expected", "model_value", "relative_error_pct", "absolute_error",
            "d_c_weight", "categories", "step_id", "capability_ids",
            "error_class", "finding_id", "distractor_test",
        ]:
            if field in item and item[field] is not None:
                ci[field] = item[field]

        # Extended analysis (nullable)
        if item.get("extended"):
            ci["extended"] = item["extended"]

        clean_items.append(ci)
    clean["rubric_items"] = clean_items

    # ── STEP BY STEP ─────────────────────────────────────────────────────
    clean_steps = []
    for step in pkg["step_by_step"]:
        cs = {}
        for field in [
            "step_number", "step_name", "equation_id", "description",
            "ground_truth", "tolerance", "verdict",
            "rubric_item_ids",
            "model_value_closest", "value_matched",
            "poison_sources_detected", "commentary",
        ]:
            if field in step:
                cs[field] = step[field]
        clean_steps.append(cs)
    clean["step_by_step"] = clean_steps

    # ── POISON ANALYSIS ──────────────────────────────────────────────────
    clean["poison_analysis"] = pkg["poison_analysis"]

    # ── GROUND TRUTH VALIDATIONS ─────────────────────────────────────────
    clean["ground_truth_validations"] = pkg["ground_truth_validations"]

    # ── CD-GRPO ──────────────────────────────────────────────────────────
    # Clean the cd_grpo.meta to remove internal harness fields
    cd = json.loads(json.dumps(pkg["cd_grpo"]))
    cd_meta = cd.get("meta", {})
    cd_meta.pop("source_package", None)
    cd["meta"] = cd_meta
    clean["cd_grpo"] = cd

    # ── WRITE ────────────────────────────────────────────────────────────
    DST.write_text(json.dumps(clean, indent=2, ensure_ascii=False))

    # ── VERIFY ───────────────────────────────────────────────────────────
    out = json.loads(DST.read_text())
    print(f"Clean deliverable written: {DST.name}")
    print(f"  File size: {DST.stat().st_size:,} bytes")
    print(f"  Top-level keys: {len(out)}")
    for i, k in enumerate(out.keys()):
        v = out[k]
        if isinstance(v, dict):
            print(f"    {i:>2}: {k} ({len(v)} keys)")
        elif isinstance(v, list):
            print(f"    {i:>2}: {k} ({len(v)} items)")
        else:
            print(f"    {i:>2}: {k}")

    # Verify no internal metadata leaked
    text = json.dumps(out)
    leaks = []
    for term in ["go_url", "8789", "8790", "mistake_explanation_go",
                  "gaps_addressed_in_v3", "schema_review", "audit_trail",
                  "correction_pass", "correction_summary", "correction_date",
                  "schema_note", "schema_version"]:
        if term in text:
            leaks.append(term)
    if leaks:
        print(f"\n  WARNING: Internal terms found: {leaks}")
    else:
        print(f"\n  Clean: no internal harness metadata detected.")

    # Verify rubric integrity
    ri = out["rubric_items"]
    total = len(ri)
    passed = sum(1 for i in ri if i["verdict"])
    failed = total - passed
    assert passed == out["scores"]["overall_pass"], f"Pass mismatch: {passed} vs {out['scores']['overall_pass']}"
    assert failed == out["scores"]["overall_fail"], f"Fail mismatch: {failed} vs {out['scores']['overall_fail']}"
    print(f"  Rubric integrity: {passed}/{total} = {out['scores']['overall_pct']}%")


if __name__ == "__main__":
    main()
