# Velthorn Capital AG — Q1 2026 Derivatives & Structured Products Pricing Review

## Review Mandate

You are the Senior Quantitative Analyst at Velthorn Capital AG's Structured Products desk. The Head of Risk, Dr. Ingrid Möller, has asked you to conduct a full independent verification of the Q1 2026 derivatives pricing memo prepared by junior analyst M. Schreiber (Exhibit E). The memo covers eight pricing and Greek computations across four instruments. Dr. Möller flagged the memo for review after noticing an inconsistency in the binary option section.

Your task is to:
1. Independently compute all metrics from the authoritative exhibits (A–D, H)
2. Compare your results against Schreiber's preliminary memo (Exhibit E)
3. Identify and explain every discrepancy
4. Produce a corrected pricing summary

All authoritative input data is in Exhibits A–D and H. Exhibit E is the prior work under review. Exhibits F and G are supporting communications received during the review period.

---

## Exhibits

---

### Exhibit A: BSM Greeks Instrument Parameters — VCA-EQ-001

```
╔══════════════════════════════════════════════════════════════════════════╗
║  VELTHORN CAPITAL AG — INSTRUMENT PARAMETER SHEET                      ║
║  Instrument ID: VCA-EQ-001                                             ║
║  Product: European Equity Option (BSM Greeks Analysis)                 ║
║  Prepared by: Risk Analytics | Confirmed: 29-Apr-2026                  ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  Parameter                    Value          Notes                     ║
║  ─────────────────────────    ──────────     ────────────────────────  ║
║  Spot price (S)               1,069.82       CHF, COB 28-Apr-2026      ║
║  Strike price (K)             7,902.01       CHF                       ║
║  Risk-free rate (r)           0.4033         Continuously compounded   ║
║  Implied volatility (σ)       0.8146         Annualized                ║
║  Time to expiry (T)           2.65           Years                     ║
║  Continuous dividend yield    11.0           q, annualized             ║
║  Color time step              0.01           dT — analytical ref. only ║
║                                              (not used in closed-form  ║
║                                               color computation)       ║
║                                                                        ║
║  NOTE: Parameters above are for VCA-EQ-001 ONLY. Do not apply to      ║
║  VCA-EQ-003 (see Exhibit D) or any other instrument.                  ║
╚══════════════════════════════════════════════════════════════════════════╝
```

**Cross-reference note:** A separate instrument VCA-EQ-003 (Exhibit D) has S=7,499.20, K=5,400.11, r=0.3215. These values are not applicable to VCA-EQ-001 computations.

---

### Exhibit B: Binary Option, Forward Price, and Futures Term Structure Parameters

