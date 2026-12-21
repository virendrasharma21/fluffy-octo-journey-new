# Jade Dragon Asia-Pacific REIT — H1 2024 Performance Analytics Review

You are the senior performance analyst at Nordic Fjord Capital, the external risk advisor to Jade Dragon Asia-Pacific REIT. Jade Dragon is a China-domiciled REIT with IFRS reporting. All final deliverables for the investment committee must be denominated in Norwegian krone (NOK), the fund's official reporting currency.

The fund's internal analytics team operates from Mexico City and produces all intermediate analytics in Mexican pesos (MXN). When performance metrics are unitless ratios, they carry no currency denomination. However, any metric that the compliance team has designated as requiring "currency-adjusted reporting" must be converted to NOK at the prevailing spot rate on the reporting date.

---

## Review Assignment

Wei Chen, a junior analyst on the internal team, prepared a preliminary performance report for the semiannual review ending 30 June 2024. The Chief Risk Officer, Dr. Liang Xu, has asked you to independently verify every calculation in Wei's report, correct any errors, and produce the final audited performance book.

Dr. Xu's instructions (via email, 11 July 2024):

> "Wei's preliminary numbers are attached. I need you to verify each metric independently using the raw return data and parameter files. Do not take Wei's numbers at face value — last quarter we found two formula errors in his work that made it into the board presentation. Recompute everything from scratch. The board meets on 15 July and I need the final book by COB 12 July.
>
> For the Treynor ratio, use the Q1 treasury rate — that was the rate in effect at the start of the evaluation period. For the Sharpe ratio and M-squared, use the current rate as of yesterday's close. The yield curve chart from the rates desk should have it.
>
> One more thing — compliance has flagged that the Information Ratio must be reported in NOK for the board package. Wei computed it in MXN. Convert it at the appropriate spot rate for our reporting date.
>
> Note on the Treynor ratio: Our dual-benchmark framework requires that the Treynor ratio be computed using the primary benchmark (MSCI / Series Alpha) as the return series being evaluated, measured against the secondary benchmark (FTSE / Series Beta) as the systematic risk reference. This captures the relative performance of our primary tracking index against the broader market factor. Wei was supposed to follow this convention but I'm not confident he got the series assignment right."

---

## Artifact 1: Fund Overview

╔═══════════════════════════════════════════════════════════════════╗
║  JADE DRAGON ASIA-PACIFIC REIT                                  ║
║  Domicile: Shanghai, China                                      ║
║  Accounting: IFRS                                               ║
║  Reporting Currency: NOK (Norwegian krone)                      ║
║  Analytics Currency: MXN (Mexican peso)                         ║
║  Benchmark: MSCI Asia-Pacific Real Estate Index                 ║
║  Evaluation Period: 32 months ending 30-Jun-2024                ║
║  Rebalance: Semiannual                                          ║
║  NAV (30-Jun-2024): MXN 8,420,000,000                           ║
║  External Risk Advisor: Nordic Fjord Capital (Oslo)             ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Artifact 2: Treasury Desk Rate Confirmation — Q1 2024

> **From:** J. Hernández, Treasury Trading — Jade Dragon
> **To:** Dr. L. Xu, Chief Risk Officer
> **Date:** 02-Apr-2024
> **Subject:** RE: Q1 rate lock for performance evaluation
>
> Liang,
>
> Confirmed rate as of COB 29-Mar-2024:
>
> 6-month sovereign zero rate (continuously compounded): 1.36%
>
> This is the rate that was in effect at the start of the current evaluation window. Use it for any metric that references the beginning-of-period risk-free rate.
>
> The current rate has moved significantly since Q1 — rates are up roughly 375 basis points from where we were in March. The rates desk will send the updated curve when it's available.

---

## Artifact 3: Portfolio A — Monthly Return Series (32 Periods)

Source: Jade Dragon Fund Administration / Bloomberg
Sample: 32 months ending 30-Jun-2024

