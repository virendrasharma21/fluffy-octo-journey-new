# Nippon Re Brasil Seguros S.A. — Swaption Fair Value Assessment

Nippon Re Brasil Seguros S.A. is a São Paulo–based reinsurance subsidiary of Nippon Re Holdings (Tokyo). The subsidiary maintains a JPY-denominated asset-liability management (ALM) book to hedge long-tail liabilities from catastrophe retrocession contracts written in the Japanese market. As part of its Q1 2025 rolling three-month risk review, the ALM desk entered into a swaption position to manage duration risk on the JPY liability portfolio.

Nippon Re Holdings requires all subsidiary fair-value reports to be submitted in **USD** for consolidated group reporting under HGB. The valuation date for this assessment is **21 January 2025**.

---

## Exhibit A: Trade Confirmation

╔═══════════════════════════════════════════════════════════════════════╗
║  SWAPTION TRADE CONFIRMATION                                        ║
║  Counterparty: Mizuho Securities Co., Ltd.                          ║
║  Trade Date: 17-Jan-2025                                            ║
║  Confirmation Date: 20-Jan-2025                                     ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  Instrument:           European Receiver Swaption                   ║
║  Notional Currency:    JPY                                          ║
║  Exercise Style:       European                                     ║
║                                                                     ║
║  Option Parameters:                                                 ║
║    Strike Rate:                21.79%                                ║
║    Time to Expiry:             18.02 years                          ║
║    PV of Annuity Factor:       11.23                                ║
║                                                                     ║
║  Underlying Swap:                                                   ║
║    Tenor:              30 years                                     ║
║    Fixed Leg:          Semi-annual, Act/365                         ║
║    Floating Leg:       6M TONA compounded in arrears                ║
║                                                                     ║
║  Settlement:           Cash (JPY)                                   ║
║  Valuation Model:      Black's model (lognormal)                    ║
║                                                                     ║
║  NOTE: Forward swap rate to be sourced from the swap desk.          ║
║  Implied volatility to be sourced from the current vol surface.     ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Exhibit B: Swap Desk — Forward Rate Confirmation

╔═══════════════════════════════════════════════════════════════════════╗
║  NIPPON RE BRASIL — SWAP DESK RATE CONFIRMATION                     ║
║  From: H. Nakamura, JPY Rates Trading                               ║
║  Date: 20-Jan-2025 (COB)                                            ║
║  Status: CONFIRMED                                                  ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  Reference:     18Y into 30Y JPY swap                               ║
║  Forward Swap Rate (mid):    12.22%                                 ║
║                                                                     ║
║  Curve build: TONA OIS bootstrapped, interpolated cubic spline      ║
║  Source: Bloomberg SWPM, cross-validated against Tradeweb            ║
║                                                                     ║
║  This rate supersedes any preliminary estimates circulated           ║
║  prior to curve close on 20-Jan-2025.                               ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Exhibit C: Email from ALM Manager

> **From:** M. Ferreira, Head of ALM — Nippon Re Brasil
> **To:** Derivatives Desk
> **Date:** 17-Jan-2025 14:20
> **Subject:** Swaption pricing — quick inputs
>
> Team,
>
> For the receiver swaption we're putting on this week, I ran a rough estimate off last week's curve and got a forward swap rate around 12.50% for the 18Y expiry into the 30Y swap. Use that as a starting point if the desk hasn't sent the confirmed rate yet.
>
> On vol — I recall from the Q3 report that the 18Y implied vol was around 5.12%. That might still be in the right ballpark, but check the current surface to be sure. Rates vol has been compressing since September.
>
> Also, make sure we price this as a receiver — we're locking in the right to receive fixed at 21.79% to hedge our liability duration.
>
> Regards,
> Marcos

---

## Exhibit D: Q3 2024 Swaption Implied Volatility Report

╔═══════════════════════════════════════════════════════════════════════╗
║  JPY SWAPTION IMPLIED VOLATILITY — QUARTERLY SNAPSHOT               ║
║  Reporting Period: Q3 2024 (as of 30-Sep-2024)                      ║
║  Source: Nippon Re Brasil Risk Analytics / Totan ICAP               ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                     ║
║  Expiry      ATM Vol     25Δ Rcvr    25Δ Payer    Skew              ║
║  ─────────   ───────     ────────    ─────────    ─────             ║
║   1Y          3.82%       3.65%       4.01%       0.36%             ║
║   5Y          4.21%       4.05%       4.40%       0.35%             ║
║  10Y          4.68%       4.48%       4.90%       0.42%             ║
║  15Y          4.95%       4.72%       5.20%       0.48%             ║
║  18Y          5.12%       4.88%       5.38%       0.50%             ║
║  20Y          5.24%       4.98%       5.52%       0.54%             ║
║  30Y          5.45%       5.18%       5.74%       0.56%             ║
║                                                                     ║
║  NOTE: Volatilities as of end-Q3 2024. For current pricing,        ║
║  refer to the live volatility surface from the rates desk.          ║
╚═══════════════════════════════════════════════════════════════════════╝

---

## Exhibit E: Current JPY Swaption Implied Volatility Surface

The rates desk provided the following updated volatility surface as of COB 20-Jan-2025. Refer to the chart below for the current ATM implied volatility across expiry tenors.

![JPY Swaption ATM Implied Volatility Surface — 20-Jan-2025](charts/chart_1.png)

*JPY Swaption ATM Implied Volatility Surface as of COB 20-Jan-2025. Source: Bloomberg VCUB / Nippon Re Brasil Rates Desk.*

---

## Exhibit F: Preliminary Pricing Memo — K. Tanaka

> **From:** K. Tanaka, Junior Derivatives Analyst
> **To:** Derivatives Desk
> **Date:** 20-Jan-2025 18:30
> **Subject:** Preliminary swaption pricing — draft for review
>
> Hi all,
>
> I ran a quick pricing on the Mizuho swaption ahead of tomorrow's valuation. Here's what I got:
>
> **Parameters used:**
> - Forward swap rate: 12.50% (from Marcos's email)
> - Strike: 21.79%
> - Expiry: 18.02 years
> - PV annuity: 11.23
> - Implied vol: 5.12% (from the Q3 vol report)
>
> **Calculation (Black's model — payer swaption):**
>
> d1 = [ln(0.1250/0.2179) + 0.5 × 0.0512² × 18.02] / (0.0512 × √18.02)
>
> Premium = PV_annuity × [S × N(d1) − K × N(d2)]
>
> I got a premium of approximately ¥0.0021 per unit notional.
>
> Let me know if this looks right. I can update once the desk confirms the forward rate.
>
> Thanks,
> Kenji

---

## Questions

**Q1.** Using Black's model and the confirmed market data, compute the fair value of the Mizuho receiver swaption in JPY per unit notional. Use the current implied volatility from the volatility surface chart in Exhibit E for the appropriate expiry tenor. Show your full working.

**Q2.** Nippon Re Holdings requires the fair value to be reported in USD for consolidated group reporting. Convert your result from Q1 into USD using the appropriate spot exchange rate for the valuation date. Show your full working.
