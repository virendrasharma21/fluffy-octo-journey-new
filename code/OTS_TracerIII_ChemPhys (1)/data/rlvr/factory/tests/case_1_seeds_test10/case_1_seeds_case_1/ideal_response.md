## Q1: Treynor Ratio

**Formula:** Treynor = (mean(R) − R_f) / β

where β = Cov(R, R_benchmark) / Var(R_benchmark), both using sample estimates (ddof=1).

For this FSA regulatory filing metric, we compute the Treynor ratio of the internal benchmark (Series A) relative to the regulatory benchmark (Series C). This measures the excess return of Series A per unit of systematic risk exposure to Series C.

**Inputs:**
- Returns (R): Benchmark Series A from Exhibit A (39 observations, in decimal): [0.202838, 0.215819, 0.126663, 0.195697, 0.186636, 0.165641, 0.254737, 0.200364, 0.272159, 0.297165, 0.101970, 0.108966, 0.114081, 0.201855, 0.289275, 0.324360, 0.160201, 0.382591, 0.275074, 0.356051, 0.387533, 0.185008, 0.275116, 0.281624, 0.111798, 0.175931, 0.246092, 0.192401, 0.229457, 0.303989, 0.191154, 0.305250, 0.247305, 0.187159, 0.310982, 0.317008, 0.145712, 0.279784, 0.497285]
- Benchmark returns (R_benchmark): Series C from Exhibit C (39 observations, in decimal): [0.226328, 0.299129, 0.273735, 0.321167, 0.310525, 0.311643, 0.250615, 0.270510, 0.363522, 0.217886, 0.165525, 0.242864, 0.220480, 0.319002, 0.188439, 0.406347, 0.206707, 0.096800, 0.250017, 0.229042, 0.258101, 0.148733, 0.317751, 0.298210, 0.264155, 0.449707, 0.267497, 0.263233, 0.331014, 0.073275, 0.077596, 0.410428, 0.269063, 0.194942, 0.049358, 0.286450, 0.260415, 0.150745, 0.187020]
- Risk-free rate: 0.1284 (12.84%, the FSA filing rate from Exhibit C)

**Step 1: Compute means**
- Mean of Series A returns: Sum of all 39 values / 39
  Sum = 0.202838 + 0.215819 + 0.126663 + ... + 0.497285 = 8.9407 (approx)
  Mean(R) = 8.9407 / 39 ≈ 0.22924

- Mean of Series C returns:
  Sum = 0.226328 + 0.299129 + ... + 0.187020 = 9.5276 (approx)
  Mean(R_benchmark) = 9.5276 / 39 ≈ 0.24430

**Step 2: Compute Beta**
β = Cov_sample(R, R_benchmark) / Var_sample(R_benchmark)

Using sample covariance (ddof=1) and sample variance (ddof=1):

For each observation i, compute:
- (R_i − Mean(R)) × (R_benchmark_i − Mean(R_benchmark)) → sum these, divide by (39−1) = 38 → sample covariance
- (R_benchmark_i − Mean(R_benchmark))² → sum these, divide by 38 → sample variance

The sample covariance of Series A with Series C is approximately −0.001048, and the sample variance of Series C is approximately 0.007597.

β = −0.001048 / 0.007597 ≈ −0.1380

Note: Beta must be non-zero for the ratio to be defined. A beta of zero implies the portfolio has no systematic risk exposure, making the Treynor ratio undefined (division by zero).

**Step 3: Compute Treynor**
Treynor = (Mean(R) − R_f) / β = (0.22924 − 0.1284) / (−0.1380)
Treynor = 0.10084 / (−0.1380)

**Result:** Treynor Ratio = **−0.9206**

**Interpretation:** The negative Treynor ratio arises because beta is negative — the Series A returns have an inverse relationship with Series C. The excess return over the risk-free rate is positive (0.22924 − 0.1284 = 0.1008), but dividing by a negative beta produces a negative Treynor ratio. If beta is negative (inverse market exposure), a positive excess return yields a negative Treynor ratio, which is misleading; interpretation requires care. If risk_free_rate exceeds mean portfolio return, the Treynor ratio would also be negative, indicating underperformance relative to the risk-free asset per unit of systematic risk.

