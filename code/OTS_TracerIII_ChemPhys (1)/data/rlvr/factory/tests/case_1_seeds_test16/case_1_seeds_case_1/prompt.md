# Meridian Capital Group — Swaption Valuation Assessment

Meridian Capital Group's treasury desk executed a European receiver swaption on 08-May-2026 as part of a liability-driven investment overlay for its pension obligations. The trade settles T+1 and the desk needs an independent mark-to-market valuation for the end-of-day risk book.

The rates desk has confirmed the current market parameters. However, the internal risk system still reflects Q1 2026 calibration data, and a junior trader on the desk prepared a preliminary pricing note earlier today using what he described as "the latest parameters from the risk system." The head of rates trading has asked you to produce the definitive valuation using confirmed market data.

---

## Exhibit A: Swap Curve Analytics — PV Annuity Factor

Source: Meridian Rates Desk / Bloomberg SWPM  
Confirmed by: A. Lindqvist, Head of Rates Trading  
As of: COB 09-May-2026

╔═══════════════════════════════════════════════════════════════╗
║  SWAP CURVE — ANNUITY FACTOR COMPUTATION                    ║
║  Underlying swap: USD fixed-for-floating                    ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Discount curve:              USD OIS (SOFR)                ║
║  Forward projection curve:    USD SOFR Term                 ║
║  Swap tenor:                  30 years                      ║
║  Payment frequency:           Semi-annual                   ║
║  Day count:                   30/360                        ║
║                                                             ║
║  PV of Annuity Factor (A₀):  45.27                          ║
║                                                             ║
║  Computation: Sum of discount factors × accrual fractions   ║
║  across all fixed-leg payment dates.                        ║
║                                                             ║
║  NOTE: Confirmed by rates desk as of COB 09-May-2026.      ║
║  The Q1 risk system shows an annuity factor of 42.50 —      ║
║  that figure reflects the prior quarter's curve and has     ║
║  not been updated.                                          ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit B: Swaption Market Data — COB 09-May-2026

Source: Meridian Rates Desk / ICAP Broker Confirmation  
Confirmed by: A. Lindqvist, Head of Rates Trading  
As of: COB 09-May-2026

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION MARKET DATA                                       ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Parameter                  Value       Status              ║
║  ─────────────────────────  ──────────  ──────────────────  ║
║  Forward Swap Rate (S₀)     5.24%       Confirmed (COB)     ║
║  Forward Swap Rate          5.80%       Prior session       ║
║                                         indicative — do     ║
║                                         NOT use for marks   ║
║  Swaption Implied Vol (σ)   4.37%       Confirmed (COB)     ║
║  Swaption Implied Vol       20.80%      Q1 risk system      ║
║                                         calibration —       ║
║                                         STALE               ║
║                                                             ║
║  NOTE: The 5.80% and 20.80% figures are from the Q1 2026   ║
║  calibration cycle. Rates have moved materially since then. ║
║  Use only COB-confirmed values for the risk book.           ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit C: Swaption Term Sheet — Trade Reference MRD-2026-0547

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION TERM SHEET                                        ║
║  Trade Reference: MRD-2026-0547                             ║
║  Counterparty: Vanguard Horizon Pension Fund                ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Option Type:                 Receiver Swaption             ║
║  Exercise Style:              European                      ║
║  Buyer:                       Meridian Capital Group        ║
║  Seller:                      Vanguard Horizon Pension Fund ║
║                                                             ║
║  Underlying Swap:                                           ║
║    Fixed Rate (Strike, K):    24.97%                        ║
║    Floating Leg:              USD SOFR (3M compounded)      ║
║    Notional:                  $100,000,000                  ║
║    Swap Tenor:                30 years                      ║
║                                                             ║
║  Upon exercise, Meridian receives fixed at 24.97% and       ║
║  pays floating SOFR. The swaption grants the right but      ║
║  not the obligation to enter the swap at expiry.            ║
║                                                             ║
║  Settlement:                  Physical delivery             ║
║  Premium:                     To be determined (this        ║
║                               valuation)                    ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit D: Swaption Expiry and Settlement Schedule