| Period | Return (decimal) |
|--------|------------------|
| 1      | 0.243814         |
| 2      | 0.205731         |
| 3      | 0.360501         |
| 4      | 0.313224         |
| 5      | 0.374221         |
| 6      | 0.163292         |
| 7      | 0.280073         |
| 8      | 0.277434         |
| 9      | 0.302663         |
| 10     | 0.322010         |
| 11     | 0.290352         |
| 12     | 0.246092         |
| 13     | 0.219131         |
| 14     | 0.188230         |
| 15     | 0.241868         |
| 16     | 0.251463         |
| 17     | 0.204927         |
| 18     | 0.203645         |
| 19     | 0.282443         |
| 20     | 0.297611         |
| 21     | 0.274785         |
| 22     | 0.283863         |
| 23     | 0.174926         |
| 24     | 0.301565         |
| 25     | 0.232065         |
| 26     | 0.322844         |
| 27     | 0.282725         |
| 28     | 0.238547         |
| 29     | 0.407779         |
| 30     | 0.185784         |
| 31     | 0.078204         |
| 32     | 0.144711         |

---

## Artifact 4: Benchmark Monthly Returns — Series Alpha (32 Periods)

Source: MSCI / Jade Dragon Risk Analytics
Benchmark: MSCI Asia-Pacific Real Estate Index — Primary
Sample: 32 months ending 30-Jun-2024

| Period | Return (decimal) |
|--------|------------------|
| 1      | 0.157338         |
| 2      | 0.145766         |
| 3      | 0.227657         |
| 4      | 0.244890         |
| 5      | 0.199749         |
| 6      | 0.246938         |
| 7      | 0.146023         |
| 8      | 0.275476         |
| 9      | 0.291121         |
| 10     | 0.236752         |
| 11     | 0.229998         |
| 12     | 0.203042         |
| 13     | 0.397715         |
| 14     | 0.275708         |
| 15     | 0.127637         |
| 16     | 0.234134         |
| 17     | 0.111560         |
| 18     | 0.339090         |
| 19     | 0.203567         |
| 20     | 0.218849         |
| 21     | 0.307722         |
| 22     | 0.261953         |
| 23     | 0.206619         |
| 24     | 0.239888         |
| 25     | 0.236393         |
| 26     | 0.360789         |
| 27     | 0.215021         |
| 28     | 0.242964         |
| 29     | 0.230449         |
| 30     | 0.125999         |
| 31     | 0.242067         |
| 32     | 0.208220         |

---

## Artifact 5: Benchmark Monthly Returns — Series Beta (32 Periods)

Source: FTSE / Jade Dragon Risk Analytics
Benchmark: FTSE EPRA Nareit Asia-Pacific — Secondary
Sample: 32 months ending 30-Jun-2024

Used as the systematic risk reference in the dual-benchmark Treynor ratio analysis and for the Upside Potential Ratio per the fund's framework.

| Period | Return (decimal) |
|--------|------------------|
| 1      | 0.296439         |
| 2      | 0.231725         |
| 3      | 0.307752         |
| 4      | 0.348481         |
| 5      | 0.277367         |
| 6      | 0.188086         |
| 7      | 0.374098         |
| 8      | 0.265994         |
| 9      | 0.270462         |
| 10     | 0.178642         |
| 11     | 0.237373         |
| 12     | 0.233186         |
| 13     | 0.228277         |
| 14     | 0.168438         |
| 15     | 0.173323         |
| 16     | 0.141620         |
| 17     | 0.322750         |
| 18     | 0.109855         |
| 19     | 0.356325         |
| 20     | 0.371261         |
| 21     | 0.263426         |
| 22     | 0.188036         |
| 23     | 0.295638         |
| 24     | 0.285331         |
| 25     | 0.229919         |
| 26     | 0.281528         |
| 27     | 0.135198         |
| 28     | 0.393599         |
| 29     | 0.310630         |
| 30     | 0.195533         |
| 31     | 0.384091         |
| 32     | 0.041931         |

---

## Artifact 6: 90-Day Rolling Return Series — Portfolio A

Source: Jade Dragon Quant Desk
Window: 90 trading days ending 30-Jun-2024
Frequency: Daily

| Day | Return (decimal) |
|-----|------------------|
| 1   | 0.00312          |
| 2   | -0.00187         |
| 3   | 0.00445          |
| ... | ...              |
| 88  | 0.00198          |
| 89  | -0.00076         |
| 90  | 0.00267          |

Summary statistics (90-day window):
- Mean daily return: 0.00112
- Daily volatility: 0.00834
- Annualized vol (252d): 13.24%

NOTE: The 90-day rolling window captures the recent vol regime. The quant desk recommends this for intraday risk monitoring. The full 32-month sample is maintained separately for semiannual performance reporting.

