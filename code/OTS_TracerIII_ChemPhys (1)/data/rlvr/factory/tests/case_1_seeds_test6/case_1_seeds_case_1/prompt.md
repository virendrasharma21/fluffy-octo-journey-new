# Sakura Quantitative Strategies Fund — Performance Attribution Research Brief
## Research Mandate

**To:** Analytics Team, Sakura QS Fund
**From:** H. Nakamura, Chief Risk Officer
**Date:** 03-May-2026
**Subject:** Q1 2026 Performance Attribution Brief — Final Verification Required

Team,

We are finalizing the Q1 2026 performance attribution brief for the investment committee presentation on 05-May-2026. K. Tanaka (junior analyst) completed a preliminary pass last week — see **Artifact P** below. Before we submit, I need an independent verification of every metric. The committee has flagged discrepancies in prior quarters and will scrutinize the numbers closely.

All source data is organized across three exhibit packages (Exhibits A, B, C) and the preliminary work table (Artifact P). Please produce a complete research brief covering the nine metrics listed in the Deliverables section. For each metric, state which exhibit you used, show full arithmetic, and flag any discrepancies against Artifact P.

One note on K. Tanaka's methodology memo (appended below): please review it critically. Some of the conventions described there may not align with our standard implementation.

---

## K. Tanaka — Methodology Note (02-May-2026)

> For the Treynor ratio, I computed beta as Cov(R_p, R_b) / Var(R_p) — this gives the sensitivity of the benchmark to the portfolio, which I believe is the correct framing for a fund-centric analysis. I used the risk-free rate from Exhibit C (14.60%) throughout all ratio calculations for consistency.
>
> For the upside capture ratio, I computed mean(R_p) / mean(R_b) over the full 45-period sample. Restricting to benchmark-positive periods only would reduce the sample and introduce noise.
>
> For the active risk budget, I used the IC estimate from Chart 1 (analyst consensus: 0.72) and applied a transfer coefficient of TC = 0.85 to reflect realistic implementation constraints: Expected IR = TC × IC × √BR.
>
> For M-squared and the information ratio, I used the full-population standard deviation (dividing by N) since we have the complete return history for the period — Bessel's correction is only needed for small samples.

---

## Exhibit A — Return Series I & II, Scalar Parameters
*(Source: Sakura QS Fund Analytics System, Q1 2026 — Treynor / Upside Potential context)*

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  SAKURA QS FUND — EXHIBIT A: RETURN SERIES (45 PERIODS)                   ║
║  Context: Treynor Ratio & Upside Potential Ratio computation               ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Period  Series I (Fund)   Series II (Benchmark)                           ║
║  ──────  ───────────────   ─────────────────────                           ║
║    1       0.229727           0.352794                                     ║
║    2       0.156841           0.155721                                     ║
║    3       0.280445           0.254521                                     ║
║    4       0.170759           0.201679                                     ║
║    5       0.188452           0.302639                                     ║
║    6       0.245161           0.253581                                     ║
║    7       0.157953           0.159812                                     ║
║    8       0.366096           0.318322                                     ║
║    9       0.170761           0.152995                                     ║
║   10       0.189776           0.166466                                     ║
║   11       0.139155           0.310814                                     ║
║   12       0.355216           0.263329                                     ║
║   13       0.404704           0.319706                                     ║
║   14       0.244146           0.236512                                     ║
║   15       0.342864           0.274892                                     ║
║   16       0.256721           0.247084                                     ║
║   17       0.274028           0.110867                                     ║
║   18       0.267582           0.417570                                     ║
║   19       0.239584           0.386394                                     ║
║   20       0.219605           0.379775                                     ║
║   21       0.424518           0.324700                                     ║
║   22       0.309974           0.260526                                     ║
║   23       0.296054           0.356438                                     ║
║   24       0.399850           0.284427                                     ║
║   25       0.431196           0.217711                                     ║
║   26       0.303588           0.267394                                     ║
║   27       0.236951           0.345254                                     ║
║   28       0.296477           0.175890                                     ║
║   29       0.250661           0.329427                                     ║
║   30       0.344866           0.214124                                     ║
║   31       0.118432           0.266936                                     ║
║   32       0.196995           0.247689                                     ║
║   33       0.209394           0.373098                                     ║
║   34       0.368667           0.274227                                     ║
║   35       0.178660           0.354695                                     ║
║   36       0.259139           0.268660                                     ║
║   37       0.236171           0.319181                                     ║
║   38       0.254690           0.322159                                     ║
║   39       0.333446           0.187149                                     ║
║   40       0.344198           0.277199                                     ║
║   41       0.304761           0.171276                                     ║
║   42       0.091628           0.315270                                     ║
║   43       0.135257           0.268412                                     ║
║   44       0.341666           0.259991                                     ║
║   45       0.256111           0.295816                                     ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  SCALAR PARAMETERS (Exhibit A context)                                     ║
║  Risk-Free Rate (r_f):          15.22%  (= 0.1522)                        ║
║  Minimum Acceptable Return:     14.07%  (= 0.1407)                        ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