╔═══════════════════════════════════════════════════════════════╗
║  TRADE LIFECYCLE — MRD-2026-0547                            ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Trade Date:                  08-May-2026                   ║
║  Valuation Date:              09-May-2026 (COB)             ║
║  Option Expiry Date:          15-Feb-2049                   ║
║                                                             ║
║  Time to Expiry (T):          22.71 years                   ║
║  (Computed as ACT/365 from valuation date to expiry date)   ║
║                                                             ║
║  Swap Effective Date:         17-Feb-2049                   ║
║  Swap Maturity Date:          17-Feb-2079                   ║
║                                                             ║
║  NOTE: Time to expiry is expressed in years for use in      ║
║  Black's pricing model.                                     ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit E: Internal Risk Memo — Swaption Parameters (Q1 2026 Calibration)

> **From:** D. Nakamura, Risk Analytics  
> **To:** Rates Trading Desk  
> **Date:** 31-Mar-2026  
> **Subject:** Swaption Risk Parameters — Q1 Calibration Update
>
> Team,
>
> The Q1 2026 calibration for the swaption book is complete. Key parameters for the 30Y receiver swaption overlay:
>
> - Forward swap rate: **5.80%**
> - Swaption implied volatility: **20.80%**
> - Model annuity factor: **42.50**
>
> These are loaded into the risk system and will be used for daily P&L attribution until the next quarterly recalibration. The volatility reflects the elevated rate uncertainty we saw through Q1 — the market was pricing significant dispersion around the Fed's easing path.
>
> For any ad-hoc pricing requests, these parameters should give you a reasonable mark. The annuity factor uses the Q1 curve snapshot.
>
> Regards,  
> Daisuke Nakamura

---

## Exhibit F: Colleague's Preliminary Pricing Note — Draft

> **From:** J. Park, Junior Rates Trader  
> **To:** Rates Trading Desk  
> **Date:** 09-May-2026 14:30  
> **Subject:** Preliminary swaption mark — MRD-2026-0547
>
> Hey team,
>
> I ran a quick mark on the new swaption using the risk system parameters. Here's what I got:
>
> **Payer swaption premium: $1.42 per unit notional**
>
> Used Black's model with:
> - S₀ = 5.80%, K = 24.97%, σ = 20.80%, T = 22.71 years, A₀ = 42.50
>
> Formula: Price = A₀ × [S₀ × N(d₁) − K × N(d₂)]
>
> This looks reasonable for a deep out-of-the-money payer. Let me know if you need me to adjust anything.
>
> — Jason

---

## Exhibit G: Compliance Memo — Counterparty Credit Risk

> **From:** E. Vasquez, Compliance  
> **To:** Rates Trading Desk  
> **Date:** 09-May-2026  
> **Subject:** CVA charge — MRD-2026-0547
>
> For the new swaption trade, the counterparty credit risk charge under our internal CVA framework is 32 basis points of notional per annum. This should be reflected in the P&L reserve but is **not** part of the mid-market pricing. Do not include the CVA charge in the Black's model valuation.
>
> The SA-CCR exposure calculation for regulatory capital is a separate workstream — parameters are with the capital desk.

---

Refer to the 24-month historical implied volatility chart below for context on the vol regime. The chart shows swaption implied volatility for the 30Y tenor over the past two years.

![Swaption Implied Volatility — 24-Month History](charts/chart_1.png)

*Chart 1: 30Y Swaption Implied Volatility (May 2024 – May 2026). Source: Bloomberg / Meridian Risk Analytics.*

---

## Questions

**Q1.** Using the confirmed market data in Exhibits A, B, C, and D, price the European receiver swaption under Black's model. Specifically:

(a) Identify and state each input parameter you are using: the forward swap rate (S₀), the strike rate (K), the swaption implied volatility (σ), the time to expiry (T), and the PV annuity factor (A₀). For each, reference which exhibit you sourced it from and explain why you selected that value over any alternatives present in the data package.

(b) Compute d₁ and d₂ under Black's model.

(c) Compute the receiver swaption premium (per unit of notional). Show all intermediate steps.

(d) Jason Park's preliminary note (Exhibit F) arrived at a price of $1.42. Compare your result to his and identify all sources of discrepancy. Refer to the historical volatility chart (Chart 1) and explain whether the chart data supports or contradicts the confirmed market volatility in Exhibit B.

Show your work.