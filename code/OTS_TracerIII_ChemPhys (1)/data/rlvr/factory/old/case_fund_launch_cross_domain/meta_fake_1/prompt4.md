# Apex Capital Partners — Multi-Strategy Fund Launch Risk Book

You are the senior portfolio strategist at Apex Capital Partners. The following is a transcript of today's launch-day coordination session, with attached artifacts. Produce the deliverables requested in the final message.

---

## Project Transcript — 13 April 2026

---

**[07:30 — Apex Portfolio Desk Orchestrator]**

Good morning. We are assembling the launch-day risk book for Apex Capital Partners' multi-strategy fund. CIO James Torres has a final executive committee presentation at 14:00 today. All deliverables must be reviewed and finalized before then. The following team members are available for context and data hand-off:

- **James Torres** — CIO
- **Dr. Anika Patel** — Head of Quantitative Research
- **Sarah Blackwood** — Risk Officer
- **Elena Vasquez** — Compliance Officer

A senior portfolio strategist is joining the project now to produce the final risk book. All prior work product and supporting data are attached below as numbered artifacts.

---

**[07:45 — James Torres, CIO]**

Team, the board approved our multi-strategy fund at $500 million initial AUM. We launch tomorrow at market open. I need a comprehensive risk book covering five areas: portfolio construction including Black-Litterman tilts, full performance attribution, a protective put overlay, the fixed income sleeve, and the credit overlay with Basel IRB and Merton analysis.

Dr. Patel set up the Black-Litterman framework. Sarah has the credit and derivatives parameters. I need someone to take all of this, verify every calculation, and produce the final deliverable.

The board specifically asked for per-position risk contribution after last quarter's concentration discussion. They also want to see the Black-Litterman posterior weights compared against our current allocation. Do not cut corners — this book goes also to our lead investor at 14:00 sharp.

---

**[08:00 — Dr. Anika Patel, Head of Quantitative Research]**

I've structured the Black-Litterman framework for the equity sleeve. The investment committee finalized two relative views last Friday:

- **View 1:** AlphaCore Tech will outperform ClearView Health by 300 basis points over the next year. Our conviction is moderate — omega set at 4 basis points of variance.
- **View 2:** DeltaShield Financials will outperform FrontLine Industrials by 200 basis points. Same confidence level.

The full parameterization is in **Artifact 4** — tau, view matrix, confidence matrix, and equilibrium assumptions. I used equal market-cap weights for the prior since we don't have reliable float-adjusted caps for these names. Compute the implied equilibrium returns using delta derived from the benchmark.

For the posterior, apply the standard BL update and report the tilted weights alongside the current allocation. The board will want to see how the views shift us.

For the BL implementation: the prior distribution uses the market equilibrium with equal weights across all six names. The risk aversion parameter delta should be derived from the benchmark — delta equals excess market return divided by market variance. Everything you need is in **Artifact 4**.

I'd also like a sensitivity analysis on tau if time permits. The standard tau = 0.05 reflects moderate confidence in the prior, but the board may ask how results change at tau = 0.025 or tau = 0.10.

---

**[08:30 — Sarah Blackwood, Risk Officer]**

Let me lay out what I need in each section.

**Phase 1 — Portfolio Construction:** Variance, volatility, expected return from the current weights (**Artifact 1**) using the full 252-day covariance matrix from **Artifact 2**. Market data and risk-free rate are in **Artifact 3**. Then the Black-Litterman posterior weights and the resulting portfolio metrics under the tilted allocation.

**Phase 2 — Performance Attribution:** Beta, Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio, Information Ratio, maximum drawdown, and Calmar ratio. Full suite — no shortcuts. Use the arithmetic mean for the Sharpe ratio and CAGR for the Calmar ratio. The Information Ratio denominator is tracking error — the standard deviation of active returns, not total portfolio volatility.

**Phase 3 — Derivatives Overlay:** Price a protective put on the index using Black-Scholes-Merton. Parameters are in **Artifact 5**. Use the portfolio volatility from Phase 1 as the implied vol input. The dividend yield for the SPX proxy is 1.80% continuously compounded — include it in the pricing as it's material for put-call parity. Also compute the Greeks: delta, gamma, vega, theta, rho. Verify via put-call parity.