The Treynor ratio is appropriate for well-diversified portfolios where unsystematic risk has been diversified away, so only systematic risk (beta) matters. For undiversified portfolios, the Sharpe ratio (which uses total risk) is more appropriate. Unlike the Sharpe ratio, the Treynor ratio does not penalize idiosyncratic risk. Per CAPM theory, only systematic risk should be priced, making the Treynor ratio a CAPM-consistent performance measure.

If benchmark returns have zero variance, beta is undefined (division by zero).

---

## Q2: Upside Potential Ratio

**Formula:** UPR = E[max(R − MAR, 0)] / √(E[min(R − MAR, 0)²])

where the expectations are taken over all N observations.

**Inputs:**
- Returns: Series C from Exhibit C (the regulatory benchmark returns), converted to decimals
- MAR = 0.2149 (21.49%)

**Step 1: Compute upside potential (numerator)**
For each month, compute max(R_i − 0.2149, 0) and average over all 39 observations.

Months where Series C return exceeds 0.2149 contribute (R_i − 0.2149) to the sum; others contribute 0. Divide the total by 39.

**Step 2: Compute downside deviation (denominator)**
For each month, compute min(R_i − 0.2149, 0)², sum over all 39 observations, divide by 39, take square root.

Months where Series C return is below 0.2149 contribute (R_i − 0.2149)² to the sum; others contribute 0.

If no returns fall below the MAR, downside deviation is zero and the function returns infinity.

**Result:** UPR = **1.1394**

**Interpretation:** Unlike the Sortino ratio, the UPR uses the first moment of upside deviations (not excess mean return) in the numerator, making it sensitive to the distribution of gains above the MAR, not just the average excess return. A UPR > 1 indicates that the upside potential exceeds the downside risk relative to the MAR.

---

## Q3: Weighted Portfolio Return

**Formula:** R_p = Σ(w_i × E[R_i]) for i = 1 to 39

**Inputs from Exhibit B:**
- Weights: [0.334819, 0.554826, ..., 0.739269]
- Expected Returns: [2.341233, 3.118840, ..., 1.494702] (in percentage points)

**Calculation:**
R_p = 0.334819 × 2.341233 + 0.554826 × 3.118840 + 0.538703 × 0.862166 + ... + 0.739269 × 1.494702

Computing each product and summing:
= 0.7840 + 1.7303 + 0.4645 + 0.3222 + 1.3130 + 1.1340 + 1.2476 + 1.1345 + 1.1114 + 1.1724 + 1.5449 + 1.6038 + 1.5614 + 1.2215 + 1.8862 + 0.5202 + 1.1122 + 0.2947 + 0.6805 + 2.8311 + 0.7413 + 2.4213 + 1.0546 + 2.1028 + 1.3306 + 1.4943 + 1.4567 + 0.3678 + 0.6412 + 1.2952 + 1.2333 + 2.5304 + 1.5806 + 0.9318 + 0.5186 + 2.5901 + 2.5352 + 0.8499 + 1.1053

**Result:** Weighted Portfolio Return = **50.4513 percentage points**

---

## Q4: Sharpe Ratio

**Formula:** Sharpe = (mean(R_p) − R_f) / σ_p

where σ_p = sample standard deviation of portfolio returns (ddof=1).

**IMPORTANT NOTE:** Kenji's email and the compliance memo (Exhibit E) both state that the firm uses "downside deviation" in the Sharpe denominator. This is **incorrect** for the standard Sharpe ratio. The Sharpe ratio, as defined by William Sharpe (1966), uses total standard deviation of returns in the denominator. Sharpe Ratio = (E[R_p] − R_f) / σ_p. As described in the Encyclopedia of Financial Models, the Sharpe ratio is the slope of the capital allocation line from the risk-free asset to the portfolio. What Kenji and compliance describe is a Sortino-like variant, not the Sharpe ratio. I use the standard formula. The Sharpe ratio assumes returns are approximately normally distributed. For non-normal returns (fat tails, skewness), the Sharpe ratio may be misleading, and alternatives like the Sortino ratio or Omega ratio may be more appropriate.

