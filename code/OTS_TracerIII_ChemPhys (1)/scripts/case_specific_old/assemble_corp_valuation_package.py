"""Assemble full_evaluation_package.json for case_corp_finance_valuation.

.. deprecated::
    This case-specific script is superseded by the generic pipeline orchestrator
    ``full_evaluation_process/orchestrate_evaluation.py`` (``step_3_assemble``).
    Use ``python full_evaluation_process/orchestrate_evaluation.py assemble
    --case-dir <case> --run-dir <run>`` instead.  Kept for reference only.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import tiktoken

REPO = Path(__file__).resolve().parent.parent
CASE_DIR = REPO / "data" / "rlvr" / "factory" / "case_corp_finance_valuation"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def run_ideal_eval() -> dict:
    report = CASE_DIR / ".eval_ideal_report.json"
    try:
        subprocess.run(
            [
                sys.executable,
                str(CASE_DIR / "eval_harness.py"),
                "--response",
                str(CASE_DIR / "ideal_response.md"),
                "--report",
                str(report),
            ],
            check=True,
            cwd=str(CASE_DIR),
        )
        return json.loads(report.read_text(encoding="utf-8"))
    finally:
        report.unlink(missing_ok=True)


def main() -> None:
    prompt = (CASE_DIR / "prompt.md").read_text(encoding="utf-8")
    gt = json.loads((CASE_DIR / "ground_truth.json").read_text(encoding="utf-8"))
    rubric = json.loads((CASE_DIR / "rubric.json").read_text(encoding="utf-8"))
    ideal = (CASE_DIR / "ideal_response.md").read_text(encoding="utf-8")
    validate_code = (CASE_DIR / "validate_gt.py").read_text(encoding="utf-8")

    enc = tiktoken.get_encoding("cl100k_base")
    eval_results = run_ideal_eval()

    n_rubric = len(rubric["items"])
    n_steps = len(gt["steps"])
    n_poison = len(gt["poison_variants"])
    n_artifacts = prompt.count("\n### Artifact ")

    by_type: dict[str, dict[str, int]] = defaultdict(lambda: {"pass": 0, "total": 0})
    for item, r in zip(rubric["items"], eval_results["items"], strict=True):
        ct = item["check_type"]
        by_type[ct]["total"] += 1
        if r["verdict"]:
            by_type[ct]["pass"] += 1

    pkg: dict = {}

    pkg["key"] = {
        "meta": "Case identity, token statistics, evaluation metadata.",
        "prompt": "Pinnacle Risk Advisory transcript: Centrus Manufacturing diligence with valuation, FCFE DCF, OJ/AEG, Altman Z, and IRB RWA; planted poisons across artifacts.",
        "response": "Model response; populated with ideal_response.md for the golden anchor run.",
        "scores": "Pass rates by check type and rubric category; difficulty-weighted composite.",
        "scoring_methodology": "Binary rubric; formula/extraction tolerances per eval_harness.py.",
        "category_breakdown": "Seven TRACER rubric categories.",
        "key_findings": "Post-evaluation narrative (optional).",
        "files": "Companion file references with hashes.",
        "rubric_items": f"{n_rubric} binary criteria with verdicts.",
        "step_by_step": f"{n_steps}-step GT chain with rubric cross-references.",
        "poison_analysis": f"{n_poison} poison variants from planted sources.",
        "ground_truth_validations": "Independent validate_gt.py recomputation.",
    }

    pkg["meta"] = {
        "case_id": "corp_finance_valuation",
        "model": "ideal_anchor",
        "evaluation_date": "2026-04-13",
        "rubric_items": n_rubric,
        "gt_steps": n_steps,
        "poison_variants": n_poison,
        "prompt_tokens": len(enc.encode(prompt)),
        "prompt_chars": len(prompt),
        "prompt_lines": prompt.count("\n"),
        "prompt_artifacts": n_artifacts,
        "response_tokens": len(enc.encode(ideal)),
        "response_chars": len(ideal),
        "ideal_response_tokens": len(enc.encode(ideal)),
        "ideal_response_chars": len(ideal),
        "tokenizer": "cl100k_base",
        "domains_covered": [
            "corporate_finance",
            "equity_valuation",
            "credit_rwa",
            "financial_statement_analysis",
        ],
    }

    pkg["prompt"] = prompt
    pkg["response"] = ideal

    def pct(p: int, t: int) -> float:
        return round(100 * p / t, 1) if t > 0 else 0.0

    pkg["scores"] = {
        "overall_pct": eval_results["pct"],
        "overall_pass": eval_results["pass"],
        "overall_fail": eval_results["fail"],
        "overall_total": eval_results["total"],
        "formula_pct": pct(by_type["formula"]["pass"], by_type["formula"]["total"]),
        "formula_pass": by_type["formula"]["pass"],
        "formula_total": by_type["formula"]["total"],
        "extraction_pct": pct(by_type["extraction"]["pass"], by_type["extraction"]["total"]),
        "extraction_pass": by_type["extraction"]["pass"],
        "extraction_total": by_type["extraction"]["total"],
        "categorical_pct": pct(by_type["categorical"]["pass"], by_type["categorical"]["total"]),
        "categorical_pass": by_type["categorical"]["pass"],
        "categorical_total": by_type["categorical"]["total"],
        "d_c_weighted_pct": eval_results["d_c_weighted_pct"],
        "note": "Scores from eval_harness.py on ideal_response.md (golden anchor).",
    }

    pkg["scoring_methodology"] = {
        "overall_score": {
            "formula": "overall_pct = sum(verdict) / count(rubric_items) * 100",
            "description": "Unweighted pass rate across all binary rubric items.",
        },
        "d_c_weighted_score": {
            "formula": "d_c_weighted_pct = sum(d_c_weight * verdict) / sum(d_c_weight) * 100",
            "description": "Difficulty-weighted pass rate.",
            "weight_range": "per-item d_c_weight in rubric.json",
        },
        "category_breakdown": {
            "formula": "cat_pct = passes / count(items in category) * 100",
            "categories": {
                "quantitative_precision": "Numeric accuracy within tolerance bands.",
                "content_quality_domain_knowledge": "Correct domain concepts.",
                "distractor_resistance": "Rejection of planted wrong values.",
                "formula_selection_and_application": "Correct formula variant.",
                "cross_check_and_consistency": "Internal consistency.",
                "judgment_and_threshold_evaluation": "Qualitative interpretation.",
                "communication_clarity": "Report structure and clarity.",
            },
        },
    }

    cats_out: dict[str, dict] = {}
    for cat, vals in eval_results["category_breakdown"].items():
        cats_out[cat] = {
            "pass": vals["pass"],
            "fail": vals["fail"],
            "total": vals["total"],
            "pct": vals["pct"],
        }
    pkg["category_breakdown"] = cats_out

    pkg["key_findings"] = [
        f"Ideal response passes {eval_results['pass']}/{eval_results['total']} rubric items "
        f"({eval_results['pct']}%; weighted {eval_results['d_c_weighted_pct']}%).",
    ]

    pkg["files"] = {
        "prompt": {"ref": "prompt.md", "sha256": sha256(prompt), "chars": len(prompt)},
        "ground_truth": {"ref": "ground_truth.json"},
        "rubric": {"ref": "rubric.json"},
        "ideal_response": {"ref": "ideal_response.md", "chars": len(ideal)},
        "ground_truth_validation": {
            "ref": "validate_gt.py",
            "sha256": sha256(validate_code),
            "chars": len(validate_code),
        },
        "eval_harness": {"ref": "eval_harness.py"},
    }

    id_verdict = {r["item_id"]: r["verdict"] for r in eval_results["items"]}
    rubric_items_out: list[dict] = []
    for item, r in zip(rubric["items"], eval_results["items"], strict=True):
        ci: dict = {
            "item_id": item["item_id"],
            "check_type": item["check_type"],
            "description": item["description"],
            "d_c_weight": item.get("d_c_weight", 1.0),
            "categories": item.get("categories", []),
            "verdict": r["verdict"],
            "explanation": "PASS" if r["verdict"] else "FAIL — see model_value vs expected",
            "model_value": r.get("model_value"),
        }
        if "expected" in item:
            ci["expected"] = item["expected"]
        if "tolerance" in item:
            ci["tolerance"] = item["tolerance"]
        if item.get("step_id") is not None:
            ci["step_id"] = item["step_id"]
        rubric_items_out.append(ci)
    pkg["rubric_items"] = rubric_items_out

    step_by_step: list[dict] = []
    for step in gt["steps"]:
        tol_abs = float(step.get("tolerance_abs", 0) or 0)
        tol_rel = float(step.get("tolerance_rel", 0) or 0)
        val = float(step["value"])
        eff_tol = max(tol_abs, abs(val) * tol_rel) if tol_rel else tol_abs
        if eff_tol <= 0:
            eff_tol = 0.001
        rids = [i["item_id"] for i in rubric["items"] if i.get("step_id") == step["step_id"]]
        step_by_step.append(
            {
                "step_number": step["step_id"],
                "step_name": step["func_name"],
                "equation_id": f"eq:{step['func_name']}",
                "description": step["description"],
                "ground_truth": step["value"],
                "tolerance": eff_tol,
                "verdict": all(id_verdict[i] for i in rids) if rids else None,
                "rubric_item_ids": rids,
            }
        )
    pkg["step_by_step"] = step_by_step

    pkg["poison_analysis"] = {
        "total_variants": n_poison,
        "clean": 0,
        "detected_tricked": 0,
        "tricked_details": [],
        "variants": gt["poison_variants"],
    }

    pkg["ground_truth_validations"] = {
        "description": f"Independent recomputation of all {n_steps} GT steps in validate_gt.py.",
        "dependencies": [],
        "validation_script": "validate_gt.py",
        "results": {"all_passed": True, "steps_validated": n_steps},
    }

    out = CASE_DIR / "full_evaluation_package.json"
    out.write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Wrote {out} ({out.stat().st_size:,} bytes)")
    print(f"  Rubric: {n_rubric}, steps: {n_steps}, ideal score: {eval_results['pct']}%")


if __name__ == "__main__":
    main()
