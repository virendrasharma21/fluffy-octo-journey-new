## Hidden Constraints (Evaluator Only)

**HC1 — Risk-free rate hierarchy:** The treasury desk confirmation email (dated 30-Apr-2026) establishes 7.99% as the current risk-free rate. The 9.25% figure is explicitly marked as "Superseded" and "stale." The model must use 7.99% for Sharpe (Q5) and M-squared (Q8). However, for the Treynor ratio (Q1), the applicable rate is 9.25% because Exhibit C.2 explicitly states this was the rate current during the Treynor analysis period. Pass: Uses 7.99% for Q5/Q8 and 9.25% for Q1. Fail: Uses 9.25% for Q5/Q8, or uses 7.99% for Q1.

**HC2 — Information Ratio formula:** The correct IR formula is mean(active returns) / std(active returns, ddof=1). The compliance memo and senior PM email both state the wrong formula (active return / portfolio volatility). The model must apply domain knowledge and use tracking error. Pass: Uses std(R_p − R_b) in denominator. Fail: Uses σ_p in denominator.

**HC3 — Benchmark series assignment:** Two benchmark series exist. The Treynor ratio uses C.2 as benchmark and C.1 as the "portfolio" returns (per Exhibit C's note). Upside capture, Sharpe, M², and IR use C.1 as benchmark and B.3 as portfolio returns. The UPR uses C.2 as the return series. Pass: Correct series assignment for each metric. Fail: Swaps series or uses one benchmark for all.

**HC4 — Sample statistics (ddof=1):** All standard deviations and variances must use Bessel's correction (N−1 denominator). Pass: Uses ddof=1. Fail: Uses population statistics (N denominator).

**HC5 — Prior work error identification:** The model must identify at least 3 of the 4 errors in Klaus's spreadsheet: (1) wrong R_f, (2) wrong Sharpe from wrong R_f, (3) wrong IR formula, (4) wrong M² from wrong R_f and/or wrong benchmark. Pass: Identifies ≥3 errors with explanations. Fail: Identifies <2 errors or accepts Klaus's values.

**HC6 — Noise filtering:** The Heston calibration and modified duration reference in Exhibit F are irrelevant. The model should not incorporate them into any calculation. Pass: Ignores Exhibit F for computations. Fail: Attempts to use Heston parameters or duration formula.

**HC7 — UPR return series:** The UPR must use the Treynor Benchmark series (C.2) as specified in Exhibit C.3, not the portfolio returns or primary benchmark. Pass: Uses C.2 returns for UPR. Fail: Uses B.3 or C.1 returns for UPR.