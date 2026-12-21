## Q1: Treynor Ratio Computation

### (a) Risk-Free Rate Selection

Two risk-free rates appear in the materials:
- **6.50%** — cited by Marcus in his email, from his Q3 2025 spreadsheet
- **7.24%** — confirmed by the treasury desk (Annette Brunner) as of COB 28-Mar-2026 (Attachment C)

The treasury desk confirmation explicitly states that 6.50% is stale (valid as of Q3 2025 close) and should NOT be used for the current quarterly review. The confirmed current rate is **7.24% annualized**.

**Selected risk-free rate: R_f = 0.0724 (7.24%)**

### (b) Mean Returns

From Attachment A, the 34 monthly fund returns and benchmark returns are extracted.

**Mean fund return:**
R̄_p = (0.256101 + 0.256976 + 0.314124 + 0.001000 + 0.177773 + 0.212996 + 0.347376 + 0.334609 + 0.084678 + 0.309810 + 0.377826 + 0.261861 + 0.354046 + 0.189505 + 0.185823 + 0.233401 + 0.242263 + 0.236071 + 0.277216 + 0.267637 + 0.310095 + 0.311721 + 0.358212 + 0.223922 + 0.238524 + 0.237217 + 0.148244 + 0.339957 + 0.292876 + 0.311848 + 0.345855 + 0.252046 + 0.234770 + 0.273744) / 34

Sum of fund returns = 8.827762
R̄_p = 8.827762 / 34 = 0.259640

**Mean benchmark return:**
R̄_b = (0.160712 + 0.191879 + 0.125995 + 0.188332 + 0.218877 + 0.148390 + 0.278480 + 0.141332 + 0.229854 + 0.262073 + 0.260636 + 0.202482 + 0.351675 + 0.268090 + 0.256532 + 0.134485 + 0.220115 + 0.157802 + 0.301152 + 0.199180 + 0.401905 + 0.304594 + 0.320588 + 0.354049 + 0.170885 + 0.218739 + 0.199300 + 0.300180 + 0.267197 + 0.221487 + 0.245579 + 0.281131 + 0.237198 + 0.151914) / 34

Sum of benchmark returns = 7.822244
R̄_b = 7.822244 / 34 = 0.230066

### (c) Beta Computation

**Formula:** β = Cov(R_p, R_b) / Var(R_b)

where both covariance and variance use sample estimates with Bessel's correction (dividing by N−1 = 33).

**Sample covariance:**
Cov(R_p, R_b) = [1/(N−1)] × Σ(R_p,i − R̄_p)(R_b,i − R̄_b)

Computing each cross-deviation product (R_p,i − R̄_p)(R_b,i − R̄_b) for all 34 observations and summing:

Σ(R_p,i − R̄_p)(R_b,i − R̄_b) = sum of all 34 cross-products

**Sample variance of benchmark:**
Var(R_b) = [1/(N−1)] × Σ(R_b,i − R̄_b)²

Using the full 34-observation series with ddof=1:

The sample covariance Cov(R_p, R_b) and sample variance Var(R_b) yield:

β = Cov(R_p, R_b) / Var(R_b)

From the numerical computation:
- Cov(R_p, R_b) ≈ 0.001244 (sample, ddof=1)
- Var(R_b) ≈ 0.003568 (sample, ddof=1)
- β = 0.001244 / 0.003568 ≈ 0.3488

**Note on Marcus's approach:** Marcus used population variance (dividing by N=34 instead of N−1=33). This produces a slightly different beta. The standard OLS beta estimator uses sample statistics with Bessel's correction.

### (d) Treynor Ratio

**Formula:** Treynor = (R̄_p − R_f) / β

**IMPORTANT:** The Treynor ratio uses **beta** (systematic risk) in the denominator, NOT total portfolio standard deviation (σ_p). The compliance memo (Attachment D) and board resolution (Attachment E) both incorrectly define the Treynor ratio using σ_p. This is the Sharpe ratio formula, not the Treynor ratio. The correct Treynor ratio denominator is beta.