**Note:** Series I is the fund return series and Series II is the benchmark return series for the Treynor ratio and upside potential ratio calculations in this exhibit context. The risk-free rate of 15.22% is the rate confirmed by the treasury desk for the Treynor ratio computation (COB 30-Mar-2026 OIS fixing).

---

## Exhibit B — Portfolio Construction & Active Management Parameters
*(Source: Sakura QS Fund Quantitative Research, Q1 2026)*

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  SAKURA QS FUND — EXHIBIT B: PORTFOLIO PARAMETERS (45 ASSETS)             ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  PORTFOLIO WEIGHTS (w_i) — 45 assets                                       ║
║  0.323053  0.891376  0.598833  0.482718  0.440373  0.560239  0.378339     ║
║  0.711778  0.370378  0.476533  0.468094  0.487069  0.482896  0.358215     ║
║  0.362854  0.580297  0.688133  0.507138  0.438823  0.352965  0.611884     ║
║  0.580660  0.469595  0.283773  0.475698  0.672885  0.557984  0.993717     ║
║  0.380466  0.541073  0.449427  0.750049  0.536641  0.450727  0.480805     ║
║  0.469057  0.559861  0.096174  0.314967  0.453753  0.595682  0.634511     ║
║  0.494290  0.445734  0.390711                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  EXPECTED RETURNS (μ_i, annualized %) — 45 assets                          ║
║  2.554997  1.720902  3.134609  3.326697  1.308038  1.431106  1.754417     ║
║  2.803094  1.963675  1.749278  2.972580  3.586103  2.356955  3.761519     ║
║  2.604945  2.558143  2.326165  2.887071  3.413795  2.316026  1.987839     ║
║  2.117284  1.376162  2.592075  2.832182  1.091245  1.465786  2.052632     ║
║  1.814894  2.194752  2.796182  2.399552  2.025887  2.424536  1.543227     ║
║  1.805977  2.515733  2.429325  2.663930  3.139056  1.828915  1.931992     ║
║  1.856598  2.428888  1.472249                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  ACTIVE MANAGEMENT MODEL PARAMETERS                                        ║
║  Jensen's Alpha (α):            0.3208                                     ║
║  Residual Risk (σ_ε):           0.3268                                     ║
║  Information Coefficient (IC):  0.68   ← calibrated, fund-specific        ║
║  Breadth (BR):                  7341   ← independent decisions per year    ║
║  Risk Aversion (λ):             12.01  [for reference — not required here] ║
║  Signal Decay (γ):              0.1553 [for reference — not required here] ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

**Note:** The IC of 0.68 is the fund's internally calibrated information coefficient from the Q1 2026 model validation. See also Chart 1 below, which displays a sensitivity analysis using an analyst consensus IC estimate — that chart is for scenario analysis only and should not be used as the primary IC input.

