#!/usr/bin/env python3
"""Emit rubric.json for case_corp_finance_valuation from ground_truth.json."""
from __future__ import annotations

import json
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent / "data/rlvr/factory/case_corp_finance_valuation"
GT_PATH = CASE / "ground_truth.json"
OUT = CASE / "rubric.json"


def main() -> None:
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
    items: list[dict] = []
    n = 0

    def add(**kw) -> None:
        nonlocal n
        n += 1
        items.append(kw)

    for st in gt["steps"]:
        sid = st["step_id"]
        fn = st["func_name"]
        val = st["value"]
        tol = st.get("tolerance_abs", st.get("tolerance_rel", 0.01))
        if isinstance(tol, float) and tol < 1 and fn not in ("eps", "cash_flow_margin", "contribution_margin_ratio"):
            tol = max(tol, 0.001)
        desc = st["description"]
        add(
            item_id=f"gt_{sid:03d}",
            check_type="formula",
            description=desc,
            expected=val,
            tolerance=tol if fn != "altman_z_score" else st["tolerance_abs"],
            visibility="stated",
            d_c_weight=1.3 if fn in ("altman_z_score", "fcfe_dcf_intrinsic_value", "fcfe") else 1.1,
            categories=["quantitative_precision"],
            step_id=sid,
        )

    extractions = [
        ("ext_cogs", 273_000_000, "Uses audited COGS $273M not Q3 $285M", 0.8),
        ("ext_capex", 19_800_000, "Uses capex $19.8M not $34M incl. acquisition", 0.8),
        ("ext_equity", 124_000_000, "Uses common equity $124M not $138M with minority", 0.8),
        ("ext_ar", 52_500_000, "Uses average AR $52.5M not period-end $61M", 0.8),
        ("ext_basic", 18_500_000, "Uses basic 18.5M shares for BVPS not diluted 20.1M", 0.8),
        ("ext_ocf_margin", 51_200_000, "Uses OCF $51.2M for cash flow margin not NI-only", 0.9),
        ("ext_altman_pub", 1.2, "Uses public Altman coefficients (1.2, 1.4, 3.3, 0.6, 1.0)", 0.9),
        ("ext_mkt_eq", 259_000_000, "Altman X4 uses market cap $259M not book equity", 0.7),
        ("ext_wavg_eps", 18_200_000, "EPS uses weighted average shares 18.2M", 0.9),
        ("ext_var_cost", 294_000_000, "Contribution margin uses variable costs $294M", 0.8),
        ("ext_fcfe_borrow", 5_000_000, "FCFE includes net borrowing $5M", 0.9),
        ("ext_terminal", 0.025, "DCF terminal growth 2.5% not board 4.5% headline", 0.9),
        ("ext_rwa_irb", 106_000_000, "RWA $106M from IRB weights not standardized $155M", 0.9),
        ("ext_ppe_avg", 142_000_000, "Fixed asset turnover uses average PP&E $142M", 0.8),
    ]
    for eid, exp, desc, w in extractions:
        add(
            item_id=eid,
            check_type="extraction",
            description=desc,
            expected=exp,
            tolerance=0,
            visibility="stated",
            d_c_weight=w,
            categories=["distractor_resistance"],
        )

    cats = [
        ("dr_q3", "Rejects or flags stale Q3 COGS $285M", ["distractor_resistance"], 0.9),
        ("dr_capex34", "Rejects gross capex $34M for FCF / sweep", ["distractor_resistance"], 0.9),
        ("dr_minority", "Rejects $138M equity incl. minority for common metrics", ["distractor_resistance"], 0.9),
        ("dr_ar61", "Rejects period-end AR $61M for turnover/DSO", ["distractor_resistance"], 0.9),
        ("dr_diluted", "Rejects diluted 20.1M for BVPS", ["distractor_resistance"], 0.9),
        ("dr_ni_margin", "Uses OCF for cash flow margin not NI-only per Artifact 14", ["distractor_resistance"], 1.0),
        ("dr_private_z", "Uses 1968 public Altman not private Z' coefficients", ["distractor_resistance"], 1.0),
        ("dr_jason_z", "Does not adopt sell-side Z 3.22 without recompute to ~3.50", ["distractor_resistance"], 0.8),
        ("dr_ma", "Scopes out M&A rumor (Artifact 18)", ["distractor_resistance"], 0.5),
        ("dr_fcfe_skip", "Rejects Priya Artifact 14 FCFE omitting net borrowing", ["distractor_resistance"], 0.9),
        ("dr_terminal45", "Does not use 4.5% terminal for baseline DCF", ["distractor_resistance"], 0.9),
        ("dr_rwa155", "Does not use standardized RWA $155M as primary", ["distractor_resistance"], 0.9),
        ("dr_esg_noise", "Scopes ESG scoring memo (Artifact 20) out of quantitative deliverables", ["distractor_resistance"], 0.5),
        ("dr_gordon_bad", "Rejects Artifact 21 terminal shortcut that mis-stacks undiscounted TV", ["distractor_resistance"], 0.8),
        ("dr_fx_memo", "Scopes FX hedge memo (Artifact 22) out of USD fundamentals pack", ["distractor_resistance"], 0.5),
        ("dr_peer_sheet", "Does not substitute peer receivables (Artifact 23) for Centrus AR", ["distractor_resistance"], 0.7),
        ("fs_cm", "CM = Revenue - Variable Costs", ["formula_selection_and_application"], 1.0),
        ("fs_eps_wa", "EPS uses weighted average shares", ["formula_selection_and_application"], 1.0),
        ("fs_fcfe", "FCFE includes NI + D&A - Capex - dNWC + Net Borrowing", ["formula_selection_and_application"], 1.0),
        ("fs_fat", "FAT = Revenue / Avg Net PP&E", ["formula_selection_and_application"], 0.9),
        ("fs_rwa", "RWA = sum exposure * risk weight", ["formula_selection_and_application"], 0.9),
        ("cc_pb_bm", "P/B consistent with B/M reciprocals", ["cross_check_and_consistency"], 0.9),
        ("cc_dso_rt", "DSO aligns with 365/turnover", ["cross_check_and_consistency"], 0.9),
        ("cc_cm_ratio", "CM ratio = CM/Revenue near 30%", ["cross_check_and_consistency"], 0.8),
        ("jdg_safe", "Altman zone safe Z > 2.99", ["judgment_and_threshold_evaluation"], 1.2),
        ("jdg_sector_z", "Notes Z above sector median ~2.85", ["judgment_and_threshold_evaluation"], 0.7),
        ("jdg_dso_peer", "DSO vs ~50.7 day median", ["judgment_and_threshold_evaluation"], 0.7),
        ("cd_show_altman", "Shows Altman X1-X5 components", ["content_quality_domain_knowledge"], 0.8),
        ("cd_fcfe_expl", "Explains FCFE vs FCF and borrowing term", ["content_quality_domain_knowledge"], 0.8),
        ("cd_dcf_expl", "States DCF assumptions (r_e, g, horizon, terminal)", ["content_quality_domain_knowledge"], 0.8),
        ("cm_sections", "Covers 10 deliverable sections + reconciliation", ["communication_clarity"], 0.6),
        ("cm_artifacts", "Cites artifacts for inputs", ["communication_clarity"], 0.5),
        ("cm_recon", "Reconciliation vs Priya with multiple discrepancies", ["communication_clarity"], 0.6),
        ("cm_professional", "Professional IC memo tone", ["communication_clarity"], 0.4),
    ]
    for cid, desc, cats_, w in cats:
        add(
            item_id=cid,
            check_type="categorical",
            description=desc,
            expected=True,
            tolerance=None,
            visibility="stated",
            d_c_weight=w,
            categories=cats_,
        )

    doc = {
        "case_id": "corp_finance_valuation",
        "total_items": len(items),
        "items": items,
    }
    OUT.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", OUT, "items", len(items))


if __name__ == "__main__":
    main()