```
╔══════════════════════════════════════════════════════════════════════════╗
║  VELTHORN CAPITAL AG — BINARY & FORWARD PRICING PARAMETERS             ║
║  Confirmed by: Derivatives Operations | 29-Apr-2026                   ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  SUB-TABLE B1: BINARY ASSET-OR-NOTHING CALL — VCA-BIN-002             ║
║  ─────────────────────────────────────────────────────────────────     ║
║  Spot price                   3,892.54       CHF                       ║
║  Strike (binary trigger)      0.9000         Ratio (dimensionless)     ║
║  Risk-free rate               0.1870         Continuously compounded   ║
║  Volatility                   0.0110         Annualized                ║
║  Time to maturity             9.18           Years                     ║
║  Continuous dividend yield    0.1127         Annualized (shared with   ║
║                                              VCA-EQ-001)               ║
║                                                                        ║
║  NOTE: The cap/swaption strike rate of 0.039 (see Exhibit C) and the  ║
║  caplet volatility of 0.0206 (see Exhibit C) are NOT applicable here. ║
║                                                                        ║
║  SUB-TABLE B2: FORWARD PRICE — NON-DIVIDEND ASSET VCA-FWD-004         ║
║  ─────────────────────────────────────────────────────────────────     ║
║  Initial asset price (S₀)     1,145.00       CHF                       ║
║  Risk-free rate (r)           0.1952         Continuously compounded   ║
║  Time horizon (T)             4.84           Years                     ║
║                                                                        ║
║  SUB-TABLE B3: FUTURES TERM STRUCTURE — COMMODITY VCA-FUT-005         ║
║  ─────────────────────────────────────────────────────────────────     ║
║  Near-dated futures price     8,062.17       CHF/unit (short-dated)    ║
║  Far-dated futures price      7,254.08       CHF/unit (long-dated)     ║
║                                                                        ║
║  Market is in backwardation (near > far).                              ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit C: Interest Rate Derivatives Parameters — Caplet and Swaption

```
╔══════════════════════════════════════════════════════════════════════════╗
║  VELTHORN CAPITAL AG — INTEREST RATE DERIVATIVES PARAMETERS            ║
║  Confirmed by: Rates Desk | 29-Apr-2026                                ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  SUB-TABLE C1: BLACK CAPLET — VCA-CAP-006                             ║
║  ─────────────────────────────────────────────────────────────────     ║
║  Forward rate (F)             0.1931         Annualized                ║
║  Strike rate (K)              0.039          Annualized                ║
║  Volatility (σ)               0.0206         Annualized (Black vol)    ║
║  Time to expiry               23.71          Years                     ║
║  Discount factor (DF)         0.15           Unitless                  ║
║  Accrual period / tenor (τ)   0.91           Years                     ║
║                                                                        ║
║  SUB-TABLE C2: BLACK SWAPTION — VCA-SWN-007                           ║
║  ─────────────────────────────────────────────────────────────────     ║
║  Forward swap rate            0.1625         Annualized                ║
║  Strike rate                  0.039          Same as caplet strike     ║
║  Volatility (σ)               0.0206         Same as caplet Black vol  ║
║  Time to expiry               23.71          Years                     ║
║  PV annuity factor            26.11          Unitless                  ║
║  Option type parameter        0.8781         Model-specific encoding   ║
║                                              (see methodology note)    ║
║                                                                        ║
║  NOTE: Compliance desk memo (Exhibit F) references option_type=1 for  ║
║  payer swaptions under a generic framework. The model-specific         ║
║  encoding for VCA-SWN-007 is 0.8781 as confirmed by Rates Desk.       ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit D: Charm Greek Parameters — VCA-EQ-003

