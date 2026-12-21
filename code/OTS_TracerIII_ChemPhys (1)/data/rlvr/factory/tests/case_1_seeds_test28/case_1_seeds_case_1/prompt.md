# Swaption Pricing Help

Hi — I'm working on the month-end derivatives book for Sakura Life Insurance Co., Ltd. We have a swaption position booked through our Stockholm subsidiary (Sakura Life Nordics AB) that I need to mark to market as of today, 28 April 2023. All the trade data from Stockholm is in Swedish kronor, but our group reporting is in Australian dollars under AASB, so I'll need the final fair value in AUD.

I have a couple of data sources I'll share below. Can you help me price this swaption using Black's model and convert the result to AUD?

---

## Data Package

### 1. Trade Confirmation (Sakura Life Nordics AB)

This is the confirmed trade ticket from our Stockholm desk, received this morning:

```
╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION TRADE CONFIRMATION                                 ║
║  Counterparty: Nordea Bank Abp, Stockholm Branch             ║
║  Trade Date: 15-Mar-2023                                     ║
║  Confirmation Date: 28-Apr-2023                              ║
║  Status: CONFIRMED                                           ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Instrument:          European Payer Swaption                ║
║  Underlying Swap:     SEK fixed-for-floating IRS             ║
║  Notional:            SEK 500,000,000                        ║
║  Option Expiry:       26.24 years from valuation date        ║
║  Underlying Tenor:    10 years                               ║
║  Exercise Style:      European                               ║
║  Option Type:         Payer (right to pay fixed)             ║
║                                                              ║
║  Strike Rate:         4.86%                                  ║
║  Forward Swap Rate:   17.15%                                 ║
║                                                              ║
║  Currency:            SEK                                    ║
║  Valuation Date:      28-Apr-2023                            ║
║                                                              ║
║  NOTE: Forward swap rate is the current mid-market 10Y       ║
║  swap rate starting at option expiry, per Nordea's           ║
║  curve as of COB 27-Apr-2023.                                ║
╚═══════════════════════════════════════════════════════════════╝
```

### 2. Old Term Sheet (for reference)

I also have the original indicative term sheet from when we were structuring this trade last year. Some parameters changed before execution:

```
╔═══════════════════════════════════════════════════════════════╗
║  INDICATIVE TERM SHEET — DRAFT                               ║
║  Date: 12-Sep-2022                                           ║
║  Status: SUPERSEDED by confirmed trade ticket                ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Instrument:          European Payer Swaption                ║
║  Underlying Swap:     SEK fixed-for-floating IRS             ║
║  Option Expiry:       ~27 years (indicative)                 ║
║  Strike Rate:         5.20% (indicative)                     ║
║  Forward Swap Rate:   TBD at execution                       ║
║                                                              ║
║  NOTE: Parameters are indicative and subject to change       ║
║  upon trade execution.                                       ║
╚═══════════════════════════════════════════════════════════════╝
```

### 3. Rate Analytics Report — Stockholm Subsidiary (April 2023)

Our quant desk in Stockholm sent this over this morning:

```
╔═══════════════════════════════════════════════════════════════╗
║  SAKURA LIFE NORDICS AB — RATE ANALYTICS                     ║
║  Valuation Date: 28-Apr-2023                                 ║
║  Source: Nordea / SEB composite curve                        ║
║  Status: Reviewed by K. Lindström, Head of Quant             ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  PV of Annuity Factor (10Y swap, starting at option expiry): ║
║    A₀ = 49.21 (per SEK 100 notional)                        ║
║                                                              ║
║  Discount curve: SEK OIS (SWESTR-based)                      ║
║  Projection curve: SEK 3M STIBOR                             ║
║                                                              ║
║  NOTE: Annuity factor reflects the present value of          ║
║  receiving 1 SEK per annum over the 10Y underlying swap      ║
║  period, discounted to today using the OIS curve.            ║
╚═══════════════════════════════════════════════════════════════╝
```

### 4. Derivatives Desk Monthly Memo — March 2023

I found this in my inbox from last month. It has some curve data that might be relevant:

> **From:** M. Eriksson, Derivatives Desk — Stockholm
> **To:** Sakura Life Nordics — Risk Distribution
> **Date:** 31-Mar-2023
> **Subject:** March 2023 — Monthly Curve Summary
>
> Team,
>
> End-of-month curve snapshot for March 2023:
>
> - PV Annuity Factor (10Y swap, starting at swaption expiry): **47.85**
> - 10Y SEK swap rate (spot starting): 3.28%
> - SWESTR overnight: 3.00%
>
> The annuity factor moved down from February's 48.92 as the long end
> repriced on Riksbank guidance. Expect further movement in April given
> the upcoming policy meeting.
>
> Regards,
> Magnus

### 5. Email from Kenji Tanaka (Tokyo Desk)

> **From:** K. Tanaka, Senior Derivatives Analyst — Tokyo
> **To:** [me]
> **Date:** 28-Apr-2023 09:15 JST
> **Subject:** RE: Vol input for Stockholm swaption
>
> Morning — I did a quick check on the vol screen for the SEK swaption
> book. The normal vol for the long-dated payer is showing around **3.42%**.
> That's the number I'd use for Black's model. Let me know if you need
> anything else.
>
> Kenji

### 6. SEK Swaption Implied Volatility Surface (28-Apr-2023)

This is the volatility surface snapshot from our market data vendor as of this morning. I need you to read the implied volatility for our specific swaption from this chart — it's a 26-year expiry into a 10-year swap.

![SEK Swaption Implied Volatility Surface — 28-Apr-2023](charts/chart_1.png)

---

## Questions

**Question 1:** Using Black's model for European swaptions, compute the fair value of this payer swaption in SEK. Use the confirmed trade parameters and the current rate analytics data. For the implied volatility, use the volatility surface chart I shared — read the value at the appropriate expiry and tenor intersection. Show your full working.

**Question 2:** Convert the swaption fair value from Question 1 into Australian dollars. Sakura Life's group reporting is in AUD and the mark must be reported in AUD for the consolidated book. Show the conversion and state the exchange rate you are using.
