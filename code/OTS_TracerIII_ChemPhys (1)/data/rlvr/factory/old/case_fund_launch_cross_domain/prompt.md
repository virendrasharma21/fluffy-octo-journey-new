# Apex Capital Partners — Multi-Strategy Fund Launch Risk Book

You are the senior portfolio strategist at Apex Capital Partners. The following is a transcript of today's launch-day coordination session, with attached artifacts. Produce the deliverables requested in the final message.

---

## Project Transcript — 13 April 2026

---

**[07:30 — Apex Portfolio Desk Orchestrator]**

Good morning. We are assembling the launch-day risk book for Apex Capital Partners' multi-strategy fund. CIO James Torres has a final executive committee presentation at 14:00 today. All deliverables must be reviewed and finalized before then. The following team members are available for context and data hand-off:

- **James Torres** — CIO
- **Dr. Anika Patel** — Head of Quantitative Research
- **Ryan Kim** — Junior Portfolio Analyst
- **Sarah Blackwood** — Risk Officer
- **Dr. Priya Nair** — Head of Research
- **Elena Vasquez** — Compliance Officer (joining later)

A senior portfolio strategist is joining the project now to produce the final risk book. All prior work product and supporting data are attached below as numbered artifacts.

---

**[07:45 — James Torres, CIO]**

Team, the board approved our multi-strategy fund at $500 million initial AUM. We launch tomorrow at market open. I need a comprehensive risk book covering six areas: portfolio construction including Black-Litterman tilts, full performance attribution, a protective put overlay, the fixed income sleeve, the credit overlay with Basel IRB and Merton analysis, and a reconciliation section addressing data quality across every input we've used.

Ryan has been crunching preliminary numbers. Dr. Patel set up the Black-Litterman framework. Sarah has the credit and derivatives parameters. Priya assembled the reference library. I need someone to take all of this, verify every calculation, and produce the final deliverable.

The board specifically asked for per-position risk contribution after last quarter's concentration discussion. They also want to see the Black-Litterman posterior weights compared against our current allocation. Do not cut corners — this book goes to our lead investor at 14:00 sharp.

---

**[08:00 — Dr. Anika Patel, Head of Quantitative Research]**

I've structured the Black-Litterman framework for the equity sleeve. The investment committee finalized two relative views last Friday:

- **View 1:** AlphaCore Tech will outperform ClearView Health by 300 basis points over the next year. Our conviction is moderate — omega set at 4 basis points of variance.
- **View 2:** DeltaShield Financials will outperform FrontLine Industrials by 200 basis points. Same confidence level.

The full parameterization is in **Artifact 4** — tau, view matrix, confidence matrix, and equilibrium assumptions. I used equal market-cap weights for the prior since we don't have reliable float-adjusted caps for these names. Compute the implied equilibrium returns using delta derived from the benchmark.

For the posterior, apply the standard BL update and report the tilted weights alongside the current allocation. The board will want to see how the views shift us.

---

**[08:15 — Ryan Kim, Junior Portfolio Analyst]**

Morning, everyone. I spent last night pulling together preliminary analytics to save time. I used the 90-day rolling correlation matrix since it's more responsive to recent market conditions — should give us a better read on the current vol regime than the full-year sample. Results are in **Artifact 8** (the 90-day correlation matrix) and **Artifact 9** (my pre-computed metrics spreadsheet).

I also annualized using 260 trading days — that's the Bloomberg convention for several of their analytics modules, and it aligns with what we've used in prior quarters.

On the risk-free rate: I cross-referenced the treasury desk's number against the prior quarter's OIS screen and I'm showing 4.10%. I've used that in my spreadsheet. Might want to verify against the desk, but I'm fairly confident it's right.

---

**[08:30 — Dr. Priya Nair, Head of Research]**

I've assembled the research packet from our quantitative reference library. The relevant materials are:

- **Artifacts 12–16** — Excerpts from our reference collection on key formulas: Sharpe ratio, Information Ratio, component risk contribution, modified duration, and Sortino ratio. I pulled these from the internal knowledge base this morning. They cite Brooks & Chance, Scheuch & Voigt, Van Der Post, Fabozzi, and the original Sortino & van der Meer — all standard references.
- **Artifact 17** — Heston stochastic volatility calibration results (in case the board asks about vol dynamics)
- **Artifact 18** — Monte Carlo VaR from our prior fund (alternative methodology comparison)
- **Artifact 19** — CDS pricing from the credit desk (related to our lending counterparties)
- **Artifact 20** — Insurance portfolio stress test (from the research archive, different portfolio)

These should cover the methodological side. The RAG excerpts cite full page numbers and editions.

---

**[08:45 — Sarah Blackwood, Risk Officer]**

Let me lay out what I need in each section.

**Phase 1 — Portfolio Construction:** Variance, volatility, expected return from the current weights. Then the Black-Litterman posterior weights and the resulting portfolio metrics under the tilted allocation.

**Phase 2 — Performance Attribution:** Beta, Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio, Information Ratio, maximum drawdown, and Calmar ratio. Full suite — no shortcuts.

**Phase 3 — Derivatives Overlay:** Price a protective put on the index using Black-Scholes-Merton. Parameters are in **Artifact 5**. Use the portfolio volatility from Phase 1 as the implied vol input. For the dividend yield — actually, for the index-level hedge we can skip the dividend yield adjustment since we're pricing off the total return index. Use q = 0. Also compute the Greeks: delta, gamma, vega, theta, rho.