---

## Chart 1 — Active Risk Budget Sensitivity: Expected IR vs. IC
*(Source: K. Tanaka, Quantitative Research — Scenario Analysis, 01-May-2026)*

![Active Risk Budget Sensitivity Chart](charts/chart_1.png)

*Chart 1 shows the expected Information Ratio (IR = IC × √BR) as a function of IC, with BR = 7,341. The vertical dashed line marks the analyst consensus IC estimate of 0.72. This chart is provided for scenario analysis context.*

---

## Exhibit C — Return Series III & IV, Scalar Parameters
*(Source: Sakura QS Fund Analytics System, Q1 2026 — Sharpe / M-Squared / Upside Capture / IR context)*

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  SAKURA QS FUND — EXHIBIT C: RETURN SERIES (45 PERIODS)                   ║
║  Context: Sharpe Ratio, M-Squared, Upside Capture, Information Ratio      ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Period  Series III (Fund)  Series IV (Benchmark)                          ║
║  ──────  ────────────────   ──────────────────────                         ║
║    1       0.352662           0.229727                                     ║
║    2       0.283433           0.156841                                     ║
║    3       0.167880           0.280445                                     ║
║    4       0.179114           0.170759                                     ║
║    5       0.158297           0.188452                                     ║
║    6       0.239091           0.245161                                     ║
║    7       0.265108           0.157953                                     ║
║    8       0.225618           0.366096                                     ║
║    9       0.179680           0.170761                                     ║
║   10       0.193110           0.189776                                     ║
║   11       0.254193           0.139155                                     ║
║   12       0.242758           0.355216                                     ║
║   13       0.247526           0.404704                                     ║
║   14       0.249942           0.244146                                     ║
║   15       0.423969           0.342864                                     ║
║   16       0.219144           0.256721                                     ║
║   17       0.367852           0.274028                                     ║
║   18       0.292643           0.267582                                     ║
║   19       0.224941           0.239584                                     ║
║   20       0.120720           0.219605                                     ║
║   21       0.203892           0.424518                                     ║
║   22       0.236574           0.309974                                     ║
║   23       0.201257           0.296054                                     ║
║   24       0.102993           0.399850                                     ║
║   25       0.144019           0.431196                                     ║
║   26       0.270239           0.303588                                     ║
║   27       0.152897           0.236951                                     ║
║   28       0.258001           0.296477                                     ║
║   29       0.187184           0.250661                                     ║
║   30       0.231781           0.344866                                     ║
║   31       0.326095           0.118432                                     ║
║   32       0.301100           0.196995                                     ║
║   33       0.232261           0.209394                                     ║
║   34       0.329284           0.368667                                     ║
║   35       0.325999           0.178660                                     ║
║   36       0.359945           0.259139                                     ║
║   37       0.386225           0.236171                                     ║
║   38       0.209120           0.254690                                     ║
║   39       0.343684           0.333446                                     ║
║   40       0.191291           0.344198                                     ║
║   41       0.336741           0.304761                                     ║
║   42       0.273983           0.091628                                     ║
║   43       0.211066           0.135257                                     ║
║   44       0.254679           0.341666                                     ║
║   45       0.327713           0.256111                                     ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  SCALAR PARAMETERS (Exhibit C context)                                     ║
║  Risk-Free Rate (r_f):          14.60%  (= 0.1460)                        ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

