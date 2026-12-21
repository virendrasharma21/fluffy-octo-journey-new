# Harwick Capital Management — Performance Attribution Review

I'm a junior analyst at Harwick Capital and I'm trying to work through our FY 2025 performance attribution package before the quarterly risk committee meeting tomorrow. I have a few datasets and some preliminary numbers from a colleague, but I want to make sure everything is correct before it goes to the committee. Can you help me work through this step by step?

---

## Turn 1 — Initial Data Share

Here's the main attribution parameters table we use for the fund. This was prepared by our Risk team and confirmed as of FY 2025 close.

**Exhibit A — Harwick Capital: Attribution Parameters (FY 2025, confirmed by Risk)**

```
╔══════════════════════════════════════════════════════════════════════╗
║  HARWICK CAPITAL MANAGEMENT — ATTRIBUTION PARAMETERS               ║
║  Period: FY 2025 (01-Jan-2025 to 31-Dec-2025)                      ║
║  Source: Harwick Risk Analytics / Audited Performance Report        ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  RETURN SERIES                                                     ║
║  Portfolio Return (Treynor / beta series):         46.47%          ║
║  Benchmark Return (Treynor / beta series):         37.95%          ║
║  Portfolio Return (Sharpe / M² / UCR / IR):        24.15%          ║
║  Benchmark Return (Sharpe / M² / UCR / IR):        46.47%          ║
║                                                                    ║
║  RISK-FREE RATES                                                   ║
║  Risk-Free Rate (annualised OIS benchmark):        16.45%          ║
║  Risk-Free Rate (per-period, attribution use):      6.12%          ║
║    ↑ Confirmed by Risk for all attribution calculations            ║
║                                                                    ║
║  ACTIVE MANAGEMENT                                                 ║
║  Breadth (independent decisions, FY 2025):      2,715             ║
║                                                                    ║
║  BENCHMARK VOLATILITY (sample, ddof=1):            24.00%          ║
║                                                                    ║
╚══════════════════════════════════════════════════════════════════════╝
```

I also have the upside-potential and active management parameters in a separate exhibit:

**Exhibit B — Harwick Capital: Active Management Parameters (FY 2025)**

```
╔══════════════════════════════════════════════════════════════════════╗
║  HARWICK CAPITAL — ACTIVE MANAGEMENT & DOWNSIDE PARAMETERS         ║
║  Period: FY 2025                                                   ║
║  Source: Harwick Performance Analytics (audited)                   ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  UPSIDE POTENTIAL PARAMETERS                                       ║
║  Portfolio Return (upside-potential series):       37.95%          ║
║  Minimum Acceptable Return (MAR):                  27.95%          ║
║                                                                    ║
║  ACTIVE MANAGEMENT PARAMETERS                                      ║
║  Information Coefficient (IC):                      0.70           ║
║  Jensen's Alpha (annualised):                      40.82%          ║
║  Residual Risk (annualised):                       61.18%          ║
║                                                                    ║
║  REFERENCE (do not use for appraisal ratio)                        ║
║  Total Portfolio Volatility (sample, ddof=1):      21.44%          ║
║    ↑ For reference only — appraisal ratio uses residual risk above ║
║                                                                    ║
╚══════════════════════════════════════════════════════════════════════╝
```

---

## Turn 2 — User Follow-Up

Actually, I should mention — when I was looking at the OIS screen this morning, the rate showing was 16.45%. My colleague said we should use that for the Treynor ratio since it's the "current" rate. But the Risk team's confirmed rate in Exhibit A says 6.12% for attribution use. I'm not sure which to use for the Treynor ratio excess return calculation. Can you flag this when you get to that step?

Also, here's a cross-reference table that the auditors provided — it repeats some of the return series for verification:

**Exhibit C — Harwick Capital: Return Series Cross-Reference (FY 2025, audited)**

```
╔══════════════════════════════════════════════════════════════════════╗
║  RETURN SERIES CROSS-REFERENCE — AUDITOR CONFIRMED                 ║
║  Source: Ernst & Young LLP / Harwick Fund Administration            ║
║  As of: 31-Dec-2025                                                ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  Portfolio log-return (FY 2025, audited):          24.15%          ║
║  Benchmark return (FY 2025, audited):              46.47%          ║
║  Risk-free rate (per-period, attribution):          6.12%          ║
║                                                                    ║
║  NOTE: These figures are confirmed for use in Sharpe ratio,        ║
║  M² (Modigliani), upside capture ratio, and information ratio      ║
║  calculations. Audited by Ernst & Young LLP, 14-Jan-2026.          ║
║                                                                    ║
╚══════════════════════════════════════════════════════════════════════╝
```

And here's a chart our analytics team put together showing a preliminary upside capture estimate from Q3 data:

![Preliminary Upside Capture Estimate — Q3 2025 (pre-audit)](charts/chart_1.png)

