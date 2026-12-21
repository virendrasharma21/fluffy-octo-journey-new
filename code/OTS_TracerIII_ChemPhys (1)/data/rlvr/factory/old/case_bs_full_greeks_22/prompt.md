# Equity Derivatives Desk: Full BSM Valuation & Greeks — European Options on Dividend-Paying Equity

You are a quantitative analyst on the equity derivatives desk at Meridian Capital. The head of exotic trading has requested a **complete mark-to-model** on a **European call** and the matching **European put** on Athena Biotech Inc. (ATB), a dividend-paying equity. The book's standard pricing model is the **generalized Black–Scholes–Merton** framework with **continuously compounded** risk-free rate and **continuous dividend yield**. Volatility is the **annualized log-return standard deviation**.

You must compute **all 22 values** listed in the question set below, showing full working at each step. Use **only** the inputs specified in the exhibits. Where one step feeds the next, use your computed value — do not re-extract from exhibits.

---

## Exhibit A: Valuation Parameters (Primary)

```
┌──────────────────────────────────────────────────────────────────────┐
│                ATHENA BIOTECH INC. — OTC OPTION PRICING             │
│                    Meridian Capital Derivatives Desk                  │
│                   Valuation Date: 12 April 2026                      │
│                                                                      │
│  Parameter                                          Value            │
│  ──────────────────────────────────────  ──────────────────          │
│  Underlying spot price (S)                  USD    85.00             │
│  Strike price — Ticket #ATB-Q3E-90 (K)     USD    90.00             │
│  Legacy strike (prior term sheet rev.)      USD    92.50   ← stale  │
│  Time to expiration (T)                     0.7500 years  (9 months)│
│  Continuously compounded risk-free rate (r)     4.50%  p.a.         │
│  Continuous dividend yield (q)                  1.80%  p.a.         │
│  Pricing volatility (σ)                        28.00%  p.a.         │
│  Exercise style                             European                 │
│                                                                      │
│  Source: Meridian Risk Systems, as of COB 12-Apr-2026                │
└──────────────────────────────────────────────────────────────────────┘
```

