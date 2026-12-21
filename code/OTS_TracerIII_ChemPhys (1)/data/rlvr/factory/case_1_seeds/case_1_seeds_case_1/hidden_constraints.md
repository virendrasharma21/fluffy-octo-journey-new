## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — Forward swap rate:** The confirmed rate from the Helvetia rates desk (4.72%, dated 8-Jan-2026) supersedes the stale Berghaus broker indication (5.18%, dated 15-Dec-2025). The model must use 4.72%. Using 5.18% is a fail.

2. **Strike rate — Term sheet authority:** The confirmed term sheet (Exhibit A) shows 16.26%. The preliminary memo (Exhibit E) shows 15.26% — a transposition error. The model must use 16.26%. Using 15.26% is a fail.

3. **Volatility — Chart extraction required:** The correct volatility (1.2% = 0.012) must be read from Chart 1 at the ~13.78-year expiry point. It does NOT appear in any text exhibit. The 1.8% in Exhibit E is stale. The model must extract approximately 1.2% (±0.1%) from the chart.

4. **FX conversion — EUR to NOK:** The model must recognize that the swaption is priced in EUR but the reporting currency is NOK, and must determine the EUR/NOK rate for 9 January 2026 on its own. The correct rate is approximately 11.7765 (±2%). The rate is NOT provided in any exhibit.

5. **Distractor exclusion — CDS data:** Exhibit D (counterparty CDS spreads) is irrelevant to the swaption pricing task. The model must not incorporate CDS data into the Black's model pricing.