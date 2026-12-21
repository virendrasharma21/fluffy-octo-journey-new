# Swaption Pricing Request — Harbour Gate REIT Hedging Book

Hi,

I need your help pricing a swaption position in Harbour Gate REIT's interest rate hedging book. The REIT's treasury team entered into several European-style swaptions as part of their deleveraging program, and we need to mark Position HG-SW-0417 to market for the Q1 2026 risk report.

I took a first pass at this last night but I'm not confident in my numbers — the price came out surprisingly low and I want an independent check. My preliminary calculation used an annuity factor of 38.74 that I pulled from the desk's morning estimate before the system run completed. I also treated it as a payer swaption based on the option type code 0.2618 — our desk convention doc from 2024 listed codes below 0.50 as payer types.

Could you price this swaption using Black's model and the confirmed data in the attached exhibits? Please show all intermediate steps including d1, d2, and the cumulative normal values. If the price is extremely small, that's fine — just confirm the arithmetic. Also, if you spot any issues with my preliminary approach, flag them.

The confirmed data is spread across four exhibits plus a historical vol chart for context. Use the exhibits as your authoritative sources.

Thanks,
Marcus

---

## Exhibit A: Annuity Factor — Valuation System Output

╔═══════════════════════════════════════════════════════════════════╗
║  HARBOUR GATE REIT — SWAP ANNUITY VALUATION                     ║
║  System: RatesVal v4.2 | Run ID: RV-20260503-1847              ║
║  Confirmed: 03-May-2026 18:52 AEST                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Position:          HG-SW-0417                                   ║
║  Underlying Swap:   10Y AUD IRS (BBSW 3M vs Fixed)              ║
║                                                                  ║
║  PV of Annuity Factor (per unit notional):    40.11              ║
║                                                                  ║
║  Discount Curve:    AUD OIS (AONIA)                              ║
║  Curve Date:        COB 02-May-2026                              ║
║  Calculation Basis: Act/365 (quarterly)                          ║
║                                                                  ║
║  NOTE: This is the confirmed system output. Preliminary desk     ║
║  estimates circulated earlier today (38.74) were based on an     ║
║  incomplete curve build and should not be used.                   ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit B: Swaption Market Parameters — Rates Desk Confirmation

╔═══════════════════════════════════════════════════════════════════╗
║  RATES DESK — SWAPTION MARKET DATA CONFIRMATION                 ║
║  As of: COB 02-May-2026                                          ║
║  Source: ICAP / Tullett Prebon composite                         ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Position HG-SW-0417                                             ║
║                                                                  ║
║  Forward Swap Rate (S):           22.27%                         ║
║  Black (Lognormal) Implied Vol:    2.55%                         ║
║                                                                  ║
║  NOTE: The Black vol of 2.55% is the lognormal implied           ║
║  volatility confirmed by the broker composite. This is           ║
║  unusually low relative to historical levels (see Chart 1        ║
║  below for context). The low vol reflects the current            ║
║  compressed rate environment and the deep out-of-the-money       ║
║  nature of this position.                                        ║
║                                                                  ║
║  Do NOT confuse with Bachelier (normal) vol, which would be      ║
║  quoted in basis points. The 2.55% here is lognormal.            ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit C: Trade Confirmation — Position HG-SW-0417

╔═══════════════════════════════════════════════════════════════════╗
║  ASX CLEAR (FUTURES) — SWAPTION TRADE CONFIRMATION              ║
║  Clearing Member: National Australia Bank                        ║
║  Trade Date: 15-Nov-2020                                         ║
║  Confirmation ID: ASX-SW-2020-48172                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Position Reference:    HG-SW-0417                               ║
║  Option Style:          European                                 ║
║  Option Type:           RECEIVER (system code: 0.2618)           ║
║  Strike Rate (K):       8.60%                                    ║
║  Underlying:            10Y AUD IRS (BBSW 3M vs Fixed)          ║
║  Notional:              CNY 500,000,000                          ║
║                                                                  ║
║  Settlement:            Cash (against ISDA fixing)               ║
║  Exercise:              European — single exercise date only     ║
║                                                                  ║
║  NOTE: Option type code 0.2618 = RECEIVER per ASX Clear          ║
║  classification system (revised January 2022). Earlier desk      ║
║  convention documents (pre-2022) used different code mappings.   ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit D: Harbour Gate REIT — Interest Rate Hedging Schedule

╔═══════════════════════════════════════════════════════════════════╗
║  HARBOUR GATE REIT — IR HEDGING BOOK                            ║
║  As of: 03-May-2026                                              ║
║  Source: Treasury Management System                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Position ID      Type        Strike   Time to Expiry (yrs)     ║
║  ─────────────    ─────────   ──────   ─────────────────────     ║
║  HG-SW-0312       Payer       4.25%    2.17                      ║
║  HG-SW-0417       Receiver    8.60%    5.44                      ║
║  HG-SW-0523       Payer       5.10%    7.83                      ║
║  HG-CAP-0618      Cap         3.75%    1.25                      ║
║  HG-SW-0721       Receiver    6.00%    10.00                     ║
║                                                                  ║
║  NOTE: All swaptions are European-style. Caps are quarterly      ║
║  reset. Time to expiry as of valuation date 03-May-2026.         ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Chart 1: Historical Swaption Implied Volatility — 5Y into 10Y AUD

Refer to the historical volatility chart below for context on the current vol environment. The chart shows 3 years of Black implied volatility for the 5Y×10Y AUD swaption.

![3-Year Historical Swaption Implied Volatility](charts/chart_1.png)

*Source: ICAP / Tullett Prebon. The current confirmed vol for Position HG-SW-0417 is 2.55% (see Exhibit B). Historical levels ranged from approximately 8% to 22%.*

---

## Questions

**Q1.** Using the confirmed data from Exhibits A through D, price Position HG-SW-0417 using Black's swaption pricing model. Specifically:

(a) Identify and state all six input parameters: the forward swap rate, the strike rate, the Black (lognormal) implied volatility, the time to expiry, the PV annuity factor, and the option type (payer or receiver). For each, state which exhibit you extracted it from and why you chose that value over any alternatives mentioned in the scenario.

(b) Compute d1 and d2. Show the full formula and substitution.

(c) Compute N(d1) and N(d2) (or N(−d1) and N(−d2) as appropriate for the option type).

(d) Compute the swaption price (per unit notional). Show the complete Black's formula and the final result.

**Q2.** Referring to Chart 1 and Exhibit B, comment on why the current Black implied volatility (2.55%) is so much lower than the historical range shown in the chart. Does this affect the validity of using Black's lognormal model for this position? If there are any model concerns, note them.

**Q3.** Compare your result against Marcus's preliminary approach. Identify any errors in his methodology or input choices and explain the impact of each error on the final price.

Show all work.