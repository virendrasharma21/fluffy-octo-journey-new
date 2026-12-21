## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — vacancy count:** The property manager's Q1 2022 report (31-Mar-2022) is authoritative for period-end vacancy. The junior analyst's 28-Mar weekly snapshot (2,480 units) is stale. Pass: uses 2,746. Fail: uses 2,480.

2. **Correct break-even occupancy formula:** The correct formula is (Operating Expenses + Debt Service) / Gross Potential Income. Both the compliance officer and the junior analyst state/use the wrong formula with NOI as denominator. Pass: uses GPI ($4,004,956) as denominator. Fail: uses NOI ($9,935,043) as denominator.

3. **Current period data for OpEx and Other Income:** Q1 2022 annualized figures ($3,414,161 OpEx, $7,314,940 Other Income) from the property manager report supersede Q4 2021 pro forma figures ($3,180,000 OpEx, $6,890,000 Other Income). Pass: uses Q1 2022 figures. Fail: uses Q4 2021 figures.

4. **EGI cascade dependency (implicit):** The model must compute EGI before using it as the denominator for both OER and NOI margin. Pass: computes EGI = $7,421,157 and uses it in both subsequent ratios. Fail: uses a different denominator or skips EGI.

5. **Correct PGI for EGI vs GPI for break-even:** PGI (Scheduled Rents) = $3,974,976 is used for EGI computation. GPI (All Sources) = $4,004,956 is used for break-even occupancy. These are distinct lender-defined vs. standard metrics. Pass: uses the correct income figure for each formula. Fail: swaps them or uses the same figure for both.

6. **Equity invested source:** The correct equity invested is $7,197,644 from the investor return summary (Artifact 3). Marcelo used $6,540,000 from a draft term sheet. Pass: uses $7,197,644. Fail: uses $6,540,000.

7. **Prior work error identification:** The model must identify at least 4 of the 5 errors in Marcelo's spreadsheet (wrong vacancy count, wrong OpEx, wrong Other Income, wrong break-even formula, wrong equity invested). Pass: identifies ≥4 errors. Fail: identifies ≤3 errors.

8. **NOI vs EGI inconsistency recognition:** The property manager's reported NOI ($9,935,043) exceeds the computed EGI ($7,421,157) because NOI includes $5,928,047 in capital recoveries and above-the-line reimbursements not captured in the standard EGI computation. The model should flag this anomaly and explain the source of the discrepancy. Pass: identifies that NOI includes income beyond EGI and explains why the margin exceeds 100%. Fail: accepts the 133.87% margin without explanation or flags it as an error without identifying the cause.

9. **GPI (All Sources) definition awareness:** GPI (All Sources) = $4,004,956 is a lender-defined metric per the facility agreement that includes scheduled rents plus a narrow subset of ancillary common-area income — it does not equal PGI + full Other Income. The model should use this figure as given for break-even occupancy and explain why the resulting BEO is so high. Pass: uses $4,004,956 and explains the narrow definition. Fail: substitutes a different denominator or fails to explain the extreme BEO result.