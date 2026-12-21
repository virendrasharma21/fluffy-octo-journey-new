# Meridian Capital Securities Pte. Ltd. — Quarterly Performance Analytics Assessment

## Instructions

Meridian Capital Securities Pte. Ltd. is a Singapore-based broker-dealer. The Risk & Performance Analytics desk requires a comprehensive performance review of two proprietary trading strategies (Fund Alpha and Fund Beta) for the rolling 12-month period ending 31 December 2023. All final results must be reported in Canadian dollars (CAD), as Meridian's parent holding company — Northbridge Financial Corp. (Toronto) — requires consolidated reporting in CAD.

Answer all questions using the data provided in the appendices. Show your full working for each question. Where prior analyst work is available, verify independently and flag any discrepancies.

**Important technical note:** Meridian's analytics platform uses the `empyrical` Python library for Sharpe ratio computation. When the return series lacks a datetime index, the library defaults to a daily-frequency assumption and annualizes by multiplying the per-period Sharpe ratio by √252. All Sharpe-based metrics (including M²) should be computed consistently with this convention — i.e., compute the per-period Sharpe ratio from the raw return observations and the per-period risk-free rate, then annualize using √252 for the Sharpe ratio output. The M² computation uses the per-period (non-annualized) Sharpe ratio.

---

## Appendix A: Monthly Return Series (38 Months Ending 31-Dec-2023)

Source: Meridian Portfolio Analytics / Bloomberg
All returns are monthly, expressed in basis points (bps). 100 bps = 1.00%.

| Month | Fund Alpha (bps) | Fund Beta (bps) | Benchmark (bps) |
|-------|-----------------|-----------------|------------------|
| 1 | 3573.15 | 2183.81 | 2158.30 |
| 2 | 3308.69 | 1357.78 | 771.02 |
| 3 | 2385.69 | 3062.04 | 696.17 |
| 4 | 770.56 | 1470.56 | 2512.44 |
| 5 | 2130.27 | 2115.89 | 2680.79 |
| 6 | 2287.80 | 2536.39 | 3079.72 |
| 7 | 1395.02 | 2859.99 | 2572.38 |
| 8 | 1932.09 | 3194.82 | 2959.77 |
| 9 | 3307.08 | 1493.97 | 2172.18 |
| 10 | 2287.68 | 2665.74 | 1769.32 |
| 11 | 1655.76 | 761.10 | 2241.71 |
| 12 | 2440.99 | 2392.71 | 2986.37 |
| 13 | 2976.42 | 2843.06 | 4130.77 |
| 14 | 2843.51 | 2406.33 | 3150.20 |
| 15 | 1463.48 | 2205.87 | 3874.84 |
| 16 | 2960.65 | 1694.79 | 1677.91 |
| 17 | 2203.56 | 1991.83 | 864.02 |
| 18 | 1874.22 | 3186.59 | 2378.06 |
| 19 | 2581.20 | 2879.48 | 1536.47 |
| 20 | 2657.15 | 1410.93 | 1607.60 |
| 21 | 2521.77 | 2324.06 | 2001.31 |
| 22 | 1787.28 | 1742.15 | 2752.58 |
| 23 | 3567.18 | 2689.49 | 3170.15 |
| 24 | 2206.61 | 1436.90 | 2653.66 |
| 25 | 2440.67 | 2707.73 | 2529.02 |
| 26 | 2701.75 | 1994.28 | 2031.06 |
| 27 | 3633.55 | 1772.16 | 3343.35 |
| 28 | 3603.29 | 1544.99 | 2575.04 |
| 29 | 2416.02 | 3248.84 | 3909.83 |
| 30 | 2425.91 | 3293.18 | 1118.27 |
| 31 | 2654.68 | 1756.64 | 3459.53 |
| 32 | 2925.86 | 2018.19 | 3286.55 |
| 33 | 556.15 | 2331.42 | 1669.68 |
| 34 | 2510.44 | 3727.29 | 2290.92 |
| 35 | 2126.83 | 2202.80 | 3148.09 |
| 36 | 3086.78 | 2690.32 | 3137.79 |
| 37 | 2365.66 | 3596.34 | 2519.04 |
| 38 | 2032.15 | 3735.65 | 1800.26 |

---

## Appendix B: Sector Allocation — Weighted Expected Return Model

Source: Meridian Quantitative Research
As of: 29-Dec-2023

The following table shows the current portfolio weights and forward-looking expected returns (annualized, in percentage points) for each of the 38 sector/factor exposures in the multi-factor model.