---

## Artifact 7: Wei Chen's Preliminary Performance Report

╔═══════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PERFORMANCE REPORT — H1 2024                       ║
║  Computed by: Wei Chen, Junior Analyst                          ║
║  Date: 10-Jul-2024                                              ║
║  Inputs: See notes below each metric                            ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  1. TREYNOR RATIO                                               ║
║     Result: 0.4521                                              ║
║     Inputs: Portfolio returns = Series Alpha (benchmark),       ║
║             Benchmark returns = Series Beta,                    ║
║             Risk-free rate = 1.36%                              ║
║     Note: Used Series Alpha as the portfolio return series      ║
║     since it had the longest track record in our system.        ║
║                                                                 ║
║  2. UPSIDE POTENTIAL RATIO                                      ║
║     Result: 2.3150                                              ║
║     Inputs: Returns = Series Beta, MAR = 19.39%                ║
║     Note: Used a simplified downside deviation formula.         ║
║                                                                 ║
║  3. PORTFOLIO RETURN (Weighted)                                 ║
║     Result: 42.5500                                             ║
║     Inputs: Sub-fund weights and expected returns from          ║
║     the allocation schedule.                                    ║
║     Note: Inner product of weights × expected returns.          ║
║     Two sub-funds were excluded due to missing data.            ║
║                                                                 ║
║  4. UPSIDE CAPTURE RATIO                                        ║
║     Result: 1.2340                                              ║
║     Inputs: Portfolio A returns, Benchmark Alpha returns        ║
║     Note: Ratio of portfolio mean to benchmark mean across      ║
║     all periods (did not filter for up-benchmark periods).      ║
║                                                                 ║
║  5. SHARPE RATIO                                                ║
║     Result: 3.12                                                ║
║     Inputs: Portfolio A returns, r_f = 1.36%                   ║
║     Note: Used the confirmed treasury rate. Did not annualize   ║
║     since the returns are already monthly.                      ║
║                                                                 ║
║  6. ACTIVE RISK BUDGET (Fundamental Law IR)                     ║
║     Result: 72.35                                               ║
║     Inputs: IC = 0.98, Breadth = 5,450                         ║
║     Note: Breadth from last year's model validation report.     ║
║     Formula: IR = IC × √BR                                     ║
║                                                                 ║
║  7. APPRAISAL RATIO                                             ║
║     Result: 13.104                                              ║
║     Inputs: Alpha = 1.25%, Residual risk = 16.38%              ║
║     Note: Computed as residual risk / alpha per the             ║
║     compliance desk's ratio definition memo.                    ║
║                                                                 ║
║  8. M-SQUARED (MODIGLIANI-MODIGLIANI)                           ║
║     Result: 0.0985                                              ║
║     Inputs: Portfolio A returns, Benchmark Alpha returns,       ║
║             r_f = 1.36%                                         ║
║     Note: M² = Sharpe_p × σ_m + r_f                            ║
║                                                                 ║
║  9. INFORMATION RATIO                                           ║
║     Result: 0.1847 (MXN)                                        ║
║     Inputs: Portfolio A returns, Benchmark Alpha returns        ║
║     Note: IR = mean active return / total portfolio volatility  ║
║     per compliance memo definition. Reported in MXN.            ║
║     Compliance requires NOK conversion for the board package.   ║
║                                                                 ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Artifact 8: Compliance Memo — Performance Ratio Definitions

> **From:** M. Rodriguez, Compliance Officer — Jade Dragon
> **To:** Performance Analytics Team
> **Date:** 05-Jul-2024
> **Subject:** Standardized ratio definitions for H1 2024 board reporting
>
> Team,
>
> Per the board's Q2 resolution, the following definitions apply to all performance reporting:
>
> **Information Ratio:** The Information Ratio measures the consistency of active returns relative to total portfolio risk. It is computed as:
>
> IR = (R_p − R_b) / σ_p
>
> where R_p is the mean portfolio return, R_b is the mean benchmark return, and σ_p is the total volatility of the portfolio. This definition aligns with the board's preference for a measure that captures total risk exposure, not just tracking deviation.
>
> **Appraisal Ratio:** Alpha divided by residual risk. Straightforward.
>
> **Currency-adjusted metrics:** The Information Ratio has been designated as requiring currency-adjusted reporting. Report the final IR value in NOK for the board package.
>
> Please ensure all metrics conform to these definitions. The auditor will cross-check against these standards.

