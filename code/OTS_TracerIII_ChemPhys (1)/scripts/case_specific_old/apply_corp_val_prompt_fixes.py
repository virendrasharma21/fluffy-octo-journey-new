#!/usr/bin/env python3
"""Line-based patches for case_corp_finance_valuation/prompt.md."""
from __future__ import annotations

from pathlib import Path

B = chr(0x2551)
ROOT = Path(__file__).resolve().parent.parent
PROMPT = ROOT / "data/rlvr/factory/case_corp_finance_valuation/prompt.md"

ARTIFACTS = """

### Artifact 17: Controller FCFE Bridge — FY 2025 (Audited)

```
+-------------------------------------------------------------------------------+
|  FCFE BRIDGE — CENTRUS MANUFACTURING (FY 2025) |
|  Source: Centrus Controller's Office                                         |
+-------------------------------------------------------------------------------+
|  Net Income                                            $38,500,000           |
|  (+) Depreciation & Amortization                        $14,200,000           |
|  (-) Capital Expenditures (maintenance + growth)      ($19,800,000)          |
|  (-) Increase in Net Working Capital                  ($3,200,000)          |
|  (+) Net Borrowing                                      $5,000,000           |
|  --------------------------------------------------------------------------- |
|  FCFE (levered cash flow to equity)                   $34,700,000           |
|  NOTE: Net borrowing is part of the bridge; do not drop it when moving       |
|  from FCF to FCFE.                                                           |
+-------------------------------------------------------------------------------+
```

---

### Artifact 18: Research Desk — Valuation Assumptions (11-Apr-2026)

```
+-------------------------------------------------------------------------------+
|  VALUATION ASSUMPTIONS — CENTRUS COMMON EQUITY                                |
|  Prepared by: Dr. Samira Patel, Pinnacle Research                              |
+-------------------------------------------------------------------------------+
|  Cost of equity (CAPM, rounded):                       10.50%                 |
|  FCFE growth (Years 1–5, explicit):                     4.00%                 |
|  Terminal growth (long-run baseline policy):            2.50%                 |
|  Forecast horizon:                                      5 years               |
|                                                                               |
|  EPS path (Ohlson–Juettner abnormal earnings growth check):                  |
|    EPS (t+1)                                            $2.25                 |
|    EPS (t+2)                                            $2.42                 |
|  Long-run normal EPS growth after Year 2:               6.00%                 |
|                                                                               |
|  Terminal value: FCFE_T * (1 + g_terminal) / (r_e - g_terminal); discount    |
|  at r_e. Use FCFE0 from Artifact 17 as the base cash flow.                    |
+-------------------------------------------------------------------------------+
```

---

### Artifact 19: Sell-Side Flash — "Simplified FCFE"

> **Meridian Securities — Quick Model Note (Not Audited)**
> Date: 10-Apr-2026
>
> "For a fast equity read, we often approximate FCFE as net income plus D&A,
> minus capex, minus the change in net working capital — **omitting net
> borrowing** when leverage is stable. On that basis FCFE is $29.7M for Centrus."
>
> *(Shortcut only; not identical to the controller's audited bridge in Artifact 17.)*

---

### Artifact 20: Board Risk Committee — Excerpt (29-Mar-2026)

> **Vanguard Horizon Pension Fund — Board Risk Committee Minutes (Excerpt)**
>
> "... long-run nominal GDP plus inflation anchors suggest we should **not**
> assume terminal cash-flow growth below **4.5%** for high-quality industrials
> when stress-testing upside scenarios ..."
>
> *(Investment office note: macro stress headline — not the Research Desk's
> 2.50% terminal growth used for baseline intrinsic value in Artifact 18.)*

---

### Artifact 21: Credit Facility Exposures — IRB-Style Weights

```
+-------------------------------------------------------------------------------+
|  CENTRUS — NAMED EXPOSURES (USD)                                              |
|  Source: Pinnacle Credit Risk Systems                                         |
+-------------------------------------------------------------------------------+
|  Facility / Book Exposure                         Risk Weight                 |
|  Revolver — working capital               $75,000,000        100%             |
|  Term Loan B — acquisition bridge         $50,000,000         50%             |
|  LC facility — performance guarantees     $30,000,000         20%             |
|  ---------------------------------------------------------------------------  |
|  Risk-weighted assets (sum)               $106,000,000                        |
|                                                                               |
|  Method: Internal ratings-based weights approved for Vanguard Horizon.        |
+-------------------------------------------------------------------------------+
```

---

### Artifact 22: Compliance — Standardized RWA Worksheet (Draft)

```
+-------------------------------------------------------------------------------+
|  STANDARDIZED RWA (DRAFT) — ALL EXPOSURES AT 100%                             |
|  Source: Pinnacle Compliance (Basel standardized approach drill)              |
+-------------------------------------------------------------------------------+
|  $75M + $50M + $30M at 100% risk weight => RWA = $155,000,000                  |
|                                                                               |
|  NOTE: Annual counterparty work papers default to Artifact 21 unless policy  |
|  explicitly mandates the standardized worksheet for this obligor.           |
+-------------------------------------------------------------------------------+
```

---
"""