| Position | Weight | Expected Return (%) |
|----------|--------|--------------------|
| 1 | 0.463028 | 2.131268 |
| 2 | 0.465346 | 2.213033 |
| 3 | 0.673338 | 2.377674 |
| 4 | 0.652237 | 2.606719 |
| 5 | 0.452906 | 2.709194 |
| 6 | 0.365404 | 2.962533 |
| 7 | 0.435855 | 1.914045 |
| 8 | 0.269427 | 2.264153 |
| 9 | 0.606691 | 0.841610 |
| 10 | 0.549993 | 1.793941 |
| 11 | 0.419527 | 1.900954 |
| 12 | 0.584337 | 2.763873 |
| 13 | 0.639166 | 2.989027 |
| 14 | 0.628453 | 2.090360 |
| 15 | 0.789311 | 2.052336 |
| 16 | 0.360321 | 2.359851 |
| 17 | 0.688524 | 1.907962 |
| 18 | 0.392153 | 2.736474 |
| 19 | 0.679885 | 3.288899 |
| 20 | 0.737843 | 3.694496 |
| 21 | 0.473789 | 2.869364 |
| 22 | 0.665242 | 2.527707 |
| 23 | 0.571092 | 2.253616 |
| 24 | 0.581626 | 3.980313 |
| 25 | 0.481425 | 2.055506 |
| 26 | 0.329000 | 3.330669 |
| 27 | 0.386301 | 2.283342 |
| 28 | 0.442411 | 3.436153 |
| 29 | 0.250747 | 2.204008 |
| 30 | 0.352450 | 1.898326 |
| 31 | 0.497513 | 2.590787 |
| 32 | 0.724845 | 2.040043 |
| 33 | 0.688807 | 3.474268 |
| 34 | 0.435865 | 2.450186 |
| 35 | 0.269811 | 2.792496 |
| 36 | 0.561189 | 2.911819 |
| 37 | 0.568441 | 1.507693 |
| 38 | 0.531135 | 2.183553 |

---

## Appendix C: Market Parameters and Risk Analytics

Source: Meridian Risk / Treasury Desk
As of: COB 29-Dec-2023

╔═══════════════════════════════════════════════════════════════╗
║ MERIDIAN CAPITAL SECURITIES — MARKET PARAMETERS              ║
║ Confirmed by: K. Lim, Treasury Trading                       ║
║ Date: 02-Jan-2024                                            ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║ RISK-FREE RATE (Fund Alpha analytics)                        ║
║ 6-month SGS zero rate (continuously compounded):  1448 bps   ║
║ Confirmed by treasury desk as of COB 29-Dec-2023.            ║
║                                                               ║
║ RISK-FREE RATE (Fund Beta analytics)                         ║
║ 12-month SGS zero rate: refer to the yield curve             ║
║ snapshot provided separately. The 12-month maturity          ║
║ point is the applicable rate for Fund Beta's horizon.        ║
║                                                               ║
║ MINIMUM ACCEPTABLE RETURN (MAR)                              ║
║ Board-approved MAR for downside analytics:        398 bps    ║
║                                                               ║
║ FACTOR MODEL — REGRESSION OUTPUTS (Fund Alpha vs Benchmark)  ║
║ Jensen's alpha (annualized):                      4829 bps   ║
║ Residual risk (annualized std of residuals):      5701 bps   ║
║                                                               ║
║ AGGREGATE RETURN SUMMARY (rolling 12m, SGD)                  ║
║ Fund Alpha composite return:                      4829 bps   ║
║ Benchmark composite return:                       3596 bps   ║
║                                                               ║
║ NOTE: All rates and returns are expressed in basis points.    ║
║ Convert to decimal by dividing by 10,000 before computation. ║
╚═══════════════════════════════════════════════════════════════╝

---

## Appendix D: Singapore Government Securities Yield Curve

As of: 29-Dec-2023
Source: Monetary Authority of Singapore

![SGS Yield Curve — 29-Dec-2023](charts/chart_1.png)

*Singapore Government Securities Yield Curve as of 29-Dec-2023. Maturities range from 1 month to 30 years.*

---

## Appendix E: Quantitative Model Validation — Active Management Parameters

╔═══════════════════════════════════════════════════════════════╗
║ MERIDIAN CAPITAL — MODEL GOVERNANCE COMMITTEE                ║
║ Validation Report: Active Management Factor Model v4.2       ║
║ Validated by: Dr. S. Rajaratnam, Head of Model Risk          ║
║ Date: 15-Dec-2023                                            ║
║ Status: APPROVED for production use                          ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║ INFORMATION COEFFICIENT (IC)                                 ║
║ Calibrated IC (cross-validated, 36-month sample):    0.75    ║
║ Prior estimate (June 2023 preliminary):              0.18    ║
║ The June 2023 estimate was based on a 12-month window        ║
║ and has been superseded by the full-sample calibration.       ║
║                                                               ║
║ BREADTH (independent bets per annum)                         ║
║ Validated breadth (adjusted for correlation):        6,757   ║
║ Prior estimate (June 2023 preliminary):              6,561   ║
║ The prior estimate did not account for the Q3 2023           ║
║ expansion of the factor universe.                            ║
║                                                               ║
║ TRANSFER COEFFICIENT                                         ║
║ Assumed TC = 1.0 (unconstrained implementation)              ║
║                                                               ║
║ Sign-off: Dr. S. Rajaratnam, 15-Dec-2023                     ║
╚═══════════════════════════════════════════════════════════════╝

---

## Appendix F: Internal Research Memo — Preliminary Active Management Estimates