**Note:** The legacy strike of USD 92.50 refers to a superseded term sheet revision for a different tranche. The priced ticket (#ATB-Q3E-90) uses **K = 90.00**.

---

## Exhibit B: Market Data & Volatility Surface (Selected Strikes)

```
┌──────────────────────────────────────────────────────────────────────┐
│            ATHENA BIOTECH INC. — VOLATILITY SURFACE EXTRACT         │
│                    As of COB 12 April 2026                           │
│                                                                      │
│  Strike    9M IV (%)    6M IV (%)    3M IV (%)                      │
│  ──────    ─────────    ─────────    ─────────                      │
│   80.00      30.20        31.50        33.10                        │
│   85.00      29.10        29.80        30.50                        │
│   87.50      28.40        28.90        29.60                        │
│   90.00      28.00        28.20        28.80                        │
│   92.50      27.50        27.80        28.40                        │
│   95.00      27.20        27.40        27.90                        │
│  100.00      26.80        26.90        27.20                        │
│                                                                      │
│  ATM forward IV (9M): 28.35%                                        │
│                                                                      │
│  Intraday low σ (ATB, 9M, K=90): 27.85%                            │
│  Intraday high σ (ATB, 9M, K=90): 28.15%                           │
│                                                                      │
│  Source: Meridian Volatility Analytics / OptionMetrics               │
│  Note: These are market-observed implied vols. For mark-to-model    │
│  pricing, use the desk-assigned pricing vol from Exhibit A.          │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Exhibit C: Interest Rate Environment

```
┌──────────────────────────────────────────────────────────────────────┐
│                  INTEREST RATE SNAPSHOT — 12 Apr 2026                │
│                                                                      │
│  Instrument / Rate                            Value                  │
│  ──────────────────────────────────  ──────────────────              │
│  Fed Funds Effective Rate                     4.33%                  │
│  SOFR (overnight)                             4.31%                  │
│  3-Month T-Bill (discount yield)              4.28%                  │
│  9-Month T-Bill (discount yield)              4.41%                  │
│  9-Month Zero Rate (cont. comp.)              4.50%  ← use this     │
│  9-Month Swap Rate (semi-annual)              4.57%                  │
│  Simple annualized equiv. of 4.50% cc         4.602%                │
│  Rate quoted in basis points                  450 bp                 │
│                                                                      │
│  Source: Federal Reserve H.15 / Bloomberg ICVS                       │
│                                                                      │
│  IMPORTANT: The desk standard uses continuously compounded rates     │
│  in all BSM calculations. The semi-annual swap rate and discount     │
│  yields must NOT be used directly in BSM without conversion.         │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Exhibit D: Dividend & Corporate Action History

```
┌──────────────────────────────────────────────────────────────────────┐
│          ATHENA BIOTECH INC. — DIVIDEND / CORPORATE ACTIONS          │
│                                                                      │
│  Parameter                                          Value            │
│  ──────────────────────────────────────  ──────────────────          │
│  Continuous dividend yield (q, annualized)   1.80% p.a.             │
│  Last discrete dividend (ex-date 03-Mar-2026)  USD 0.38/share       │
│  Dividend frequency                           Quarterly             │
│  Next estimated ex-date                       03-Jun-2026            │
│  Estimated next dividend                      USD 0.40/share         │
│                                                                      │
│  Note: The desk-assigned continuous yield (1.80%) is calibrated to  │
│  the discrete dividend schedule using standard conversion. Use the   │
│  continuous yield in BSM, NOT the discrete amounts.                  │
│                                                                      │
│  Recent M&A rumor: potential bid at USD 110/share (unconfirmed).     │
│  Do NOT adjust pricing for speculative corporate actions.            │
│                                                                      │
│  Source: Meridian Equity Research / Bloomberg BDVD                    │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Exhibit E: Option Position Blotter (Context)

```
┌──────────────────────────────────────────────────────────────────────┐
│                  ATHENA BIOTECH INC. — OPTION BLOTTER                │
│               Meridian Capital — Equity Derivatives Book              │
│                                                                      │
│  Ticket         Type      Style      K       T      Side    Qty     │
│  ──────────     ──────    ──────    ─────   ─────   ──────  ─────   │
│  ATB-Q3E-90     Call      European   90.00   0.75y   Long    500    │
│  ATB-Q3E-90P    Put       European   90.00   0.75y   Long    500    │
│  ATB-Q3A-85     Call      American   85.00   0.75y   Short   200    │
│  ATB-Q3E-100    Call      European  100.00   0.75y   Long    150    │
│                                                                      │
│  IMPORTANT: Price only ATB-Q3E-90 (call) and ATB-Q3E-90P (put).    │
│  The American-style ticket (ATB-Q3A-85) uses a different model      │
│  (binomial tree) and is NOT part of this BSM valuation request.      │
│                                                                      │
│  Source: Meridian Trading Systems                                    │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Exhibit F: Historical Realized Volatility

```
┌──────────────────────────────────────────────────────────────────────┐
│        ATHENA BIOTECH INC. — REALIZED VOLATILITY ESTIMATES           │
│                                                                      │
│  Window             Ann. Realized Vol (CC log returns)               │
│  ────────────       ──────────────────────────────────               │
│  30-day              31.20%                                          │
│  60-day              29.80%                                          │
│  90-day              28.50%                                          │
│  180-day             27.40%                                          │
│  1-year              26.90%                                          │
│                                                                      │
│  EWMA λ=0.94 vol:   29.15%                                          │
│  GARCH(1,1) 1-day forecast: 28.70%                                  │
│                                                                      │
│  Yesterday's close (11-Apr-2026): USD 84.60                         │
│  Today's last trade (intraday):   USD 85.25                         │
│                                                                      │
│  Note: Use the desk-assigned pricing vol (28.00%) from Exhibit A.   │
│  Historical and forecast vols are provided for context only.          │
│                                                                      │
│  Source: Meridian Risk Analytics                                     │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Conventions & Constraints

1. All rates and yields are **continuously compounded** and annualized unless stated otherwise.
2. Volatility (σ) is the **annualized standard deviation of log-returns**.
3. Use the **generalized BSM** (Merton 1973) with dividend yield **q** in all formulas. The original BS (1973) formula with q = 0 is **not applicable** here because q ≠ 0.
4. Standard normal CDF is denoted **N(·)** or **Φ(·)**; standard normal PDF is **n(·)** or **φ(·)**.
5. Time to expiration: **T = 0.75** years exactly (9 months). Do not convert to trading days.
6. **Strike: K = 90.00** from Ticket #ATB-Q3E-90. Do **not** use the legacy strike 92.50.
7. For theta, report **both** the annualized value and the per-calendar-day value (/365).
8. For vega, report the value **per 1 percentage point** change in volatility (i.e., vega_full / 100).
9. For rho, report the value **per 1 percentage point** change in interest rate (rho_full / 100).
10. Put-call parity must use the **equity form**: C − P = S·e^{−qT} − K·e^{−rT}.

---

## Reference Materials

"The call price under the Merton (1973) generalized BSM model is C = S·e^{−qT}·N(d₁) − K·e^{−rT}·N(d₂), where d₁ = [ln(S/K) + (r − q + σ²/2)T]/(σ√T) and d₂ = d₁ − σ√T." — Brooks & Chance, *Foundations of the Pricing of Financial Derivatives*, Ch. 5

"For a European call on a dividend-paying stock, Δ_c = e^{−qT}·N(d₁). For the European put, Δ_p = −e^{−qT}·N(−d₁). Call delta lies in (0, e^{−qT}) and put delta lies in (−e^{−qT}, 0)." — Brooks & Chance, Eq. 14.37–14.40

"Gamma is identical for European calls and puts with the same strike and maturity: Γ = e^{−qT}·n(d₁)/(S·σ·√T)." — Brooks & Chance, Eq. 8.7 / 14.19

"The BSM partial differential equation is: ∂C/∂t + (r−q)·S·∂C/∂S + ½σ²S²·∂²C/∂S² − rC = 0. Any European derivative must satisfy this PDE under the risk-neutral measure." — Hull, *Options, Futures, and Other Derivatives*, Ch. 15

"Implied volatility is the value of σ that, when substituted into the BSM formula, yields a model price equal to the observed market price. It is extracted via numerical root-finding (e.g., Brent's method or Newton-Raphson)." — CFA Level III, Derivatives & Risk Management

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
QUESTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Q1. Compute **d₁** using the BSM formula with the inputs from Exhibit A. Show the numerator and denominator separately.

Q2. Compute **d₂** from your d₁ result. Verify that d₂ = d₁ − σ√T.

Q3. Evaluate the standard normal **CDF values**: N(d₁), N(d₂), N(−d₁), N(−d₂), and the **PDF** n(d₁). These are needed for all subsequent calculations.

Q4. Compute the **discount factors**: e^{−rT}, e^{−qT}, and the **present values** K·e^{−rT} and S·e^{−qT}.

Q5. Compute the **European call price** C using the generalized BSM formula. Show the S·e^{−qT}·N(d₁) and K·e^{−rT}·N(d₂) terms separately.

Q6. Compute the **European put price** P using the generalized BSM formula. Show the K·e^{−rT}·N(−d₂) and S·e^{−qT}·N(−d₁) terms separately.

Q7. Verify **put-call parity**: compute C − P and compare to S·e^{−qT} − K·e^{−rT}. State the numeric residual.

Q8. Compute **call delta** (Δ_c = e^{−qT}·N(d₁)). Interpret the sign and magnitude for an OTM call.

Q9. Compute **put delta** (Δ_p = −e^{−qT}·N(−d₁)). Verify that Δ_c − Δ_p = e^{−qT}.

Q10. Compute **gamma** (Γ = e^{−qT}·n(d₁)/(S·σ·√T)). Confirm it is identical for call and put.

Q11. Compute **vega** (ν = S·e^{−qT}·n(d₁)·√T). Report both the per-unit-sigma value and the per-1%-sigma value.

Q12. Compute **theta for the call** (Θ_c). Report both annualized and daily (/365). Show all three terms of the Merton theta formula.

Q13. Compute **theta for the put** (Θ_p). Report both annualized and daily (/365). Note the sign difference from the call theta.

Q14. Compute **rho for the call** (ρ_c = K·T·e^{−rT}·N(d₂)). Report per-unit and per-1% values.

Q15. Compute **rho for the put** (ρ_p = −K·T·e^{−rT}·N(−d₂)). Report per-unit and per-1% values.

Q16. State the **intrinsic value of the call**: max(S − K, 0). Is the call in-the-money, at-the-money, or out-of-the-money?

Q17. State the **intrinsic value of the put**: max(K − S, 0). Is the put in-the-money, at-the-money, or out-of-the-money?

Q18. Compute the **time value of the call** = C − intrinsic value. Explain why an OTM call can have positive time value.

Q19. Compute the **time value of the put** = P − intrinsic value.

Q20. **Implied volatility round-trip**: given your computed call price, invert the BSM formula numerically to recover σ. Confirm it matches the input volatility.

Q21. Compute the **forward price** F = S·e^{(r−q)·T}. Is the call OTM or ITM on a forward-price basis?

Q22. **BSM PDE verification**: substitute your computed θ_c, Δ_c, Γ, and C into the Black-Scholes PDE: ∂C/∂t + (r−q)·S·∂C/∂S + ½σ²·S²·∂²C/∂S² − rC = 0. Show each term and confirm the residual is zero (within numerical tolerance).
