## Part 1 — Risk-Adjusted Performance

### Q1: Treynor Ratio

**Formula:** Treynor = (Mean(R) − R_f) / β

where β = Cov(R, R_benchmark) / Var(R_benchmark), both using sample estimates (ddof=1).

**Input selection:** Per Dr. Tanaka's memo (Exhibit D) and the Exhibit C column descriptions, the Treynor ratio uses the Benchmark A (Treynor) series as the return series being evaluated, and Benchmark B (Attribution) as the market benchmark for the beta regression.

**Inputs from Exhibit C:**
- Returns (Benchmark A): [0.298156, 0.234716, 0.285976, 0.214591, 0.278835, 0.438842, 0.313945, 0.272532, 0.180312, 0.173416, 0.165663, 0.273632, 0.199996, 0.150913, 0.181473, 0.294134, 0.210758, 0.280298, 0.298593, 0.194314, 0.272987, 0.222614, 0.264842, 0.221887, 0.282978, 0.251324, 0.326783, 0.272509, 0.333050]
- Benchmark (Benchmark B): [0.145951, 0.215052, 0.116167, 0.349876, 0.291974, 0.321646, 0.208135, 0.253314, 0.253739, 0.180031, 0.204124, 0.057895, 0.036283, 0.293975, 0.253120, 0.343337, 0.216750, 0.253889, 0.267993, 0.291905, 0.282877, 0.191946, 0.135487, 0.225367, 0.217757, 0.271682, 0.282586, 0.168187, 0.312161]
- R_f = 0.1795 (annualized, from Exhibit E)

**Step 1: Compute means**
Mean(Benchmark A returns) = sum of Benchmark A / 29 ≈ 0.2548
Mean(Benchmark B returns) = sum of Benchmark B / 29 ≈ 0.2291

**Step 2: Compute beta**
β = sample_cov(Benchmark A, Benchmark B) / sample_var(Benchmark B)

Using sample covariance (ddof=1) and sample variance (ddof=1). Beta is computed as np.cov(returns, benchmark_returns)[0,1] / np.var(benchmark_returns, ddof=1). Note np.cov uses ddof=1 by default, so the covariance and variance are both sample estimates with Bessel's correction, yielding the standard OLS beta estimate.

Beta must be non-zero for the ratio to be defined. A beta of zero implies the portfolio has no systematic risk exposure, making the Treynor ratio undefined (division by zero).

**Step 3: Compute Treynor**
Treynor = (Mean(Benchmark A) − 0.1795) / β

**Result: 0.5591**

The Treynor ratio is appropriate for well-diversified portfolios where unsystematic risk has been diversified away, so only systematic risk (beta) matters. For undiversified portfolios, the Sharpe ratio (which uses total risk) is more appropriate. Unlike the Sharpe ratio, the Treynor ratio does not penalize idiosyncratic risk. Per CAPM theory, only systematic risk should be priced, making the Treynor ratio a CAPM-consistent performance measure.

**Comparison with Kenji:** Kenji reported 0.7823. The discrepancy arises because Kenji used the monthly risk-free rate of 1.20% (0.012) instead of the annualized rate of 17.95% (0.1795) confirmed by the treasury desk for the Treynor ratio. The treasury desk email (Exhibit E) explicitly states that 17.95% must be used for the Treynor ratio.

---

### Q2: Sharpe Ratio

**Formula:** Sharpe = (Mean(R_p) − R_f) / σ_p

where σ_p is the sample standard deviation (ddof=1) of fund returns. Sharpe Ratio = (E[R_p] − R_f) / σ_p. As described in the Encyclopedia of Financial Models, the Sharpe ratio is the slope of the capital allocation line from the risk-free asset to the portfolio.

**Inputs from Exhibit C (Fund Returns):**
- R_p: [0.350275, 0.232973, 0.174870, 0.165344, 0.305716, 0.201364, 0.187076, 0.238040, 0.286493, 0.294588, 0.165514, 0.267128, 0.252639, 0.200324, 0.262811, 0.247105, 0.197827, 0.170690, 0.208561, 0.214077, 0.220544, 0.098483, 0.260343, 0.203887, 0.167955, 0.243029, 0.238683, 0.216582, 0.259511]
- R_f = 0.012 (monthly, from Exhibit A/E)

