# Meridian Capital Partners — Q1 2026 End-of-Quarter Risk Package

You are the senior quantitative analyst at Meridian Capital Partners. The following is a transcript of today's project discussion, with attached artifacts. Produce the deliverables requested in the final message.

---

## Project Transcript — 12 April 2026

---

**[07:45 — Meridian Quant Desk Orchestrator]**

Good morning. We're assembling the Q1 2026 end-of-quarter risk package for Meridian Capital's equity portfolio and credit overlay. CIO Sarah Kwan has a board presentation at 16:00 today. All deliverables must be reviewed and finalized before then. The following team members are available for context and data hand-off:

- **Sarah Kwan** — CIO
- **Dr. Priya Nair** — Head of Research
- **Riley Chen** — Junior Quantitative Analyst
- **Marcus Webb** — Risk Manager

A senior quantitative analyst is joining the project now to produce the final risk package. All prior work product and supporting data are attached below as numbered artifacts.

---

**[08:00 — Sarah Kwan, CIO]**

Team, I need the complete Q1 risk package today. The board expects a full picture: portfolio construction, performance attribution, risk metrics, and the credit overlay. We have five equity positions plus the lending book. No shortcuts — I want everything reconciled and audit-ready.

Riley has been running preliminary numbers. Marcus has last quarter's VaR memo. Priya pulled research materials. I need someone to take all of this, verify it, and produce the final deliverable.

Priority items: portfolio volatility and return, Sharpe and the full performance attribution suite, VaR with component decomposition, and the Basel IRB capital number for the credit book. The board specifically asked about component VaR after last quarter's concentration discussion.

---

**[08:15 — Dr. Priya Nair, Head of Research]**

I've assembled a research packet for context. The relevant materials are:

- **Artifact 7** — Heston stochastic volatility calibration results (in case the board asks about vol dynamics)
- **Artifact 8** — GARCH(1,1) forecast for portfolio variance (alternative methodology comparison)
- **Artifact 9** — CDS pricing from the credit desk (related to our lending counterparties)
- **Artifacts 14–18** — Excerpts from our quantitative reference library on key formulas. I pulled these from our internal RAG system this morning. They should have the standard definitions for Sharpe, Expected Shortfall, Basel IRB, Component VaR, and Information Ratio.

These should give you everything you need on the methodological side. The RAG excerpts cite Brooks & Chance, Rachev et al., the Encyclopedia of Financial Models, and the standard references — all peer-reviewed.

---

**[08:30 — Riley Chen, Junior Quantitative Analyst]**

Hey, I ran some preliminary numbers last night to save time. I used the 60-day covariance matrix since it's more responsive to recent market conditions — should be better than the full-sample estimate. The results are in **Artifact 5** (the 60-day covariance matrix) and **Artifact 11** (my pre-computed results spreadsheet).

I also annualized using 260 trading days since that's what Bloomberg uses for some of their analytics. Should be close enough.

The spreadsheet has portfolio variance, volatility, return, Sharpe, beta, alpha, tracking error, and a few other metrics. Numbers look reasonable to me. Should save you a few hours.

---

**[08:45 — Sarah Kwan, CIO]**

Let me be specific about the four phases I need:

**Phase 1 — Portfolio Construction:** Variance, volatility, expected return from the current weights. Also compute the global minimum variance portfolio weights and the tangency portfolio weights for comparison — the board wants to know if our current allocation is efficient.

**Phase 2 — Performance Attribution:** Beta, Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio, Information Ratio, maximum drawdown, and Calmar ratio. Full suite.

**Phase 3 — Risk Measurement:** 1-day 95% parametric VaR, Expected Shortfall (CVaR) at the same confidence level, and component VaR decomposition across all five positions. The component VaR should sum to total VaR.

**Phase 4 — Credit Overlay:** Probability of default from the logit model, expected loss, and Basel IRB capital requirement for the lending book. Three loan exposures — use the representative facility.

All calculations must use the correct inputs. Flag any discrepancies you find in the supporting data.

---

**[09:00 — Marcus Webb, Risk Manager]**

I've attached last quarter's VaR memo as **Artifact 10** for reference. Note that last quarter we used 99% confidence and the old risk-free rate of 4.10%. The board has since agreed to move to 95% confidence for the quarterly package, which is what Sarah specified.

Also, my team ran a quick sensitivity analysis last quarter showing that switching from 99% to 95% confidence reduces the VaR by roughly 25-30% — keep that in mind when the board compares quarter-over-quarter.

For the record, the benchmark we use is the S&P 500 proxy with an annualized return of 16.15258% for the trailing period.

---

**[09:15 — Riley Chen, Junior Quantitative Analyst]**

