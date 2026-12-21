# Grindelwald Family Office AG — Swaption Valuation

You are given the following data for Grindelwald Family Office AG, a Zurich-based family office. The office holds a European payer swaption position that was structured in late 2025. The compliance team requires all derivative positions to be marked to market and reported in Norwegian krone (NOK) for the consolidated risk book as of 9 January 2026.

---

## Exhibit A: Swaption Term Sheet (Confirmed)

╔═══════════════════════════════════════════════════════════════╗
║  GRINDELWALD FAMILY OFFICE AG — SWAPTION TERM SHEET          ║
║  Structuring Desk: Helvetia Capital Markets                  ║
║  Confirmation Date: 8-Jan-2026                               ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  Trade Type:              European Payer Swaption             ║
║  Notional:                EUR 50,000,000                      ║
║  Option Expiry:           13.78 years from valuation date     ║
║  Strike Rate:             16.26%                              ║
║  Underlying Swap Tenor:   5 years (starting at option expiry) ║
║  Day Count:               30/360                              ║
║  Settlement:              Cash-settled                        ║
║  Exercise Style:          European                            ║
║                                                               ║
║  PV of Annuity Factor:    2.59                                ║
║  (per EUR 1 notional, as of valuation date)                   ║
║                                                               ║
║  Pricing Model:           Black's model (lognormal)           ║
║                                                               ║
║  NOTE: All rates are expressed as decimals in the pricing     ║
║  model (e.g., 16.26% = 0.1626). The annuity factor has been  ║
║  computed from the current EUR swap curve.                    ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit B: Broker Rate Indication

> **From:** M. Kessler, Rates Sales — Berghaus Securities AG
> **To:** Grindelwald Family Office — Trading Desk
> **Date:** 15-Dec-2025
> **Subject:** Indicative forward swap rates
>
> Team,
>
> As requested, here are our indicative mid-market forward swap rates
> for the EUR 5Y swap starting in ~14 years:
>
> Forward swap rate (mid): 5.18%
>
> These are indicative only and subject to market movement.
> Let me know if you need firm levels.
>
> Best,
> Markus

---

## Exhibit C: Rates Desk — Forward Swap Rate Confirmation

> **From:** A. Brunner, Rates Desk — Helvetia Capital Markets
> **To:** Grindelwald Family Office — Risk Management
> **Date:** 8-Jan-2026
> **Subject:** RE: Forward swap rate for swaption mark-to-market
>
> Confirmed forward swap rate for the 13.78Y × 5Y EUR swap
> as of COB 8-Jan-2026:
>
> Forward swap rate (mid): 4.72%
>
> This is the rate to use for the mark-to-market of the payer
> swaption per the term sheet. The December indication from
> Berghaus was stale — rates have moved materially since then.
>
> Regards,
> Andreas

---

## Exhibit D: Counterparty Credit Data

╔═══════════════════════════════════════════════════════════════╗
║  COUNTERPARTY CREDIT SUMMARY — HELVETIA CAPITAL MARKETS      ║
║  Source: Bloomberg / ICE                                     ║
║  As of: 8-Jan-2026                                           ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  CDS Spreads (mid):                                           ║
║    5-Year:    82 bp                                           ║
║    10-Year:   105 bp                                          ║
║                                                               ║
║  Credit Rating:  A+ (S&P) / A1 (Moody's)                     ║
║  Outlook:        Stable                                       ║
║                                                               ║
║  NOTE: Counterparty credit data is provided for CVA           ║
║  assessment purposes. The swaption is collateralized under    ║
║  a standard CSA with daily margining.                         ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit E: Internal Preliminary Analysis Memo

> **From:** L. Hartmann, Junior Analyst — Grindelwald Family Office
> **To:** Risk Management
> **Date:** 18-Nov-2025
> **Subject:** Preliminary swaption valuation — draft
>
> I ran a preliminary pricing on the payer swaption using Black's
> model. Parameters I used:
>
> - Forward swap rate: 5.18% (from Berghaus indication)
> - Strike: 15.26%
> - Volatility: 1.8% (from our Q3 vol surface)
> - Expiry: 13.78 years
> - PV annuity: 2.59
>
> The swaption is deeply out of the money — the forward rate is
> well below the strike. My preliminary price came out extremely
> small, essentially zero for practical purposes.
>
> I'll update once we get the confirmed rates for the January
> mark-to-market cycle.
>
> — Lukas

---

## Chart 1: EUR Swaption Lognormal Volatility Term Structure

The following chart shows the lognormal (Black) volatility for EUR payer swaptions across the expiry term structure, as of 8 January 2026. The volatilities are quoted for at-the-money forward strikes on the 5-year underlying swap.

![EUR Swaption Volatility Term Structure](charts/chart_1.png)

---

## Questions

**Q1.** Compute the fair value of the European payer swaption per EUR 1 notional using Black's model. Show your full working.

**Q2.** Convert the swaption fair value to Norwegian krone (NOK) for the consolidated risk book as of 9 January 2026. Show your full working.