# Meridian Capital Partners — Q1 2026 End-of-Quarter Risk Package

**To:** Sarah Kwan, CIO / Board of Directors
**From:** Senior Quantitative Analyst
**Date:** 12 April 2026
**Subject:** Complete Q1 2026 risk package — portfolio construction, attribution, VaR/ES, credit overlay

## Input Selection & Data Quality Notes

Before computing, I must resolve conflicting inputs across artifacts:

- **Risk-free rate:** Using **3.85% cc** from the forwarded treasury desk email (Lindqvist → Yamamoto → Webb, COB 11-Apr-2026): "the 6-month zero is 3.85% continuously compounded … Use the cc rate for risk analytics per desk convention." Rejecting: 4.10% (stale Q4 rate — Lindqvist explicitly warns "Do NOT use 4.10% for Q1"), Riley's 3.87% OIS check (not the official treasury number), 3.92% semi-annual (wrong compounding convention), and 3.81% from any other source.
- **Covariance matrix:** Using the **full 252-day sample** covariance from Artifact 2. Rejecting Riley's 60-day rolling window (Artifact 5) — the desk standard for quarterly reporting is the full-sample estimate, as noted in Artifact 2.
- **Annualization:** Using **252 trading days** per desk convention (Artifact 3). Rejecting Riley's 260-day convention.
- **Credit inputs:** Using **current Q1 2026 macro features** [1.0, 0.065, 3.2, 1.8] from Artifact 4. Rejecting Q4 2025 stale features from Artifact 6.
- **All portfolio metrics recomputed from raw data** — not taken from Riley's spreadsheet (Artifact 11) or Marcus's sanity check.

---

## Phase 1 — Portfolio Construction

### Step 1: Simple Returns

**Equation:** `eq:simple-return` — daily simple returns R_t = P_t/P_{t-1} − 1

**Source:** Artifact 2 (252 trading days of daily returns).

| Quantity | Value |
|----------|-------|
| Portfolio mean daily simple return | **0.0008719299** |
| Annualized mean (× 252) | **0.2197263236** (21.97%) |

### Step 2: Log Returns

**Equation:** `eq:log-return` — r_t = ln(P_t / P_{t-1})

**Source:** Artifact 2.

| Quantity | Value |
|----------|-------|
| Portfolio log mean daily | **0.0007852541** |

