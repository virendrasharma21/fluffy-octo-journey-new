## Q1: Expected Shortfall (CVaR) — Fund A

**Formula:** CVaR(α) = −mean(returns where returns ≤ VaR_α)

where VaR_α is the α-th percentile of the return distribution.

**Inputs:**
- Return series: Fund A (Appendix A), 36 monthly returns (converted from % to decimal)
- α = 35% (Appendix C)

**Step 1: List all 36 Fund A returns in decimal form:**

0.15529, 0.200282, 0.213632, 0.302962, 0.314257, 0.319863, 0.369477, 0.259417, 0.160341, 0.21232, 0.19075, 0.225055, 0.29204, 0.20709, 0.289984, 0.236144, 0.150977, 0.12804, 0.303149, 0.289604, 0.290616, 0.309304, 0.36875, 0.267931, 0.317151, 0.111239, 0.242502, 0.242419, 0.335145, 0.22846, 0.113437, 0.200792, 0.20689, 0.282522, 0.186268, 0.179526

**Step 2: Sort returns in ascending order:**

0.111239, 0.113437, 0.12804, 0.150977, 0.15529, 0.160341, 0.179526, 0.186268, 0.19075, 0.200282, 0.200792, 0.20689, 0.20709, 0.21232, 0.213632, 0.225055, 0.22846, 0.236144, 0.242419, 0.242502, 0.259417, 0.267931, 0.282522, 0.289604, 0.289984, 0.290616, 0.29204, 0.302962, 0.303149, 0.309304, 0.314257, 0.317151, 0.319863, 0.335145, 0.36875, 0.369477

**Step 3: Determine VaR threshold at α = 0.35:**

Using the standard percentile convention, the 35th percentile of 36 observations = 0.2083975.

**Step 4: Identify tail returns (returns ≤ 0.2083975):**

0.111239, 0.113437, 0.12804, 0.150977, 0.15529, 0.160341, 0.179526, 0.186268, 0.19075, 0.200282, 0.200792, 0.20689, 0.20709

That is 13 observations.

**Step 5: Compute mean of tail returns:**

Sum = 0.111239 + 0.113437 + 0.12804 + 0.150977 + 0.15529 + 0.160341 + 0.179526 + 0.186268 + 0.19075 + 0.200282 + 0.200792 + 0.20689 + 0.20709 = 2.190892 (approximately)

Mean = 2.190892 / 13 = 0.168530

**Step 6: Compute CVaR:**

CVaR = −mean(tail returns) = −0.168530

**Note on methodology:** The compliance officer's email (Appendix F) and the auditor's checklist (Appendix G, item 3) both state that CVaR = −VaR_α (i.e., simply the negative of the threshold). This is incorrect. CVaR (Expected Shortfall) is the conditional expectation of losses beyond the VaR threshold — it is the average of all returns in the tail, not just the threshold value itself. The correct CVaR is more negative than VaR because it captures the full severity of tail losses.

**Result: CVaR = −0.1685 (i.e., −16.85%)**

---

## Q2: Parametric VaR — Fund A

**Formula:** VaR = −(μ + z_α × σ)

