# Cerro Blanco Capital Partners — Swaption Valuation

You are given the following data for Cerro Blanco Capital Partners, a Canadian-domiciled private equity fund with operations across Latin America. The fund's functional and reporting currency is Korean Won (KRW), reflecting its primary limited partner base. The fund's Mexico City desk recently entered into a swaption on a Mexican peso interest rate swap. You are asked to value this position as of 28 December 2021.

---

## Exhibit A: MXN Interest Rate Swap Market Data

Source: Bloomberg / Banorte Capital Markets

### Forward Swap Rates (Mid-Market)

| Date | Tenor | Forward Swap Rate | PV of Annuity Factor | Status |
|------|-------|-------------------|---------------------|--------|
| 2021-11-30 | 5Y | 7.23% | 4.21 | Indicative |
| 2021-11-30 | 10Y | 8.01% | 14.87 | Indicative |
| 2021-11-30 | 15Y | 9.12% | 37.44 | Indicative |
| 2021-11-30 | 20Y | 8.92% | 48.15 | Indicative |
| 2021-11-30 | 30Y | 9.15% | 62.30 | Indicative |
| 2021-12-27 | 5Y | 7.23% | 4.18 | Confirmed |
| 2021-12-27 | 10Y | 8.01% | 14.92 | Confirmed |
| 2021-12-27 | 15Y | 8.59% | 38.59 | Confirmed |
| 2021-12-27 | 20Y | 8.92% | 48.73 | Confirmed |
| 2021-12-27 | 30Y | 9.15% | 63.01 | Confirmed |

NOTE: November figures are end-of-month indicative levels from the prior fixing cycle. December figures reflect confirmed fixings as of COB 27-Dec-2021.

---

## Exhibit B: Swaption Trade Confirmation

```
╔═══════════════════════════════════════════════════════════════════╗
║  SWAPTION TRADE CONFIRMATION                                    ║
║  Counterparties: Cerro Blanco Capital Partners / Banorte S.A.   ║
║  Trade Date: 27-Dec-2021                                        ║
║  Valuation Date: 28-Dec-2021                                    ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Instrument:          European Receiver Swaption                ║
║  Underlying:          MXN fixed-for-floating interest rate swap  ║
║  Notional:            MXN 500,000,000                           ║
║  Currency:            Mexican Peso (MXN)                        ║
║                                                                 ║
║  Option Parameters:                                             ║
║  Exercise style:      European                                  ║
║  Option type:         Receiver (right to receive fixed)         ║
║  Strike rate:         16.61%                                    ║
║  Time to expiry:      14.31 years                               ║
║                                                                 ║
║  Underlying Swap:                                               ║
║  Swap tenor:          15 years                                  ║
║  Forward swap rate:   8.59% (per confirmed fixing 27-Dec-2021)  ║
║  PV of annuity:       38.59 (per unit notional)                 ║
║                                                                 ║
║  Pricing Model:       Black's model (lognormal forward rate)    ║
║  Volatility:          Per broker vol surface (see attached)     ║
║                                                                 ║
║  Settlement:          Cash                                      ║
║  Premium currency:    MXN                                       ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## Exhibit C: MXN Swaption Implied Volatility Surface

Source: ICAP / Banorte Derivatives Desk, as of COB 27-Dec-2021

The broker-provided implied volatility surface for MXN swaptions is shown below. Volatilities are quoted as lognormal (Black) vols.

![MXN Swaption Implied Volatility Surface](charts/chart_1.png)

---

## Exhibit D: Preliminary Pricing Memo — M. Reyes (Mexico City Desk)

> **From:** M. Reyes, Associate — Mexico City Desk
> **To:** Valuation Team
> **Date:** 27-Dec-2021 18:30
> **Subject:** Quick preliminary on the Banorte swaption
>
> Team,
>
> I ran a quick valuation on the Banorte swaption before heading out. Used Black's model with the following inputs:
>
> - Forward swap rate: 8.59%
> - Strike: 16.61%
> - Expiry: 14.31 years
> - Vol: 2.45% (pulled from the ATM surface for the 10Y expiry bucket — should be close enough for the 14Y point)
> - PV annuity: 38.59
> - Type: Payer swaption
>
> Got a premium of MXN 0.847 per unit notional. Seems reasonable given how far OTM the payer is at these rate levels.
>
> Let me know if you need me to refine anything tomorrow.
>
> — Miguel

---

## Questions

**Question 1.** Compute the fair value of the swaption described in the trade confirmation, per unit notional, using Black's model. Use the confirmed market data and the broker-provided volatility surface. Show your full working.

**Question 2.** The fund's compliance team requires all position valuations to be reported in KRW as of the valuation date. Convert your swaption premium from Question 1 into KRW. Show your full working.