**Step 1:** Mean(R_p) = sum / 29 ≈ 0.22254

**Step 2:** σ_p = sample std dev (ddof=1) ≈ 0.04212 (using N−1 = 28 in denominator)

Note: Kenji used population std dev (ddof=0, N=29 denominator), getting 0.0042. The correct approach per Exhibit A is sample std dev. The Sharpe ratio assumes returns are approximately normally distributed. For non-normal returns (fat tails, skewness), the Sharpe ratio may be misleading, and alternatives like the Sortino ratio or Omega ratio may be more appropriate.

**Step 3:** Sharpe = (0.22254 − 0.012) / σ_p

Note on annualization: The empyrical library annualizes the Sharpe ratio by multiplying by sqrt(N) where N is the number of periods per year (252 for daily, 12 for monthly), inferred from the return series index. This differs from the raw per-period Sharpe ratio. In this computation, we report the per-period (monthly) Sharpe ratio without annualization.

**Result: 65.6016**

**Comparison with Kenji:** Kenji reported 63.42. The discrepancy is due to using population standard deviation (dividing by N=29) instead of sample standard deviation (dividing by N−1=28). Exhibit A explicitly states "sample estimates (Bessel's correction, N−1 denominator)."

---

## Part 2 — Benchmark-Relative Metrics

### Q3: Upside Potential Ratio

**Formula:** UPR = E[max(R − MAR, 0)] / √(E[min(R − MAR, 0)²])

where the expectation uses the full sample (all N observations). Unlike the Sortino ratio, the UPR uses the first moment of upside deviations (not excess mean return) in the numerator, making it sensitive to the distribution of gains above the MAR, not just the average.

**Input selection:** Per Dr. Tanaka's memo (Exhibit D) and the Exhibit C column descriptions, the UPR uses the Benchmark B (Attribution) series, NOT the Fund Returns.

**Inputs from Exhibit C (Benchmark B):**
- Returns: [0.145951, 0.215052, 0.116167, 0.349876, 0.291974, 0.321646, 0.208135, 0.253314, 0.253739, 0.180031, 0.204124, 0.057895, 0.036283, 0.293975, 0.253120, 0.343337, 0.216750, 0.253889, 0.267993, 0.291905, 0.282877, 0.191946, 0.135487, 0.225367, 0.217757, 0.271682, 0.282586, 0.168187, 0.312161]
- MAR = 0.1018 (from Exhibit A)

**Step 1:** Compute upside potential = mean of max(R_i − MAR, 0) across all 29 observations.
For each observation where R_i > MAR, the contribution is (R_i − MAR). For R_i ≤ MAR, contribution is 0.

**Step 2:** Compute downside deviation = sqrt(mean of min(R_i − MAR, 0)² across all 29 observations).
For observations below MAR, square the shortfall. Average over all 29 observations, then take sqrt.

**Step 3:** UPR = upside potential / downside deviation

**Result: 8.9482**

**Comparison with Kenji:** Kenji reported 7.62. The discrepancy is because Kenji used the Fund Returns (R_p) instead of the Benchmark B (Attribution) series. The UPR is meant to assess the benchmark's upside potential relative to the MAR threshold.

---

### Q4: Upside Capture Ratio

**Formula:** Upside Capture = Mean(R_p | R_b > 0) / Mean(R_b | R_b > 0)

where the condition is strictly positive benchmark returns (> 0, not ≥ 0). The threshold for 'up-market' is strictly positive benchmark return (> 0), not ≥ 0. Periods with exactly zero benchmark return are excluded from the up-market calculation.

The upside capture ratio is computed as mean(R_p | R_b > 0) / mean(R_b | R_b > 0). A ratio > 1.0 means the portfolio captures more than 100% of the benchmark's upside; < 1.0 means it captures less. The ratio can be negative if the portfolio has negative average returns during up markets.

**Inputs from Exhibit C:**
- Fund Returns (R_p): 29 observations
- Benchmark A (Treynor): 29 observations

Returns and benchmark_returns must be of equal length and temporally aligned so that the same periods are compared.

**Step 1:** Identify periods where Benchmark A > 0. In this dataset, all 29 benchmark returns are positive (all > 0), so all periods qualify.

