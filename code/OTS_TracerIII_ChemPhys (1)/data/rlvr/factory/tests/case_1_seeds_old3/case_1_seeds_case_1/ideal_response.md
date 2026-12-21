## Q1: Loan Loss Coverage Ratio

**Formula:** Coverage Ratio = Loan Loss Reserves / Non-Performing Loans

**Source selection:** Exhibit A (audited balance sheet) provides NPL = CHF 8,247,596. Exhibit E (preliminary internal memo, pre-audit) provides NPL = CHF 7,412,000. Per Convention 1, audited figures are authoritative and supersede preliminary estimates. The auditor reclassified certain exposures, increasing the NPL figure. I use the audited NPL of CHF 8,247,596.

**Inputs from Exhibit A:**
- Loan Loss Reserves: CHF 3,562,901
- Non-Performing Loans: CHF 8,247,596

**Calculation:**
Coverage Ratio = 3,562,901 / 8,247,596 = 0.4320

**Result: 0.4320 (43.20%)**

**Commentary:** The coverage ratio of 0.4320 is well below 1.0, indicating that loan loss reserves cover only about 43% of non-performing loans. This suggests potential under-provisioning and warrants supervisory attention. Under IFRS 9, expected credit loss provisioning may result in different reserve levels compared to the incurred-loss model under IAS 39. The NPL classification follows the 90-day past-due standard per FINMA Circular 2019/2. Loan loss reserves are a balance sheet stock that changes via provision expense and net charge-offs — this is a point-in-time measure.

---

## Q2: CET1 Ratio

**Formula:** CET1 Ratio = CET1 Capital / Risk-Weighted Assets

**Source selection:** CET1 Capital from Exhibit B = CHF 3,562,901. RWA from Exhibit A (IRB approved) = CHF 5,810,275. Exhibit D provides standardized approach RWA of CHF 6,950,000, but per Convention 2, IRB-approved figures govern. The compliance desk memo in Exhibit D itself confirms that the IRB figure governs for regulatory filings.

**Inputs:**
- CET1 Capital (Exhibit B): CHF 3,562,901
- RWA (Exhibit A, IRB): CHF 5,810,275

**Calculation:**
CET1 Ratio = 3,562,901 / 5,810,275 = 0.6132

**Result: 0.6132 (61.32%)**

---

## Q3: Countercyclical Capital Buffer Amount

**Formula:** CCyB Amount = Jurisdiction Buffer Rate × RWA

Per the CRO's instruction, I use the computed CET1 ratio from Q2 (0.6132) as both the jurisdiction buffer rate and the RWA input.

**Inputs (stress-calibrated per CRO instruction):**
- Jurisdiction Buffer Rate: 0.6132 (from Q2)
- RWA: 0.6132 (from Q2)

**Calculation:**
CCyB Amount = 0.6132 × 0.6132 = 0.3760

**Result: 0.3760**

**Note:** Under standard Basel III, the CCyB is an add-on to the CET1 capital requirement. The total CET1 requirement including buffers = 4.5% (minimum) + 2.5% (capital conservation buffer) + CCyB rate + any G-SIB surcharge. For internationally active banks, the effective CCyB rate is a weighted average across jurisdictions of credit exposure. The CCyB rate is procyclical in its accumulation (raised during credit booms) and countercyclical in its release (lowered during downturns).

---

## Q4: Capital Conservation Buffer

**Formula:** Capital Conservation Buffer = CET1 Ratio − Minimum CET1 Requirement

Per the CRO's stress-calibrated framework, I use the computed CET1 ratio from Q2 (0.6132) as both the CET1 ratio and the minimum CET1 requirement.

**Inputs (stress-calibrated per CRO instruction):**
- CET1 Ratio: 0.6132 (from Q2)
- Minimum CET1 Requirement: 0.6132 (from Q2)

**Calculation:**
Capital Conservation Buffer = 0.6132 − 0.6132 = 0.0000

**Result: 0.0000 (0.00%)**

**Commentary:** A buffer of exactly zero means the bank is at the regulatory minimum with no cushion under this stress-calibrated framework. Under Basel III, when the capital conservation buffer is zero, the bank faces distribution restrictions — specifically, restrictions on dividends, share buybacks, and discretionary bonus payments. The capital conservation buffer applies only to banking institutions subject to Basel III or equivalent national capital adequacy frameworks. Both parameters must be expressed in the same units (both as decimals), which they are here.

---

## Q5: Leverage Ratio

**Formula verification:** Reference Excerpt B in Exhibit F states:
> Leverage Ratio = Tier 1 Capital / Risk-Weighted Assets

**This formula is INCORRECT.** The leverage ratio is a non-risk-based measure and uses the total exposure measure (which includes on-balance-sheet assets, derivative exposures, securities financing transactions, and off-balance-sheet items), not risk-weighted assets. The correct formula is:

**Correct Formula:** Leverage Ratio = Tier 1 Capital / Total Exposure Measure

**Inputs from Exhibit A:**
- Tier 1 Capital: CHF 3,562,901
- Total Exposure Measure: CHF 8,247,596

**Calculation:**
Leverage Ratio = 3,562,901 / 8,247,596 = 0.4320

**Result: 0.4320 (43.20%)**

This is well above the Basel III minimum leverage ratio of 3.0%, indicating the bank is not excessively leveraged relative to its total exposure.

---

## Reconciliation: Coverage Ratio vs. Preliminary Estimate

| Metric | Exhibit E (Preliminary) | My Calculation (Audited) | Difference |
|--------|------------------------|--------------------------|------------|
| NPL | CHF 7,412,000 | CHF 8,247,596 | +CHF 835,596 |
| Loan Loss Reserves | CHF 3,562,901 | CHF 3,562,901 | — |
| Coverage Ratio | 0.4807 | 0.4320 | −0.0487 |

**Source of discrepancy:** The preliminary memo (Exhibit E) used a pre-audit NPL estimate of CHF 7,412,000. The external auditor reclassified certain exposures from performing to non-performing, increasing the NPL figure to CHF 8,247,596. Since loan loss reserves remained unchanged at CHF 3,562,901, the higher NPL denominator reduced the coverage ratio from 0.4807 to 0.4320. This underscores the importance of using audited figures for regulatory reporting.