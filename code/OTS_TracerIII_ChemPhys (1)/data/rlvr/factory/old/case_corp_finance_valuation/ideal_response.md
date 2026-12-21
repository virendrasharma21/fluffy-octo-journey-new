# Vanguard Horizon / Pinnacle Risk Advisory — Centrus Manufacturing Inc.
## Annual Counterparty Work Paper (Draft) — 12 April 2026

**To:** Diana Reyes, CIO; Investment Committee  
**From:** Lead Risk Analyst, Pinnacle Risk Advisory  
**Subject:** Centrus Manufacturing — profitability, cash flows, valuation, asset efficiency, RWA, distress

All figures below use **audited FY 2025** financials and **31-Mar-2026** balance sheet supplements unless noted. Per-share **market** metrics use **basic** 18.5M shares; **EPS** uses **weighted average** 18.2M shares per controller and 10-K disclosure.

---

### 1. Profitability

- **Gross profit** = $420.0M − $273.0M = **$147.0M** (35.0% margin).
- **Contribution margin** = $420.0M − $294.0M (variable costs, Artifact 1 / controller) = **$126.0M**; **CM ratio** = $126.0M / $420.0M = **30.0%**.
- **Cash flow margin** = OCF / Revenue = $51.2M / $420.0M = **12.19%**. Per Artifact 14 and facility sweep mechanics, **OCF is the correct numerator** (not net income), despite the informal committee preference for NI-based margins.

---

### 2. Earnings per share

- **EPS** = $38.5M / **18.2M** weighted average shares = **$2.12** (rounded; precise ~2.115).

---

### 3. Cash generation

- **FCF** = OCF − maintenance & growth capex = $51.2M − $19.8M = **$31.4M** (BioTech acquisition excluded per facility definition).
- **Cash sweep** = max(FCF − $12.0M reserve, 0) = max($19.4M, 0) = **$19.4M**.
- **FCFE** (controller + **Artifact 3** / **Artifact 8**) = $38.5M + $14.2M − $19.8M − $3.2M + **$5.0M net borrowing** = **$34.7M**. The **$5M borrowing** term is load-bearing; Priya’s **Artifact 14** memo that drops borrowing is **not** used.

---

### 4. Intrinsic value (FCFE DCF)

Using **Artifact 8**: **r_e = 10.5%**, explicit FCFE growth **4%** for five years, **terminal growth 2.5%** (not the board’s **4.5%** revenue-growth headline in **Artifact 16** for baseline DCF terminal **g**).

- **PV of explicit FCFE** + **PV of terminal value** at horizon 5 yields **equity value $473,516,380** (model point; ~$473.5M rounded).

---

### 5. Abnormal earnings growth (Ohlson–Juettner)

With EPS₁ = $2.25, EPS₂ = $2.42, r_e = 10.5%, long-run normal EPS growth 6%:

- **Implied price ~$19.96** per share (check: capitalized forward EPS plus PV of abnormal growth in EPS₂ vs. “normal” compound).

---

### 6. Market multiples (basic shares, common equity)

- **BVPS** = $124.0M / 18.5M = **$6.70**.
- **Book-to-market** = $124.0M / $259.0M = **0.479**.
- **P/B** = $14.00 / $6.70 = **2.09×** (reciprocal-consistent with B/M).

---

### 7. Working capital and asset efficiency

- **Receivables turnover** = $420.0M / $52.5M avg AR = **8.00×**.
- **DSO** = 365 × $52.5M / $420.0M = **45.6 days** (365 / 8.0).
- **Fixed asset turnover** = $420.0M / $142.0M avg net PP&E = **2.96×** (period-end PP&E would understate denominator).

---

### 8. Risk-weighted assets

Per **Artifact 5** (IRB-approved tranche weights):  
$75M×100% + $50M×50% + $30M×20% = **$106.0M RWA**.  
The **Artifact 17** standardized **$155.0M** drill is **not** the primary policy number for this work paper.

---

### 9. Distress (Altman Z, 1968 public manufacturing)

| Ratio | Value | × | Coef | = |
|-------|-------|---|------|---|
| X₁ WC/TA | 0.1516 | ×1.2 | 0.182 |
| X₂ RE/TA | 0.3613 | ×1.4 | 0.506 |
| X₃ EBIT/TA | 0.1897 | ×3.3 | 0.626 |
| X₄ MVE/TL | 1.3925 | ×0.6 | 0.836 |
| X5 Sales/TA | 1.3548 | ×1.0 | 1.355 |
| **Total Z** | | | **~3.50** |

**Zone:** **Safe** (Z > 2.99). **Private-firm Z′ coefficients (Artifact 15) are not applied** — Centrus is public and market cap is observable.

---

### 10. Reconciliation vs. Priya (Artifact 11 /14)

| Topic | Final | Priya prelim | Driver |
|-------|-------|--------------|--------|
| Gross profit | $147.0M | $135.0M | Stale Q3 COGS $285M |
| FCF / sweep | $31.4M / $19.4M | $17.2M / $5.2M | Acquisition wrongly in capex |
| BVPS / P/B | $6.70 / 2.09× | $6.87 / 2.04× | $138M equity (minority) + diluted shares vs. $124M common |
| DSO | 45.6d | 53.0d | Period-end AR |
| FCFE / DCF | $34.7M / ~$473.5M | $29.7M / ~$520M | Borrowing + terminal growth choice |
| RWA | $106M | $155M | IRB vs. standardized weights |
| FAT | ~2.96× | 2.20× | Denominator (average PP&E) |
| Z-score | ~3.50 | 3.22 | Input stack (equity, sales, WC, etc.) |

**Data quality:** Prefer controller email and **Artifact 5**/**Artifact 8** over sell-side shortcuts; baseline DCF terminal **g** = **2.5%** per **Artifact 8**, not **4.5%** management revenue narrative in **Artifact 16**. **Artifacts 20–23** are desk clutter: **Artifact20** (ESG scorecard) does not feed the quantitative chain; **Artifact 21**’s undiscounted terminal shortcut is **rejected** vs. standard PV-of-TV per **Artifact 8**; **Artifact 22** (Takumi FX) is the **wrong obligor**; **Artifact 23** peer DSO is **context only** — Centrus turnover uses **$52.5M** average AR. **Artifact 18 (M&A rumor)** is out of scope for this metrics pack.

---

**Bottom line:** Centrus shows **solid public-market distress metrics (safe zone)** with **Z above the ~2.85 sector median**, **DSO ~45.6 days vs. ~50.7 day peer median**, **healthy OCF conversion**, and **meaningful sweep capacity**. The main work-paper risks are **method mixing** (NI vs. OCF margins, diluted vs. weighted-average shares, standardized vs. IRB RWA, terminal growth sources).