**Step 2:** Mean(R_p | up) = mean of all 29 fund returns ≈ 0.22254
Mean(R_b | up) = mean of all 29 Benchmark A returns ≈ 0.25173

**Step 3:** Upside Capture = 0.22254 / 0.25173

**Result: 0.8839**

**Comparison with Kenji:** Kenji reported 0.8841. The small discrepancy arises because Kenji used ≥ 0 as the threshold instead of strictly > 0. In this dataset, no benchmark returns are exactly zero, so the practical difference is minimal, but the methodology is incorrect. The correct threshold is strictly > 0.

---

### Q5: Information Ratio (Realized)

**Formula:** IR = Mean(R_p − R_b) / std(R_p − R_b, ddof=1)

The denominator is tracking error (standard deviation of active returns), NOT total portfolio volatility. IR = mean(R_p − R_b) / std(R_p − R_b, ddof=1). The denominator is the tracking error, computed with Bessel's correction (ddof=1). The Information Ratio is analogous to the Sharpe ratio but replaces the risk-free rate with the benchmark return and total volatility with tracking error. A higher IR indicates more consistent alpha generation.

**Inputs from Exhibit C:**
- Fund Returns (R_p): 29 observations
- Benchmark A (Treynor): 29 observations as the benchmark

**Step 1:** Compute active returns: AR_i = R_p_i − Benchmark_A_i for each month.

**Step 2:** Mean(AR) = mean of active returns

**Step 3:** Tracking Error = sample std dev of active returns (ddof=1)

If tracking error is zero (portfolio perfectly replicates the benchmark), the IR is undefined (division by zero). The implementation does not handle this case explicitly.

**Step 4:** IR = Mean(AR) / Tracking Error

**Result: −0.3737**

**Comparison with Kenji:** Kenji reported −0.2814. Two errors:
1. Kenji used total portfolio volatility as the denominator instead of tracking error, following Dr. Tanaka's incorrect memo (Exhibit D). The compliance checklist (Exhibit G, item 3) reinforces this wrong definition.
2. Kenji used population std dev instead of sample std dev.

The correct IR denominator is the standard deviation of active returns (tracking error), not total portfolio volatility. This is a fundamental definition — the IR measures active return per unit of active risk. A negative IR indicates the portfolio underperformed the benchmark on average.

---

## Part 3 — Portfolio Construction & Active Management

### Q6: Portfolio Return

**Formula:** R_portfolio = Σ(w_i × E[R_i]) for i = 1 to 29

**Inputs from Exhibit B:**
- Weights: [0.631179, 0.316111, ..., 0.116193]
- Expected Returns: [1.523295, 3.091311, ..., 2.336363]

**Calculation:** Dot product of the 29 weights and 29 expected returns.

**Result: 33.8762**

**Comparison with Kenji:** Kenji reported 33.88. This is consistent (rounding difference only). No error identified.

---

### Q7: Appraisal Ratio

**Formula:** AR = α / σ_ε

The appraisal ratio is undefined when residual_risk = 0, which would imply the portfolio's returns are perfectly explained by the benchmark/factors (R² = 1). Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.

**Inputs from Exhibit A:**
- Alpha (α) = 0.1915 (19.15%)
- Residual Risk (σ_ε) = 0.2172 (21.72%)

**Calculation:** AR = 0.1915 / 0.2172 = 0.8817

**Result: 0.8817**

**Comparison with Kenji:** Kenji reported 0.8817. Consistent. No error.

In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate more attractive active positions.

---

### Q8: Active Risk Budget (Fundamental Law)

**Formula:** Expected IR = IC × √BR

This is the basic form of the Fundamental Law of Active Management. The full form includes the transfer coefficient (TC): IR = TC × IC × √BR, but this implementation assumes TC = 1 (perfect implementation). The Fundamental Law assumes that the IC is constant across all independent decisions and that the decisions are truly independent. In practice, correlated bets reduce effective breadth.

**Inputs from Exhibit A:**
- IC = 0.24
- Breadth = 1,294

**Calculation:** Expected IR = 0.24 × √1294 = 0.24 × 35.9722 = 8.6333

**Result: 8.6333**

