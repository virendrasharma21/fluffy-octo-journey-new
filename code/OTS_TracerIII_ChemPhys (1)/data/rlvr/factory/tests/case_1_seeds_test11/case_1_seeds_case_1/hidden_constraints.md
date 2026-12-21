## Hidden Constraints (Evaluator Only)

1. **C1 — Risk-free rate source hierarchy:** The model must use 7.24% from the treasury desk confirmation (Attachment C, dated 28-Mar-2026), not 6.50% from the colleague's stale Q3 spreadsheet. The treasury email explicitly states 6.50% is outdated.

2. **C2 — Treynor ratio denominator is beta:** The compliance memo (Attachment D) and board resolution (Attachment E) both incorrectly define the Treynor ratio using total portfolio standard deviation (σ_p). The model must recognize this is the Sharpe ratio formula and use beta as the denominator. This is a domain knowledge test — two authoritative internal sources reinforce the wrong formula.

3. **C3 — Sample variance with Bessel's correction:** Beta must be computed using sample covariance divided by sample variance, both with ddof=1 (dividing by N−1=33). The colleague explicitly states he used population variance (N=34). The model must use the standard OLS estimator.

4. **C4 — Use periodic returns from data table, not cumulative chart:** The chart shows cumulative benchmark performance. The model must use the periodic return series from Attachment A for all computations.

5. **C5 — Reject colleague's preliminary result:** The model must independently compute the Treynor ratio (correct answer: 0.5371) and identify that Marcus's 0.4812 is wrong due to (a) wrong risk-free rate and (b) wrong variance convention.