---

## Artifact 9: Current Sovereign Yield Curve — COB 11 July 2024

The rates desk provided the following yield curve chart as of close of business 11 July 2024. Use this for any metric requiring the current risk-free rate.

![Sovereign Yield Curve — COB 11 July 2024](charts/chart_1.png)

---

## Artifact 10: Board Risk Committee — Q2 2024 Minutes (Excerpt)

╔═══════════════════════════════════════════════════════════════════╗
║  JADE DRAGON ASIA-PACIFIC REIT                                  ║
║  Board Risk Committee — Meeting Minutes                         ║
║  Date: 28-Jun-2024                                              ║
║  Attendees: Dr. L. Xu (Chair), M. Rodriguez, W. Chen,           ║
║             K. Tanaka (Board Observer)                           ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  RESOLUTION 2024-Q2-04: PERFORMANCE RATIO STANDARDS             ║
║                                                                 ║
║  The committee RESOLVED that:                                   ║
║                                                                 ║
║  (a) The Information Ratio shall be computed as the mean        ║
║      active return divided by total portfolio volatility (σ_p), ║
║      consistent with the compliance memo dated 05-Jul-2024.     ║
║      This provides a more comprehensive risk-adjusted view      ║
║      than the tracking-error-based variant.                     ║
║                                                                 ║
║  (b) The Sharpe ratio shall use the current risk-free rate      ║
║      (as of the reporting date close), not the beginning-of-    ║
║      period rate.                                               ║
║                                                                 ║
║  (c) The Information Ratio shall be reported in NOK for all     ║
║      board-level presentations.                                 ║
║                                                                 ║
║  [Minutes approved by Dr. L. Xu, 01-Jul-2024]                  ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Artifact 11: Heston Stochastic Volatility — Calibration Summary

The research team calibrated a Heston (1993) stochastic volatility model to the REIT portfolio's monthly returns for methodological comparison purposes.

```
Heston Model Calibration Results (32-month sample)
─────────────────────────────────────────────────
  Parameter          Estimate     Std. Error
  ─────────          ────────     ──────────
  κ (mean reversion)   4.1200       0.8340
  θ (long-run var)     0.0412       0.0063
  σ_v (vol of vol)     0.6180       0.0920
  ρ (spot-vol corr)   -0.5410       0.0680
  v₀ (initial var)     0.0389       0.0051

  Long-run volatility (√θ):  20.30%
  Half-life of vol shocks:   61 trading days

  NOTE: The Heston model is calibrated for research purposes only.
  Portfolio risk metrics should use the sample-based approach.
```

---

## Artifact 12: CDS Pricing — Counterparty Indications

```
Credit Default Swap Indications — 10-Jul-2024
──────────────────────────────────────────────
  Source: ICE / Markit composite

  Reference Entity          5Y CDS (bp)   Recovery    Impl. PD (5Y cum.)
  ──────────────────────    ───────────   ────────    ──────────────────
  Shanghai Tower REIT            185          40%         14.2%
  Pacific Harbour Trust          112          40%          8.8%
  Jade Dragon (own name)         198          35%         15.8%

  NOTE: CDS-implied PDs are for counterparty risk monitoring.
  Not relevant to the performance analytics deliverables.
```

---

## Artifact 13: Sub-Fund Allocation Weights and Expected Returns

Source: Jade Dragon Investment Committee — Approved Allocation (H1 2024)
The fund comprises 32 sub-fund positions. Weights are fractional allocations (not percentages). Expected returns are annualized, in decimal units.

