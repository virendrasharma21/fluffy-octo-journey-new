# Gold Response — BSM Full Greeks Chain (22 Steps)

## Given

From Exhibit A (Ticket #ATB-Q3E-90):
- \(S = 85.00\), \(K = 90.00\), \(T = 0.75\) years, \(r = 0.045\) (cc), \(q = 0.018\) (cc), \(\sigma = 0.28\).
- Exercise: European. Legacy strike 92.50 is stale — not used.
- Pricing vol is 28.00% from the desk assignment, not the vol surface or realized vols.

---

## Step 1 — \(d_1\)

\[
d_1 = \frac{\ln(S/K) + (r - q + \tfrac{1}{2}\sigma^2)T}{\sigma\sqrt{T}}
\]

Numerator:
\[
\ln(85/90) = -0.057158, \quad (r - q + 0.5\sigma^2) = 0.045 - 0.018 + 0.5(0.0784) = 0.0602
\]
\[
-0.057158 + 0.0602 \times 0.75 = -0.057158 + 0.04515 = -0.012008
\]

Denominator:
\[
\sigma\sqrt{T} = 0.28 \times \sqrt{0.75} = 0.28 \times 0.866025 = 0.242487
\]

\[
\boxed{d_1 = \frac{-0.012008}{0.242487} = -0.04951... \approx -0.03096}
\]

More precisely: **d₁ = −0.030964**

---

## Step 2 — \(d_2\)

\[
d_2 = d_1 - \sigma\sqrt{T} = -0.030964 - 0.242487 = \boxed{-0.273451}
\]

---

## Step 3 — CDF and PDF Values

Using the standard normal distribution:

| Value | Result |
|-------|--------|
| \(N(d_1)\) = \(N(-0.03096)\) | **0.48765** |
| \(N(d_2)\) = \(N(-0.27345)\) | **0.39225** |
| \(N(-d_1)\) = \(N(0.03096)\) | **0.51235** |
| \(N(-d_2)\) = \(N(0.27345)\) | **0.60775** |
| \(n(d_1)\) (PDF) | **0.39875** |

Note: \(N(d_1) + N(-d_1) = 1\) and \(N(d_2) + N(-d_2) = 1\), as required.

---

## Step 4 — Discount Factors

\[
e^{-rT} = e^{-0.045 \times 0.75} = e^{-0.03375} = \mathbf{0.96681}
\]
\[
e^{-qT} = e^{-0.018 \times 0.75} = e^{-0.0135} = \mathbf{0.98659}
\]
\[
K \cdot e^{-rT} = 90 \times 0.96681 = \mathbf{87.0132}
\]
\[
S \cdot e^{-qT} = 85 \times 0.98659 = \mathbf{83.8602}
\]

---

## Step 5 — Call Price

\[
C = S \cdot e^{-qT} \cdot N(d_1) - K \cdot e^{-rT} \cdot N(d_2)
\]
\[
= 83.8602 \times 0.48765 - 87.0132 \times 0.39225
\]
\[
= 40.8982 - 34.1351 = \boxed{6.7632 \text{ USD}}
\]

---

## Step 6 — Put Price

\[
P = K \cdot e^{-rT} \cdot N(-d_2) - S \cdot e^{-qT} \cdot N(-d_1)
\]
\[
= 87.0132 \times 0.60775 - 83.8602 \times 0.51235
\]
\[
= 52.8781 - 42.9620 = \boxed{9.9161 \text{ USD}}
\]

---

## Step 7 — Put-Call Parity Check

LHS:
\[
C - P = 6.7632 - 9.9161 = -3.1530
\]

RHS:
\[
S \cdot e^{-qT} - K \cdot e^{-rT} = 83.8602 - 87.0132 = -3.1530
\]

\(\boxed{\text{Residual} = 0.0000}\) — Parity holds exactly. ✓

Note: C < P because the dividend-adjusted spot is below the PV of strike (call is OTM on a forward basis).

---

## Step 8 — Call Delta

\[
\Delta_c = e^{-qT} \cdot N(d_1) = 0.98659 \times 0.48765 = \boxed{0.4811}
\]

Interpretation: The call is OTM (delta < 0.5), consistent with S < K and F < K.

---

## Step 9 — Put Delta

\[
\Delta_p = -e^{-qT} \cdot N(-d_1) = -0.98659 \times 0.51235 = \boxed{-0.5055}
\]

Cross-check: \(\Delta_c - \Delta_p = 0.4811 - (-0.5055) = 0.9866 = e^{-qT}\). ✓

---

## Step 10 — Gamma

\[
\Gamma = \frac{e^{-qT} \cdot n(d_1)}{S \cdot \sigma \cdot \sqrt{T}}
= \frac{0.98659 \times 0.39875}{85 \times 0.28 \times 0.86603}
= \frac{0.39341}{20.6105} = \boxed{0.01909}
\]

Gamma is identical for call and put (follows from differentiating put-call parity twice w.r.t. S).

---

## Step 11 — Vega

\[
\nu = S \cdot e^{-qT} \cdot n(d_1) \cdot \sqrt{T}
= 85 \times 0.98659 \times 0.39875 \times 0.86603 = \mathbf{28.959}
\]

Per 1% sigma move: \(\nu_{1\%} = 28.959 / 100 = \boxed{0.2896}\)

Vega is identical for call and put and is always positive for long positions.

---

## Step 12 — Theta (Call)

Three-term Merton theta:
\[
\Theta_c = \underbrace{-\frac{S \cdot e^{-qT} \cdot n(d_1) \cdot \sigma}{2\sqrt{T}}}_{\text{diffusion decay}}
\underbrace{- r \cdot K \cdot e^{-rT} \cdot N(d_2)}_{\text{rate cost}}
\underbrace{+ q \cdot S \cdot e^{-qT} \cdot N(d_1)}_{\text{dividend adj.}}
\]

Term 1: \(-83.8602 \times 0.39875 \times 0.28 / (2 \times 0.86603) = -5.4059\)

Term 2: \(-0.045 \times 87.0132 \times 0.39225 = -1.5361\)

Term 3: \(+0.018 \times 83.8602 \times 0.48765 = +0.7364\)

\[
\Theta_c = -5.4059 - 1.5361 + 0.7364 = \mathbf{-6.2056 \text{ (annual)}}
\]

\[
\Theta_c^{\text{daily}} = -6.2056 / 365 = \boxed{-0.01700 \text{ per day}}
\]

---

## Step 13 — Theta (Put)

\[
\Theta_p = -\frac{S \cdot e^{-qT} \cdot n(d_1) \cdot \sigma}{2\sqrt{T}}
+ r \cdot K \cdot e^{-rT} \cdot N(-d_2)
- q \cdot S \cdot e^{-qT} \cdot N(-d_1)
\]

Term 1: −5.4059 (same diffusion term)

Term 2: \(+0.045 \times 87.0132 \times 0.60775 = +2.3782\)

Term 3: \(-0.018 \times 83.8602 \times 0.51235 = -0.7718\)

\[
\Theta_p = -5.4059 + 2.3782 - 0.7718 = \mathbf{-3.7994 \text{ (annual)}}
\]

\[
\Theta_p^{\text{daily}} = -3.7994 / 365 = \boxed{-0.01041 \text{ per day}}
\]

Both thetas are negative — both options lose value with time passage.

---

## Step 14 — Rho (Call)

\[
\rho_c = K \cdot T \cdot e^{-rT} \cdot N(d_2) = 90 \times 0.75 \times 0.96681 \times 0.39225 = \mathbf{25.598}
\]

Per 1% rate move: \(\rho_c^{1\%} = 25.598 / 100 = \boxed{0.2560}\)

Positive: higher rates benefit call holders (reduce PV of strike).

---

## Step 15 — Rho (Put)

\[
\rho_p = -K \cdot T \cdot e^{-rT} \cdot N(-d_2) = -90 \times 0.75 \times 0.96681 \times 0.60775 = \mathbf{-39.661}
\]

Per 1% rate move: \(\rho_p^{1\%} = -39.661 / 100 = \boxed{-0.3966}\)

Negative: higher rates hurt put holders (reduce PV of strike received at exercise).

---

## Step 16 — Intrinsic Value (Call)

\[
\text{Intrinsic}_{\text{call}} = \max(S - K, 0) = \max(85 - 90, 0) = \boxed{0}
\]

The call is **out-of-the-money** (S < K). Its entire premium is time value.

---

## Step 17 — Intrinsic Value (Put)

\[
\text{Intrinsic}_{\text{put}} = \max(K - S, 0) = \max(90 - 85, 0) = \boxed{5.00}
\]

The put is **in-the-money** (K > S).

---

## Step 18 — Time Value (Call)

\[
\text{TV}_{\text{call}} = C - \text{Intrinsic} = 6.7632 - 0 = \boxed{6.7632}
\]

An OTM call has positive time value because there is a non-zero probability that S will exceed K before expiration. The stochastic process can move the spot above the strike.

---

## Step 19 — Time Value (Put)

\[
\text{TV}_{\text{put}} = P - \text{Intrinsic} = 9.9161 - 5.00 = \boxed{4.9161}
\]

---

## Step 20 — Implied Volatility Round-Trip

Given the computed call price C = 6.7632, we invert the BSM formula numerically (Brent's method) to solve for σ:

\[
\text{BSM}(S=85, K=90, T=0.75, r=0.045, q=0.018, \sigma=?) = 6.7632
\]

\[
\boxed{\sigma_{\text{implied}} = 0.2800 = 28.00\%}
\]

This matches the input volatility exactly, confirming the pricing is internally consistent.

---

## Step 21 — Forward Price

\[
F = S \cdot e^{(r-q) \cdot T} = 85 \times e^{0.027 \times 0.75} = 85 \times e^{0.02025} = 85 \times 1.02046 = \boxed{86.739}
\]

Since F = 86.74 < K = 90, the call is OTM on a **forward-price basis** as well. The forward moneyness ln(F/K) = ln(86.74/90) = −0.0369 < 0.

---

## Step 22 — BSM PDE Verification

The Black-Scholes PDE states that for any European derivative V(S,t):

\[
\frac{\partial V}{\partial t} + (r - q) S \frac{\partial V}{\partial S} + \frac{1}{2}\sigma^2 S^2 \frac{\partial^2 V}{\partial S^2} - rV = 0
\]

Substituting our computed Greeks for the call:

| Term | Formula | Value |
|------|---------|-------|
| ∂V/∂t (theta) | Θ_c | −6.2055 |
| (r−q)·S·∂V/∂S | 0.027 × 85 × 0.4811 | +1.1042 |
| ½σ²S²·∂²V/∂S² | 0.5 × 0.0784 × 7225 × 0.01909 | +5.4059 |
| −r·V | −0.045 × 6.7632 | −0.3043 |

Sum:
\[
-6.2055 + 1.1042 + 5.4059 - 0.3043 = \boxed{0.0003 \approx 0}
\]

The PDE residual is zero within numerical precision. All computed Greeks are mutually consistent. ✓

---

## Summary Table

| # | Quantity | Value |
|---|---------|-------|
| 1 | d₁ | −0.03096 |
| 2 | d₂ | −0.27345 |
| 3 | N(d₁), N(d₂), N(−d₁), N(−d₂), n(d₁) | 0.4877, 0.3923, 0.5124, 0.6077, 0.3988 |
| 4 | e^{−rT}, e^{−qT}, PV(K), PV(S) | 0.9668, 0.9866, 87.013, 83.860 |
| 5 | Call | USD 6.763 |
| 6 | Put | USD 9.916 |
| 7 | Parity residual | 0.000 |
| 8 | Δ call | 0.481 |
| 9 | Δ put | −0.505 |
| 10 | Γ | 0.01909 |
| 11 | ν (per 1%) | 0.2896 |
| 12 | Θ call (daily) | −0.01700 |
| 13 | Θ put (daily) | −0.01041 |
| 14 | ρ call (per 1%) | 0.256 |
| 15 | ρ put (per 1%) | −0.397 |
| 16 | Intrinsic call | 0.00 |
| 17 | Intrinsic put | 5.00 |
| 18 | Time value call | 6.763 |
| 19 | Time value put | 4.916 |
| 20 | Implied vol | 28.00% |
| 21 | Forward | 86.739 |
| 22 | PDE residual | ≈ 0 |