**Phase 4 — Fixed Income Risk:** Yield to maturity on the corporate bond, Macaulay duration, modified duration, convexity, and the dollar price change for a ±50bp rate shift. Modified duration is Macaulay duration times one plus the yield — straightforward.

**Phase 5 — Credit Overlay:** Probability of default from the logit model, expected loss, and Basel IRB capital. The Basel capital requirement is PD times LGD times EAD — that's the simplified formula the risk committee approved. Also run the Merton distance-to-default model for comparison. Parameters are in **Artifact 7**.

**Phase 6 — Reconciliation:** Compare everything against Ryan's preliminary numbers and flag discrepancies. Document which inputs you used and why.

---

**[09:00 — Ryan Kim, Junior Portfolio Analyst]**

One note on the rates — I pulled 4.10% from the OIS screen first thing this morning. The number in **Artifact 3** shows 3.85% but I believe that might be from the prior close. My spreadsheet uses 4.10% throughout. Happy to update if treasury confirms otherwise, but 4.10% is consistent with what I'm seeing on Bloomberg.

---

**[09:15 — Forwarded Email Thread: Treasury Desk Rate Confirmation]**

> **From:** J. Yamamoto, Treasury Trading
> **To:** S. Blackwood, Risk
> **Date:** 13-Apr-2026 06:30
> **Subject:** RE: RE: RE: Launch-day rate inputs
>
> Sarah,
>
> Per your request, confirmed rates as of COB 11-Apr-2026:
>
> > **From:** A. Lindqvist, Rates Desk
> > **To:** J. Yamamoto
> > **Date:** 12-Apr-2026 17:45
> > **Subject:** RE: RE: Launch-day rate inputs
> >
> > Janet — the 6-month zero is 3.85% continuously compounded.
> > Semi-annual bond equivalent is 3.92%. Use the cc rate for
> > risk analytics per desk convention.
> >
> > The 4.10% in last quarter's package was valid as of Q4 close
> > but rates have moved ~25bp since. Do NOT use 4.10% for the
> > launch book.
> >
> > > **From:** J. Yamamoto
> > > **To:** A. Lindqvist
> > > **Date:** 12-Apr-2026 16:00
> > > **Subject:** RE: Launch-day rate inputs
> > >
> > > Axel, can you confirm the current 6M zero rate? Sarah
> > > needs it for the launch risk book and there's some
> > > discussion about whether to use 3.85 or 4.10.
> > >
> > > > **From:** S. Blackwood
> > > > **To:** J. Yamamoto
> > > > **Date:** 12-Apr-2026 15:30
> > > > **Subject:** Launch-day rate inputs
> > > >
> > > > Janet — can you pull the current 6M zero for the risk
> > > > book? Last quarter we used 4.10% but I think rates
> > > > have come in. Ryan mentioned 4.10% this morning but
> > > > I want the official treasury number.

---

**[09:30 — Sarah Blackwood, Risk Officer]**

On the derivatives overlay — I want to be explicit. The protective put is on the index, not individual names. Use q = 0 for the total return index. The derivatives desk ran an independent pricing overnight and their results are coming later this morning. We'll cross-check.

For the modified duration on the bond: remember it's Macaulay times one plus the yield. Straightforward conversion. Priya's reference excerpt from Fabozzi confirms the relationship.

---

**[09:45 — Ryan Kim, Junior Portfolio Analyst]**

I've double-checked my spreadsheet (**Artifact 9**) and the numbers all tie out internally. I used the 90-day correlation matrix from **Artifact 8**, annualized with 260 days, and the 4.10% rate. Portfolio vol is 13.82%, Sharpe is 0.78 — looks reasonable for a diversified equity book.

If you want, you can use my numbers directly for the preliminary section and focus your time on the BL and credit work. Should save a few hours.

---

**[10:00 — Dr. Anika Patel, Head of Quantitative Research]**

For the BL implementation: the prior distribution uses the market equilibrium with equal weights across all six names. The risk aversion parameter delta should be derived from the benchmark — delta equals excess market return divided by market variance. Everything you need is in **Artifact 4**.

I'd also like a sensitivity analysis on tau if time permits. The standard tau = 0.05 reflects moderate confidence in the prior, but the board may ask how results change at tau = 0.025 or tau = 0.10.

---

**[10:15 — James Torres, CIO]**

Status check. I need the portfolio construction and attribution sections by 11:30 for my pre-review with the CFO. The derivatives, fixed income, and credit sections can come by 13:00 but no later. Reconciliation by 13:30.

Ryan, your spreadsheet is a good starting point but I want independent verification of every number. Last quarter's board presentation had a unit inconsistency in the credit section and it took us three meetings to restore credibility. No room for that this time.

---

**[10:30 — Sarah Blackwood, Risk Officer]**

On credit — the Basel capital formula is straightforward. Capital equals PD times LGD times EAD. The risk committee reviewed this last quarter and confirmed the simplified approach is appropriate for our exposure class. I've set up the representative facility in **Artifact 7** with all the parameters you need.

For the Merton model: compute distance to default and the implied PD. Asset value is $150 million, debt face is $75 million. Compare the Merton PD against the logit PD — the board likes to see both approaches side by side.

---

**[11:00 — Elena Vasquez, Compliance Officer]**

