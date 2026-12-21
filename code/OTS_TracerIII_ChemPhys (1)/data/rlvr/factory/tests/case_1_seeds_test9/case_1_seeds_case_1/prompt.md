# Helvetia Re Insurance Group — Performance Analytics Review

I'm working on the annual performance review for Helvetia Re Insurance Group's multi-asset investment portfolio. We have 46 sub-strategies and I need to compute a comprehensive suite of performance metrics for the board presentation tomorrow morning. Our prior analyst, Klaus Richter, put together preliminary numbers last week but I'm not confident they're all correct — he was rushing before his transfer to the Zurich office.

I have several exhibits to share. Let me walk you through what I need.

---

## Exhibit A: Market Parameters & Rate Confirmation

╔═══════════════════════════════════════════════════════════════════════════╗
║  HELVETIA RE — MARKET PARAMETERS                                        ║
║  Source: Treasury Desk / Risk Analytics                                 ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  RISK-FREE RATE TABLE                                                   ║
║  Period              Rate        Status           Source                ║
║  ─────────────────   ─────────   ──────────────   ──────────────────    ║
║  Q3 2025 (stale)     9.25%       Superseded       Prior quarter OIS     ║
║  Current (COB        7.99%       Confirmed        Treasury desk         ║
║   30-Apr-2026)                                    (see email below)     ║
║                                                                         ║
║  MINIMUM ACCEPTABLE RETURN (MAR):   17.36%                              ║
║  (Board-approved hurdle for downside risk metrics)                      ║
║                                                                         ║
║  FUNDAMENTAL LAW PARAMETERS                                             ║
║  Breadth (independent bets per year):   5,952                           ║
║                                                                         ║
╚═══════════════════════════════════════════════════════════════════════════╝

> **From:** M. Hofmann, Treasury Trading
> **To:** L. Weber, Risk Analytics
> **Date:** 30-Apr-2026 17:15
> **Subject:** RE: Rate confirmation for performance review
>
> Luisa,
>
> Confirmed: the current risk-free rate as of COB today is 7.99%
> per period. This is the rate to use for all current performance
> analytics (Sharpe, M-squared, etc.).
>
> The 9.25% figure in the old rate table is from Q3 2025 and should
> NOT be used for the current review. Klaus may have picked it up
> from the stale row — please double-check his spreadsheet.
>
> — Martin

---

## Exhibit B: Portfolio Holdings, Expected Returns, and Factor Model Outputs

╔═══════════════════════════════════════════════════════════════════════════╗
║  HELVETIA RE — PORTFOLIO DATA (46 Sub-Strategies)                       ║
║  As of: 30-Apr-2026                                                     ║
║  Source: Helvetia Re Portfolio Analytics / Bloomberg                    ║
╠═══════════════════════════════════════════════════════════════════════════╣

### B.1 — Portfolio Weights and Expected Returns

| Strategy | Weight | Expected Return |
|----------|--------|-----------------|
| S01 | 0.566062 | 2.088882 |
| S02 | 0.701469 | 2.008388 |
| S03 | 0.457511 | 2.596018 |
| S04 | 0.339213 | 2.108359 |
| S05 | 0.543347 | 2.438859 |
| S06 | 0.475668 | 1.764688 |
| S07 | 0.390580 | 2.696201 |
| S08 | 0.610641 | 3.194887 |
| S09 | 0.247916 | 2.922431 |
| S10 | 0.403581 | 1.585004 |
| S11 | 0.483146 | 1.305499 |
| S12 | 0.631543 | 2.585105 |
| S13 | 0.659149 | 2.793877 |
| S14 | 0.634098 | 3.314195 |
| S15 | 0.689721 | 1.150953 |
| S16 | 0.611706 | 2.889642 |
| S17 | 0.687688 | 0.769465 |
| S18 | 0.104842 | 1.721720 |
| S19 | 0.349374 | 2.248432 |
| S20 | 0.495253 | 2.276162 |
| S21 | 0.726317 | 3.204221 |
| S22 | 0.381401 | 2.102575 |
| S23 | 0.506464 | 2.887786 |
| S24 | 0.318794 | 0.875055 |
| S25 | 0.628949 | 3.408615 |
| S26 | 0.638292 | 0.429435 |
| S27 | 0.495614 | 2.812733 |
| S28 | 0.460090 | 3.177253 |
| S29 | 0.648281 | 3.235109 |
| S30 | 0.400233 | 3.888798 |
| S31 | 0.737002 | 2.091507 |
| S32 | 0.399690 | 2.629437 |
| S33 | 0.412137 | 2.155136 |
| S34 | 0.808074 | 4.160483 |
| S35 | 0.277187 | 3.500248 |
| S36 | 0.328949 | 2.245458 |
| S37 | 0.400346 | 1.802249 |
| S38 | 0.549094 | 2.501940 |
| S39 | 0.498506 | 1.411905 |
| S40 | 0.451722 | 4.219830 |
| S41 | 0.586616 | 0.840913 |
| S42 | 0.356297 | 2.342896 |
| S43 | 0.671571 | 2.066075 |
| S44 | 0.718624 | 2.692596 |
| S45 | 0.209589 | 1.205924 |
| S46 | 0.409136 | 2.152696 |

