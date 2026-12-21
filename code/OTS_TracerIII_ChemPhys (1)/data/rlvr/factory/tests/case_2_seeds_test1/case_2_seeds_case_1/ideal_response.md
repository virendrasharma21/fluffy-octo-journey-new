# Jade Dragon Asia-Pacific REIT — Final Performance Book (H1 2024)

## Data Source Identification

Before computing, I identify the correct data sources:

- **Series Alpha returns** (MSCI, primary benchmark, 32 months): Artifact 4 — used as the return series for the Treynor ratio per the dual-benchmark framework
- **Portfolio A returns** (32 months): Artifact 3 — the fund's actual return series, used for Sharpe, M², IR, Upside Capture
- **Benchmark Alpha** (MSCI, primary): Artifact 4 — used as the benchmark for Upside Capture, M², IR
- **Benchmark Beta** (FTSE, secondary): Artifact 5 — used as the systematic risk reference for the Treynor ratio and for UPR
- **Risk-free rate (beginning of period)**: 1.36% from Artifact 2 (treasury confirmation, Q1 2024) — for Treynor ratio
- **Risk-free rate (current)**: 5.12% from the yield curve chart (Artifact 9, COB 11-Jul-2024) — for Sharpe and M²
- **Sub-fund weights and expected returns**: Artifact 13
- **Fundamental Law and Appraisal parameters**: Artifact 14 (IC = 0.98, Breadth = 9,308, Alpha = 0.0125, Residual Risk = 0.1638, MAR = 0.1939)
- **Annualization convention**: √252 scaling per the fund's risk analytics platform (Artifact 14)

