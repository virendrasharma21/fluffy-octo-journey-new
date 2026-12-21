# Helvetica Digital Payments AG — Swaption Pricing Assessment

## Instructions

Helvetica Digital Payments AG is a Zurich-based fintech regulated under Swiss and EU frameworks. As part of its interest rate risk management programme, the treasury desk entered into a swaption contract in late 2023. The risk management committee requires all derivative valuations to be reported in **Australian dollars (AUD)**, as Helvetica's parent entity (Melbourne-based Austral Fintech Holdings Pty Ltd) consolidates in AUD under HGB-equivalent reporting.

Using the data provided in the appendices below, answer the questions that follow. All swaption market data is denominated in **Swiss francs (CHF)**.

As of: **26 December 2023**

---

## Appendix A: Present Value of Annuity Factors — CHF Swap Curve

Source: Helvetica Treasury Desk — Confirmed by J. Meier, Head of Rates, COB 22-Dec-2023

| Underlying Swap Tenor | PV of Annuity Factor (CHF) | Curve Date | Status |
|---|---|---|---|
| 5 Year | 4.23 | 22-Dec-2023 | Confirmed |
| 10 Year | 14.52 | 22-Dec-2023 | Confirmed |
| 15 Year | 18.11 | 22-Dec-2023 | Confirmed |
| 20 Year | 20.78 | 22-Dec-2023 | Confirmed |
| 25 Year | 22.34 | 22-Dec-2023 | Confirmed |
| 30 Year | 23.01 | 22-Dec-2023 | Confirmed |

---

## Appendix B: CHF Forward Swap Rates — Mid-Market

Source: Bloomberg ICSW screen, snapped 22-Dec-2023 15:30 CET

| Tenor | Forward Swap Rate (%) | Bid (%) | Ask (%) |
|---|---|---|---|
| 5Y | 8.34 | 8.28 | 8.40 |
| 10Y | 14.56 | 14.49 | 14.63 |
| 15Y | 18.93 | 18.85 | 19.01 |
| 20Y | 21.27 | 21.19 | 21.35 |
| 25Y | 22.98 | 22.90 | 23.06 |
| 30Y | 24.01 | 23.93 | 24.09 |

---

## Appendix C: Swaption Trade Confirmation

Source: Helvetica Treasury — Trade ID HDP-SW-2023-0847

| Field | Value |
|---|---|
| Trade Date | 18-Dec-2023 |
| Counterparty | Zürcher Kantonalbank |
| Option Type | Payer swaption |
| Exercise Style | European |
| Strike Rate | 13.52% |
| Option Expiry | 20.32 years from valuation date |
| Underlying Swap Tenor | 20 years |
| Notional | CHF 100,000,000 |
| Premium Currency | CHF |
| Settlement | Cash |

---

## Appendix D: CHF Swaption Implied Volatility Surface

The chart below shows the implied volatility surface for CHF swaptions as of COB 22-Dec-2023. The x-axis represents the option expiry (years), and the y-axis represents the implied volatility (%). Each curve corresponds to a different strike level. Use this chart to determine the appropriate implied volatility for the swaption described in Appendix C.

![CHF Swaption Implied Volatility Surface](charts/chart_1.png)

---

## Appendix E: Internal Pricing Memo — M. Brandt, Senior Trader

> **From:** M. Brandt, Senior Rates Trader
> **To:** Risk Management Desk
> **Date:** 23-Dec-2023 08:15 CET
> **Subject:** RE: Preliminary swaption valuation — HDP-SW-2023-0847
>
> Team,
>
> I ran a quick valuation on the new payer swaption last night. Here are my inputs:
>
> - Annuity factor: 19.42 (from our November curve build — I haven't refreshed to the December strip yet but it shouldn't move much over the holidays)
> - Forward swap rate: 21.27% (confirmed from Bloomberg)
> - Implied vol: 2.45% (pulled from the ATM vol screen for 20Y expiry)
> - Strike: 13.52%
>
> The 2.45% vol is what I'm seeing on the ATM surface. For the deep in-the-money strike at 13.52%, the vol might differ slightly but I'd expect it to be in the same neighbourhood. I've used 2.45% as a reasonable proxy.
>
> My preliminary price comes out to around CHF 1.68 per unit of notional. Let me know if you need me to refine before the new year.
>
> Best,
> Marcus

---

## Questions

**Question 1**

Using Black's model for European swaptions, compute the fair value of the payer swaption described in Appendix C. Express your answer in CHF per unit of notional. Use the implied volatility from the volatility surface chart in Appendix D for the relevant strike and expiry combination. Show your full working.

**Question 2**

Convert your swaption price from Question 1 into Australian dollars (AUD) for consolidation reporting. Show your full working, including the exchange rate used and its source.