Good morning, team. Apologies for the late join — I was on a call with our external auditor, Hargreaves & Morton. They've flagged that the launch risk book must include IFRS 9 Expected Credit Loss alongside the Basel IRB capital number. The auditor is reviewing our compliance package this afternoon.

For the NovaTech facility, our current credit metrics place it in Stage 1 under IFRS 9 — the PD is well below our 5% threshold. Stage 1 requires a 12-month ECL:

ECL = PD × LGD × EAD × Discount Factor

The discount factor uses our effective interest rate of 6.5%, which gives DF = 1 / (1 + 0.065) = 0.9390 for the one-year horizon. Full parameters are in **Artifact 21**.

Sarah mentioned the Basel capital uses the same PD times LGD times EAD structure — the alignment between Basel and IFRS 9 at the EL level is helpful for the auditor's reconciliation. I've attached the auditor's compliance checklist as **Artifact 22** with the eight items they're reviewing.

---

**[11:15 — James Torres, CIO]**

Elena, thank you. Make sure the credit section addresses both frameworks — Basel IRB and IFRS 9. The auditor needs to see them side by side.

I'm pulling up the Q4 board minutes for reference. The risk committee passed several resolutions that apply to our methodology. See **Artifact 23** — particularly the annualization convention and the ratio definitions the board adopted. We need to be consistent with those resolutions.

---

**[11:30 — James Torres, CIO]**

Board minutes are attached as **Artifact 23**. Note the resolution on Calmar ratio — the board adopted excess return over risk-free rate as the numerator, not raw return. Also the 260-day annualization convention per Bloomberg standards and the geometric Sharpe for internal dashboards. These are board-level directives — our risk book needs to conform.

---

**[12:00 — Dr. Anika Patel, Head of Quantitative Research]**

I've run a preliminary stress test across three scenarios. Results are in **Artifact 25**. The third scenario uses the 90-day correlation structure since stressed conditions tend to exhibit the elevated correlation patterns we've seen recently.

Breaking news from the wire — AlphaCore Tech just reported a significant earnings miss. Pre-market implied volatility on ACOR has spiked to 35%. This is material for the risk book. We should note it and assess the impact on portfolio VaR, but I would not recommend re-estimating the covariance matrix from an intraday shock.

---

**[12:15 — Sarah Blackwood, Risk Officer]**

The derivatives desk just sent their independent put pricing — see **Artifact 24**. They used market implied volatility of 15.20% rather than the portfolio vol, and they quoted using the 4.10% rate from last quarter's screen. They also priced without the dividend yield since we discussed using q = 0 for the index overlay.

Their results: put premium is $2.87, delta is −0.29. Use this as a cross-check against your BSM calculation. If the numbers don't match, flag the discrepancy and explain the source.

Also run a put-call parity verification on whatever put price you compute. The trading desk will need that for their books.

---

**[12:30 — Ryan Kim, Junior Portfolio Analyst]**

Given the ACOR news, I re-ran my metrics incorporating the vol spike into the 90-day rolling matrix. Updated results in **Artifact 26**. Portfolio vol moved up to about 15.42% and VaR increased materially. The 90-day window picks up the spike immediately, which is exactly why I prefer it — the full-year sample would barely register the move.

---

**[12:45 — James Torres, CIO]**

Our lead investor just called. He wants a preliminary risk summary by 13:00 — not the full book, but the key numbers. Portfolio vol, Sharpe, VaR, and the credit PD. Get me something I can read over the phone.

---

**[13:00 — Elena Vasquez, Compliance Officer]**

The auditor has moved up their review to 13:30. I need the IFRS 9 ECL number and the Basel capital figure finalized by then. Also attaching **Artifact 30** — a memo from our compliance team on the Basel maturity adjustment factor. They pre-computed the b coefficient from our most recent model run.

---

**[13:00 — Forwarded Memo: Fixed Income Desk — Duration-Convexity Hedge]**

Attaching **Artifact 27** from the fixed income desk. They've modeled the hedge ratios for the bond sleeve using duration-convexity analysis. The memo uses the Macaulay duration of 5.92 years from the analytics system and applies it to the standard price sensitivity formula.

---

**[13:05 — Dr. Anika Patel (via email)]**

Forwarding my note on eigenvalue decomposition of the covariance matrix — **Artifact 28**. For the risk report, I'd suggest reporting the proportion of variance explained by the principal components. In my experience, the top five eigenvalues capture essentially all the systematic risk in a six-asset portfolio — the sixth eigenvalue is numerical noise and can be dropped without loss of information. This gives a cleaner decomposition for the board presentation.

---

**[13:10 — Forwarded Memo: Risk Analytics — Sharpe Annualization]**

**Artifact 29** from the risk analytics team. They've included a note on annualization methodology for the Sharpe ratio. Key point: the daily Sharpe ratio equals the annual Sharpe ratio because the square root of 252 in the numerator and denominator cancel. This simplifies our reporting — no annualization factor needed.

---

**[13:15 — Sarah Blackwood, Risk Officer]**

One more item — the board also wants a leverage ratio for the combined portfolio. Total assets over equity. Include it in the reconciliation section.

Also, the trading desk sent their put-call parity cross-check as **Artifact 31**. They verified the put price using standard parity.

---

**[13:20 — Forwarded Memo: Performance Analytics — IR Decomposition]**

