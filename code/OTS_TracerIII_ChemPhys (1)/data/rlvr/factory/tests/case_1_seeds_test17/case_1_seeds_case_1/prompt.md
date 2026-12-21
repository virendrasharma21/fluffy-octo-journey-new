# Nordfjord Capital Management AS — Swaption Valuation

You are given the following data for Nordfjord Capital Management AS, a Norwegian hedge fund. The rates desk needs a fair-value estimate for one of the swaption positions in the book. Use the data below to answer the question that follows.

---

## Exhibit A: Annuity Factor Schedule — Nordfjord Swaption Book

╔══════════════════════════════════════════════════════════════════════╗
║  NORDFJORD CAPITAL — SWAPTION ANNUITY FACTORS                      ║
║  Source: Swap Curve Analytics / Bloomberg SWPM                     ║
║  As of: 09-May-2026                                                ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  Position ID              Underlying Tenor    PV Annuity Factor    ║
║  ───────────────────────   ────────────────    ─────────────────    ║
║  REF-NFC-2026-RCV          20Y swap             37.95              ║
║  REF-NFC-2026-PAY          10Y swap             34.12              ║
║                                                                    ║
║  NOTE: Annuity factors computed from the NOK OIS curve as of       ║
║  COB 09-May-2026. The REF-NFC-2026-PAY position is under           ║
║  separate review by the payer desk and is not part of this         ║
║  valuation request.                                                ║
╚══════════════════════════════════════════════════════════════════════╝

---

## Exhibit B: Swaption Volatility & Forward Swap Rate — Desk Confirmation

╔══════════════════════════════════════════════════════════════════════╗
║  NORDFJORD CAPITAL — RATES DESK VOLATILITY CONFIRMATION            ║
║  Underlying: 20Y NOK IRS                                          ║
║  Expiry bucket: ~13Y                                               ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  FORWARD SWAP RATE                                                 ║
║  Current 20Y forward swap rate (as of 09-May-2026):   2.42%       ║
║  Source: Bloomberg ICSV, confirmed by rates desk                   ║
║                                                                    ║
║  SWAPTION IMPLIED VOLATILITY (lognormal, annualized)               ║
║                                                                    ║
║  Date              Source                   Vol (%)                ║
║  ──────────────    ─────────────────────    ───────                ║
║  14-Mar-2026       Broker indication         4.18%                ║
║                    (Nordea Markets)                                ║
║  09-May-2026       Desk mark, confirmed      3.51%                ║
║                    by K. Lindgren & rates                          ║
║                    desk (final for Q1 book)                        ║
║                                                                    ║
║  NOTE: The March broker indication was a pre-hedging quote and     ║
║  is no longer representative. Use the 09-May-2026 desk mark for   ║
║  all current valuations.                                           ║
╚══════════════════════════════════════════════════════════════════════╝

Refer also to the historical volatility chart below (Exhibit E) for the 13Y expiry bucket. The most recent monthly observation on the chart corresponds to the desk-confirmed figure.

---

## Exhibit C: Position Detail — REF-NFC-2026-RCV

╔══════════════════════════════════════════════════════════════════════╗
║  SWAPTION TERM SHEET                                               ║
║  Position: REF-NFC-2026-RCV                                       ║
║  Counterparty: DNB Markets                                        ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  Option type:                  Receiver (European exercise)        ║
║  Underlying swap:              20Y NOK IRS (fixed vs 3M NIBOR)    ║
║  Notional:                     NOK 500,000,000                    ║
║  Strike rate:                  2,585 basis points                  ║
║  Time to expiry:               13.27 years                        ║
║  Settlement:                   Cash (ISDA standard)               ║
║  Day count (fixed leg):        30/360                              ║
║                                                                    ║
║  NOTE: Strike of 2,585 bps = 25.85% in decimal terms.             ║
╚══════════════════════════════════════════════════════════════════════╝

---

## Exhibit D: Nordfjord Swaption Portfolio — Active Positions