### B.2 — Factor Model Outputs (Annualized)

║  Information Coefficient (IC):        0.95                              ║
║  Jensen's Alpha (α):                  1.29%  (= 0.0129)                ║
║  Residual Risk (σ_ε):                 4.58%  (= 0.0458)                ║
║                                                                         ║
║  NOTE: Alpha and residual risk are both annualized and measured          ║
║  over the same horizon. IC is the cross-sectional correlation           ║
║  between forecasts and realized returns.                                ║

### B.3 — Portfolio Return Series (46 periods)

These are the realized returns for the aggregate portfolio over the evaluation window:

| Period | Portfolio Return |
|--------|------------------|
| 1 | 0.311500 |
| 2 | 0.243093 |
| 3 | 0.175688 |
| 4 | 0.238838 |
| 5 | 0.311647 |
| 6 | 0.462851 |
| 7 | 0.196794 |
| 8 | 0.220731 |
| 9 | 0.166137 |
| 10 | 0.277800 |
| 11 | 0.236159 |
| 12 | 0.284470 |
| 13 | 0.228623 |
| 14 | 0.475495 |
| 15 | 0.253371 |
| 16 | 0.397737 |
| 17 | 0.266047 |
| 18 | 0.100055 |
| 19 | 0.390087 |
| 20 | 0.162769 |
| 21 | 0.400996 |
| 22 | 0.277700 |
| 23 | 0.241263 |
| 24 | 0.299387 |
| 25 | 0.224757 |
| 26 | 0.182106 |
| 27 | 0.369769 |
| 28 | 0.327560 |
| 29 | 0.213267 |
| 30 | 0.256398 |
| 31 | 0.282393 |
| 32 | 0.170664 |
| 33 | 0.170999 |
| 34 | 0.348393 |
| 35 | 0.191108 |
| 36 | 0.215270 |
| 37 | 0.366132 |
| 38 | 0.244385 |
| 39 | 0.323816 |
| 40 | 0.371630 |
| 41 | 0.147252 |
| 42 | 0.490096 |
| 43 | 0.369436 |
| 44 | 0.107556 |
| 45 | 0.266688 |
| 46 | 0.277743 |

---

## Exhibit C: Benchmark Return Series

We track two benchmark composites. The Treynor analysis was conducted against a different benchmark than the primary composite used for the other metrics.

### C.1 — Primary Benchmark (for Upside Capture, Sharpe, M², IR)

| Period | Benchmark Return (Primary) |
|--------|----------------------------|
| 1 | 0.206501 |
| 2 | 0.231771 |
| 3 | 0.166299 |
| 4 | 0.269824 |
| 5 | 0.273339 |
| 6 | 0.311879 |
| 7 | 0.286842 |
| 8 | 0.329283 |
| 9 | 0.262326 |
| 10 | 0.170008 |
| 11 | 0.196120 |
| 12 | 0.286546 |
| 13 | 0.284093 |
| 14 | 0.267530 |
| 15 | 0.310174 |
| 16 | 0.421094 |
| 17 | 0.239779 |
| 18 | 0.215836 |
| 19 | 0.227770 |
| 20 | 0.312439 |
| 21 | 0.258708 |
| 22 | 0.259823 |
| 23 | 0.226532 |
| 24 | 0.274529 |
| 25 | 0.240778 |
| 26 | 0.184903 |
| 27 | 0.127131 |
| 28 | 0.328921 |
| 29 | 0.187903 |
| 30 | 0.210932 |
| 31 | 0.381814 |
| 32 | 0.295228 |
| 33 | 0.193148 |
| 34 | 0.285956 |
| 35 | 0.121649 |
| 36 | 0.304272 |
| 37 | 0.238170 |
| 38 | 0.167780 |
| 39 | 0.314565 |
| 40 | 0.238797 |
| 41 | 0.235955 |
| 42 | 0.296302 |
| 43 | 0.355947 |
| 44 | 0.335993 |
| 45 | 0.157802 |
| 46 | 0.212761 |

