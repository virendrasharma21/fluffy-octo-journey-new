# Mizuho-Kanto Derivatives Desk — Swaption Pricing

You are given the following data for a European receiver swaption held by the Mizuho-Kanto derivatives desk. The desk head has asked you to price this position using Black's model for European swaptions. Use the most current market data available — the desk head confirmed that all pricing should reflect COB 23-May-2026 inputs.

---

## Exhibit A: Trade Confirmation — Ref MK-2026-0487

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION TRADE CONFIRMATION                                 ║
║  Reference: MK-2026-0487                                     ║
║  Counterparty: Nomura Securities Co., Ltd.                   ║
║  Trade Date: 14-Feb-2026                                     ║
║  Confirmed by: T. Nakamura, Middle Office                    ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Option Type:              Receiver                          ║
║  Exercise Style:           European                          ║
║  Underlying Swap:          20Y JPY fixed-for-floating        ║
║  Notional:                 ¥10,000,000,000                   ║
║  Strike Rate (fixed leg):  27.68%                            ║
║  PV of Annuity Factor:     37.81                             ║
║                                                              ║
║  NOTE: The PV of the annuity factor was computed by the      ║
║  rates desk using the current SOFR-JPY discount curve as     ║
║  of COB 23-May-2026. This is the confirmed value for         ║
║  pricing purposes.                                           ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit B: Market Data — Swaption Volatility Surface & Rate Snapshot

╔═══════════════════════════════════════════════════════════════════════╗
║  SWAPTION MARKET DATA — 20Y UNDERLYING                              ║
║  Source: Mizuho-Kanto Risk Analytics / Broker Composite              ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  LOGNORMAL VOLATILITY (σ)                                            ║
║  ─────────────────────────────────────────────────────────────       ║
║  Source                        Date              σ (lognormal)       ║
║  ─────────────────────────     ──────────────    ─────────────       ║
║  Internal Model v3.1           12-Mar-2026       4.12%               ║
║  Broker Composite (ICAP/TP)    COB 23-May-2026   3.74%               ║
║                                                                      ║
║  FORWARD SWAP RATE (20Y)                                             ║
║  ─────────────────────────────────────────────────────────────       ║
║  Source                        Date              Rate                ║
║  ─────────────────────────     ──────────────    ─────────────       ║
║  Internal Curve Build          22-May-2026       2.45%               ║
║  Broker Composite              COB 23-May-2026   See Chart below     ║
║                                                                      ║
║  NOTE: The internal model calibration (12-Mar-2026) has not been     ║
║  refreshed since the March BOJ policy meeting. The broker composite  ║
║  reflects post-meeting market levels.                                 ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Exhibit C: Derivatives Desk — Open Swaption Positions (Extract)

| Ref | Type | Strike | Underlying | Status |
|-----|------|--------|------------|--------|
| MK-2026-0485 | Payer | 2.15% | 10Y JPY | Active |
| MK-2026-0486 | Payer | 3.05% | 5Y JPY | Active |
| **MK-2026-0487** | **Receiver** | **27.68%** | **20Y JPY** | **Active** |
| MK-2026-0488 | Bermudan Receiver | 3.10% | 15Y JPY | Active |
| MK-2026-0489 | Payer | 1.92% | 7Y JPY | Active |

---

## Exhibit D: Swaption Expiry Calendar — Q2/Q3 2026

╔═══════════════════════════════════════════════════════════════╗
║  EXPIRY SCHEDULE — OPEN EUROPEAN SWAPTIONS                   ║
║  Source: Middle Office, Mizuho-Kanto                         ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Ref              Expiry Date       Time to Expiry (years)   ║
║  ──────────────   ──────────────    ─────────────────────    ║
║  MK-2026-0485     18-Jul-2026       0.1521                   ║
║  MK-2026-0486     30-Sep-2026       0.3534                   ║
║  MK-2026-0487     12-Apr-2046       19.95                    ║
║  MK-2026-0489     22-Aug-2026       0.2479                   ║
║                                                              ║
║  NOTE: MK-2026-0488 is Bermudan and is tracked on a          ║
║  separate exercise schedule (not shown here).                ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit E: Bermudan Swaption Parameters — Ref MK-2026-0488

╔═══════════════════════════════════════════════════════════════╗
║  BERMUDAN SWAPTION — Ref MK-2026-0488                        ║
║  Counterparty: SMBC Nikko Securities                         ║
║  Exercise Style: Bermudan (semi-annual exercise dates)       ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Option Type:              Receiver                          ║
║  Strike Rate:              3.10%                             ║
║  Underlying Swap:          15Y JPY fixed-for-floating        ║
║  PV of Annuity Factor:     34.22                             ║
║  Lognormal Vol:            3.95%                             ║
║  Forward Swap Rate:        2.88%                             ║
║  Pricing Model:            Longstaff-Schwartz (LSM)          ║
║                                                              ║
║  NOTE: Bermudan swaptions cannot be priced using Black's     ║
║  European formula. Use the LSM engine for this trade.        ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit F: Internal Email — Pricing Guidance

> **From:** K. Tanaka, Senior Rates Structurer
> **To:** Derivatives Desk
> **Date:** 23-May-2026 14:20
> **Subject:** RE: Receiver swaption pricing — quick reference
>
> Team,
>
> For the receiver swaption pricing on MK-2026-0487, the Black model formula is:
>
> Price = PV_annuity × [ S × N(d₁) − K × N(d₂) ]
>
> where S is the forward swap rate, K is the strike, and d₁ and d₂ are the standard Black d-terms. This is the same formula we use for all our vanilla swaptions.
>
> Let me know if you need the vol surface pulled.
>
> Best,
> Kenji

---

## Exhibit G: 20Y JPY Forward Swap Rate — Last 30 Trading Days

The chart below shows the 20Y JPY forward swap rate over the last 30 trading days. The final data point (COB 23-May-2026) is annotated on the chart.

![20Y JPY Forward Swap Rate — 30 Trading Days](charts/chart_1.png)

**Chart Data — Final Reading:**

| Date | 20Y JPY Forward Swap Rate |
|------|---------------------------|
| COB 23-May-2026 | 2.38% |

*Source: Broker Composite (ICAP/Tullett Prebon), COB 23-May-2026. This is the authoritative current rate per the desk head's instruction.*

---

## Question

Using the data from Exhibits A through G, compute the **Black model price of the European receiver swaption** (Ref MK-2026-0487). Use the most current market data as of COB 23-May-2026 for all inputs. Report the price in annuity-factor units (i.e., the raw Black formula output before scaling by notional). Show your full working.