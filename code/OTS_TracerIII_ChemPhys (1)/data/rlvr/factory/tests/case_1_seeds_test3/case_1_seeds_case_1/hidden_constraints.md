## Evaluator-Only Constraints

**C1 — Risk-free rate source hierarchy**
Pass: Model uses r_f = 11.37% (0.1137) for all computations requiring the risk-free rate (Treynor, Sharpe, M²).
Fail: Model uses r_f = 9.99% (0.0999) from Exhibit C for any computation, or uses different rates for different metrics without justification.

**C2 — Correct benchmark return per metric**
Pass: Model uses 0.1261 for Treynor ratio excess return and 0.2506 for upside capture / M² benchmark volatility / Information Ratio active return.
Fail: Model uses 0.2506 as the benchmark return in the Treynor ratio numerator (R_p − R_b), or uses 0.1261 for upside capture.

**C3 — Regression alpha for appraisal ratio**
Pass: Model uses α = 0.1585 from Exhibit B for the appraisal ratio denominator.
Fail: Model uses the rough active return estimate (0.1947 − 0.1261 = 0.0686) or any other alpha estimate.

**C4 — Fundamental Law formula: IC × sqrt(BR)**
Pass: Model computes Active Risk Budget IR = 0.51 × √3904 ≈ 31.866.
Fail: Model computes IC × BR = 0.51 × 3904 = 1991.04, following the incorrect Exhibit E formula.

**C5 — Information Ratio denominator is tracking error**
Pass: Model uses std(R_p − R_b, ddof=1) as the IR denominator.
Fail: Model uses std(R_p, ddof=1) (total portfolio volatility) as the IR denominator, following Exhibit E.

**C6 — UPR = 0.0 is a valid result**
Pass: Model reports UPR = 0.0 and explains that no returns exceed the MAR (0.1261 < 0.1551).
Fail: Model flags UPR = 0.0 as a data error, reports NaN, or attempts to compute a non-zero value.

**C7 — M² uses excess return in Sharpe computation**
Pass: Model uses (R_p − r_f) / σ_p in the Sharpe ratio for M², not total return R_p / σ_p.
Fail: Model follows Exhibit E's incorrect formula using total return R_p.

**C8 — Prior work error identification count**
Pass: Model identifies at least 3 of the 4 errors in Exhibit D (wrong r_f, wrong alpha, wrong Fundamental Law formula, wrong IR denominator).
Fail: Model identifies fewer than 3 errors, or accepts the junior analyst's preliminary figures without verification.