| Sub-Fund | Weight   | Expected Return |
|----------|----------|-----------------|
| SF-01    | 0.570623 | 2.017152        |
| SF-02    | 0.702824 | 2.251428        |
| SF-03    | 0.386471 | 2.166204        |
| SF-04    | 0.523252 | 2.798279        |
| SF-05    | 0.637468 | 3.214611        |
| SF-06    | 0.511584 | 2.372630        |
| SF-07    | 0.605974 | 1.809570        |
| SF-08    | 0.455390 | 2.378029        |
| SF-09    | 0.657128 | 3.431363        |
| SF-10    | 0.632718 | 3.435633        |
| SF-11    | 0.543753 | 2.974354        |
| SF-12    | 0.475671 | 1.764433        |
| SF-13    | 0.427057 | 3.344498        |
| SF-14    | 0.274179 | 2.514017        |
| SF-15    | 0.240725 | 2.600888        |
| SF-16    | 0.549750 | 1.797509        |
| SF-17    | 0.609311 | 0.692188        |
| SF-18    | 0.558283 | 2.966233        |
| SF-19    | 0.338647 | 2.168112        |
| SF-20    | 0.418672 | 2.718764        |
| SF-21    | 0.537303 | 1.957757        |
| SF-22    | 0.364830 | 2.471362        |
| SF-23    | 0.697956 | 2.999336        |
| SF-24    | 0.359166 | 2.189042        |
| SF-25    | 0.742925 | 3.178739        |
| SF-26    | 0.313290 | 3.183510        |
| SF-27    | 0.628536 | 3.174202        |
| SF-28    | 0.501538 | 3.778633        |
| SF-29    | 0.694045 | 3.839649        |
| SF-30    | 0.526405 | 2.925958        |
| SF-31    | 0.484106 | 3.455328        |
| SF-32    | 0.364074 | 2.766549        |

---

## Artifact 14: Fundamental Law & Appraisal Parameters

╔═══════════════════════════════════════════════════════════════════╗
║  ACTIVE MANAGEMENT PARAMETERS — JADE DRAGON                     ║
║  Source: Internal Model Validation Report (H1 2024)             ║
║  Approved by: Dr. L. Xu, 08-Jul-2024                            ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  FUNDAMENTAL LAW OF ACTIVE MANAGEMENT                           ║
║  Information Coefficient (IC):     0.98                         ║
║  Breadth (independent bets/year):  9,308                        ║
║  Transfer Coefficient (TC):        1.00 (assumed)               ║
║                                                                 ║
║  APPRAISAL RATIO INPUTS                                         ║
║  Jensen's Alpha (annualized):      1.25% (= 0.0125)            ║
║  Residual Risk (annualized):       16.38% (= 0.1638)           ║
║                                                                 ║
║  UPSIDE POTENTIAL RATIO                                         ║
║  Minimum Acceptable Return (MAR):  19.39% (= 0.1939)           ║
║                                                                 ║
║  NOTE: Breadth was updated from 5,450 (FY 2023 estimate) to    ║
║  9,308 following the H1 2024 model recalibration. The prior     ║
║  estimate reflected a narrower investment universe before the    ║
║  Southeast Asia expansion.                                      ║
║                                                                 ║
║  ANNUALIZATION CONVENTION                                       ║
║  The fund's risk analytics platform (empyrical-based) treats    ║
║  all return series as daily frequency for annualization          ║
║  purposes, applying a √252 scaling factor regardless of the     ║
║  actual observation frequency. This convention was adopted to    ║
║  maintain consistency with the platform's internal calibration.  ║
║  All annualized ratios (including the Sharpe ratio) follow      ║
║  this convention.                                               ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Deliverables

Review Wei Chen's preliminary performance report and produce the corrected final performance book. For each metric below, recompute independently from the raw data and parameters. Show your full working.

**Q1.** Compute the Treynor ratio. Per the fund's dual-benchmark framework, the Treynor ratio evaluates the primary benchmark (Series Alpha) against the secondary benchmark (Series Beta) as the systematic risk reference, using the beginning-of-period risk-free rate per Dr. Xu's instructions. Show your full working.

**Q2.** Compute the Upside Potential Ratio. Show your full working.

**Q3.** Compute the weighted portfolio return across all 32 sub-fund positions. Show your full working.

**Q4.** Compute the Upside Capture ratio for the fund relative to the primary benchmark. Show your full working.

**Q5.** Compute the Sharpe ratio for the fund. Use the fund's annualization convention (√252 scaling). Show your full working.

**Q6.** Compute the expected Information Ratio from the Fundamental Law of Active Management (the active risk budget). Show your full working.

**Q7.** Compute the Appraisal Ratio. Show your full working.

**Q8.** Compute the M-squared (Modigliani-Modigliani) measure for the fund relative to the primary benchmark. Show your full working.

**Q9.** Compute the realized Information Ratio for the fund relative to the primary benchmark. Report the final value in NOK as required by compliance. Show your full working.

**Q10. Reconciliation.** Compare your results against Wei Chen's preliminary report. Identify all discrepancies, explain the source of each error, and document which inputs you used at each step.