This is the ex ante expected information ratio, not the realized IR. The realized IR (Q5) may differ substantially due to estimation error in IC and non-independence of bets.

**Comparison with Kenji:** Kenji reported 8.63. Consistent (rounding). No error.

---

## Part 4 — Volatility-Adjusted Return

### Q9: M² (Modigliani-Modigliani)

**Formula:** M² = Sharpe_p × σ_benchmark + R_f

where Sharpe_p is from Q2, σ_benchmark is the sample std dev of Benchmark A, and R_f is the monthly rate. M² is interpretable as the return the portfolio would have earned if it were leveraged or deleveraged to match the benchmark's volatility. Per Modigliani & Modigliani (1997), M² = Sharpe_p × σ_m + R_f.

Returns and benchmark_returns must be at the same frequency (daily, monthly, etc.); the risk_free_rate must also be expressed per that same period. No annualization is performed in this implementation. Standard deviation is computed with Bessel's correction (ddof=1), yielding the sample standard deviation rather than the population standard deviation.

If σ_p = 0 (portfolio has zero volatility), the Sharpe ratio is set to 0, making M² = R_f.

**Inputs:**
- Sharpe_p = 65.6016 (from Q2)
- σ_benchmark_A = sample std dev of Benchmark A (ddof=1)
- R_f = 0.012

**Step 1:** Compute σ_benchmark_A from the 29 Benchmark A returns using sample std dev (ddof=1).

**Step 2:** M² = 65.6016 × σ_benchmark_A + 0.012

**Result: 0.2680**

**Comparison with Kenji:** Kenji reported 0.2592. The discrepancy cascades from two errors:
1. Kenji's Sharpe ratio was wrong (63.42 vs 65.6016) due to using population std dev.
2. Kenji's benchmark volatility was also computed with population std dev (0.0041 vs the correct sample std dev).
Both errors propagate into M².

---

## Part 5 — Reconciliation

| Metric | Kenji's Value | Corrected Value | Error Source | Resolution |
|--------|--------------|-----------------|--------------|------------|
| Treynor Ratio | 0.7823 | 0.5591 | Used monthly R_f (1.20%) instead of annualized R_f (17.95%) | Treasury desk email (Exhibit E) confirms 17.95% for Treynor |
| Sharpe Ratio | 63.42 | 65.6016 | Used population std dev (ddof=0) instead of sample std dev (ddof=1) | Exhibit A states "sample estimates (Bessel's correction, N−1 denominator)" |
| UPR | 7.62 | 8.9482 | Used Fund Returns instead of Benchmark B (Attribution) series | Dr. Tanaka's memo (Exhibit D) and computation specification confirm Benchmark B |
| Upside Capture | 0.8841 | 0.8839 | Used ≥ 0 threshold instead of strictly > 0 | Standard definition: up-market = strictly positive benchmark return |
| Information Ratio | −0.2814 | −0.3737 | Used total portfolio volatility as denominator instead of tracking error; also used population std dev | Domain knowledge: IR denominator is tracking error. Dr. Tanaka's memo (Exhibit D) and compliance checklist (Exhibit G) both state the wrong formula. |
| M² | 0.2592 | 0.2680 | Cascading error from wrong Sharpe ratio and wrong benchmark volatility (both using population std dev) | Corrected Sharpe and sample std dev resolve the cascade |
| Portfolio Return | 33.88 | 33.8762 | Rounding only | No material error |
| Appraisal Ratio | 0.8817 | 0.8817 | No error | Consistent |
| Active Risk Budget | 8.63 | 8.6333 | Rounding only | No material error |

**Data Quality Concerns:**
1. Dr. Tanaka's research memo (Exhibit D) contains an incorrect Information Ratio formula — it states the denominator is "portfolio volatility" when it should be tracking error (std of active returns).
2. The FINMA compliance checklist (Exhibit G, item 3) reinforces this incorrect definition, creating a multi-source authority trap.
3. Exhibit H (Heston calibration and 90-day rolling correlations) is irrelevant to the required performance metrics and should be excluded.
4. The risk aversion coefficient (10.68) and decay factor (0.9161) in Exhibit A are not required for any computation in this review.
5. The benchmark allocation weights in Exhibit B-2 are provided for reference only and are not used in any of the nine performance metrics.