**Phase 4 — Fixed Income Risk:** Yield to maturity on the corporate bond (**Artifact 6**), Macaulay duration, modified duration, convexity, and the dollar price change for a ±50bp rate shift. Modified duration is Macaulay duration divided by one plus the periodic yield — for a semi-annual bond, that's divided by (1 + y/2).

**Phase 5 — Credit Overlay:** Probability of default from the logit model, expected loss, and Basel IRB capital using the full Vasicek single-factor model with maturity adjustment. The Basel capital requirement uses the conditional default probability at the 99.9th percentile — it is NOT simply PD times LGD times EAD (that formula gives expected loss, not regulatory capital). Also run the Merton distance-to-default model for comparison. Parameters are in **Artifact 7**.

---

**[09:00 — Sarah Blackwood, Risk Officer]**

On the derivatives overlay — I want to be explicit. The protective put is on the index, not individual names. Include the dividend yield q = 1.80% per **Artifact 5** — we need put-call parity to hold exactly.

For the Merton model: compute distance to default and the implied PD. Asset value is $150 million, debt face is $75 million. Compare the Merton PD against the logit PD — the board likes to see both approaches side by side.

---

**[09:30 — Dr. Anika Patel, Head of Quantitative Research]**

For context on the Sortino ratio methodology, the reference from the original Sortino & van der Meer (1991) paper is in **Artifact 8**. The key point: downside deviation uses ALL observations in the averaging denominator, not just those below the MAR. Returns above the MAR contribute zero to the sum but are still counted. This prevents the ratio from being artificially inflated.

---

**[10:00 — James Torres, CIO]**

Status check. I need the portfolio construction and attribution sections by 11:30 for my pre-review with the CFO. The derivatives, fixed income, and credit sections can come by 13:00 but no later.

I want independent verification of every number. Last quarter's board presentation had a unit inconsistency in the credit section and it took us three meetings to restore credibility. No room for that this time.

---

**[10:30 — Elena Vasquez, Compliance Officer]**

Good morning, team. I was on a call with our external auditor, Hargreaves & Morton. They've flagged that the launch risk book must include IFRS 9 Expected Loss alongside the Basel IRB capital number. The auditor is reviewing our compliance package this afternoon.

For the NovaTech facility, our current credit metrics place it in Stage 1 under IFRS 9 — the PD is well below our 5% threshold. Stage 1 requires a 12-month EL:

EL = PD × LGD × EAD

The staging parameters are in **Artifact 9**.

---

**[10:45 — James Torres, CIO]**

Elena, thank you. Make sure the credit section addresses both frameworks — Basel IRB and IFRS 9. The auditor needs to see them side by side.

---

**[11:00 — Sarah Blackwood, Risk Officer]**

On the component risk contribution — use the Euler (marginal) decomposition: CRC_i = w_i × (Σw)_i / σ_p. This accounts for the full covariance structure. The component contributions must sum exactly to portfolio volatility.

Also on duration-convexity: for the ±50bp price sensitivity, use the second-order Taylor expansion:

ΔP / P ≈ −D_mod × Δy + ½ × C × (Δy)²

---

**[12:00 — James Torres, CIO]**

Our lead investor just called. He wants a preliminary risk summary by 13:00 — not the full book, but the key numbers. Portfolio vol, Sharpe, VaR, and the credit PD. Get me something I can read over the phone.

Final deadline is 14:00. No extensions. The executive committee, the lead investor, and the auditor are all expecting the completed risk book. Every number must be defensible.

---

**[12:30 — Apex Portfolio Desk Orchestrator]**

The senior portfolio strategist now has all available data, prior work product, and reference materials. All artifacts (1–9) are provided below.

**Assignment:** Produce the complete launch-day risk book covering all five phases specified by Sarah Blackwood and James Torres. Show all intermediate calculations and state which inputs you are using at each step.

---

