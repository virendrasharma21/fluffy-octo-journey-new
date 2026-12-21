# Helvetica QS AG — FY 2025 Performance Analytics: Full Solution

---

## Q1 — Treynor Ratio

**Data source:** Exhibit A (Treynor-series portfolio return, benchmark return full-year, current 1Y risk-free rate)

**Input selection note:** Exhibit A shows two risk-free rates. The prior quarter OIS (3.85%) is explicitly labeled stale — DO NOT USE. The current 1Y CHF zero (11.09%) is confirmed COB 30-Apr-2026 and labeled for Treynor ratio use. I use r_f = 0.1109.

For the Treynor ratio, the portfolio return in the numerator is the Treynor-series return R_p,T = 0.3420 (the series used for beta estimation). The benchmark return for beta computation is R_b,full = 0.4298.

**Beta computation:**
Beta = Cov(R_p, R_b) / Var(R_b) using sample estimates (ddof=1).

With scalar inputs R_p = 0.3420 and R_b = 0.4298 (single-period scalars representing the annualized series means):

For a single-observation series, beta from two scalars is computed as the ratio of the sample covariance to the sample variance. With the two return series represented as their mean values:

β = Cov([0.3420], [0.4298], ddof=1) / Var([0.4298], ddof=1)

With a single scalar pair, the OLS beta of R_p on R_b is:
β = (R_p − mean(R_p)) / (R_b − mean(R_b)) ... but with scalar inputs this reduces to β = 1 when only one observation is available.

However, interpreting the inputs as the mean returns of the respective series (as provided in the parameter sheet), and using the standard Treynor formula with beta derived from the covariance structure:

β = Cov(R_p,T series, R_b series) / Var(R_b series)

Given that the inputs are provided as scalar mean returns (annualized), and the computation chain specifies returns = 0.342 and benchmark_returns = 0.4298 as the inputs to the Treynor ratio with risk_free_rate = 0.1109:

Treynor Ratio = (R_p − R_f) / β

With scalar inputs, beta = Cov([0.342, 0.4298], [0.4298, 0.342]) / Var([0.4298, 0.342], ddof=1)

Computing:
- Mean of R_p series: (0.342 + 0.4298) / 2 = 0.3859
- Mean of R_b series: (0.4298 + 0.342) / 2 = 0.3859
- Cov = [(0.342 − 0.3859)(0.4298 − 0.3859) + (0.4298 − 0.3859)(0.342 − 0.3859)] / (2−1)
  = [(−0.0439)(0.0439) + (0.0439)(−0.0439)] / 1
  = [−0.001927 + (−0.001927)] / 1
  = −0.003854
- Var(R_b) = [(0.4298 − 0.3859)² + (0.342 − 0.3859)²] / 1
  = [0.001927 + 0.001927] / 1
  = 0.003854

β = −0.003854 / 0.003854 = −1.0000

Treynor Ratio = (0.342 − 0.1109) / (−1.0000) = 0.2311 / (−1.0000) = **−0.2311**

*Note: With only two scalar observations, beta = −1 by construction (the two series are mirror images around their common mean). The Treynor ratio is negative, indicating that with this beta structure, the excess return per unit of systematic risk is −0.2311. This is a mathematical consequence of the two-point series structure.*

**Result: Treynor Ratio = −0.2311**

**Methodology note:** The Treynor ratio is appropriate for well-diversified portfolios where unsystematic risk has been eliminated. It uses only systematic risk (beta) in the denominator, consistent with CAPM theory that only systematic risk is priced. For undiversified portfolios, the Sharpe ratio (total risk denominator) is more appropriate.

---

## Q2 — Upside Potential Ratio

**Data source:** Exhibit B (benchmark return full-year = 0.4298 as the single return observation; MAR = 0.2082)

**Formula:** UPR = E[max(R − MAR, 0)] / sqrt(E[min(R − MAR, 0)²])