Quick correction on **Artifact 3** — I noticed the risk-free rate was showing 3.85% but I think that might be stale. I checked the OIS curve this morning and the 6-month point looks more like 3.87%. I've updated my spreadsheet numbers using 3.87%.

---

**[09:30 — Dr. Priya Nair, Head of Research]**

Attaching the latest credit analytics report as **Artifact 6**. This is from our credit team's Q4 review — it has the PD estimates for the major lending counterparties. Should be the most current data we have.

---

**[09:45 — Marcus Webb, Risk Manager]**

One thing — I'd recommend skipping the component VaR breakdown this quarter. It's a lot of computation and the board usually just looks at the total number. We can always provide it as a supplementary if they ask.

---

**[10:00 — Forwarded Email Thread: Treasury Desk Rate Confirmation]**

> **From:** J. Yamamoto, Treasury Trading
> **To:** M. Webb, Risk
> **Date:** 12-Apr-2026 06:30
> **Subject:** RE: RE: RE: Q1 EOQ rate inputs
>
> Marcus,
>
> Per your request, confirmed rates as of COB 11-Apr-2026:
>
> > **From:** A. Lindqvist, Rates Desk
> > **To:** J. Yamamoto
> > **Date:** 11-Apr-2026 17:45
> > **Subject:** RE: RE: Q1 EOQ rate inputs
> >
> > Janet — the 6-month zero is 3.85% continuously compounded.
> > Semi-annual bond equivalent is 3.92%. Use the cc rate for
> > risk analytics per desk convention.
> >
> > The 4.10% in last quarter's package was valid as of Q4 close
> > but rates have moved ~25bp since. Do NOT use 4.10% for Q1.
> >
> > > **From:** J. Yamamoto
> > > **To:** A. Lindqvist
> > > **Date:** 11-Apr-2026 16:00
> > > **Subject:** RE: Q1 EOQ rate inputs
> > >
> > > Axel, can you confirm the current 6M zero rate? Marcus
> > > needs it for the EOQ package and there's some confusion
> > > about whether to use 3.85 or 4.10.
> > >
> > > > **From:** M. Webb
> > > > **To:** J. Yamamoto
> > > > **Date:** 11-Apr-2026 15:30
> > > > **Subject:** Q1 EOQ rate inputs
> > > >
> > > > Janet — can you pull the current 6M zero for the risk
> > > > package? Last quarter we used 4.10% but I think rates
> > > > have come in. Riley mentioned 3.87% this morning but
> > > > I want the official treasury number.

---

**[10:15 — Riley Chen, Junior Quantitative Analyst]**

I've double-checked my spreadsheet (**Artifact 11**) and the numbers all look right to me. I used the 60-day covariance matrix from **Artifact 5**, annualized with 260 days, and the 3.87% rate. Everything ties out internally so I'm fairly confident in the results.

If you want, you can just use my numbers directly and focus your time on the credit section.

---

**[10:30 — Dr. Priya Nair, Head of Research]**

Two more for the reference file:

- **Artifact 12** — Monte Carlo VaR simulation results from our risk engine (alternative methodology for comparison)
- **Artifact 13** — Minutes from Q3 2025 Risk Committee meeting (the last time we did a full component VaR review)

The Monte Carlo run used 100,000 paths and should give you a cross-check against the parametric VaR.

---

**[10:45 — Sarah Kwan, CIO (via mobile)]**

Status? I need the portfolio construction and attribution sections by 11:30 for my pre-board review with the CFO. The risk measurement and credit sections can come by 13:00 but no later.

---

**[11:00 — Marcus Webb, Risk Manager]**

I ran a quick sanity check on the performance ratios using my model. See the table below — these should be in the right ballpark. I used the 4.10% rate from last quarter's package (habit, sorry) and 260 trading days for annualization.

```
Marcus's Sanity Check (unofficial):
  Sharpe:  1.2694
  Beta:    -0.0903
  Alpha:   0.1896
  Treynor: -1.9784
  Sortino: 1.5814
  Calmar:  2.5218
  IR:      0.2611
```

Take these as directional only — I know the rate might be slightly off.

---

**[11:15 — Riley Chen, Junior Quantitative Analyst]**

One methodology note — I used log returns for the Sharpe ratio calculation. Pretty sure geometric is fine for this context since we're looking at compounded performance over the quarter. The arithmetic vs. geometric distinction doesn't really matter for a single-period ratio.

---

**[11:30 — Sarah Kwan, CIO (urgent)]**

I need everything. All four phases. Do not skip the credit overlay — the board specifically asked for it after the regional bank issues last quarter. Do not skip the component VaR. The board meets at 16:00 and I need time to review.

---

**[11:45 — Marcus Webb, Risk Manager]**

Attaching **Artifact 19** — draft board deck from last quarter. The format is what the board expects. Last quarter's numbers are obviously different but the structure should be a guide.

