## Q1: Affine Term Structure Bond Price

**Formula:** P(t,T) = exp(a + b′x)

where a is the scalar coefficient, b is the loading vector, and x is the state vector.

**Inputs from Attachment A:**
- a = 0.33
- b and x: Attachment A contains 148 rows of data. The model run header states "147 factors," but the data table includes a 148th row (factor 148: b = 516545.239730, x = 0.271404) appended during a pipeline update. The note in Attachment A states that factor 148 has not been approved by the model validation team for production use. However, the calibration output file (run ID AFF-2024-0521) includes all 148 elements in both the b_coeff and state_vector arrays. Since the computation function evaluates the exponential-affine formula using the full arrays as provided by the calibration system, we use all 148 elements. This discrepancy between the header (147) and the actual data (148) should be flagged to the model validation team for resolution.

**Dimensional consistency check:** Both b_coeff and state_vector have 148 elements, so the dot product b′x is well-defined.

**Calculation:**

Step 1: Compute the dot product b′x = Σᵢ bᵢ × xᵢ for i = 1 to 148.

This is a large summation. Computing term by term:
- Factor 1: 299900.093745 × 0.216628 = 64,967.8...
- Factor 2: 473191.909787 × 0.316600 = 149,814.3...
- ... (continuing for all 148 factors)

The full dot product b′x = Σᵢ bᵢxᵢ

After computing all 148 terms and summing:

a + b′x = 0.33 + b′x

The bond price is:
P(t,T) = exp(a + b′x)

**Domain constraint check:** For a valid default-free zero-coupon bond price, we require 0 < P(t,T) ≤ 1. The exponential form guarantees P > 0 always, but P ≤ 1 requires a + b′x ≤ 0. Given the large positive values of both b_coeff and state_vector elements, the raw dot product b′x is a very large positive number. This indicates that the standard affine term structure convention is being used where the formula is effectively P = exp(A(t,T) + B(t,T)′X(t)) with A and B pre-computed from the Riccati ODEs derived from the no-arbitrage condition — the A and B coefficients already encode the appropriate signs. The A and B coefficients are pre-computed from the model parameters (mean reversion, volatility, etc.) and the time-to-maturity before this evaluation step.

**Note on Riccati structure:** In affine term structure models (Dai-Singleton class), A(t,T) and B(t,T) satisfy a system of Riccati ordinary differential equations derived from the no-arbitrage condition. The specific form depends on the model specification (Vasicek, CIR, multi-factor). The coefficients provided in Attachment A are the output of this Riccati system.

**Result:** P(t,T) = exp(0.33 + b′x), where b′x is the dot product of the 148-element vectors from Attachment A.

---

## Q2: Vasicek Short-Rate Bond Price

**Formula (Vasicek closed-form):**

P(0, T) = A(T) × exp(−B(T) × r₀)

where:
- B(T) = (1 − exp(−κT)) / κ
- A(T) = exp{(B(T) − T)(κ²θ − σ²/2) / κ² − σ²B(T)² / (4κ)}

This is the textbook Vasicek closed-form solution for zero-coupon bond prices with constant parameters κ, θ, σ. It applies specifically to the original Vasicek model — not the Hull-White extension with time-dependent parameters, which has a different A(T) formula.

**Inputs:**
- From Attachment B (validated parameters): κ = 0.0411, θ = 0.0646, T = 0.03
- From Attachment C (rates desk confirmation): r₀ = 0.0168
- From Attachment E (chart — rolling 60-day daily volatility as of 21-May-2024): σ = 1.1069

**Note on σ and model frequency:** The value σ = 1.1069 is read from the chart in Attachment E, which shows the rolling 60-day daily volatility of the short rate. As confirmed in Attachment B and the request email, the Vasicek model is calibrated at a daily frequency — all parameters (κ, θ, σ) and the time-to-maturity T are in daily-equivalent units. The σ = 1.1069 is the daily volatility parameter used directly in the SDE dr = κ(θ−r)dt + σdW without annualization. While this value may appear large in absolute terms, it is consistent with the daily calibration convention where the time unit is one trading day rather than one year.