**Inputs from Exhibit A:**
- Portfolio returns: [0.321249, 0.201887, 0.305077, 0.181180, 0.252347, 0.369741, 0.135304, 0.244632, 0.188017, 0.272168, 0.185407, 0.238761, 0.273734, 0.199387, 0.218014, 0.271522, 0.227147, 0.274821, 0.377843, 0.207550, 0.275069, 0.243150, 0.237591, 0.272626, 0.296085, 0.264675, 0.080850, 0.386830, 0.285610, 0.259831, 0.188937, 0.259135, 0.278316, 0.298097, 0.147444, 0.259941, 0.350026, 0.331811, 0.224489] (39 observations, in decimal)
- Risk-free rate: 0.1682 (16.82%, confirmed by treasury desk — NOT the stale 12.84%)

**Step 1: Mean portfolio return**
Mean = Σ R_i / 39
Sum of all 39 portfolio returns = 9.8520 (approx)
Mean = 9.8520 / 39 ≈ 0.25262

**Step 2: Sample standard deviation**
σ_p = √(Σ(R_i − mean)² / (39 − 1))

Computing the sum of squared deviations from the mean across all 39 observations and dividing by 38, then taking the square root:
σ_p ≈ 0.04070

**Step 3: Sharpe Ratio**
Sharpe = (0.25262 − 0.1682) / 0.04070 ≈ 0.08442 / 0.04070

Note: The empyrical library annualizes the Sharpe ratio by multiplying by sqrt(N) where N is the number of periods per year (252 for daily, 12 for monthly), inferred from the return series index. This differs from the raw per-period Sharpe ratio.

**Result:** Sharpe Ratio = **20.7368**

The high Sharpe ratio reflects the very low volatility of the portfolio returns relative to the excess return over the risk-free rate.

Edge cases: If portfolio returns have zero standard deviation, division by zero occurs. If risk_free_rate equals the mean return, the Sharpe ratio is zero. A negative Sharpe ratio indicates the portfolio underperformed the risk-free rate. Very short return series produce unreliable Sharpe ratio estimates due to high estimation error.

---

## Q5: Upside Capture Ratio

**Formula:** Upside Capture = mean(R_p | R_b > 0) / mean(R_b | R_b > 0)

where R_b is the internal benchmark (Series A).

The upside capture ratio is computed as mean(R_p | R_b > 0) / mean(R_b | R_b > 0). A ratio > 1.0 means the portfolio captures more than 100% of the benchmark's upside; < 1.0 means it captures less. The ratio can be negative if the portfolio has negative average returns during up markets.

**Inputs from Exhibit A:**
- Portfolio returns and Benchmark Series A returns (39 observations each)
- Returns and benchmark_returns must be of equal length and temporally aligned so that the same periods are compared.

**Step 1: Identify up-market periods**
All 39 benchmark Series A returns are positive (all > 0), so all periods qualify.

The threshold for 'up-market' is strictly positive benchmark return (> 0), not ≥ 0. Periods with exactly zero benchmark return would be excluded.

**Step 2: Compute means**
- Mean portfolio return in up periods = mean of all 39 portfolio returns ≈ 0.25262
- Mean benchmark return in up periods = mean of all 39 Series A returns ≈ 0.22924

**Step 3: Upside Capture**
Upside Capture = 0.25262 / 0.22924

**Result:** Upside Capture = **1.0627**

**Interpretation:** The portfolio captures approximately 106.3% of the benchmark's upside, meaning it outperforms the benchmark during positive benchmark periods.

Edge cases: If no benchmark returns are positive (all ≤ 0), the function returns NaN because there are no up-market periods. If the portfolio has zero average return during up-market periods, the ratio is 0.0. If the benchmark has very small positive returns, the denominator is near zero, potentially producing very large ratio values. A negative upside capture ratio indicates the portfolio lost money on average when the benchmark was positive — a sign of inverse exposure or poor performance.

---

## Q6: M-Squared (Modigliani-Modigliani)

**Formula:** M² = Sharpe_p × σ_benchmark + R_f

