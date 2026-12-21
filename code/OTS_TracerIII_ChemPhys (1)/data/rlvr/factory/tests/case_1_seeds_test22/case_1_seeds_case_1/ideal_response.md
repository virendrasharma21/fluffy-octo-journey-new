## Receiver Swaption Price — HCM-2026-042

### Step 1: Extract Inputs

From the exhibits, I identify the following inputs for Black's swaption pricing model:

- **Forward swap rate (S):** From the forward swap rate table in Exhibit B, the forward swap rate at the 24.47-year tenor is **12.89%** (0.1289). Note: the 25-year par swap rate of 13.15% is also visible in the table but is not the correct input — we need the forward rate at exactly 24.47 years.
- **Strike rate (K):** From Exhibit C (Trade Ref HCM-2026-042, receiver swaption): **17.54%** (0.1754)
- **Volatility (σ):** From the broker confirmation in Exhibit B (Woori Securities, dated 23-May-2026): **195 basis points = 1.95%** (0.0195). Note: Exhibit E contains an internal Q1 2026 estimate of 22.50% for the 24–25Y tenor, but this is from 28-Mar-2026 and is stale. The current broker-confirmed figure of 1.95% supersedes it.
- **Time to expiry (T):** From Exhibit D: **24.47 years**
- **PV of annuity factor (A):** From Exhibit A at the 24.47-year tenor: **4.94**
- **Option type:** Receiver (from Exhibit C, Trade Ref HCM-2026-042)

### Step 2: Compute √T

√T = √24.47 = **4.9467** (to 4 decimal places)

### Step 3: Compute d₁

For Black's model:

d₁ = [ln(S/K) + (σ²/2) × T] / (σ × √T)

Substituting:

- ln(S/K) = ln(0.1289 / 0.1754) = ln(0.73489) = −0.30793
- σ² / 2 = (0.0195)² / 2 = 0.00038025 / 2 = 0.000190125
- (σ²/2) × T = 0.000190125 × 24.47 = 0.004652
- Numerator = −0.30793 + 0.004652 = −0.30328
- Denominator = σ × √T = 0.0195 × 4.9467 = 0.096461

d₁ = −0.30328 / 0.096461 = **−3.1451**

### Step 4: Compute d₂

d₂ = d₁ − σ × √T = −3.1451 − 0.096461 = **−3.2416**

### Step 5: Compute N(−d₁) and N(−d₂)

Since this is a **receiver** swaption, the formula is:

Price = A × [K × N(−d₂) − S × N(−d₁)]

We need:
- N(−d₁) = N(3.1451). For d = 3.1451, N(3.1451) ≈ 0.99917
- N(−d₂) = N(3.2416). For d = 3.2416, N(3.2416) ≈ 0.99941

### Step 6: Compute the Receiver Swaption Price

Price = A × [K × N(−d₂) − S × N(−d₁)]
      = 4.94 × [0.1754 × 0.99941 − 0.1289 × 0.99917]
      = 4.94 × [0.17530 − 0.12879]
      = 4.94 × 0.04651
      = **0.22972** (per unit notional)

### Result

The fair value of the receiver swaption (HCM-2026-042) under Black's model is approximately **0.2297 per unit notional**.

### Notes on Data Selection

1. **Volatility:** I used the broker-confirmed market-implied vol of 1.95% (195 bps) from Woori Securities dated 23-May-2026, not the internal Q1 2026 estimate of 22.50% from Exhibit E (dated 28-Mar-2026). The internal estimate is nearly two months stale and reflects a fundamentally different volatility regime. The broker confirmation is the current market mid.

2. **Forward swap rate:** I read 12.89% from the table at the 24.47-year point. The nearby 25-year par swap rate of 13.15% is a different quantity and was not used.

3. **Option type:** The trade blotter (Exhibit C) contains both a payer swaption (HCM-2026-041, strike 14.20%) and the target receiver swaption (HCM-2026-042, strike 17.54%). I used the receiver parameters.

4. **FX rates (Exhibit F):** Not applicable to this pricing — all parameters are in KRW rate space. The EUR/KRW rates would only be relevant for cross-currency exposure reporting, not for the swaption valuation itself.

5. **Exercise style:** The confirmation (Exhibit D) specifies European exercise, which is consistent with the application of Black's model. Black's formula is valid only for European-style swaptions.

6. **Payer-receiver parity check:** Payer − Receiver = A × (S − K) = 4.94 × (0.1289 − 0.1754) = 4.94 × (−0.0465) = −0.22971. This means Payer = Receiver − 0.22971, which is consistent with the receiver being deep in-the-money (K >> S) and the payer being nearly worthless.
