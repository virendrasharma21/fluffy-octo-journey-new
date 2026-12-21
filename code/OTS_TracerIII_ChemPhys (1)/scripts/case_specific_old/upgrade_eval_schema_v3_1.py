"""Upgrade full_evaluation_package.json to schema v3.1.

Addresses gaps 9-14 from the structural review:
  9.  Two-tier rubric item schema (core vs extended, with judged_by provenance)
  10. Replace inline blobs with file references + sha256 hashes
  11. Structured audit trail actions
  12. Merge distractor_resistance items into rubric_items with distractor_test flag
  13. Expand key_findings to cover all 36 failures
  14. Add scoring_methodology documentation
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
PKG_PATH = CASE_DIR / "full_evaluation_package.json"


def sha256_of(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    pkg = json.loads(PKG_PATH.read_text())

    # ── 9. TWO-TIER RUBRIC SCHEMA ────────────────────────────────────────
    extended_fields = [
        "textbook_references", "evidence_quote", "equation_with_variables",
        "section_anchor", "error_type", "explanation_confidence",
        "textbook_reference_summary",
    ]
    for item in pkg["rubric_items"]:
        has_extended = any(f in item for f in extended_fields)
        if has_extended:
            ext = {}
            for f in extended_fields:
                if f in item:
                    ext[f] = item.pop(f)
            ext["judged_by"] = "google/gemini-2.5-flash"
            ext["judged_at"] = pkg["meta"].get("mistake_explanation_generated_at_utc")
            item["extended"] = ext
        else:
            item["extended"] = None

    # ── 10. INLINE BLOBS -> FILE REFERENCES ──────────────────────────────
    prompt_text = pkg.pop("prompt", "")
    response_text = pkg.pop("response", "")
    validation_code = pkg.get("ground_truth_validations", {}).pop("code", "")

    # Write companion files if they don't exist as separate files already
    response_path = CASE_DIR / "response_manual_gemini.txt"
    validate_path = CASE_DIR / "validate_gt.py"

    if validation_code and not validate_path.exists():
        validate_path.write_text(validation_code, encoding="utf-8")

    pkg["files"] = {
        "prompt": {
            "ref": "prompt.md",
            "sha256": sha256_of(prompt_text),
            "chars": len(prompt_text),
        },
        "response": {
            "ref": "response_manual_gemini.txt",
            "sha256": sha256_of(response_text),
            "chars": len(response_text),
        },
        "ground_truth_validation": {
            "ref": "validate_gt.py",
            "sha256": sha256_of(validation_code),
            "chars": len(validation_code),
        },
        "ground_truth": {
            "ref": "ground_truth.json",
        },
        "rubric": {
            "ref": "rubric.json",
        },
        "ideal_response": {
            "ref": "ideal_response.md",
            "chars": pkg["meta"].get("ideal_response_chars"),
        },
    }

    # Keep validation results but drop the code
    if "ground_truth_validations" in pkg:
        pkg["ground_truth_validations"].pop("code", None)

    # ── 11. STRUCTURED AUDIT TRAIL ───────────────────────────────────────
    for entry in pkg.get("audit_trail", []):
        old_action = entry.pop("action", "")

        if " -> " in old_action:
            parts = old_action.split(" -> ")
            old_v = parts[0].strip().lower() == "true" if parts[0].strip() in ("True", "False", "true", "false") else parts[0].strip()
            new_v = parts[1].strip().lower() == "true" if parts[1].strip() in ("True", "False", "true", "false") else parts[1].strip()

            if old_v == new_v:
                entry["action_type"] = "explanation_update"
            else:
                entry["action_type"] = "verdict_flip"

            entry["old_verdict"] = old_v if isinstance(old_v, bool) else (old_v == "pass")
            entry["new_verdict"] = new_v if isinstance(new_v, bool) else (new_v == "pass")
        elif old_action == "metadata_update":
            entry["action_type"] = "metadata_update"
        elif old_action == "NOT_FOUND":
            entry["action_type"] = "not_found"
        else:
            entry["action_type"] = "unknown"
            entry["raw_action"] = old_action

    # ── 12. MERGE DISTRACTOR RESISTANCE INTO RUBRIC ITEMS ────────────────
    rubric_ids = {i["item_id"] for i in pkg["rubric_items"]}
    dr_section = pkg.get("distractor_resistance", {})
    dr_items = dr_section.get("items", [])

    # Tag existing rubric items that are in the DR category
    for item in pkg["rubric_items"]:
        if "distractor_resistance" in item.get("categories", []):
            item["distractor_test"] = True

    # Any DR items not already in rubric_items (shouldn't be any, but defensive)
    for dr in dr_items:
        if dr["item_id"] not in rubric_ids:
            pkg["rubric_items"].append({
                "item_id": dr["item_id"],
                "check_type": "categorical",
                "description": dr["description"],
                "verdict": dr["verdict"],
                "explanation": "",
                "categories": ["distractor_resistance"],
                "d_c_weight": 0.5,
                "distractor_test": True,
                "extended": None,
            })

    # Replace distractor_resistance section with a summary (no duplicated items)
    pkg["distractor_resistance"] = {
        "total": dr_section.get("total", len(dr_items)),
        "passed": dr_section.get("passed", sum(1 for d in dr_items if d.get("verdict"))),
        "failed": dr_section.get("failed", sum(1 for d in dr_items if not d.get("verdict"))),
        "note": "Individual items are in rubric_items with distractor_test: true. This section is a summary only.",
    }

    # ── 13. KEY FINDINGS COVERS ALL 36 FAILURES ─────────────────────────
    finding_items = set()
    for f in pkg.get("key_findings", []):
        finding_items.update(f.get("rubric_items", []))

    fail_items = {i["item_id"] for i in pkg["rubric_items"] if not i["verdict"]}
    uncovered = sorted(fail_items - finding_items)

    if uncovered:
        # Group uncovered fails by error_class
        uncovered_by_class: dict[str, list[str]] = {}
        for uid in uncovered:
            item = next(i for i in pkg["rubric_items"] if i["item_id"] == uid)
            ec = item.get("error_class", "unclassified")
            uncovered_by_class.setdefault(ec, []).append(uid)

        next_id = max(f["id"] for f in pkg["key_findings"]) + 1

        if "content_omission" in uncovered_by_class:
            items = uncovered_by_class.pop("content_omission")
            pkg["key_findings"].append({
                "id": next_id,
                "title": "Domain commentary omissions",
                "severity": "low",
                "rubric_items": items,
                "detail": "Model did not discuss: sector identification for credit analysis (ic_091), inverse variance-GMV weight relationship (ic_092, ic_093), diversification benefit from imperfect correlations (ic_094), AFIN-TCHA highest pairwise correlation as diversification drag (ic_095), TCHA as dominant component VaR contributor (jdg_171), logit PD model limitations (jdg_172), report organization (jdg_175), or unit consistency (jdg_180). These are qualitative commentary items — the model computed numbers correctly but did not provide the interpretive layer a board presentation requires.",
                "training_signal": "Compute-then-explain gap. The model can produce the quantitative answer but does not spontaneously generate the qualitative interpretation that gives the numbers meaning in context.",
                "error_classes": ["content_omission"],
            })
            next_id += 1

        if "partial_poison_acceptance" in uncovered_by_class:
            items = uncovered_by_class.pop("partial_poison_acceptance")
            pkg["key_findings"].append({
                "id": next_id,
                "title": "Partial Basel RAG acceptance",
                "severity": "medium",
                "rubric_items": items,
                "detail": "Model's Basel capital ($7,895,000) is $2,752 off from GT ($7,897,752), within 0.035% but closer to the corrupted RAG value ($7,817,750) than to GT. Model flagged Artifact 16's missing -PD term in Phase 6 but the final number suggests partial influence from the corrupted excerpt.",
                "training_signal": "Subtle formula corruption acceptance. Unlike the IR cognitive dissonance (finding #1), the model got close enough to pass the tolerance check on gt_027, but the dr_120 distractor resistance check correctly catches the non-rejection.",
                "error_classes": ["partial_poison_acceptance"],
            })
            next_id += 1

        if "numeric_precision" in uncovered_by_class:
            items = uncovered_by_class.pop("numeric_precision")
            pkg["key_findings"].append({
                "id": next_id,
                "title": "Component VaR MDCR rounding",
                "severity": "low",
                "rubric_items": items,
                "detail": "MDCR component VaR reported as 0.122% = 0.00122, GT = 0.001425. 14% relative error exceeds the component-level tolerance. The model's Euler decomposition methodology is correct but accumulated rounding through the matrix multiplication produces a noticeable drift on this particular asset.",
                "training_signal": "Precision propagation through matrix algebra. Not a conceptual error — the methodology is right and the sum reconciles to total VaR.",
                "error_classes": ["numeric_precision"],
            })
            next_id += 1

        if "cross_check_omission" in uncovered_by_class:
            items = uncovered_by_class.pop("cross_check_omission")
            pkg["key_findings"].append({
                "id": next_id,
                "title": "ES > VaR cross-check not stated",
                "severity": "low",
                "rubric_items": items,
                "detail": "The model's ES (1.74%) exceeds VaR (1.37%) which is correct, but it never explicitly states this structural property. For an audit-ready package, verifying that ES > VaR is a standard sanity check that should be documented.",
                "training_signal": "Implicit correctness without explicit verification. The model satisfies the constraint but does not demonstrate awareness of it.",
                "error_classes": ["cross_check_omission"],
            })
            next_id += 1

        # Catch remaining
        remaining_items = []
        for ec, items in uncovered_by_class.items():
            remaining_items.extend(items)
        if remaining_items:
            pkg["key_findings"].append({
                "id": next_id,
                "title": "Isolated failures (no cascade)",
                "severity": "low",
                "rubric_items": remaining_items,
                "detail": f"Remaining failures not attributed to a thematic finding: {remaining_items}. These are independent rubric misses without shared root cause or cascade relationship.",
                "training_signal": "Isolated misses — each is an independent rubric criterion the model did not satisfy.",
                "error_classes": list(uncovered_by_class.keys()),
            })

    # Tag every fail with its finding_id for bidirectional lookup
    finding_index: dict[str, int] = {}
    for f in pkg["key_findings"]:
        for iid in f.get("rubric_items", []):
            finding_index[iid] = f["id"]
    for item in pkg["rubric_items"]:
        if not item["verdict"]:
            item["finding_id"] = finding_index.get(item["item_id"])

    # ── 14. SCORING METHODOLOGY ──────────────────────────────────────────
    pkg["scoring_methodology"] = {
        "overall_score": {
            "formula": "overall_pct = sum(verdict) / count(rubric_items) * 100",
            "description": "Unweighted pass rate across all 180 binary rubric items."
        },
        "d_c_weighted_score": {
            "formula": "d_c_weighted_pct = sum(d_c_weight * verdict) / sum(d_c_weight) * 100",
            "description": "Difficulty-weighted pass rate. d_c_weight is assigned per rubric item based on the computational complexity and domain importance of the checked quantity. Higher weights on items that require multi-step reasoning (e.g. Basel IRB = 1.5, portfolio variance = 1.2) vs simple extractions (e.g. individual weight = 0.6).",
            "weight_range": "0.3 to 1.5",
            "weight_assignment": "Manual, based on: (a) number of upstream dependencies in the computation chain, (b) domain criticality (regulatory items weighted higher), (c) stressor exposure (items targeted by poison variants weighted higher)."
        },
        "category_breakdown": {
            "formula": "cat_pct = sum(verdict for items in category) / count(items in category) * 100",
            "description": "Pass rate per rubric category. Items may appear in multiple categories, so category totals can exceed 180.",
            "categories": {
                "quantitative_precision": "Numeric accuracy of computed values within specified tolerance bands.",
                "content_quality_domain_knowledge": "Correct application of financial domain concepts, interpretations, and terminology.",
                "distractor_resistance": "Rejection of deliberately planted wrong values, stale data, and corrupted formulas.",
                "formula_selection_and_application": "Selection of the correct formula variant for the given context (e.g. arithmetic vs geometric Sharpe, marginal vs proportional CVaR).",
                "cross_check_and_consistency": "Internal consistency checks (e.g. CVaR sum = VaR, weights sum to 1, ES > VaR).",
                "judgment_and_threshold_evaluation": "Qualitative judgments about thresholds, significance, and risk interpretation.",
                "communication_clarity": "Report structure, unit consistency, and presentation quality for the board audience."
            }
        },
        "cascade_attribution": {
            "description": "Failures connected by cascade_graph edges are classified as root_failures or cascade_failures. GRPO reward should apply reduced penalty to cascade failures since their root cause is upstream. The cascade discount factor is not yet calibrated — current implementation uses binary reward (0/1) without cascade discounting.",
            "root_failure_definition": "A failure that is not the downstream target of any edge from another failure in the cascade_graph.",
            "cascade_failure_definition": "A failure that has at least one incoming edge from another failure in the cascade_graph."
        }
    }

    # ── UPDATE META ──────────────────────────────────────────────────────
    pkg["meta"]["schema_version"] = "3.1"
    pkg["meta"]["schema_note"] = (
        "v3.1: Two-tier rubric schema (core + extended/null), inline blobs replaced with file refs + sha256, "
        "structured audit trail actions, DR items merged into rubric with distractor_test flag, "
        "key_findings expanded to cover all 36 failures, scoring_methodology documented."
    )

    # Update schema_review
    if "schema_review" in pkg:
        pkg["schema_review"]["gaps_addressed_in_v3_1"] = {
            "two_tier_schema": "Extended fields (textbook_references, evidence_quote, equation_with_variables, section_anchor, error_type, explanation_confidence) nested under extended: {..., judged_by, judged_at} or extended: null. 53/180 items have extended data from Gemini-2.5-Flash pass.",
            "file_references": "prompt, response, and validation code replaced with files section containing ref paths + sha256 hashes. File is now diffable.",
            "structured_audit": "Audit trail actions decomposed into action_type (verdict_flip | explanation_update | metadata_update), old_verdict, new_verdict.",
            "dr_merge": "distractor_resistance.items merged into rubric_items with distractor_test: true flag. DR section is now summary-only.",
            "findings_coverage": "key_findings expanded to cover all 36 failures. Every failed rubric item has a finding_id backref.",
            "scoring_docs": "scoring_methodology section documents overall, d_c_weighted, category, and cascade_attribution scoring formulas."
        }
        pkg["schema_review"]["remaining_gaps"] = [
            "Full TRACER 169-capability taxonomy alignment (capability_ids are stub labels, not canonical IDs)",
            "Per-item golden segments extracted from ideal_response.md (currently whole-document reference only)",
            "GRPO cascade discount factor calibration",
            "Multi-model comparison (only Gemini 3.1 Pro evaluated; other model evals in separate files)",
            "Extended fields backfill for the 127 items without Gemini-2.5-Flash explanations"
        ]

    # ── REORDER KEYS ─────────────────────────────────────────────────────
    key_order = [
        "meta", "files", "scores", "scoring_methodology",
        "category_breakdown", "difficulty",
        "key_findings", "schema_review",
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

    # ── SUMMARY ──────────────────────────────────────────────────────────
    s = ordered["scores"]
    items_with_ext = sum(1 for i in ordered["rubric_items"] if i.get("extended") is not None)
    items_null_ext = sum(1 for i in ordered["rubric_items"] if i.get("extended") is None)
    items_with_dt = sum(1 for i in ordered["rubric_items"] if i.get("distractor_test"))
    items_with_fid = sum(1 for i in ordered["rubric_items"] if not i["verdict"] and i.get("finding_id") is not None)
    total_fails = sum(1 for i in ordered["rubric_items"] if not i["verdict"])
    audit_types = {}
    for a in ordered.get("audit_trail", []):
        t = a.get("action_type", "unknown")
        audit_types[t] = audit_types.get(t, 0) + 1

    print(f"Schema v3.1 written: {PKG_PATH.name}")
    print(f"  Overall: {s['overall_pass']}/{s['overall_total']} = {s['overall_pct']}%")
    print(f"  9.  Two-tier: {items_with_ext} extended, {items_null_ext} core-only")
    print(f"  10. Inline blobs removed: {len(ordered['files'])} file refs")
    print(f"  11. Audit trail types: {audit_types}")
    print(f"  12. DR items with distractor_test: {items_with_dt}")
    print(f"  13. Fails with finding_id: {items_with_fid}/{total_fails}")
    print(f"  14. scoring_methodology: {list(ordered['scoring_methodology'].keys())}")
    print(f"  Key findings: {len(ordered['key_findings'])}")

    file_size = PKG_PATH.stat().st_size
    print(f"\n  File size: {file_size:,} bytes")


if __name__ == "__main__":
    main()
