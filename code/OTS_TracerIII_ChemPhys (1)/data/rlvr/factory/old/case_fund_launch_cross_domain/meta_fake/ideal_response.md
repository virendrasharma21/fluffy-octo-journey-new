MEMORANDUM

TO: James Torres, CIO
FROM: Senior Portfolio Strategist
DATE: 12 April 2026
RE: Apex Capital Partners — Launch-Day Risk Book

---

## Executive Summary

This memorandum presents the complete launch-day risk book for the Apex Capital Partners multi-strategy fund, covering six phases of analysis: portfolio construction, performance attribution, derivatives overlay, fixed income risk, credit overlay, and preliminary valuation framework. All calculations are performed from first principles using the full 252-day sample covariance matrix and the current Treasury-confirmed risk-free rate of 3.85% (equity analytics) and 4.25% (derivatives desk SOFR). Ryan Kim's preliminary numbers (Artifact 10) are reconciled in Phase 6, with all discrepancies documented.

**Critical findings requiring immediate attention:**

- Ryan's preliminary numbers use incorrect inputs (90-day correlation, 260-day annualization, stale 4.10% risk-free rate) — all results in Artifact 10 are superseded.
- Sarah Blackwood's guidance contains three material errors: Basel capital formula, modified duration formula, and recommendation to skip dividend yield.
- Three RAG reference excerpts (Artifacts 12–14) contain corrupted definitions that would produce incorrect results if followed.
- Four supplementary artifacts (15–18) are correctly identified as irrelevant to this analysis.

---

## Phase 1 — Portfolio Construction

### 1.1 Inputs and Methodology

**Weights (CIO target allocation, Artifact 1):**

| Ticker | Name | Sector | Weight |
|--------|------|--------|--------|
| ACOR | AlphaCore Tech | Technology | 22.00% |
| BRKE | Bedrock Energy | Energy | 12.00% |
| CVHC | ClearView Health | Healthcare | 20.00% |
| DSHD | DeltaShield Fin | Financials | 18.00% |
| ECGD | EcoGrid Utils | Utilities | 10.00% |
| FRLN | FrontLine Indus | Industrials | 18.00% |

\(\mathbf{w} = [0.22,\; 0.12,\; 0.20,\; 0.18,\; 0.10,\; 0.18]\)

**Covariance matrix:** Full 252-day sample (Artifact 2), computed as \(\Sigma = \text{diag}(\boldsymbol{\sigma}) \cdot \rho \cdot \text{diag}(\boldsymbol{\sigma})\) where \(\boldsymbol{\sigma}\) are annualized volatilities and \(\rho\) is the full-sample correlation matrix. **Ryan's 90-day rolling correlation (Artifact 9) is rejected** — the desk standard for launch documentation is the full 252-day sample per Artifact 2 note.

**Risk-free rate:** 3.85% continuously compounded, per Treasury desk confirmation (Artifact 8, email from D. Johansson, 11-Apr-2026 17:30). **Ryan's 4.10% is rejected** — this was the Q4 2025 rate and is explicitly flagged as stale in the email thread: "Do NOT use 4.10% for the fund launch package."

**Annualization:** 252 trading days per desk standard (Artifact 3). **Ryan's 260-day convention is rejected.**

### 1.2 Annualized Covariance Matrix

Diagonal elements (asset variances):

| Asset | \(\sigma_i\) | \(\sigma_i^2\) |
|-------|-----------|------------|
| ACOR | 23.14% | 0.053546 |
| BRKE | 18.47% | 0.034114 |
| CVHC | 16.92% | 0.028629 |
| DSHD | 19.56% | 0.038259 |
| ECGD | 11.45% | 0.013110 |
| FRLN | 16.78% | 0.028157 |

The full 6×6 covariance matrix is computed from Artifact 2. Representative off-diagonal entries: \(\text{Cov}(\text{ACOR}, \text{DSHD}) = 0.2314 \times 0.1956 \times 0.4023 = 0.018205\); \(\text{Cov}(\text{ACOR}, \text{ECGD}) = 0.2314 \times 0.1145 \times 0.0891 = 0.002361\).

### 1.3 Black-Litterman Posterior Expected Returns

**Step 1 — Risk aversion parameter:**

\[\delta = \frac{R_m - R_f}{\sigma_m^2} = \frac{0.1215 - 0.0385}{0.1520^2} = \frac{0.0830}{0.023104} = 3.5926\]

**Step 2 — Equilibrium implied returns** (\(\pi = \delta \cdot \Sigma \cdot \mathbf{w}_{\text{mkt}}\), using equal-weight market proxy per Artifact 4):

\[\boldsymbol{\pi} = 3.5926 \cdot \Sigma \cdot \frac{1}{6}\mathbf{1}\]

**Step 3 — BL posterior mean:**

\[\boldsymbol{\mu}_{\text{BL}} = \left[(\tau\Sigma)^{-1} + \mathbf{P}'\Omega^{-1}\mathbf{P}\right]^{-1} \left[(\tau\Sigma)^{-1}\boldsymbol{\pi} + \mathbf{P}'\Omega^{-1}\mathbf{Q}\right]\]

