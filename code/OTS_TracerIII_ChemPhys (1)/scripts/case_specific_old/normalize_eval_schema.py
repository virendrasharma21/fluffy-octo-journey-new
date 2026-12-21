"""Normalize the evaluation package schema.

Transforms:
  - status ("pass"/"fail") + verdict_detail -> verdict (bool) + explanation (str)
  - Strips "CORRECT: ", "WRONG: ", "SATISFIED: " prefixes from explanations
  - Merges failure_explanation into explanation for fail items (deduplicates)
  - Removes the now-redundant status, verdict_detail, failure_explanation fields
  - Applies to rubric_items, distractor_resistance.items, and step_by_step
  - Removes duplicate "equation with variables" key (keeps equation_with_variables)
"""
from __future__ import annotations

import json
import re
from pathlib import Path

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
SRC = CASE_DIR / "full_evaluation_package.json"
DST = CASE_DIR / "full_evaluation_package.json"

VERDICT_PREFIXES = re.compile(
    r"^(CORRECT|WRONG|SATISFIED|CORRECTED UNIT MISMATCH|CORRECTED):\s*", re.IGNORECASE
)


def strip_prefix(s: str) -> str:
    return VERDICT_PREFIXES.sub("", s).strip() if s else ""


def normalize_item(item: dict) -> None:
    """Convert status/verdict_detail -> verdict/explanation on a single item."""
    old_status = item.pop("status", None)
    old_verdict_detail = item.pop("verdict_detail", "")
    old_failure_explanation = item.pop("failure_explanation", "")

    item["verdict"] = old_status == "pass"

    detail_clean = strip_prefix(old_verdict_detail)

    if item["verdict"]:
        item["explanation"] = detail_clean
    else:
        # For fails, prefer the richer failure_explanation if it differs
        fail_clean = strip_prefix(old_failure_explanation) if old_failure_explanation else ""
        if fail_clean and fail_clean != detail_clean:
            item["explanation"] = fail_clean
        else:
            item["explanation"] = detail_clean

    # Remove the duplicate "equation with variables" key (space in name)
    item.pop("equation with variables", None)


def normalize_dr_item(item: dict) -> None:
    """Convert distractor_resistance items (simpler schema)."""
    old_status = item.pop("status", None)
    item["verdict"] = old_status == "pass"


def normalize_step(step: dict) -> None:
    """Convert step_by_step verdict field."""
    old_verdict = step.pop("verdict", None)
    if old_verdict == "pass":
        step["verdict"] = True
    elif old_verdict == "fail":
        step["verdict"] = False
    else:
        step["verdict"] = None


def recompute_scores(pkg: dict) -> None:
    """Recompute scores using the new verdict (bool) field."""
    items = pkg["rubric_items"]
    total = len(items)
    passed = sum(1 for i in items if i["verdict"])
    failed = total - passed

    formula_items = [i for i in items if i.get("check_type") == "formula"]
    extraction_items = [i for i in items if i.get("check_type") == "extraction"]
    categorical_items = [i for i in items if i.get("check_type") == "categorical"]

    def pct(p: int, t: int) -> float:
        return round(p / t * 100, 1) if t > 0 else 0.0

    fp = sum(1 for i in formula_items if i["verdict"])
    ep = sum(1 for i in extraction_items if i["verdict"])
    cp = sum(1 for i in categorical_items if i["verdict"])

    pkg["scores"] = {
        "overall_pct": round(passed / total * 100, 2),
        "overall_pass": passed,
        "overall_fail": failed,
        "overall_total": total,
        "formula_pct": pct(fp, len(formula_items)),
        "formula_pass": fp,
        "formula_total": len(formula_items),
        "extraction_pct": pct(ep, len(extraction_items)),
        "extraction_pass": ep,
        "extraction_total": len(extraction_items),
        "categorical_pct": pct(cp, len(categorical_items)),
        "categorical_pass": cp,
        "categorical_total": len(categorical_items),
    }

    dc_pass = sum(i.get("d_c_weight", 1.0) for i in items if i["verdict"])
    dc_total = sum(i.get("d_c_weight", 1.0) for i in items)
    pkg["scores"]["d_c_weighted_pass"] = round(dc_pass, 1)
    pkg["scores"]["d_c_weighted_total"] = round(dc_total, 1)
    pkg["scores"]["d_c_weighted_pct"] = round(dc_pass / dc_total * 100, 1) if dc_total else 0.0

    cats: dict[str, dict] = {}
    for item in items:
        for cat in item.get("categories", []):
            if cat not in cats:
                cats[cat] = {"pass": 0, "fail": 0, "total": 0}
            cats[cat]["total"] += 1
            cats[cat]["pass" if item["verdict"] else "fail"] += 1
    for v in cats.values():
        v["pct"] = round(v["pass"] / v["total"] * 100, 1) if v["total"] else 0.0

    pkg["category_breakdown"] = cats

    if "distractor_resistance" in pkg and "items" in pkg["distractor_resistance"]:
        dr = pkg["distractor_resistance"]
        dr["passed"] = sum(1 for i in dr["items"] if i["verdict"])
        dr["failed"] = len(dr["items"]) - dr["passed"]


def main() -> None:
    with open(SRC) as f:
        pkg = json.load(f)

    for item in pkg["rubric_items"]:
        normalize_item(item)

    if "distractor_resistance" in pkg and "items" in pkg["distractor_resistance"]:
        for item in pkg["distractor_resistance"]["items"]:
            normalize_dr_item(item)

    for step in pkg.get("step_by_step", []):
        normalize_step(step)

    # Normalize audit trail entries too
    for entry in pkg.get("audit_trail", []):
        action = entry.get("action", "")
        if "pass" in action or "fail" in action:
            parts = action.split(" -> ")
            if len(parts) == 2:
                entry["action"] = f"{parts[0] == 'pass'} -> {parts[1] == 'pass'}"

    recompute_scores(pkg)

    pkg["meta"]["schema_version"] = "2.0"
    pkg["meta"]["schema_note"] = "verdict is boolean (true=pass, false=fail). explanation is the human-readable reason."

    with open(DST, "w") as f:
        json.dump(pkg, f, indent=2, ensure_ascii=False)

    s = pkg["scores"]
    print(f"Schema normalized: {DST.name}")
    print(f"  Overall: {s['overall_pass']}/{s['overall_total']} = {s['overall_pct']}%")

    sample = pkg["rubric_items"][0]
    print(f"\n  Sample rubric item (gt_001):")
    print(f"    verdict: {sample['verdict']}")
    print(f"    explanation: {sample['explanation'][:80]}")
    assert "status" not in sample, "status field should be removed"
    assert "verdict_detail" not in sample, "verdict_detail field should be removed"
    assert "failure_explanation" not in sample, "failure_explanation field should be removed"

    fail_sample = next(i for i in pkg["rubric_items"] if not i["verdict"])
    print(f"\n  Sample fail item ({fail_sample['item_id']}):")
    print(f"    verdict: {fail_sample['verdict']}")
    print(f"    explanation: {fail_sample['explanation'][:120]}")
    assert "status" not in fail_sample
    assert "verdict_detail" not in fail_sample


if __name__ == "__main__":
    main()
