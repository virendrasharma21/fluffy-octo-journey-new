Hi — I'm working through the quarterly risk book for Vortex Industrial Holdings and I have a bunch of fixed income and credit analytics I need to compute. My colleague Marcus started on this last week but I want to verify everything independently before it goes to the desk head. I'll share the data in pieces.

First, some context: Vortex issued a 20-year senior note (the "2046 Note") and we also have CDS protection and an interest rate swap in the hedging book. I need to compute six metrics total.

From the draft report I pulled this morning, the nominal yield on the 2046 Note is 18.33% and the real yield on the inflation-linked comparator is 13.44%. But let me share the confirmed analytics — the draft might have a typo, the auditors were still reconciling when that went out.

Here's the confirmed bond analytics from the credit desk, stamped as of COB 17-Feb-2026:

**Attachment A — Vortex Industrial 2046 Senior Note: Confirmed Bond Analytics**

╔══════════════════════════════════════════════════════════════════╗
║  VORTEX INDUSTRIAL HOLDINGS — 2046 SENIOR NOTE                 ║
║  Analytics as of: COB 17-Feb-2026                              ║
║  Source: Credit Desk / Bloomberg PORT                          ║
║  Confirmed by: J. Nakamura, Head of Credit Analytics           ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                ║
║  Yield & Spread Data                                           ║
║  ─────────────────                                             ║
║  Nominal Yield (YTM):              17.33%                      ║
║  Real Yield (TIPS comparator):     13.44%                      ║
║                                                                ║
║  OAS (Option-Adjusted Spread):     1687 bps                    ║
║  Z-Spread:                         3307 bps                    ║
║                                                                ║
║  Spread Sensitivity Analysis                                   ║
║  ──────────────────────────                                    ║
║  Base Price (P₀):                  174.55                      ║
║  Price at Spread + Δs:              41.00                      ║
║  Price at Spread − Δs:             268.63                      ║
║  Spread Shift (Δs):                76 bps                      ║
║                                                                ║
║  NOTE: Spread sensitivity computed using parallel OAS shifts.  ║
║  The Z-spread is the zero-volatility spread to the Treasury    ║
║  curve and is used for DTS-style credit risk measures.          ║
╚══════════════════════════════════════════════════════════════════╝

Now here's the CDS payment schedule. We have a 51-period schedule for the Vortex reference entity CDS. The contractual spread on this CDS is 1687 bps.

**Attachment B — CDS Payment Schedule: Vortex Industrial Reference Entity**

| Period | Accrual Fraction | Survival Prob | Discount Factor |
|--------|-----------------|---------------|----------------|
| 1 | 0.568288 | 0.263761 | 0.251711 |
| 2 | 0.455960 | 0.646393 | 0.490443 |
| 3 | 0.375749 | 0.494737 | 0.716009 |
| 4 | 0.299004 | 0.592822 | 0.386197 |
| 5 | 0.571703 | 0.837410 | 0.377628 |
| 6 | 0.261880 | 0.484634 | 0.445792 |
| 7 | 0.362012 | 0.215054 | 0.236015 |
| 8 | 0.663994 | 0.580752 | 0.434338 |
| 9 | 0.468960 | 0.389927 | 0.546304 |
| 10 | 0.470694 | 0.416437 | 0.665201 |
| 11 | 0.560459 | 0.414315 | 0.626946 |
| 12 | 0.669625 | 0.509677 | 0.756016 |
| 13 | 0.558168 | 0.548758 | 0.533778 |
| 14 | 0.466467 | 0.489547 | 0.543708 |
| 15 | 0.244071 | 0.648208 | 0.521499 |
| 16 | 0.584958 | 0.335412 | 0.853585 |
| 17 | 0.508076 | 0.562769 | 0.767845 |
| 18 | 0.547108 | 0.553627 | 0.523338 |
| 19 | 0.444658 | 0.406353 | 0.429961 |
| 20 | 0.426853 | 0.553440 | 0.606442 |
| 21 | 0.513948 | 0.342476 | 0.568512 |
| 22 | 0.405797 | 0.312870 | 0.428850 |
| 23 | 0.319942 | 0.620626 | 0.583819 |
| 24 | 0.482759 | 0.681210 | 0.276292 |
| 25 | 0.622492 | 0.418388 | 0.239234 |
| 26 | 0.389170 | 0.506265 | 0.578250 |
| 27 | 0.658014 | 0.503350 | 0.397529 |
| 28 | 0.557094 | 0.336894 | 0.416302 |
| 29 | 0.344866 | 0.640543 | 0.570034 |
| 30 | 0.481067 | 0.273354 | 0.588377 |
| 31 | 0.667271 | 0.616750 | 0.709277 |
| 32 | 0.331844 | 0.297138 | 0.683479 |
| 33 | 0.807184 | 0.533908 | 0.667652 |
| 34 | 0.701734 | 0.486677 | 0.412077 |
| 35 | 0.574153 | 0.652588 | 0.431656 |
| 36 | 0.408638 | 0.404363 | 0.592576 |
| 37 | 0.580392 | 0.863730 | 0.456446 |
| 38 | 0.279021 | 0.359084 | 0.623408 |
| 39 | 0.484449 | 0.168634 | 0.747089 |
| 40 | 0.454697 | 0.638843 | 0.586072 |
| 41 | 0.483134 | 0.645108 | 0.631290 |
| 42 | 0.741057 | 0.656421 | 0.542636 |
| 43 | 0.664538 | 0.238248 | 0.450131 |
| 44 | 0.455658 | 0.627452 | 0.407514 |
| 45 | 0.662092 | 0.275623 | 0.422188 |
| 46 | 0.454640 | 0.584460 | 0.555025 |
| 47 | 0.782596 | 0.649764 | 0.496766 |
| 48 | 0.739391 | 0.511056 | 0.543731 |
| 49 | 0.230713 | 0.311563 | 0.353405 |
| 50 | 0.564757 | 0.575722 | 0.580243 |
| 51 | 0.674540 | 0.489191 | 0.665778 |

