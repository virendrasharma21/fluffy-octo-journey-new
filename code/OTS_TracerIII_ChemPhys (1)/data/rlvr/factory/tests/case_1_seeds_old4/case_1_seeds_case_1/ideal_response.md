## Q1: Loan Loss Coverage Ratio

**Formula:** Loan Loss Coverage Ratio = Loan Loss Reserves / Non-Performing Loans

**Inputs from Exhibit A:**
- Loan loss reserves (IFRS 9 ECL): £3,801.95M
- Non-performing loans (90+ days past due): £66,401.00M

**Calculation:**
Loan Loss Coverage Ratio = 3,801.95 / 66,401.00 = 0.05726

**Result:** 5.73% (0.05726 in decimal)

**Commentary on adequacy:**
The coverage ratio of 5.73% is well below 100%, indicating that loan loss reserves cover only about 5.7% of non-performing loans. This represents significant under-provisioning — reserves do not come close to fully covering NPLs. Compared to the sector benchmarks in Exhibit C, Northgate's 5.73% coverage ratio sits near the 25th percentile of the sector (5.10%) and is below the median of 8.20%. This is a concern that should be flagged to the board.

Note: Under IFRS 9, expected credit loss provisioning may result in different reserve levels compared to the incurred-loss model under IAS 39. The coverage ratio is a point-in-time measure — loan loss reserves are a balance sheet stock that changes via provision expense and net charge-offs. The definition of NPLs here follows PRA SS1/13 (90 days past due), which is consistent with most Basel jurisdictions.

---

## Q2: CET1 Ratio and Capital Conservation Buffer

### CET1 Ratio

**Formula:** CET1 Ratio = CET1 Capital / Risk-Weighted Assets

**Inputs from Exhibit B:**
- CET1 capital: £3,801.95M
- Risk-weighted assets (Q1 2026, confirmed): £34,703.00M

**Calculation:**
CET1 Ratio = 3,801.95 / 34,703.00 = 0.10956

**Result:** 10.96% (0.10956 in decimal)

### Capital Conservation Buffer

**Formula:** Capital Conservation Buffer = CET1 Ratio − Minimum CET1 Requirement

**Inputs:**
- CET1 ratio (from above): 0.10956
- Minimum CET1 requirement (from Exhibit B): 800 bp = 0.08

**Calculation:**
Capital Conservation Buffer = 0.10956 − 0.08 = 0.02956

**Result:** 2.96% (295.6 bp)

**Comparison against jurisdiction-specific buffer:**
The jurisdiction-specific combined buffer rate from Exhibit B is 169 bp (1.69%). Northgate's computed buffer of 295.6 bp exceeds the required 169 bp by 126.6 bp. This is more than 50 bp above the requirement, so no flag is needed on this metric.

Note: Under Basel III, the formal capital conservation buffer is 2.5% of RWA above the 4.5% CET1 minimum. The computation here measures the actual excess of the bank's CET1 ratio over the stated minimum requirement of 8.0%, which incorporates the Pillar 1 minimum plus any Pillar 2A add-ons. If the buffer were negative, the bank would have breached its minimum CET1 requirement and would face restrictions on distributions (dividends, share buybacks, discretionary bonus payments).

---

## Q3: Leverage Ratio

**Formula:** Leverage Ratio = Tier 1 Capital / Total Exposure Measure

**Inputs:**
- Tier 1 capital (from Exhibit B): £3,801.95M
- Total exposure measure (from Exhibit A): £66,401.00M

**Denominator selection:**
The reference excerpt in Exhibit E (Harrison & Whitfield, 2022) states the leverage ratio denominator is "Total Assets." However, this is incorrect for the Basel III leverage ratio as implemented under CRR Article 429. The correct denominator is the **total exposure measure**, which includes both on-balance-sheet assets (£58,740M) and off-balance-sheet commitments (£7,661M), totaling £66,401M. This is confirmed by the Head of Finance's email (S. Okonkwo, 29-Apr-2026) and by the note in Exhibit A. I am using the total exposure measure of £66,401M.

**Calculation:**
Leverage Ratio = 3,801.95 / 66,401.00 = 0.05726

**Result:** 5.73% (0.05726 in decimal)

The leverage ratio of 5.73% exceeds the Basel III minimum of 3.0%. Compared to the sector median of 6.10% (Exhibit C), Northgate is slightly below the median but above the 25th percentile of 4.80%.

---

## Q4: Reconciliation Against Prior Work (Exhibit D)

| Metric | Jamie's Figure | My Figure | Match? | Source of Discrepancy |
|--------|---------------|-----------|--------|----------------------|
| CET1 Ratio | 10.50% | 10.96% | **No** | Jamie used Q4 2025 RWA of £36,200M. The confirmed Q1 2026 RWA is £34,703M (Exhibit B). The lower RWA produces a higher CET1 ratio. |
| Leverage Ratio | 6.47% | 5.73% | **No** | Jamie used total assets (£58,740M) as the denominator, likely following the textbook excerpt in Exhibit E. The correct Basel III denominator is the total exposure measure (£66,401M from Exhibit A), which includes off-balance-sheet commitments. The larger denominator produces a lower leverage ratio. |

**Summary of errors in prior work:**

1. **Stale RWA (CET1 Ratio):** Jamie used RWA of £36,200M from the Q4 2025 report because the Q1 2026 figures were not yet available when he started. The Head of Finance confirmed Q1 2026 RWA at £34,703M, reflecting the mortgage book run-off and revised IRB calibration. This is a 46 bp difference in the CET1 ratio (10.50% vs 10.96%).

2. **Wrong denominator (Leverage Ratio):** Jamie computed the leverage ratio as Tier 1 Capital / Total Assets (£3,801.95M / £58,740M = 6.47%), following the textbook definition in Exhibit E. The Basel III leverage ratio per CRR Article 429 uses the total exposure measure (£66,401M), which includes off-balance-sheet items. This is a 74 bp difference in the leverage ratio (6.47% vs 5.73%).

**Inputs used at each step:**
- Loan loss reserves: £3,801.95M (Exhibit A)
- Non-performing loans: £66,401.00M (Exhibit A)
- CET1 capital: £3,801.95M (Exhibit B)
- Risk-weighted assets: £34,703.00M (Exhibit B, Q1 2026 confirmed)
- Minimum CET1 requirement: 800 bp = 8.00% (Exhibit B)
- Jurisdiction-specific buffer rate: 169 bp = 1.69% (Exhibit B)
- Tier 1 capital: £3,801.95M (Exhibit B)
- Total exposure measure: £66,401.00M (Exhibit A)