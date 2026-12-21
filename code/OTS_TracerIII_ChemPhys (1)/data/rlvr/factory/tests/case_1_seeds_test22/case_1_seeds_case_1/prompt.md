# Haneul Capital Management — Swaption Pricing Analysis

You are given the following data for Haneul Capital Management (HCM), a Seoul-based hedge fund. HCM's rates desk has entered into several European-style swaption positions on the KRW interest rate swap curve. The risk team needs an independent price verification for one of the positions before the end-of-day mark. Use the exhibits below to answer the question that follows.

---

## Exhibit A: KRW Swap Curve — PV Annuity Factors (COB 23-May-2026)

Source: Haneul Capital Risk Analytics / Bloomberg SWPM

| Tenor (years) | PV of Annuity Factor |
|---|---|
| 5.00 | 4.21 |
| 10.00 | 7.82 |
| 15.00 | 6.48 |
| 20.00 | 5.31 |
| 24.47 | 4.94 |
| 25.00 | 4.88 |
| 30.00 | 4.12 |

NOTE: Annuity factors are computed from the current KRW OIS-discounted swap curve as of COB 23-May-2026. Factors represent the present value of a 1% annuity stream over the stated tenor.

---

## Exhibit B: KRW Forward Swap Rate Curve and Broker Volatility Confirmation

The table below shows selected points from the KRW forward swap rate curve and par swap rate curve as of COB 23-May-2026.

Source: Woori Securities / Bloomberg

| Tenor (years) | Forward Swap Rate | Par Swap Rate |
|---|---|---|
| 10.00 | 10.52% | 10.45% |
| 15.00 | 11.34% | 11.20% |
| 20.00 | 12.10% | 11.98% |
| 24.47 | 12.89% | — |
| 25.00 | 13.02% | 13.15% |
| 30.00 | 13.78% | 13.90% |

NOTE: Forward swap rates represent the at-market fixed rate for a swap starting at the given tenor from today. Par swap rates represent the current at-market fixed rate for a swap of the given tenor starting immediately. The 24.47-year par swap rate is not a standard benchmark and is not quoted.

Additionally, the following volatility confirmation was received from the broker:

> **From:** J. Park, Rates Derivatives — Woori Securities
> **To:** K. Yoon, Rates Desk — Haneul Capital Management
> **Date:** 23-May-2026 17:15 KST
> **Subject:** RE: Vol confirmation — HCM-2026-042
>
> Kyung-ho,
>
> Confirmed: the market-implied lognormal (Black) volatility for the 24.47-year European receiver swaption (strike 17.54%) is **195 basis points** (1.95%) as of today's close. This is the mid-market vol from our composite panel.
>
> Let me know if you need anything else for the mark.
>
> Best,
> Jae-won

---

## Exhibit C: Swaption Trade Blotter — Haneul Capital Management

Source: HCM Trade Operations (as of 23-May-2026)

| Trade Ref | Option Type | Underlying Swap Tenor | Strike Rate | Notional (KRW bn) | Exercise | Counterparty |
|---|---|---|---|---|---|---|
| HCM-2026-041 | Payer | 24.47 years | 14.20% | 50.0 | European | KB Securities |
| HCM-2026-042 | Receiver | 24.47 years | 17.54% | 50.0 | European | Woori Securities |
| HCM-2026-043 | Payer | 10.00 years | 11.85% | 30.0 | European | Samsung Securities |

---

## Exhibit D: Trade Confirmation — HCM-2026-042

> **SWAPTION CONFIRMATION**
>
> Trade Reference: HCM-2026-042
> Trade Date: 15-Jan-2026
> Option Style: European
> Option Type: Receiver
> Buyer: Haneul Capital Management
> Seller: Woori Securities
>
> Underlying: KRW fixed-for-floating interest rate swap
> Swap Tenor: 24.47 years (from option expiry)
> Fixed Rate (Strike): 17.54%
> Floating Rate: 3M CD rate
>
> Option Expiry: 24.47 years from trade date
> Settlement: Cash (ISDA)
>
> Notional Amount: KRW 50,000,000,000
>
> This confirmation supersedes all prior communications regarding this trade.

---

## Exhibit E: Q1 2026 Swaption Volatility Estimates — Internal Risk Memo

> **From:** S. Lee, Risk Analytics — Haneul Capital Management
> **To:** Rates Desk Distribution
> **Date:** 28-Mar-2026
> **Subject:** Q1 2026 swaption vol surface update
>
> Team,
>
> Attached is the Q1 2026 update to our internal swaption volatility surface. Key estimates for the long-dated KRW receiver swaptions:
>
> | Tenor | Internal Vol Estimate (annualized) |
> |---|---|
> | 10Y | 18.40% |
> | 20Y | 20.75% |
> | 24–25Y | 22.50% |
> | 30Y | 24.10% |
>
> These are model-implied from our SABR calibration as of 28-Mar-2026. The surface has shifted materially since last quarter due to the BOK rate path repricing.
>
> — S. Lee

---

## Exhibit F: EUR/KRW Exchange Rates (COB 23-May-2026)

Source: Bloomberg / Reuters

| Rate Type | EUR/KRW |
|---|---|
| Spot | 1,498.25 |
| 1Y Forward | 1,512.40 |
| 2Y Forward | 1,527.80 |

NOTE: Rates are quoted as KRW per 1 EUR. These rates are relevant for cross-currency exposure reporting on the European investor base.

---

## Question

Using the data in Exhibits A through D (and referring to the forward swap rate table in Exhibit B to identify the current forward swap rate at the relevant tenor), compute the fair value of the **receiver swaption** (Trade Ref HCM-2026-042) under Black's model. Express your answer as a price per unit notional (i.e., as a fraction of notional, not in KRW). Show your full working.
