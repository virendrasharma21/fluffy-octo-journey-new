# Swaption Pricing — Nordvik Industrigruppen AB

Hi, I need help pricing a swaption for our rates book. We have a European payer swaption on a 7-year SEK interest rate swap with Nordvik Industrigruppen AB as the counterparty. The trade was executed last week and I need to mark it to market as of today (23 May 2026). My colleague Marcus already took a crack at this but I want to verify his numbers independently before we submit the P&L.

I'm going to share the relevant data below. Some of it comes from different sources and there may be version issues — we had a few rounds of negotiation on the strike before the deal closed. Also, our desk has a cross-currency swap with the same counterparty (EUR leg), so some of the valuation reports include EUR-denominated figures alongside the SEK ones. The swaption itself is entirely SEK-denominated.

---

## Exhibit A — Swap Valuation Report: PV Annuity Factor

> **Source:** Nordvik Rates Desk — Swap Analytics Engine
> **Valuation Date:** 23-May-2026
> **Reference:** Nordvik 7Y IRS — Annuity Factors

| Leg | Currency | PV of Annuity Factor |
|-----|----------|---------------------|
| SEK fixed leg | SEK | 26.79 |
| EUR cross-currency leg | EUR | 24.31 |

NOTE: The EUR annuity factor relates to the cross-currency swap on the same counterparty, not to the swaption being priced.

---

## Exhibit B — Broker Confirmation: Mid-Market Parameters

> **From:** SEB Inter-dealer Broker Desk
> **To:** Nordvik Rates Trading
> **Date:** 23-May-2026 09:15 CET
> **Subject:** Mid-market indications — Nordvik 7Y SEK swap

Current mid-market parameters as of this morning:

| Parameter | Value |
|-----------|-------|
| 7-year SEK forward swap rate | 16.13% |
| Swaption implied volatility (7Y into expiry, ATM) | 3.95% |

These are live broker indications and supersede any prior calibration outputs.

---

## Exhibit C — Executed Term Sheet (FINAL)

> **NORDVIK INDUSTRIGRUPPEN AB — SWAPTION TERM SHEET**
> **Status: EXECUTED — FINAL**
> **Execution Date:** 16-May-2026
> **Counterparties:** Vanguard Nordic Fixed Income Fund / Nordvik Industrigruppen AB

| Term | Detail |
|------|--------|
| Option type | Payer swaption |
| Underlying | 7-year SEK fixed-for-floating interest rate swap |
| Strike rate | 12.46% |
| Exercise style | European |
| Notional | SEK 100,000,000 |
| Settlement | Physical delivery |

This term sheet is the final executed version. All prior drafts are superseded.

---

## Exhibit D — Trade Blotter Extract

> **Source:** Nordvik Rates Desk — Trade Management System
> **Extraction Date:** 23-May-2026

| Field | Value |
|-------|-------|
| Trade ID | NRD-SW-2026-0847 |
| Product | European payer swaption |
| Underlying tenor | 7 years |
| Time to option expiry | 1.65 years |
| Valuation date | 23-May-2026 |
| Counterparty | Nordvik Industrigruppen AB |

---

## Exhibit E — Volatility Surface Calibration (April 2026)

> **Source:** Nordvik Quant Desk — Monthly Vol Surface Calibration
> **Calibration Date:** 18-Apr-2026
> **Status:** Superseded by live broker indications

| Expiry | Underlying Tenor | Implied Vol (lognormal) |
|--------|-------------------|------------------------|
| 1Y | 5Y | 4.20% |
| 1Y | 7Y | 4.55% |
| 1.5Y | 7Y | 4.80% |
| 2Y | 7Y | 5.10% |
| 2Y | 10Y | 5.45% |

NOTE: This calibration is from 18-Apr-2026. For mark-to-market purposes, use current broker indications when available.

---

## Exhibit F — Draft Term Sheet (SUPERSEDED)

> **NORDVIK INDUSTRIGRUPPEN AB — SWAPTION TERM SHEET**
> **Status: DRAFT — SUPERSEDED**
> **Draft Date:** 02-May-2026

| Term | Detail |
|------|--------|
| Option type | Payer swaption |
| Underlying | 7-year SEK fixed-for-floating interest rate swap |
| Strike rate | 13.10% |
| Exercise style | European |
| Notional | SEK 100,000,000 |

⚠️ WATERMARK: DRAFT — NOT FOR EXECUTION. This draft was superseded by the final term sheet dated 16-May-2026.

---

## Exhibit G — Desk Quick Reference Memo

> **From:** K. Johansson, Head of Rates Structuring
> **To:** Rates Trading Desk
> **Date:** 10-Jan-2026
> **Subject:** Swaption pricing — quick reference

For European swaptions under Black's model, the payer swaption price is:

V_payer = A × [F × N(d1) − K × N(d2)]

where:
- A = present value of the annuity (swap fixed-leg PV factor)
- F = forward swap rate
- K = strike rate
- d1 = ln(F/K) / (σ√T)
- d2 = d1 − σ√T

This is the standard desk formula. Use the broker-confirmed vol and the executed strike.

---

## Exhibit H — FX Rate Table

> **Source:** Nordvik Treasury — Daily FX Fixings
> **Date:** 23-May-2026

| Pair | Spot Rate |
|------|-----------|
| EUR/SEK | 11.4250 |
| USD/SEK | 10.2175 |
| GBP/SEK | 13.0840 |

NOTE: FX rates are provided for cross-currency valuation purposes. The swaption under analysis is a single-currency SEK instrument.

---

## Exhibit I — Marcus Lindgren's Preliminary Calculation

> **From:** M. Lindgren, Junior Rates Analyst
> **To:** Rates Trading Desk
> **Date:** 22-May-2026 18:30
> **Subject:** Preliminary swaption mark — NRD-SW-2026-0847

Hi team,

I ran the numbers on the Nordvik payer swaption. Used the vol from our April calibration (4.80% for the 1.5Y×7Y bucket — closest match to our expiry) and the strike from the term sheet I had on file (13.10%). Here's what I got:

- Forward swap rate: 16.13%
- Strike: 13.10%
- Vol: 4.80%
- Time to expiry: 1.65 years
- PV annuity: 26.79
- **Swaption price: 0.8145**

I used the formula from Kalle's desk memo (Exhibit G). Let me know if this looks right.

Marcus

---

See the chart below showing the recent evolution of the 7Y SEK swaption implied volatility. The broker's current indication (Exhibit B) corresponds to the most recent data point.

![7Y SEK Swaption Implied Volatility — 6-Month History](charts/chart_1.png)

---

## Questions

**Q1.** Using the data from Exhibits A through D, and referring to the implied volatility chart above to confirm the current volatility level, compute the fair value of the European payer swaption under Black's model. Where data conflicts exist across exhibits, use the most current and authoritative source. Show your full working.

**Q2.** Compare your result against Marcus's preliminary calculation in Exhibit I. Identify all discrepancies between your inputs and his, explain the source of each difference, and state which inputs are correct and why.