## Q1: Vacancy Rate

**Formula:** Vacancy Rate = Vacant Units / Total Potential Units

**Inputs:**
- Vacant Units: 2,746 (from Artifact 2, Property Manager Q1 2022 Report, as of 31-Mar-2022)
- Total Leasable Units: 3,611 (from Artifact 2)

**Note on source selection:** Marcelo's spreadsheet uses 2,480 vacant units from a 28-Mar weekly snapshot. The property manager's Q1 report dated 31-Mar-2022 is the authoritative period-end figure and supersedes the mid-week snapshot.

**Calculation:**
Vacancy Rate = 2,746 / 3,611 = 0.76045 (76.05%)

**Result: 0.7605 (76.05%)**

At 76.05%, this is below the board's 80% maximum vacancy rate limit, so it is within tolerance, though barely.

---

## Q2: Effective Gross Income (EGI)

**Formula:** EGI = Potential Gross Income (Scheduled Rents) − Vacancy & Credit Loss + Other Income

**Inputs (from Artifact 2, Q1 2022 Property Manager Report):**
- Potential Gross Income (Scheduled Rents): $3,974,976
- Vacancy & Credit Loss: $3,868,759
- Other Income: $7,314,940

**Note on source selection:** Marcelo used Other Income of $6,890,000 from the Q4 2021 pro forma. The Q1 2022 property manager report shows $7,314,940, which reflects the post-renovation income profile. The Q1 figure is authoritative.

**Calculation:**
EGI = $3,974,976 − $3,868,759 + $7,314,940
EGI = $106,217 + $7,314,940
EGI = $7,421,157

**Result: $7,421,157**

---

## Q3: Break-Even Occupancy

**Formula:** Break-Even Occupancy = (Operating Expenses + Debt Service) / Gross Potential Income

**CRITICAL NOTE:** Both the compliance officer and Marcelo's spreadsheet use NOI as the denominator. This is incorrect. The standard break-even occupancy formula uses Gross Potential Income in the denominator — this represents the maximum income the property could generate at full occupancy, and the ratio tells us what fraction of that potential must be realized to cover fixed obligations.

**Inputs:**
- Operating Expenses: $3,414,161 (from Artifact 2, Q1 2022)
- Debt Service: $7,197,644 (from Artifact 1)
- Gross Potential Income (All Sources): $4,004,956 (from Artifact 2 — this is the lender-defined metric per the facility agreement, which includes scheduled rents plus a narrow subset of ancillary common-area income only; it does not equal PGI + full Other Income)

**Note on source selection:** Marcelo used Q4 2021 operating expenses of $3,180,000. The Q1 2022 figure of $3,414,161 is the current authoritative number. The GPI (All Sources) figure of $4,004,956 is the designated denominator for lender break-even analysis per the facility agreement note in Artifact 2.

**Calculation:**
Break-Even Occupancy = ($3,414,161 + $7,197,644) / $4,004,956
= $10,611,805 / $4,004,956
= 2.6497 (264.97%)

**Result: 2.6497 (264.97%)**

This dramatically exceeds 100%, meaning the property cannot cover its operating expenses and debt service from the lender-defined gross potential income alone, even at full occupancy. The property remains viable because the majority of its income comes from Other Income streams ($7,314,940) — such as parking, telecom leases, event space, and retail percentage rents — as well as capital recoveries and above-the-line reimbursements ($5,928,047), which are captured in the NOI figure but fall outside the lender-defined GPI (All Sources) metric. The break-even occupancy of 264.97% far exceeds the board's 90% limit and must be flagged with a remediation plan. The CIO should note that this metric reflects the narrow lender definition of GPI and does not capture the property's full income-generating capacity.

---

## Q4: Operating Expense Ratio (OER)

**Formula:** OER = Operating Expenses / Effective Gross Income

**Inputs:**
- Operating Expenses: $3,414,161 (from Artifact 2, Q1 2022)
- Effective Gross Income: $7,421,157 (computed in Q2)

**Calculation:**
OER = $3,414,161 / $7,421,157 = 0.46006 (46.01%)

**Result: 0.4601 (46.01%)**

Marcelo computed 45.45% using Q4 OpEx ($3,180,000) and his incorrect EGI ($6,996,217). Both the numerator and denominator were wrong in his calculation.

---

## Q5: NOI Margin

**Formula:** NOI Margin = Net Operating Income / Effective Gross Income

**Inputs:**
- Net Operating Income: $9,935,043 (from Artifact 2)
- Effective Gross Income: $7,421,157 (computed in Q2)

**Calculation:**
NOI Margin = $9,935,043 / $7,421,157 = 1.33875 (133.87%)

**Result: 1.3387 (133.87%)**

**Important data integrity note:** A NOI margin above 100% means NOI exceeds EGI, which is inconsistent with the standard real estate accounting identity NOI = EGI − Operating Expenses. Under that identity, NOI should equal $7,421,157 − $3,414,161 = $4,006,996, yielding a margin of approximately 53.99%. The discrepancy arises because the property manager's reported NOI of $9,935,043 includes $5,928,047 in capital recoveries and above-the-line reimbursements (as disclosed in Artifact 2) that are not part of the standard EGI computation. These additional income streams — tenant pass-throughs, insurance recoveries, and tax refunds — are included in the property manager's NOI reporting methodology but sit outside the PGI − Vacancy + Other Income framework used to compute EGI.