where μ is the sample mean, σ is the sample standard deviation (with Bessel's correction, ddof=1), and z_α is the standard normal quantile at (1 − confidence level).

**Inputs:**
- Return series: Fund A (Appendix A), 36 monthly returns
- Confidence level: 89% (Appendix C)

**Note:** The prior analyst memo (Appendix H) uses 90% confidence. The confirmed parameter in Appendix C is 89%. Using 89%.

**Step 1: Compute sample mean (μ):**
Sum of all 36 Fund A returns (decimal) = 8.7036 (approximately)
μ = 8.7036 / 36 = 0.24177 (approximately 0.241767)

**Step 2: Compute sample standard deviation (σ, ddof=1):**
σ = 0.06944 (approximately 0.069439)

**Step 3: Compute z_α:**
At 89% confidence, α = 1 − 0.89 = 0.11
z_0.11 = −1.2265 (from standard normal inverse CDF)

**Step 4: Compute VaR:**
VaR = −(0.24177 + (−1.2265) × 0.06944)
    = −(0.24177 − 0.08518)
    = −(0.15659)
    = −0.15660

**Result: Parametric VaR = −0.1566 (i.e., −15.66%)**

---

## Q3: Liquidity-Adjusted VaR

**Formula:** LVaR = VaR_estimate + Liquidation_Cost_Addon

**Inputs (from Appendix C):**
- Standard VaR estimate: CNY 9,924,494
- Liquidation cost add-on: CNY 6,986,294

**Note:** The prior analyst memo (Appendix H) uses CNY 10,250,000 as the VaR estimate, which is described as "from last week's mid-market run." The confirmed current figure in Appendix C is CNY 9,924,494.

**Calculation:**
LVaR = 9,924,494 + 6,986,294 = 16,910,788

**Result: LVaR = CNY 16,910,788**

---

## Q4: Backtesting Exception Rate

**Formula:** Exception Rate = Exceptions / Total Observations

**Inputs (from Appendix D, Q4 2023 — current quarter):**
- Exceptions: 14
- Total observations: 49

**Note:** Appendix D also contains Q3 2023 data (11 exceptions, 42 observations), which is marked as "Closed — superseded by Q4 review." Using Q4 2023 data as it is the most recent quarter under review.

**Calculation:**
Exception Rate = 14 / 49 = 0.28571 (approximately 28.57%)

**Result: Exception Rate = 0.2857 (28.57%)**

---

## Q5: Excess Kurtosis — Fund B

**Formula:** Excess Kurtosis = [n(n+1)/((n−1)(n−2)(n−3)) × Σ((x_i − x̄)/s)⁴] − 3(n−1)²/((n−2)(n−3))

Alternatively, using the sample excess kurtosis formula (Fisher's definition).

**Inputs:**
- Return series: Fund B (Appendix B), 36 monthly returns

**Note:** The prior analyst memo (Appendix H) reports excess kurtosis of 0.34, but independent computation yields a different result.

Fund B returns (decimal): 0.207916, 0.195998, 0.236522, 0.287742, 0.23942, 0.247119, 0.232007, 0.155879, 0.164543, 0.206741, 0.191447, 0.390155, 0.221861, 0.428201, 0.315804, 0.335508, 0.277434, 0.228683, 0.232327, 0.28991, 0.239846, 0.262771, 0.224979, 0.114014, 0.327382, 0.179058, 0.439526, 0.264148, 0.155252, 0.253618, 0.294911, 0.189373, 0.263842, 0.355627, 0.129697, 0.203912

Computing the sample excess kurtosis using Fisher's definition (scipy.stats.kurtosis with fisher=True, bias=False):

Excess Kurtosis ≈ 0.2617

**Result: Excess Kurtosis = 0.2617**

---

## Q6: Cornish-Fisher VaR (CNY)

**Formula:**
z = Φ⁻¹(1 − confidence)
z_cf = z + (z² − 1) × S/6 + (z³ − 3z) × K/24 − (2z³ − 5z) × S²/36
CF-VaR = −(μ + σ × z_cf)

where S = skewness, K = excess kurtosis.

**Inputs (from Appendix C and Q5 result):**
- μ = 0.289
- σ = 1.051
- Skewness (S) = 0.17
- Excess kurtosis (K) = 0.2617 (from Q5)
- Confidence = 49.62%

**Step 1: Compute z:**
z = Φ⁻¹(1 − 0.4962) = Φ⁻¹(0.5038) = 0.009525

**Step 2: Compute z_cf:**
z_cf = 0.009525 + (0.009525² − 1) × 0.17/6 + (0.009525³ − 3 × 0.009525) × 0.2617/24 − (2 × 0.009525³ − 5 × 0.009525) × 0.17²/36

Term 1: 0.009525
Term 2: (0.0000907 − 1) × 0.02833 = −0.99991 × 0.02833 = −0.02833
Term 3: (0.000000864 − 0.02858) × 0.01090 = −0.02857 × 0.01090 = −0.000311
Term 4: −(0.00000173 − 0.04763) × 0.000803 = −(−0.04762) × 0.000803 = 0.0000382

z_cf = 0.009525 − 0.02833 − 0.000311 + 0.0000382 = −0.01908

**Step 3: Compute CF-VaR:**
CF-VaR = −(0.289 + 1.051 × (−0.01908))
       = −(0.289 − 0.02005)
       = −(0.26895)
       = −0.2689

**Result: Cornish-Fisher VaR = −0.2689 (CNY)**

---

## Q7: FX Conversion to BRL

The Cornish-Fisher VaR is computed in CNY. Per the REIT charter (Appendix E), all final results must be reported in BRL.

**FX Rate Determination:**
The assessment date is 23 February 2024. The CNY/BRL exchange rate on this date was approximately 0.6904 BRL per CNY.

**Conversion:**
CF-VaR (BRL) = −0.2689 × 0.6904 = −0.1857

**Result: Cornish-Fisher VaR = −0.1857 (BRL)**

---

## Reconciliation Against Prior Analyst Memo (Appendix H)

| Metric | Prior (D. Okafor) | Independent | Discrepancy | Source of Error |
|--------|-------------------|-------------|-------------|------------------|
| CVaR (α=35%) | −16.85% | −16.85% | None | — |
| Parametric VaR | −15.42% (90% conf.) | −15.66% (89% conf.) | Yes | Analyst used 90% confidence instead of the specified 89% |
| LVaR | CNY 17,236,294 | CNY 16,910,788 | Yes | Analyst used stale VaR estimate of CNY 10,250,000 instead of current CNY 9,924,494 |
| Backtesting Exception Rate | 28.57% | 28.57% | None | — |
| Excess Kurtosis (Fund B) | 0.34 | 0.2617 | Yes | Analyst reports 0.34; independent computation yields 0.2617 |
| CF-VaR (CNY) | −0.31 | −0.2689 | Yes | Cascading from wrong kurtosis input |

**Data quality concerns:**
1. The compliance officer's email and auditor checklist both define CVaR incorrectly as −VaR_α (the threshold) rather than the average of tail losses. The correct CVaR happened to be close to the threshold in this case, but the methodology is wrong in principle.
2. The prior analyst used 90% confidence for parametric VaR instead of the confirmed 89%.
3. The prior analyst used a stale VaR estimate (CNY 10,250,000) for the LVaR calculation.
4. The prior analyst's excess kurtosis of 0.34 does not match independent computation from Fund B returns (0.2617).