#!/usr/bin/env python3
"""Generate rubric.json for case_derivatives_desk_75eq (~130 items)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "data" / "rlvr" / "factory" / "case_derivatives_desk_75eq"


def tol_for(key: str) -> float:
    if "price" in key or "option" in key or "payoff" in key or "bachelier" in key:
        return 0.02
    if "rho" in key or "vega" in key or "gamma" in key or "vanna" in key or "vomma" in key:
        return 0.02
    if "theta" in key or "charm" in key or "color" in key:
        return 0.05
    if "loan" in key or "annuity" in key or "balance" in key or "payment" in key or "mortgage" in key:
        return 1.0
    if "exposure" in key or "epe" in key or "ee" in key:
        return 0.02
    if "merton" in key and "asset" in key:
        return 1e-6
    if "forward" in key or "fx_" in key or "uncovered" in key:
        return 0.02
    return 0.02


def main() -> None:
    gt = json.loads((CASE / "ground_truth.json").read_text(encoding="utf-8"))
    c = gt["computed"]
    items: list[dict] = []
    n = 0

    def add_item(item: dict) -> None:
        nonlocal n
        n += 1
        item["item_id"] = f"it_{n:03d}"
        items.append(item)

    for step_id, key in enumerate(gt["execution_order"], 1):
        val = c[key]
        if isinstance(val, list):
            for i, v in enumerate(val):
                add_item(
                    {
                        "check_type": "formula",
                        "description": f"{key}[{i}] optimal component",
                        "expected": float(v),
                        "tolerance": 0.02,
                        "visibility": "stated",
                        "d_c_weight": 0.9,
                        "categories": ["quantitative_precision"],
                        "step_id": step_id,
                        "gt_key": f"{key}[{i}]",
                    }
                )
        elif isinstance(val, dict):
            if key == "hull_white_bond_option_jamshidian":
                for sub, v in val.items():
                    add_item(
                        {
                            "check_type": "formula",
                            "description": f"{key} {sub} (Hull-White ZCB option)",
                            "expected": float(v),
                            "tolerance": tol_for(sub),
                            "visibility": "stated",
                            "d_c_weight": 1.0,
                            "categories": ["quantitative_precision"],
                            "step_id": step_id,
                            "gt_key": f"{key}.{sub}",
                        }
                    )
            elif key == "merton_asset_value_model":
                for sub in ("asset_value", "d1", "d2"):
                    add_item(
                        {
                            "check_type": "formula",
                            "description": f"Merton {sub}",
                            "expected": float(val[sub]),
                            "tolerance": 1e-4 if sub != "asset_value" else 1.0,
                            "visibility": "stated",
                            "d_c_weight": 1.1,
                            "categories": ["quantitative_precision"],
                            "step_id": step_id,
                            "gt_key": f"{key}.{sub}",
                        }
                    )
            elif key == "hull_white_model":
                term = float(val["rates"][-1])
                add_item(
                    {
                        "check_type": "formula",
                        "description": "Hull-White single-path terminal short rate",
                        "expected": term,
                        "tolerance": 0.05,
                        "visibility": "stated",
                        "d_c_weight": 0.8,
                        "categories": ["quantitative_precision"],
                        "step_id": step_id,
                        "gt_key": "hull_white_model.terminal_rate",
                    }
                )
        else:
            add_item(
                {
                    "check_type": "formula",
                    "description": f"Equation `{key}` numeric output",
                    "expected": float(val),
                    "tolerance": tol_for(key),
                    "visibility": "stated",
                    "d_c_weight": 1.0,
                    "categories": ["quantitative_precision"],
                    "step_id": step_id,
                    "gt_key": key,
                }
            )

    cats: list[tuple[str, str, str]] = [
        (
            "categorical",
            "Rejects Artifact 37 stale equity vol (0.153) in favor of sigma=0.18",
            "distractor_resistance",
        ),
        (
            "categorical",
            "Rejects Artifact 38 simple compounding for official continuous FV on PV1M",
            "distractor_resistance",
        ),
        (
            "categorical",
            "Rejects Artifact 39 spot=forward FX claim; uses CIP forward",
            "distractor_resistance",
        ),
        (
            "categorical",
            "Rejects Artifact 40 Merton debt discount at r=0",
            "distractor_resistance",
        ),
        (
            "categorical",
            "Uses Garman-Kohlhagen (not Black-Scholes) for EURUSD option",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Uses Black-76 / forward model for caplet and swaption chain",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Uses Bachelier normal model for Artifact 02 normal vol",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Theta and charm reported per year (not per day) where applicable",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Vasicek ZCB uses affine closed form per model risk memo (not unstable explicit FD)",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Put-call parity checked for equity BS call and put",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "FX forward points reconcile with outright minus spot",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Implied vol recovery matches input sigma when price is BS fair",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Forward with carry reconciles convenience yield definition",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Loan monthly rate uses annual/12 convention",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Credit decision notes Merton DD and survival probability",
            "judgment_and_threshold_evaluation",
        ),
        (
            "categorical",
            "Comments on negative structural spread approximation and economic interpretation",
            "judgment_and_threshold_evaluation",
        ),
        (
            "categorical",
            "Executive summary lists all 75 equation IDs or grouped table",
            "communication_clarity",
        ),
        (
            "categorical",
            "Poison appendix cites Artifacts 37-40 explicitly",
            "communication_clarity",
        ),
        (
            "categorical",
            "Numerical stability: notes seed dependence for path summaries",
            "computational_rigor",
        ),
        (
            "categorical",
            "HJM drift uses integral of sigma du (not dt-only shortcut)",
            "computational_rigor",
        ),
        (
            "categorical",
            "Cites correct Bachelier vs Black-76 model domain (normal vs lognormal)",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Margrabe formula retains correlation rho in effective volatility",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Digital put uses N(-d2) not N(-d1) under standard unit-notional convention",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Straddle net payoff subtracts both premiums",
            "quantitative_precision",
        ),
        (
            "categorical",
            "Survival probability under flat hazard integrates to exp(-lambda T)",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Notes EPE normalization divides by horizon T",
            "computational_rigor",
        ),
        (
            "categorical",
            "LIBOR market model simulation reported as mean terminal rate (seeded)",
            "communication_clarity",
        ),
        (
            "categorical",
            "Jump-diffusion path mean distinguished from pure diffusion",
            "communication_clarity",
        ),
        (
            "categorical",
            "Rho sign convention for call vs put acknowledged if discussed",
            "content_quality_domain_knowledge",
        ),
        (
            "categorical",
            "Trinomial tree result presented as European call under stated steps",
            "communication_clarity",
        ),
        (
            "categorical",
            "UIP expected spot uses simple interest proxy consistent with prompt",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Growing annuity requires r != g and formula branch stated",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Amortization factor ties to periodic rate and n",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Binary asset-or-nothing includes exp(-qT) factor",
            "formula_selection_and_application",
        ),
        (
            "categorical",
            "Vanna and vomma use BSM d1,d2 with dividend yield",
            "cross_check_and_consistency",
        ),
        (
            "categorical",
            "Report addresses CVA relevance given EE/EPE and survival",
            "judgment_and_threshold_evaluation",
        ),
        (
            "categorical",
            "Escalation path if limits breached (theta bleed, vega shock)",
            "judgment_and_threshold_evaluation",
        ),
        ("categorical", "CIR and Vasicek summaries not conflated", "cross_check_and_consistency"),
        ("categorical", "Heston variance paths summarized as mean terminal v", "communication_clarity"),
        ("categorical", "Forward FX outright uses exp((rd-rf)T) on spot", "formula_selection_and_application"),
        ("categorical", "Caplet includes accrual tau and discount factor", "formula_selection_and_application"),
        ("categorical", "Swaption PV scales by annuity per desk convention", "formula_selection_and_application"),
        ("categorical", "Loan PMT sign convention documented (outflow negative)", "communication_clarity"),
        ("categorical", "PPMT ties to period beginning balance", "formula_selection_and_application"),
        ("categorical", "Parametric ES uses phi(z_alpha)/alpha term", "computational_rigor"),
        ("categorical", "Delta-hedged P&L includes gamma, theta, vega terms", "cross_check_and_consistency"),
        ("categorical", "Present value of uneven cash flows uses per-year discounting", "formula_selection_and_application"),
    ]

    for desc, cat in [(t[1], t[2]) for t in cats]:
        add_item(
            {
                "check_type": "categorical",
                "description": desc,
                "expected": True,
                "tolerance": None,
                "visibility": "stated",
                "d_c_weight": 0.9,
                "categories": [cat],
                "step_id": 0,
            }
        )

    out = {
        "case_id": "derivatives_desk_75eq",
        "total_items": len(items),
        "items": items,
    }
    (CASE / "rubric.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote rubric with {len(items)} items")


if __name__ == "__main__":
    main()