> **From:** A. Ng, Quantitative Research
> **To:** Performance Analytics Desk
> **Date:** 22-Jun-2023
> **Subject:** Preliminary IC and breadth estimates for Fundamental Law analysis
>
> Team,
>
> Based on the 12-month rolling window ending May 2023, my preliminary estimates are:
>
> - Information Coefficient (IC): 0.18
> - Breadth (independent bets): 6,561
>
> These are rough numbers from the initial factor screen. I expect them to shift once we complete the full-sample calibration and the Q3 factor universe expansion.
>
> I've used these in my preliminary Fundamental Law IR estimate: IR = 0.18 × √6,561 = 14.58. This seems reasonable for our strategy profile.
>
> Will update once the model governance review is complete.
>
> — A. Ng

---

## Appendix G: Preliminary Performance Analytics — Pre-Computed by J. Tan

╔═══════════════════════════════════════════════════════════════╗
║ PRELIMINARY RISK METRICS — PRE-COMPUTED                      ║
║ Computed by: J. Tan, Junior Analyst                          ║
║ Date: 03-Jan-2024                                            ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║ FUND ALPHA                                                   ║
║ Treynor Ratio:                    2.1547                     ║
║ Appraisal Ratio:                  0.9120                     ║
║                                                               ║
║ FUND BETA                                                    ║
║ Sharpe Ratio (annualized):        10.42                      ║
║ M-squared:                        0.2280                     ║
║ Information Ratio:                −0.0512                    ║
║                                                               ║
║ ACTIVE MANAGEMENT                                            ║
║ Fundamental Law IR:               14.58                      ║
║ (IC = 0.18, Breadth = 6,561)                                 ║
║                                                               ║
║ METHODOLOGY NOTE:                                            ║
║ For the Sharpe ratio, I used the geometric mean of Fund      ║
║ Beta returns minus the risk-free rate, divided by the        ║
║ standard deviation. This follows the methodology in our      ║
║ internal reference library (see Appendix H). The risk-free   ║
║ rate for Fund Alpha analytics was 1620 bps (from Q2 2023     ║
║ desk screen — I couldn't locate the updated treasury         ║
║ confirmation when I ran these numbers).                       ║
║                                                               ║
║ For the appraisal ratio, I used preliminary regression       ║
║ outputs from an earlier model run (alpha = 5200 bps,         ║
║ residual risk = 5701 bps).                                   ║
║                                                               ║
║ For the information ratio, I used a benchmark series from    ║
║ an earlier data pull that had a one-month lag offset.         ║
║                                                               ║
║ NOTE: These are preliminary. Happy to update if inputs       ║
║ change.                                                       ║
╚═══════════════════════════════════════════════════════════════╝

---

## Appendix H: Reference — Performance Ratio Definitions

> **Meridian Capital — Internal Reference Library**
> Topic: Risk-Adjusted Performance Measures
> Last updated: 14-Mar-2023
>
> **Sharpe Ratio (Geometric)**
>
> "The Sharpe ratio measures the reward-to-variability of a portfolio. For multi-period evaluation, the geometric mean return is preferred over the arithmetic mean because it captures the compounding effect and penalizes volatility through variance drag:
>
> SR = (geometric mean return − risk-free rate) / σ_p
>
> where σ_p is the sample standard deviation of portfolio returns. The geometric mean provides a more conservative and accurate measure of the portfolio's true growth rate over the evaluation horizon."
>
> **Upside Potential Ratio**
>
> "The upside potential ratio measures the ratio of upside potential (average excess return above the MAR for periods exceeding the MAR) to downside risk (downside deviation below the MAR). When no returns fall below the MAR, the downside deviation is zero and the ratio is undefined."

---

## Appendix I: Upside Potential Ratio — Additional Guidance

For the upside potential ratio analysis, use the benchmark return series and the board-approved minimum acceptable return (MAR) from the market parameters exhibit.

---

## Questions

**Q1.** Compute the Treynor ratio for Fund Alpha. Use the Fund Alpha and Benchmark return series. Show your full working.

**Q2.** Compute the upside potential ratio for the Benchmark return series using the board-approved MAR. Show your full working.

**Q3.** Compute the weighted portfolio expected return using the sector allocation model. Show your full working.

**Q4.** Compute the upside capture ratio for Fund Beta relative to the Benchmark. Use the Fund Beta and Fund Alpha return series as the portfolio and benchmark inputs respectively. Show your full working.

**Q5.** Compute the annualized Sharpe ratio for Fund Beta. Show your full working.

**Q6.** Compute the appraisal ratio for Fund Alpha. Show your full working.

**Q7.** Compute the M-squared (Modigliani-Modigliani) measure for Fund Beta relative to the Benchmark. Show your full working.

**Q8.** Compute the expected Information Ratio from the Fundamental Law of Active Management. Show your full working.

**Q9.** Compute the realized Information Ratio for Fund Beta relative to the Benchmark. Show your full working.

**Q10.** Using the composite portfolio return and benchmark composite return from the aggregate return summary, compute the active return of the portfolio relative to the benchmark. Report the final active return in CAD. Show your full working.

**Q11.** Compare your results against J. Tan's preliminary analytics. Identify all discrepancies and explain the source of each difference. State which inputs you used at each step and why.