╔══════════════════════════════════════════════════════════════════════════════╗
║  NORDFJORD CAPITAL — SWAPTION PORTFOLIO BLOTTER                            ║
║  As of: 09-May-2026                                                        ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  Position ID           Type       Strike    Expiry (yrs)  PV Ann.  Vol     ║
║  ───────────────────   ────────   ──────    ────────────  ───────  ─────   ║
║  REF-NFC-2026-RCV      Receiver   0.2585    13.27         37.95    *       ║
║  REF-NFC-2026-PAY      Payer      0.0380     5.00         34.12    4.18%   ║
║                                                                            ║
║  * Volatility for REF-NFC-2026-RCV: see Exhibit B (desk confirmation).     ║
║                                                                            ║
║  NOTE: The payer position (REF-NFC-2026-PAY) uses the March broker         ║
║  indication (4.18%) as its vol input — this is appropriate for that        ║
║  position's tenor/expiry bucket but NOT for the receiver position.         ║
╚══════════════════════════════════════════════════════════════════════════════╝

---

## Exhibit E: 13Y Expiry Swaption Implied Volatility — Historical Chart

![13Y Expiry Swaption Implied Volatility (Monthly, Jan 2025 – May 2026)](charts/chart_1.png)

*Source: Bloomberg VCUB, Nordfjord Rates Desk. The rightmost data point (May 2026) is the desk-confirmed mark used for current valuations. Refer to this chart to verify the current implied volatility for the 13Y expiry bucket.*

---

## Exhibit F: Email from K. Lindgren — Receiver Swaption Pricing Note

> **From:** K. Lindgren, Senior Rates Trader — Nordfjord Capital
> **To:** Valuation Desk
> **Date:** 09-May-2026 08:15
> **Subject:** RE: Receiver swaption formula for the book
>
> Team,
>
> For the receiver swaption valuation, the Black model formula is:
>
> Receiver Premium = PV_annuity × [ K × N(d₂) − S × N(d₁) ]
>
> where:
>   d₁ = [ ln(S/K) + ½σ²T ] / (σ√T)
>   d₂ = d₁ − σ√T
>   S = forward swap rate, K = strike, σ = lognormal vol, T = time to expiry
>
> I've used this in every book I've run for the past eight years. It's the
> standard Black (1976) result adapted for swaptions.
>
> Let me know if you need anything else.
>
> — Kristian

---

## Exhibit G: Nordfjord Q1 2026 — Derivatives Valuation Checklist

╔══════════════════════════════════════════════════════════════════════╗
║  NORDFJORD CAPITAL — DERIVATIVES VALUATION CHECKLIST               ║
║  Prepared by: Compliance & Risk Control                            ║
║  Review period: Q1 2026                                            ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  1. □  Confirm annuity factors sourced from current OIS curve      ║
║  2. □  Verify forward swap rate against Bloomberg ICSV             ║
║  3. □  Receiver swaption formula validated per K. Lindgren's       ║
║        pricing note (email 09-May-2026): Premium = PV_annuity ×    ║
║        [K × N(d₂) − S × N(d₁)]                                    ║
║  4. □  Volatility input matches desk-confirmed mark (not stale     ║
║        broker quotes)                                              ║
║  5. □  European exercise confirmed for all positions               ║
║                                                                    ║
║  Sign-off: Risk Officer + Head of Trading                          ║
╚══════════════════════════════════════════════════════════════════════╝

---

## Questions

**Q1.** Using the data from Exhibits A through E, compute the fair value (premium) of the receiver swaption position REF-NFC-2026-RCV under Black's (1976) model.

Specifically:

**(a)** Identify and state each input parameter: the forward swap rate (from Exhibit B), the strike rate (from Exhibit C), the lognormal volatility (from Exhibit B, verified against the chart in Exhibit E), the time to expiry (from Exhibit C), and the PV annuity factor (from Exhibit A). Where conflicting values exist across exhibits, state which value you are using and why.

**(b)** Compute d₁ and d₂.

**(c)** Compute the receiver swaption premium. Note that Exhibit F and Exhibit G reference a specific formula — evaluate whether that formula is correct before applying it. If you find an error, state the correct formula and use it.

Show all intermediate calculations to at least four decimal places.