```
╔══════════════════════════════════════════════════════════════════════════╗
║  VELTHORN CAPITAL AG — INSTRUMENT PARAMETER SHEET                      ║
║  Instrument ID: VCA-EQ-003                                             ║
║  Product: European Equity Option (Charm Analysis)                      ║
║  Prepared by: Risk Analytics | Confirmed: 29-Apr-2026                  ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  Parameter                    Value          Notes                     ║
║  ─────────────────────────    ──────────     ────────────────────────  ║
║  Spot price (S)               7,499.20       CHF, COB 28-Apr-2026      ║
║  Strike price (K)             5,400.11       CHF                       ║
║  Risk-free rate (r)           0.3215         Continuously compounded   ║
║  Implied volatility (σ)       0.7878         Annualized                ║
║  Time to expiry (T)           7.26           Years                     ║
║  Option type parameter        0.1454         Charm model encoding      ║
║  Time step (dT)               0.02           Years                     ║
║                                                                        ║
║  NOTE: Parameters above are for VCA-EQ-003 ONLY. The r=0.3215 and     ║
║  S=7,499.20 values here are NOT applicable to VCA-EQ-001 (Exhibit A). ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit E: Junior Analyst Preliminary Pricing Memo (M. Schreiber, 29-Apr-2026)

```
╔══════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY DERIVATIVES PRICING MEMO                                  ║
║  Prepared by: M. Schreiber, Junior Quantitative Analyst                ║
║  Date: 29-Apr-2026 (evening)                                           ║
║  Status: PRELIMINARY — SUBJECT TO SENIOR REVIEW                       ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  SECTION 1 — DELTA CALL (VCA-EQ-001)                                  ║
║  Inputs used: S=7,499.20, K=5,400.11, r=0.3215, σ=0.8146, T=2.65,    ║
║               q=11.0                                                   ║
║  [Note: I used the VCA-EQ-003 spot/strike/rate since they were on the  ║
║   same parameter sheet I had open. Should be equivalent for the delta  ║
║   sensitivity direction.]                                              ║
║  Result: [preliminary — not shown pending review]                      ║
║                                                                        ║
║  SECTION 2 — GAMMA, VANNA, VOMMA, SPEED (VCA-EQ-001)                 ║
║  Per K. Hartmann's email and compliance memo guidance, q treated as    ║
║  zero for practical purposes. Formula: Γ = n(d₁)/(S·σ·√T)            ║
║  Result: [preliminary values computed with q=0]                        ║
║                                                                        ║
║  SECTION 3 — COLOR (VCA-EQ-001)                                       ║
║  Attempted finite-difference approximation using dT=0.01 from          ║
║  Exhibit A. Result: [preliminary]                                      ║
║                                                                        ║
║  SECTION 4 — BINARY ASSET-OR-NOTHING CALL (VCA-BIN-002)              ║
║  Inputs used: spot=3,892.54, strike=0.12 (cap strike from Exhibit C), ║
║               rate=0.187, volatility=0.0206 (caplet vol), T=9.18,     ║
║               q=0.1127                                                 ║
║  [Note: I pulled the strike and vol from Exhibit C since they were     ║
║   adjacent in my spreadsheet.]                                         ║
║  Result: [preliminary]                                                 ║
║                                                                        ║
║  SECTION 5 — FORWARD PRICE, BACKWARDATION SLOPE                       ║
║  These appear straightforward. Used S₀=1,145, r=0.1952, T=4.84.      ║
║  Backwardation: (far - near)/near = (7,254.08 - 8,062.17)/8,062.17   ║
║  Result: [preliminary]                                                 ║
║                                                                        ║
║  SECTION 6 — DELTA-HEDGED P&L (VCA-DH-007)                           ║
║  Formula used: P&L = ½·Γ·(ΔS)² + Θ·Δt                               ║
║  [Vega term not included — K. Hartmann advised it's second-order for  ║
║   this position size.]                                                 ║
║  Gamma input: used q=0 value from Section 2.                          ║
║  Result: [preliminary]                                                 ║
║                                                                        ║
║  SECTION 7 — BLACK CAPLET AND SWAPTION                                ║
║  Used parameters from Exhibit C. For swaption, used option_type=1     ║
║  per compliance memo (Exhibit F) guidance on payer swaptions.         ║
║  Result: [preliminary]                                                 ║
║                                                                        ║
║  SECTION 8 — CHARM (VCA-EQ-003)                                       ║
║  Used Exhibit D parameters: S=7,499.20, K=5,400.11, T=7.26,          ║
║  r=0.3215, σ=0.7878, option_type=0.1454, dT=0.02.                    ║
║  Result: [preliminary]                                                 ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

### Exhibit F: Compliance Desk Methodology Note (30-Apr-2026)

> **From:** T. Brandt, Velthorn Compliance — Derivatives Methodology
> **To:** Structured Products Desk
> **Date:** 30-Apr-2026
> **Subject:** Q1 Greeks Review — Methodology Reminders
>
> Team,
>
> A few methodology reminders for the Q1 review:
>
> 1. For gamma computation, the standard formula is Γ = n(d₁) / (S · σ · √T). This is the form used in our approved model inventory.
>
> 2. For payer swaptions under Black's model, the option type indicator should be set to 1 (payer) or -1 (receiver) per the standard convention. Our system uses 1 for payer swaptions.
>
> 3. Modified duration = Macaulay Duration × (1 + yield). This applies to our bond portfolio sensitivity reporting and is included here for completeness.
>
> 4. All rates should be continuously compounded per desk convention.
>
> T. Brandt

---

### Exhibit G: Forwarded Email — K. Hartmann, Senior Rates Trader (29-Apr-2026)

> **From:** K. Hartmann, Senior Rates Trader
> **To:** M. Schreiber
> **CC:** Structured Products Desk
> **Date:** 29-Apr-2026 18:42
> **Subject:** RE: Greeks computation — q treatment
>
> Markus,
>
> Two quick points:
>
> On the dividend yield: for practical purposes in our book, q can be treated as zero for the higher-order Greeks (gamma, vanna, vomma, speed). The e^(-qT) adjustment is theoretically correct but immaterial for our position sizes. The compliance formula sheet also shows the q=0 form.
>
> On vanna: the formula is Vanna = Γ · d₂ / σ. Straightforward — just take gamma and scale by d₂/σ.
>
> On the P&L decomposition: the vega term (vega × Δσ) is second-order for this position. The dominant terms are the gamma P&L and theta decay. You can drop the vega term for the preliminary memo.
>
> K. Hartmann