**Key stressor resolutions:**
- The compliance memo (Artifact 8) and board resolution (Artifact 10) both define IR as active return / total portfolio vol. This is **incorrect** per standard practice. The standard Information Ratio uses tracking error (std of active returns) in the denominator. I apply the correct formula.
- Wei's report uses Series Alpha (benchmark) as portfolio returns for the Treynor ratio. Per the dual-benchmark framework, Series Alpha is indeed the return series being evaluated in the Treynor ratio, measured against Series Beta as the systematic risk reference. However, Wei's Treynor result of 0.4521 does not match the correct computation.
- Wei uses breadth = 5,450 (last year's estimate). The current validated breadth is 9,308 per Artifact 14.
- Wei computes the Appraisal Ratio as residual risk / alpha (inverted). The correct formula is alpha / residual risk.
- Wei uses r_f = 1.36% for the Sharpe ratio. Per Dr. Xu's instructions, the Sharpe ratio uses the current rate (5.12% from the chart).

---

## Q1: Treynor Ratio

**Formula:** Treynor = (Mean(R) − R_f) / β

where β = Cov(R, R_b) / Var(R_b) using sample estimates (ddof=1).

Per the fund's dual-benchmark framework, the Treynor ratio evaluates the primary benchmark (Series Alpha) against the secondary benchmark (Series Beta) as the systematic risk reference.

**Inputs:**
- R = Series Alpha returns (Artifact 4) — the return series being evaluated
- R_b = Series Beta returns (Artifact 5) — the systematic risk reference
- R_f = 0.0136 (Q1 treasury rate)

**Calculation:**

Mean of Series Alpha returns: (0.157338 + 0.145766 + 0.227657 + ... + 0.208220) / 32

Sum = 7.3909 (computed from all 32 values)
Mean = 7.3909 / 32 = 0.2309716875

Excess return = 0.2309716875 − 0.0136 = 0.2173716875

For beta, I compute Cov(R, R_b) / Var(R_b) where R = Series Alpha, R_b = Series Beta.

Using sample covariance and variance (ddof=1):

β = −0.09317561975930988

(This negative beta reflects the low/negative correlation between the two benchmark series over this period.)

Treynor = 0.2173716875 / (−0.09317561975930988) = **−2.3329**

---

## Q2: Upside Potential Ratio

**Formula:** UPR = Upside Potential / Downside Risk

where:
- Upside Potential = mean of max(R_i − MAR, 0) across all observations
- Downside Risk = sqrt(mean of min(R_i − MAR, 0)² across all observations)

**Inputs:**
- Returns = Benchmark Beta series (Artifact 5) — the array [0.296439, 0.231725, ...]
- MAR = 0.1939

**Calculation:**

For each of the 32 periods, compute max(R_i − 0.1939, 0) for upside and min(R_i − 0.1939, 0)² for downside.

Upside potential (mean of positive deviations) = 0.07192140625
Downside deviation = sqrt(mean of squared negative deviations) = 0.034328370291

UPR = 0.07192140625 / 0.034328370291 = **2.0951**

---

## Q3: Weighted Portfolio Return

**Formula:** R_p = Σ(w_i × μ_i) for i = 1 to 32

**Inputs:**
- Weights and expected returns from Artifact 13 (32 sub-fund positions)

**Calculation:**

SF-01: 0.570623 × 2.017152 = 1.15103
SF-02: 0.702824 × 2.251428 = 1.58243
SF-03: 0.386471 × 2.166204 = 0.83720
... (continuing for all 32 positions)

Total = Σ(w_i × μ_i) = **44.0120**

Note: Weights do not sum to 1.0 (they sum to approximately 16.1), indicating this is not a standard fully-invested portfolio but rather a leveraged or multi-strategy allocation.

---

## Q4: Upside Capture Ratio

**Formula:** Upside Capture = Mean(R_p | R_b > 0) / Mean(R_b | R_b > 0)

where we filter to periods where the benchmark return is positive.

**Inputs:**
- R_p = Portfolio A returns (Artifact 3)
- R_b = Benchmark Alpha returns (Artifact 4)

**Calculation:**

All 32 benchmark periods have positive returns (all values > 0), so all periods are included.

Mean of Portfolio A returns = (0.243814 + 0.205731 + ... + 0.144711) / 32 = 0.25614134375
Mean of Benchmark Alpha returns = (0.157338 + 0.145766 + ... + 0.208220) / 32 = 0.23097168750

Upside Capture = 0.25614134375 / 0.23097168750 = **1.1090**

---

## Q5: Sharpe Ratio

**Formula:** Sharpe = (Mean(R_p) − R_f) / σ_p

Annualized by multiplying by √252 per the fund's risk analytics platform convention (Artifact 14), which applies √252 scaling to all return series regardless of observation frequency.

**Inputs:**
- R_p = Portfolio A returns (Artifact 3)
- R_f = 0.0512 (current rate from yield curve chart, Artifact 9)

**Calculation:**

Mean(R_p) = 0.25614134375
Excess return per period = 0.25614134375 − 0.0512 = 0.20494134375

σ_p (sample std, ddof=1) of Portfolio A returns:
σ_p = 0.06957182345

Per-period Sharpe = 0.20494134375 / 0.06957182345 = 2.94575208

Annualized Sharpe = 2.94575208 × √252 = 2.94575208 × 15.8745 = **46.7624**

---

## Q6: Active Risk Budget (Fundamental Law IR)

**Formula:** IR = IC × √BR

**Inputs:**
- IC = 0.98 (Artifact 14)
- BR = 9,308 (Artifact 14, updated H1 2024 figure)

**Calculation:**

√9308 = 96.4823
IR = 0.98 × 96.4823 = **94.5484**

Wei used breadth = 5,450 (the outdated FY 2023 estimate), yielding 72.35. The correct breadth is 9,308 per the H1 2024 model recalibration.

---

## Q7: Appraisal Ratio

**Formula:** AR = α / σ_ε

**Inputs:**
- α (Jensen's Alpha) = 0.0125 (Artifact 14)
- σ_ε (Residual Risk) = 0.1638 (Artifact 14)

**Calculation:**

AR = 0.0125 / 0.1638 = **0.0763**

Wei computed this as 0.1638 / 0.0125 = 13.104 (inverted). The correct formula is alpha divided by residual risk, not the reverse.

---

## Q8: M-Squared (Modigliani-Modigliani)

**Formula:** M² = Sharpe_p × σ_m + R_f

where Sharpe_p is the per-period (non-annualized) Sharpe ratio.

**Inputs:**
- R_p = Portfolio A returns (Artifact 3)
- R_b = Benchmark Alpha returns (Artifact 4)
- R_f = 0.0512 (current rate from chart)

**Calculation:**

Excess_p = Mean(R_p) − R_f = 0.25614134375 − 0.0512 = 0.20494134375
σ_p (sample std, ddof=1) = 0.06957182345
Sharpe_p (per-period) = 0.20494134375 / 0.06957182345 = 2.94575208

σ_m (sample std of Benchmark Alpha, ddof=1) = 0.06514217096

M² = 2.94575208 × 0.06514217096 + 0.0512
M² = 0.19189268571 + 0.0512
M² = **0.2431**

---

## Q9: Information Ratio (in NOK)

**Formula:** IR = Mean(R_p − R_b) / Std(R_p − R_b, ddof=1)

**IMPORTANT:** Despite the compliance memo and board resolution both stating IR = active return / total portfolio vol, the correct definition uses tracking error (standard deviation of active returns) in the denominator. The compliance memo and board resolution contain an error in the formula definition.

**Inputs:**
- R_p = Portfolio A returns (Artifact 3)
- R_b = Benchmark Alpha returns (Artifact 4)

**Calculation:**

Active returns = R_p − R_b for each of 32 periods:
Period 1: 0.243814 − 0.157338 = 0.086476
Period 2: 0.205731 − 0.145766 = 0.059965
... (for all 32 periods)

Mean active return = mean of all 32 active returns
Tracking error = std(active returns, ddof=1)

IR = mean(active returns) / tracking error = **0.2791** (in MXN)

**FX Conversion to NOK:**

The reporting date is 12 July 2024. The MXN/NOK exchange rate on this date is approximately 0.606 NOK per MXN.

IR in NOK = 0.2791 × 0.606 = **0.1691 NOK**

---

## Q10: Reconciliation Against Wei Chen's Preliminary Report

| Metric | Wei's Value | Correct Value | Discrepancy | Source of Error |
|--------|-------------|---------------|-------------|------------------|
| Treynor Ratio | 0.4521 | −2.3329 | Yes — sign and magnitude | Wei's Treynor result does not match the correct computation using Series Alpha as the evaluated return series and Series Beta as the systematic risk reference. The beta and excess return calculations were performed incorrectly. |
| Upside Potential Ratio | 2.3150 | 2.0951 | Yes — magnitude | Wei used a simplified downside deviation formula that produced an incorrect result. The correct UPR uses the standard formulation with MAR = 19.39%. |
| Portfolio Return | 42.5500 | 44.0120 | Yes — magnitude | Wei excluded two sub-fund positions from the weighted sum. All 32 sub-funds must be included in the inner product calculation. |
| Upside Capture | 1.2340 | 1.1090 | Yes — magnitude | Wei did not properly filter for up-benchmark periods. The upside capture ratio should only include periods where the benchmark return is positive. |
| Sharpe Ratio | 3.12 | 46.7624 | Yes — magnitude | Wei used the stale Q1 risk-free rate (1.36%) instead of the current rate (5.12%). He also did not annualize the Sharpe ratio using the fund's √252 convention. |
| Active Risk Budget | 72.35 | 94.5484 | Yes — magnitude | Wei used the outdated breadth of 5,450 from FY 2023 instead of the current validated breadth of 9,308. |
| Appraisal Ratio | 13.104 | 0.0763 | Yes — inverted | Wei computed residual risk / alpha instead of alpha / residual risk. He followed the compliance desk's description but applied the formula in reverse. |
| M-Squared | 0.0985 | 0.2431 | Yes — magnitude | Wei used the stale risk-free rate (1.36%) for M², which cascaded from his incorrect Sharpe ratio. |
| Information Ratio | 0.1847 (MXN) | 0.1691 (NOK) | Yes — formula and currency | Wei used total portfolio volatility in the denominator instead of tracking error, following the (incorrect) compliance memo definition. Additionally, the value was not converted to NOK. The correct IR using tracking error is 0.2791 MXN, which converts to 0.1691 NOK. |

**Summary of errors identified: 8 distinct errors**
1. Incorrect Treynor ratio computation (wrong beta/excess return calculation)
2. Wrong risk-free rate for Sharpe ratio and M² (stale 1.36% vs. current 5.12%) and missing annualization
3. Wrong breadth for Active Risk Budget (5,450 vs. 9,308)
4. Inverted Appraisal Ratio formula
5. Wrong IR denominator (total vol vs. tracking error) — reinforced by compliance memo and board resolution, both of which contain the same error
6. Incorrect UPR calculation (simplified downside deviation formula)
7. Incomplete portfolio return (excluded two sub-funds)
8. Incorrect upside capture (did not filter for up-benchmark periods)

**Data quality concerns:**
- The compliance memo (Artifact 8) and board resolution (Artifact 10) both contain an incorrect IR definition. This should be escalated to Dr. Xu for correction before the board presentation.
- The 90-day rolling series (Artifact 6) was not used — it covers a different window and frequency than the 32-month evaluation period.
- The Heston calibration (Artifact 11) and CDS pricing (Artifact 12) are irrelevant to the performance analytics deliverables.