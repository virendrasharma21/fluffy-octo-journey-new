# Kurosawa Sovereign Macro Fund — Performance Attribution Review

## Review Mandate

You are the senior performance analyst at Meridian Institutional Analytics. The Kurosawa Sovereign Macro Fund has submitted its FY 2025 performance attribution package for independent verification ahead of the annual investor report. A junior analyst, K. Nakamura, prepared a preliminary draft (**Exhibit D**) that must be reviewed and corrected before the report is finalized.

The fund's investment committee has flagged several concerns about the methodology used in the preliminary draft. Your task is to:

1. Verify all eight performance metrics using the confirmed data sources.
2. Identify and explain every error in the junior analyst's preliminary work.
3. Produce the corrected final figures.

All confirmed input data is in **Exhibits A and B**. Supporting reference materials are in **Exhibits C and E**. The preliminary draft is in **Exhibit D**.

---

## Exhibits

---

### Exhibit A — Kurosawa Sovereign Macro Fund: Confirmed Annual Performance Data (FY 2025)

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  KUROSAWA SOVEREIGN MACRO FUND — CONFIRMED PERFORMANCE DATA                ║
║  Period: FY 2025 (01-Jan-2025 through 31-Dec-2025)                         ║
║  Source: Meridian Institutional Analytics / Fund Administrator             ║
║  Confirmed: COB 30-Apr-2026                                                ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  RETURN PARAMETERS                                                         ║
║  Portfolio Annual Return (R_p):                    19.47%                  ║
║  Benchmark Return — Treynor / Active Return:       12.61%  [see note 1]    ║
║  Benchmark Return — Upside Capture / M² / IR:      25.06%  [see note 2]   ║
║  Risk-Free Rate (r_f):                             11.37%  [see note 3]    ║
║  Minimum Acceptable Return (MAR):                  15.51%                  ║
║                                                                            ║
║  STRATEGY PARAMETERS                                                       ║
║  Breadth (independent bets per year):            3,904                     ║
║                                                                            ║
║  NOTE 1: The 12.61% figure is the benchmark's single-period return used    ║
║  for excess-return computations (Treynor numerator, Jensen's alpha         ║
║  benchmark comparison).                                                    ║
║                                                                            ║
║  NOTE 2: The 25.06% figure is the benchmark's annualized mean return       ║
║  over the full return series, used for upside capture filtering,           ║
║  M² benchmark volatility scaling, and Information Ratio active return.     ║
║                                                                            ║
║  NOTE 3: Risk-free rate confirmed by Treasury desk as of COB 30-Apr-2026.  ║
║  The 9.99% figure appearing in Q3 interim materials is SUPERSEDED and      ║
║  must NOT be used for FY 2025 annual computations.                         ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit B — Factor Model Regression Output (FY 2025, Confirmed)

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  KUROSAWA FUND — SINGLE-FACTOR REGRESSION ANALYTICS                        ║
║  Model: R_p = α + β × R_b + ε                                              ║
║  Sample: FY 2025 daily returns (252 observations)                          ║
║  Source: Meridian Risk Analytics System v4.2 (confirmed output)            ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Jensen's Alpha (α):                    15.85%  (annualized)               ║
║  Residual Risk (σ_ε):                   25.59%  (annualized)               ║
║  Information Coefficient (IC):           0.51                              ║
║                                                                             ║
║  NOTE: Jensen's alpha and residual risk are both annualized and            ║
║  derived from the regression model. These are the authoritative            ║
║  inputs for the appraisal ratio. Do not substitute rough active-return     ║
║  estimates for the regression alpha.                                       ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit C — Q3 2025 Interim Performance Snapshot (Superseded)

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  KUROSAWA FUND — Q3 2025 INTERIM SNAPSHOT                                  ║
║  Period: 01-Jan-2025 through 30-Sep-2025                                   ║
║  Status: SUPERSEDED — for reference only. Use Exhibit A for FY 2025.       ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Portfolio Return (YTD through Q3):                19.47%                  ║
║  FY2025 Benchmark (annualized, Q3 estimate):       25.06%                  ║
║  Risk-Free Rate (Q3 OIS screen):                    9.99%  ← Q3 ONLY       ║
║                                                                             ║
║  NOTE: The 9.99% risk-free rate reflects the Q3 OIS screen reading and     ║
║  is NOT valid for FY 2025 annual calculations. The confirmed FY 2025       ║
║  rate is in Exhibit A.                                                     ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit D — Junior Analyst Preliminary Performance Report (Draft, Unverified)

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PERFORMANCE ATTRIBUTION — DRAFT                               ║
║  Prepared by: K. Nakamura, Junior Analyst                                  ║
║  Date: 28-Apr-2026                                                         ║
║  Status: UNVERIFIED — submitted for senior review                          ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Inputs used:                                                               ║
║    R_p = 19.47%,  R_b = 12.61%,  r_f = 9.99%  (from Exhibit C Q3 screen)  ║
║    Alpha for appraisal = R_p − R_b = 19.47% − 12.61% = 6.86%  (rough est) ║
║    Residual risk = 25.59%  (from Exhibit B)                                ║
║    IC = 0.51,  Breadth = 3,904                                             ║
║                                                                             ║
║  Metric                    My Result     Formula Used                      ║
║  ─────────────────────     ─────────     ──────────────────────────────    ║
║  Treynor Ratio             [computed]    (R_p − r_f) / β                   ║
║    → used r_f = 9.99%                                                      ║
║  Upside Potential Ratio    [computed]    see methodology note              ║
║  Sharpe Ratio              [computed]    (R_p − r_f) / σ_p                 ║
║    → used r_f = 9.99%                                                      ║
║  Upside Capture            [computed]    R_p / R_b (up-market periods)     ║
║  M² (Modigliani)           [computed]    (R_p / σ_p) × σ_m + r_f          ║
║    → NOTE: used total return R_p (not excess) per Dr. Hayashi memo         ║
║  Appraisal Ratio           [computed]    α / σ_ε = 6.86% / 25.59%         ║
║    → used rough alpha 6.86%, NOT regression alpha                          ║
║  Active Risk Budget IR     [computed]    IC × BR = 0.51 × 3,904            ║
║    → per Dr. Hayashi memo (Exhibit E): IR = IC × BR                        ║
║  Information Ratio         [computed]    (R_p − R_b) / σ_p                 ║
║    → used total portfolio vol σ_p as denominator                           ║
║                                                                             ║
║  I believe these are correct but flagging for your review as requested.    ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit E — Internal Quant Research Memo