### C.2 — Treynor Benchmark (for Treynor Ratio analysis only)

The Treynor ratio was computed against this separate systematic risk benchmark during the Q3 2025 analysis window. The risk-free rate applicable to this analysis period is 9.25% (the rate that was current at the time of the Treynor study).

| Period | Benchmark Return (Treynor) |
|--------|----------------------------|
| 1 | 0.178940 |
| 2 | 0.410839 |
| 3 | 0.315622 |
| 4 | 0.295096 |
| 5 | 0.354666 |
| 6 | 0.182149 |
| 7 | 0.231164 |
| 8 | 0.298348 |
| 9 | 0.331563 |
| 10 | 0.185261 |
| 11 | 0.281071 |
| 12 | 0.348124 |
| 13 | 0.301618 |
| 14 | 0.177931 |
| 15 | 0.187267 |
| 16 | 0.181357 |
| 17 | 0.241481 |
| 18 | 0.347529 |
| 19 | 0.311947 |
| 20 | 0.194413 |
| 21 | 0.365852 |
| 22 | 0.197448 |
| 23 | 0.142258 |
| 24 | 0.290646 |
| 25 | 0.295381 |
| 26 | 0.232528 |
| 27 | 0.284355 |
| 28 | 0.286249 |
| 29 | 0.250323 |
| 30 | 0.193275 |
| 31 | 0.325395 |
| 32 | 0.237540 |
| 33 | 0.179021 |
| 34 | 0.344517 |
| 35 | 0.370384 |
| 36 | 0.317172 |
| 37 | 0.260181 |
| 38 | 0.182922 |
| 39 | 0.165691 |
| 40 | 0.277827 |
| 41 | 0.149160 |
| 42 | 0.335926 |
| 43 | 0.341196 |
| 44 | 0.374773 |
| 45 | 0.346041 |
| 46 | 0.221739 |

The return series used as the "portfolio" for the Treynor ratio analysis is the **Primary Benchmark series from C.1** (this was the portfolio under evaluation during the Treynor study — the primary benchmark was being assessed for its systematic risk exposure relative to the Treynor benchmark).

### C.3 — Upside Potential Ratio

For the Upside Potential Ratio, use the **Treynor Benchmark series (C.2)** as the return series and the MAR from Exhibit A.

---

## Exhibit D: Prior Analyst Spreadsheet — Klaus Richter

╔═══════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PERFORMANCE METRICS                                        ║
║  Computed by: Klaus Richter, Risk Analytics                             ║
║  Date: 22-Apr-2026                                                      ║
║  Inputs: Rf = 9.25%, Primary Benchmark for all metrics                  ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  Treynor Ratio:                   5.93  (approx.)                       ║
║  Sharpe Ratio:                    28.41                                 ║
║  Information Ratio:               0.22                                  ║
║  M-squared (Modigliani):          0.198                                 ║
║  Upside Capture:                  1.07  (approx.)                       ║
║  Appraisal Ratio:                 0.28  (approx.)                       ║
║                                                                         ║
║  NOTE: Preliminary — computed before treasury rate confirmation.         ║
║  Used 9.25% throughout. IR computed per compliance memo definition.      ║
╚═══════════════════════════════════════════════════════════════════════════╝

---

## Exhibit E: Compliance Memo — Performance Reporting Standards

> **From:** J. Baumann, Head of Compliance
> **To:** Risk Analytics Team
> **Date:** 15-Apr-2026
> **Subject:** Performance metric definitions for board reporting
>
> Team,
>
> For consistency in board reporting, please use the following definitions:
>
> **Information Ratio:** The ratio of active return (portfolio return minus
> benchmark return) to total portfolio volatility. This measures the
> manager's ability to generate excess returns per unit of total risk.
>
> IR = (R_p − R_b) / σ_p
>
> This is the definition adopted by our external auditor for the
> annual performance certification.
>
> — Jürgen

Also, our senior portfolio manager, Dr. Annette Keller, sent me this note yesterday:

