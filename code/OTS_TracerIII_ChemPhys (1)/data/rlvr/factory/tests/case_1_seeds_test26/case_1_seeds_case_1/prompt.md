# ZAR Swaption Valuation — SNRA Reserve Management

You are given the following data for Swiss National Reserve Analytics (SNRA), which manages a portion of its foreign reserve portfolio through ZAR-denominated interest rate derivatives. SNRA reports all risk metrics and valuations in Swiss Francs (CHF) for internal compliance and board reporting purposes. The valuation date is 17 October 2025.

---

## Exhibit A: SARB Swap Curve — PV Annuity Factors

Source: South African Reserve Bank / Bloomberg  
As of: 17-Oct-2025 (confirmed by Treasury Desk, COB)

| Tenor (Years) | PV Annuity Factor |
|---|---|
| 2 | 1.92 |
| 3 | 2.84 |
| 4 | 4.65 |
| 5 | 5.38 |
| 7 | 7.02 |
| 10 | 9.15 |

---

## Exhibit B: ZAR Interest Rate Swap Market — Forward Swap Rates

Source: ICAP / Bloomberg  
As of: 17-Oct-2025

Forward rates into a 5-year underlying swap:

| Option Expiry (Years) | Forward Swap Rate |
|---|---|
| 1 | 7.42% |
| 2 | 6.85% |
| 3 | 5.23% |
| 4 | 0.81% |
| 5 | 0.98% |
| 7 | 1.12% |

NOTE: Rates expressed as annual percentages. The 4-year expiry forward swap rate corresponds to the 4Yx5Y forward starting swap.

---

## Exhibit C: Swaption Trade Ticket

╔═══════════════════════════════════════════════════════════════╗
║  SNRA — SWAPTION TRADE CONFIRMATION                         ║
║  Trade Reference: SWP-2025-0471                             ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Option Type:              Payer (European)                 ║
║  Notional:                 ZAR 500,000,000                  ║
║  Strike Rate:              29.22%                           ║
║  Underlying Swap Tenor:    5 years                          ║
║  Settlement:               Cash                             ║
║  Counterparty:             Standard Bank of South Africa    ║
║                                                             ║
║  NOTE: All cash flows and premium in ZAR.                   ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit D: ZAR Swaption Implied Volatility — 5Y Underlying

Source: ICAP Broker Composite  
As of: 17-Oct-2025

Refer to the implied volatility chart below for the 5-year underlying ZAR swaption across option expiries.

![ZAR Swaption Implied Volatility — 5Y Underlying (17-Oct-2025)](charts/chart_1.png)

---

## Exhibit E: Prior Analysis Memo — M. van der Merwe

> **From:** M. van der Merwe, Junior Analyst — SNRA Derivatives Desk  
> **To:** Valuation Team  
> **Date:** 30-Sep-2025  
> **Subject:** Preliminary valuation — SWP-2025-0471
>
> Team,
>
> I ran a quick preliminary valuation on the SWP-2025-0471 swaption using the September curve snapshot. Here are my inputs and result:
>
> - PV Annuity Factor: 4.85 (from September 2025 SARB curve)
> - Forward Swap Rate: 0.81%
> - Implied Volatility: 5.20% (from September broker screen)
> - Strike: 29.22%
> - Time to Expiry: 4.28 years
>
> I applied the standard Black formula. Since the strike is well above the forward rate, I treated this as a receiver-type payoff structure — the value comes from the strike exceeding the forward. My preliminary premium came out to approximately ZAR 0.0347 per unit of notional.
>
> Happy to discuss if anyone wants to cross-check. Note that I used the September data since the October curve wasn't published yet.
>
> — Marius

---

## Exhibit F: Swaption Expiry Calendar — SNRA Book

As of: 17-Oct-2025

| Trade Reference | Underlying | Time to Expiry (Years) |
|---|---|---|
| SWP-2025-0312 | 5Y ZAR IRS | 2.15 |
| SWP-2025-0389 | 5Y ZAR IRS | 3.50 |
| SWP-2025-0471 | 5Y ZAR IRS | 4.28 |
| SWP-2025-0502 | 5Y ZAR IRS | 5.75 |

---

## Questions

**Q1.** Using Black's model, compute the fair value premium (per unit of notional) for the swaption referenced as SWP-2025-0471. Use the implied volatility from the broker composite chart in Exhibit D for the relevant expiry. Show your full working.

**Q2.** SNRA's compliance framework requires all derivative valuations to be reported in CHF. Convert your result from Q1 into CHF. Show the exchange rate you used and your reasoning for selecting it.