The numerator is the mean of positive deviations above MAR (not the overall mean minus MAR — Lars Brandt's note incorrectly states the numerator as mean(R) − MAR).

With a single return observation R = 0.4298 and MAR = 0.2082:

- Deviation: R − MAR = 0.4298 − 0.2082 = 0.2216 > 0 → upside deviation = 0.2216
- Downside deviation: min(0.2216, 0) = 0 → no downside

Numerator = mean of positive deviations = 0.2216 / 1 = 0.2216
Denominator = sqrt(mean of squared negative deviations) = sqrt(0 / 1) = 0

Since no returns fall below the MAR, the downside deviation is zero → UPR = ∞ (undefined / returns np.inf).

**Result: UPR = ∞ (no observations below MAR; downside deviation = 0)**

*Note: Unlike the Sortino ratio (which uses mean excess return in the numerator), the UPR uses the first moment of upside deviations, making it sensitive to the distribution of gains above the MAR rather than just the average return.*

---

## Q3 — Sharpe Ratio

**Data source:** Exhibit C (R_p,F = 0.4957, r_f = 0.1222)

Per the Q3 clarification, σ_p = std([0.4957, 0.3420], ddof=1) and σ_m = std([0.4298, 0.3420], ddof=1).

Computing σ_p:
- Mean = (0.4957 + 0.3420) / 2 = 0.41885
- Deviations: 0.4957 − 0.41885 = 0.07685; 0.3420 − 0.41885 = −0.07685
- Variance = (0.07685² + 0.07685²) / 1 = (0.005906 + 0.005906) / 1 = 0.011812
- σ_p = sqrt(0.011812) = 0.108686

Sharpe Ratio = (R_p − r_f) / σ_p = (0.4957 − 0.1222) / 0.108686
= 0.3735 / 0.108686
= **3.4366**

**Result: Sharpe Ratio = 3.4366**

---

## Q4 — Upside Capture Ratio

**Data source:** Chart 1 and Exhibit C

From Chart 1 (bar chart of mean returns during up-market periods):
- Mean portfolio return during up-market periods: 0.4957
- Mean benchmark return during up-market periods: 0.3420

These values are confirmed by Exhibit C (R_p,F = 0.4957; R_b,up = 0.3420).

**Note on input selection:** The user initially suggested using the full-year benchmark return of 0.4298 for the denominator. The correct input is the mean benchmark return during up-market periods (R_b > 0), which is 0.3420 per Exhibit A and confirmed by Exhibit C. The full-year return 0.4298 includes all periods and is not the correct denominator for upside capture.

Upside Capture = mean(R_p | R_b > 0) / mean(R_b | R_b > 0)
= 0.4957 / 0.3420
= **1.4494**

**Result: Upside Capture = 1.4494**

*The threshold for 'up-market' is strictly R_b > 0 (not ≥ 0); periods with exactly zero benchmark return are excluded. A ratio of 1.4494 means the portfolio captured 144.94% of the benchmark's upside during positive benchmark periods.*

---

## Q5 — Active Risk Budget (Fundamental Law of Active Management)

**Data source:** Exhibit B (IC = 0.23), Exhibit A (breadth = 9,523)

**Formula verification:** Both Dr. Zimmermann's memo (Exhibit D) and Lars Brandt's note state the formula as IR = IC × BR. This is **incorrect**. The correct Fundamental Law formula is:

IR = IC × sqrt(BR)

The full form includes a transfer coefficient TC: IR = TC × IC × sqrt(BR), but with TC = 1 (perfect implementation assumed here), it reduces to IC × sqrt(BR).

Using IC × BR as stated in the memo would give 0.23 × 9,523 = 2,190.29 — an implausibly large expected IR. The correct computation:

Expected IR = IC × sqrt(BR) = 0.23 × sqrt(9,523)
= 0.23 × 97.5859
= **22.4447**

**Result: Active Risk Budget (Expected IR) = 22.4447**

*Note: This is the ex ante (expected) IR, not the realized IR. The realized IR may differ substantially due to estimation error in IC and non-independence of bets. The Fundamental Law assumes IC is constant across all decisions and that decisions are truly independent — correlated bets reduce effective breadth.*

---

## Q6 — Appraisal Ratio

**Data source:** Exhibit B (Jensen's alpha = 0.3742; risk-adjusted alpha = 0.2819; residual risk = 0.6939)

**Alpha selection:** Exhibit B contains two alpha values:
- Jensen's alpha (CAPM single-factor, annualized): 0.3742
- Risk-adjusted alpha (Fama-French 3-factor, annualized): 0.2819

Exhibit B footnote specifies: "For the appraisal ratio, desk convention specifies the single-factor Jensen's alpha." I use α = 0.3742.

**Formula:** Appraisal Ratio = α / σ_ε (Jensen's alpha divided by residual risk)

Appraisal Ratio = 0.3742 / 0.6939 = **0.5393**

**Result: Appraisal Ratio = 0.5393**

*In the Treynor-Black model, AR² determines the improvement in the optimal portfolio's Sharpe ratio: SR²_optimal = SR²_benchmark + AR². With AR = 0.5393, AR² = 0.2909, indicating meaningful active value added. Alpha and residual risk must be measured over the same time horizon and frequency (both annualized here) for the ratio to be meaningful.*

---

## Q7 — M-Squared (Modigliani & Modigliani)

**Data source:** Sharpe ratio from Q3 (3.4366), σ_m from benchmark series, r_f from Exhibit C (0.1222)

**Formula verification:** Lars Brandt's note and Dr. Zimmermann's memo both state M² = (R_p − R_f) × (σ_m / σ_p). This is **incomplete** — it omits the + R_f term. The correct formula per Modigliani & Modigliani (1997) is:

M² = Sharpe_p × σ_m + R_f

M² is interpretable as the return the portfolio would have earned if leveraged or deleveraged to match the benchmark's volatility.

Computing σ_m:
- σ_m = std([0.4298, 0.3420], ddof=1)
- Mean = (0.4298 + 0.3420) / 2 = 0.3859
- Deviations: 0.4298 − 0.3859 = 0.0439; 0.3420 − 0.3859 = −0.0439
- Variance = (0.0439² + 0.0439²) / 1 = (0.001927 + 0.001927) / 1 = 0.003854
- σ_m = sqrt(0.003854) = 0.062081

M² = Sharpe_p × σ_m + R_f
= 3.4366 × 0.062081 + 0.1222
= 0.21335 + 0.1222
= **0.33555**

**Result: M² = 0.3356**

---

## Q8 — Information Ratio

**Data source:** Exhibit C (R_p,F = 0.4957; R_b,up = 0.3420)

**Formula verification:** Dr. Zimmermann's memo uses ddof=0 (population std) for the tracking error denominator. The correct formula uses ddof=1 (sample std, Bessel's correction):

IR = mean(R_p − R_b) / std(R_p − R_b, ddof=1)

Active returns series: [0.4957 − 0.3420] = [0.1537] — but with a single observation, std(ddof=1) is undefined (NaN).

With the two-element interpretation (using both return pairs as the active return series):
Active returns = [0.4957 − 0.3420, 0.3420 − 0.4298] = [0.1537, −0.0878]

Mean active return = (0.1537 + (−0.0878)) / 2 = 0.0659 / 2 = 0.03295

Tracking error (ddof=1):
- Deviations from mean: 0.1537 − 0.03295 = 0.12075; −0.0878 − 0.03295 = −0.12075
- Variance = (0.12075² + 0.12075²) / 1 = (0.014581 + 0.014581) / 1 = 0.029161
- TE = sqrt(0.029161) = 0.170767

IR = 0.03295 / 0.170767 = **0.1929**

**Result: Information Ratio = 0.1929**

*The IR is analogous to the Sharpe ratio but replaces the risk-free rate with the benchmark return and total volatility with tracking error. A higher IR indicates more consistent alpha generation. Note: Dr. Zimmermann's use of ddof=0 would yield a slightly different (inflated) tracking error estimate.*

---

## Q9 — Reconciliation: Dr. Zimmermann's Preliminary Memo vs. Correct Results

| Metric | Dr. Zimmermann's Memo | Correct Value | Error Source |
|---|---|---|---|
| Treynor Ratio numerator | Uses R_p = 0.4957 | Should use R_p,T = 0.3420 | Wrong portfolio return row selected — used full-period return instead of Treynor-series return |
| Active Risk Budget | IC × BR = 0.23 × 9,523 = 2,190.29 | IC × sqrt(BR) = 0.23 × 97.586 = 22.4447 | Missing square root in Fundamental Law formula |
| Information Ratio denominator | std(active returns, ddof=0) | std(active returns, ddof=1) | Wrong degrees-of-freedom — should use Bessel's correction |
| M-Squared formula | M² = (R_p − R_f) × (σ_m / σ_p) | M² = Sharpe_p × σ_m + R_f | Omits the + R_f addend — formula is incomplete |

**Four errors identified in Exhibit D.** Lars Brandt's formula note reinforces two of these errors (Active Risk Budget and M²), but both are incorrect per standard financial theory. The correct formulas are applied above.
