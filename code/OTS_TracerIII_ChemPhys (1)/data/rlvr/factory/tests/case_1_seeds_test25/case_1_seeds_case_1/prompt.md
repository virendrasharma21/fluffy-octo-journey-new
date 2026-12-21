# Hanjin Global Macro Fund — Swaption Valuation Assessment

## Instructions

Answer the following questions using the data provided in the appendices. The Hanjin Global Macro Fund is a Seoul-domiciled multi-strategy fund. Its Brazilian rates subsidiary executes interest rate swaptions denominated in BRL through its São Paulo desk. All risk reporting to the Tokyo-based parent is prepared in JPY.

You are valuing one of the fund's outstanding swaption positions as of 16 February 2024.

Show all intermediate calculations with at least four significant figures. State which data source you are using for each input.

---

## Appendix A: Confirmed Swap Curve Parameters — BRL Book

╔═══════════════════════════════════════════════════════════════════╗
║  HANJIN GLOBAL MACRO FUND — BRL RATES DESK                      ║
║  Swap Curve Snapshot                                             ║
║  Source: Itaú BBA Prime Broker / Bloomberg BSWA                  ║
║  As of: COB 15-Feb-2024 (confirmed)                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Forward Swap Rate (3Y×5Y):          12.46%                      ║
║  PV of Annuity Factor (A₀):          19.48                       ║
║                                                                   ║
║  Curve build: DI1 futures strip, cubic spline interpolation       ║
║  Day count: BUS/252 (Brazilian convention)                        ║
║                                                                   ║
║  NOTE: These parameters were confirmed by the prime broker at     ║
║  17:30 BRT on 15-Feb-2024 and supersede any prior estimates.      ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Appendix B: BRL Swaption Implied Volatility — 3Y×5Y Receiver

The chart below shows the daily broker-composite implied volatility for the 3Y×5Y BRL receiver swaption over the 60 trading days ending 15 February 2024. The volatility is quoted as annualized lognormal (Black) volatility in percentage points.

![BRL 3Y×5Y Receiver Swaption — Implied Volatility (Broker Composite)](charts/chart_1.png)

Source: Itaú BBA / BTG Pactual composite. Updated daily at COB.

**Last 5 Trading Days — Implied Volatility Readings:**

| Date         | Implied Vol (%, annualized lognormal) |
|--------------|---------------------------------------|
| 09-Feb-2024  | 2.61                                 |
| 12-Feb-2024  | 2.63                                 |
| 13-Feb-2024  | 2.55                                 |
| 14-Feb-2024  | 2.60                                 |
| 15-Feb-2024  | 2.58                                 |

---

## Appendix C: Outstanding Swaption Positions — Hanjin BRL Rates Book

╔═══════════════════════════════════════════════════════════════════╗
║  TRADE REF: PSW-2024-017                                         ║
║  Type:              Payer Swaption                                ║
║  Underlying Swap:   5Y BRL fixed-for-floating                    ║
║  Strike Rate:       11.80%                                        ║
║  Expiry:            2.50 years from valuation date                ║
║  Notional:          BRL 80,000,000                                ║
║  Exercise:          European                                      ║
║  Counterparty:      Banco Bradesco S.A.                           ║
║  Status:            Active                                        ║
╠═══════════════════════════════════════════════════════════════════╣
║  TRADE REF: RSW-2024-023                                         ║
║  Type:              Receiver Swaption                             ║
║  Underlying Swap:   5Y BRL fixed-for-floating                    ║
║  Strike Rate:       15.25%                                        ║
║  Expiry:            3.17 years from valuation date                ║
║  Notional:          BRL 120,000,000                               ║
║  Exercise:          European                                      ║
║  Counterparty:      Itaú Unibanco S.A.                            ║
║  Status:            Active — pending valuation                    ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Appendix D: Trade Settlement Details — RSW-2024-023

╔═══════════════════════════════════════════════════════════════════╗
║  SETTLEMENT MEMO — RSW-2024-023                                  ║
║  Hanjin Global Macro Fund (São Paulo Desk)                       ║
║  Date: 16-Feb-2024                                                ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Trade Reference:       RSW-2024-023                              ║
║  Option Style:          European (single exercise date)           ║
║  Time to Expiry:        3.17 years from valuation date            ║
║  Settlement:            Cash (BRL)                                ║
║  Valuation Currency:    BRL                                       ║
║                                                                   ║
║  The São Paulo desk requests an updated mark-to-market for this   ║
║  position using Black's model. The premium should be expressed    ║
║  per unit of notional (i.e., per BRL 1 of notional).              ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Appendix E: Preliminary Swaption Valuation — M. Park

> **From:** M. Park, Junior Rates Analyst
> **To:** Rates Desk
> **Date:** 12-Feb-2024
> **Subject:** Preliminary mark — RSW-2024-023
>
> Team,
>
> I ran a quick preliminary valuation on the 3Y×5Y receiver swaption (RSW-2024-023) using our internal model. Key inputs:
>
> - Forward swap rate: 12.46% (from the DI1 strip)
> - Strike: 15.25%
> - Annuity factor: 18.72 (from the Q3 2023 curve build — I haven't updated this yet)
> - Implied vol: 2.85% (annualized lognormal, from our internal vol surface calibration run on 12-Feb)
> - Time to expiry: 3.17 years
>
> I get a premium of approximately BRL 0.56 per unit notional. Haven't had time to cross-check against the broker composite vol — will update when I get the confirmed curve.
>
> Regards,
> Min-Jun Park

---

## Questions

**Question 1**

Using Black's model, compute the fair value (premium per BRL 1 of notional) of the receiver swaption RSW-2024-023. Use the confirmed swap curve parameters and the broker-composite implied volatility from the chart. Show your full working.

**Question 2**

The Tokyo risk desk requires the swaption premium to be reported in JPY per unit of notional for consolidation into the parent fund's risk book. Convert your result from Question 1 into JPY. Show the exchange rate you are using and its source.