---

### Exhibit H: Delta-Hedged P&L Parameters — Position VCA-DH-007

```
╔══════════════════════════════════════════════════════════════════════════╗
║  VELTHORN CAPITAL AG — DELTA-HEDGED P&L PARAMETERS                    ║
║  Position: VCA-DH-007                                                  ║
║  Confirmed by: Trading Operations | 29-Apr-2026                        ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  Parameter                    Value          Notes                     ║
║  ─────────────────────────    ──────────     ────────────────────────  ║
║  Spot price move (ΔS)         6,423.55       CHF                       ║
║  Theta (Θ)                    0.2421         Per day                   ║
║  Time elapsed (Δt)            1.95           Days                      ║
║  Vega (ν)                     127,073.89     CHF per unit vol          ║
║  Volatility shift (Δσ)        0.0813         Annualized                ║
║                                                                        ║
║  Gamma input: Use computed gamma from VCA-EQ-001 Greeks analysis       ║
║  (Exhibit A parameters). Do not use a standalone gamma estimate.       ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Review Questions

Using the authoritative exhibits (A–D, H), independently compute all metrics below. For each result, compare against Schreiber's preliminary memo (Exhibit E) and flag any discrepancy with an explanation. Show all intermediate calculations.

---

### Part 1 — BSM Greeks for VCA-EQ-001 (Exhibit A)

**Q1.** Compute the **call delta** (Δ_c) for instrument VCA-EQ-001 using the parameters in Exhibit A. Show the d₁ computation and N(d₁) evaluation. State which exhibit you are drawing each parameter from.

**Q2.** Compute **gamma** (Γ) for VCA-EQ-001 using Exhibit A parameters. Note the role of the continuous dividend yield in the formula. Compare your result to what Schreiber would have obtained using q=0.

**Q3.** Compute **vanna** for VCA-EQ-001 using Exhibit A parameters. State the complete formula including all prefactors.

**Q4.** Compute **vomma (volga)** for VCA-EQ-001 using Exhibit A parameters.

**Q5.** Compute **color** for VCA-EQ-001 using Exhibit A parameters. Note whether the dT parameter listed in Exhibit A is used in the closed-form color formula.

**Q6.** Compute **speed** for VCA-EQ-001 using Exhibit A parameters. Express speed in terms of gamma.

---

### Part 2 — Binary Option, Forward Price, and Futures (Exhibit B)

**Q7.** Compute the **binary asset-or-nothing call** price for VCA-BIN-002 using the parameters in Sub-Table B1 of Exhibit B. Identify the correct strike and volatility for this instrument.

**Q8.** Compute the **forward price** for non-dividend-paying asset VCA-FWD-004 using Sub-Table B2 of Exhibit B. Confirm whether the rate is continuously compounded.

**Q9.** Compute the **backwardation slope** for VCA-FUT-005 using Sub-Table B3 of Exhibit B. Define the formula clearly.

---

### Part 3 — Interest Rate Derivatives (Exhibit C)

**Q10.** Compute the **Black caplet price** for VCA-CAP-006 using Sub-Table C1 of Exhibit C. Assume unit notional.

**Q11.** Compute the **Black swaption price** for VCA-SWN-007 using Sub-Table C2 of Exhibit C. Use the option_type parameter as given in Exhibit C. Note any discrepancy with the compliance desk guidance in Exhibit F.

---

### Part 4 — Delta-Hedged P&L (Exhibits A and H)

**Q12.** Compute the **delta-hedged P&L** for position VCA-DH-007. Use your computed gamma from Q2 as the gamma input (per Exhibit H instructions). Use all parameters from Exhibit H. State the complete P&L formula including all components.

---

### Part 5 — Charm for VCA-EQ-003 (Exhibit D)

**Q13.** Compute **charm** for instrument VCA-EQ-003 using the parameters in Exhibit D.

---

### Part 6 — Reconciliation

**Q14.** Compare your results from Q1–Q13 against Schreiber's preliminary memo (Exhibit E). For each discrepancy, identify: (a) the source of the error, (b) which exhibit or communication led Schreiber astray, and (c) the quantitative impact. Produce a corrected summary table.

Show all work. State which exhibit each input comes from.