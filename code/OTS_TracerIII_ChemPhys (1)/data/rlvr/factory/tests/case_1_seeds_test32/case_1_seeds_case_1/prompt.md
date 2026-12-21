# Jade Dragon Capital Management — AUD Swaption Valuation

You are given the following data for Jade Dragon Capital Management, a Hong Kong–domiciled hedge fund that reports all positions and P&L in HKD. The rates desk has asked you to independently price an AUD-denominated European interest rate swaption that the fund is considering purchasing. All reporting must be in HKD.

---

## Exhibit A: AUD Interest Rate Swaption — Confirmed Term Sheet

╔═══════════════════════════════════════════════════════════════════╗
║  CONFIRMED TERM SHEET                                           ║
║  Counterparty: Macquarie Bank Limited                           ║
║  Trade Date: 20-Nov-2025                                        ║
║  Status: Countersigned by both parties                          ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Instrument:          European Interest Rate Swaption           ║
║  Currency:            AUD                                       ║
║  Option Type:         Payer                                     ║
║  Underlying Swap:     AUD fixed-for-floating                    ║
║  Notional:            AUD 100,000,000                           ║
║                                                                 ║
║  Forward Swap Rate:   25.95%                                    ║
║  Strike Rate:         8.37%                                     ║
║  Time to Expiry:      12.8 years                                ║
║                                                                 ║
║  PV of Annuity Factor                                           ║
║  (per unit notional):  3.59                                     ║
║                                                                 ║
║  Exercise Style:      European                                  ║
║  Settlement:          Cash-settled                               ║
║                                                                 ║
║  Pricing Model:       Black's model (lognormal forward rate)    ║
║                                                                 ║
║  NOTE: Implied volatility to be sourced from the current        ║
║  broker volatility surface as of the valuation date.            ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit B: AUD Interest Rate Swaption — Draft Term Sheet

╔═══════════════════════════════════════════════════════════════════╗
║  DRAFT — Subject to Final Confirmation                          ║
║  Counterparty: Macquarie Bank Limited                           ║
║  Date: 05-Oct-2025                                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  Instrument:          European Interest Rate Swaption           ║
║  Currency:            AUD                                       ║
║  Option Type:         Payer                                     ║
║  Underlying Swap:     AUD fixed-for-floating                    ║
║  Notional:            AUD 50,000,000                            ║
║                                                                 ║
║  Forward Swap Rate:   25.95%                                    ║
║  Strike Rate:         9.15%                                     ║
║  Time to Expiry:      10.5 years                                ║
║                                                                 ║
║  PV of Annuity Factor                                           ║
║  (per unit notional):  3.22                                     ║
║                                                                 ║
║  Exercise Style:      European                                  ║
║  Settlement:          Cash-settled                               ║
║                                                                 ║
║  Pricing Model:       Black's model (lognormal forward rate)    ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit C: Internal Memo — Swaption Volatility Summary

> **From:** L. Fang, Rates Analytics  
> **To:** Swaption Trading Desk  
> **Date:** 30-Sep-2025  
> **Subject:** Q3 2025 AUD Swaption Implied Volatility Review  
>
> Team,
>
> As of end-Q3, the broker-quoted implied volatility for AUD payer swaptions in the 10Y+ expiry bucket (ATM) stands at **2.45%** (lognormal, annualized). This is broadly unchanged from mid-quarter levels and consistent with the compressed rate vol environment we've been in since the RBA's forward guidance shift in August.
>
> The vol surface has been remarkably flat across strikes in this bucket. I'd expect some movement in Q4 as the easing cycle progresses, but for now 2.45% is the number to use for any indicative pricing.
>
> Regards,  
> L. Fang

---

## Exhibit D: AUD Swaption Implied Volatility — 10Y+ Expiry Bucket

*Broker composite volatility surface, as of 28-Nov-2025. Source: ICAP / Tullett Prebon.*

![AUD Swaption Implied Vol — 10Y+ Expiry](charts/chart_1.png)

---

## Exhibit E: Preliminary Swaption Valuation — M. Zhou

╔═══════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PRICING — FOR DISCUSSION ONLY                      ║
║  Prepared by: M. Zhou, Junior Rates Analyst                     ║
║  Date: 29-Nov-2025                                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                 ║
║  I ran a quick Black's model pricing on the Macquarie swaption  ║
║  using the parameters from the term sheet and the Q3 vol memo.  ║
║                                                                 ║
║  Inputs Used:                                                   ║
║    Forward Swap Rate:     25.95%                                ║
║    Strike Rate:           9.15%                                 ║
║    Implied Volatility:    2.45%                                 ║
║    Time to Expiry:        10.5 years                            ║
║    PV Annuity Factor:     3.22                                  ║
║    Option Type:           Payer                                 ║
║                                                                 ║
║  Result:                                                        ║
║    Swaption Price (per unit notional, AUD): 0.6845              ║
║                                                                 ║
║  This looks reasonable to me — deep in-the-money payer with     ║
║  the forward well above strike. Happy to discuss.               ║
║                                                                 ║
║  — M. Zhou                                                      ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Questions

**Q1.** Compute the fair value of the European payer swaption per unit notional in AUD using Black's model. Show your full working.

**Q2.** Convert your result to HKD for the fund's risk book. Show your full working.