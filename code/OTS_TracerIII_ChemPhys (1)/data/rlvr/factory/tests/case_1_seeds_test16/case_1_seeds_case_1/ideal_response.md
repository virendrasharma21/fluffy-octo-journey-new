## Q1: European Receiver Swaption Pricing — Black's Model

### (a) Input Parameter Identification

| Parameter | Value | Source | Rationale |
|-----------|-------|--------|-----------|
| Forward Swap Rate (S₀) | 5.24% = 0.0524 | Exhibit B — confirmed COB 09-May-2026 | The 5.80% figure in Exhibit B is labeled "Prior session indicative — do NOT use for marks." Exhibit E also cites 5.80% but is from the Q1 2026 calibration (31-Mar-2026), which is stale. |
| Strike Rate (K) | 24.97% = 0.2497 | Exhibit C — Term Sheet | The term sheet is the definitive trade document. |
| Swaption Implied Volatility (σ) | 4.37% = 0.0437 | Exhibit B — confirmed COB 09-May-2026 | The 20.80% in Exhibit B is labeled "STALE" from Q1 risk system calibration. Exhibit E also cites 20.80% from the same stale source. |
| Time to Expiry (T) | 22.71 years | Exhibit D — Trade Lifecycle | Computed as ACT/365 from valuation date to expiry. |
| PV Annuity Factor (A₀) | 45.27 | Exhibit A — confirmed by rates desk COB 09-May-2026 | Exhibit A explicitly notes the Q1 risk system value of 42.50 is outdated. |
| Option Type | Receiver | Exhibit C — Term Sheet | The term sheet specifies "Receiver Swaption." Jason's note (Exhibit F) incorrectly priced a payer swaption. |

### (b) Compute d₁ and d₂

Black's model for swaptions:

d₁ = [ln(S₀ / K) + (σ² / 2) × T] / (σ × √T)

d₂ = d₁ − σ × √T

**Step 1: ln(S₀ / K)**

S₀ / K = 0.0524 / 0.2497 = 0.20985

ln(0.20985) = −1.56106

**Step 2: σ² / 2 × T**

σ² = (0.0437)² = 0.001910

σ² / 2 = 0.000955

(σ² / 2) × T = 0.000955 × 22.71 = 0.021688

**Step 3: σ × √T**

√T = √22.71 = 4.76551

σ × √T = 0.0437 × 4.76551 = 0.20825

**Step 4: d₁**

d₁ = (−1.56106 + 0.021688) / 0.20825

d₁ = −1.53937 / 0.20825

d₁ = −7.39213

**Step 5: d₂**

d₂ = −7.39213 − 0.20825 = −7.60038

### (c) Receiver Swaption Premium

For a **receiver swaption**, Black's formula is:

Price = A₀ × [K × N(−d₂) − S₀ × N(−d₁)]

**Step 6: Evaluate N(−d₁) and N(−d₂)**

Since d₁ = −7.3921 and d₂ = −7.6004, both are extremely negative.

−d₁ = 7.3921 → N(7.3921) ≈ 1.0000 (effectively 1)

−d₂ = 7.6004 → N(7.6004) ≈ 1.0000 (effectively 1)

For values this far into the tail of the standard normal distribution, N(x) for x > 6 is indistinguishable from 1.0 to many decimal places.

N(−d₂) ≈ 1.0000

N(−d₁) ≈ 1.0000

**Step 7: Compute the price**

Price = 45.27 × [0.2497 × 1.0000 − 0.0524 × 1.0000]

Price = 45.27 × [0.2497 − 0.0524]

Price = 45.27 × 0.1973

Price = **8.9318** (per unit of notional)

**Result: Receiver Swaption Premium = 8.9318 per unit of notional**

This makes intuitive sense: the strike rate (24.97%) is far above the current forward swap rate (5.24%), so the receiver swaption is deep in-the-money. The holder has the right to receive 24.97% fixed — far above the market rate — making the option extremely valuable. The price is approximately A₀ × (K − S₀), which is the intrinsic value of a deep ITM receiver swaption.

### (d) Reconciliation Against Jason Park's Preliminary Note

Jason's note (Exhibit F) arrived at **$1.42**. My independent valuation produces **$8.9318**. The discrepancies arise from **four distinct errors** in Jason's work:

| Error | Jason's Input | Correct Input | Source of Error |
|-------|--------------|---------------|----------------|
| Option type | Payer swaption | Receiver swaption | Jason used the payer formula: A₀ × [S₀ × N(d₁) − K × N(d₂)]. The term sheet (Exhibit C) clearly specifies a receiver swaption. |
| Forward swap rate | 5.80% | 5.24% | Jason used the stale Q1 risk system value from Exhibit E instead of the confirmed COB rate from Exhibit B. |
| Implied volatility | 20.80% | 4.37% | Same stale source — Q1 calibration instead of confirmed COB data. |
| PV annuity factor | 42.50 | 45.27 | Q1 risk system annuity vs. the confirmed rates desk figure in Exhibit A. |

**On the historical volatility chart (Chart 1):** The chart shows 30Y swaption implied volatility over the past 24 months. The chart displays a spike in implied vol to approximately 20–21% during Q1 2026, which is consistent with the Q1 calibration value of 20.80% cited in Exhibit E. However, the chart also shows that implied vol has since collapsed to approximately 4–5% by May 2026, consistent with the confirmed COB value of 4.37% in Exhibit B. The chart therefore **supports** the confirmed market data — the 20.80% was a temporary spike during the Q1 rate uncertainty, and current conditions reflect much lower implied volatility. Using the Q1 calibration value would be inappropriate for a current mark.

**Methodology notes:**
- Black's swaption formula assumes the forward swap rate follows a lognormal process under the annuity measure — this is the standard market convention for European swaptions.
- The formula is valid for European exercise only. The term sheet confirms European exercise style.
- Payer-receiver parity holds: Payer − Receiver = A₀ × (S₀ − K). Since S₀ < K, the payer is worth less than the receiver, consistent with our deep ITM receiver result.
- The CVA charge referenced in Exhibit G (32 bps per annum) is explicitly excluded from mid-market pricing per the compliance memo and is not part of this valuation.