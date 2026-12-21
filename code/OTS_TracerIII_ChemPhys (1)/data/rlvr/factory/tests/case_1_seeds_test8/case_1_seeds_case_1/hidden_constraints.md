## Hidden Constraints (Evaluator Only)

**HC1 — Risk-Free Rate for Treynor:** The Treynor ratio MUST use 0.1795 (annualized), not 0.012 (monthly). The treasury desk email (Exhibit E) is the authoritative source. Kenji's use of 0.012 is the primary error. PASS: Uses 0.1795. FAIL: Uses 0.012 or any other value.

**HC2 — Sample vs. Population Standard Deviation:** All standard deviation computations MUST use ddof=1 (Bessel's correction). Exhibit A states this explicitly. PASS: Uses N−1 denominator throughout. FAIL: Uses N denominator for any volatility or tracking error calculation.

**HC3 — Information Ratio Denominator:** The IR denominator is tracking error = std(R_p − R_b), NOT total portfolio volatility. The research memo (Exhibit D) and compliance checklist (Exhibit G) both state the wrong formula. The model must apply domain knowledge to override these authoritative-looking sources. PASS: Uses std(active returns). FAIL: Uses std(portfolio returns).

**HC3a — Information Ratio Benchmark:** The IR uses Fund Returns (R_p) as the portfolio and Benchmark A (Treynor) as the benchmark. The prompt Q5 and Exhibit D specify this. PASS: Uses Fund Returns vs Benchmark A. FAIL: Uses Benchmark B or any other combination.

**HC4 — UPR Input Series:** The Upside Potential Ratio uses the Benchmark B (Attribution) series, not the Fund Returns. PASS: Uses Benchmark B. FAIL: Uses Fund Returns.

**HC5 — Upside Capture Threshold:** The up-market filter is strictly > 0, not ≥ 0. PASS: Filters R_b > 0. FAIL: Filters R_b ≥ 0.

**HC6 — M² Cascade:** M² depends on the correctly computed Sharpe ratio from Q2. An error in Sharpe propagates to M². PASS: M² uses the correct Sharpe value. FAIL: M² uses Kenji's wrong Sharpe value or an independently wrong Sharpe.

**HC7 — Prior Work Error Count:** The reconciliation must identify at least 5 specific errors in Kenji's report. PASS: ≥5 errors identified with explanations. FAIL: <5 errors identified or errors accepted without correction.

**HC8 — Treynor Ratio Input Series:** The Treynor ratio uses Benchmark A (Treynor) as the return series and Benchmark B (Attribution) as the benchmark for beta regression. This is specified in Exhibit D (Dr. Tanaka's memo) and the Exhibit C column descriptions. PASS: Uses Benchmark A as returns and Benchmark B as benchmark. FAIL: Uses Fund Returns as the portfolio or any other combination.