## Artifacts

---

### Artifact 1: Position Blotter — Apex Equity Portfolio (as of COB 31-Mar-2026)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL PARTNERS — EQUITY PORTFOLIO                                   ║
║  Account: ACP-MS-CORE                        Reporting Date: 31-Mar-2026    ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Ticker  Name                    Sector         Weight    Market Value       ║
║  ──────  ──────────────────────  ───────────    ──────    ─────────────      ║
║  ACOR    AlphaCore Tech          Technology      22.00%    $110,000,000      ║
║  BRKE    Bedrock Energy          Energy          12.00%     $60,000,000      ║
║  CVHC    ClearView Health        Healthcare      20.00%    $100,000,000      ║
║  DSHD    DeltaShield Fin         Financials      18.00%     $90,000,000      ║
║  ECGD    EcoGrid Utils           Utilities       10.00%     $50,000,000      ║
║  FRLN    FrontLine Indus         Industrials     18.00%     $90,000,000      ║
║  ──────  ──────────────────────  ───────────    ──────    ─────────────      ║
║  TOTAL                                          100.00%   $500,000,000       ║
║                                                                             ║
║  Benchmark: S&P 500 Composite Index (SPX proxy)                             ║
║  Inception: 01-Apr-2025          Rebalance: Quarterly                       ║
║  NAV source: Apex Fund Administration                                       ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 2: Return History — Summary Statistics (252 Trading Days Ending 31-Mar-2026)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX EQUITY PORTFOLIO — RETURN SUMMARY STATISTICS                          ║
║  Sample: 252 trading days (02-Apr-2025 through 31-Mar-2026)                 ║
║  Source: Apex Portfolio Analytics / Bloomberg                                ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  ANNUALIZED STATISTICS (from daily simple returns, 252-day annualization)   ║
║                                                                             ║
║  Ticker   Ann. Mean    Ann. Vol    Skewness   Excess Kurt.   Daily Obs.     ║
║  ──────   ─────────    ────────    ────────   ────────────   ──────────     ║
║  ACOR      18.4200%    23.1400%      -0.38         1.74          252        ║
║  BRKE       7.2300%    18.4700%       0.15         0.42          252        ║
║  CVHC      21.5600%    16.9200%       0.21         0.61          252        ║
║  DSHD      15.3400%    19.5600%      -0.29         1.12          252        ║
║  ECGD       5.1200%    11.4500%       0.08         0.27          252        ║
║  FRLN      12.6700%    16.7800%      -0.17         0.83          252        ║
║                                                                             ║
║  DOWNSIDE STATISTICS                                                        ║
║  Downside deviation (MAR = 0%, annualized): 9.0371%                         ║
║  CAGR (geometric, 252d): 14.1147%                                           ║
║                                                                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  CORRELATION MATRIX (daily returns, full 252-day sample)                    ║
║                                                                             ║
║           ACOR      BRKE      CVHC      DSHD      ECGD      FRLN          ║
║  ACOR    1.0000    0.3212    0.2145    0.4023    0.0891    0.2867          ║
║  BRKE    0.3212    1.0000    0.1534    0.2576    0.1867    0.3623          ║
║  CVHC    0.2145    0.1534    1.0000    0.1789    0.1512    0.1456          ║
║  DSHD    0.4023    0.2576    0.1789    1.0000    0.2045    0.3289          ║
║  ECGD    0.0891    0.1867    0.1512    0.2045    1.0000    0.1478          ║
║  FRLN    0.2867    0.3623    0.1456    0.3289    0.1478    1.0000          ║
║                                                                             ║
║  ANNUALIZED COVARIANCE MATRIX (Σ = diag(σ) × ρ × diag(σ), 252d)           ║
║                                                                             ║
║            ACOR        BRKE        CVHC        DSHD        ECGD        FRLN║
║  ACOR    0.053546    0.013729    0.008398    0.018209    0.002361    0.011133║
║  BRKE    0.013729    0.034114    0.004794    0.009306    0.003948    0.011229║
║  CVHC    0.008398    0.004794    0.028629    0.005919    0.002929    0.004134║
║  DSHD    0.018209    0.009306    0.005919    0.038259    0.004580    0.010792║
║  ECGD    0.002361    0.003948    0.002929    0.004580    0.013110    0.002839║
║  FRLN    0.011133    0.011229    0.004134    0.010792    0.002839    0.028157║
║                                                                             ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 3: Market Data & Benchmark Parameters

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  MARKET DATA — LAUNCH-DAY RISK BOOK INPUTS                                 ║
║  Source: Apex Risk / Bloomberg / Treasury Desk                              ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  BENCHMARK                                                                  ║
║  S&P 500 proxy annualized return (trailing 252d):     12.15%               ║
║  S&P 500 proxy annualized volatility:                 15.20%               ║
║                                                                             ║
║  RISK-FREE RATE (EQUITY ANALYTICS)                                          ║
║  6-month zero (continuously compounded):              3.85%                ║
║  6-month zero (semi-annual bond equivalent):          3.92%                ║
║                                                                             ║
║  DERIVATIVES DESK RATE (SOFR-BASED)                                         ║
║  6-month SOFR (continuously compounded):              4.25%                ║
║  NOTE: Derivatives pricing uses the SOFR rate per collateral convention.   ║
║  Equity portfolio analytics use the Treasury zero rate above.              ║
║                                                                             ║
║  SORTINO PARAMETERS                                                         ║
║  Minimum acceptable return (MAR):                     0.00%                ║
║                                                                             ║
║  ANNUALIZATION                                                              ║
║  Trading days per year (desk standard):               252                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 4: Black-Litterman View Matrix

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  BLACK-LITTERMAN FRAMEWORK — APEX EQUITY PORTFOLIO                          ║
║  Prepared by: Dr. Anika Patel, Quantitative Research                        ║
║  Date: 12-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PRIOR DISTRIBUTION                                                         ║
║  Scaling parameter (τ):           0.05                                      ║
║  Equilibrium weights (w_eq):      [1/6, 1/6, 1/6, 1/6, 1/6, 1/6]          ║
║  Risk aversion (δ):               δ = (R_m − R_f) / σ²_m                   ║
║  Implied equilibrium returns:     π = δ × Σ × w_eq                         ║
║                                                                             ║
║  VIEW MATRIX (P)                                                            ║
║  View 1: ACOR vs CVHC            [ 1,  0, -1,  0,  0,  0]                 ║
║  View 2: DSHD vs FRLN            [ 0,  0,  0,  1,  0, -1]                 ║
║                                                                             ║
║  VIEW RETURNS (Q)                                                           ║
║  q₁: 3.00%  (ACOR outperforms CVHC by 300bp)                               ║
║  q₂: 2.00%  (DSHD outperforms FRLN by 200bp)                               ║
║                                                                             ║
║  VIEW CONFIDENCE (Ω = diagonal)                                             ║
║  Ω₁₁: 0.0004                                                               ║
║  Ω₂₂: 0.0004                                                               ║
║                                                                             ║
║  BLACK-LITTERMAN POSTERIOR                                                   ║
║  μ_BL = [(τΣ)⁻¹ + P'Ω⁻¹P]⁻¹ × [(τΣ)⁻¹π + P'Ω⁻¹Q]                      ║
║  w_BL = (δΣ)⁻¹ × μ_BL  (unconstrained)                                    ║
║                                                                             ║
║  NOTE: Use the 252-day covariance matrix (Artifact 2) as Σ.                ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 5: Options Overlay Parameters — Protective Put

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  DERIVATIVES OVERLAY — PROTECTIVE PUT PARAMETERS                            ║
║  Index: SPX proxy (rebased to 100)                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Spot (S):                        100                                       ║
║  Strike (K):                      95  (5% OTM)                              ║
║  Time to expiration (T):          0.5 years                                 ║
║  Risk-free rate (r):              4.25% (cc, SOFR per derivatives desk)     ║
║  Dividend yield (q):              1.80% (cc, SPX proxy)                     ║
║  Implied volatility (σ):          Use portfolio volatility from Phase 1     ║
║                                                                             ║
║  REQUIRED OUTPUT                                                            ║
║  Put premium (P), Delta (Δ), Gamma (Γ), Vega (ν), Theta (Θ), Rho (ρ)     ║
║  Cost of overlay as % of NAV                                                ║
║                                                                             ║
║  NOTE: Report Greeks per unit and scaled to portfolio notional.             ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 6: Corporate Bond — Fixed Income Sleeve

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL — FIXED INCOME SLEEVE                                         ║
║  Issue: NovaTech Industries Senior Secured Note                             ║
║  As of: 31-Mar-2026                                                         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Par (Face) value:                $1,000                                    ║
║  Coupon rate:                     5.50% (semi-annual)                       ║
║  Maturity:                        7 years from settlement                   ║
║  Market price:                    $1,023.45                                 ║
║  Day count:                       30/360                                    ║
║                                                                             ║
║  REQUIRED OUTPUT                                                            ║
║  Yield to maturity (YTM), Macaulay duration, Modified duration,            ║
║  Convexity, Dollar price change for ±50bp parallel shift.                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 7: Credit Book — Representative Facility

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL — CREDIT LENDING OVERLAY                                      ║
║  Representative Facility: NovaTech Industries Term Loan                     ║
║  As of: 31-Mar-2026                                                         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  EXPOSURE                                                                   ║
║  Facility type:             Senior secured term loan                        ║
║  Exposure at Default (EAD): $75,000,000                                     ║
║  Original maturity:         3.0 years                                       ║
║  Loss Given Default (LGD):  40% (desk calibration, secured senior)          ║
║                                                                             ║
║  PD MODEL: LOGISTIC REGRESSION                                              ║
║  Model: PD = 1 / (1 + exp(−X'β))                                           ║
║                                                                             ║
║  Coefficients (β):                                                          ║
║    β₀ (intercept):          -3.20                                           ║
║    β₁ (unemployment):        0.65                                           ║
║    β₂ (GDP growth):         -0.25                                           ║
║    β₃ (leverage ratio):      0.18                                           ║
║                                                                             ║
║  Current macro features (X):                                                ║
║    x₀ (intercept):           1.0                                            ║
║    x₁ (unemployment, %):     5.8%  (= 0.058)                               ║
║    x₂ (GDP growth, %):       2.8%  (= 2.8 in model units, not decimal)     ║
║    x₃ (leverage ratio):      2.1×                                           ║
║                                                                             ║
║  NOTE: GDP growth enters the model in percentage points (2.8),              ║
║  not decimal (0.028). The model was calibrated on this convention.           ║
║                                                                             ║
║  BASEL IRB PARAMETERS                                                       ║
║  Asset correlation (R):     0.18 (supervisory, corporate exposure class)    ║
║  Confidence level:          99.9% (regulatory)                              ║
║  Maturity (M):              3.0 years                                       ║
║  Maturity adjustment:       per Basel II/III IRB formula                     ║
║                                                                             ║
║  MERTON MODEL PARAMETERS                                                    ║
║  Asset value (V):           $150,000,000                                    ║
║  Debt face (D):             $75,000,000                                     ║
║  Asset volatility (σ_V):    25%                                             ║
║  Asset drift (μ):           8%                                              ║
║  Horizon (T):               1 year                                          ║
║                                                                             ║
║  Total credit book: 3 facilities of similar profile.                        ║
║  Use the representative facility above for this analysis.                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 8: Reference Excerpt — Sortino Ratio

> **Sortino, F. A. & van der Meer, R.** (1991). "Downside risk." *Journal of Portfolio Management,* 17(4), 27–31.
>
> "The Sortino ratio replaces the standard deviation denominator of the Sharpe ratio with the downside deviation, computed as:
>
> σ_d = √(E[min(R − MAR, 0)²])
>
> where MAR is the minimum acceptable return and the expectation is taken over all observations in the sample period — not only those below the MAR. This is a critical distinction: the downside deviation uses the full sample size T in the denominator, not the count of negative deviations. A return that exceeds the MAR contributes zero to the sum but is still counted in the averaging. The Sortino ratio is then:
>
> Sortino = (R_p − MAR) / σ_d
>
> The use of all observations prevents the ratio from being artificially inflated in periods where few returns fall below the MAR."

---

### Artifact 9: IFRS 9 Parameters — NovaTech Facility

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  IFRS 9 EXPECTED LOSS — NOVATECH INDUSTRIES                                ║
║  Prepared by: Elena Vasquez, Compliance                                     ║
║  Date: 13-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  STAGING                                                                    ║
║  Classification:                  Stage 1 (12-month EL)                     ║
║  Criterion:                       PD < 5.0% threshold                       ║
║                                                                             ║
║  EL FORMULA                                                                 ║
║  EL = PD × LGD × EAD                                                       ║
║                                                                             ║
║  PARAMETERS                                                                 ║
║  PD (12-month):                   Per logit model (Artifact 7)              ║
║  LGD:                             40%                                       ║
║  EAD:                             $75,000,000                               ║
║                                                                             ║
║  NOTE: IFRS 9 Stage 1 EL uses the same PD, LGD, and EAD as the            ║
║  Basel calculation. This alignment simplifies the auditor's                 ║
║  reconciliation.                                                            ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

## Deliverables

Produce the complete launch-day risk book covering the following five phases:

1. **Portfolio Construction** — Portfolio variance, volatility, and expected return using the current weights and the 252-day covariance matrix. Black-Litterman posterior expected returns and weights. Compare current vs. BL-tilted allocation. Report per-position component risk contributions using the Euler (marginal) decomposition.

2. **Performance Attribution** — Beta (vs. SPX), Jensen's alpha, Sharpe ratio (arithmetic mean), Treynor ratio, Sortino ratio (MAR = 0%), Information Ratio (tracking error denominator), maximum drawdown, and Calmar ratio (CAGR numerator).

3. **Derivatives Overlay** — Price a protective put using Black-Scholes-Merton with parameters from Artifact 5. Include the dividend yield q = 1.80%. Report all Greeks. Verify via put-call parity.

4. **Fixed Income Risk** — Yield to maturity, Macaulay duration, modified duration (= Macaulay / (1 + y/m)), convexity, and dollar price change for ±50bp parallel shift on the NovaTech corporate bond.

5. **Credit Overlay** — Probability of default from the logit model using current macro features (Artifact 7). IFRS 9 Stage 1 EL. Basel IRB capital requirement using the Vasicek single-factor model with maturity adjustment. Merton distance-to-default and implied PD.

Show all intermediate calculations. State which inputs you are using at each step.




  "prompt":"Look at the emails from April 13 and the conversation there and the documents here and come up with these deliverables: a complete launch-day risk book covering the following five phases:\nPortfolio Construction— Portfolio variance, volatility, and expected return using the current weights + the 252-day covariance matrix. Black-Litterman posterior expected returns and weights. Compare current vs. BL-tilted allocation. Report per-position component risk contributions using the Euler (marginal) decomposition.\nPerformance Attribution— Beta (vs. SPX), Jensen's alpha, Sharpe ratio (arithmetic mean), Treynor ratio, Sortino ratio (MAR = 0%), Information Ratio (tracking error denominator), maximum drawdown, and Calmar ratio (CAGR numerator).\nDerivatives Overlay: Price a protective put using Black-Scholes-Merton. Include the dividend yield q = 1.80%. Report all Greeks. Verify via put-call parity.\nFixed Income Risk — Yield to maturity, Macaulay duration, modified duration (= Macaulay / (1 + y/m)), convexity, and dollar price change for ±50bp parallel shift on the NovaTech corporate bond.\nCredit Overlay— Probability of default from the logit model using current macro features (use attached data). IFRS 9 Stage 1 EL. Basel IRB capital requirement using the Vasicek single-factor model with maturity adjustment. Merton distance-to-default and implied PD.\n\nI need you to show all intermediate calculations and tell me which inputs you are using at each step so I can show my work.",
