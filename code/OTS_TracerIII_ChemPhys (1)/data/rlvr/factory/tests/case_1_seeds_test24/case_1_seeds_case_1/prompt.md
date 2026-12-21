# Swaption Valuation — Hanjin-Meridian Capital Ltd.

You are given the following data for Hanjin-Meridian Capital Ltd.'s KRW-denominated interest rate swaption book. The risk desk requires an independent mark-to-market valuation of one position as of 15 September 2025. All results must be reported in Singapore dollars (SGD).

---

## Exhibit A: KRW Swap Curve — Present Value of Annuity Factors

Source: Hanjin-Meridian Rates Analytics, as of COB 12-Sep-2025

| Underlying Swap Tenor | PV of Annuity Factor (KRW per bp) |
|---|---|
| 3Y | 2.87 |
| 5Y | 5.42 |
| 7Y | 6.81 |
| 10Y | 8.93 |
| 15Y | 11.24 |

Note: Annuity factors are computed from the KRW IRS zero curve bootstrapped from KRW 3M CD-indexed swaps. Semi-annual fixed leg, quarterly floating leg.

---

## Exhibit B: KRW Swaption Implied Volatility and Forward Swap Rates

The chart below shows the lognormal implied volatility surface and the forward swap rate curve for KRW swaptions with 1 year 9 months to expiry, as of COB 12-Sep-2025. The left y-axis shows the forward swap rate (%), and the right y-axis shows the lognormal implied volatility (%). The x-axis shows the underlying swap tenor.

![KRW Swaption Vol Surface — 1Y9M Expiry](charts/chart_1.png)

**Data Table (underlying chart values):**

| Underlying Swap Tenor | Forward Swap Rate (%) | Lognormal Implied Vol (%) |
|---|---|---|
| 3Y | 20.14 | 3.52 |
| 5Y | 18.67 | 3.11 |
| 7Y | 17.42 | 2.85 |
| 10Y | 16.15 | 2.62 |
| 15Y | 15.03 | 2.41 |

*Source: Hanjin-Meridian Quantitative Analytics / Bloomberg VCUB*

---

## Exhibit C: Swaption Position Blotter — Active Positions

╔═══════════════════════════════════════════════════════════════════════════════╗
║  HANJIN-MERIDIAN CAPITAL — SWAPTION BOOK                                    ║
║  As of: 15-Sep-2025                                                         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  POSITION 1: KRW 1Y9M × 5Y Payer Swaption                                  ║
║  ──────────────────────────────────────────                                  ║
║  Trade ID:           HMC-SW-2024-0147                                       ║
║  Counterparty:       Korea Development Bank                                 ║
║  Option type:        Payer (right to pay fixed)                             ║
║  Exercise style:     European                                               ║
║  Notional:           KRW 50,000,000,000                                     ║
║  Underlying swap:    5-year KRW IRS                                         ║
║  Trade date:         18-Dec-2023                                            ║
║  Expiry date:        28-Jun-2027                                            ║
║  Time to expiry:     1.76 years (from 15-Sep-2025)                          ║
║                                                                             ║
║  Strike rate:                                                               ║
║    Indicative at trade date (18-Dec-2023):    22.80%                        ║
║    Confirmed (ISDA confirmation 04-Jan-2024): 24.25%                        ║
║                                                                             ║
║  Settlement:         Cash (ISDA 2006)                                       ║
║  Currency:           KRW                                                    ║
║                                                                             ║
║  ─────────────────────────────────────────────────────────────────           ║
║                                                                             ║
║  POSITION 2: KRW 2Y3M × 7Y Receiver Swaption                               ║
║  ──────────────────────────────────────────                                  ║
║  Trade ID:           HMC-SW-2025-0031                                       ║
║  Counterparty:       Shinhan Bank                                           ║
║  Option type:        Receiver (right to receive fixed)                      ║
║  Exercise style:     European                                               ║
║  Notional:           KRW 30,000,000,000                                     ║
║  Underlying swap:    7-year KRW IRS                                         ║
║  Trade date:         22-Jun-2025                                            ║
║  Expiry date:        15-Sep-2027                                            ║
║  Time to expiry:     2.25 years (from 15-Sep-2025)                          ║
║  Strike rate:        19.50% (confirmed)                                     ║
║  Settlement:         Cash (ISDA 2006)                                       ║
║  Currency:           KRW                                                    ║
║                                                                             ║
╚═══════════════════════════════════════════════════════════════════════════════╝