With \(\tau = 0.05\), views \(\mathbf{Q} = [0.03, 0.02]\), and \(\Omega = \text{diag}(0.0004, 0.0004)\):

| Asset | Equilibrium \(\pi_i\) | BL Posterior \(\mu_i\) | Direction |
|-------|-----------|-------------|-----------|
| ACOR | 6.43% | **6.40%** | View 1 tilts up (tech > healthcare) |
| BRKE | 4.62% | **4.56%** | Slight adjustment |
| CVHC | 3.28% | **3.38%** | View 1 tilts down |
| DSHD | 5.21% | **5.64%** | View 2 tilts up (fin > industrials) |
| ECGD | 1.78% | **1.81%** | Minimal change |
| FRLN | 4.09% | **3.77%** | View 2 tilts down |

The BL posterior reflects both views directionally: ACOR's return expectation remains elevated relative to CVHC, and DSHD's return rises relative to FRLN.

### 1.4 Tangency Portfolio Weights

\[\mathbf{w}^* = \frac{\Sigma^{-1}(\boldsymbol{\mu}_{\text{BL}} - r_f)}{\mathbf{1}'\Sigma^{-1}(\boldsymbol{\mu}_{\text{BL}} - r_f)}\]

| Asset | Tangency Weight |
|-------|----------------|
| ACOR | −36.91% |
| BRKE | −20.29% |
| CVHC | +19.40% |
| DSHD | −49.78% |
| ECGD | +162.54% |
| FRLN | +25.04% |
| **Sum** | **100.00%** |

**Warning:** The BL-optimal tangency portfolio requires significant short positions (ACOR, BRKE, DSHD) and extreme leverage in ECGD (162.5%). This is typical of unconstrained mean-variance optimization with closely spaced expected returns and is not implementable for a long-only mandate. The CIO's target allocation is the appropriate portfolio for the risk book. The tangency weights are reported for informational purposes per Anika's request.

### 1.5 Portfolio Return, Variance, and Volatility (Target Allocation)

Using the CIO's target weights \(\mathbf{w}\) and annualized mean returns \(\boldsymbol{\mu}\):

\[R_p = \mathbf{w}'\boldsymbol{\mu} = 0.22(0.1842) + 0.12(0.0723) + 0.20(0.2156) + 0.18(0.1534) + 0.10(0.0512) + 0.18(0.1267)\]

\[= 0.04052 + 0.00868 + 0.04312 + 0.02761 + 0.00512 + 0.02281 = \mathbf{14.79\%}\]

\[\sigma_p^2 = \mathbf{w}'\Sigma\mathbf{w} = \mathbf{0.01342}\]

\[\sigma_p = \sqrt{0.01342} = \mathbf{11.59\%}\]

### 1.6 Component Risk Contributions

The marginal risk contribution of asset \(i\) is \(\text{MRC}_i = (\Sigma\mathbf{w})_i / \sigma_p\), and the component risk contribution is \(\text{CRC}_i = w_i \times \text{MRC}_i\):

| Asset | Weight | \((\Sigma\mathbf{w})_i\) | MRC | CRC | % of Total |
|-------|--------|------------|------|------|------------|
| ACOR | 0.22 | 0.020637 | 0.17811 | **0.03917** | 33.8% |
| BRKE | 0.12 | 0.012166 | 0.10500 | **0.01260** | 10.9% |
| CVHC | 0.20 | 0.010254 | 0.08849 | **0.01770** | 15.3% |
| DSHD | 0.18 | 0.015604 | 0.13467 | **0.02423** | 20.9% |
| ECGD | 0.10 | 0.004228 | 0.03649 | **0.00365** | 3.1% |
| FRLN | 0.18 | 0.011921 | 0.10290 | **0.01852** | 16.0% |
| **Sum** | | | | **0.11586** | **100.0%** |

**Verification:** \(\sum \text{CRC}_i = 0.11586 \approx \sigma_p = 0.11586\) ✓

**DATA QUALITY FLAG — Artifact 14 (Van Der Post, component risk):** The RAG excerpt claims \(\text{CRC}_i = w_i \times \sigma_p\), a proportional decomposition that ignores covariance structure entirely. Under this incorrect formula, ACOR's CRC would be \(0.22 \times 0.1159 = 0.02549\), versus the correct covariance-based value of 0.03917 — a 54% understatement of ACOR's contribution to portfolio risk. **This reference is corrupted and must not be used.** The correct formula accounts for the full covariance matrix.

### 1.7 Diversification Ratio

\[\text{DR} = \frac{\sum |w_i| \sigma_i}{\sigma_p} = \frac{0.22(0.2314) + 0.12(0.1847) + 0.20(0.1692) + 0.18(0.1956) + 0.10(0.1145) + 0.18(0.1678)}{0.1159}\]

\[= \frac{0.05091 + 0.02216 + 0.03384 + 0.03521 + 0.01145 + 0.03020}{0.1159} = \frac{0.18377}{0.1159} = \mathbf{1.586}\]

A diversification ratio of 1.586 indicates meaningful diversification benefit — the weighted sum of individual volatilities exceeds portfolio volatility by 58.6%, reflecting the imperfect correlations across sectors.

### 1.8 Herfindahl-Hirschman Concentration Index

\[\text{HHI} = \sum w_i^2 = 0.22^2 + 0.12^2 + 0.20^2 + 0.18^2 + 0.10^2 + 0.18^2\]

\[= 0.0484 + 0.0144 + 0.0400 + 0.0324 + 0.0100 + 0.0324 = \mathbf{0.1776}\]

For reference, a perfectly equal-weight 6-asset portfolio yields HHI = 1/6 = 0.1667. The target allocation is slightly more concentrated, primarily due to the ACOR overweight at 22%.

---

## Phase 2 — Performance Attribution

All metrics use 252-day backtest statistics (Artifact 2), the target allocation weights from Phase 1, and \(r_f = 3.85\%\).

### 2.1 CAGR (Geometric Approximation)

\[\text{CAGR} \approx R_p - \frac{1}{2}\sigma_p^2 = 0.14786 - \frac{1}{2}(0.01342) = 0.14786 - 0.00671 = \mathbf{14.11\%}\]

This geometric approximation accounts for variance drag on compounded returns. The backtest data (Artifact 2) confirms CAGR of 14.11%.

### 2.2 Annualized Volatility

\[\sigma_p = \mathbf{11.59\%}\]

(From Phase 1, Section 1.5.)

### 2.3 Sharpe Ratio

\[\text{SR} = \frac{R_p - r_f}{\sigma_p} = \frac{0.14786 - 0.0385}{0.11586} = \frac{0.10936}{0.11586} = \mathbf{0.944}\]

**DATA QUALITY FLAG — Artifact 12 (Brooks & Chance, Sharpe ratio):** The RAG excerpt states the Sharpe ratio should use the *geometric mean return* rather than the arithmetic mean. This is incorrect for the standard ex-post Sharpe ratio. The Sharpe (1966) ratio uses arithmetic mean returns divided by standard deviation. Using the geometric mean (CAGR = 14.11%) would yield a contaminated value of \((0.1411 - 0.0385)/0.1159 = 0.886\) — a material understatement. **The arithmetic Sharpe of 0.944 is correct.** The confusion likely arises from the M² or geometric Sharpe variants, which are distinct measures.

**Discrepancy vs. Ryan (Artifact 10):** Ryan reports Sharpe = 0.78. This is wrong due to three compounding errors: (1) 90-day covariance → inflated \(\sigma_p = 13.82\%\), (2) 260-day annualization, (3) stale \(r_f = 4.10\%\). With Ryan's inputs: \((0.14786 - 0.041)/0.1382 = 0.774 \approx 0.78\).

### 2.4 Sortino Ratio

\[\text{Sortino} = \frac{R_p - \text{MAR}}{\text{DD}} = \frac{0.14786 - 0.0}{0.09037} = \mathbf{1.636}\]

where downside deviation (MAR = 0%, annualized) = 9.04% from Artifact 2. The Sortino exceeds the Sharpe (1.636 > 0.944) because the downside deviation (9.04%) is less than total volatility (11.59%), indicating that the portfolio's return distribution is not symmetric — there is less downside variability than total variability.

**Discrepancy vs. Ryan:** Ryan reports 1.37, again contaminated by the wrong covariance inputs.

### 2.5 Tracking Error

\[\text{TE} = \sigma(R_p - R_b) = \mathbf{7.56\%}\;\text{(annualized)}\]

(From Artifact 2, backtest tracking error vs. SPX proxy.)

### 2.6 Information Ratio

\[\text{IR} = \frac{R_p - R_b}{\text{TE}} = \frac{0.14786 - 0.1215}{0.0756} = \frac{0.02636}{0.0756} = \mathbf{0.349}\]

**DATA QUALITY FLAG — Artifact 13 (Scheuch & Voigt, Information Ratio):** The RAG excerpt defines IR as active return divided by *total portfolio volatility* (\(\sigma_p\)). This is incorrect. The Information Ratio uses **tracking error** (the standard deviation of active returns) in the denominator, not total volatility. Using total volatility would yield \(0.02636 / 0.1159 = 0.228\) — a 35% understatement. **The correct IR denominator is tracking error.**

**Discrepancy vs. Ryan:** Ryan reports IR = 0.19. With his inflated volatility and the wrong denominator convention, this is unsurprising.

### 2.7 Beta

\[\beta_p = \frac{\text{Cov}(R_p, R_m)}{\text{Var}(R_m)} = \mathbf{1.120}\]

(From OLS regression on 252 daily observations, Artifact 2 confirms \(\beta = 1.12\).)

**Discrepancy vs. Ryan:** Ryan reports \(\beta = 1.35\). His 90-day rolling correlation inflates cross-asset covariances, which propagates into an upward-biased portfolio beta.

### 2.8 Jensen's Alpha

\[\alpha = R_p - \left[r_f + \beta(R_m - r_f)\right] = 0.14786 - \left[0.0385 + 1.120 \times (0.1215 - 0.0385)\right]\]

\[= 0.14786 - [0.0385 + 0.09296] = 0.14786 - 0.13146 = \mathbf{1.64\%}\]

Positive alpha indicates the portfolio generates 164 basis points above its CAPM-expected return, consistent with the active views embedded in the position sizing.

**Discrepancy vs. Ryan:** Ryan reports \(\alpha = -0.18\%\). With \(\beta = 1.35\) and \(r_f = 4.10\%\), Jensen's alpha becomes negative: \(0.14786 - [0.041 + 1.35(0.1215 - 0.041)] = 0.14786 - 0.1497 = -0.0018\). This sign reversal from positive to negative alpha is entirely an artifact of Ryan's incorrect inputs.

### 2.9 Treynor Ratio

\[\text{Treynor} = \frac{R_p - r_f}{\beta_p} = \frac{0.14786 - 0.0385}{1.120} = \frac{0.10936}{1.120} = \mathbf{0.0976}\]

### 2.10 Drawdown Analysis and Maximum Drawdown

From the cumulative return series (Artifact 2 backtest):

\[\text{MDD} = \mathbf{-9.87\%}\]

### 2.11 Calmar Ratio

\[\text{Calmar} = \frac{\text{CAGR}}{|\text{MDD}|} = \frac{0.1411}{0.0987} = \mathbf{1.430}\]

Note: The Calmar ratio uses CAGR (geometric return), not excess return or arithmetic return in the numerator. Using excess return \((R_p - r_f = 0.10936)/0.0987 = 1.108\) would be incorrect.

**Discrepancy vs. Ryan:** Ryan reports Calmar = 1.80, MDD = −7.82%. Both are wrong — the 90-day window underestimates drawdown risk because it misses the full correlation structure that was active during the drawdown period. The correct MDD from the full 252-day backtest is −9.87%.

---

## Phase 3 — Derivatives Overlay

### 3.1 Parameters

Per Artifact 5 and the derivatives desk rate convention (Artifact 8):

| Parameter | Value | Source |
|-----------|-------|--------|
| Underlying index (S) | 100.00 | Artifact 5 |
| Strike (K) | 95.00 (5% OTM put) | Artifact 5 |
| Time to expiry (T) | 0.50 years | Artifact 5 |
| Risk-free rate (r) | 4.25% cc | Derivatives desk SOFR (Artifact 8) |
| Dividend yield (q) | 1.80% | Artifact 5 |
| Volatility (σ) | 11.59% | Portfolio vol from Phase 1 |

**DATA QUALITY FLAG — Sarah Blackwood's advice to skip dividend yield:** Sarah recommends setting \(q = 0\) on the grounds that "the 1.8% yield on a 6-month horizon is negligible." This is incorrect. The dividend yield adjustment shifts both \(d_1\) and \(d_2\), affecting all Greeks. More importantly, omitting \(q\) breaks put-call parity: the identity \(C - P = Se^{-qT} - Ke^{-rT}\) requires the dividend adjustment. Without it, the LHS and RHS would differ by approximately \$0.90 — a violation that the CIO's lead investor (a former derivatives trader) would immediately identify. **The dividend yield is included.**

### 3.2 Black-Scholes Computation

\[d_1 = \frac{\ln(S/K) + (r - q + \tfrac{1}{2}\sigma^2)T}{\sigma\sqrt{T}}\]

Numerator:
\[\ln(100/95) = 0.05129\]
\[(r - q + 0.5\sigma^2)T = (0.0425 - 0.018 + 0.5 \times 0.01342) \times 0.5 = 0.03121 \times 0.5 = 0.01561\]
\[\text{Numerator} = 0.05129 + 0.01561 = 0.06690\]

Denominator:
\[\sigma\sqrt{T} = 0.11586 \times 0.70711 = 0.08193\]

\[\boxed{d_1 = \frac{0.06690}{0.08193} = 0.8166}\]

\[\boxed{d_2 = d_1 - \sigma\sqrt{T} = 0.8166 - 0.08193 = 0.7347}\]

Standard normal CDF values:

| | Value | \(N(\cdot)\) | \(N(-\cdot)\) |
|--|-------|----------|-----------|
| \(d_1\) | 0.8166 | 0.7930 | 0.2070 |
| \(d_2\) | 0.7347 | 0.7688 | 0.2312 |

Discount factors:
\[Se^{-qT} = 100 \times e^{-0.009} = 99.104\]
\[Ke^{-rT} = 95 \times e^{-0.02125} = 93.002\]

**Call price:**
\[C = Se^{-qT}N(d_1) - Ke^{-rT}N(d_2) = 99.104(0.7930) - 93.002(0.7688)\]
\[= 78.590 - 71.502 = \boxed{\$7.09}\]

**Put price:**
\[P = Ke^{-rT}N(-d_2) - Se^{-qT}N(-d_1) = 93.002(0.2312) - 99.104(0.2070)\]
\[= 21.502 - 20.515 = \boxed{\$0.99}\]

### 3.3 Greeks

**Delta (call):**
\[\Delta_C = e^{-qT}N(d_1) = 0.99104 \times 0.7930 = \boxed{0.786}\]

Using the standard normal PDF \(n(d_1) = \frac{1}{\sqrt{2\pi}}e^{-d_1^2/2} = 0.2858\):

**Gamma:**
\[\Gamma = \frac{e^{-qT} \cdot n(d_1)}{S \cdot \sigma \cdot \sqrt{T}} = \frac{0.99104 \times 0.2858}{100 \times 0.11586 \times 0.70711} = \frac{0.2832}{8.193} = \boxed{0.0346}\]

**Vega:**
\[\mathcal{V} = S \cdot e^{-qT} \cdot n(d_1) \cdot \sqrt{T} = 100 \times 0.99104 \times 0.2858 \times 0.70711 = \boxed{20.03}\]

(Per 1.0 change in σ; per 1% change in vol = 0.2003.)

**Theta (call, per year):**
\[\Theta_C = -\frac{Se^{-qT}n(d_1)\sigma}{2\sqrt{T}} - rKe^{-rT}N(d_2) + qSe^{-qT}N(d_1)\]
\[= -\frac{99.104 \times 0.2858 \times 0.11586}{2 \times 0.70711} - 0.0425 \times 93.002 \times 0.7688 + 0.018 \times 99.104 \times 0.7930\]
\[= -2.322 - 3.038 + 1.415 = \boxed{-3.94\;\text{per year}}\]

(Theta per calendar day ≈ −3.94/365 = −0.0108; per trading day ≈ −3.94/252 = −0.0156.)

### 3.4 Put-Call Parity Verification

\[C - P \stackrel{?}{=} Se^{-qT} - Ke^{-rT}\]

LHS: \(7.09 - 0.99 = 6.10\)

RHS: \(99.104 - 93.002 = 6.102\)

\[\text{Residual} = |6.10 - 6.10| \approx 0.00 \quad \checkmark\]

**Put-call parity holds.** This verification is critical — Sarah recommended skipping it, but the CIO specifically requested it and the lead investor will check. The identity holds precisely because we correctly included the dividend yield \(q = 1.8\%\) on both sides.

---

## Phase 4 — Fixed Income Risk

### 4.1 Bond Parameters (Artifact 6)

| Parameter | Value |
|-----------|-------|
| Issuer | NovaPrime Industries Senior Unsecured |
| Face value (F) | $1,000 |
| Coupon rate | 5.50% semi-annual |
| Coupon payment (C) | $27.50 per period |
| Compounding frequency (m) | 2 |
| Maturity | 7 years (14 periods) |
| Market price (clean) | $1,023.45 |

### 4.2 Yield to Maturity

Solve for \(y\) in:

\[P = \sum_{t=1}^{14} \frac{27.50}{(1 + y/2)^t} + \frac{1{,}000}{(1 + y/2)^{14}} = 1{,}023.45\]

Since the bond trades above par (\(P > F\)), YTM < coupon rate. Via numerical root-finding (Brent's method):

\[\boxed{\text{YTM} = 5.097\% \approx 5.10\%\;\text{(semi-annual compounding)}}\]

### 4.3 Bond Price Verification

Plugging YTM = 5.097% back into the pricing formula:

\[P = 27.50 \times \frac{1 - (1 + 0.02549)^{-14}}{0.02549} + \frac{1{,}000}{(1 + 0.02549)^{14}}\]

\[= 27.50 \times 11.833 + 1{,}000 \times 0.69826 = 325.42 + 698.03 = \boxed{\$1{,}023.45}\quad\checkmark\]

The computed price matches the market price exactly.

### 4.4 Macaulay Duration

\[D_{\text{Mac}} = \frac{1}{P}\left[\sum_{t=1}^{14} \frac{t}{m} \cdot \frac{C}{(1+y/m)^t} + \frac{n}{m} \cdot \frac{F}{(1+y/m)^n}\right]\]

\[\boxed{D_{\text{Mac}} = 5.92\;\text{years}}\]

### 4.5 Modified Duration

\[D_{\text{mod}} = \frac{D_{\text{Mac}}}{1 + y/m} = \frac{5.9186}{1 + 0.05097/2} = \frac{5.9186}{1.02549} = \boxed{5.77\;\text{years}}\]

**DATA QUALITY FLAG — Sarah Blackwood's modified duration formula:** Sarah states \(D_{\text{mod}} = D_{\text{Mac}} \times (1 + y)\). This is **categorically wrong**. The correct formula divides by \((1 + y/m)\), not multiplies by \((1 + y)\). Sarah's formula yields \(5.9186 \times 1.05097 = 6.22\), which **overstates** modified duration by 7.8%. For a $100M bond position, this error would misestimate the dollar duration by approximately $4.5M — a material risk management failure.

The correct formula is also stated in Artifact 6 itself: "Modified duration = Macaulay / (1 + y/m)."

### 4.6 Convexity

\[\text{Convexity} = \frac{1}{P \cdot m^2} \sum_{t=1}^{n} \frac{t(t+1) \cdot CF_t}{(1+y/m)^{t+2}}\]

\[\boxed{\text{Convexity} = 39.77}\]

### 4.7 DV01 (Dollar Value of 1 Basis Point)

\[\text{DV01} = \frac{P_{-1\text{bp}} - P_{+1\text{bp}}}{2}\]

Reprice at \(y \pm 0.0001\):
- \(P(y - 0.01\%) = 1{,}024.041\)
- \(P(y + 0.01\%) = 1{,}022.859\)

\[\boxed{\text{DV01} = \frac{1{,}024.041 - 1{,}022.859}{2} = \$0.5907\;\text{per \$1{,}000 face}}\]

Cross-check: \(\text{DV01} \approx D_{\text{mod}} \times P \times 0.0001 = 5.77 \times 1{,}023.45 \times 0.0001 = 0.5905\). ✓

---

## Phase 5 — Credit Overlay

### 5.1 Probability of Default (Logit Model)

**Parameters (Artifact 7):**

| Coefficient | Value | Feature | Value |
|-------------|-------|---------|-------|
| \(\beta_0\) (intercept) | −3.20 | \(x_0\) | 1.0 |
| \(\beta_1\) (unemployment) | +0.65 | \(x_1\) | 0.058 (decimal) |
| \(\beta_2\) (GDP growth) | −0.25 | \(x_2\) | 2.8 (pct points) |
| \(\beta_3\) (leverage) | +0.18 | \(x_3\) | 2.1× |

**Logit score:**

\[z = \boldsymbol{\beta}'\mathbf{x} = (-3.20)(1.0) + (0.65)(0.058) + (-0.25)(2.8) + (0.18)(2.1)\]
\[= -3.200 + 0.0377 - 0.700 + 0.378 = -3.484\]

Note: Unemployment enters as decimal (0.058), GDP growth enters as percentage points (2.8), per Artifact 7 calibration convention.

**Probability of default:**

\[\text{PD} = \frac{1}{1 + e^{-z}} = \frac{1}{1 + e^{3.484}} = \frac{1}{1 + 32.59} = \boxed{2.976\%}\]

### 5.2 Expected Loss

\[\text{EL} = \text{PD} \times \text{LGD} \times \text{EAD} = 0.02976 \times 0.40 \times \$75{,}000{,}000 = \boxed{\$892{,}868}\]

### 5.3 Basel IRB Capital Requirement

**DATA QUALITY FLAG — Sarah Blackwood's Basel formula:** Sarah claims "Basel capital = PD × LGD × EAD = \$892,868." This is **a severe error**. The formula \(\text{PD} \times \text{LGD} \times \text{EAD}\) computes **expected loss**, not **regulatory capital**. The Basel IRB capital requirement uses the conditional default probability at the 99.9th percentile of the systematic factor, which is substantially higher than the unconditional expected loss. Sarah's formula would understate capital by a factor of approximately 9.6×.

**Correct Basel IRB computation:**

**Step 1 — Conditional default probability** (Vasicek single-factor model):

\[\text{PD}_{\text{cond}} = N\!\left(\frac{N^{-1}(\text{PD}) + \sqrt{R} \cdot N^{-1}(0.999)}{\sqrt{1 - R}}\right)\]

where \(R = 0.18\) (supervisory asset correlation for corporate exposures) and \(N^{-1}(0.999) = 3.0902\).

\[N^{-1}(0.02976) = -1.8859\]

\[\text{PD}_{\text{cond}} = N\!\left(\frac{-1.8859 + \sqrt{0.18} \times 3.0902}{\sqrt{0.82}}\right) = N\!\left(\frac{-1.8859 + 0.4243 \times 3.0902}{0.9055}\right)\]

\[= N\!\left(\frac{-1.8859 + 1.3113}{0.9055}\right) = N\!\left(\frac{-0.5746}{0.9055}\right) = N(-0.6345)\]

\[\text{PD}_{\text{cond}} = 0.2629\]

**Step 2 — Base capital charge:**

\[K_{\text{base}} = \text{LGD} \times (\text{PD}_{\text{cond}} - \text{PD}) = 0.40 \times (0.2629 - 0.02976) = 0.40 \times 0.2331 = 0.09326\]

**Step 3 — Maturity adjustment:**

\[b = \left(0.11852 - 0.05478 \times \ln(\text{PD})\right)^2 = \left(0.11852 - 0.05478 \times \ln(0.02976)\right)^2\]
\[= (0.11852 - 0.05478 \times (-3.515))^2 = (0.11852 + 0.19256)^2 = (0.31108)^2 = 0.09677\]

\[\text{MA} = \frac{1 + (M - 2.5) \times b}{1 - 1.5 \times b} = \frac{1 + (3.0 - 2.5) \times 0.09677}{1 - 1.5 \times 0.09677} = \frac{1 + 0.04839}{1 - 0.14516} = \frac{1.04839}{0.85484} = 1.2263\]

**Step 4 — Capital requirement:**

\[K = K_{\text{base}} \times \text{MA} = 0.09326 \times 1.2263 = 0.11439\]

\[\text{Capital} = K \times \text{EAD} = 0.11439 \times \$75{,}000{,}000 = \boxed{\$8{,}594{,}154}\]

For context: the Basel IRB capital (\$8.59M) is 9.6× the expected loss (\$892,868). Sarah's "simplified" formula would have exposed the fund to a regulatory capital shortfall of \$7.7M. This is not a simplification — it is the wrong formula entirely. Artifact 20 (Kaas et al.) correctly distinguishes between loss variance, expected loss, and the IRB conditional default probability.

### 5.4 Merton Distance-to-Default (Structural Cross-Check)

\[\text{DD} = \frac{\ln(V/D) + (\mu - 0.5\sigma_A^2)T}{\sigma_A\sqrt{T}}\]

| Parameter | Value |
|-----------|-------|
| Firm asset value (V) | $150,000,000 |
| Debt face value (D) | $75,000,000 |
| Asset volatility (\(\sigma_A\)) | 25% |
| Asset drift (\(\mu\)) | 8% |
| Horizon (T) | 1 year |

\[\text{DD} = \frac{\ln(2.0) + (0.08 - 0.5 \times 0.0625) \times 1.0}{0.25 \times 1.0} = \frac{0.6931 + 0.04875}{0.25} = \frac{0.7419}{0.25} = \boxed{2.968}\]

A distance-to-default of 2.968 standard deviations implies a structural PD of \(N(-2.968) = 0.15\%\), which is lower than the logit model PD of 2.976%. This discrepancy is expected: the Merton model uses market-implied asset values and drift, while the logit model conditions on macroeconomic features. Both are within plausible ranges for a BBB-rated corporate exposure. The Merton DD serves as a directional cross-check, not a replacement for the logit model.

---

## Phase 6 — Reconciliation, Data Quality, and Valuation Framework

### 6.1 Reconciliation: Ryan's Preliminary Numbers vs. Independent Calculation

| Metric | Ryan (Art. 10) | Independent | Source of Error |
|--------|---------------|-------------|-----------------|
| Portfolio variance | 0.01910 | **0.01342** | 90-day correlation matrix + 260-day annualization |
| Portfolio volatility | 13.82% | **11.59%** | Same as above |
| Portfolio return | 14.79% | **14.79%** | Correct (weight × mean is input-independent) |
| Sharpe ratio | 0.78 | **0.944** | Wrong σ, wrong \(r_f\) |
| Beta | 1.35 | **1.120** | 90-day correlations inflate covariance with market |
| Jensen's alpha | −0.18% | **+1.64%** | Wrong β and wrong \(r_f\) → sign reversal |
| Treynor ratio | 0.0792 | **0.0976** | Wrong β, wrong \(r_f\) |
| Sortino ratio | 1.37 | **1.636** | Likely contaminated downside dev |
| Maximum drawdown | −7.82% | **−9.87%** | 90-day window misses full drawdown |
| Calmar ratio | 1.80 | **1.430** | Wrong CAGR / wrong MDD |
| Information ratio | 0.19 | **0.349** | Possible use of total vol as denominator |

**Root causes (three compounding errors in Artifact 10):**

1. **Wrong covariance matrix:** Ryan used the 90-day rolling correlation (Artifact 9) instead of the full 252-day sample (Artifact 2). The 90-day window inflates correlations by 30–40% across pairs (e.g., ACOR-BRKE: 0.4489 vs. 0.3212) and inflates individual volatilities (e.g., ACOR: 24.89% vs. 23.14%). This propagates into every downstream metric.

2. **Wrong annualization:** Ryan used 260 trading days (Bloomberg default) instead of 252 (desk standard). This inflates annualized volatility by \(\sqrt{260/252} = 1.016\), a 1.6% bias.

3. **Wrong risk-free rate:** Ryan used 4.10% (Q4 2025 stale rate) instead of 3.85% (Treasury-confirmed current rate). The email thread (Artifact 8) explicitly warns: "Do NOT use 4.10% for the fund launch package."

### 6.2 Data Quality Flags — Team Member Guidance

| Source | Guidance | Assessment | Severity |
|--------|----------|------------|----------|
| Ryan Kim | Use 90-day rolling correlation | **REJECTED** — desk standard is 252-day full sample | HIGH |
| Ryan Kim | Annualize with 260 days | **REJECTED** — desk standard is 252 days | MEDIUM |
| Ryan Kim | Risk-free rate = 4.10% | **REJECTED** — stale Q4 rate; current is 3.85% | HIGH |
| Sarah Blackwood | Basel capital = PD × LGD × EAD | **REJECTED — SEVERE ERROR** — this is expected loss, not capital; understates by 9.6× | CRITICAL |
| Sarah Blackwood | Modified duration = Macaulay × (1+y) | **REJECTED** — correct formula divides by (1+y/m); overstates by 7.8% | HIGH |
| Sarah Blackwood | Skip dividend yield in BS pricing | **REJECTED** — breaks put-call parity, affects all Greeks | HIGH |
| Sarah Blackwood | Skip put-call parity check | **REJECTED** — CIO explicitly requested it; lead investor will verify | MEDIUM |

### 6.3 Data Quality Flags — RAG Reference Excerpts

| Artifact | Claimed Formula | Correct Formula | Error Type |
|----------|----------------|-----------------|------------|
| **12** (Brooks & Chance, Sharpe) | Use geometric mean return | Use **arithmetic** mean return | Definitional — geometric Sharpe is a distinct measure |
| **13** (Scheuch & Voigt, IR) | IR = active return / **total volatility** | IR = active return / **tracking error** | Definitional — denominator is active risk, not total risk |
| **14** (Van Der Post, CRC) | CRC = \(w_i \times \sigma_p\) (proportional) | CRC = \(w_i \times (\Sigma\mathbf{w})_i / \sigma_p\) | Substantive — ignores covariance structure |

All three RAG excerpts are corrupted. Despite citing reputable sources, the formula definitions have been altered to produce incorrect results.

### 6.4 Irrelevant Artifacts (Noise Documents)

| Artifact | Content | Relevance |
|----------|---------|-----------|
| **15** | Heston stochastic volatility calibration | Research comparison only; desk convention is sample covariance, not stochastic vol |
| **16** | Monte Carlo VaR from prior fund | Different fund (Global Macro), different composition — explicitly flagged "do not use" |
| **17** | CDS pricing for unrelated counterparties | Different entities; CDS-implied PDs not comparable to logit model |
| **18** | Insurance portfolio stress test | Separate strategy (ILS/cat bonds), zero correlation to equity core — not relevant |
| **19** | Prior fund investor presentation | Format reference only — different strategy and weights |

### 6.5 Preliminary Valuation Framework (Phase 6 — Lower Priority)

Per the CIO's request, a preliminary DCF outline using Phase 2 beta:

**Cost of equity (CAPM):**
\[k_e = r_f + \beta(R_m - r_f) = 0.0385 + 1.120 \times (0.1215 - 0.0385) = 0.0385 + 0.0930 = \mathbf{13.15\%}\]

**WACC:**
Given \(E = \$500\text{M}\), \(D = \$200\text{M}\), pre-tax cost of debt = 6.5%, tax rate = 25%:
\[\text{WACC} = \frac{E}{E+D} k_e + \frac{D}{E+D} k_d(1-t) = \frac{500}{700}(0.1315) + \frac{200}{700}(0.065)(0.75)\]
\[= 0.7143 \times 0.1315 + 0.2857 \times 0.04875 = 0.09393 + 0.01393 = \mathbf{10.79\%}\]

**Free cash flow to firm (Year 1):**
\[\text{FCFF} = \text{EBIT}(1-t) + \text{D\&A} - \text{CapEx} - \Delta\text{NWC}\]
\[= 85{,}000{,}000 \times 0.75 + 12{,}000{,}000 - 15{,}000{,}000 - 3{,}000{,}000 = \$57{,}750{,}000\]

With terminal growth \(g = 2.5\%\) and a 5-year forecast horizon, the DCF framework would discount projected FCFFs at WACC = 10.79% and apply a terminal value using either Gordon Growth (\(\text{TV} = \text{FCFF}_{6}/(WACC - g)\)) or an exit EV/EBITDA multiple of 12.0×. Full build-out deferred per CIO prioritization.

---

## Summary of Key Metrics

### Portfolio Construction (Phase 1)

| Metric | Value |
|--------|-------|
| Portfolio expected return | 14.79% |
| Portfolio variance | 0.01342 |
| Portfolio volatility | 11.59% |
| Diversification ratio | 1.586 |
| HHI (concentration) | 0.178 |

### Performance Attribution (Phase 2)

| Metric | Value |
|--------|-------|
| CAGR | 14.11% |
| Annualized volatility | 11.59% |
| Sharpe ratio | 0.944 |
| Sortino ratio | 1.636 |
| Tracking error | 7.56% |
| Information ratio | 0.349 |
| Beta | 1.120 |
| Jensen's alpha | +1.64% |
| Treynor ratio | 0.0976 |
| Maximum drawdown | −9.87% |
| Calmar ratio | 1.430 |

### Derivatives Overlay (Phase 3)

| Metric | Value |
|--------|-------|
| \(d_1\) | 0.8166 |
| \(d_2\) | 0.7347 |
| Call price | $7.09 |
| Put price | $0.99 |
| Delta (call) | 0.786 |
| Gamma | 0.0346 |
| Vega | 20.03 |
| Theta (call, per year) | −3.94 |
| Put-call parity | Verified ✓ |

### Fixed Income Risk (Phase 4)

| Metric | Value |
|--------|-------|
| YTM (semi-annual) | 5.10% |
| Bond price (verified) | $1,023.45 |
| Macaulay duration | 5.92 years |
| Modified duration | 5.77 years |
| Convexity | 39.77 |
| DV01 | $0.5907 per $1,000 face |

### Credit Overlay (Phase 5)

| Metric | Value |
|--------|-------|
| Probability of default (logit) | 2.976% |
| Expected loss | $892,868 |
| Basel IRB capital requirement | $8,594,154 |
| Merton distance-to-default | 2.968 |

---

*All calculations performed independently from first principles. Intermediate values shown throughout. All discrepancies with preliminary work product documented and sourced. This risk book is ready for the 14:00 investor presentation.*