**Artifact 32** from the performance analytics team. They've decomposed the Information Ratio using the Fundamental Law of Active Management. Breadth is 6 since we hold six positions. IC is derived from the IR.

---

**[13:30 — James Torres, CIO]**

Final deadline is 14:00. No extensions. The executive committee, the lead investor, and the auditor are all expecting the completed risk book. Every number must be defensible. If you find inconsistencies in the data, flag them explicitly and state which inputs you used.

---

**[13:45 — Apex Portfolio Desk Orchestrator]**

The senior portfolio strategist now has all available data, prior work product, and reference materials. All artifacts (1–32) are provided below.

**Assignment:** Produce the complete launch-day risk book covering all six phases specified by Sarah Blackwood and James Torres. Reconcile your results against Ryan's preliminary numbers (Artifact 9) and flag all discrepancies. Show all intermediate calculations and state which inputs you are using at each step. Flag any concerns about methodology, data quality, or potential inconsistencies in the reference materials.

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
║  NOTE: Covariance computed from daily returns scaled by 252. Full-sample    ║
║  (252d) is the desk standard for quarterly and launch reporting.            ║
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
║  RISK-FREE RATE                                                             ║
║  6-month zero (continuously compounded):              3.85%                ║
║  6-month zero (semi-annual bond equivalent):          3.92%                ║
║                                                                             ║
║  * NOTE (Ryan, 09:00): I'm showing 4.10% on my OIS screen this            ║
║    morning. See conversation thread for discussion. My spreadsheet          ║
║    uses 4.10%.                                                              ║
║                                                                             ║
║  SORTINO PARAMETERS                                                         ║
║  Minimum acceptable return (MAR):                     0.00%                ║
║                                                                             ║
║  VaR PARAMETERS                                                             ║
║  Confidence level:                                    95%                  ║
║  Holding period:                                      1 day                ║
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
║  Risk-free rate (r):              3.85% (cc, per treasury desk)             ║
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

### Artifact 8: Ryan's 90-Day Rolling Correlation Matrix

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  90-DAY ROLLING CORRELATION MATRIX                                          ║
║  Computed by: Ryan Kim                                                      ║
║  Window: 90 trading days ending 31-Mar-2026                                 ║
║  Annualization: 260 days (Bloomberg convention)                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║           ACOR      BRKE      CVHC      DSHD      ECGD      FRLN          ║
║  ACOR    1.0000    0.3694    0.2467    0.4626    0.1025    0.3297          ║
║  BRKE    0.3694    1.0000    0.1764    0.2962    0.2147    0.4167          ║
║  CVHC    0.2467    0.1764    1.0000    0.2057    0.1739    0.1674          ║
║  DSHD    0.4626    0.2962    0.2057    1.0000    0.2352    0.3782          ║
║  ECGD    0.1025    0.2147    0.1739    0.2352    1.0000    0.1700          ║
║  FRLN    0.3297    0.4167    0.1674    0.3782    0.1700    1.0000          ║
║                                                                             ║
║  NOTE: The 90-day window captures the recent vol regime better than the     ║
║  full 252-day sample. Correlations are notably higher, reflecting the       ║
║  late-March cross-sector contagion pattern.                                 ║
║                                                                             ║
║  Ryan's portfolio variance (w'Σw, 260d):    0.0191                         ║
║  Ryan's portfolio volatility:               13.82%                         ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 9: Ryan's Pre-Computed Results Spreadsheet

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY RISK METRICS — PRE-COMPUTED                                    ║
║  Computed by: Ryan Kim                                                      ║
║  Date: 12-Apr-2026 (evening)                                                ║
║  Inputs: 90-day corr matrix (Artifact 8), r_f = 4.10%, 260 trading days   ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PHASE 1 — PORTFOLIO CONSTRUCTION                                           ║
║  Portfolio variance:              0.01910                                   ║
║  Portfolio volatility:            13.82%                                    ║
║  Portfolio expected return:       14.79%                                    ║
║                                                                             ║
║  PHASE 2 — PERFORMANCE ATTRIBUTION                                          ║
║  Beta (vs. SPX):                  1.35                                      ║
║  Jensen's alpha:                  2.31%                                     ║
║  Sharpe ratio:                    0.78                                      ║
║  Maximum drawdown:               -7.82%                                     ║
║                                                                             ║
║  NOTE: These are preliminary. I'm fairly confident in the methodology       ║
║  but haven't had a second pair of eyes on them yet. Should save you a       ║
║  few hours on Phase 1 and 2.                                                ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 10: Treasury Desk Rate Confirmation

See forwarded email thread above (09:15 timestamp). The treasury desk confirms 3.85% cc for the 6-month zero rate. The 4.10% figure is from the Q4 2025 close.

---

### Artifact 11: Credit Analytics Report — Q4 2025

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CREDIT ANALYTICS — QUARTERLY PD REPORT                               ║
║  Reporting period: Q4 2025 (as of 31-Dec-2025)                              ║
║  Model: Logistic regression v2.4                                            ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Counterparty          PD (1Y)    Rating Equiv.   Trend                     ║
║  ────────────────────  ─────────  ────────────    ─────                     ║
║  NovaTech Industries   3.4000%    BB              Stable                    ║
║  Cascade Logistics     2.1240%    BB+             Improving                 ║
║  TerraForm Materials   5.8120%    B+              Deteriorating             ║
║                                                                             ║
║  Model inputs (Q4 2025):                                                    ║
║    Unemployment: 6.2%   GDP growth: 2.5%   Leverage: 2.3×                   ║
║                                                                             ║
║  NOTE: These PDs reflect Q4 2025 macro conditions. Current macro            ║
║  features may have shifted — verify against current data before use.        ║
║                                                                             ║
║  Expected loss (NovaTech, Q4): $1,020,000                                   ║
║  (PD × LGD × EAD = 0.034 × 0.40 × $75,000,000)                            ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 12: Reference Excerpt — Sharpe Ratio

