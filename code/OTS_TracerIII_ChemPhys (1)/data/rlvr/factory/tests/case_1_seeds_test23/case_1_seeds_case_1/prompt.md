# Swaption Pricing — Haneul Family Office

Hi, I need help pricing a swaption position for our KRW interest rate book. We entered into this trade last year as part of a long-dated liability hedge, and I need to mark it to market as of 28 April 2023. My colleague Jiwon put together a preliminary summary but I want to double-check everything independently.

Here's what I have:

---

## Jiwon's Email (27-Apr-2023)

> Hi,
>
> I pulled together the key parameters for the swaption mark. Here's what I have:
>
> - Forward swap rate: 12.09% (from the trade confirmation)
> - Option type: payer (we bought the right to pay fixed)
> - Strike: 12.09%
> - PV of the annuity: I used 27.85 from our March rate sheet
>
> Let me know if you need anything else.
>
> — Jiwon

---

## Exhibit A — Confirmed Annuity Factor (Valuation Memo, 28-Apr-2023)

> **From:** S. Park, Rates Desk — Haneul Family Office
> **To:** Portfolio Management
> **Date:** 28-Apr-2023
> **Subject:** Confirmed PV annuity factor for KRW swaption book
>
> Per the updated discount curve as of COB 27-Apr-2023, the present value of the annuity factor for the underlying swap (matching the swaption's remaining swap tenor) is **26.62**.
>
> This supersedes any prior estimates. Please use this for all mark-to-market valuations dated 28-Apr-2023 or later.

---

## Exhibit B — KRW Interest Rate Swap Market Data (28-Apr-2023)

╔═══════════════════════════════════════════════════════════════╗
║  KRW IRS FORWARD SWAP RATES — COB 27-Apr-2023               ║
║  Source: Haneul Rates Desk / Bloomberg                       ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  Tenor (Start → End)    Forward Swap Rate                     ║
║  ─────────────────────  ─────────────────                     ║
║  1Y × 5Y                    3.82%                             ║
║  2Y × 5Y                    4.15%                             ║
║  5Y × 10Y                   5.67%                             ║
║  10Y × 15Y                  9.43%                             ║
║  16Y × 20Y                 20.50%                             ║
║  20Y × 30Y                 22.18%                             ║
║                                                               ║
║  NOTE: Rates are annual, act/365 fixed. Forward swap rates    ║
║  are mid-market as of the London/Seoul close.                 ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit C — Confirmed Trade Ticket (Back Office)

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION TRADE TICKET — CONFIRMED                           ║
║  Trade ID: HFO-SW-2022-0047                                  ║
║  Confirmation Status: CONFIRMED (back office, 28-Apr-2023)   ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  Option Type:              Receiver                           ║
║  Exercise Style:           European                           ║
║  Strike Rate:              12.09%                             ║
║  Underlying Swap Tenor:    Matching the 16Y×20Y forward       ║
║  Option Expiry:            16.38 years from valuation date    ║
║  Notional:                 KRW 50,000,000,000                 ║
║  Settlement:               Cash                               ║
║                                                               ║
║  NOTE: This is the definitive record. Any draft term sheets   ║
║  circulated prior to confirmation should be disregarded where ║
║  they conflict with this ticket.                              ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit C-Draft — Jiwon's Draft Term Sheet (Pre-Confirmation)

╔═══════════════════════════════════════════════════════════════╗
║  DRAFT TERM SHEET — FOR DISCUSSION ONLY                      ║
║  Prepared by: Jiwon Lee                                      ║
║  Date: 20-Apr-2023                                           ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  Option Type:              Payer                              ║
║  Strike Rate:              12.09%                             ║
║  Underlying Swap:          16Y×20Y KRW IRS                    ║
║  Expiry:                   16.38 years                        ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit D — KRW Swaption Implied Volatility by Expiry Tenor

The chart below shows the implied (Black) volatility for KRW swaptions across different option expiry tenors, as of COB 27-Apr-2023. Use this chart to determine the appropriate volatility for pricing.

![KRW Swaption Implied Volatility by Expiry](charts/chart_1.png)

**Chart Data Readout (selected points from the curve above):**

| Expiry Tenor | Implied Volatility (Black, %) |
|---|---|
| 2Y | 0.45 |
| 5Y | 0.62 |
| 10Y | 0.88 |
| 16Y | 1.01 |
| 20Y | 1.14 |
| 30Y | 1.32 |

---

## Exhibit E — Internal Rate Sheet (15-Mar-2023)

╔═══════════════════════════════════════════════════════════════╗
║  HANEUL FAMILY OFFICE — ANNUITY FACTORS                      ║
║  As of: 15-Mar-2023                                          ║
║  Source: Internal discount curve (pre-April update)          ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  Swap Tenor         PV Annuity Factor                         ║
║  ──────────         ─────────────────                         ║
║  5Y                     4.52                                  ║
║  10Y                    8.91                                  ║
║  15Y                   12.74                                  ║
║  20Y (16Y×20Y match)   27.85                                  ║
║  30Y                   35.10                                  ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝

---

## Question

Using the confirmed trade parameters from Exhibit C, the current forward swap rate from Exhibit B, the confirmed annuity factor from Exhibit A, and the implied volatility from the chart in Exhibit D, compute the fair value (premium) of this swaption using Black's model for European swaptions.

Report the price as a per-unit-of-notional value (i.e., not scaled by the KRW 50 billion notional). Show your full working, including which data source you used for each input and why. If you encounter conflicting information across exhibits, explain which source you relied on and your reasoning.
