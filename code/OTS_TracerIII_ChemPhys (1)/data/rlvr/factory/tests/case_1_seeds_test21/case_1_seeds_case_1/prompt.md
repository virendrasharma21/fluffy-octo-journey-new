# Boreal Capital Management LP — Swaption Pricing Assessment

## Instructions

Answer the following question using the data provided in the appendices. Show your full working. Where appendices provide conflicting values for the same parameter, determine which source is authoritative based on the context provided (dates, confirmation status, source type). Use Black's model for European swaption pricing.

---

## Appendix A — Confirmed Discount Factor Schedule & PV Annuity Factor

╔═══════════════════════════════════════════════════════════════════════╗
║  BOREAL CAPITAL MANAGEMENT LP — INTEREST RATE DERIVATIVES DESK      ║
║  PV Annuity Factor — Confirmed by Middle Office                     ║
║  Valuation Date: 23-May-2026                                        ║
║  Source: Bloomberg SWPM / Boreal Rates Analytics                    ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  Underlying Swap Tenor:         30 years                            ║
║  Payment Frequency:             Semi-annual                         ║
║  Day Count:                     ACT/365                             ║
║  Discount Curve:                CORRA OIS (confirmed)               ║
║                                                                     ║
║  PV of Annuity Factor (A):      21.32                               ║
║                                                                     ║
║  Confirmation: Middle office verified against independent           ║
║  Bloomberg valuation on 23-May-2026 at 16:00 ET.                    ║
║                                                                     ║
║  NOTE: A preliminary model run using a flat 4.50% curve produced    ║
║  an annuity factor of 19.87. This was superseded by the full        ║
║  term-structure calibration above.                                  ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Appendix B — Forward Swap Rate Confirmation & Volatility Data

╔═══════════════════════════════════════════════════════════════════════╗
║  BOREAL CAPITAL MANAGEMENT LP — RATE LOCK CONFIRMATION              ║
║  Trade Reference: BOR-SW-2026-0547                                  ║
║  Confirmation Date: 23-May-2026                                     ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  Forward Swap Rate (S₀):       17.24%                               ║
║  Rate Type:                    Par swap rate, semi-annual           ║
║  Curve Source:                 CORRA OIS + basis adjustment         ║
║  Confirmed by:                 J. Yamamoto, Rates Desk              ║
║                                                                     ║
║  Swaption Implied Volatility:  See volatility term structure chart  ║
║  and data table below for the lognormal implied volatility at the   ║
║  relevant expiry. For Black's model pricing, use the **lognormal**  ║
║  implied volatility.                                                ║
╚═══════════════════════════════════════════════════════════════════════╝

The chart below plots both lognormal (Black) implied volatility and normal (Bachelier) implied volatility across swaption expiries from 1 year to 30 years.

![Swaption Implied Volatility Term Structure](charts/chart_1.png)

**Volatility Data Table — Selected Expiry Points (as of 23-May-2026)**

| Expiry (years) | Lognormal (Black) IV | Normal (Bachelier) IV |
|:--------------:|:--------------------:|:---------------------:|
| 5.00           | 8.21%               | 12.45%                |
| 10.00          | 6.13%               | 10.08%                |
| 15.00          | 5.22%               | 8.91%                 |
| 18.61          | **4.55%**            | 7.82%                 |
| 20.00          | 4.30%               | 7.44%                 |
| 25.00          | 3.88%               | 6.72%                 |
| 30.00          | 3.61%               | 6.15%                 |

*Source: Bloomberg VCUB, confirmed by Boreal Rates Analytics on 23-May-2026.*

---

## Appendix C — Swaption Trade Ticket

╔═══════════════════════════════════════════════════════════════════════╗
║  TRADE TICKET — EUROPEAN SWAPTION                                   ║
║  Boreal Capital Management LP                                       ║
║  Trade Date: 23-May-2026                                            ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  Trade ID:                     BOR-SW-2026-0547                     ║
║  Option Style:                 European                             ║
║  Option Type:                  Receiver                             ║
║  Direction:                    Long (bought)                        ║
║                                                                     ║
║  Strike Rate (K):              9.51%                                ║
║  Underlying:                   30-year KRW interest rate swap       ║
║  Notional:                     KRW 50,000,000,000                   ║
║                                                                     ║
║  Option Expiry:                18.61 years from valuation date      ║
║  Settlement:                   Physical delivery                    ║
║                                                                     ║
║  Counterparty:                 Meridian Bank Korea                  ║
║  ISDA Master:                  2002 (amended)                       ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Appendix D — Swaption Expiry & Exercise Schedule