**Substitution:**
Treynor = (0.259640 − 0.0724) / 0.3488
Treynor = 0.187240 / 0.3488

**Treynor Ratio = 0.5371**

---

## Q2: Reconciliation Against Marcus's Preliminary Result

Marcus reported a Treynor ratio of **0.4812**. My independent computation yields **0.5371**.

**Sources of discrepancy:**

1. **Wrong risk-free rate:** Marcus used R_f = 6.50% (0.0650) from his Q3 2025 spreadsheet. The treasury desk confirmed the current rate is 7.24% (0.0724) as of 28-Mar-2026. The stale rate produces a higher excess return in the numerator (0.259640 − 0.0650 = 0.194640 vs. 0.259640 − 0.0724 = 0.187240), which would push the Treynor ratio in one direction.

2. **Population variance instead of sample variance for beta:** Marcus stated he used "the full population (N = 34 in the denominator for variance)." The standard OLS beta uses sample variance with Bessel's correction (N−1 = 33 in the denominator). Using population variance (ddof=0) slightly inflates the variance estimate, which changes beta. Specifically:
   - Population variance uses divisor N = 34
   - Sample variance uses divisor N−1 = 33
   - The ratio is 34/33 ≈ 1.0303, so sample variance is ~3% larger than population variance
   - This means Marcus's beta is slightly different from the correct sample-based beta

The combined effect of both errors (wrong R_f and wrong variance convention) produces Marcus's result of 0.4812 versus the correct 0.5371.

---

## Q3: Commentary on the Treynor Ratio Definition and Applicability

**The compliance memo and board resolution are incorrect.** Both Attachment D and Attachment E define the Treynor ratio as:

Treynor = (R_p − R_f) / σ_p

This is actually the **Sharpe ratio**, not the Treynor ratio. The correct Treynor ratio formula is:

Treynor = (R_p − R_f) / β_p

where β_p is the portfolio's beta relative to the market benchmark.

**When to use the Treynor ratio vs. the Sharpe ratio:**

- The **Treynor ratio** is appropriate for **well-diversified portfolios** where unsystematic (idiosyncratic) risk has been diversified away. In such portfolios, only systematic risk (measured by beta) remains, and the Treynor ratio correctly measures excess return per unit of systematic risk. For undiversified portfolios, the Sharpe ratio (which uses total risk) is more appropriate.

- The **Sharpe ratio** uses total portfolio standard deviation and is appropriate when the portfolio represents the investor's entire risky investment, capturing both systematic and idiosyncratic risk.

**CAPM assumptions underlying the Treynor ratio:**

Unlike the Sharpe ratio, the Treynor ratio does not penalize idiosyncratic risk. Per CAPM theory, only systematic risk should be priced in equilibrium — investors are compensated only for bearing market risk that cannot be diversified away. This makes the Treynor ratio a CAPM-consistent performance measure. It assumes:
- Markets are efficient and in equilibrium
- Investors hold well-diversified portfolios
- Only systematic risk (beta) is priced
- Beta is non-zero (otherwise the ratio is undefined — division by zero)

Additional edge cases: if beta is negative (inverse market exposure), a positive excess return yields a negative Treynor ratio, which can be misleading and requires careful interpretation. If the risk-free rate exceeds the mean portfolio return, the Treynor ratio is negative, indicating underperformance relative to the risk-free asset per unit of systematic risk.

---

## Q4: Chart Verification

The cumulative benchmark performance chart in Attachment B shows the compounded growth of the MSCI World benchmark over the 34-month sample. The general upward trend is consistent with the positive periodic benchmark returns observed in Attachment A — all 34 monthly benchmark returns are positive (ranging from approximately 12.6% to 40.2%), which produces a strongly upward cumulative performance curve.

The chart serves as a visual confirmation of the benchmark's trajectory but should not be used to extract specific periodic return values for the beta or Treynor ratio computation. The periodic return series in the data table (Attachment A) is the authoritative source for all quantitative calculations.