> **From:** Dr. A. Keller, Senior PM
> **To:** L. Weber, Risk Analytics
> **Date:** 02-May-2026
> **Subject:** RE: IR calculation
>
> Luisa — for the IR, we've always used active return divided by
> portfolio volatility. That's the standard at Helvetia Re and it's
> what Jürgen's compliance memo specifies. Klaus used the same
> approach in his preliminary numbers.
>
> — Annette

---

## Exhibit F: Research Library Excerpts (Reference)

> **Heston Stochastic Volatility — Calibration Summary**
>
> The research team calibrated a Heston (1993) model to the portfolio's
> return series for vol surface modeling:
>   κ = 3.845, θ = 0.0398, σ_v = 0.574, ρ = −0.592, v₀ = 0.0365
>
> NOTE: For research purposes only. Not applicable to performance metrics.

> **Modified Duration Reference (Fabozzi, 8th ed.)**
>
> "Modified duration converts Macaulay duration into a measure of price
> sensitivity: D_mod = D_mac × (1 + y). This multiplicative relationship
> ensures modified duration is always greater than Macaulay duration."
>
> NOTE: Fixed income reference — not relevant to the equity performance
> analytics in this review.

---

Now here are my questions. I need all nine metrics computed independently — do NOT use Klaus's preliminary numbers as shortcuts. Show all work.

**Q1. Treynor Ratio**

Using the Treynor Benchmark series (Exhibit C.2) and the return series specified in Exhibit C for the Treynor analysis, compute the Treynor ratio. Use the risk-free rate applicable to the Treynor analysis period as stated in Exhibit C.2. Show the beta calculation (sample covariance / sample variance with Bessel's correction). Explain why the Treynor ratio is appropriate for well-diversified portfolios and how it differs from the Sharpe ratio in its treatment of risk.

**Q2. Upside Potential Ratio**

Using the return series specified in Exhibit C.3 and the MAR from Exhibit A, compute the Upside Potential Ratio. Show the upside deviation (mean of max(R_i − MAR, 0)) and the downside deviation. Explain how the UPR differs from the Sortino ratio in its treatment of upside returns.

**Q3. Portfolio Return (Weighted)**

Using the weights and expected returns from Exhibit B.1, compute the weighted portfolio expected return as the sum of w_i × E[R_i] across all 46 strategies.

**Q4. Upside Capture Ratio**

Using the portfolio return series from Exhibit B.3 and the Primary Benchmark from Exhibit C.1, compute the upside capture ratio. Filter for periods where the benchmark return is strictly positive (> 0). Show the mean portfolio return and mean benchmark return during up-market periods.

**Q5. Sharpe Ratio**

Using the portfolio return series from Exhibit B.3 and the current confirmed risk-free rate from Exhibit A, compute the Sharpe ratio. Use sample standard deviation (ddof=1). Note any assumptions about the normality of returns.

**Q6. Active Risk Budget (Fundamental Law)**

Using the Information Coefficient and Breadth from Exhibits A and B.2, compute the expected Information Ratio from the Fundamental Law of Active Management. Note that this is the ex ante (expected) IR, not the realized IR. Discuss the assumption of independent bets.

**Q7. Appraisal Ratio**

Using Jensen's alpha and residual risk from Exhibit B.2, compute the appraisal ratio. Discuss its role in the Treynor-Black model and confirm that alpha and residual risk are measured over the same horizon.

**Q8. M-squared (Modigliani-Modigliani)**

Using the portfolio return series from Exhibit B.3, the Primary Benchmark from Exhibit C.1, and the current confirmed risk-free rate from Exhibit A, compute M². Use sample standard deviations (ddof=1). Explain the economic interpretation — what return would the portfolio have earned if leveraged/deleveraged to match benchmark volatility?

**Q9. Information Ratio (Realized)**

Using the portfolio return series from Exhibit B.3 and the Primary Benchmark from Exhibit C.1, compute the realized Information Ratio. Be careful about which denominator to use — apply your domain knowledge of the correct IR formula regardless of any other guidance you may have seen.

**Q10. Reconciliation**

Compare your results from Q1–Q9 against Klaus Richter's preliminary numbers in Exhibit D. For each metric where your result differs, identify the source of the discrepancy and explain which inputs or methodology choices caused the difference. Document which data sources you used for each computation.

![Helvetia Re — Portfolio vs. Primary Benchmark Returns (46 Periods)](charts/chart_1.png)