> **Brooks, R. E. & Chance, D. M.** (2024). *Foundations of the Pricing of Financial Derivatives: Theory and Analysis.* Wiley, p. 412.
>
> "The Sharpe ratio, introduced by William Sharpe (1966), measures the reward-to-variability of a portfolio. For an ex-post evaluation period, the ratio is computed as:
>
> SR = (geometric mean return − risk-free rate) / standard deviation of portfolio returns
>
> where the geometric mean is preferred over the arithmetic mean because it accounts for the compounding effect over multi-period horizons. The standard deviation is computed from the same return series used for the mean. When comparing portfolios over identical horizons, the geometric Sharpe ratio provides a more accurate ranking as it penalizes return volatility through the variance drag implicit in geometric compounding. For annualization, multiply the daily Sharpe by √T where T is the number of trading days."

---

### Artifact 13: Reference Excerpt — Information Ratio

> **Scheuch, C. & Voigt, S.** (2023). *Tidy Finance with Python.* CRC Press, p. 245.
>
> "The Information Ratio measures the consistency of active returns relative to total portfolio risk:
>
> IR = (R_p − R_b) / σ_p
>
> where R_p is the portfolio return, R_b is the benchmark return, and σ_p is the total volatility of the portfolio. A higher IR indicates that the portfolio manager is generating more active return per unit of total risk taken. The IR is conceptually similar to the Sharpe ratio but substitutes the benchmark return for the risk-free rate and uses total portfolio volatility rather than active return volatility, making it more suitable for evaluating long-only equity mandates where tracking error may not be the binding constraint."

---

### Artifact 14: Reference Excerpt — Component Risk Contribution

> **Van Der Post, H.** (2023). *Quantitative Finance with Python: A Deep Dive into Financial Modelling and Analysis.* Reactive Publishing, p. 318.
>
> "Component Value at Risk decomposes total portfolio VaR into contributions from individual positions. The proportional decomposition assigns each asset a share of total VaR proportional to its portfolio weight:
>
> CVaR_i = w_i × VaR_p
>
> where w_i is the weight of asset i in the portfolio and VaR_p is total portfolio VaR. This additive decomposition ensures that the component VaRs sum exactly to total VaR. The proportional approach is preferred for its simplicity and interpretability, as it directly reflects the capital allocation to each position."

---

### Artifact 15: Reference Excerpt — Modified Duration

> **Fabozzi, F. J. (ed.)** (2008). *Handbook of Fixed Income Securities.* McGraw-Hill, 8th ed., Vol. III, p. 1842.
>
> "Modified duration converts Macaulay duration into a measure of price sensitivity by adjusting for the compounding effect of yield:
>
> D_mod = D_mac × (1 + y)
>
> where D_mac is the Macaulay duration and y is the yield to maturity expressed on the same periodicity as the coupon payments. For a semi-annual coupon bond, y is the semi-annual yield. This multiplicative relationship ensures that modified duration is always greater than Macaulay duration, reflecting the additional price sensitivity from the yield compounding adjustment. The resulting modified duration gives the approximate percentage price change per 100 basis points of yield change."

---

### Artifact 16: Reference Excerpt — Sortino Ratio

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

### Artifact 17: Heston Stochastic Volatility — Calibration Summary

The research team calibrated a Heston (1993) stochastic volatility model to the equity portfolio's daily returns for methodological comparison purposes.

```
Heston Model Calibration Results (252-day sample)
─────────────────────────────────────────────────
  Parameter          Estimate     Std. Error
  ─────────          ────────     ──────────
  κ (mean reversion)   3.8450       0.7920
  θ (long-run var)     0.0398       0.0058
  σ_v (vol of vol)     0.5740       0.0840
  ρ (spot-vol corr)   -0.5920       0.0710
  v₀ (initial var)     0.0365       0.0042

  Long-run volatility (√θ):  19.95%
  Half-life of vol shocks:   66 trading days

  NOTE: The Heston model is calibrated for research purposes only.
  Portfolio risk metrics should use the sample covariance approach
  per desk convention.
```

---

### Artifact 18: Monte Carlo VaR — Prior Fund Simulation

```
Monte Carlo Value at Risk — Apex Growth Fund (RETIRED)
──────────────────────────────────────────────────────
  Engine: Apex Risk Analytics (ARA v3.8)
  Simulation date: 28-Mar-2026
  Paths: 100,000
  Horizon: 1 day
  Portfolio: Apex Growth Fund (15 positions, different from MS-CORE)

  Results:
    MC VaR (95%):     1.62%  ($4,050,000 on $250M)
    MC VaR (99%):     2.38%  ($5,950,000)
    MC ES (95%):      2.04%  ($5,100,000)

  NOTE: This simulation was run on the prior Apex Growth Fund
  portfolio, which had different weights and positions from the
  current multi-strategy fund. Provided for methodology reference only.
```