For the CIO presentation, the NOI margin of 133.87% should be presented with this caveat: the property manager's NOI definition is broader than the standard EGI-based NOI. If the CIO requires a margin consistent with the standard identity, the adjusted NOI margin would be $4,006,996 / $7,421,157 = 53.99%. However, the reported NOI of $9,935,043 is the figure used for DSCR and other lender metrics, so both perspectives should be disclosed.

Marcelo computed 142.01% using his incorrect EGI of $6,996,217.

---

## Q6: Front-End Housing Ratio

**Formula:** Front-End Housing Ratio = Total Housing Expense / Gross Income

**Inputs (from Artifact 4, Borrower Pre-Qualification):**
- Total Annual Housing Expense: $200,248
- Endowment Gross Income (Annual): $7,197,644

**Calculation:**
Front-End Housing Ratio = $200,248 / $7,197,644 = 0.02782 (2.78%)

**Result: 0.0278 (2.78%)**

This is well below the lender's maximum of 28.00%, indicating the endowment easily qualifies on the front-end ratio.

Marcelo's preliminary figure of 2.78% matches, as he used the correct inputs for this metric.

---

## Q7: Equity Multiple (Cash-on-Cash)

**Formula:** Equity Multiple = Total Equity Distributions / Equity Invested

**Inputs (from Artifact 3, Investor Return Summary):**
- Total Equity Distributions to Date: $4,004,956
- Total Equity Invested: $7,197,644

**Note:** Per endowment policy stated in Artifact 3, the equity multiple is computed on a cash-on-cash basis using total distributions received, excluding unrealized value.

**Calculation:**
Equity Multiple = $4,004,956 / $7,197,644 = 0.55643 (0.5564×)

**Result: 0.5564×**

Marcelo computed 0.6124× using an equity invested figure of $6,540,000 from a draft term sheet. The correct equity invested is $7,197,644 per the investor return summary (Artifact 3), which reflects the actual closing amount.

---

## Q8: Reconciliation Against Marcelo's Preliminary Numbers

| Metric | Marcelo's Value | Correct Value | Discrepancy | Source of Error |
|---|---|---|---|---|
| Vacant Units | 2,480 | 2,746 | −266 units | Used 28-Mar weekly snapshot instead of 31-Mar period-end count from Q1 property manager report |
| Vacancy Rate | 68.68% | 76.05% | −7.37 pp | Flows from wrong vacant unit count |
| Other Income | $6,890,000 | $7,314,940 | −$424,940 | Used Q4 2021 pro forma figure instead of Q1 2022 property manager report |
| Operating Expenses | $3,180,000 | $3,414,161 | −$234,161 | Used Q4 2021 pro forma figure instead of Q1 2022 property manager report |
| EGI | $6,996,217 | $7,421,157 | −$424,940 | Cascading error from wrong Other Income |
| OER | 45.45% | 46.01% | −0.56 pp | Both numerator (OpEx) and denominator (EGI) were wrong |
| NOI Margin | 142.01% | 133.87% | +8.14 pp | Wrong EGI denominator |
| Break-Even Occupancy | 104.46% | 264.97% | −160.51 pp | Wrong formula (used NOI denominator instead of GPI) AND wrong OpEx |
| Equity Multiple | 0.6124× | 0.5564× | +0.0560 | Used draft term sheet equity ($6,540,000) instead of actual closing equity ($7,197,644) |
| Front-End Housing Ratio | 2.78% | 2.78% | None | Correct inputs used |

**Summary of errors identified:**
1. **Stale vacancy data** — 28-Mar weekly snapshot vs. 31-Mar period-end report
2. **Prior-period operating data** — Q4 2021 OpEx and Other Income used instead of Q1 2022 figures
3. **Wrong break-even formula** — Used NOI as denominator instead of Gross Potential Income (this error was also stated by the compliance officer)
4. **Wrong equity invested** — Used $6,540,000 from a draft term sheet instead of $7,197,644 from the investor return summary

**Data quality concerns:**
- The compliance officer's email states the break-even occupancy formula with NOI in the denominator. This is incorrect — the standard formula uses Gross Potential Income. Both the compliance officer and Marcelo used the wrong formula.
- The NOI margin exceeding 100% reflects the property manager's broader NOI definition, which includes $5,928,047 in capital recoveries and above-the-line reimbursements not captured in the standard EGI framework. This should be disclosed to the CIO with both the reported margin (133.87%) and the standard-basis margin (53.99%).
- The break-even occupancy of 264.97% reflects the lender-defined GPI (All Sources) metric, which captures only a narrow subset of the property's total income. While alarming on its face, the property's viability depends on Other Income and capital recovery streams that fall outside this metric. This context must accompany the risk flag in the CIO presentation.