╔═══════════════════════════════════════════════════════════════════════╗
║  EXERCISE SCHEDULE — BOR-SW-2026-0547                               ║
║  Prepared by: Derivatives Operations                                ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  European Exercise Date:       18.61 years from 23-May-2026        ║
║  (Approximately January 2045)                                       ║
║                                                                     ║
║  For reference, the Bermudan variant (BOR-SW-2026-0548) on the     ║
║  same underlying has first exercise at 5.0 years and quarterly     ║
║  exercise dates thereafter. That trade is booked separately.        ║
║                                                                     ║
║  Time to Expiry (T):           18.61 years                          ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Appendix E — Q4 2025 Indicative Rates & Counterparty Credit Summary

╔═══════════════════════════════════════════════════════════════════════╗
║  INDICATIVE RATE SCREEN — BOREAL RATES DESK                        ║
║  As of: 15-Dec-2025 (Q4 2025 close)                                ║
║  Source: Internal model / ICE Benchmark                             ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  30-Year Forward Swap Rate:    14.85%                               ║
║  Lognormal Implied Vol (18Y):  4.82%                                ║
║                                                                     ║
║  COUNTERPARTY CREDIT METRICS — MERIDIAN BANK KOREA                  ║
║  5Y CDS Spread:                125 bp                               ║
║  Credit-Adjusted Swap Rate:    16.09%                               ║
║  CVA Adjustment (est.):        12 bp on notional                    ║
║  Recovery Rate (assumed):      40%                                  ║
║                                                                     ║
║  NOTE: These rates are from the Q4 2025 close and are provided     ║
║  for historical reference. Current confirmed rates are in           ║
║  Appendix B.                                                        ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Appendix F — Preliminary Pricing Memo (J. Park, Junior Analyst)

> **From:** J. Park, Junior Analyst — Derivatives Desk
> **To:** Portfolio Strategy
> **Date:** 22-May-2026 (evening)
> **Subject:** Preliminary swaption pricing — BOR-SW-2026-0547
>
> Team,
>
> I ran a quick pricing on the swaption ahead of tomorrow's confirmation. Here are my preliminary numbers:
>
> **Inputs used:**
> - Forward swap rate: 17.24%
> - Strike: 9.51%
> - Volatility: 4.55% (lognormal)
> - Time to expiry: 18.61 years
> - PV annuity factor: 19.87 (from the flat-curve model run)
>
> **Pricing (Black's model — payer swaption):**
>
> d1 = [ln(S/K) + 0.5 × σ² × T] / (σ × √T)
>
> I get d1 ≈ 2.874, d2 ≈ 2.678
>
> N(d1) ≈ 0.99797, N(d2) ≈ 0.99629
>
> **Payer swaption price = A × [S × N(d1) − K × N(d2)]**
> = 19.87 × [0.1724 × 0.99797 − 0.0951 × 0.99629]
> = 19.87 × [0.17205 − 0.09475]
> = 19.87 × 0.07730
> = 1.5359
>
> So the premium is approximately **1.5359 per unit notional** (as a fraction of notional, multiply by notional for KRW amount).
>
> Let me know if this looks right. I can update if the confirmed annuity factor changes.
>
> — J. Park

---

## Question

Using the data in Appendices A through D, and referring to the volatility data in Appendix B to extract the lognormal implied volatility at the relevant expiry, compute the **fair value (premium) of the swaption** described in the trade ticket (Appendix C) under Black's model.

Express your answer as a **price per unit of notional** (i.e., as a decimal fraction — not multiplied by the notional amount).

Show your full working, including which input values you selected from which appendix and why. If you identify any discrepancies between appendices, explain which source you relied on and your reasoning.
