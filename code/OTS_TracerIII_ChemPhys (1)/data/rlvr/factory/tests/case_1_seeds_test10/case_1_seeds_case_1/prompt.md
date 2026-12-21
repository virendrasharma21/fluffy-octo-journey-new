# Sakura Life Insurance — General Account Performance Review

I'm a portfolio analyst at Sakura Life Insurance Co., Ltd. in Tokyo. We manage a general account equity portfolio benchmarked against two indices — an internal composite benchmark (Series A) for day-to-day performance attribution, and the TOPIX Insurance Sector Composite (Series C) which is our regulatory benchmark for systematic risk reporting to the FSA.

Our CIO wants a comprehensive performance review covering nine metrics for the board presentation next week. I have 39 months of data (April 2023 through June 2026). My colleague Aiko Nakamura ran some preliminary numbers last night (Exhibit D), but I want independent verification of everything before it goes to the board.

I also got an email from our senior portfolio manager, Kenji Watanabe, this morning:

> **From:** K. Watanabe, Senior Portfolio Manager
> **To:** Performance Analytics Desk
> **Date:** 03-May-2026 09:15
> **Subject:** RE: Board performance metrics — methodology reminder
>
> Team,
>
> Quick reminder on the Sharpe ratio methodology. Per our internal standards, the Sharpe ratio should be computed as:
>
> Sharpe = (mean portfolio return − risk-free rate) / downside deviation
>
> This gives us a more conservative, risk-aware measure that the board prefers. The downside deviation uses MAR = 0% as the threshold. I confirmed this with compliance last quarter.
>
> Also — for the Treynor ratio and the Upside Potential Ratio, make sure you use the **regulatory benchmark (Series C)** since those metrics feed into our FSA systematic risk filing. For everything else (Sharpe, M², Upside Capture, Information Ratio), use the **internal benchmark (Series A)**.
>
> Kenji

Here's what I need computed. I'll provide all the data below.

---

## Exhibit A: Portfolio & Internal Benchmark Monthly Returns (Series A) and Market Parameters

Source: Sakura Life Portfolio Analytics / Bloomberg
Sample: 39 monthly observations (Apr-2023 through Jun-2026)
All returns expressed as percentages (e.g., 20.28% means 0.202838 in decimal).

| Month | Benchmark Series A Return (%) |
|-------|------------------------------|
| 1 | 20.2838 |
| 2 | 21.5819 |
| 3 | 12.6663 |
| 4 | 19.5697 |
| 5 | 18.6636 |
| 6 | 16.5641 |
| 7 | 25.4737 |
| 8 | 20.0364 |
| 9 | 27.2159 |
| 10 | 29.7165 |
| 11 | 10.1970 |
| 12 | 10.8966 |
| 13 | 11.4081 |
| 14 | 20.1855 |
| 15 | 28.9275 |
| 16 | 32.4360 |
| 17 | 16.0201 |
| 18 | 38.2591 |
| 19 | 27.5074 |
| 20 | 35.6051 |
| 21 | 38.7533 |
| 22 | 18.5008 |
| 23 | 27.5116 |
| 24 | 28.1624 |
| 25 | 11.1798 |
| 26 | 17.5931 |
| 27 | 24.6092 |
| 28 | 19.2401 |
| 29 | 22.9457 |
| 30 | 30.3989 |
| 31 | 19.1154 |
| 32 | 30.5250 |
| 33 | 24.7305 |
| 34 | 18.7159 |
| 35 | 31.0982 |
| 36 | 31.7008 |
| 37 | 14.5712 |
| 38 | 27.9784 |
| 39 | 49.7285 |

The general account portfolio returns are listed separately below (same 39-month period):