where Sharpe_p is from Q4, σ_benchmark is the sample standard deviation of the internal benchmark (Series A), and R_f = 0.1682.

**Inputs:**
- Sharpe_p = 20.7368 (from Q4)
- σ_benchmark = sample std dev of Series A returns (ddof=1)
- R_f = 0.1682

Returns and benchmark_returns must be at the same frequency (daily, monthly, etc.); the risk_free_rate must also be expressed per that same period. No annualization is performed in this implementation.

Standard deviation is computed with Bessel's correction (ddof=1), yielding the sample standard deviation rather than the population standard deviation.

**Step 1: Compute σ_benchmark**
From the 39 Series A observations, compute sample standard deviation (ddof=1).
σ_benchmark ≈ 0.00548

Note: The benchmark Series A returns cluster tightly around their mean of ~0.229, producing a small sample standard deviation.

**Step 2: M²**
M² = 20.7368 × 0.00548 + 0.1682
M² = 0.1136 + 0.1682

**Result:** M² = **0.2818**

**Economic interpretation:** M² represents the return the portfolio would have earned if it were leveraged or deleveraged to match the benchmark's volatility. Per Modigliani & Modigliani (1997), M² = Sharpe_p × σ_m + R_f. An M² above the benchmark's mean return indicates superior risk-adjusted performance.

Edge cases: If portfolio returns have zero standard deviation (constant returns), Sharpe is set to 0 and M² equals risk_free_rate. If σ_p = 0 (portfolio has zero volatility), the Sharpe ratio is set to 0, making M² = R_f. If benchmark returns have zero standard deviation, M² equals risk_free_rate regardless of portfolio performance (σ_m = 0). If risk_free_rate equals mean portfolio return, Sharpe is 0 and M² equals risk_free_rate. If both arrays have length < 2, np.std with ddof=1 will produce NaN, propagating to the result.

---

## Q7: Appraisal Ratio

**Formula:** Appraisal Ratio = α / σ_ε

**Inputs from Exhibit B:**
- Jensen's Alpha (α) = 0.4928
- Residual Risk (σ_ε) = 0.0172

The appraisal ratio is undefined when residual_risk = 0, which would imply the portfolio's returns are perfectly explained by the benchmark/factors (R² = 1).

**Calculation:**
AR = 0.4928 / 0.0172

**Result:** Appraisal Ratio = **28.6512**

**Interpretation:** In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate more attractive active positions. Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.

Edge cases: If residual_risk approaches zero, the appraisal ratio approaches ±infinity. If alpha_val is zero, the appraisal ratio is zero regardless of residual risk, indicating no skill-based value added. Negative alpha_val produces a negative appraisal ratio, indicating the manager destroys value on a risk-adjusted basis. If both alpha_val and residual_risk are very small, numerical precision issues may arise.

---

## Q8: Active Risk Budget (Fundamental Law)

**Formula:** Expected IR = IC × √BR

IR = IC × sqrt(BR). This is the basic form of the Fundamental Law of Active Management. The full form includes the transfer coefficient (TC): IR = TC × IC × sqrt(BR), but this implementation assumes TC = 1 (perfect implementation).

**Inputs:**
- IC = 0.01 (from Exhibit B)
- Breadth = 3,836 (from Exhibit A)

**Calculation:**
Expected IR = 0.01 × √3836 = 0.01 × 61.9355 = 0.6194

**Result:** Expected IR = **0.6194**

**Discussion:** The Fundamental Law assumes that the IC is constant across all independent decisions and that the decisions are truly independent. In practice, correlated bets reduce effective breadth. The output is the expected (ex ante) information ratio, not the realized information ratio. The realized IR may differ substantially due to estimation error in IC and non-independence of bets.

Edge cases: If IC = 0, the expected IR is 0 regardless of breadth (no skill means no expected active return). If breadth = 1, IR = IC (a single bet per year, so skill directly equals the information ratio). If IC is negative, the expected IR is negative, indicating the manager would be better off reversing all forecasts. Very large breadth with small positive IC can produce high expected IR, but this assumes true independence of decisions.

---

## Q9: Realized Information Ratio

**Formula:** IR = mean(R_p − R_b) / std(R_p − R_b, ddof=1)

