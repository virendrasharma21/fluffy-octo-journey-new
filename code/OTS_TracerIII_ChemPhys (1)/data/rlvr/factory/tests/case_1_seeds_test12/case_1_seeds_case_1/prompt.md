# Swaption Pricing — Huaxin Industrial Group

I need help pricing a European swaption on our CNY interest rate swap book. We have a 15-year option into a 20-year swap (15Y×20Y payer swaption) for Huaxin Industrial Group. My colleague Wei Chen ran a preliminary pricing last night but I want to verify his numbers using Black's model (the lognormal version). I think he may have used the wrong model variant.

I pulled together the relevant data from our systems. Let me share everything.

---

## Exhibit A: PV Annuity Factor — Huaxin CNY IRS Book

This is from our rates analytics platform. The annuity factor represents the present value of a basis point on the underlying swap.

╔═══════════════════════════════════════════════════════════════════╗
║  HUAXIN INDUSTRIAL — CNY IRS ANNUITY FACTORS                    ║
║  Source: Pinnacle Rates Analytics / CFETS                       ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Reference        As-Of Date       PV Annuity    Status         ║
║  ──────────────   ──────────────   ──────────    ──────────     ║
║  Q4 2025 Close    31-Dec-2025      29.44         Superseded     ║
║  Stress scenario  (hypothetical)   27.82         Scenario only  ║
║  Current (COB)    02-May-2026      31.09         Confirmed ✓    ║
║                                                                 ║
║  NOTE: Use the confirmed current figure for live pricing.       ║
║  Prior quarter values are retained for audit trail only.        ║
╚═══════════════════════════════════════════════════════════════════╝

I remember from last quarter's run the annuity factor was around 29.44 — rates have come in since then so the current number should be higher. The platform shows 31.09 as of COB 02-May-2026.

---

## Exhibit B: Swaption Volatility — ICAP Broker Confirmation

Here's the broker quote I received this morning from ICAP for the 15Y×20Y CNY swaption:

╔═══════════════════════════════════════════════════════════════════╗
║  ICAP — SWAPTION VOL QUOTE                                     ║
║  Counterparty: Huaxin Industrial Group                          ║
║  Trade Date: 02-May-2026                                        ║
║  Underlying: 15Y into 20Y CNY IRS                               ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Forward Swap Rate (mid):          21.40%  (0.214)              ║
║                                                                 ║
║  Implied Volatility:                                            ║
║    Lognormal (Black):              3.85%   (0.0385)             ║
║    Normal (Bachelier):             385 bps annualized           ║
║                                                                 ║
║  Quote Basis: Lognormal for Black model; Normal for Bachelier.  ║
║  Confirmed by: D. Liu, ICAP Shanghai                            ║
╚═══════════════════════════════════════════════════════════════════╝

Note: the 385 bps normal vol and the 3.85% lognormal vol are NOT the same thing — they're different model conventions. For Black's model we need the lognormal vol.

Also, I pulled a chart of historical swaption implied volatilities for this tenor from our analytics system. See Chart 1 below — it shows the lognormal implied vol over the past 18 months. The most recent data point on the chart is from late April, before the broker confirmed the current quote.

![Historical Swaption Implied Volatility — 15Y×20Y CNY](charts/chart_1.png)
*Chart 1: Historical lognormal implied volatility for 15Y×20Y CNY swaption. Source: Pinnacle Rates Analytics. Note: the final plotted point (late April) reflects the analytics system's interpolated estimate, not the confirmed broker quote.*

---

## Exhibit C: Swaption Contract Specifications

╔═══════════════════════════════════════════════════════════════════╗
║  SWAPTION TERM SHEET — HUAXIN INDUSTRIAL                        ║
║  Trade Reference: HX-SWN-2026-0504                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Option Style:              European                            ║
║  Option Type Parameter:     0.072                               ║
║  Strike Rate:               13.57%  (0.1357)                   ║
║  Underlying Swap Tenor:     20 years                            ║
║  Notional:                  CNY 500,000,000                     ║
║  Settlement:                Cash (ISDA)                         ║
║  Day Count:                 Act/365                             ║
║                                                                 ║
║  NOTE: The option type parameter (0.072) enters the Black       ║
║  pricing formula as a continuous weighting factor between        ║
║  payer and receiver exposures for this structured product.      ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit D: Swaption Expiry Schedule — Huaxin Book

╔═══════════════════════════════════════════════════════════════════╗
║  SWAPTION EXPIRY SCHEDULE — HUAXIN IRS BOOK                    ║
║  As of: 02-May-2026                                             ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Trade Ref         Tenor         Time to Expiry (years)         ║
║  ──────────────    ──────────    ─────────────────────           ║
║  HX-SWN-2024-01   2Y into 5Y    1.92                            ║
║  HX-SWN-2025-03   5Y into 10Y   4.83                            ║
║  HX-SWN-2025-07   10Y into 20Y  9.67                            ║
║  HX-SWN-2026-0504 15Y into 20Y  15.51                           ║
║                                                                 ║
║  NOTE: Expiry in years computed on Act/365 basis from           ║
║  02-May-2026 to each option expiry date.                        ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit E: Colleague's Preliminary Pricing Memo

> **From:** Wei Chen, Junior Rates Analyst
> **To:** Rates Desk
> **Date:** 01-May-2026 22:15
> **Subject:** Preliminary pricing — Huaxin 15Y×20Y swaption
>
> Team,
>
> I ran a quick pricing on the Huaxin swaption using the normal (Bachelier) model since it's more robust in the current low-vol environment. The Bachelier model prices the swaption as:
>
> Price = PV_annuity × σ_N × √T × [d × N(d) + n(d)]
>
> where d = (S − K) / (σ_N × √T), σ_N is the normal vol in absolute terms, and N(·) and n(·) are the standard normal CDF and PDF.
>
> Using:
> - PV annuity: 31.09
> - Forward swap rate: 21.40%
> - Strike: 13.57%
> - Normal vol: 385 bps (annualized)
> - Time to expiry: 15.51 years
> - Option type parameter: 0.072
>
> I get a swaption price of approximately **0.000289** (as a fraction of notional).
>
> Let me know if this looks right. I can update if the desk wants Black's model instead.
>
> — Wei

---

## Questions

Using the data from Exhibits A through D, and Black's lognormal swaption pricing model:

**Q1.** Identify and extract the correct input parameters for the Black swaption pricing model from the exhibits. For each parameter, state which exhibit you are using and why. Specifically identify:
- The PV annuity factor (from Exhibit A)
- The forward swap rate (from Exhibit B)
- The lognormal implied volatility (from Exhibit B)
- The strike rate (from Exhibit C)
- The option type parameter (from Exhibit C)
- The time to expiry (from Exhibit D)

Refer to Chart 1 for context on recent volatility levels, but note the distinction between the chart's interpolated estimate and the confirmed broker quote.

**Q2.** Compute the Black swaption price using the parameters identified in Q1. Show the full calculation including d1, d2, N(d1), N(d2), and the final price expressed as a fraction of notional. Show your work.

**Q3.** Compare your result against Wei Chen's preliminary pricing in Exhibit E. Identify the source of any discrepancy and explain why the two prices differ. Comment on whether payer-receiver parity is relevant to validating your result.

Show all intermediate calculations with at least four significant figures.