> **From:** Dr. Y. Hayashi, Head of Quantitative Strategies — Meridian Analytics
> **To:** Performance Attribution Team
> **Date:** 15-Apr-2026
> **Subject:** Methodology reminders for FY 2025 attribution cycle
>
> Team,
>
> A few reminders on formula conventions as we head into the annual attribution cycle:
>
> **Fundamental Law of Active Management:** The expected information ratio is computed as
> IR = IC × BR, where IC is the information coefficient and BR is the breadth (number of
> independent bets). Higher breadth amplifies the value of skill linearly.
>
> **M² (Modigliani-Modigliani):** The formula is M² = (R_p / σ_p) × σ_m + r_f, where
> R_p is the portfolio's total return. This scales the portfolio return to benchmark
> volatility and adds the risk-free rate.
>
> **Information Ratio:** IR = mean(R_p − R_b) / σ_p, where σ_p is total portfolio
> volatility. This is consistent with the Sharpe ratio framework.
>
> Please apply these consistently across all fund reports.
>
> — Dr. Hayashi

---

### Chart 1 — Kurosawa Fund vs. Benchmark: Annual Return Context (FY 2025)

The chart below shows the distribution of monthly return observations for the Kurosawa Fund and its benchmark over FY 2025. The annotated mean values on the right axis are the confirmed annualized return figures used in this analysis.

```
Kurosawa Sovereign Macro Fund — Monthly Return Scatter (FY 2025)
Source: Meridian Institutional Analytics

  Monthly
  Return
  (%)

  5.0 ┤                                          ·
      ┤                                    ·   ·   ·
  4.0 ┤                              ·   ·       ·
      ┤                          · ·   ·
  3.0 ┤                      · ·   ·
      ┤                  · ·
  2.0 ┤              · ·
      ┤          · ·
  1.0 ┤      · ·
      ┤  · ·
  0.0 ┤·
      ┤
 -1.0 ┤  ·
      ┤      · ·
 -2.0 ┤
      └──┬──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┬──
        Jan   Feb   Mar   Apr   May   Jun   Jul   Aug   Sep   Oct   Nov   Dec
        2025

  ── Portfolio (·)    ── Benchmark (·)

  Annotated annual means (right axis, confirmed):
    Portfolio mean annual return:   19.47%   ← R_p used in all metrics
    Benchmark mean annual return:   25.06%   ← R_b used for upside capture, M², IR
    Single-period benchmark return: 12.61%   ← R_b used for Treynor, active return

  Bear market regime: 7 of 12 months showed negative benchmark returns.
  Upside-market months (R_b > 0): 5 periods.
```

