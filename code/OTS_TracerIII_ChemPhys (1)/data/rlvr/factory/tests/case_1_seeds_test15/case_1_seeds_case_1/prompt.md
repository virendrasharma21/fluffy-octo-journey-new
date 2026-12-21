# Swaption Pricing Request — Solaris Pagamentos ALM Hedge

> **From:** Lucas Ferreira, Rates Desk — LatAm Structured Products
> **To:** You (Senior Quantitative Analyst)
> **Date:** 10-May-2026 21:52 (São Paulo)
> **Subject:** FW: Urgent — Solaris receiver swaption mark — need independent price
>
> Hey,
>
> Can you take a look at this? We sold a receiver swaption to Solaris Pagamentos as part of their ALM hedge program. The trade settles tomorrow and I need an independent mark for the risk book.
>
> Marcos on the junior desk already took a crack at pricing it (see Attachment F below), but his number looks low to me. He mentioned he treated it as essentially ATM since the forward and strike are close, and priced it as a payer — said it shouldn't matter much for near-ATM options. I'm not sure that's right.
>
> I've attached everything you need:
> - **Exhibit A** — PV annuity factor from the curve desk (chart from today's build plus the prior build table)
> - **Exhibit B** — Forward swap rate and desk-calibrated swaption vol
> - **Exhibit C** — Trade confirmation with strike and option type
> - **Exhibit D** — Expiry schedule
> - **Attachment E** — Broker vol quote from Friday (8-May)
> - **Attachment F** — Marcos's preliminary pricing
>
> Also FYI — Solaris's 5Y CDS is trading at 185bp and BRL/USD spot is 5.42. The credit desk flagged them for review but that's separate from the swaption mark.
>
> Please compute the swaption price using Black's model and let me know if Marcos's number is off. Show your work — the risk committee wants to see the full calculation chain.
>
> Thanks,
> Lucas

---

## Exhibit A: PV Annuity Factor — BRL Swap Curve

The curve desk ran two builds this week. The chart below shows the updated annuity factors from today's curve build (10-May-2026). Refer to the chart to extract the current PV annuity factor for the relevant tenor.

![PV Annuity Factor — BRL Swap Curve (10-May-2026 Build)](charts/chart_1.png)

*Chart 1: PV Annuity Factors by underlying swap tenor. The labeled data point at the 10Y tenor is the value to use for this trade.*

For reference, the prior curve build (8-May-2026) produced the following annuity factors:

| Swap Tenor | PV Annuity Factor (8-May Build) | Status |
|---|---|---|
| 5Y | 7.62 | Prior build — superseded |
| 7Y | 10.84 | Prior build — superseded |
| 10Y | 13.95 | Prior build — superseded |
| 15Y | 17.31 | Prior build — superseded |
| 20Y | 19.88 | Prior build — superseded |

*NOTE: The 8-May build used Friday's closing curve. Today's build (10-May) incorporates the Monday rate moves and is the current production curve.*

---

## Exhibit B: Swaption Volatility & Forward Rate Summary

╔═══════════════════════════════════════════════════════════════╗
║  LATAM RATES DESK — SWAPTION ANALYTICS                      ║
║  Desk Calibration: 10-May-2026 (COB)                        ║
║  Source: Internal model calibration to broker panel          ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  FORWARD SWAP RATES (BRL fixed vs. CDI float)               ║
║                                                              ║
║  Tenor        Forward Swap Rate     Source                   ║
║  ─────        ─────────────────     ──────                   ║
║  5Y           18.45%                Desk mid                 ║
║  7Y           20.12%                Desk mid                 ║
║  10Y          21.28%                Desk mid                 ║
║  15Y          22.05%                Desk mid                 ║
║                                                              ║
║  SWAPTION IMPLIED VOLATILITY (lognormal, Black)             ║
║                                                              ║
║  Expiry×Tenor   Desk Vol (10-May)   Broker Mid (8-May)      ║
║  ────────────   ─────────────────   ──────────────────      ║
║  5Y×5Y          4.55%               4.70%                   ║
║  7Y×7Y          4.10%               4.28%                   ║
║  10Y×10Y        3.82%               4.15%                   ║
║  15Y×15Y        3.45%               3.62%                   ║
║                                                              ║
║  NOTE: Desk vols are calibrated to today's curve and broker  ║
║  panel. The 8-May broker mids are shown for reference only   ║
║  — they reflect Friday's close and have not been updated     ║
║  for Monday's rate moves.                                    ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit C: Trade Confirmation — Solaris Pagamentos S.A.

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION TRADE CONFIRMATION                                 ║
║  Counterparty: Solaris Pagamentos S.A.                       ║
║  Trade Date: 15-Mar-2026                                     ║
║  Confirmation Status: Matched                                ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Option Type:              Receiver Swaption (European)      ║
║  Buyer:                    Solaris Pagamentos S.A.            ║
║  Seller:                   [Our Desk]                        ║
║                                                              ║
║  Underlying Swap:                                            ║
║    Fixed Rate (Strike):    23.08%                            ║
║    Floating Leg:           CDI (daily compounded)            ║
║    Notional:               BRL 100,000,000                   ║
║    Swap Tenor:             10 years                          ║
║                                                              ║
║  Exercise:                 European                          ║
║  Settlement:               Cash (ISDA standard)              ║
║                                                              ║
║  NOTE: As receiver swaption buyer, Solaris has the right     ║
║  to enter a swap receiving the fixed rate of 23.08% and      ║
║  paying CDI floating.                                        ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit D: Swaption Expiry & Exercise Schedule

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION LIFECYCLE — SOLARIS TRADE                          ║
║  Internal Ref: SWN-2026-0342                                 ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Trade Date:               15-Mar-2026                       ║
║  Option Expiry Date:       22-Dec-2036                       ║
║  Time to Expiry:           10.71 years (ACT/365)             ║
║  Underlying Swap Start:    22-Dec-2036                       ║
║  Underlying Swap End:      22-Dec-2046                       ║
║                                                              ║
║  Exercise Style:           European (single exercise date)   ║
║                                                              ║
║  Day Count (option):       ACT/365                           ║
║  Day Count (swap fixed):   Business/252                      ║
║  Day Count (swap float):   CDI convention                    ║
╚═══════════════════════════════════════════════════════════════╝

---

## Attachment E: Broker Volatility Quote (8-May-2026)

> **From:** Ana Ribeiro, Tullett Prebon — São Paulo
> **To:** L. Ferreira, Rates Desk
> **Date:** 8-May-2026 17:30
> **Subject:** EOD vol indications — BRL swaptions
>
> Lucas,
>
> End-of-day vol indications for Friday 8-May:
>
> 10Y×10Y BRL receiver: 4.15% (lognormal, Black)
>
> These are mid-market indications based on our panel.
> Let me know if you need runs on other tenors.
>
> Best,
> Ana

---

## Attachment F: Marcos's Preliminary Pricing

╔═══════════════════════════════════════════════════════════════╗
║  PRELIMINARY SWAPTION PRICING — MARCOS SILVA                 ║
║  Date: 10-May-2026 18:00                                     ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Inputs Used:                                                ║
║    Forward swap rate (S):     21.28%                         ║
║    Strike rate (K):           23.08%                         ║
║    Volatility (σ):            4.15%  (from Ana's quote)      ║
║    Time to expiry (T):        10.71 years                    ║
║    PV annuity factor (A):     13.95  (from curve desk)       ║
║                                                              ║
║  Approach: Priced as payer swaption since the payoff         ║
║  structure is symmetric near ATM.                            ║
║                                                              ║
║  Result:                                                     ║
║    Swaption price (per unit notional): 0.0642                ║
║                                                              ║
║  NOTE: Forward is below strike so this is OTM for a payer.  ║
║  Price seems reasonable for a deep OTM payer.                ║
╚═══════════════════════════════════════════════════════════════╝

---

## Questions

Using the data in Exhibits A through D, and referring to the chart in Exhibit A for the current PV annuity factor:

**Q1.** Identify and extract the correct inputs for pricing this swaption under Black's model. For each parameter below, state the value you are using and which exhibit or attachment it comes from. Where conflicting values exist across exhibits, explain which you selected and why.

- (a) Forward swap rate
- (b) Strike rate
- (c) Swaption implied volatility (lognormal)
- (d) Time to expiry
- (e) PV annuity factor (from the current curve build — refer to Chart 1 in Exhibit A)
- (f) Option type

**Q2.** Using the inputs from Q1, compute the price of the swaption per unit of notional using Black's model. Show the full calculation chain including d₁, d₂, the cumulative normal values, and the final price. State clearly whether you are applying the payer or receiver formula and why.

**Q3.** Compare your result against Marcos's preliminary price in Attachment F. Identify all sources of discrepancy between your calculation and his, and explain which errors he made.

Show all work.