---

## Exhibit D: Swaption Expiry Calendar

| Position | Trade ID | Expiry Date | Time to Expiry (years) |
|---|---|---|---|
| 1Y9M × 5Y Payer | HMC-SW-2024-0147 | 28-Jun-2027 | 1.76 |
| 2Y3M × 7Y Receiver | HMC-SW-2025-0031 | 15-Sep-2027 | 2.25 |

Source: Hanjin-Meridian Middle Office, computed as of 15-Sep-2025 using ACT/365.

---

## Exhibit E: Email from J. Park, Rates Desk

> **From:** J. Park, Senior Rates Trader
> **To:** Risk Analytics Desk
> **Date:** 14-Sep-2025 17:22
> **Subject:** RE: Vol input for HMC-SW-2024-0147 mark
>
> Team,
>
> For the 1Y9M × 5Y payer swaption (HMC-SW-2024-0147), I pulled the
> vol from our dealer runs this afternoon. The at-the-money normal
> volatility for this expiry/tenor bucket is 58.2 basis points. This
> is the number I'd use for the mark — it's consistent with what
> we've been quoting to KDB on the renewal.
>
> Just plug 58.2 bps into the pricing model and you should be good.
>
> — J. Park

---

## Exhibit F: Compliance Note — Swaption Valuation Standards

> **From:** Compliance Desk — Hanjin-Meridian Capital
> **To:** Risk Analytics, Trading
> **Date:** 10-Sep-2025
> **Subject:** Quarterly Valuation Standards Reminder — KRW Swaptions
>
> As a reminder for the Q3 2025 mark-to-market cycle:
>
> 1. All KRW swaption positions must be valued using Black's model
>    with the appropriate volatility input. The desk convention for
>    KRW swaptions is to quote volatility in normal (basis point)
>    terms. The current ATM normal vol for the 1Y9M × 5Y bucket is
>    approximately 58 basis points per the dealer composite.
>
> 2. For positions with Bermudan exercise features, the valuation
>    must incorporate the exercise boundary using a backward-induction
>    lattice model calibrated to the co-terminal swaption surface.
>    ISDA fallback provisions (SOFR-based) apply to any legacy LIBOR-
>    referenced positions per the 2021 protocol.
>
> 3. All marks must be reported in the entity's functional currency
>    (SGD) for consolidated reporting. Use the appropriate spot FX
>    rate as of the valuation date.
>
> Please ensure all positions are marked by COB 15-Sep-2025.

---

## Exhibit G: Treasury FX Rates — Spot Rates as of 15-Sep-2025

Source: Hanjin-Meridian Treasury Desk / Reuters

| Currency Pair | Spot Rate |
|---|---|
| USD/KRW | 1,325.00 |
| EUR/KRW | 1,478.00 |
| SGD/KRW | 1,087.00 |
| JPY/KRW | 9.15 |

Note: Rates expressed as KRW per 1 unit of foreign currency. For conversion from KRW to SGD, use the inverse: 1 KRW = 1/1,087 SGD ≈ 0.00092 SGD.

---

## Questions

**Q1.** Using Black's model, compute the fair value (premium per unit notional) of the KRW 1Y9M × 5Y payer swaption (Trade ID: HMC-SW-2024-0147). Use the forward swap rate and volatility from the data table in Exhibit B for the appropriate underlying tenor, the annuity factor from Exhibit A, and the confirmed swaption parameters from Exhibit C. Show your full working.

**Q2.** Convert the swaption premium from Q1 into Singapore dollars (SGD) as required by the compliance note. Use the FX rate from Exhibit G. Show the conversion. Report the final premium in SGD per unit notional.