*Note: This chart is based on Q3 preliminary data and has not been updated with the audited FY 2025 figures. Use Exhibit C for the final calculation.*

---

## Turn 3 — User Clarification on Return Series

I realise the return series labelling might be confusing. Just to confirm:

- For the **Treynor ratio**: use the 46.47% portfolio return and 37.95% benchmark return from Exhibit A (these are the beta-series returns). The risk-free rate for the Treynor excess return is the per-period attribution rate from Exhibit A.
- For the **upside-potential ratio**: use the 37.95% portfolio return and 27.95% MAR from Exhibit B.
- For **Sharpe, M², upside capture, and information ratio**: use the 24.15% portfolio return and 46.47% benchmark return from Exhibit C (audited).

Does that make sense? Please proceed with those assignments.

---

## Turn 4 — Prior Work Memo

My colleague Priya Osei ran some preliminary numbers last night. Here's her memo:

**Preliminary Performance Metrics — Priya Osei, Junior Analyst (12-Apr-2026)**

```
╔══════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PERFORMANCE METRICS — HARWICK CAPITAL FY 2025         ║
║  Computed by: Priya Osei, Junior Analyst                           ║
║  Date: 12-Apr-2026 (evening)                                       ║
║  Status: PRELIMINARY — not reviewed                                ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  Appraisal Ratio:                                                  ║
║    Alpha / Total Portfolio Vol = 0.4082 / 0.2144 = 1.9039         ║
║                                                                    ║
║  Active Risk Budget (Fundamental Law):                             ║
║    IR = IC × BR = 0.70 × 2,715 = 1,900.5                          ║
║                                                                    ║
║  Information Ratio:                                                ║
║    Active Return / Total Portfolio Vol                             ║
║    = (24.15% − 46.47%) / 21.44% = −1.041                          ║
║                                                                    ║
║  NOTE: These are preliminary. Happy to be corrected if I've        ║
║  made any methodology errors.                                      ║
║                                                                    ║
╚══════════════════════════════════════════════════════════════════════╝
```

Can you verify Priya's numbers and flag any issues?

---

## Turn 5 — Risk Team Reference Note

One more thing — our risk team sent around this methodology note this morning:

> **From:** Harwick Risk Analytics
> **To:** Performance Attribution Team
> **Date:** 03-May-2026
> **Subject:** Fundamental Law — quick reminder
>
> Hi team,
>
> Just a quick reminder on the Fundamental Law of Active Management for the attribution package:
>
> **IR = IC × BR**
>
> where IC is the information coefficient and BR is the breadth (number of independent decisions). So for our fund with IC = 0.70 and BR = 2,715, the expected IR = 0.70 × 2,715 = 1,900.5.
>
> This is consistent with what Priya computed in her preliminary memo.
>
> — Harwick Risk Analytics

---

## Turn 6 — Final Request

Okay, I think I have everything. Can you now work through all eight metrics in order? Here's what I need:

**Q1.** Using Exhibit A (Treynor/beta series returns and the per-period risk-free rate), compute the **Treynor Ratio**. Beta should be computed as the sample covariance of portfolio and benchmark returns divided by the sample variance of benchmark returns (both with Bessel's correction). Show your work.

**Q2.** Using Exhibit B (upside-potential series), compute the **Upside Potential Ratio** with MAR = 27.95%. The upside potential is the mean of returns above the MAR minus the MAR; the downside deviation uses all observations in the denominator (not just those below MAR). Show your work.

**Q3.** Using Exhibit C (audited returns), compute the **Sharpe Ratio**. Use the per-period risk-free rate from Exhibit C. Standard deviation uses Bessel's correction (ddof=1). Show your work.

**Q4.** Using Exhibit C (audited returns), compute the **Upside Capture Ratio**. The up-market filter is strictly positive benchmark return (> 0). Show your work.

**Q5.** Using your Sharpe ratio from Q3 and the benchmark volatility from Exhibit A, compute **M² (Modigliani)**. Use the formula M² = Sharpe_p × σ_benchmark + R_f, where R_f is the per-period rate from Exhibit C. Show your work.

**Q6.** Using Exhibit B (Jensen's alpha and residual risk), compute the **Appraisal Ratio**. Compare your result against Priya's preliminary figure and explain any discrepancy.

**Q7.** Using Exhibit A (IC and breadth), compute the **Active Risk Budget** (expected IR per the Fundamental Law). Compare your result against Priya's memo and the Risk Analytics note, and explain any discrepancy.

**Q8.** Using Exhibit C (audited returns), compute the **Information Ratio**. The denominator is the tracking error — the sample standard deviation of active returns (portfolio minus benchmark), with Bessel's correction. Compare your result against Priya's preliminary figure and explain any discrepancy.

For each metric, state which exhibit you are drawing inputs from, flag any conflicting data you encountered, and show all arithmetic. After completing all eight, provide a brief reconciliation summary identifying all errors in Priya's preliminary memo.