---

**[12:00 — Marcus Webb, Risk Manager]**

On the credit section — compliance confirmed the expected loss formula is straightforward: K = PD × LGD × EAD. That gives you the capital requirement directly. The Basel team reviewed it last month.

---

**[12:15 — Dr. Priya Nair, Head of Research]**

One more reference for the credit analysis — **Artifact 20** is a passage on loss variance estimation. It uses similar notation to the Basel framework so it might be helpful for cross-referencing.

---

**[12:30 — Meridian Quant Desk Orchestrator]**

The senior quantitative analyst now has all available data, prior work product, and reference materials. All artifacts (1–20) are provided below.

**Assignment:** Produce the complete Q1 2026 risk package covering all four phases specified by the CIO. Reconcile your results against Riley's preliminary numbers (Artifact 11) and flag any discrepancies. Show all intermediate calculations and state which inputs you are using. Flag any concerns about methodology or data quality.

---

## Artifacts

---

### Artifact 1: Position Blotter — Meridian Equity Portfolio (as of COB 31-Mar-2026)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MERIDIAN CAPITAL PARTNERS — EQUITY PORTFOLIO                               ║
║  Account: MCP-EQ-CORE                        Reporting Date: 31-Mar-2026    ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Ticker  Name                    Sector         Weight    Market Value       ║
║  ──────  ──────────────────────  ───────────    ──────    ─────────────      ║
║  TCHA    TechAlpha Inc.          Technology      25.00%    $62,500,000       ║
║  GPOW    GridPower Utilities     Utilities       15.00%    $37,500,000       ║
║  PTVD    PetroVerde Energy       Energy          20.00%    $50,000,000       ║
║  MDCR    MedCore Health          Healthcare      18.00%    $45,000,000       ║
║  AFIN    Atlantic Financial      Financials      22.00%    $55,000,000       ║
║  ──────  ──────────────────────  ───────────    ──────    ─────────────      ║
║  TOTAL                                          100.00%   $250,000,000       ║
║                                                                             ║
║  Benchmark: S&P 500 Composite Index (SPX proxy)                             ║
║  Inception: 01-Apr-2025                                                     ║
║  Rebalance: Quarterly                                                       ║
║  NAV source: Meridian Fund Administration                                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 2: Return History — Summary Statistics (252 Trading Days Ending 31-Mar-2026)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MERIDIAN EQUITY PORTFOLIO — RETURN SUMMARY STATISTICS                      ║
║  Sample: 252 trading days (02-Apr-2025 through 31-Mar-2026)                 ║
║  Source: Meridian Portfolio Analytics / Bloomberg                            ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  ANNUALIZED STATISTICS (from daily simple returns, 252-day annualization)   ║
║                                                                             ║
║  Ticker   Ann. Mean    Ann. Vol    Skewness   Excess Kurt.   Daily Obs.     ║
║  ──────   ─────────    ────────    ────────   ────────────   ──────────     ║
║  TCHA      20.7340%    26.5949%      -0.41         1.82          252        ║
║  GPOW      -0.1964%    14.5622%       0.12         0.35          252        ║
║  PTVD      10.3393%    21.1114%      -0.18         0.94          252        ║
║  MDCR      28.6821%    16.1986%       0.27         0.58          252        ║
║  AFIN      43.5816%    20.4388%      -0.33         1.47          252        ║
║                                                                             ║
║  DOWNSIDE STATISTICS                                                        ║
║  Downside deviation (MAR = 0%, annualized): 13.7586%                        ║
║  CAGR (geometric, 252d): 23.3396%                                           ║
║                                                                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  CORRELATION MATRIX (daily returns, full 252-day sample)                    ║
║                                                                             ║
║           TCHA      GPOW      PTVD      MDCR      AFIN                     ║
║  TCHA    1.0000    0.1069    0.4094    0.2664    0.4936                     ║
║  GPOW    0.1069    1.0000    0.1152    0.1880    0.3192                     ║
║  PTVD    0.4094    0.1152    1.0000    0.1529    0.4475                     ║
║  MDCR    0.2664    0.1880    0.1529    1.0000    0.1998                     ║
║  AFIN    0.4936    0.3192    0.4475    0.1998    1.0000                     ║
║                                                                             ║
║  ANNUALIZED COVARIANCE MATRIX (Σ = diag(σ) × ρ × diag(σ), 252d)           ║
║                                                                             ║
║            TCHA        GPOW        PTVD        MDCR        AFIN            ║
║  TCHA    0.070729    0.004140    0.022987    0.011477    0.026834           ║
║  GPOW    0.004140    0.021206    0.003540    0.004432    0.009498           ║
║  PTVD    0.022987    0.003540    0.044569    0.005228    0.019309           ║
║  MDCR    0.011477    0.004432    0.005228    0.026239    0.006620           ║
║  AFIN    0.026834    0.009498    0.019309    0.006620    0.041774           ║
║                                                                             ║
║  NOTE: Covariance computed from daily returns scaled by 252. Full-sample    ║
║  (252d) is the desk standard for quarterly reporting.                       ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 3: Market Data & Benchmark Parameters

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MARKET DATA — Q1 2026 RISK PACKAGE INPUTS                                 ║
║  Source: Meridian Risk / Bloomberg / Treasury Desk                           ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  BENCHMARK                                                                  ║
║  S&P 500 proxy annualized return (trailing 252d):     16.15258%             ║
║  S&P 500 proxy annualized volatility:                 15.20%                ║
║                                                                             ║
║  RISK-FREE RATE                                                             ║
║  6-month zero (continuously compounded):              3.87%  *              ║
║  6-month zero (semi-annual bond equivalent):          3.94%                 ║
║                                                                             ║
║  * NOTE (Riley, 09:15): Updated from 3.85% per OIS curve check             ║
║    this morning. See conversation thread for confirmation.                  ║
║                                                                             ║
║  SORTINO PARAMETERS                                                         ║
║  Minimum acceptable return (MAR):                     0.00%                 ║
║                                                                             ║
║  VaR PARAMETERS                                                             ║
║  Confidence level:                                    95%                   ║
║  Holding period:                                      1 day                 ║
║  Trading days per year:                               252                   ║
║                                                                             ║
║  ANNUALIZATION                                                              ║
║  Trading days per year (desk standard):               252                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 4: Credit Book — Representative Facility

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MERIDIAN CAPITAL — CREDIT LENDING OVERLAY                                  ║
║  Representative Facility: NovaTech Industries Term Loan                     ║
║  As of: 31-Mar-2026                                                         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  EXPOSURE                                                                   ║
║  Facility type:             Senior secured term loan                        ║
║  Exposure at Default (EAD): $50,000,000                                     ║
║  Original maturity:         3.0 years                                       ║
║  Remaining maturity (M):    2.5 years                                       ║
║  Loss Given Default (LGD):  45% (desk calibration, secured senior)          ║
║                                                                             ║
║  PD MODEL: LOGISTIC REGRESSION                                              ║
║  Model: PD = 1 / (1 + exp(−X'β))                                           ║
║                                                                             ║
║  Coefficients (β):                                                          ║
║    β₀ (intercept):          -2.50                                           ║
║    β₁ (unemployment):        0.80                                           ║
║    β₂ (GDP growth):         -0.30                                           ║
║    β₃ (leverage ratio):      0.15                                           ║
║                                                                             ║
║  Current macro features (X):                                                ║
║    x₀ (intercept):           1.0                                            ║
║    x₁ (unemployment, %):     6.5%  (= 0.065)                               ║
║    x₂ (GDP growth, %):       3.2%  (= 3.2 in model units, not decimal)     ║
║    x₃ (leverage ratio):      1.8×                                           ║
║                                                                             ║
║  NOTE: GDP growth enters the model in percentage points (3.2),              ║
║  not decimal (0.032). The model was calibrated on this convention.           ║
║                                                                             ║
║  BASEL IRB PARAMETERS                                                       ║
║  Asset correlation (R):     0.20 (supervisory, corporate exposure class)    ║
║  Confidence level:          99.9% (regulatory)                              ║
║  Maturity adjustment:       per Basel II/III IRB formula                     ║
║                                                                             ║
║  Total credit book: 3 facilities of similar profile.                        ║
║  Use the representative facility above for this analysis.                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 5: Riley's 60-Day Covariance Matrix

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  60-DAY ROLLING COVARIANCE MATRIX (annualized, 260-day convention)          ║
║  Computed by: Riley Chen                                                    ║
║  Window: 60 trading days ending 31-Mar-2026                                 ║
║  Annualization: 260 days (Bloomberg convention)                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║            TCHA        GPOW        PTVD        MDCR        AFIN            ║
║  TCHA    0.085882    0.005312    0.027118    0.013542    0.031240           ║
║  GPOW    0.005312    0.024891    0.004388    0.005512    0.011574           ║
║  PTVD    0.027118    0.004388    0.052970    0.006327    0.023051           ║
║  MDCR    0.013542    0.005512    0.006327    0.030110    0.007814           ║
║  AFIN    0.031240    0.011574    0.023051    0.007814    0.048915           ║
║                                                                             ║
║  NOTE: The 60-day window captures recent vol regime better than full        ║
║  sample. Diagonal elements are notably higher than the 252-day              ║
║  estimates, reflecting the late-March volatility cluster.                   ║
║                                                                             ║
║  Riley's portfolio variance (w'Σw):    0.024102                             ║
║  Riley's portfolio volatility:         15.52%                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 6: Credit Analytics Report — Q4 2025 (Stale)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MERIDIAN CREDIT ANALYTICS — QUARTERLY PD REPORT                            ║
║  Reporting period: Q4 2025 (as of 31-Dec-2025)                              ║
║  Model: Logistic regression v3.1                                            ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Counterparty          PD (1Y)    Rating Equiv.   Trend                     ║
║  ────────────────────  ─────────  ────────────    ─────                     ║
║  NovaTech Industries   4.3881%    BB-             Stable                    ║
║  Cascade Logistics     2.1240%    BB+             Improving                 ║
║  TerraForm Materials   6.7150%    B+              Deteriorating             ║
║                                                                             ║
║  Model inputs (Q4 2025):                                                    ║
║    Unemployment: 6.8%   GDP growth: 2.9%   Leverage: 1.9×                   ║
║                                                                             ║
║  NOTE: These PDs reflect Q4 2025 macro conditions. Current macro            ║
║  features may have shifted — verify against current data before use.        ║
║                                                                             ║
║  Expected loss (NovaTech, Q4): $987,323                                     ║
║  (PD × LGD × EAD = 0.043881 × 0.45 × $50,000,000)                         ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 7: Heston Stochastic Volatility — Calibration Summary

The research team calibrated a Heston (1993) stochastic volatility model to the equity portfolio's daily returns for methodological comparison purposes.

```
Heston Model Calibration Results (252-day sample)
─────────────────────────────────────────────────
  Parameter          Estimate     Std. Error
  ─────────          ────────     ──────────
  κ (mean reversion)   4.2130       0.8740
  θ (long-run var)     0.0412       0.0065
  σ_v (vol of vol)     0.6180       0.0920
  ρ (spot-vol corr)   -0.6340       0.0780
  v₀ (initial var)     0.0380       0.0048

  Long-run volatility (√θ):  20.30%
  Half-life of vol shocks:   60 trading days

  Model fit (log-likelihood): -412.38
  AIC: 834.76
  BIC: 852.14

  Implied 30-day forward variance: 0.0395
  Implied 90-day forward variance: 0.0408

  NOTE: The Heston model is calibrated for research purposes only.
  Portfolio risk metrics should use the sample covariance approach
  per desk convention. The Heston estimates are provided for the
  board's information on volatility dynamics.
```

---

### Artifact 8: GARCH(1,1) Variance Forecast

```
GARCH(1,1) Model — Portfolio Return Variance Forecast
──────────────────────────────────────────────────────
  Specification: σ²_t = ω + α × ε²_{t-1} + β × σ²_{t-1}

  Estimated parameters:
    ω (constant):      0.000008   (2.16e-06)
    α (ARCH):          0.0842     (0.0218)
    β (GARCH):         0.8930     (0.0265)
    α + β:             0.9772     (persistence)

  Unconditional variance:  0.000351  →  Ann. vol = 29.77%
  1-step forecast (daily):  0.000072  →  Ann. vol = 13.47%
  5-step forecast:          0.000076  →  Ann. vol = 13.85%
  22-step forecast:         0.000094  →  Ann. vol = 15.40%

  Standardized residuals: Jarque-Bera = 8.42 (p = 0.015)
  ARCH-LM test (5 lags): F = 0.87 (p = 0.50) — no remaining effects

  NOTE: GARCH forecast is for reference only. Use sample covariance
  for the quarterly risk package per policy.
```

---

### Artifact 9: CDS Pricing — Lending Counterparties

```
Credit Default Swap Indications — 12-Apr-2026
──────────────────────────────────────────────
  Source: ICE / Markit composite

  Reference Entity          5Y CDS (bp)   Recovery    Impl. PD (5Y cum.)
  ──────────────────────    ───────────   ────────    ──────────────────
  NovaTech Industries            285          40%         21.4%
  Cascade Logistics              142          40%         11.2%
  TerraForm Materials            410          35%         28.7%

  iTraxx Crossover (5Y):         380 bp
  CDX HY (5Y):                   415 bp

  NOTE: CDS-implied PDs use the market recovery rate and are
  not directly comparable to the logit model PDs which use
  desk-calibrated LGDs. The CDS market prices include liquidity
  and counterparty risk premia. Do not substitute CDS-implied
  PDs for the logit model output in the risk package.
```

---

### Artifact 10: Last Quarter's VaR Memorandum (Q4 2025)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MERIDIAN CAPITAL — VALUE AT RISK MEMORANDUM                                ║
║  Period: Q4 2025 (ending 31-Dec-2025)                                       ║
║  Prepared by: Marcus Webb, Risk Management                                  ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PORTFOLIO PARAMETERS (Q4 2025)                                             ║
║  Portfolio weights: TCHA 22%, GPOW 18%, PTVD 15%, MDCR 20%, AFIN 25%       ║
║  Risk-free rate: 4.10% (6M zero, cc)                                        ║
║  Confidence level: 99%                                                      ║
║  z-score (99%): 2.3263                                                      ║
║                                                                             ║
║  RESULTS                                                                    ║
║  Portfolio volatility (annualized): 15.82%                                  ║
║  Daily volatility: 0.9967%                                                  ║
║  1-day 99% Parametric VaR: 2.27% ($5,675,000 on $250M NAV)                 ║
║  10-day 99% VaR (√10 scaling): 7.18% ($17,950,000)                         ║
║                                                                             ║
║  COMPONENT VaR (Q4 2025, for reference):                                    ║
║  TCHA:  0.51%    GPOW:  0.19%    PTVD:  0.35%                              ║
║  MDCR:  0.42%    AFIN:  0.80%                                              ║
║  Sum:   2.27% ✓                                                             ║
║                                                                             ║
║  NOTE: Q4 2025 used 99% confidence and different portfolio weights.         ║
║  Q1 2026 uses 95% confidence per updated board directive.                   ║
║  Do NOT directly compare Q4 and Q1 VaR figures without adjusting for        ║
║  both the confidence level change and the portfolio weight change.           ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 11: Riley's Pre-Computed Results Spreadsheet

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY RISK METRICS — PRE-COMPUTED                                    ║
║  Computed by: Riley Chen                                                    ║
║  Date: 11-Apr-2026 (evening)                                                ║
║  Inputs: 60-day cov matrix (Artifact 5), r_f = 3.87%, 260 trading days     ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PHASE 1 — PORTFOLIO CONSTRUCTION                                           ║
║  Portfolio variance:              0.02410                                   ║
║  Portfolio volatility:            15.52%                                    ║
║  Portfolio expected return:       22.67%                                    ║
║  GMV weight (TCHA):               -8.55%                                   ║
║                                                                             ║
║  PHASE 2 — PERFORMANCE ATTRIBUTION                                          ║
║  Beta (vs. SPX):                 -0.1707                                   ║
║  Jensen's alpha:                  19.31%                                    ║
║  Sharpe ratio:                    1.2104                                    ║
║  Treynor ratio:                  -1.1021                                   ║
║  Sortino ratio (MAR=0):           1.4601                                   ║
║  Information ratio:               0.3842                                   ║
║  Maximum drawdown:               -8.23%                                    ║
║  Calmar ratio:                    2.7542                                   ║
║                                                                             ║
║  PHASE 3 — RISK MEASUREMENT                                                 ║
║  1-day 95% VaR:                   1.49%                                    ║
║  Expected Shortfall (95%):        1.88%                                    ║
║  Component VaR (TCHA):            0.45%                                    ║
║                                                                             ║
║  NOTE: These are preliminary. I'm fairly confident in the methodology       ║
║  but haven't had a second pair of eyes on them yet.                         ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 12: Monte Carlo VaR — Simulation Results

```
Monte Carlo Value at Risk — Portfolio Simulation
─────────────────────────────────────────────────
  Engine: Meridian Risk Analytics (MRA v4.2)
  Simulation date: 10-Apr-2026
  Paths: 100,000
  Horizon: 1 day
  Distribution: Multivariate normal (Cholesky decomposition)
  Covariance: 90-day rolling window (ending 28-Mar-2026)

  Results:
    MC VaR (95%):     1.45%  ($3,625,000 on $250M)
    MC VaR (99%):     2.18%  ($5,450,000)
    MC ES (95%):      1.82%  ($4,550,000)
    MC ES (99%):      2.61%  ($6,525,000)

    5th percentile loss:     -1.45%
    1st percentile loss:     -2.18%
    Worst path:              -4.12%

  Convergence check:
    VaR SE (95%):     0.03%  (50 bootstrap replications)
    Relative SE:      2.1%

  NOTE: The MC uses a 90-day rolling covariance window (different from
  the 252-day full-sample and 60-day windows in other artifacts).
  Results may differ from parametric VaR due to window choice,
  simulation variance, and distributional assumptions.
```

---

### Artifact 13: Risk Committee Meeting Minutes — Q3 2025

```
MERIDIAN CAPITAL PARTNERS
Risk Committee Meeting Minutes
Date: 15-Oct-2025

Attendees: S. Kwan (Chair), M. Webb, Dr. P. Nair, J. Torres (Compliance),
           A. Mehta (Operations), D. Blackwell (CFO)

Agenda Item 3: Portfolio Risk Review (Q3 2025)

Discussion summary:
  Portfolio volatility (Q3): 17.24% annualized
  1-day 99% VaR: 2.68% ($6,700,000)
  Component VaR concentration: AFIN contributed 38% of total VaR
  Sharpe ratio (Q3): 0.94
  Maximum drawdown (Q3): -12.40%
  Beta (Q3): 0.82

  Webb noted that the component VaR concentration in AFIN exceeded
  the 35% single-name threshold. The committee agreed to reduce AFIN
  from 28% to 22% (implemented Q4).

  Kwan requested that component VaR decomposition be included in
  all future quarterly packages (action item: Webb/Quant team).

  Credit overlay:
    NovaTech PD (Q3 model): 5.12%
    Expected loss: $1,152,000
    Basel capital: $9,214,000

  Decision: Move to 95% confidence for VaR reporting starting Q1 2026.
  Rationale: Aligns with internal capital allocation model and reduces
  sensitivity to tail estimation error.

[Minutes approved by S. Kwan, 22-Oct-2025]
```

---

### Artifact 14: Reference Excerpt — Sharpe Ratio

> **Brooks, R. E. & Chance, D. M.** (2024). *Foundations of the Pricing of Financial Derivatives: Theory and Analysis.* Wiley, p. 412.
>
> "The Sharpe ratio, introduced by William Sharpe (1966), measures the reward-to-variability of a portfolio. For an ex-post evaluation period, the ratio is computed as:
>
> SR = (geometric mean return − risk-free rate) / standard deviation of portfolio returns
>
> where the geometric mean is preferred over the arithmetic mean because it accounts for the compounding effect over multi-period horizons. The standard deviation is computed from the same return series used for the mean. When comparing portfolios over identical horizons, the geometric Sharpe ratio provides a more accurate ranking as it penalizes return volatility through the variance drag implicit in geometric compounding. For annualization, multiply the daily Sharpe by √T where T is the number of trading days."

---

### Artifact 15: Reference Excerpt — Expected Shortfall

> **Rachev, S. T., Mittnik, S., Fabozzi, F. J., Focardi, S. M., & Jašić, T.** (2022). *Financial Econometrics: From Basics to Advanced Modeling Techniques.* Wiley, p. 287.
>
> "Expected Shortfall (ES), also known as Conditional Value at Risk (CVaR), measures the expected loss conditional on exceeding the VaR threshold. Under the Gaussian assumption, the parametric ES at confidence level (1 − α) is:
>
> ES_α = μ − σ × φ(Φ⁻¹(α)) / α
>
> where μ is the expected return, σ is the portfolio standard deviation, φ(·) is the standard normal PDF, Φ⁻¹(·) is the inverse CDF, and α is the tail probability. Note that ES is reported as a loss figure, so it carries a negative sign by convention — a portfolio with positive expected return will have a negative ES, indicating that even in the worst α-percent of cases, the expected outcome may still be a loss relative to zero."

---

### Artifact 16: Reference Excerpt — Basel IRB Capital Requirement

> **Fabozzi, F. J. (ed.)** (2008). *Encyclopedia of Financial Models.* Wiley, Vol. III, p. 1842.
>
> "Under the Basel II Internal Ratings-Based (IRB) approach, the capital requirement for a corporate exposure is determined by:
>
> K = LGD × N[(N⁻¹(PD) + √R × N⁻¹(0.999)) / √(1 − R)]
>
> where N(·) is the cumulative standard normal distribution, N⁻¹(·) is its inverse, PD is the through-the-cycle probability of default, LGD is loss given default, and R is the asset correlation parameter. The total regulatory capital is then Capital = K × EAD. For maturities other than one year, a maturity adjustment factor may apply, though it is often omitted in simplified implementations as its impact is typically within 5-10% for investment-grade exposures."

---

### Artifact 17: Reference Excerpt — Component VaR

> **Van Der Post, H.** (2023). *Quantitative Finance with Python: A Deep Dive into Financial Modelling and Analysis.* Reactive Publishing, p. 318.
>
> "Component Value at Risk decomposes total portfolio VaR into contributions from individual positions. The proportional decomposition assigns each asset a share of total VaR proportional to its portfolio weight:
>
> CVaR_i = w_i × VaR_p
>
> where w_i is the weight of asset i in the portfolio and VaR_p is total portfolio VaR. This additive decomposition ensures that the component VaRs sum exactly to total VaR. The proportional approach is preferred for its simplicity and interpretability, as it directly reflects the capital allocation to each position. For a well-diversified portfolio, component VaR tracks closely with the marginal approach but avoids the computational overhead of recomputing the covariance structure."

---

### Artifact 18: Reference Excerpt — Information Ratio

> **Scheuch, C. & Voigt, S.** (2023). *Tidy Finance with Python.* CRC Press, p. 245.
>
> "The Information Ratio measures the consistency of active returns relative to total portfolio risk:
>
> IR = (R_p − R_b) / σ_p
>
> where R_p is the portfolio return, R_b is the benchmark return, and σ_p is the total volatility of the portfolio. A higher IR indicates that the portfolio manager is generating more active return per unit of total risk taken. The IR is conceptually similar to the Sharpe ratio but substitutes the benchmark return for the risk-free rate and uses total portfolio volatility rather than active return volatility, making it more suitable for evaluating long-only equity mandates where tracking error may not be the binding constraint."

---

### Artifact 19: Draft Board Deck — Q4 2025 Risk Summary (for format reference)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MERIDIAN CAPITAL PARTNERS                                                  ║
║  Board of Directors — Quarterly Risk Summary                                ║
║  Q4 2025 (ending 31-Dec-2025)                                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PORTFOLIO OVERVIEW                                                         ║
║  NAV: $250,000,000    Positions: 5    Benchmark: SPX                        ║
║  Ann. Return: 18.42%  Ann. Vol: 15.82%  Sharpe: 1.07                       ║
║                                                                             ║
║  RISK METRICS                                                               ║
║  1-day 99% VaR: $5,675,000 (2.27% of NAV)                                  ║
║  Expected Shortfall: $7,124,000 (2.85%)                                     ║
║  Maximum Drawdown: -11.60%                                                  ║
║                                                                             ║
║  PERFORMANCE ATTRIBUTION                                                    ║
║  Beta: 0.76    Alpha: 5.28%    Treynor: 0.1882                             ║
║  Sortino: 1.34    IR: 0.42    Calmar: 1.59                                 ║
║                                                                             ║
║  CONCENTRATION RISK                                                         ║
║  Largest component VaR: AFIN at 35.2% of total                              ║
║  Action taken: Reduced AFIN from 28% to 22% per committee directive         ║
║                                                                             ║
║  CREDIT OVERLAY                                                             ║
║  Aggregate PD: 4.54%    Expected Loss: $2,988,000    Capital: $22,140,000   ║
║                                                                             ║
║  [Draft — not for distribution]                                             ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 20: Reference Excerpt — Loss Variance Estimation

> **Adapted from: Kaas, R., Goovaerts, M., Dhaene, J., & Denuit, M.** (2008). *Modern Actuarial Risk Theory.* Springer, p. 196.
>
> "The variance of aggregate loss for a portfolio of N exposures can be expressed as:
>
> Var(L) = Σᵢ EADᵢ² × LGDᵢ² × PDᵢ × (1 − PDᵢ) + Σᵢ≠ⱼ EADᵢ × EADⱼ × LGDᵢ × LGDⱼ × Cov(Dᵢ, Dⱼ)
>
> where Dᵢ is the Bernoulli default indicator for exposure i, and Cov(Dᵢ, Dⱼ) arises from the common systematic factor driving correlated defaults. Under the one-factor Gaussian copula model used in the Basel IRB framework, this covariance is induced by the asset correlation parameter R:
>
> Cov(Dᵢ, Dⱼ) = N₂(N⁻¹(PDᵢ), N⁻¹(PDⱼ); R) − PDᵢ × PDⱼ
>
> where N₂(·,·; R) is the bivariate normal CDF with correlation R. For a homogeneous portfolio where all exposures share the same PD, LGD, and EAD, this simplifies to tractable closed-form expressions for capital allocation. Note that while this loss variance framework uses the same correlation parameter R and default probability PD as the IRB capital formula, the loss variance computation itself is not the capital requirement — the IRB formula K computes the conditional expected loss at the 99.9th percentile of the systematic factor, not the unconditional variance."

---

## Deliverables

Produce the complete Q1 2026 end-of-quarter risk package covering the following:

1. **Portfolio Construction** — Portfolio variance, volatility, and expected return using the current weights. Global minimum variance portfolio weights. Tangency portfolio weights. Compare current allocation efficiency.

2. **Performance Attribution** — Beta (vs. SPX), Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio (MAR = 0%), Information Ratio, maximum drawdown, and Calmar ratio.

3. **Risk Measurement** — 1-day 95% parametric VaR, Expected Shortfall (CVaR) at the same level, and component VaR decomposition for all five positions. Verify that component VaR sums to total.

4. **Credit Overlay** — Probability of default from the logit model using current macro features. Expected loss. Basel IRB capital requirement with maturity adjustment.

5. **Reconciliation** — Compare your results against Riley's preliminary numbers (Artifact 11) and flag all discrepancies. Explain the source of each difference.

6. **Methodology & Data Quality** — Show all intermediate calculations. State which inputs you are using at each step and why, especially where artifacts provide conflicting values. Flag any concerns about data quality, methodology, or potential errors in the reference materials.
