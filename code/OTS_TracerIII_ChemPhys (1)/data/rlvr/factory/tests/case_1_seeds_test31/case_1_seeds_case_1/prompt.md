# CBE Reserves Management — Swaption Valuation

You are given the following data for the Central Bank of the Emirates (CBE) reserves management desk. The desk has entered into a swaption position as part of its interest rate hedging programme. All risk reports for the reserves portfolio are denominated in Japanese yen (JPY). The valuation date is 19 September 2025.

---

## Exhibit A: CBE Rates Desk — Internal Swaption Valuation Model Output

╔═══════════════════════════════════════════════════════════════════╗
║  CBE RATES DESK — INTERNAL MODEL RUN                            ║
║  Model: Black (lognormal) swaption pricer v4.2                  ║
║  Run Date: 30-Jun-2025                                          ║
║  Underlying: 3.5Y × 5Y EUR-denominated payer swaption           ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Forward Swap Rate (S):              8.72%                      ║
║  PV of Annuity Factor (A):           51.20                      ║
║  Swaption Normal Vol (desk calib.):  415 bps (= 4.15%)          ║
║  Strike Rate (K):                    287 bps (= 2.87%)          ║
║  Option Expiry:                      3.5 years                  ║
║  Option Style:                       European                   ║
║  Option Type:                        Payer                      ║
║                                                                 ║
║  Model Price (USD per unit notional): 3.0842                    ║
║                                                                 ║
║  Validated by: M. Al-Rashid, Quant Analytics                    ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit B: Interdealer Broker Confirmation — Swaption Parameters

╔═══════════════════════════════════════════════════════════════════╗
║  INTERDEALER BROKER — TRADE CONFIRMATION                        ║
║  Broker: ICAP / TP-ICAP                                         ║
║  Confirmation Date: 18-Sep-2025                                 ║
║  Status: EXECUTED                                               ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Instrument:          European Payer Swaption                   ║
║  Underlying Swap:     5-Year USD Fixed-for-Floating             ║
║  Option Expiry:       3.5 years from trade date                 ║
║  Notional:            USD (per unit)                             ║
║                                                                 ║
║  Forward Swap Rate (S):        954 bps  (= 9.54%)              ║
║  Strike Rate (K):              287 bps  (= 2.87%)              ║
║  PV of Annuity Factor (A):     49.64                            ║
║                                                                 ║
║  Pricing Model:       Black (lognormal)                         ║
║  Volatility:          See broker volatility surface              ║
║                       (provided separately)                     ║
║                                                                 ║
║  Settlement:          Cash                                      ║
║  Confirmed by:        J. Nakamura, ICAP Rates Desk              ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit C: Swaption Term Sheet — Draft

╔═══════════════════════════════════════════════════════════════════╗
║  SWAPTION TERM SHEET                                            ║
║  Draft — Subject to Final Negotiation                           ║
║  Date: 02-Sep-2025                                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Buyer:               Central Bank of the Emirates              ║
║  Seller:              Global Markets Counterparty               ║
║  Type:                European Payer Swaption                   ║
║  Underlying:          5-Year USD IRS                            ║
║  Expiry:              3.5 years                                 ║
║  Strike Rate:         315 bps  (= 3.15%)                        ║
║                                                                 ║
║  NOTE: Strike subject to adjustment at execution.               ║
║  Final terms to be confirmed by ICAP upon trade date.           ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit D: Email — Senior Rates Trader

> **From:** H. Al-Mansoori, Senior Rates Trader — CBE
> **To:** Reserves Management Desk
> **Date:** 19-Sep-2025 07:15
> **Subject:** RE: Swaption vol input for today's valuation
>
> Team,
>
> For the 3.5Y × 5Y payer swaption valuation, use 415 basis points
> (4.15%) for the lognormal vol. That's the flat vol from our Q2
> calibration and it's been stable — I checked the screen yesterday
> afternoon and it looked about right. No need to re-pull from the
> broker surface; the desk number should be fine.
>
> Regards,
> Hamad

---

## Exhibit E: Broker Swaption Implied Volatility Surface

The broker (ICAP) provided the following implied volatility surface as of COB 18-Sep-2025. Volatilities are lognormal (Black) and expressed in percent.

![Swaption Implied Volatility Surface — ICAP, COB 18-Sep-2025](charts/chart_1.png)

---

## Questions

**Q1.** Compute the fair value of the payer swaption in USD per unit notional using Black's model. Show your full working.

**Q2.** Convert the swaption fair value into JPY for the reserves portfolio risk report. Show your full working.