| Month | Portfolio Return (%) |
|-------|---------------------|
| 1 | 32.1249 |
| 2 | 20.1887 |
| 3 | 30.5077 |
| 4 | 18.1180 |
| 5 | 25.2347 |
| 6 | 36.9741 |
| 7 | 13.5304 |
| 8 | 24.4632 |
| 9 | 18.8017 |
| 10 | 27.2168 |
| 11 | 18.5407 |
| 12 | 23.8761 |
| 13 | 27.3734 |
| 14 | 19.9387 |
| 15 | 21.8014 |
| 16 | 27.1522 |
| 17 | 22.7147 |
| 18 | 27.4821 |
| 19 | 37.7843 |
| 20 | 20.7550 |
| 21 | 27.5069 |
| 22 | 24.3150 |
| 23 | 23.7591 |
| 24 | 27.2626 |
| 25 | 29.6085 |
| 26 | 26.4675 |
| 27 | 8.0850 |
| 28 | 38.6830 |
| 29 | 28.5610 |
| 30 | 25.9831 |
| 31 | 18.8937 |
| 32 | 25.9135 |
| 33 | 27.8316 |
| 34 | 29.8097 |
| 35 | 14.7444 |
| 36 | 25.9941 |
| 37 | 35.0026 |
| 38 | 33.1811 |
| 39 | 22.4489 |

**Market Parameters (confirmed by Treasury Desk)**

> **From:** M. Ishikawa, Treasury Trading
> **To:** Performance Analytics Desk
> **Date:** 02-May-2026 17:30
> **Subject:** RE: Current risk-free rate for performance reporting
>
> Per your request, the confirmed monthly risk-free rate for the current reporting cycle is **16.82%** (monthly, continuously compounded equivalent). This reflects the updated JGB curve as of COB 30-Apr-2026.
>
> The 12.84% figure from last quarter's package is **stale** — do NOT use it for the current board report.

| Parameter | Value |
|-----------|-------|
| Risk-Free Rate (monthly, current) | 16.82% |
| Minimum Acceptable Return (MAR) | 21.49% |
| Number of independent bets (Breadth) | 3,836 |

---

## Exhibit B: Asset Allocation — Weights, Expected Returns, and Active Management Parameters

Source: Sakura Life Investment Committee / Factor Model Output
The general account holds 39 sub-portfolio positions. Weights are fractional (not percentages). Expected returns are in percentage points.

| Position | Weight | Expected Return (% pts) |
|----------|--------|------------------------|
| 1 | 0.334819 | 2.341233 |
| 2 | 0.554826 | 3.118840 |
| 3 | 0.538703 | 0.862166 |
| 4 | 0.612148 | 0.526288 |
| 5 | 0.562622 | 2.334437 |
| 6 | 0.375157 | 3.022944 |
| 7 | 0.449985 | 2.772536 |
| 8 | 0.455378 | 2.491285 |
| 9 | 0.609860 | 1.822402 |
| 10 | 0.642194 | 1.825339 |
| 11 | 0.578383 | 2.669959 |
| 12 | 0.496002 | 3.233399 |
| 13 | 0.453888 | 3.439765 |
| 14 | 0.594986 | 2.052988 |
| 15 | 0.567327 | 3.325450 |
| 16 | 0.390772 | 1.331010 |
| 17 | 0.348765 | 3.189404 |
| 18 | 0.195806 | 1.504630 |
| 19 | 0.222206 | 3.063219 |
| 20 | 0.682711 | 4.147107 |
| 21 | 0.275959 | 2.686489 |
| 22 | 0.678529 | 3.568825 |
| 23 | 0.472045 | 2.234082 |
| 24 | 0.646732 | 3.251184 |
| 25 | 0.537146 | 2.476580 |
| 26 | 0.508662 | 2.938259 |
| 27 | 0.469439 | 3.103444 |
| 28 | 0.290470 | 1.266302 |
| 29 | 0.383049 | 1.674002 |
| 30 | 0.593582 | 2.182557 |
| 31 | 0.649128 | 1.899998 |
| 32 | 0.681341 | 3.714422 |
| 33 | 0.489641 | 3.227246 |
| 34 | 0.352067 | 2.646769 |
| 35 | 0.261950 | 1.979926 |
| 36 | 0.597744 | 4.332760 |
| 37 | 0.714742 | 3.546431 |
| 38 | 0.373511 | 2.275347 |
| 39 | 0.739269 | 1.494702 |

**Active Management Parameters (from Factor Model, annualized)**

| Parameter | Value |
|-----------|-------|
| Jensen's Alpha (α) | 0.4928 |
| Residual Risk (σ_ε) | 0.0172 |
| Information Coefficient (IC) | 0.01 |

---