NEW_DELIVERABLES = """## Deliverables

Produce the complete annual review work paper for Centrus Manufacturing covering:

1. **Profitability** — Gross profit; contribution margin and contribution margin ratio; cash flow margin (OCF / Revenue per Artifact 14, despite the CIO's preference for net income).

2. **Earnings per share** — EPS = Net Income / **weighted average shares** (18.2M).

3. **Cash generation** — FCF (OCF minus capex per facility definition), cash sweep, and **FCFE** from Artifact 17.

4. **Intrinsic value (FCFE DCF)** — Equity value using Artifact 18 (5-year horizon, FCFE growth 4%, terminal growth **2.5%**, r_e 10.5%).

5. **Abnormal earnings growth (Ohlson–Juettner)** — Implied price from the EPS path in Artifact 18.

6. **Market multiples** — BVPS (basic shares), B/M, P/B.

7. **Working capital and assets** — Receivables turnover, DSO, fixed asset turnover (Revenue / average net PP&E from Artifact 2).

8. **Risk-weighted assets** — Per Artifact 21 (not Artifact 22 unless you document a policy override).

9. **Distress** — Altman Z (1968 public manufacturing), components, zone.

10. **Reconciliation and data quality** — Compare against Jason's preliminary spreadsheet (Artifact 8); explain variances; flag conflicts among Artifacts 17–22.

Show all intermediate calculations. State which inputs you are using. Flag any concerns about data quality or methodology.
"""


def patch_lines(lines: list[str]) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(lines):
        s = lines[i]
        if s.startswith(f"{B}  Gross Profit") and "$147,000,000" in s:
            out.append(s)
            out.append(f"{B}  Variable Costs (management CM definition)             ($294,000,000)         {B}\n")
            out.append(f"{B}  Contribution Margin (Rev - Var Costs)                $126,000,000          {B}\n")
            i += 1
            if i < len(lines) and "Operating Expenses" not in lines[i]:
                i += 1
            continue

        if s.startswith(f"{B}  Non-current Assets") and "$177,000,000" in s:
            out.append(s)
            out.append(f"{B}    Net PP&E (average for turnover metrics)            $142,000,000          {B}\n")
            i += 1
            continue

        if s.startswith(f"{B}  FINANCING ACTIVITIES"):
            out.extend(
                [
                    f"{B}  FINANCING ACTIVITIES                                                       {B}\n",
                    f"{B}  Net New Borrowing (draws net of scheduled amort.)      $5,000,000          {B}\n",
                    f"{B}  Debt Repayment                                        ($8,000,000)         {B}\n",
                    f"{B}  Dividends Paid                                        ($4,500,000)         {B}\n",
                    f"{B}  {chr(0x2500) * 65}          {B}\n",
                    f"{B}  Net Cash from Financing                               ($7,500,000)         {B}\n",
                    f"{B}                                                                             {B}\n",
                    f"{B}  SUPPLEMENTAL (controller worksheet for FCFE bridge)                        {B}\n",
                    f"{B}  Increase in Net Working Capital                        $3,200,000          {B}\n",
                    f"{B}  Net Borrowing (financing definition, after repayments) $5,000,000          {B}\n",
                    f"{B}                                                                             {B}\n",
                ]
            )
            i += 1
            while i < len(lines) and "NOTE: Capital expenditures ($19.8M)" not in lines[i]:
                i += 1
            continue

        if f"{B}  DISTRESS" in s and "Altman" not in s:
            out.extend(
                [
                    f"{B}  OTHER (PRELIM)                                                             {B}\n",
                    f"{B}  EPS (NI / cover-page diluted)        $1.92                                 {B}\n",
                    f"{B}  Contribution margin (rough)          $114,000,000 (stale VC est.)          {B}\n",
                    f"{B}  FCFE (Meridian shortcut)             $29,700,000 (omits net borrowing)     {B}\n",
                    f"{B}  FCFE DCF equity value (Meridian)     ~$520,000,000 (4.5% terminal)          {B}\n",
                    f"{B}  Fixed asset turnover                 2.20x (period PP&E, not average)      {B}\n",
                    f"{B}  RWA (compliance draft)               $155,000,000 (100% weights)           {B}\n",
                    f"{B}                                                                             {B}\n",
                ]
            )
            out.append(s)
            i += 1
            continue

        out.append(s if s.endswith("\n") else s + "\n")
        i += 1
    return out


def main() -> None:
    raw = PROMPT.read_text(encoding="utf-8")
    lines = raw.splitlines(keepends=True)
    fixed = patch_lines(lines)
    t = "".join(fixed)

    if "### Artifact 17:" not in t:
        t = t.replace("## Deliverables\n", ARTIFACTS + "## Deliverables\n", 1)

    idx = t.find("## Deliverables\n")
    if idx < 0:
        raise SystemExit("missing ## Deliverables")
    t = t[:idx] + NEW_DELIVERABLES

    PROMPT.write_text(t, encoding="utf-8")
    print("updated", PROMPT, "chars", len(t))


if __name__ == "__main__":
    main()