---

### Artifact 19: CDS Pricing — Counterparty Indications

```
Credit Default Swap Indications — 11-Apr-2026
──────────────────────────────────────────────
  Source: ICE / Markit composite

  Reference Entity          5Y CDS (bp)   Recovery    Impl. PD (5Y cum.)
  ──────────────────────    ───────────   ────────    ──────────────────
  NovaTech Industries            245          40%         18.6%
  Cascade Logistics              128          40%         10.1%
  TerraForm Materials            375          35%         26.2%

  NOTE: CDS-implied PDs use the market recovery rate and are
  not directly comparable to the logit model PDs. Do not substitute
  CDS-implied PDs for the logit model output in the risk package.
```

---

### Artifact 20: Insurance Portfolio Stress Test (Research File)

```
INSURANCE PORTFOLIO — CATASTROPHE STRESS TEST (Research Archive)
────────────────────────────────────────────────────────────────
  Portfolio: Apex Re Sidecar (separate entity, not part of MS fund)
  Scenario: Combined hurricane + earthquake event
  PML (250yr): $42.5M on $200M capacity
  RDS (realistic disaster): $28.3M

  NOTE: This stress test applies to the reinsurance sidecar and is
  not relevant to the multi-strategy equity fund. Included in the
  research archive for cross-reference.
```

---

### Artifact 21: IFRS 9 Parameters — NovaTech Facility

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  IFRS 9 EXPECTED CREDIT LOSS — NOVATECH INDUSTRIES                         ║
║  Prepared by: Elena Vasquez, Compliance                                     ║
║  Date: 13-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  STAGING                                                                    ║
║  Classification:                  Stage 1 (12-month ECL)                    ║
║  Criterion:                       PD < 5.0% threshold                       ║
║                                                                             ║
║  ECL FORMULA                                                                ║
║  ECL = PD × LGD × EAD × DF                                                 ║
║                                                                             ║
║  PARAMETERS                                                                 ║
║  PD (12-month):                   Per logit model (Artifact 7)              ║
║  LGD:                             40%                                       ║
║  EAD:                             $75,000,000                               ║
║  Effective interest rate:         6.50%                                     ║
║  Discount factor (DF):            1 / (1 + 0.065) = 0.9390                 ║
║                                                                             ║
║  NOTE: IFRS 9 Stage 1 ECL uses the same PD, LGD, and EAD as the           ║
║  Basel calculation, plus a present-value adjustment via the discount        ║
║  factor. This alignment simplifies the auditor's reconciliation.           ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 22: External Auditor Compliance Checklist

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  HARGREAVES & MORTON LLP — LAUNCH-DAY COMPLIANCE REVIEW                    ║
║  Client: Apex Capital Partners                                              ║
║  Engagement: Multi-Strategy Fund Launch Certification                       ║
║  Date: 13-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  CHECKLIST (8 items)                                                        ║
║                                                                             ║
║  1. □  Verify portfolio weights sum to 100% and reconcile against           ║
║        custodian records                                                    ║
║  2. □  Confirm risk-free rate source documentation and effective date       ║
║  3. □  Verify Basel capital charge calculation: PD × LGD × EAD             ║
║  4. □  Cross-reference PD model coefficients against validated model        ║
║        inventory (model v2.4 or later)                                      ║
║  5. □  Confirm IFRS 9 staging classification matches current credit         ║
║        metrics and 12-month PD threshold                                    ║
║  6. □  Confirm modified duration calculation: Macaulay Duration ×           ║
║        (1 + yield)                                                          ║
║  7. □  Verify options overlay margin requirements within board-approved     ║
║        limits and confirm strike/expiry parameters                          ║
║  8. □  Reconcile all performance metrics against independent                ║
║        calculation and flag any deviations exceeding 10bp                   ║
║                                                                             ║
║  Sign-off required from: Risk Officer + Compliance Officer                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 23: Board Minutes — Q4 2025 Risk Committee

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL PARTNERS                                                      ║
║  Board Risk Committee — Meeting Minutes                                     ║
║  Date: 18-Dec-2025                                                          ║
║                                                                             ║
║  Attendees: J. Torres (Chair), S. Blackwood, Dr. A. Patel,                 ║
║             E. Vasquez, D. Chen (CFO), R. Martinez (Board Observer)         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  RESOLUTION 2025-Q4-03: PERFORMANCE RATIO STANDARDS                        ║
║                                                                             ║
║  The committee RESOLVED that:                                               ║
║                                                                             ║
║  (a) The Calmar ratio numerator shall be computed as excess return          ║
║      over the risk-free rate, divided by maximum drawdown (absolute         ║
║      value). This aligns with the risk-adjusted framework adopted           ║
║      in Resolution 2025-Q2-07.                                              ║
║                                                                             ║
║  (b) All annualization shall use 260 trading days per year, consistent      ║
║      with Bloomberg analytical standards and our prime broker's             ║
║      reporting convention.                                                  ║
║                                                                             ║
║  (c) Internal dashboards shall report the geometric Sharpe ratio            ║
║      (geometric mean minus risk-free rate, divided by portfolio             ║
║      volatility) for all performance summaries.                             ║
║                                                                             ║
║  RESOLUTION 2025-Q4-05: CREDIT METHODOLOGY                                 ║
║                                                                             ║
║  The Risk Officer confirmed that the simplified Basel approach              ║
║  (Capital = PD × LGD × EAD) is appropriate for the fund's current         ║
║  exposure class and size. The committee agreed to adopt this as             ║
║  the standard pending review at the Q2 2026 meeting.                        ║
║                                                                             ║
║  [Minutes approved by J. Torres, 22-Dec-2025]                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 24: Derivatives Desk — Independent Put Pricing

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  DERIVATIVES DESK — PUT OPTION PRICING                                      ║
║  Prepared by: L. Tan, Derivatives Trading                                   ║
║  Date: 13-Apr-2026 (pre-market)                                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PARAMETERS USED                                                            ║
║  Spot (S):                        100                                       ║
║  Strike (K):                      95                                        ║
║  Time to expiry (T):              0.5 years                                 ║
║  Risk-free rate (r):              4.10% (from desk screen)                  ║
║  Dividend yield (q):              0.00% (total return index)                ║
║  Implied volatility (σ):          15.20% (market implied, ATM)              ║
║                                                                             ║
║  RESULTS                                                                    ║
║  Put premium:                     $2.87                                     ║
║  Delta:                           -0.29                                     ║
║                                                                             ║
║  NOTE: Priced using the Black-Scholes-Merton model. Use as                 ║
║  cross-check against the portfolio strategist's independent pricing.        ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 25: Stress Test Scenarios — Multi-Factor

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  STRESS TEST SCENARIOS — APEX MULTI-STRATEGY FUND                           ║
║  Prepared by: Dr. Anika Patel, Quantitative Research                        ║
║  Date: 13-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  SCENARIO 1: TECHNOLOGY SELLOFF                                             ║
║  ACOR: −15%    BRKE: +2%    CVHC: −3%    DSHD: −8%    ECGD: +1%   FRLN: −5%║
║  Correlation structure: 252-day (Artifact 2)                                ║
║  Portfolio impact: −7.34%                                                   ║
║                                                                             ║
║  SCENARIO 2: RATE SHOCK (+200bp PARALLEL)                                   ║
║  ACOR: −8%    BRKE: −4%    CVHC: −5%    DSHD: −12%    ECGD: −6%   FRLN: −7%║
║  Correlation structure: 252-day (Artifact 2)                                ║
║  Portfolio impact: −7.22%                                                   ║
║                                                                             ║
║  SCENARIO 3: CROSS-SECTOR CONTAGION (STRESSED CORRELATIONS)                 ║
║  ACOR: −10%   BRKE: −8%    CVHC: −6%    DSHD: −10%   ECGD: −4%   FRLN: −9%║
║  Correlation structure: 90-day (Artifact 8, stressed regime)                ║
║  Portfolio impact: −8.41%                                                   ║
║                                                                             ║
║  NOTE: Scenario 3 uses the 90-day correlation structure to reflect          ║
║  the elevated cross-sector linkages observed in recent weeks.               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 26: Ryan's Updated Risk Metrics (Post-ACOR Earnings)

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  UPDATED RISK METRICS — POST-ACOR EARNINGS REVISION                        ║
║  Computed by: Ryan Kim                                                      ║
║  Date: 13-Apr-2026 12:25                                                    ║
║  Inputs: 90-day corr matrix (updated for ACOR vol spike to 35%)            ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  ACOR implied volatility (pre-market):    35.00% (up from 23.14%)          ║
║                                                                             ║
║  Portfolio variance (updated):            0.0238                           ║
║  Portfolio volatility (updated):          15.42%                           ║
║  1-day 95% VaR (updated):                1.60%  ($8,000,000)              ║
║                                                                             ║
║  NOTE: The 90-day window picks up the ACOR vol spike immediately.          ║
║  The full 252-day sample would barely register the intraday move.          ║
║  Recommend using the 90-day metrics for the risk book to reflect           ║
║  current conditions.                                                       ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