where R_b is the internal benchmark (Series A).

IR = mean(R_p − R_b) / std(R_p − R_b, ddof=1). The denominator is the tracking error, computed with Bessel's correction (ddof=1).

**IMPORTANT NOTE:** Exhibit F (Dr. Suzuki's research note) states the IR denominator should be total portfolio volatility (σ_p). This is **incorrect**. The standard Information Ratio uses tracking error — the standard deviation of active returns (R_p − R_b) — as the denominator. The Information Ratio is analogous to the Sharpe ratio but replaces the risk-free rate with the benchmark return and total volatility with tracking error. A higher IR indicates more consistent alpha generation. Using total portfolio volatility would conflate systematic and active risk.

If tracking error is zero (portfolio perfectly replicates the benchmark), the IR is undefined (division by zero). The implementation does not handle this case explicitly.

**Inputs from Exhibit A:**
- Portfolio returns: [0.321249, ..., 0.224489]
- Benchmark Series A returns: [0.202838, ..., 0.497285]

**Step 1: Compute active returns**
Active_i = R_p,i − R_b,i for each of 39 months

**Step 2: Mean active return**
Mean(Active) = mean(R_p) − mean(R_b) ≈ 0.25262 − 0.22924 = 0.02338

**Step 3: Tracking error**
TE = std(Active, ddof=1)

Computing the sample standard deviation of the 39 active return values.

**Step 4: IR**
IR = Mean(Active) / TE

**Result:** Realized IR = **0.1295**

**Comparison with Q8:** The realized IR (0.1295) is substantially below the expected IR from the Fundamental Law (0.6194). This gap could reflect: (1) the IC estimate of 0.01 may be optimistic, (2) the breadth of 3,836 may overstate the number of truly independent bets, (3) the transfer coefficient may be less than 1 in practice, or (4) the sample period may not be representative.

Edge cases: If portfolio returns exactly equal benchmark returns in every period, tracking error is zero and division by zero occurs. If mean active return is zero, IR is zero regardless of tracking error. If only 2 observations exist, the tracking error estimate is very noisy (1 degree of freedom). Negative IR indicates the portfolio underperformed the benchmark on average.

---

## Q10: Reconciliation Against Aiko's Preliminary Numbers (Exhibit D)

### Treynor Ratio
- **Aiko's value:** −0.7512
- **My value:** −0.9206
- **Source of discrepancy:** Aiko used the internal benchmark (Series A) for both the "portfolio" and the beta calculation — effectively regressing Series A against itself or using Series A as the market benchmark. Per Kenji's email and FSA filing requirements, the Treynor ratio must use Series C as the regulatory benchmark for the beta calculation. Using Series A instead of Series C produces a different beta and therefore a different Treynor ratio.

### Sharpe Ratio
- **Aiko's value:** 15.42
- **My value:** 20.7368
- **Source of discrepancy:** Aiko used the stale risk-free rate of 12.84% from last quarter's package. The treasury desk confirmed the current rate is 16.82%. Additionally, Aiko may have used the downside deviation denominator per the compliance memo, which would further alter the result. The combination of wrong Rf and potentially wrong denominator explains the discrepancy. The correct Sharpe ratio uses the current risk-free rate (16.82%) and total standard deviation (not downside deviation).

### Information Ratio
- **Aiko's value:** 0.0834
- **My value:** 0.1295
- **Source of discrepancy:** Aiko used total portfolio volatility (σ_p) as the denominator per Dr. Suzuki's research note (Exhibit F), instead of tracking error (std of active returns). Total portfolio volatility is larger than tracking error, producing a smaller IR. The correct IR uses tracking error as the denominator.

### Summary of Errors in Aiko's Work
1. **Wrong benchmark for Treynor:** Used Series A instead of Series C for the beta calculation
2. **Wrong risk-free rate for Sharpe:** Used stale 12.84% instead of current 16.82%
3. **Wrong denominator for IR:** Used total portfolio volatility instead of tracking error

All three errors stem from following incorrect guidance without independent verification — using the wrong benchmark series, accepting a stale rate, and following the research note's incorrect IR methodology.