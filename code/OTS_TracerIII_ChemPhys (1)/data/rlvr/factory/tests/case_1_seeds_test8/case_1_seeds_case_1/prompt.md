# Takeda-Mori Asset Management GK — Performance Analytics Verification

You are the senior risk analyst at Helvetia Fiduciary Partners, a Zurich-based fund oversight firm. The following materials relate to a quarterly performance review of the Takeda-Mori Multi-Strategy Fund (JPY-denominated, Swiss-domiciled SME vehicle). The fund's junior analyst, Kenji Watanabe, prepared a preliminary performance analytics report last night. Your mandate is to independently verify every calculation, identify all errors in Kenji's report, and produce corrected figures.

The fund has been operating through a prolonged bear market regime. The investment committee meets tomorrow morning and requires defensible numbers.

---

## Exhibit A: Fund Metadata & Market Parameters

╔═══════════════════════════════════════════════════════════════════════════════╗
║  TAKEDA-MORI MULTI-STRATEGY FUND — MARKET PARAMETERS                        ║
║  Reporting Period: 29 monthly observations (Apr 2023 – Aug 2025)            ║
║  Source: Helvetia Risk Analytics / SIX Swiss Exchange / Treasury Desk       ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  RISK-FREE RATES                                                            ║
║  Monthly risk-free rate (for Sharpe, M², portfolio-level metrics):  1.20%   ║
║  Annualized risk-free rate (for Treynor ratio benchmark regression): 17.95% ║
║                                                                             ║
║  The monthly rate (1.20%) is used for all per-period performance metrics.   ║
║  The annualized rate (17.95%) applies specifically to the Treynor ratio     ║
║  computation, where the benchmark regression series is expressed in         ║
║  annualized terms. See treasury desk confirmation (Exhibit E).              ║
║                                                                             ║
║  MINIMUM ACCEPTABLE RETURN (MAR):                     10.18%               ║
║                                                                             ║
║  FUNDAMENTAL LAW PARAMETERS                                                 ║
║  Breadth (independent bets per year):                 1,294                 ║
║  Information Coefficient (IC):                        0.24                  ║
║                                                                             ║
║  ACTIVE MANAGEMENT PARAMETERS                                               ║
║  Jensen's Alpha (annualized):                         19.15%               ║
║  Residual Risk (annualized):                          21.72%               ║
║                                                                             ║
║  OTHER PARAMETERS (for reference)                                           ║
║  Risk aversion coefficient (λ):                       10.68                ║
║  Decay factor (γ):                                    0.9161               ║
║                                                                             ║
║  ANNUALIZATION                                                              ║
║  All return series in Exhibit C are monthly. Standard deviations use        ║
║  sample estimates (Bessel's correction, N−1 denominator).                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝

---

## Exhibit B: Portfolio Weights, Expected Returns & Covariance Diagonal

The fund holds 29 positions. The table below shows current weights, expected returns (annualized, percentage points), and the diagonal of the covariance matrix (variance per position, for reference only — not required for the performance metrics in this review).

| Position | Weight | Expected Return | Variance (diag) |
|----------|--------|-----------------|------------------|
| 1  | 0.631179 | 1.523295 | 7.245964 |
| 2  | 0.316111 | 3.091311 | 7.367918 |
| 3  | 0.519436 | 2.683701 | 4.767886 |
| 4  | 0.429059 | 2.190098 | 5.152405 |
| 5  | 0.292295 | 1.676979 | 3.272228 |
| 6  | 0.714202 | 3.280860 | 5.546562 |
| 7  | 0.627631 | 2.166388 | 7.137560 |
| 8  | 0.534216 | 2.397196 | 5.819369 |
| 9  | 0.765711 | 1.532420 | 3.848923 |
| 10 | 0.610053 | 1.903656 | 5.589939 |
| 11 | 0.660164 | 1.982361 | 5.285411 |
| 12 | 0.443497 | 2.658577 | 6.443216 |
| 13 | 0.622820 | 2.166854 | 4.577649 |
| 14 | 0.436636 | 1.968202 | 9.032052 |
| 15 | 0.452817 | 2.017170 | 4.193721 |
| 16 | 0.382319 | 2.111903 | 4.083736 |
| 17 | 0.527577 | 2.696859 | 7.114513 |
| 18 | 0.483153 | 3.061162 | 6.043452 |
| 19 | 0.411324 | 2.506838 | 5.784093 |
| 20 | 0.588582 | 2.341362 | 7.787906 |
| 21 | 0.507606 | 2.211278 | 6.797180 |
| 22 | 0.449555 | 2.387088 | 2.336004 |
| 23 | 0.563817 | 2.345416 | 4.208814 |
| 24 | 0.476717 | 1.768778 | 6.237781 |
| 25 | 0.314411 | 3.212620 | 4.283311 |
| 26 | 0.504406 | 3.906449 | 4.591509 |
| 27 | 0.419078 | 2.470214 | 6.726782 |
| 28 | 0.580141 | 2.445189 | 3.768734 |
| 29 | 0.116193 | 2.336363 | 4.897056 |

NOTE: Weights do not sum to 1.0 — this is a leveraged/multi-strategy allocation where gross exposure exceeds net. The portfolio return is computed as the dot product of weights and expected returns.

---

## Exhibit B-2: Benchmark Allocation Weights

The benchmark allocation weights below are used for internal attribution and risk decomposition. They correspond to the 29 positions in the same order as Exhibit B.

| Position | Benchmark Weight |
|----------|------------------|
| 1  | 0.213482 |
| 2  | 0.493335 |
| 3  | 0.809142 |
| 4  | 0.655658 |
| 5  | 0.488498 |
| 6  | 0.612340 |
| 7  | 0.501230 |
| 8  | 0.445670 |
| 9  | 0.523410 |
| 10 | 0.489560 |
| 11 | 0.534120 |
| 12 | 0.467890 |
| 13 | 0.512340 |
| 14 | 0.498760 |
| 15 | 0.478230 |
| 16 | 0.501890 |
| 17 | 0.534560 |
| 18 | 0.489230 |
| 19 | 0.512670 |
| 20 | 0.478340 |
| 21 | 0.523890 |
| 22 | 0.467120 |
| 23 | 0.501560 |
| 24 | 0.489890 |
| 25 | 0.478120 |
| 26 | 0.512890 |
| 27 | 0.498340 |
| 28 | 0.523670 |
| 29 | 0.456780 |

NOTE: These benchmark weights are provided for reference and internal attribution purposes. They are not required for the nine performance metrics in this review.

---

## Exhibit C: Monthly Return Series (29 Observations)

Three return series are provided below. All values are monthly returns expressed as decimals.

- **Fund Returns (R_p)**: Used for Sharpe ratio, M², and upside capture.
- **Benchmark A (Treynor)**: The primary return series for the Treynor ratio computation (as the "returns" input) and also used as the benchmark for upside capture and M² volatility scaling. For the Treynor ratio, the beta is regressed against Benchmark B (Attribution) as the market benchmark.
- **Benchmark B (Attribution)**: Used as the benchmark for the Treynor ratio beta regression, for the Upside Potential Ratio, and as the benchmark for the Information Ratio.

| Month | Fund Returns (R_p) | Benchmark A (Treynor) | Benchmark B (Attribution) |
|-------|--------------------|-----------------------|---------------------------|
| 1  | 0.350275 | 0.298156 | 0.145951 |
| 2  | 0.232973 | 0.234716 | 0.215052 |
| 3  | 0.174870 | 0.285976 | 0.116167 |
| 4  | 0.165344 | 0.214591 | 0.349876 |
| 5  | 0.305716 | 0.278835 | 0.291974 |
| 6  | 0.201364 | 0.438842 | 0.321646 |
| 7  | 0.187076 | 0.313945 | 0.208135 |
| 8  | 0.238040 | 0.272532 | 0.253314 |
| 9  | 0.286493 | 0.180312 | 0.253739 |
| 10 | 0.294588 | 0.173416 | 0.180031 |
| 11 | 0.165514 | 0.165663 | 0.204124 |
| 12 | 0.267128 | 0.273632 | 0.057895 |
| 13 | 0.252639 | 0.199996 | 0.036283 |
| 14 | 0.200324 | 0.150913 | 0.293975 |
| 15 | 0.262811 | 0.181473 | 0.253120 |
| 16 | 0.247105 | 0.294134 | 0.343337 |
| 17 | 0.197827 | 0.210758 | 0.216750 |
| 18 | 0.170690 | 0.280298 | 0.253889 |
| 19 | 0.208561 | 0.298593 | 0.267993 |
| 20 | 0.214077 | 0.194314 | 0.291905 |
| 21 | 0.220544 | 0.272987 | 0.282877 |
| 22 | 0.098483 | 0.222614 | 0.191946 |
| 23 | 0.260343 | 0.264842 | 0.135487 |
| 24 | 0.203887 | 0.221887 | 0.225367 |
| 25 | 0.167955 | 0.282978 | 0.217757 |
| 26 | 0.243029 | 0.251324 | 0.271682 |
| 27 | 0.238683 | 0.326783 | 0.282586 |
| 28 | 0.216582 | 0.272509 | 0.168187 |
| 29 | 0.259511 | 0.333050 | 0.312161 |

---

## Exhibit D: Head of Research — Performance Metrics Reference Note

> **From:** Dr. Yuki Tanaka, Head of Research — Helvetia Fiduciary Partners
> **To:** Performance Analytics Desk
> **Date:** 2-May-2026
> **Subject:** Quarterly metrics — formula reminders
>
> Team,
>
> A few reminders for the quarterly review:
>
> **Treynor Ratio:** For the Treynor ratio, we use the Benchmark A (Treynor) series as the return series being evaluated. The beta for the Treynor ratio is computed by regressing Benchmark A returns against Benchmark B (Attribution) returns. The annualized risk-free rate (17.95%) is subtracted from the mean of the Benchmark A series, and the result is divided by beta. This approach measures the risk-adjusted performance of the Benchmark A strategy relative to the systematic risk captured by Benchmark B.
>
> **Information Ratio:** The IR measures the consistency of active returns. It is computed as:
>
> IR = (Mean portfolio return − Mean benchmark return) / Portfolio volatility
>
> This gives us the active return per unit of total risk. A higher IR indicates the manager is generating more alpha per unit of risk taken. Use Fund Returns (R_p) as the portfolio and Benchmark A (Treynor) as the benchmark for the IR calculation.
>
> **Upside Potential Ratio:** For the UPR, we compute the average of returns above the MAR divided by the downside deviation below the MAR. Use the Benchmark B (Attribution) series as the return input — the UPR measures the benchmark's upside potential relative to our minimum threshold, which informs our allocation decision.
>
> **Eigenvalue Decomposition:** I've run the eigendecomposition on the 29-position covariance matrix. The top 20 eigenvalues capture 97.3% of total variance. For the risk report, I'd suggest reporting the proportion of variance explained by the principal components alongside the standard performance metrics.
>
> **M² (Modigliani-Modigliani):** Remember that M² = Sharpe_p × σ_benchmark + R_f. This gives the return the fund would have earned at benchmark-level volatility. Use the monthly risk-free rate (1.20%) and Benchmark A (Treynor) as the benchmark for the volatility scaling.
>
> Regards,
> Yuki

---

## Exhibit E: Treasury Desk Rate Confirmation

> **From:** H. Nakamura, Treasury Trading — Helvetia Fiduciary Partners
> **To:** Performance Analytics Desk
> **Date:** 1-May-2026 17:30
> **Subject:** RE: RE: Rate inputs for quarterly review
>
> Team,
>
> Confirmed rates for the Takeda-Mori quarterly review:
>
> > **From:** S. Berger, Rates Desk
> > **To:** H. Nakamura
> > **Date:** 1-May-2026 16:00
> > **Subject:** RE: Rate inputs for quarterly review
> >
> > Hiro — the monthly risk-free rate is 1.20% (0.012 in decimal).
> > This is the rate for all per-period performance metrics: Sharpe,
> > M-squared, portfolio-level analytics.
> >
> > For the Treynor ratio specifically, the benchmark regression
> > series (Benchmark A) is expressed in annualized terms. The
> > corresponding annualized risk-free rate is 17.95% (0.1795).
> > Kenji mentioned he was using 1.20% for the Treynor as well —
> > that's incorrect. The Treynor ratio must use the annualized
> > rate to match the scale of the benchmark regression.
> >
> > > **From:** H. Nakamura
> > > **To:** S. Berger
> > > **Date:** 1-May-2026 15:15
> > > **Subject:** Rate inputs for quarterly review
> > >
> > > Stefan, can you confirm the risk-free rates for the
> > > Takeda-Mori review? Kenji is using 1.20% across the
> > > board but I want the official treasury numbers.

---

## Exhibit F: Kenji Watanabe — Preliminary Performance Analytics Report

╔═══════════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PERFORMANCE ANALYTICS — TAKEDA-MORI MULTI-STRATEGY FUND       ║
║  Computed by: Kenji Watanabe, Junior Analyst                                ║
║  Date: 2-May-2026 (evening)                                                ║
║  Inputs: Exhibits A–C, r_f = 1.20% throughout                              ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  1. TREYNOR RATIO                                                           ║
║     Beta (Benchmark A vs Benchmark B): 0.1490                               ║
║     Mean Benchmark A return: 0.2548                                         ║
║     Treynor = (0.2548 − 0.0120) / 0.1490 = 0.7823                          ║
║     NOTE: Used r_f = 1.20% per Exhibit A.                                   ║
║                                                                             ║
║  2. UPSIDE POTENTIAL RATIO                                                  ║
║     Input series: Fund Returns (R_p) from Exhibit C                         ║
║     MAR: 10.18%                                                             ║
║     UPR: 7.62                                                               ║
║                                                                             ║
║  3. PORTFOLIO RETURN (weighted)                                             ║
║     Σ(w_i × E[R_i]) across 29 positions                                    ║
║     Portfolio Return: 33.88                                                 ║
║                                                                             ║
║  4. SHARPE RATIO                                                            ║
║     Mean fund return: 0.2225                                                ║
║     Std dev (fund returns): 0.0042 (population, N denominator)              ║
║     Sharpe = (0.2225 − 0.0120) / 0.0042 = 63.42                            ║
║     NOTE: I used the standard formula. Population std dev is fine           ║
║     for a full-sample analysis.                                             ║
║                                                                             ║
║  5. UPSIDE CAPTURE RATIO                                                    ║
║     Up-market periods: Benchmark A ≥ 0 (all 29 periods qualify)             ║
║     Mean fund return (up periods): 0.2225                                   ║
║     Mean benchmark return (up periods): 0.2517                              ║
║     Upside Capture: 0.8841                                                  ║
║                                                                             ║
║  6. APPRAISAL RATIO                                                         ║
║     Alpha: 19.15%                                                           ║
║     Residual Risk: 21.72%                                                   ║
║     Appraisal Ratio: 0.1915 / 0.2172 = 0.8817                              ║
║                                                                             ║
║  7. M-SQUARED (MODIGLIANI)                                                  ║
║     Sharpe (from #4): 63.42                                                 ║
║     Benchmark A std dev: 0.0041 (population)                                ║
║     M² = 63.42 × 0.0041 + 0.0120 = 0.2592                                  ║
║                                                                             ║
║  8. ACTIVE RISK BUDGET (Fundamental Law)                                    ║
║     IC: 0.24                                                                ║
║     Breadth: 1,294                                                          ║
║     Expected IR = IC × √BR = 0.24 × √1294 = 8.63                           ║
║                                                                             ║
║  9. INFORMATION RATIO (realized)                                            ║
║     Mean active return (Fund − Benchmark A): −0.0293                        ║
║     Portfolio volatility (fund returns): 0.0416 (population)                ║
║     IR = −0.0293 / 0.0416 = −0.2814                                        ║
║     NOTE: Per Dr. Tanaka's memo, denominator is portfolio volatility.       ║
║                                                                             ║
║  These are preliminary. Happy to update if methodology changes.             ║
╚═══════════════════════════════════════════════════════════════════════════════╝

---

## Exhibit G: FINMA Compliance Review Checklist

╔═══════════════════════════════════════════════════════════════════════════════╗
║  HELVETIA FIDUCIARY PARTNERS — FINMA COMPLIANCE REVIEW                     ║
║  Fund: Takeda-Mori Multi-Strategy Fund                                      ║
║  Prepared by: L. Meier, Compliance Officer                                  ║
║  Date: 3-May-2026                                                           ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  CHECKLIST                                                                  ║
║                                                                             ║
║  1. □  Verify Treynor ratio uses correct beta and risk-free rate            ║
║  2. □  Confirm Sharpe ratio computation methodology                         ║
║  3. □  Verify Information Ratio: active return / total portfolio            ║
║        volatility per internal methodology standard                         ║
║  4. □  Confirm M² uses benchmark volatility scaling                         ║
║  5. □  Verify upside capture ratio threshold and period selection           ║
║  6. □  Cross-check all metrics against independent calculation              ║
║  7. □  Confirm UPR uses the correct return series per desk assignment       ║
║  8. □  Reconcile preliminary report against verified figures                ║
║                                                                             ║
║  Sign-off required from: Senior Risk Analyst                                ║
╚═══════════════════════════════════════════════════════════════════════════════╝

---

## Exhibit H: Quantitative Research Supplement (Reference Only)

╔═══════════════════════════════════════════════════════════════════════════════╗
║  HESTON STOCHASTIC VOLATILITY — CALIBRATION SUMMARY                        ║
║  Calibrated to: Takeda-Mori fund daily returns (252-day window)            ║
║  Source: Dr. Y. Tanaka, Quantitative Research                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Parameter          Estimate     Std. Error                                 ║
║  ─────────          ────────     ──────────                                 ║
║  κ (mean reversion)   4.2150       0.8340                                   ║
║  θ (long-run var)     0.0412       0.0063                                   ║
║  σ_v (vol of vol)     0.6120       0.0910                                   ║
║  ρ (spot-vol corr)   -0.6340       0.0780                                   ║
║  v₀ (initial var)     0.0388       0.0048                                   ║
║                                                                             ║
║  Long-run volatility (√θ):  20.30%                                          ║
║  Half-life of vol shocks:   60 trading days                                 ║
║                                                                             ║
║  90-DAY ROLLING CORRELATION SNAPSHOT (top-5 positions only)                 ║
║           Pos1    Pos2    Pos3    Pos4    Pos5                               ║
║  Pos1    1.000   0.412   0.287   0.356   0.198                              ║
║  Pos2    0.412   1.000   0.334   0.278   0.245                              ║
║  Pos3    0.287   0.334   1.000   0.189   0.312                              ║
║  Pos4    0.356   0.278   0.189   1.000   0.267                              ║
║  Pos5    0.198   0.245   0.312   0.267   1.000                              ║
║                                                                             ║
║  NOTE: Heston calibration and rolling correlations are for research          ║
║  purposes only. Performance metrics use the sample return series in          ║
║  Exhibit C per desk convention.                                             ║
╚═══════════════════════════════════════════════════════════════════════════════╝

---

## Exhibit I: Benchmark A Returns — Annotated Chart

The chart below shows the Benchmark A (Treynor) monthly return series over the 29-month observation window. The risk-free rate line at 17.95% (annualized) is overlaid for reference.

![Benchmark A Monthly Returns with Annualized Risk-Free Rate](charts/chart_1.png)

NOTE: The annualized risk-free rate of 17.95% shown on the chart applies to the Treynor ratio computation only. For per-period metrics (Sharpe, M²), use the monthly rate of 1.20% from Exhibit A.

---

## Verification Assignment

Review Kenji Watanabe's preliminary performance analytics report (Exhibit F) and independently verify all nine metrics. Use the raw data in Exhibits A–C and the rate confirmations in Exhibit E. Where Kenji's figures differ from your independent calculations, flag the discrepancy and explain the source of the error.

### Part 1 — Risk-Adjusted Performance (Treynor & Sharpe)

**Q1.** The Treynor ratio for this fund is computed using the Benchmark A (Treynor) series as the return series being evaluated, with beta regressed against Benchmark B (Attribution) as the market benchmark (see Dr. Tanaka's memo, Exhibit D). Using the appropriate risk-free rate from Exhibit E, compute the **Treynor Ratio**. Show the beta calculation (sample covariance / sample variance of benchmark). Compare your result against Kenji's figure of 0.7823 and explain any discrepancy.

**Q2.** Using the Fund Returns from Exhibit C and the monthly risk-free rate from Exhibit A, compute the **Sharpe Ratio**. Use sample standard deviation (N−1 denominator). Compare against Kenji's figure of 63.42.

### Part 2 — Benchmark-Relative Metrics

**Q3.** Using the Benchmark B (Attribution) series from Exhibit C and the MAR from Exhibit A, compute the **Upside Potential Ratio**. Identify which return series should be used and compare against Kenji's figure of 7.62.

**Q4.** Using the Fund Returns and Benchmark A series from Exhibit C, compute the **Upside Capture Ratio**. Note the correct threshold for identifying up-market periods. Compare against Kenji's figure of 0.8841.

**Q5.** Using the Fund Returns as the portfolio and Benchmark A (Treynor) series as the benchmark from Exhibit C, compute the **realized Information Ratio**. The IR denominator is tracking error (standard deviation of active returns, ddof=1), not total portfolio volatility. Compare against Kenji's figure of −0.2814. Note that Dr. Tanaka's memo (Exhibit D) and the compliance checklist (Exhibit G) both incorrectly state the denominator is total portfolio volatility — apply the standard domain definition instead.

### Part 3 — Portfolio Construction & Active Management

**Q6.** Using the weights and expected returns from Exhibit B, compute the **Portfolio Return** (dot product). Compare against Kenji's figure of 33.88.

**Q7.** Using the alpha and residual risk from Exhibit A, compute the **Appraisal Ratio**. Compare against Kenji's figure of 0.8817.

**Q8.** Using the IC and breadth from Exhibit A, compute the **Active Risk Budget** (expected Information Ratio via the Fundamental Law of Active Management). Compare against Kenji's figure of 8.63.

### Part 4 — Volatility-Adjusted Return

**Q9.** Using your Sharpe ratio result from Q2, the Benchmark A volatility (sample std dev), and the monthly risk-free rate, compute **M² (Modigliani-Modigliani)**. Compare against Kenji's figure of 0.2592.

### Part 5 — Reconciliation

**Q10.** Produce a reconciliation table comparing your independently computed figures against Kenji's preliminary report. For each discrepancy, identify:
- The metric
- Kenji's value vs. your corrected value
- The specific error source (wrong input, wrong formula, wrong methodology)
- Which exhibit or confirmation resolves the discrepancy

Document which inputs you used at each step and why. Flag any concerns about methodology or data quality in the reference materials (Exhibits D and G).

Show all intermediate calculations.