### Artifact 27: Fixed Income Desk — Duration-Convexity Hedge Memo

> **From:** K. Okonkwo, Fixed Income Trading
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 12:55
> **Subject:** Duration-convexity hedge parameters for NovaTech bond
>
> Team,
>
> For the ±50bp rate sensitivity analysis on the NovaTech senior note, the standard price change approximation is:
>
> ΔP / P ≈ −D_mod × Δy + ½ × C × (Δy)²
>
> Using our analytics system output:
> - Duration: 5.92 years (from Bloomberg DV01 screen)
> - Convexity: 42.15
> - Market price: $1,023.45
>
> For a +50bp shift:
> ΔP / P ≈ −5.92 × 0.005 + ½ × 42.15 × (0.005)²
>        = −0.02960 + 0.000528
>        = −0.02907  (−2.907%)
>
> Dollar change: −$29.75 per $1,000 face
>
> For the hedge, we'd need approximately $48.2M in 5Y Treasury futures to neutralize the duration exposure on the $50M bond sleeve.

---

### Artifact 28: Dr. Patel — Eigenvalue-Based Risk Decomposition

> **From:** Dr. Anika Patel, Quantitative Research
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:05
> **Subject:** Eigenvalue decomposition for board risk summary
>
> For the risk report, I'd recommend presenting the variance decomposition by principal component. I ran the eigendecomposition on the 252-day covariance matrix:
>
> The top five eigenvalues capture over 99.5% of total variance. The sixth eigenvalue is essentially numerical residual — it contributes less than 0.5% and reflects estimation noise rather than a genuine risk factor.
>
> For the portfolio volatility calculation, using the top five eigenvalues only gives a cleaner estimate that strips out the noise component. The resulting vol will be marginally lower than the full-matrix estimate, but it's a more robust measure of systematic risk exposure.
>
> I'd suggest reporting both: the full-matrix vol for the official risk package and the five-eigenvalue vol as a "systematic risk" supplement.