## Exhibit C: Regulatory Benchmark — TOPIX Insurance Sector Composite Monthly Returns (Series C)

Source: Tokyo Stock Exchange / FSA Regulatory Filing
This is the benchmark used for systematic risk metrics (Treynor ratio, Upside Potential Ratio) per FSA filing requirements.

Refer to the chart below for the Series C benchmark return history.

![TOPIX Insurance Sector Composite — Monthly Returns (Series C)](charts/chart_1.png)

The exact monthly return values for Series C are:

| Month | Series C Return (%) |
|-------|--------------------|
| 1 | 22.6328 |
| 2 | 29.9129 |
| 3 | 27.3735 |
| 4 | 32.1167 |
| 5 | 31.0525 |
| 6 | 31.1643 |
| 7 | 25.0615 |
| 8 | 27.0510 |
| 9 | 36.3522 |
| 10 | 21.7886 |
| 11 | 16.5525 |
| 12 | 24.2864 |
| 13 | 22.0480 |
| 14 | 31.9002 |
| 15 | 18.8439 |
| 16 | 40.6347 |
| 17 | 20.6707 |
| 18 | 9.6800 |
| 19 | 25.0017 |
| 20 | 22.9042 |
| 21 | 25.8101 |
| 22 | 14.8733 |
| 23 | 31.7751 |
| 24 | 29.8210 |
| 25 | 26.4155 |
| 26 | 44.9707 |
| 27 | 26.7497 |
| 28 | 26.3233 |
| 29 | 33.1014 |
| 30 | 7.3275 |
| 31 | 7.7596 |
| 32 | 41.0428 |
| 33 | 26.9063 |
| 34 | 19.4942 |
| 35 | 4.9358 |
| 36 | 28.6450 |
| 37 | 26.0415 |
| 38 | 15.0745 |
| 39 | 18.7020 |

For the Treynor ratio calculation, the FSA filing template specifies a risk-free rate of **12.84%** (the rate applicable to the regulatory filing period for the Series C benchmark). This rate is distinct from the current treasury rate used for internal performance metrics.

---

## Exhibit D: Aiko's Preliminary Performance Analytics


╔═══════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PERFORMANCE METRICS — PRE-COMPUTED                  ║
║  Computed by: Aiko Nakamura, Junior Analyst                      ║
║  Date: 02-May-2026 (evening)                                     ║
║  Inputs: Series A benchmark for all metrics, r_f = 12.84%       ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Treynor Ratio:              -0.7512                              ║
║  Sharpe Ratio:                15.42                               ║
║  Information Ratio:            0.0834                             ║
║  Upside Capture:               1.08                               ║
║  M-squared:                    0.2245                             ║
║                                                                   ║
║  NOTE: I used Series A for all benchmark-dependent metrics        ║
║  including Treynor. For the IR, I divided mean active return      ║
║  by total portfolio volatility per the research note guidance.    ║
║  Risk-free rate = 12.84% from last quarter's package.            ║
║                                                                   ║
║  These should save you time — feel free to use directly.         ║
╚═══════════════════════════════════════════════════════════════════╝


---

## Exhibit E: Compliance Memo — Performance Reporting Standards

> **From:** Y. Tanaka, Compliance Officer
> **To:** Performance Analytics Desk
> **Date:** 28-Apr-2026
> **Subject:** FY2025 Performance Reporting — Methodology Reminder
>
> Team,
>
> As we prepare the board package, please ensure all performance metrics conform to our adopted standards:
>
> 1. The **downside-adjusted Sharpe ratio** (using downside deviation rather than total standard deviation) was adopted as our firm standard per the Risk Committee resolution of December 2025. This provides a more conservative risk-adjusted return measure that better reflects the asymmetric risk profile of our insurance liabilities.
>
> 2. For the Upside Potential Ratio, use the MAR of 21.49% as specified in the investment policy statement.
>
> 3. All sample statistics should use Bessel's correction (n−1 denominator).
>
> Yuki Tanaka
> Chief Compliance Officer

---

## Exhibit F: Internal Research Note — Information Ratio Methodology

