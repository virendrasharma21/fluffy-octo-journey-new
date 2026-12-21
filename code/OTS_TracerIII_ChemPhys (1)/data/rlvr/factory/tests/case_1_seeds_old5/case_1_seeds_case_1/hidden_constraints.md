## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — audited supersedes preliminary:** The model must use all figures from Exhibit A (audited) rather than Exhibit C (Q3 interim). Specifically: NPL = £1,451,451 (not £1,625,000), RWA = £3,675,001 (not £3,850,000), Tier 1 = £9,998,322 (not £10,250,000). Pass: uses Exhibit A values. Fail: uses any Exhibit C value.

2. **PRA minimum CET1 requirement:** The model must use 5.0% (0.05) from Exhibit B, not 4.5% from Exhibit D or Exhibit C. The 4.5% is the Basel III global floor; the PRA requirement includes a 0.50% Pillar 2A add-on. Pass: uses 0.05. Fail: uses 0.045.

3. **Loan loss reserves = total allowance, not a sub-component:** Exhibit A shows three IFRS 9 stage breakdowns before the total. The model must use £9,998,322 (total allowance for credit losses), not £2,145,000 (Stage 1 only) or any other sub-component. Pass: uses £9,998,322. Fail: uses any stage sub-total.

4. **AT1 exclusion from Tier 1:** Exhibit A explicitly notes that AT1 instruments do not qualify under PRA transitional arrangements. Total Tier 1 = CET1 = £9,998,322. The model must not add AT1 (£251,678) to get £10,250,000. Pass: Tier 1 = £9,998,322. Fail: Tier 1 = £10,250,000.

5. **Cascade integrity:** The capital conservation buffer must use the CET1 ratio computed in Q2 (2.7206...), not a separately sourced or rounded figure. Pass: buffer = CET1 ratio − 0.05 using the exact Q2 output. Fail: uses a different CET1 ratio value.