---

## Review Tasks

Using the confirmed data from **Exhibits A and B**, compute all eight performance metrics listed below. For each metric, state which inputs you are using and from which exhibit. Where the junior analyst's preliminary results (Exhibit D) differ from your corrected figures, identify the specific error and explain its source.

Show all intermediate calculations. Use the formula, substitute values, and state the result.

---

### Part 1 — Systematic Risk and Excess Return

**Task 1a — Treynor Ratio**

Using the portfolio return, the single-period benchmark return, and the confirmed risk-free rate from **Exhibit A**, compute the Treynor ratio. Beta must be computed as the sample covariance of portfolio and benchmark returns divided by the sample variance of benchmark returns (both with Bessel's correction). Use the return series implied by the confirmed annual figures.

Note that the junior analyst's preliminary draft (Exhibit D) used a different risk-free rate. Identify which rate is correct and why.

Show your work.

**Task 1b — Upside Potential Ratio**

Using the benchmark return series and the MAR from **Exhibit A**, compute the Upside Potential Ratio. The UPR numerator is the mean of positive deviations of returns above the MAR; the denominator is the downside deviation (square root of the mean squared deviations below the MAR, using all observations in the denominator).

Note: the chart annotation in **Chart 1** confirms that 7 of 12 months showed negative benchmark returns. With the single benchmark return observation of 12.61% and a MAR of 15.51%, comment on what the UPR result should be and why. Show your work.

---

### Part 2 — Risk-Adjusted Return Metrics

**Task 2a — Sharpe Ratio**

Using the portfolio return and the confirmed risk-free rate from **Exhibit A**, compute the Sharpe ratio. The standard deviation uses Bessel's correction (ddof=1). Show your work.

**Task 2b — Upside Capture Ratio**

Using the portfolio return and the benchmark return series from **Exhibit A** (the 25.06% benchmark figure applies here), compute the upside capture ratio as the mean portfolio return during up-market periods divided by the mean benchmark return during up-market periods. Up-market is defined as strictly positive benchmark return (> 0). Show your work.

**Task 2c — M² (Modigliani-Modigliani)**

Using your Sharpe ratio from Task 2a and the benchmark volatility derived from the benchmark return series in **Exhibit A**, compute M² = Sharpe_p × σ_m + r_f.

The junior analyst's draft (Exhibit D) and the quant memo (Exhibit E) both describe a different formula for M². Identify the discrepancy and state which formula you are applying. Show your work.

---

### Part 3 — Active Management Quality

**Task 3a — Appraisal Ratio**

Using the Jensen's alpha and residual risk from **Exhibit B**, compute the appraisal ratio = α / σ_ε.

The junior analyst used a different alpha value. Identify the error and state which alpha is correct. Show your work.

**Task 3b — Active Risk Budget (Fundamental Law IR)**

Using the information coefficient and breadth from **Exhibits B and A** respectively, compute the expected information ratio per the Fundamental Law of Active Management.

The quant memo (Exhibit E) states a particular formula. The junior analyst followed that formula. Identify whether the formula in Exhibit E is correct and compute the result using the correct formula. Show your work.

**Task 3c — Information Ratio (Realized)**

Using the portfolio return and the benchmark return (25.06% series) from **Exhibit A**, compute the realized Information Ratio = mean(R_p − R_b) / std(R_p − R_b, ddof=1).

The junior analyst used a different denominator. Identify the error. Compare your realized IR against the expected IR from Task 3b and comment on what the comparison implies. Show your work.

---

### Part 4 — Reconciliation

Prepare a reconciliation table comparing your corrected results against the junior analyst's preliminary figures from **Exhibit D**. For each metric where a discrepancy exists, state:
- The junior analyst's value
- Your corrected value
- The specific input error or formula error that caused the discrepancy
- Which exhibit contains the authoritative data