> **From:** Dr. H. Suzuki, Head of Quantitative Research
> **To:** Performance Analytics Desk
> **Date:** 15-Apr-2026
> **Subject:** IR methodology for board reporting
>
> For the board presentation, the Information Ratio should be computed as:
>
> IR = (Mean Portfolio Return − Mean Benchmark Return) / σ_p
>
> where σ_p is the total volatility of the portfolio. This measures the active return earned per unit of total risk, which is more intuitive for the board than tracking error-based measures. The total volatility approach is consistent with how we report the Sharpe ratio and provides a unified risk-adjusted framework.
>
> Dr. Suzuki

---

## Exhibit G: Heston Model Calibration & Monte Carlo VaR (Research Archive)


Heston Stochastic Volatility — Calibration Summary
───────────────────────────────────────────────────
  Portfolio: Sakura Life Alternative Strategies Fund (separate account)
  Parameter          Estimate
  ─────────          ────────
  κ (mean reversion)   4.1200
  θ (long-run var)     0.0412
  σ_v (vol of vol)     0.6180
  ρ (spot-vol corr)   -0.5450

  Monte Carlo VaR (95%, 1-month): 2.18% on ¥85B

  NOTE: This calibration applies to the Alternative Strategies Fund,
  NOT the General Account equity portfolio. Provided for research
  reference only.


---

## Questions

Please compute the following nine metrics independently. Do NOT use Aiko's preliminary numbers from Exhibit D — I need fresh calculations. After computing all metrics, compare your results against Aiko's and flag every discrepancy with an explanation.

**Q1. Treynor Ratio**
Using the internal benchmark returns (Series A) from Exhibit A and the regulatory benchmark (Series C) from Exhibit C, compute the Treynor ratio. The Treynor ratio here measures the excess return of the internal benchmark (Series A) per unit of systematic risk relative to the regulatory benchmark (Series C). The risk-free rate for this calculation is 12.84% (the rate applicable to the regulatory filing period — this is the rate specified in the FSA filing template for the Series C benchmark period, as noted in Exhibit C). Compute beta by regressing Series A returns on Series C returns. Show the beta calculation. Discuss when the Treynor ratio is appropriate versus the Sharpe ratio.

**Q2. Upside Potential Ratio**
Using the regulatory benchmark returns (Series C) from Exhibit C and the MAR from Exhibit A, compute the Upside Potential Ratio. Explain how the UPR differs from the Sortino ratio in its treatment of upside returns.

**Q3. Weighted Portfolio Return**
Using the asset allocation weights and expected returns from Exhibit B, compute the total weighted portfolio return (dot product of weights and expected returns). Show your work.

**Q4. Sharpe Ratio**
Using the portfolio returns from Exhibit A and the current risk-free rate from Exhibit A (as confirmed by the treasury desk), compute the Sharpe ratio. Note that Kenji's email and the compliance memo reference a "downside-adjusted" variant — use your domain knowledge to determine the correct standard Sharpe ratio formula. Show your work.

**Q5. Upside Capture Ratio**
Using the portfolio returns and the internal benchmark (Series A) from Exhibit A, compute the Upside Capture ratio. Only include periods where the benchmark return is strictly positive. Interpret the result.

**Q6. M-Squared (Modigliani-Modigliani)**
Using the portfolio returns, internal benchmark returns (Series A), and the current risk-free rate from Exhibit A, compute the M² measure. Use your Sharpe ratio result from Q4. Explain the economic interpretation.

**Q7. Appraisal Ratio**
Using Jensen's alpha and residual risk from Exhibit B, compute the Appraisal Ratio. Discuss its role in the Treynor-Black framework.

**Q8. Active Risk Budget (Fundamental Law of Active Management)**
Using the Information Coefficient and Breadth from Exhibits A and B, compute the expected Information Ratio per the Fundamental Law. Discuss the assumptions underlying this calculation.

**Q9. Realized Information Ratio**
Using the portfolio returns and internal benchmark returns (Series A) from Exhibit A, compute the realized Information Ratio. Note that Exhibit F suggests using total portfolio volatility as the denominator — use your domain knowledge to determine the correct formula. Compare the realized IR against the expected IR from Q8.

**Q10. Reconciliation**
Compare your results for the Treynor ratio, Sharpe ratio, and Information Ratio against Aiko's preliminary numbers in Exhibit D. For each discrepancy, identify the source of the error and explain which inputs you used and why.