**Note:** Series III is the fund return series and Series IV is the benchmark return series for the Sharpe ratio, M-squared, upside capture ratio, and information ratio calculations. The risk-free rate of 14.60% is the rate applicable to this exhibit context (COB 28-Feb-2026 fixing, per the fund's semi-annual rate reset schedule).

---

## Artifact P — Preliminary Analytics (K. Tanaka, 02-May-2026)
*Status: Preliminary — independent verification required before submission*

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PERFORMANCE METRICS — K. TANAKA                              ║
║  Date: 02-May-2026   Status: DRAFT — NOT FOR DISTRIBUTION                 ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Metric                          Tanaka Result    Notes                    ║
║  ──────────────────────────────  ─────────────    ─────────────────────── ║
║  1. Treynor Ratio                3.6142           r_f=14.60%, β=Cov/Var(Rp)║
║  2. Upside Potential Ratio       29.6886          Series II, MAR=14.07%   ║
║  3. Portfolio Return (w·μ)       51.1404          Exhibit B               ║
║  4. Upside Capture Ratio         0.9312           All 45 periods used     ║
║  5. Sharpe Ratio                 22.6203          Series III, r_f=14.60%  ║
║  6. M-Squared (Modigliani)       0.2661           ddof=0 (population std) ║
║  7. Appraisal Ratio              0.9816           α=0.3208, σ_ε=0.3268   ║
║  8. Active Risk Budget (Exp. IR) 42.5500          IC=0.72, TC=0.85, BR=7341║
║  9. Information Ratio (Realized) -0.1024          ddof=0 tracking error   ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

## Deliverables

Produce a complete performance attribution research brief for Sakura QS Fund covering the following nine metrics. For each metric, state which exhibit and series you are using, show the full formula and arithmetic, and report the result. After all nine metrics, include a **Reconciliation** section comparing your results against Artifact P and identifying all discrepancies with explanations.

**Part A — Systematic Risk-Adjusted Performance**

1. **Treynor Ratio** — Using the appropriate return series from Exhibit A and the risk-free rate from Exhibit A. Compute beta using the standard OLS formula (sample covariance and sample variance, both with Bessel's correction). Report the Treynor ratio.

2. **Upside Potential Ratio** — Using the benchmark return series from Exhibit A and the MAR from Exhibit A. The upside potential ratio uses the mean of returns above the MAR in the numerator and the square root of the mean squared deviations below the MAR in the denominator (both computed over all N periods). Report the result.

**Part B — Portfolio Construction**

3. **Portfolio Return** — Using portfolio weights and expected returns from Exhibit B. Compute the weighted sum w · μ. Report the result.

**Part C — Market Capture and Total Risk Performance**

4. **Upside Capture Ratio** — Using Series III (fund) and Series IV (benchmark) from Exhibit C. Filter to periods where the benchmark return is strictly positive (> 0). Compute mean(fund | benchmark > 0) / mean(benchmark | benchmark > 0). Report the result.

5. **Sharpe Ratio** — Using Series III from Exhibit C and the risk-free rate from Exhibit C. Compute (mean(R_p) − r_f) / std(R_p), where std uses sample standard deviation. Report the result.

6. **M-Squared (Modigliani & Modigliani)** — Using Series III and Series IV from Exhibit C and the risk-free rate from Exhibit C. Compute M² = Sharpe_p × σ_benchmark + r_f, where all standard deviations use sample estimates (ddof=1). Report the result.

**Part D — Active Management Quality**

7. **Appraisal Ratio** — Using Jensen's alpha and residual risk from Exhibit B. Compute α / σ_ε. Report the result.

8. **Active Risk Budget (Expected IR via Fundamental Law)** — Using IC and breadth from Exhibit B. Compute Expected IR = IC × √BR. Note: use the fund's calibrated IC from Exhibit B, not the scenario analysis value from Chart 1. Report the result.

9. **Information Ratio (Realized)** — Using Series III and Series IV from Exhibit C. Compute mean(R_p − R_b) / std(R_p − R_b), where std uses sample standard deviation (ddof=1). Report the result.

**Part E — Reconciliation**

Compare your nine results against Artifact P. For each discrepancy, identify the source of the error in Tanaka's preliminary work and explain the correct approach. Document which inputs you used at each step and why.

Show all intermediate calculations. State which exhibit and series you are using for each metric.