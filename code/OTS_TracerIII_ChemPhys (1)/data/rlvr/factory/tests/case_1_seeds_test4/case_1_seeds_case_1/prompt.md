# Portfolio Performance Analytics — Helvetica QS AG

Hi, I'm a junior analyst at Helvetica Quantitative Strategies AG in Zurich. I'm trying to put together a full performance analytics report for our flagship fund for FY 2025, and I could use some help working through the calculations. I'll share the data in a few pieces — some of it came from different systems and there are a couple of places where I'm not 100% sure which number to use.

I also have a preliminary memo from Dr. Zimmermann (our senior quant) that he ran last night — I'll share that too so you can cross-check. He said to use it as a starting point but to verify everything independently.

---

## Turn 1 — Initial Data Share

Here's the main parameter sheet from our analytics system. I think the risk-free rate is around 3.85% — that's what I've been seeing on the OIS screen — but the system is showing two rows, so I wanted to flag it.

### Exhibit A — FY 2025 Performance Analytics Input Sheet

```
╔══════════════════════════════════════════════════════════════════════════╗
║  HELVETICA QS AG — FY 2025 PERFORMANCE ANALYTICS INPUT SHEET           ║
║  Source: Apex Risk System / Bloomberg                                   ║
║  As of: COB 30-Apr-2026                                                 ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  RETURN SERIES (annualized, decimal)                                   ║
║                                                                        ║
║  Portfolio return — Treynor series (R_p,T):          0.3420           ║
║    [Used for beta estimation vs. benchmark]                            ║
║  Portfolio return — Full-period (R_p,F):             0.4957           ║
║    [Full-year total return, used for Sharpe/M²/IR]                    ║
║                                                                        ║
║  Benchmark return — Full-year (R_b,full):            0.4298           ║
║    [Annual total return of benchmark index]                            ║
║  Benchmark return — Up-market mean (R_b,up):         0.3420           ║
║    [Mean benchmark return in periods where R_b > 0]                   ║
║                                                                        ║
║  RISK-FREE RATES                                                       ║
║                                                                        ║
║  Prior Quarter OIS (stale — Q3 2025):                0.0385           ║
║    ← DO NOT USE for FY 2025 annual metrics                             ║
║  Current 1Y CHF Zero (USD-equiv., confirmed          0.1109           ║
║    COB 30-Apr-2026, Rates Desk):                                       ║
║    [Use for Treynor ratio per desk convention]                         ║
║                                                                        ║
║  DOWNSIDE / THRESHOLD PARAMETERS                                       ║
║                                                                        ║
║  Minimum Acceptable Return (MAR):                    0.2082           ║
║                                                                        ║
║  ACTIVE MANAGEMENT                                                     ║
║                                                                        ║
║  Independent active decisions (annual breadth):      9,523            ║
║                                                                        ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Turn 2 — Active Management and Factor Model Parameters

Here's the second data sheet. One thing to note: Dr. Zimmermann's system outputs two alpha figures — a single-factor Jensen's alpha and a Fama-French 3-factor alpha. I wasn't sure which one to use for the appraisal ratio, so I've included both.

### Exhibit B — Active Management & Factor Model Parameters

```
╔══════════════════════════════════════════════════════════════════════════╗
║  HELVETICA QS AG — ACTIVE MANAGEMENT & FACTOR MODEL PARAMETERS         ║
║  Source: Internal Risk Model v4.2 / FactSet                             ║
║  Period: FY 2025 (annualized)                                           ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  INFORMATION COEFFICIENT                                               ║
║  IC (historical, cross-validated):                   0.2300           ║
║                                                                        ║
║  ALPHA ESTIMATES                                                       ║
║  Jensen's alpha (CAPM single-factor, annualized):    0.3742           ║
║  Risk-adjusted alpha (Fama-French 3-factor,          0.2819           ║
║    annualized):                                                        ║
║    NOTE: For the appraisal ratio, desk convention                      ║
║    specifies the single-factor Jensen's alpha.                         ║
║                                                                        ║
║  RESIDUAL RISK                                                         ║
║  Residual risk (annualized std of residuals,         0.6939           ║
║    CAPM regression):                                                   ║
║                                                                        ║
║  UPSIDE POTENTIAL RATIO INPUTS                                         ║
║  Benchmark return (full-year, for UPR context):      0.4298           ║
║  Minimum Acceptable Return (MAR):                    0.2082           ║
║                                                                        ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Turn 3 — Colleague Note and Controller Confirmation