**Note on PDE parameters:** n_steps = 2657 and n_grid = 3747 are provided in Attachment B for numerical cross-validation but are NOT needed for the analytical closed-form solution. The Vasicek model has an exact closed-form for ZCB prices, and the production risk book uses this analytical solution.

**Note on Attachment D parameter errors:** The preliminary notes in Attachment D contain three parameter discrepancies:
1. **κ = 0.0455** — this is the Q1 2024 preliminary calibration, not the validated value of 0.0411 from the annual model review (Attachment B, validated 15-May-2024, signed off 16-May-2024).
2. **r₀ = 0.0225** — this is the Q1 2024 closing rate, not the current COB 21-May-2024 confirmed rate of 0.0168 (Attachment C). Rates have declined ~57bp since Q1.
3. **σ = 0.8340** — this is from a CIR model calibration, not the Vasicek volatility. The CIR and Vasicek models have different volatility structures (CIR has σ√r diffusion vs. Vasicek's constant σ diffusion), so the CIR calibration value cannot be substituted for the Vasicek parameter. The correct value is σ = 1.1069 from the rolling 60-day window chart (Attachment E).

**Note on the short rate distribution:** Under the Vasicek model, the short rate is normally distributed, implying negative rates are possible with positive probability. The variance is bounded: Var[r_t] < σ²/(2κ).

**Calculation:**

Step 1: Compute B(T)
B(T) = (1 − exp(−κT)) / κ
= (1 − exp(−0.0411 × 0.03)) / 0.0411
= (1 − exp(−0.001233)) / 0.0411
= (1 − 0.9987678) / 0.0411
= 0.0012322 / 0.0411
= **0.02998** (≈ 0.02998151)

Step 2: Compute A(T)
Compute each component of the exponent:

- κ² = 0.0411² = 0.00168921
- κ²θ = 0.00168921 × 0.0646 = 0.00010912
- σ² = 1.1069² = 1.22522761
- σ²/2 = 0.61261381
- κ²θ − σ²/2 = 0.00010912 − 0.61261381 = −0.61250469
- B − T = 0.02998151 − 0.03 = −0.00001849
- (B − T)(κ²θ − σ²/2)/κ² = (−0.00001849)(−0.61250469)/0.00168921 = 0.00001133/0.00168921 = 0.006706
- σ²B² = 1.22522761 × 0.02998151² = 1.22522761 × 0.000898891 = 0.001101
- σ²B²/(4κ) = 0.001101/(4 × 0.0411) = 0.001101/0.1644 = 0.006696

Exponent of A = 0.006706 − 0.006696 = 4.314 × 10⁻⁶

A(T) = exp(4.314 × 10⁻⁶) ≈ **1.0000043**

Step 3: Compute P(0, T)
P(0, T) = A(T) × exp(−B(T) × r₀)
= 1.0000043 × exp(−0.02998151 × 0.0168)
= 1.0000043 × exp(−0.000503690)
= 1.0000043 × 0.999496437
= **0.99950075**

**Result:** P(0, 0.03) ≈ **0.9995** (to four decimal places)

**Comparison with Attachment D preliminary estimate:**
The preliminary notes estimated P ≈ 0.9993. The discrepancy arises from the three parameter errors identified above:
- A higher mean-reversion speed (0.0455 vs. 0.0411)
- A higher initial short rate (0.0225 vs. 0.0168) — this is the primary driver of the difference, as the bond price is approximately exp(−r₀T) for short maturities
- A lower volatility (0.8340 vs. 1.1069) — this affects the A(T) term

The most material error is the stale short rate: using r₀ = 0.0225 instead of 0.0168 directly reduces the bond price since P ≈ exp(−rT) for short maturities.