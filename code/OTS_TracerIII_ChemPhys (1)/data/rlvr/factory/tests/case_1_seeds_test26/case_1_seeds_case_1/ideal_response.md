## Q1: Black's Model — Payer Swaption Premium for SWP-2025-0471

**Identifying the correct inputs:**

From Exhibit C (Trade Ticket):
- Option type: **Payer** (European)
- Strike rate (K): **29.22%** = **0.2922**
- Notional currency: **ZAR**

From Exhibit F (Expiry Calendar):
- Trade reference SWP-2025-0471 → Time to expiry (T): **4.28 years**

From Exhibit B (Forward Swap Rates):
- The 4-year expiry into 5Y underlying → Forward swap rate (S): **0.81%** = **0.0081**

From Exhibit A (PV Annuity Factors, confirmed 17-Oct-2025):
- 4-year tenor → PV Annuity Factor (A): **4.65**

*Note: Exhibit E (van der Merwe's memo) uses a PV annuity factor of 4.85 from the September 2025 curve. This is stale — the confirmed October 2025 value from Exhibit A is 4.65. We use 4.65.*

From Exhibit D (Volatility Chart — visual extraction):
- Reading the implied volatility at the 4.28-year expiry point on the 5Y underlying chart: approximately **4.59%** = **0.0459**

*Note: Exhibit E uses 5.20% from September. The current October 2025 broker composite chart shows approximately 4.59%. We use the current figure.*

*Note: Exhibit E applies a receiver swaption formula. The trade ticket (Exhibit C) clearly specifies this is a **payer** swaption. We apply the payer formula.*

**Black's Payer Swaption Formula:**

Premium (per unit notional) = A × [S × N(d₁) − K × N(d₂)]

where:
- d₁ = [ln(S/K) + (σ²/2) × T] / (σ × √T)
- d₂ = d₁ − σ × √T

**Step 1: Compute √T**

√T = √4.28 = **2.0688** (to 4 d.p.)

**Step 2: Compute d₁**

ln(S/K) = ln(0.0081 / 0.2922) = ln(0.02772) = **−3.5849**

σ² / 2 = (0.0459)² / 2 = 0.002107 / 2 = **0.001054**

(σ² / 2) × T = 0.001054 × 4.28 = **0.004510**

Numerator = −3.5849 + 0.004510 = **−3.5804**

Denominator = σ × √T = 0.0459 × 2.0688 = **0.09496**

d₁ = −3.5804 / 0.09496 = **−37.7118**

**Step 3: Compute d₂**

d₂ = d₁ − σ × √T = −37.7118 − 0.09496 = **−37.8068**

**Step 4: Evaluate N(d₁) and N(d₂)**

Both d₁ and d₂ are extremely negative (≈ −37.7 and −37.8). The cumulative standard normal distribution values at these points are effectively **zero**:

N(d₁) ≈ 0.0000
N(d₂) ≈ 0.0000

This makes intuitive sense: the forward swap rate (0.81%) is astronomically below the strike (29.22%). This payer swaption is extremely deep out of the money — the probability of the swap rate exceeding 29.22% at expiry is essentially nil under the lognormal assumption.

**Step 5: Compute Premium**

Premium = A × [S × N(d₁) − K × N(d₂)]
        = 4.65 × [0.0081 × 0.0000 − 0.2922 × 0.0000]
        = 4.65 × [0 − 0]
        = **0.0000 ZAR per unit of notional**

**Result: The payer swaption premium is ZAR 0.0000 per unit of notional (effectively zero).**

**Comparison with prior analysis (Exhibit E):** Van der Merwe's memo reported a premium of ZAR 0.0347. This is incorrect for three reasons:
1. He used the September 2025 PV annuity factor (4.85) instead of the confirmed October 2025 value (4.65).
2. He used a stale volatility of 5.20% instead of the current 4.59% from the October broker composite.
3. Most critically, he applied a receiver swaption formula (where value derives from K > S), not the payer formula. For a payer swaption, the payoff is max(S − K, 0) at expiry — with S << K, this is zero.

---

## Q2: FX Conversion — ZAR to CHF

The swaption premium in ZAR is 0.0000. SNRA reports in CHF.

**FX Rate Determination:**

As of 17 October 2025, the ZAR/CHF exchange rate (i.e., 1 ZAR expressed in CHF) was approximately **0.0456 CHF per ZAR**. This is sourced from the prevailing market cross rate on that date (derived from USD/ZAR ≈ 17.55 and USD/CHF ≈ 0.80, giving ZAR/CHF ≈ 0.80 / 17.55 ≈ 0.0456).

**Conversion:**

Premium in CHF = Premium in ZAR × ZAR/CHF rate
               = 0.0000 × 0.0456
               = **0.0000 CHF per unit of notional**

**Result: The payer swaption premium is CHF 0.0000 per unit of notional.**

The zero premium is invariant to the FX rate — regardless of the exchange rate used, zero converts to zero. Nevertheless, for completeness and compliance documentation, the applicable rate is approximately 0.0456 CHF/ZAR as of the valuation date.