I got a note from Lars Brandt (our portfolio strategist) with some formula reminders. Also attaching the controller's confirmation sheet.

### Lars Brandt's Formula Note (forwarded via internal chat, 30-Apr-2026)

> Hey — for the performance report, a couple of quick reminders on the formulas:
>
> **Upside Potential Ratio:** The numerator is the average return above the MAR across *all* periods (i.e., mean(R) − MAR), and the denominator is the downside deviation. Pretty straightforward.
>
> **Active Risk Budget (Fundamental Law):** Expected IR = IC × BR. So with IC = 0.23 and breadth = 9,523, you get a very large expected IR. That's the whole point of high-breadth strategies.
>
> **M-Squared:** The formula is M² = (R_p − R_f) × (σ_m / σ_p). Just scale the excess return by the vol ratio.
>
> Let me know if you have questions.
> — Lars

### Exhibit C — Controller Confirmation: Key Metrics (COB 30-Apr-2026)

```
╔══════════════════════════════════════════════════════════════════════════╗
║  HELVETICA QS AG — CONTROLLER CONFIRMATION                             ║
║  Confirmed by: M. Keller, Risk Controller                               ║
║  Date: COB 30-Apr-2026                                                  ║
║  Status: FINAL — supersedes any preliminary system outputs              ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  Portfolio return (full-period, FY 2025):            0.4957           ║
║  Benchmark return (up-market mean, FY 2025):         0.3420           ║
║  Risk-free rate (6M CHF zero, USD-equiv.,            0.1222           ║
║    for Sharpe ratio and M² per desk convention):                       ║
║                                                                        ║
║  NOTE: The 6M rate (12.22%) is used for Sharpe and M².                ║
║  The 1Y rate (11.09%) from Exhibit A is used for Treynor.             ║
║  Both rates confirmed by Rates Desk as of COB 30-Apr-2026.            ║
║                                                                        ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Turn 4 — Dr. Zimmermann's Preliminary Memo

Here's Dr. Zimmermann's preliminary draft. He ran these last night and said to use them as a starting point, but to verify independently.

### Exhibit D — Preliminary Performance Analytics Memo

```
╔══════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY — DO NOT DISTRIBUTE                                        ║
║  Helvetica QS AG — FY 2025 Performance Analytics Draft                 ║
║  Prepared by: Dr. F. Zimmermann, Senior Quantitative Analyst           ║
║  Date: 29-Apr-2026 (evening run)                                        ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                        ║
║  1. TREYNOR RATIO                                                      ║
║     Numerator: R_p − R_f = 0.4957 − 0.1109 = 0.3848                  ║
║     Beta: computed from return series                                  ║
║     [Result pending beta computation]                                  ║
║                                                                        ║
║  2. ACTIVE RISK BUDGET (Fundamental Law)                               ║
║     Expected IR = IC × BR = 0.23 × 9,523 = 2,190.29                  ║
║                                                                        ║
║  3. INFORMATION RATIO                                                  ║
║     Active return = R_p − R_b = 0.4957 − 0.3420 = 0.1537             ║
║     Tracking error = std(active returns, ddof=0)                      ║
║     [Result pending std computation]                                   ║
║                                                                        ║
║  4. M-SQUARED                                                          ║
║     M² = (R_p − R_f) × (σ_m / σ_p)                                   ║
║        = (0.4957 − 0.1222) × (σ_m / σ_p)                             ║
║     [Result pending vol computation]                                   ║
║                                                                        ║
║  NOTE: These are preliminary. Independent verification required.       ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Turn 5 — Chart: Up-Market Return Distribution

I also have a chart showing the distribution of portfolio and benchmark returns during up-market periods (periods where benchmark return > 0). The mean returns during these periods are what feed into the Upside Capture ratio.

![Up-Market Return Distribution — Helvetica QS AG FY 2025](charts/chart_1.png)