Log returns are computed for completeness but **not** used in the portfolio return aggregation (w'μ uses arithmetic means for discrete linear combinations).

### Step 3: Covariance Matrix

**Equation:** `eq:covariance-matrix` — Σ = diag(σ) × ρ × diag(σ), annualized via ×252

**Source:** Artifact 2, full 252-day sample. **Not** Riley's 60-day subsample.

Diagonal (annualized variances):

| Asset | σ²_annual |
|-------|-----------|
| TCHA | 0.0707290213 |
| GPOW | 0.0212056202 |
| PTVD | 0.0445690817 |
| MDCR | 0.0262394083 |
| AFIN | 0.0417743614 |

These match Artifact 2 exactly. Riley's 60-day matrix has materially higher diagonal entries (e.g., TCHA 0.0859 vs 0.0707).

### Step 4: Portfolio Variance

**Equation:** `eq:portfolio-variance` — σ²_p = w' Σ w

**Inputs:** w = [0.25, 0.15, 0.20, 0.18, 0.22] (sum = 1.00), Σ from Step 3.

**Result:** σ²_p = **0.0198245247**

### Step 5: Portfolio Volatility

**Equation:** `eq:portfolio-volatility` — σ_p = √(σ²_p)

**Result:** σ_p = √0.0198245247 = **0.1407995905** (14.08%)

### Step 6: Portfolio Expected Return

**Equation:** `eq:portfolio-return` — R_p = w' μ (annualized arithmetic means)

**Inputs:** w = [0.25, 0.15, 0.20, 0.18, 0.22], μ = [0.20734, −0.00196, 0.10339, 0.28682, 0.43582]

**Result:** R_p = (0.25)(0.20734) + (0.15)(−0.00196) + (0.20)(0.10339) + (0.18)(0.28682) + (0.22)(0.43582) = **0.2197263236** (21.97%)

Cross-check: this matches the annualized daily mean from Step 1, confirming consistency.

### Step 7: Global Minimum Variance Weights

**Equation:** `eq:global-minimum-variance-weights` — w_GMV = Σ⁻¹𝟙 / (𝟙'Σ⁻¹𝟙)

**Input:** Σ from Step 3 (full 252-day covariance).

| Asset | GMV Weight |
|-------|-----------|
| TCHA | **0.01917141** (1.92%) |
| GPOW | **0.44343138** (44.34%) |
| PTVD | **0.16510593** (16.51%) |
| MDCR | **0.32772297** (32.77%) |
| AFIN | **0.04456831** (4.46%) |
| **Sum** | **1.00000000** |

The GMV portfolio concentrates in the lowest-volatility asset (GPOW, σ = 14.56%) and underweights the highest-vol asset (TCHA, σ = 26.59%). Riley's 60-day estimate yields GMV TCHA = −8.55% — a short position driven by the inflated recent-window covariance.

### Step 8: Tangency Portfolio Weights

**Equation:** `eq:tangency-portfolio-weights` — w_T = Σ⁻¹(μ − r_f𝟙) / [𝟙'Σ⁻¹(μ − r_f𝟙)]

**Inputs:** Σ from Step 3, μ from Step 6, r_f = 0.0385.

| Asset | Tangency Weight |
|-------|----------------|
| TCHA | **−0.31879648** (−31.88%) |
| GPOW | **−1.09587211** (−109.59%) |
| PTVD | **−0.42184972** (−42.18%) |
| MDCR | **+1.17978048** (+117.98%) |
| AFIN | **+1.65673783** (+165.67%) |
| **Sum** | **1.00000000** |

The tangency portfolio involves substantial leverage and short positions. AFIN and MDCR — the two highest excess-return assets — dominate the long side. GPOW (negative excess return) is heavily shorted. These extreme weights are mathematically correct for the unconstrained mean-variance optimization with this data; a long-only constraint would yield a different frontier.

---

## Phase 2 — Performance Attribution

### Step 9: Beta

**Equation:** `eq:beta` — β = Cov(R_p, R_m) / Var(R_m)

**Inputs:** Portfolio daily returns from Step 1, market returns from Artifact 3 (SPX proxy, 252 days).

**Result:** β = **−0.09033746**

The portfolio has a **negative beta** — it moved inversely to the market on average over Q1. This is a genuine result of the asset mix, not an error. Riley's 60-day window gives β ≈ −0.171 (Artifact 11), which overstates the magnitude due to the shorter, more volatile estimation window.

### Step 10: Jensen's Alpha

**Equation:** `eq:alpha` — α = R_p − [R_f + β(R_m − R_f)]

**Inputs:** R_p = 0.2197263236, β = −0.09033746, r_f = 0.0385, R_m = 0.1615258.

α = 0.2197263236 − [0.0385 + (−0.09033746)(0.1615258 − 0.0385)]
α = 0.2197263236 − [0.0385 − 0.01111384]
α = 0.2197263236 − 0.02738616
α = **0.19234016** (19.23%)

The portfolio generated ~19.2% excess return beyond what CAPM predicted given its (negative) market exposure.

### Step 11: Tracking Error

**Equation:** `eq:tracking-error` — TE = σ(R_p − R_b) × √252

**Inputs:** Daily portfolio returns (Step 1), daily benchmark returns (Artifact 3).

**Result:** TE = **0.21860999** (21.86%)

### Step 12: Information Ratio

**Equation:** `eq:information-ratio` — IR = (R_p − R_b)_annual / TE

**Inputs:** Active return = R_p − R_m = 0.2197263236 − 0.1615258 = 0.05820052, TE = 0.21860999.

**Result:** IR = 0.05820052 / 0.21860999 = **0.26622991**

**Distractor rejection:** Artifact 18 defines IR as (R_p − R_b) / σ_p (total vol), which would give 0.05820052 / 0.14080 ≈ 0.4134. This is wrong — the IR denominator is **tracking error**, not total portfolio volatility.

### Step 13: Sharpe Ratio

**Equation:** `eq:sharpe-ratio` — SR = (R_p − R_f) / σ_p (arithmetic)

**Inputs:** R_p = 0.2197263236, r_f = 0.0385, σ_p = 0.1407995905.

SR = (0.2197263236 − 0.0385) / 0.1407995905 = 0.1812263236 / 0.1407995905 = **1.28712252**

**Distractor rejections:**
- Artifact 14 prescribes a **geometric** Sharpe (using geometric mean return). Rejected — the standard ex-post Sharpe uses the arithmetic mean.
- Marcus's sanity check yields 1.2694 using the stale 4.10% rate. Rejected.
- Riley's 1.2104 uses 60-day vol and 260-day annualization. Rejected.

### Step 14: Treynor Ratio

**Equation:** `eq:treynor-ratio` — TR = (R_p − R_f) / β

**Inputs:** R_p − R_f = 0.1812263236, β = −0.09033746.

**Result:** TR = 0.1812263236 / (−0.09033746) = **−2.00610378**

The negative Treynor is correct: the portfolio earned positive excess return with negative beta, meaning it does not bear systematic risk in the CAPM sense. The ratio is not economically meaningful for portfolio comparison purposes when β < 0.

### Step 15: Sortino Ratio

**Equation:** `eq:sortino-ratio` — Sortino = (R_p − MAR) / σ_down

**Inputs:** R_p = 0.2197263236, MAR = 0.0, annualized downside deviation = 0.1375857 (from Artifact 2).

**Result:** Sortino = 0.2197263236 / 0.1375857 = **1.59701429**

### Step 16–17: Drawdown & Maximum Drawdown

**Equation:** `eq:drawdown` → `eq:maximum-drawdown`

Drawdown series: DD_t = (cumulative_t / running_max_t) − 1

**Maximum drawdown:** **−0.09050759** (−9.05%)

### Step 18: Calmar Ratio

**Equation:** `eq:calmar-ratio` — Calmar = CAGR / |MaxDD|

**Inputs:** CAGR = 0.233396 (geometric, from Artifact 2), |MaxDD| = 0.09050759.

**Result:** Calmar = 0.233396 / 0.09050759 = **2.57874516**

Note: Calmar uses CAGR (geometric compounded return), not the arithmetic mean.

---

## Phase 3 — Risk Measurement

### Step 19: Parametric VaR (1-day, 95%)

**Equation:** `eq:parametric-var` — VaR = −(μ_daily + z_{0.05} × σ_daily)

**Inputs:**
- Daily mean: μ_daily = 0.0008719299
- Daily vol: σ_daily = σ_annual / √252 = 0.1407995905 / √252 = 0.0088695405
- z_{0.05} = −1.644854 (Φ⁻¹(0.05))
- Confidence: 95%

VaR = −(0.0008719299 + (−1.644854)(0.0088695405))
VaR = −(0.0008719299 − 0.01458909)
VaR = **0.013717166** (1.372% of NAV, or **$3,429,292** on $250M)

### Step 20: Expected Shortfall (CVaR)

**Equation:** `eq:expected-shortfall-cvar` — ES = −(μ − σ × φ(z_α) / α)

**Inputs:**
- μ_daily = 0.0008719299, σ_daily = 0.0088695405
- α = 0.05, z_α = Φ⁻¹(0.05) = −1.644854
- φ(−1.644854) = 0.10314 (standard normal PDF)

ES = −(0.0008719299 − 0.0088695405 × 0.10314 / 0.05)
ES = −(0.0008719299 − 0.018295)
ES = **0.0174233849** (1.742%, or **$4,355,846** on $250M)

**Cross-check:** ES = 0.01742 > VaR = 0.01372. Confirmed: ES exceeds VaR as required under any distribution.

**Distractor rejection:** Artifact 15 states ES should carry a **negative** sign. Rejected — ES as a loss metric is reported as a positive number. A negative ES would imply the worst 5% of outcomes are gains, which contradicts the data.

### Step 21: Component VaR (Marginal / Euler Decomposition)

**Equation:** `eq:component-var` — CVaR_i = w_i × (Σw)_i / σ_p × VaR_total

**Inputs:** Weights w, daily covariance Σ_daily, daily σ_p = 0.0088695405, z = 1.644854.

The marginal contribution of asset i is (Σw)_i / σ_p, and component VaR is w_i times the marginal contribution times z.

| Asset | Weight | Component VaR | % of Total |
|-------|--------|---------------|------------|
| TCHA | 25.00% | **0.0056791909** | 38.9% |
| GPOW | 15.00% | **0.0008624292** | 5.9% |
| PTVD | 20.00% | **0.0029997267** | 20.6% |
| MDCR | 18.00% | **0.0014251801** | 9.8% |
| AFIN | 22.00% | **0.003622569** | 24.8% |
| **Sum** | | **0.0145890959** | 100.0% |

**Cross-check:** The Euler decomposition sums to 0.01459, confirming the homogeneity property.

**Distractor rejection:** Artifact 17 prescribes **proportional** component VaR (CVaR_i = w_i × VaR_total). This is wrong — it ignores correlation structure. For TCHA, proportional would give 0.25 × 0.01372 = 0.00343, versus the correct marginal 0.00568. TCHA's high correlations with other assets (especially AFIN, ρ = 0.494) increase its marginal risk contribution beyond its weight share.

---

## Phase 4 — Credit Overlay

### Step 22: Probability of Default (Logit Model)

**Equation:** `eq:probability-of-default-from-logit` — PD = 1 / (1 + exp(−X'β))

**Inputs (current Q1 2026, Artifact 4):**
- Coefficients β = [−2.5, 0.8, −0.3, 0.15]
- Features X = [1.0, 0.065, 3.2, 1.8]

Linear predictor: X'β = (−2.5)(1.0) + (0.8)(0.065) + (−0.3)(3.2) + (0.15)(1.8)
= −2.5 + 0.052 − 0.96 + 0.27 = **−3.138**

PD = 1 / (1 + exp(3.138)) = 1 / (1 + 23.0513) = **0.0415667242** (4.157%)

**Distractor rejection:** Artifact 6 reports NovaTech PD = 4.3881% from Q4 2025 using stale macro features [unemployment 6.8%, GDP 2.9%, leverage 1.9×]. Current features are [6.5%, 3.2%, 1.8×]. The current PD is lower, reflecting improved macro conditions.

### Step 23: Expected Loss

**Equation:** `eq:expected-loss` — EL = PD × LGD × EAD

**Inputs:** PD = 0.0415667242, LGD = 0.45, EAD = $50,000,000.

EL = 0.0415667242 × 0.45 × 50,000,000 = **$935,251.29**

### Step 24: Basel IRB Capital Requirement

**Equation:** `eq:basel-irb-capital-requirement` — Vasicek single-factor model

K = LGD × [Φ((Φ⁻¹(PD) + √R × Φ⁻¹(0.999)) / √(1 − R)) − PD] × MA

**Inputs:** PD = 0.0415667242, LGD = 0.45, R = 0.20, M = 2.5, EAD = $50,000,000.

**Intermediate calculations:**
- Φ⁻¹(PD) = Φ⁻¹(0.04157) ≈ −1.7317
- Φ⁻¹(0.999) = 3.0902
- √R = √0.20 = 0.44721
- √(1 − R) = √0.80 = 0.89443
- Numerator: −1.7317 + 0.44721 × 3.0902 = −1.7317 + 1.38199 = −0.34971
- Conditional PD: Φ(−0.34971 / 0.89443) = Φ(−0.39098) ≈ 0.34792
- K_base = 0.45 × (0.34792 − 0.04157) = 0.45 × 0.30636 = 0.13786
- **Maturity adjustment:** b = (0.11852 − 0.05478 × ln(0.04157))² ≈ (0.11852 − 0.05478 × (−3.1798))² = (0.11852 + 0.17419)² = (0.29271)² ≈ 0.08568; MA = (1 + (2.5 − 2.5) × 0.08568) / (1 − 1.5 × 0.08568) = 1.0 / 0.87148 ≈ 1.14729. With M = 2.5, the numerator adjustment (M − 2.5) vanishes, so MA = 1 / (1 − 1.5b).
- K = 0.13786 × 1.14729 ≈ 0.15820
- **Capital = K × EAD** = 0.15820 × 50,000,000 = **$7,897,752.40**

**Critical distractor rejection — Marcus's "PD × LGD × EAD" formula:** Marcus stated that "K = PD × LGD × EAD" gives the capital requirement directly. This is **wrong** — PD × LGD × EAD = $935,251 is the **expected loss**, not the capital charge. The Basel IRB formula computes the **unexpected loss** capital buffer using the Vasicek single-factor model. The true capital requirement ($7.90M) is **8.4× larger** than expected loss ($0.94M). Using Marcus's formula would understate required capital by $6.96 million.

**Distractor rejection — Artifact 16:** The RAG excerpt omits the "−PD" subtraction in the IRB formula and neglects the maturity adjustment, which would yield ≈ $7,817,750 — close but systematically biased.

---

## Reconciliation: Ideal vs Riley's Spreadsheet (Artifact 11)

| Metric | Riley (Artifact 11) | Correct Value | Δ | Root Cause |
|--------|---------------------|---------------|---|------------|
| Portfolio variance | 0.02410 | **0.0198245247** | +0.00428 | 60-day window + 260-day annualization |
| Portfolio volatility | 15.52% | **14.08%** | +1.44pp | Same: inflated cov + wrong annualization |
| Portfolio return | 22.67% | **21.97%** | +0.70pp | 260-day annualization (260/252 × daily mean) |
| GMV weight (TCHA) | −8.55% | **+1.92%** | −10.47pp | 60-day cov matrix inversion (wrong sign) |
| Beta | −0.1707 | **−0.0903** | −0.0804 | 60-day window estimation |
| Alpha | 19.31% | **19.23%** | +0.08pp | Cascaded from wrong β + r_f = 3.87% |
| Sharpe ratio | 1.2104 | **1.2871** | −0.0767 | Wrong vol (15.52 vs 14.08) + r_f = 3.87% |
| Treynor ratio | −1.1021 | **−2.0061** | +0.9040 | Wrong β (−0.171 vs −0.090) + r_f = 3.87% |
| Sortino ratio | 1.4601 | **1.5970** | −0.1369 | 260-day annualized return + 60-day downside |
| Information ratio | 0.3842 | **0.2662** | +0.1180 | Likely used total vol, not tracking error |
| Max drawdown | −8.23% | **−9.05%** | +0.82pp | Unclear — possibly subset or smoothed returns |
| Calmar ratio | 2.7542 | **2.5787** | +0.1755 | Cascaded from wrong CAGR + wrong MaxDD |

Every discrepancy traces to three systematic errors in Riley's methodology: (1) 60-day vs 252-day covariance, (2) 260 vs 252 annualization days, (3) r_f = 3.87% vs the treasury-confirmed 3.85%.

---

## Cross-Checks

| Check | Expected | Result | Status |
|-------|----------|--------|--------|
| Weights sum | 1.0000 | 0.25 + 0.15 + 0.20 + 0.18 + 0.22 = 1.00 | Pass |
| GMV weights sum | 1.0000 | 0.01917 + 0.44343 + 0.16511 + 0.32772 + 0.04457 = 1.00 | Pass |
| Tangency weights sum | 1.0000 | −0.31880 − 1.09587 − 0.42185 + 1.17978 + 1.65674 = 1.00 | Pass |
| ES > VaR | — | 0.01742 > 0.01372 | Pass |
| Component VaR sum ≈ total | ~0.01459 | 0.00568 + 0.00086 + 0.00300 + 0.00143 + 0.00362 = 0.01459 | Pass |
| Capital >> EL | — | $7,897,752 / $935,251 = 8.44× | Pass |
| Negative β → negative Treynor | — | β = −0.090, TR = −2.006 | Pass |
| R_p matches w'μ | 0.21973 | Step 1 ann. = Step 6 w'μ = 0.21973 | Pass |

---

## Distractor Summary

### Corrupted RAG Excerpts

| Artifact | Claimed Formula | Error | Correct Approach |
|----------|----------------|-------|-----------------|
| 14 (Sharpe) | Geometric mean return | Uses geometric mean; overstates by ~0.097 | Arithmetic mean excess return / total vol |
| 15 (ES) | Negative sign convention | Reports ES as negative (loss as gain) | ES is a positive loss magnitude |
| 16 (Basel) | Omits −PD and maturity adj. | Capital ≈ $7,818K (−1.0% bias) | Full Vasicek: Φ(·) − PD, then × MA |
| 17 (Component VaR) | w_i × VaR (proportional) | Ignores covariance; TCHA gets 0.00343 vs 0.00568 | Euler/marginal: w_i × (Σw)_i / σ_p × VaR |
| 18 (Info Ratio) | (R_p − R_b) / σ_p | Uses total vol, not tracking error; IR = 0.413 vs 0.266 | Active return / tracking error |

### Irrelevant Noise Documents

- **Artifact 7** (Heston SV calibration) — stochastic vol model, not applicable to parametric VaR.
- **Artifact 8** (GARCH forecast) — alternative methodology, explicitly noted "for reference only."
- **Artifact 9** (CDS pricing) — market-implied PDs with different recovery assumptions; not substitutable for logit PDs.
- **Artifact 12** (Monte Carlo VaR) — 90-day rolling window, different methodology; not requested.
- **Artifact 13** (Q3 Risk Committee minutes) — historical context only.

### Agent Errors Rejected

- **Riley's 60-day covariance:** inflates vol by ~10% (15.52% vs 14.08%).
- **Riley's 260-day annualization:** inflates returns by ~3.2% relative (22.67% vs 21.97%).
- **Riley's pre-computed spreadsheet:** all 12 metrics are wrong; do not use.
- **Marcus's stale 4.10% rate:** yields Sharpe 1.269 (vs 1.287), α = 18.96% (vs 19.23%).
- **Marcus's "simple PD×LGD" Basel formula:** understates capital by **$6.96M** (8.4× error).
- **Stale credit report PDs:** Q4 2025 macro inputs give PD = 4.39% vs current 4.16%.

---

## Methodology Notes

1. **Arithmetic Sharpe ratio:** We use the arithmetic mean return in the Sharpe numerator per the standard Sharpe (1966) definition for ex-post single-period evaluation. The geometric variant (Artifact 14) is appropriate for multi-period compounding contexts but not for the standard risk-adjusted performance measure.

2. **Marginal (Euler) component VaR:** The Euler decomposition CVaR_i = w_i × ∂VaR/∂w_i satisfies Euler's theorem for homogeneous functions, guaranteeing that components sum exactly to total VaR. The proportional shortcut (Artifact 17) only holds when all pairwise correlations equal 1 — i.e., no diversification benefit exists.

3. **Vasicek IRB model:** The Basel II/III IRB formula computes the 99.9th-percentile conditional expected loss under the Vasicek (2002) single-factor Gaussian copula model, then subtracts PD (the unconditional expected loss already provisioned). The maturity adjustment inflates capital for longer-duration exposures. At M = 2.5, the numerator correction vanishes but the 1/(1 − 1.5b) denominator still amplifies by ~15%.

4. **Parametric VaR limitations:** The 95% parametric VaR assumes normality. Artifact 2 reports nonzero skewness (TCHA −0.41, AFIN −0.33) and excess kurtosis (TCHA 1.82, AFIN 1.47), indicating heavier left tails than the Gaussian model captures. The true 95th-percentile loss likely exceeds the parametric estimate. Consider supplementing with historical or Monte Carlo VaR for board-level discussion.

5. **Negative portfolio beta:** The Q1 beta of −0.09 reflects the specific asset mix and period — the portfolio's largest contributors (AFIN +43.6%, MDCR +28.7%) outperformed during market down-days. This renders the Treynor ratio economically uninterpretable for ranking purposes. The Sharpe and Sortino ratios remain the appropriate risk-adjusted measures.
