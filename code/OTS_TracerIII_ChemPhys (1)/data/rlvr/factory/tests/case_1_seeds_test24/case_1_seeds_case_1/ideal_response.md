## Q1: Black's Model — Payer Swaption Premium (KRW per unit notional)

**Model:** Black's European swaption pricing formula for a payer swaption:

Payer Premium = PV_Annuity × [S × N(d₁) − K × N(d₂)]

where:
- d₁ = [ln(S/K) + ½σ²T] / (σ√T)
- d₂ = d₁ − σ√T
- S = forward swap rate
- K = strike rate
- σ = lognormal implied volatility
- T = time to expiry
- PV_Annuity = present value of the annuity (swap fixed-leg)
- N(·) = standard normal CDF

**Input extraction and source selection:**

| Parameter | Value | Source | Notes |
|---|---|---|---|
| Forward swap rate (S) | 18.67% = 0.1867 | Exhibit B data table — 5Y underlying tenor, Forward Swap Rate column | Read from the 5Y row |
| Strike rate (K) | 24.25% = 0.2425 | Exhibit C — ISDA confirmed strike (04-Jan-2024) | The indicative strike of 22.80% from the trade date is stale and superseded by the confirmed value |
| Lognormal implied vol (σ) | 3.11% = 0.0311 | Exhibit B data table — 5Y underlying tenor, Lognormal Implied Vol column | **Critical:** J. Park's email (Exhibit E) and the compliance memo (Exhibit F) both cite ~58.2 bps normal volatility. However, Black's swaption model requires **lognormal** (proportional) volatility, not normal (absolute) volatility. The data table in Exhibit B explicitly labels its column as "Lognormal Implied Vol." The correct input is 3.11%, not 0.00582. |
| Time to expiry (T) | 1.76 years | Exhibit C / Exhibit D — Position 1 | |
| PV Annuity | 5.42 | Exhibit A — 5Y tenor row | The underlying swap is 5 years |
| Option type | Payer | Exhibit C — Position 1 | |

**Stressor notes:**
- Position 2 (the 2Y3M × 7Y receiver swaption, HMC-SW-2025-0031) is a different instrument and is not relevant to this question.
- The Bermudan exercise and ISDA fallback provisions in Exhibit F are irrelevant — this is a European swaption.
- Both swap_rate (0.1867) and strike_rate (0.2425) are strictly positive, so ln(S/K) is defined.

**Step 1: Compute √T**

√T = √1.76 = 1.32665 (to 5 decimal places)

**Step 2: Compute d₁**

d₁ = [ln(S/K) + ½σ²T] / (σ√T)

ln(S/K) = ln(0.1867 / 0.2425) = ln(0.76990) = −0.26143

½σ²T = 0.5 × (0.0311)² × 1.76 = 0.5 × 0.000967 × 1.76 = 0.000851

Numerator = −0.26143 + 0.000851 = −0.26058

Denominator = 0.0311 × 1.32665 = 0.04126

d₁ = −0.26058 / 0.04126 = **−6.3174**

**Step 3: Compute d₂**

d₂ = d₁ − σ√T = −6.3174 − 0.04126 = **−6.3586**

**Step 4: Evaluate N(d₁) and N(d₂)**

Both d₁ and d₂ are extremely negative (around −6.3). The standard normal CDF at these values is essentially zero:

N(−6.3174) ≈ 1.34 × 10⁻¹⁰
N(−6.3586) ≈ 1.03 × 10⁻¹⁰

**Step 5: Compute payer swaption premium**

Premium = PV_Annuity × [S × N(d₁) − K × N(d₂)]
= 5.42 × [0.1867 × 1.34 × 10⁻¹⁰ − 0.2425 × 1.03 × 10⁻¹⁰]
= 5.42 × [2.50 × 10⁻¹¹ − 2.50 × 10⁻¹¹]
≈ 5.42 × 1.54 × 10⁻¹³

**Premium ≈ 8.35 × 10⁻¹³ KRW per unit notional**

This is effectively zero. The swaption is extremely deep out-of-the-money: the forward swap rate (18.67%) is far below the strike (24.25%), and the lognormal volatility (3.11%) is very low, giving virtually no probability that the forward rate will exceed the strike by expiry.

**Result: Payer swaption premium = 8.346 × 10⁻¹³ KRW per unit notional**

---

## Q2: FX Conversion — KRW to SGD

**FX Rate Determination:**

From Exhibit G, the SGD/KRW spot rate is 1,087.00 KRW per 1 SGD. The inverse gives 1 KRW = 1/1,087 ≈ 0.00092 SGD per KRW.

**Conversion:**

Premium in SGD = Premium in KRW × FX rate (SGD per KRW)
= 8.346 × 10⁻¹³ × 0.00092
= 7.68 × 10⁻¹⁶ SGD per unit notional

Rounding to a practical precision: **≈ 0.0000 SGD per unit notional** (effectively zero).

**Result: Payer swaption premium = 0.00 SGD per unit notional**

The swaption is so deeply out-of-the-money that its fair value is negligible in any currency. The FX conversion does not change this economic conclusion.

---

## Methodology Notes

1. **Volatility convention:** Black's swaption formula assumes the forward swap rate follows a lognormal process. The volatility input must be lognormal (proportional), not normal (absolute/basis point). The 58.2 bps normal vol cited by J. Park and the compliance memo is the wrong input type for this model. The lognormal vol of 3.11% from the Bloomberg VCUB surface (Exhibit B data table) is the correct input.

2. **Strike selection:** The confirmed ISDA strike of 24.25% supersedes the indicative strike of 22.80% from the trade date.

3. **European exercise:** Black's model is valid for European-style swaptions only. The Bermudan provisions in the compliance memo apply to other positions, not this one.

4. **Payer-receiver parity check:** Payer − Receiver = PV_Annuity × (S − K) = 5.42 × (0.1867 − 0.2425) = 5.42 × (−0.0558) = −0.3024. Since S < K, the payer is worth less than the receiver, consistent with our near-zero payer premium.