*Chart 1: Mean portfolio return vs. mean benchmark return during up-market periods (benchmark return > 0). Read the bar heights to extract the scalar inputs for the Upside Capture ratio.*

![Mean Returns During Up-Market Periods — Helvetica QS AG FY 2025](charts/chart_1.png)

---

## Questions

Please work through the following calculations using the data from Exhibits A, B, C, and D (and Chart 1 where indicated). Show all arithmetic. For each step, state which exhibit you are drawing inputs from and why.

**Q1 — Treynor Ratio**

Using the Treynor-series portfolio return and the appropriate benchmark and risk-free rate from Exhibit A, compute the Treynor ratio. Beta is the OLS beta of the portfolio return series against the benchmark return series (sample covariance divided by sample variance of the benchmark, both with Bessel's correction). Note that the Treynor ratio uses the 1Y risk-free rate from Exhibit A, not the 6M rate in Exhibit C. Show your work.

**Q2 — Upside Potential Ratio**

Using the benchmark return (full-year) and MAR from Exhibit B, compute the Upside Potential Ratio. The benchmark return here serves as the single observed return for the UPR computation. Note that the UPR numerator is the mean of positive deviations above the MAR (not the overall mean minus MAR), and the denominator is the downside deviation. Show your work.

**Q3 — Sharpe Ratio**

Using the full-period portfolio return and the 6M risk-free rate from Exhibit C, compute the Sharpe ratio. The Sharpe ratio uses total portfolio volatility in the denominator (sample std, ddof=1). Since only scalar (annualized) return and risk-free rate are provided here, treat the inputs as already representing the mean and standard deviation in the standard Sharpe formula: Sharpe = (R_p − R_f) / σ_p. For this computation, σ_p is the sample standard deviation of the portfolio return series — use the benchmark return series standard deviation as a proxy for σ_p (both series are provided as scalars; treat σ_p = std([R_p]) and σ_m = std([R_b,up]) using the scalar values from Exhibits A and C). Show your work.

*Clarification on Q3 and Q7:* The Sharpe ratio and M² both require standard deviations. Use the following: σ_p = std of portfolio returns = computed from the scalar R_p,F = 0.4957 and R_b,up = 0.3420 as a two-element array [0.4957, 0.3420] representing the portfolio return series; σ_m = std of benchmark returns = computed from [0.4298, 0.3420] as the benchmark return series. Both use ddof=1.

**Q4 — Upside Capture Ratio**

Using Chart 1 and Exhibit C, extract the mean portfolio return and mean benchmark return during up-market periods. Compute the Upside Capture ratio as the ratio of these two means. Show your work.

**Q5 — Active Risk Budget (Fundamental Law of Active Management)**

Using the IC from Exhibit B and the breadth from Exhibit A, compute the expected Information Ratio per the Fundamental Law of Active Management. Note that Dr. Zimmermann's memo (Exhibit D) and Lars Brandt's note both state the formula as IC × BR — verify whether this is correct before computing. Show your work.

**Q6 — Appraisal Ratio**

Using the appropriate alpha and residual risk from Exhibit B, compute the Appraisal Ratio. Note that Exhibit B contains two alpha values — state which one you are using and why. Show your work.

**Q7 — M-Squared (Modigliani & Modigliani)**

Using your Sharpe ratio from Q3, the benchmark volatility σ_m, and the 6M risk-free rate from Exhibit C, compute M². Note that Lars Brandt's formula note and Dr. Zimmermann's memo both state M² = (R_p − R_f) × (σ_m / σ_p) — verify whether this is correct before computing. The correct M² formula per Modigliani & Modigliani (1997) is M² = Sharpe_p × σ_m + R_f. Show your work.

**Q8 — Information Ratio**

Using the full-period portfolio return and the up-market benchmark return from Exhibit C, compute the realized Information Ratio. The denominator is the tracking error — sample standard deviation (ddof=1) of active returns. Note that Dr. Zimmermann's memo uses ddof=0 — verify whether this is correct. Show your work.

**Q9 — Reconciliation**

Compare your results for Q1, Q5, Q7, and Q8 against Dr. Zimmermann's preliminary memo (Exhibit D). Identify all discrepancies, state the source of each error in the memo, and confirm which values are correct.
