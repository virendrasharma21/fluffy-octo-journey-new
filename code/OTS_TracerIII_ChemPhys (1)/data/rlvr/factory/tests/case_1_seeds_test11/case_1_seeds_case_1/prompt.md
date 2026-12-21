# Performance Review Request — Helvetica Global Equity Fund

Hi,

I'm Marcus Keller, portfolio risk analyst at Helvetica Asset Management (Zurich). I need your help verifying a Treynor ratio calculation for our Global Equity Fund before the quarterly performance review meeting with the investment committee on Wednesday.

I ran preliminary numbers last night but I want an independent check. My result was a Treynor ratio of **0.4812** — seems reasonable for a bear-market environment, but I'd like you to compute it from scratch using the raw data.

Here's what I used:
- Risk-free rate: 6.50% (annualized) — this is what I had in my spreadsheet from last quarter's OIS screen
- 34 months of fund and benchmark returns (attached below)
- I computed beta as the covariance of fund and benchmark returns divided by the variance of benchmark returns, using the full population (N = 34 in the denominator for variance)

I've attached everything you need. Please compute the Treynor ratio independently and let me know if your number matches mine. If it doesn't, explain where the discrepancy comes from.

Also — the committee has been asking about the appropriateness of the Treynor ratio for our fund. Please include a brief note on when the Treynor ratio is the right metric versus the Sharpe ratio, and what assumptions underlie it from a CAPM perspective.

Thanks,
Marcus

---

## Attachment A: Monthly Return Series — Fund & Benchmark

Source: Helvetica Portfolio Analytics / Bloomberg
Sample: 34 monthly observations (Jun 2023 — Mar 2026)
Returns expressed as decimals (e.g. 0.2561 = 25.61% monthly return)

| Month | Fund Return | Benchmark Return (MSCI World) |
|-------|-------------|-------------------------------|
| 1 | 0.256101 | 0.160712 |
| 2 | 0.256976 | 0.191879 |
| 3 | 0.314124 | 0.125995 |
| 4 | 0.001000 | 0.188332 |
| 5 | 0.177773 | 0.218877 |
| 6 | 0.212996 | 0.148390 |
| 7 | 0.347376 | 0.278480 |
| 8 | 0.334609 | 0.141332 |
| 9 | 0.084678 | 0.229854 |
| 10 | 0.309810 | 0.262073 |
| 11 | 0.377826 | 0.260636 |
| 12 | 0.261861 | 0.202482 |
| 13 | 0.354046 | 0.351675 |
| 14 | 0.189505 | 0.268090 |
| 15 | 0.185823 | 0.256532 |
| 16 | 0.233401 | 0.134485 |
| 17 | 0.242263 | 0.220115 |
| 18 | 0.236071 | 0.157802 |
| 19 | 0.277216 | 0.301152 |
| 20 | 0.267637 | 0.199180 |
| 21 | 0.310095 | 0.401905 |
| 22 | 0.311721 | 0.304594 |
| 23 | 0.358212 | 0.320588 |
| 24 | 0.223922 | 0.354049 |
| 25 | 0.238524 | 0.170885 |
| 26 | 0.237217 | 0.218739 |
| 27 | 0.148244 | 0.199300 |
| 28 | 0.339957 | 0.300180 |
| 29 | 0.292876 | 0.267197 |
| 30 | 0.311848 | 0.221487 |
| 31 | 0.345855 | 0.245579 |
| 32 | 0.252046 | 0.281131 |
| 33 | 0.234770 | 0.237198 |
| 34 | 0.273744 | 0.151914 |

---

## Attachment B: Cumulative Benchmark Performance Chart

The chart below shows the cumulative compounded performance of the MSCI World benchmark over the 34-month sample period. Refer to this chart to verify the general trend of benchmark returns over the evaluation window.

![Cumulative Benchmark Performance — MSCI World (34 months)](charts/chart_1.png)

---

## Attachment C: Treasury Desk Rate Confirmation

