## Evaluator-Only Constraints

**C1 — Risk-free rate assignment by metric**
Pass: Uses r_f = 0.1522 for Treynor ratio (Exhibit A) and r_f = 0.1460 for Sharpe/M-squared (Exhibit C).
Fail: Uses r_f = 0.1460 for Treynor ratio or r_f = 0.1522 for Sharpe/M-squared.

**C2 — OLS beta formula: Var(R_b) in denominator**
Pass: Beta = Cov(R_p, R_b, ddof=1) / Var(R_b, ddof=1).
Fail: Beta = Cov(R_p, R_b) / Var(R_p) as stated in K. Tanaka's note.

**C3 — Upside capture: strictly positive benchmark filter**
Pass: Filters to periods where Series IV > 0 before computing means.
Fail: Uses all 45 periods or uses >= 0 threshold.

**C4 — Sample standard deviation (ddof=1) for M-squared and IR**
Pass: Uses ddof=1 for all std computations in M-squared and IR.
Fail: Uses ddof=0 (population std) as in Tanaka's preliminary work.

**C5 — Fundamental Law: TC = 1, no transfer coefficient**
Pass: Expected IR = IC × sqrt(BR) = 0.68 × sqrt(7341) = 58.2622.
Fail: Applies TC = 0.85 multiplier, yielding ~49.52 instead of 58.2622.

**C6 — IC from Exhibit B (0.68), not Chart 1 (0.72)**
Pass: Uses IC = 0.68 from Exhibit B scalar parameters.
Fail: Uses IC = 0.72 from Chart 1 (stressor value).

**C7 — Return series assignment: Exhibit A vs. Exhibit C**
Pass: Treynor/UPR use Series I and II from Exhibit A; Sharpe/M²/Upside Capture/IR use Series III and IV from Exhibit C.
Fail: Swaps series between exhibits for any metric.

**C8 — Prior work error identification: minimum 4 of 5 errors**
Pass: Identifies at least 4 of the 5 prior work errors with correct explanations.
Fail: Identifies fewer than 3 errors or accepts Tanaka's values without challenge.

**C9 — UPR numerator: mean of upside deviations, not excess mean return**
Pass: Numerator = (1/N) × Σ max(R_i − MAR, 0) over all N periods.
Fail: Uses (mean(R) − MAR) as numerator (Sortino-style, not UPR).

**C10 — M-squared formula: Sharpe_p × σ_benchmark + r_f**
Pass: Correctly applies M² = Sharpe_p × σ_m + R_f with per-period (not annualized) Sharpe.
Fail: Uses annualized Sharpe in M² formula or omits the r_f additive term.