Here are the CDS par spread model parameters, confirmed by the credit desk:

**Attachment C — CDS Par Spread Model Parameters**

╔══════════════════════════════════════════════════════════════════╗
║  CDS PAR SPREAD — MODEL INPUTS                                 ║
║  Reference Entity: Vortex Industrial Holdings                  ║
║  Confirmed by: Credit Desk, 17-Feb-2026                        ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                ║
║  Maturity:                         20.05 years                 ║
║  Constant Hazard Rate (λ):         0.3304                      ║
║  Recovery Rate (R):                38.93%                      ║
║  Risk-Free Rate (r):               17.95% (cc)                 ║
║                                                                ║
║  NOTE: Hazard rate and recovery rate are entity-specific        ║
║  calibrations from the Q4 2025 credit review. Risk-free rate   ║
║  is the continuously compounded zero rate from the Treasury    ║
║  desk as of COB 17-Feb-2026.                                   ║
╚══════════════════════════════════════════════════════════════════╝

Now, Marcus sent me his preliminary analysis last week. I want to cross-check against his numbers. Here's his memo:

**Attachment D — Marcus Wei, Senior Desk Analyst: Preliminary Risk Analytics (dated 10-Feb-2026)**

> **MEMORANDUM**
> **From:** Marcus Wei, Senior Desk Analyst
> **To:** Credit Risk Book
> **Date:** 10-Feb-2026
> **Subject:** Vortex Industrial — Preliminary Fixed Income & Credit Analytics
>
> I've run the preliminary numbers for the quarterly risk book. Summary below.
>
> **Break-Even Inflation:** Using the draft yield data (nominal 18.33%, real 13.44%), BEI = 4.89%.
>
> **Spread Duration:** Using the standard sensitivity formula:
>
> SD = (P_down − P_up) / (P₀ × Δs)
>
> = (268.63 − 41.00) / (174.55 × 0.0076)
>
> = 227.63 / 1.32658 = **171.59**
>
> Wait — I re-ran this and got 42.90 after correcting for the spread shift units. Let me use:
>
> SD = (P_down − P_up) / (P₀ × Δs) = 227.63 / 5.3048 = **42.90**
>
> (I think the first run had a decimal error. 42.90 looks right for a high-yield name.)
>
> **DTS:** Using Z-spread of 3307 bps: DTS = 0.3307 × 42.90 = **14.19**
>
> **CDS Par Spread:** Using the reduced-form model with:
> - Risk-free rate: 15.20% (from Q3 desk screen¹)
> - Recovery rate: 45% (standard IG assumption²)
> - Hazard rate: 0.3304
> - Maturity: 20.05 years
>
> I get a par spread of approximately 19.45%.
>
> **Swap PV:** The Vortex hedging book has a payer swap with:
> - Fixed leg PV: $8,660,518
> - Floating leg PV: $8,950,792
>
> PV (payer) = Fixed − Floating = 8,660,518 − 8,950,792 = **−$312,450**
>
> (Rough estimate — I need to double-check the exact subtraction, but the swap is clearly out of the money.)
>
> ¹ Desk convention: use the most recent OIS-implied zero rate from the rates screen.
> ² Per our standard recovery assumption for investment-grade corporates (Moody's LGD study, 2024).

Finally, here's the swap confirmation:

**Attachment E — Interest Rate Swap: Vortex Hedging Book**

╔══════════════════════════════════════════════════════════════════╗
║  INTEREST RATE SWAP — VORTEX INDUSTRIAL HEDGING BOOK           ║
║  Trade ID: VIH-IRS-2025-0047                                   ║
║  Confirmation Date: 17-Feb-2026                                ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                ║
║  Fixed Leg Present Value:          $8,660,518                  ║
║  Floating Leg Present Value:       $8,950,792                  ║
║  Payer Flag (is_payer):            0.1353                      ║
║                                                                ║
║  Valuation Convention:                                         ║
║  If is_payer ≥ 1, the entity pays fixed and receives floating. ║
║  If is_payer < 1, the entity receives fixed and pays floating. ║
║                                                                ║
║  Swap PV from entity's perspective:                            ║
║    Payer:    PV = Floating Leg PV − Fixed Leg PV               ║
║    Receiver: PV = Floating Leg PV − Fixed Leg PV               ║
║                                                                ║
║  NOTE: For both payer and receiver vanilla IRS, the PV to the  ║
║  entity is computed as Floating − Fixed when is_payer < 1      ║
║  (receiver), and Fixed − Floating when is_payer ≥ 1 (payer).  ║
║  Notional exchange is excluded (standard vanilla IRS).         ║
╚══════════════════════════════════════════════════════════════════╝

OK, so here are my questions. I need to get these right for the risk book — the desk head reviews at 16:00 today.

**Q1.** Compute the break-even inflation rate for the Vortex 2046 Note. Show your full working.

**Q2.** Compute the spread duration of the Vortex 2046 Note. Show your full working.

**Q3.** Using your result from Q2, compute the Duration Times Spread (DTS) measure. Show your full working.

**Q4.** Compute the present value of the CDS premium leg for the Vortex reference entity CDS. Show your full working.

**Q5.** Compute the CDS par spread using the reduced-form model with constant hazard rate and constant risk-free rate. Show your full working.

**Q6.** Compute the present value of the interest rate swap from the entity's perspective. Show your full working.

**Q7.** Compare your results against Marcus's preliminary numbers and flag all discrepancies. For each discrepancy, explain the source of the error and which inputs you used instead.