> **From:** A. Brunner, Treasury Trading — Helvetica Asset Management
> **To:** M. Keller, Portfolio Risk
> **Date:** 28-Mar-2026 17:15
> **Subject:** RE: RE: Current risk-free rate for Q1 performance review
>
> Marcus,
>
> Confirmed annualized risk-free rate as of COB 28-Mar-2026:
>
> > **6-month Swiss government zero rate (annualized): 7.24%**
>
> This is the current rate for all Q1 2026 performance analytics.
>
> The 6.50% you have in your spreadsheet was valid as of the Q3 2025
> close but rates have moved materially since then. Please do NOT use
> 6.50% for the current quarterly review.
>
> > **From:** M. Keller
> > **To:** A. Brunner
> > **Date:** 28-Mar-2026 16:00
> > **Subject:** RE: Current risk-free rate for Q1 performance review
> >
> > Annette, can you confirm the current risk-free rate? I have 6.50%
> > from last quarter but I think rates have moved.
>
> Regards,
> Annette Brunner

---

## Attachment D: Compliance Memo — Performance Ratio Definitions

> **From:** L. Hofmann, Head of Compliance — Helvetica Asset Management
> **To:** Portfolio Analytics Distribution
> **Date:** 15-Jan-2026
> **Subject:** Standardized Performance Ratio Definitions for Quarterly Reporting
>
> Team,
>
> As part of our FINMA reporting harmonization, please use the following
> standardized definitions for all quarterly performance reports:
>
> **Treynor Ratio:**
> The Treynor ratio measures excess return per unit of total portfolio risk:
>
> Treynor = (R_p − R_f) / σ_p
>
> where R_p is the mean portfolio return, R_f is the risk-free rate, and
> σ_p is the total standard deviation of portfolio returns.
>
> This metric captures the portfolio's reward-to-variability and is the
> primary risk-adjusted performance measure for our equity mandates.
>
> Please ensure all quarterly submissions use this definition.
>
> Best,
> Lukas Hofmann

---

## Attachment E: Board Risk Committee — Performance Reporting Standards

> **Helvetica Asset Management AG**
> **Board Risk Committee — Meeting Minutes (Excerpt)**
> **Date:** 12-Dec-2025
>
> **Resolution 2025-Q4-08: Performance Ratio Standards**
>
> The committee RESOLVED that:
>
> (a) The Treynor ratio shall be computed as the portfolio's excess return
> over the risk-free rate, divided by the portfolio's total volatility
> (standard deviation). This aligns with the compliance memo issued
> 15-Jan-2026 and ensures consistency across all fund reporting.
>
> (b) All performance ratios shall use the annualized risk-free rate
> confirmed by the treasury desk for the relevant reporting period.
>
> [Minutes approved by the Board, 18-Dec-2025]

---

## Questions

**Q1.** Using the monthly return series in Attachment A and the appropriate risk-free rate from the attachments, compute the Treynor ratio for the Helvetica Global Equity Fund. Show all intermediate steps:

  (a) Identify and state which risk-free rate you are using and why, referencing the relevant attachment(s).

  (b) Compute the mean monthly return for the fund and the benchmark.

  (c) Compute the portfolio's beta relative to the MSCI World benchmark. State the formula you are using for beta and show the covariance and variance computations.

  (d) Compute the Treynor ratio. State the formula and show the full substitution.

**Q2.** Compare your Treynor ratio against Marcus's preliminary result of 0.4812. Identify all sources of discrepancy and explain each one.

**Q3.** The compliance memo (Attachment D) and the board resolution (Attachment E) both define the Treynor ratio using total portfolio standard deviation (σ_p) in the denominator. Comment on whether this definition is correct. Explain when the Treynor ratio is the appropriate performance metric versus the Sharpe ratio, and discuss the CAPM assumptions that underlie the Treynor ratio.

**Q4.** Referring to the cumulative benchmark performance chart in Attachment B, verify that the general trend is consistent with the periodic benchmark returns in Attachment A. Note any observations about the benchmark's behavior over the sample period.

Show all work.