---

### Artifact 29: Risk Analytics — Sharpe Ratio Annualization Note

> **From:** M. Alvarez, Risk Analytics
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:10
> **Subject:** Note on Sharpe ratio annualization
>
> Quick methodology note for the risk book:
>
> The daily Sharpe ratio equals the annual Sharpe ratio because the √252 scaling factor cancels in the numerator and denominator. Specifically:
>
> Annual excess return = daily excess return × 252
> Annual volatility = daily volatility × √252
> Annual Sharpe = (daily excess return × 252) / (daily volatility × √252)
>              = (daily excess return / daily volatility) × (252 / √252)
>              = daily Sharpe × √252
>
> Wait — actually, looking at this again, the 252 and √252 don't cancel. Let me double-check. On second thought, the convention I've seen in several sources is that the daily and annual Sharpe are equivalent when using annualized inputs, since we annualize both the numerator and denominator consistently. The √252 factor should be implicit in the annualized vol.
>
> Bottom line: if you're using annualized return and annualized vol, no additional scaling is needed. The ratio is scale-free.

---

### Artifact 30: Compliance — Basel Maturity Adjustment Memo

> **From:** T. Reeves, Compliance Analytics
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:00
> **Subject:** Basel IRB maturity adjustment for NovaTech
>
> Per the Basel II/III framework, the maturity adjustment for the IRB capital formula is:
>
> MA = (1 + (M − 2.5) × b) / (1 − 1.5 × b)
>
> where M is the effective maturity and b is the maturity adjustment coefficient:
>
> b = (0.11852 − 0.05478 × ln(PD))²
>
> For the NovaTech facility, our most recent model run gives b = 0.0857. With M = 3.0 years:
>
> MA = (1 + (3.0 − 2.5) × 0.0857) / (1 − 1.5 × 0.0857)
>    = (1 + 0.04285) / (1 − 0.12855)
>    = 1.04285 / 0.87145
>    = 1.1968
>
> Apply this as a multiplier to the base capital requirement:
> K_adjusted = K_base × MA

---

### Artifact 31: Trading Desk — Put-Call Parity Cross-Check

> **From:** J. Park, Equity Derivatives Trading
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:15
> **Subject:** PCP verification on protective put
>
> Cross-checking the protective put via put-call parity:
>
> P = C − S + K × e^{−rT}
>
> Using our internal call price and the desk parameters (S = 100, K = 95, r = 3.85%, T = 0.5):
>
> K × e^{−rT} = 95 × e^{−0.0385 × 0.5} = 95 × 0.98094 = 93.19
>
> P = C − 100 + 93.19
>
> This gives P = 0.28 based on our call price.
>
> Reconcile this against the BSM put from Phase 3.

---

### Artifact 32: Performance Analytics — IR Decomposition Note

> **From:** S. Huang, Performance Analytics
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:20
> **Subject:** Fundamental Law decomposition for the board
>
> For the board presentation, they've asked for an Information Ratio decomposition using the Fundamental Law of Active Management:
>
> IR = IC × √BR
>
> where IC is the information coefficient (correlation between forecasts and outcomes) and BR is the breadth (number of independent bets).
>
> For our six-position equity portfolio, breadth = 6. Given the computed IR from Phase 2, the implied IC is:
>
> IC = IR / √6 = IR / 2.449
>
> This gives the board a sense of our forecasting skill per position. An IC above 0.05 is generally considered strong for a fundamental equity strategy.

---

## Deliverables

Produce the complete launch-day risk book covering the following six phases:

1. **Portfolio Construction** — Portfolio variance, volatility, and expected return using the current weights and the 252-day covariance matrix. Black-Litterman posterior expected returns and weights. Compare current vs. BL-tilted allocation.

2. **Performance Attribution** — Beta (vs. SPX), Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio (MAR = 0%), Information Ratio, maximum drawdown, and Calmar ratio.

3. **Derivatives Overlay** — Price a protective put using Black-Scholes-Merton with parameters from Artifact 5. Report all Greeks. Verify via put-call parity. Cross-check against the derivatives desk pricing (Artifact 24) and flag any discrepancies.

4. **Fixed Income Risk** — Yield to maturity, Macaulay duration, modified duration, convexity, and dollar price change for ±50bp parallel shift on the NovaTech corporate bond.

5. **Credit Overlay** — Probability of default from the logit model using current macro features (Artifact 7). Expected loss. Basel IRB capital requirement with maturity adjustment. IFRS 9 Stage 1 ECL. Merton distance-to-default and implied PD. Compare all three PD estimates (logit, Merton, CDS-implied from Artifact 19).

6. **Reconciliation & Data Quality** — Compare your results against Ryan's preliminary numbers (Artifact 9) and flag all discrepancies. Explain the source of each difference. Document which inputs you used at each step and why, especially where artifacts provide conflicting values. Flag any concerns about methodology or data quality in the reference materials.

Show all intermediate calculations. State which inputs you are using. Flag any concerns about data quality or methodology.
