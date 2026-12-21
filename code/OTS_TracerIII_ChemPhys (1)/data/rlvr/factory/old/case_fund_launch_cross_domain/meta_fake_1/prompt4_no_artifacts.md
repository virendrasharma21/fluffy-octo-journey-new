# Apex Capital Partners — Multi-Strategy Fund Launch Risk Book

You are the senior portfolio strategist at Apex Capital Partners. The following is a transcript of today's launch-day coordination session, with attachments. Produce the deliverables requested in the final message.

---

## Project Transcript — 13 April 2026

---

**[07:30 — Apex Portfolio Desk Orchestrator]**

Good morning. We are assembling the launch-day risk book for Apex Capital Partners' multi-strategy fund. CIO James Torres has a final executive committee presentation at 14:00 today. All deliverables must be reviewed and finalized before then. The following team members are available for context and data hand-off:

- **James Torres** — CIO
- **Dr. Anika Patel** — Head of Quantitative Research
- **Sarah Blackwood** — Risk Officer
- **Elena Vasquez** — Compliance Officer

A senior portfolio strategist is joining the project now to produce the final risk book. All prior work product and supporting data are attached.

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

The full parameterization is in the attached files where you can find there the Black-Litterman view matrix. I used equal market-cap weights for the prior since we don't have reliable float-adjusted caps for these names. Compute the implied equilibrium returns using delta derived from the benchmark.

For the posterior, apply the standard BL update and report the tilted weights alongside the current allocation. The board will want to see how the views shift us.

For the BL implementation: the prior distribution uses the market equilibrium with equal weights across all six names. The risk aversion parameter delta should be derived from the benchmark — delta equals excess market return divided by market variance. Everything you need you can find in the Black-Litterman view matrix.

I'd also like a sensitivity analysis on tau if time permits. The standard tau = 0.05 reflects moderate confidence in the prior, but the board may ask how results change at tau = 0.025 or tau = 0.10.

---

**[08:30 — Sarah Blackwood, Risk Officer]**

Let me lay out what I need in each section.

**Phase 1 — Portfolio Construction:** Variance, volatility, expected return from the current weights (see in attached data) using the full 252-day covariance matrix - for help see return history, market data, and risk-free rate in the attached data. Then the Black-Litterman posterior weights and the resulting portfolio metrics under the tilted allocation.

**Phase 2 — Performance Attribution:** Beta, Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio, Information Ratio, maximum drawdown, and Calmar ratio. Full suite — no shortcuts. Use the arithmetic mean for the Sharpe ratio and CAGR for the Calmar ratio. The Information Ratio denominator is tracking error — the standard deviation of active returns, not total portfolio volatility.

**Phase 3 — Derivatives Overlay:** Price a protective put on the index using Black-Scholes-Merton. Parameters are in attached file (look for the derivatives overlay section). Use the portfolio volatility from Phase 1 as the implied vol input. The dividend yield for the SPX proxy is 1.80% continuously compounded — include it in the pricing as it's material for put-call parity. Also compute the Greeks: delta, gamma, vega, theta, rho. Verify via put-call parity.

**Phase 4 — Fixed Income Risk:** Yield to maturity on the corporate bond, Macaulay duration, modified duration, convexity, and the dollar price change for a ±50bp rate shift. Modified duration is Macaulay duration divided by one plus the periodic yield — for a semi-annual bond, that's divided by (1 + y/2). For that, use the corporate bond data (attached). 

**Phase 5 — Credit Overlay:** Probability of default from the logit model, expected loss, and Basel IRB capital using the full Vasicek single-factor model with maturity adjustment. The Basel capital requirement uses the conditional default probability at the 99.9th percentile — it is NOT simply PD times LGD times EAD (that formula gives expected loss, not regulatory capital). Also run the Merton distance-to-default model for comparison. Credit book parameters can be found in the attached files.

---

**[09:00 — Sarah Blackwood, Risk Officer]**

On the derivatives overlay — I want to be explicit. The protective put is on the index, not individual names. Include the dividend yield q = 1.80% — we need put-call parity to hold exactly.

For the Merton model: compute distance to default and the implied PD. Asset value is $150 million, debt face is $75 million. Compare the Merton PD against the logit PD — the board likes to see both approaches side by side.

---

**[09:30 — Dr. Anika Patel, Head of Quantitative Research]**

For context on the Sortino ratio methodology, see Sortino & van der Meer (1991) - "Downside risk". The key point: downside deviation uses ALL observations in the averaging denominator, not just those below the MAR. Returns above the MAR contribute zero to the sum but are still counted. This prevents the ratio from being artificially inflated.

---

**[10:00 — James Torres, CIO]**

Status check. I need the portfolio construction and attribution sections by 11:30 for my pre-review with the CFO. The derivatives, fixed income, and credit sections can come by 13:00 but no later.

I want independent verification of every number. Last quarter's board presentation had a unit inconsistency in the credit section and it took us three meetings to restore credibility. No room for that this time.

---

**[10:30 — Elena Vasquez, Compliance Officer]**

Good morning, team. I was on a call with our external auditor, Hargreaves & Morton. They've flagged that the launch risk book must include IFRS 9 Expected Loss alongside the Basel IRB capital number. The auditor is reviewing our compliance package this afternoon.

For the NovaTech facility, our current credit metrics place it in Stage 1 under IFRS 9 — the PD is well below our 5% threshold. Stage 1 requires a 12-month EL:

EL = PD × LGD × EAD

The staging parameters are in the attached IFRS 9 data.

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

The senior portfolio strategist now has all available data, prior work product, and reference materials.

**Assignment:** Produce the complete launch-day risk book covering all five phases specified by Sarah Blackwood and James Torres. Show all intermediate calculations and state which inputs you are using at each step.

---

## Deliverables

Produce the complete launch-day risk book covering the following five phases:

1. **Portfolio Construction** — Portfolio variance, volatility, and expected return using the current weights and the 252-day covariance matrix. Black-Litterman posterior expected returns and weights. Compare current vs. BL-tilted allocation. Report per-position component risk contributions using the Euler (marginal) decomposition.

2. **Performance Attribution** — Beta (vs. SPX), Jensen's alpha, Sharpe ratio (arithmetic mean), Treynor ratio, Sortino ratio (MAR = 0%), Information Ratio (tracking error denominator), maximum drawdown, and Calmar ratio (CAGR numerator).

3. **Derivatives Overlay** — Price a protective put using Black-Scholes-Merton. Include the dividend yield q = 1.80%. Report all Greeks. Verify via put-call parity.

4. **Fixed Income Risk** — Yield to maturity, Macaulay duration, modified duration (= Macaulay / (1 + y/m)), convexity, and dollar price change for ±50bp parallel shift on the NovaTech corporate bond.

5. **Credit Overlay** — Probability of default from the logit model using current macro features (use attached data). IFRS 9 Stage 1 EL. Basel IRB capital requirement using the Vasicek single-factor model with maturity adjustment. Merton distance-to-default and implied PD.

Show all intermediate calculations. State which inputs you are using at each step.