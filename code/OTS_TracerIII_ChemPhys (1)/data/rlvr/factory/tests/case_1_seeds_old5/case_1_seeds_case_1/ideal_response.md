## Q1: Loan Loss Coverage Ratio

**Formula:** Coverage Ratio = Loan Loss Reserves / Non-Performing Loans

**Inputs from Exhibit A (audited):**
- Total allowance for credit losses (loan loss reserves): £9,998,322
- Non-performing loans (90+ days past due): £1,451,451

**Data source note:** Exhibit A breaks down the allowance into three IFRS 9 stages: Stage 1 general provisions (£2,145,000), Stage 2 collective provisions (£3,030,000), and Stage 3 specific provisions (£4,823,322). The correct figure for the coverage ratio is the **total** allowance of £9,998,322, not any individual stage component. Exhibit C reports NPL as £1,625,000 (Q3 interim); the CRO's email directs us to use the audited figures from Exhibit A.

**Calculation:**
Coverage Ratio = £9,998,322 / £1,451,451 = **6.8885** (to 4 decimal places)

**Interpretation:** A coverage ratio of approximately 6.89 (or 689%) indicates that Northgate's total loan loss reserves are nearly seven times the non-performing loan balance. This is well above the 1.0 (100%) threshold that indicates full coverage of NPLs. The ratio suggests very strong provisioning — potentially reflecting IFRS 9's forward-looking expected credit loss model, which tends to produce higher reserves than the legacy incurred-loss approach under IAS 39. However, a ratio this high may also warrant investigation into whether NPLs have been aggressively written off while reserves remain elevated, or whether the reserve methodology is overly conservative.

**Jurisdictional note:** Under UK/PRA conventions, NPLs are defined as loans 90+ days past due, consistent with the Basel standard. The definition is confirmed in Exhibit A.

---

## Q2: CET1 Ratio

**Formula:** CET1 Ratio = CET1 Capital / Risk-Weighted Assets

**Inputs from Exhibit A (audited):**
- CET1 capital: £9,998,322
- Total risk-weighted assets: £3,675,001

**Data source note:** Exhibit C reports RWA as £3,850,000 (Q3 interim) and Tier 1 capital as £10,250,000 (which incorrectly includes AT1 instruments of £251,678). Per the CRO's email, the audited figures from Exhibit A are authoritative. Exhibit A's note confirms that AT1 instruments do not qualify as Tier 1 under PRA transitional arrangements for Northgate, so Total Tier 1 = CET1 = £9,998,322.

**Calculation:**
CET1 Ratio = £9,998,322 / £3,675,001 = **2.7206** (to 4 decimal places)

---

## Q3: Capital Conservation Buffer

**Formula:** Buffer = CET1 Ratio − Minimum CET1 Requirement

**Inputs:**
- CET1 Ratio (from Q2): 2.7206
- Minimum CET1 requirement (from Exhibit B): 5.00% = 0.05

**Data source note:** Exhibit D (Basel III reference) quotes the global minimum CET1 of 4.5%. However, the CRO's email and Exhibit B both confirm that Northgate's PRA-set minimum is 5.0%, which includes a 0.50% Pillar 2A institution-specific add-on. The 5.0% figure from Exhibit B is the binding requirement. Exhibit C also incorrectly uses 4.5%.

**Calculation:**
Buffer = 2.7206 − 0.05 = **2.6706** (to 4 decimal places)

**Interpretation:** The capital conservation buffer (excess CET1 over the minimum) is approximately 2.67 in ratio terms (or 267.06 percentage points). This is vastly in excess of the jurisdiction-specific buffer rate of 0.45% (0.0045) stated in Exhibit B. The buffer is more than adequate — Northgate holds CET1 capital far in excess of its minimum requirement relative to RWA, reflecting the very high ratio of CET1 capital to risk-weighted assets.

**Note on Basel III context:** Under Basel III, the formal capital conservation buffer is defined as an additional 2.5% of RWA above the 4.5% CET1 minimum (totaling 7.0%). This computation measures the actual excess of Northgate's CET1 ratio over its PRA minimum, which is a different (and institution-specific) measure. The result is positive, so Northgate is not subject to distribution restrictions.

---

## Q4: Leverage Ratio

**Formula:** Leverage Ratio = Tier 1 Capital / Total Exposure Measure

**Inputs from Exhibit A (audited):**
- Tier 1 capital: £9,998,322 (= CET1, since AT1 does not qualify per PRA transitional arrangements)
- Total exposure measure: £1,451,451

**Data source note:** Exhibit C uses Tier 1 of £10,250,000, which incorrectly includes AT1 instruments. Exhibit A's note explicitly states that AT1 instruments do not qualify, so Total Tier 1 = CET1 = £9,998,322. The total exposure measure of £1,451,451 is consistent between Exhibit A and Exhibit C.

**Calculation:**
Leverage Ratio = £9,998,322 / £1,451,451 = **6.8885** (to 4 decimal places)

**Note:** The leverage ratio of approximately 6.89 is well above the Basel III minimum of 3.0%, indicating very strong capital adequacy on an unweighted basis.

---

## Reconciliation Against Exhibit C (Harpreet's Preliminary Figures)

| Metric | Harpreet (Exhibit C) | Our Result | Discrepancy | Source of Difference |
|---|---|---|---|---|
| Coverage Ratio | 6.153 | 6.8885 | +0.7355 | Harpreet used Q3 interim NPL of £1,625,000; audited FY figure is £1,451,451 (lower NPL → higher coverage) |
| CET1 Ratio | 2.662 | 2.7206 | +0.0586 | Harpreet used Tier 1 of £10,250,000 (incl. AT1) and RWA of £3,850,000 (Q3 interim). Audited CET1 is £9,998,322 and RWA is £3,675,001. Both numerator and denominator changed. |
| Buffer | 2.617 | 2.6706 | +0.0536 | Cascading effect of CET1 ratio difference, plus Harpreet used 4.5% minimum (Basel III global floor) instead of 5.0% (PRA requirement from Exhibit B) |
| Leverage Ratio | 7.062 | 6.8885 | −0.1735 | Harpreet used Tier 1 of £10,250,000 (incl. AT1); audited Tier 1 is £9,998,322 (AT1 excluded per PRA). Exposure measure is unchanged. |

**Key data quality concerns:**
1. Harpreet's memo included AT1 instruments in Tier 1 capital. The PRA's transitional arrangements for Northgate exclude these, as noted in Exhibit A.
2. Harpreet used the Basel III global minimum CET1 of 4.5% rather than the PRA-set 5.0% (including Pillar 2A). The institution-specific requirement from Exhibit B is binding.
3. Q3 interim NPL and RWA figures have both decreased in the FY audit, reflecting year-end loan resolutions and RWA recalibration.
4. The regulatory reference in Exhibit D correctly describes the Basel III framework but quotes the global floor (4.5%), not the PRA institution-specific requirement. For Northgate's capital adequacy assessment, Exhibit B is authoritative.