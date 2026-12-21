## Q1: Break-Even Inflation

**Formula:** BEI = Nominal Yield − Real Yield

**Input Selection:** The draft report mentions a nominal yield of 18.33%, but the confirmed bond analytics (Attachment A, stamped COB 17-Feb-2026 and confirmed by J. Nakamura) show 17.33%. The confirmed figure supersedes the draft. Real yield is 13.44% in both sources.

**Inputs:**
- Nominal Yield: 0.1733 (from confirmed Attachment A)
- Real Yield: 0.1344 (from confirmed Attachment A)

**Calculation:**
BEI = 0.1733 − 0.1344 = **0.0389** (3.89%)

**Note:** This is the linear (additive) approximation of Fisher's equation. The exact multiplicative relation would give (1.1733)/(1.1344) − 1 ≈ 0.03429, which differs by the cross-product term. Both yields are for the same issuer and same maturity, ensuring the BEI reflects inflation expectations and the inflation risk premium rather than credit or liquidity differences. The BEI also includes an inflation risk premium and is affected by the TIPS liquidity discount relative to nominal Treasuries.

---

## Q2: Spread Duration

**Formula:** Spread Duration = (P_down − P_up) / (2 × P₀ × Δs)

**Input Selection:** All values from confirmed Attachment A.

**Inputs:**
- P₀ (Base Price): 174.55
- P_up (Price at Spread + Δs): 41.00
- P_down (Price at Spread − Δs): 268.63
- Δs (Spread Shift): 76 bps = 0.0076

**Calculation:**
Spread Duration = (268.63 − 41.00) / (2 × 174.55 × 0.0076)
= 227.63 / (2 × 1.32658)
= 227.63 / 2.65316
= **85.7958**

**Note:** Marcus used the formula without the factor of 2 in the denominator, obtaining 42.90. The correct spread duration formula for a central difference approximation requires dividing by 2 × P₀ × Δs.

---

## Q3: Duration Times Spread (DTS)

**Formula:** DTS = Spread × Spread Duration

**Input Selection:** The Z-spread (3307 bps = 0.3307) is the appropriate spread for DTS, as DTS measures credit risk exposure using the zero-volatility spread. Spread duration is from Q2.

**Inputs:**
- Spread (Z-spread): 0.3307 (from Attachment A)
- Spread Duration: 85.7958 (from Q2)

**Calculation:**
DTS = 0.3307 × 85.7958 = **28.3727**

**Note:** DTS assumes proportional spread changes: ΔP/P ≈ −SD × (Δs/s) × s = −DTS × (Δs/s). This makes DTS a measure of systematic credit risk exposure, and it is most useful for corporate bonds where spread risk is the dominant factor. Empirical evidence suggests wider-spread bonds tend to have larger absolute spread changes, making DTS a better predictor of excess return volatility than spread duration alone.

---

## Q4: CDS Premium Leg Present Value

**Formula:** Premium Leg PV = spread × Σᵢ [accrual_fraction_i × survival_prob_i × discount_factor_i]

**Input Selection:** The contractual CDS spread is 1687 bps = 0.1687 (OAS, from Attachment A and confirmed in the schedule description). The 51-period schedule data is from Attachment B.

**Inputs:**
- Spread: 0.1687
- Accrual fractions, survival probabilities, and discount factors: 51 values each from Attachment B

**Calculation:**

First compute the risky annuity (sum of accrual_fraction × survival_prob × discount_factor for each period):

Σᵢ [af_i × sp_i × df_i] = 
(0.568288 × 0.263761 × 0.251711) + (0.455960 × 0.646393 × 0.490443) + (0.375749 × 0.494737 × 0.716009) + (0.299004 × 0.592822 × 0.386197) + (0.571703 × 0.837410 × 0.377628) + (0.261880 × 0.484634 × 0.445792) + (0.362012 × 0.215054 × 0.236015) + (0.663994 × 0.580752 × 0.434338) + (0.468960 × 0.389927 × 0.546304) + (0.470694 × 0.416437 × 0.665201) + (0.560459 × 0.414315 × 0.626946) + (0.669625 × 0.509677 × 0.756016) + (0.558168 × 0.548758 × 0.533778) + (0.466467 × 0.489547 × 0.543708) + (0.244071 × 0.648208 × 0.521499) + (0.584958 × 0.335412 × 0.853585) + (0.508076 × 0.562769 × 0.767845) + (0.547108 × 0.553627 × 0.523338) + (0.444658 × 0.406353 × 0.429961) + (0.426853 × 0.553440 × 0.606442) + (0.513948 × 0.342476 × 0.568512) + (0.405797 × 0.312870 × 0.428850) + (0.319942 × 0.620626 × 0.583819) + (0.482759 × 0.681210 × 0.276292) + (0.622492 × 0.418388 × 0.239234) + (0.389170 × 0.506265 × 0.578250) + (0.658014 × 0.503350 × 0.397529) + (0.557094 × 0.336894 × 0.416302) + (0.344866 × 0.640543 × 0.570034) + (0.481067 × 0.273354 × 0.588377) + (0.667271 × 0.616750 × 0.709277) + (0.331844 × 0.297138 × 0.683479) + (0.807184 × 0.533908 × 0.667652) + (0.701734 × 0.486677 × 0.412077) + (0.574153 × 0.652588 × 0.431656) + (0.408638 × 0.404363 × 0.592576) + (0.580392 × 0.863730 × 0.456446) + (0.279021 × 0.359084 × 0.623408) + (0.484449 × 0.168634 × 0.747089) + (0.454697 × 0.638843 × 0.586072) + (0.483134 × 0.645108 × 0.631290) + (0.741057 × 0.656421 × 0.542636) + (0.664538 × 0.238248 × 0.450131) + (0.455658 × 0.627452 × 0.407514) + (0.662092 × 0.275623 × 0.422188) + (0.454640 × 0.584460 × 0.555025) + (0.782596 × 0.649764 × 0.496766) + (0.739391 × 0.511056 × 0.543731) + (0.230713 × 0.311563 × 0.353405) + (0.564757 × 0.575722 × 0.580243) + (0.674540 × 0.489191 × 0.665778)

Computing this sum = 6.8637 (the risky annuity)

Premium Leg PV = 0.1687 × 6.8637 = **1.1578**

---

## Q5: CDS Par Spread

**Formula:** Par Spread = PV_protection / PV01

Where:
- PV_protection = (1 − R) × Σᵢ [DF(tᵢ) × (Q(tᵢ₋₁) − Q(tᵢ))]
- PV01 = Σᵢ [Δt × DF(tᵢ) × Q(tᵢ)]
- Q(t) = exp(−λt), DF(t) = exp(−rt)
- Δt = 0.25 (quarterly, standard CDS market convention)

**Input Selection:** Using confirmed parameters from Attachment C (not Marcus's stale values).

**Inputs:**
- Recovery Rate (R): 0.3893 (from Attachment C; Marcus used 0.45 — wrong)
- Hazard Rate (λ): 0.3304 (from Attachment C)
- Risk-Free Rate (r): 0.1795 (from Attachment C; Marcus used 0.152 — wrong)
- Maturity: 20.05 years
- dt = 0.25 (quarterly payments per standard CDS convention)

**Calculation:**

Number of quarterly periods: n = floor(20.05 / 0.25) = 80

For each period i (i = 1 to 80):
- tᵢ = i × 0.25
- Q(tᵢ) = exp(−0.3304 × tᵢ)
- DF(tᵢ) = exp(−0.1795 × tᵢ)

PV01 = Σᵢ₌₁⁸⁰ [0.25 × exp(−0.1795 × i × 0.25) × exp(−0.3304 × i × 0.25)]
= 0.25 × Σᵢ₌₁⁸⁰ exp(−(0.1795 + 0.3304) × i × 0.25)
= 0.25 × Σᵢ₌₁⁸⁰ exp(−0.5099 × i × 0.25)
= 0.25 × Σᵢ₌₁⁸⁰ exp(−0.127475 × i)

This is a geometric series with ratio r = exp(−0.127475) = 0.88025:
Σ = 0.88025 × (1 − 0.88025⁸⁰) / (1 − 0.88025)
= 0.88025 × (1 − 0.0000329) / 0.11975
= 0.88025 × 0.9999671 / 0.11975
= 7.3551

PV01 = 0.25 × 7.3551 = **1.8388**

PV_protection:
PV_protection = (1 − 0.3893) × Σᵢ₌₁⁸⁰ [DF(tᵢ) × (Q(tᵢ₋₁) − Q(tᵢ))]

Note: Q(tᵢ₋₁) − Q(tᵢ) = exp(−λ(i−1)Δt) − exp(−λiΔt) = exp(−λ(i−1)Δt) × (1 − exp(−λΔt))

So: Σᵢ = (1 − exp(−λΔt)) × Σᵢ₌₁⁸⁰ [exp(−r×i×Δt) × exp(−λ(i−1)Δt)]
= (1 − exp(−0.3304×0.25)) × exp(0.3304×0.25) × Σᵢ₌₁⁸⁰ exp(−0.5099×i×0.25)
= 0.07932 × 1.08614 × 7.3551
= 0.63335

PV_protection = 0.6107 × 0.63335 = **0.38677**

Par Spread = 0.38677 / 1.8388 = **0.21034** (21.03%)

**Note:** The model assumes constant hazard rate and constant risk-free rate (flat term structures). In practice, hazard rates are bootstrapped from a term structure of CDS spreads. The non-separability insight of Duffie and Singleton (1999) applies: hazard rate and recovery rate cannot be simultaneously determined from CDS spreads alone.

---

## Q6: Swap Present Value

**Input Selection:** From Attachment E (swap confirmation).

**Inputs:**
- Fixed Leg PV: $8,660,518
- Floating Leg PV: $8,950,792
- is_payer: 0.1353

**Determination of swap direction:** Since is_payer = 0.1353 < 1, the entity is a receiver (receives fixed, pays floating). Per the valuation convention in Attachment E:

PV (receiver) = Floating Leg PV − Fixed Leg PV

**Calculation:**
PV = 8,950,792 − 8,660,518 = **$290,274**

The swap has positive value to the entity — it is in the money by $290,274.

**Note:** Marcus labeled this as a payer swap and computed PV = Fixed − Floating, arriving at a negative value. This is incorrect — the is_payer flag of 0.1353 clearly indicates a receiver swap. Additionally, Marcus's arithmetic was off (he reported −$312,450 instead of the correct difference of $290,274). The swap PV does not include notional exchange, which nets to zero in a standard vanilla interest rate swap.

---

## Q7: Reconciliation Against Marcus's Preliminary Numbers

| Metric | Marcus's Value | Correct Value | Discrepancy Source |
|--------|---------------|---------------|-------------------|
| Break-Even Inflation | 4.89% | 3.89% | Marcus used the draft nominal yield of 18.33% instead of the confirmed 17.33%. The draft had a typo; the audited figure is 17.33%. |
| Spread Duration | 42.90 | 85.7958 | Marcus used the formula SD = (P_down − P_up) / (P₀ × Δs), omitting the factor of 2 in the denominator. The correct central difference formula is SD = (P_down − P_up) / (2 × P₀ × Δs). His result is exactly half the correct value. |
| DTS | 14.19 | 28.3727 | Cascading error from the wrong spread duration. Marcus correctly used the Z-spread of 0.3307 but multiplied by his incorrect SD of 42.90 instead of 85.7958. |
| CDS Par Spread | ~19.45% | 21.03% | Marcus used a stale risk-free rate of 15.20% (from Q3 2025 desk screen) instead of the confirmed 17.95%, and a generic IG recovery rate of 45% instead of the entity-specific calibrated recovery of 38.93%. Both inputs were outdated/inappropriate. |
| Swap PV | −$312,450 | +$290,274 | Marcus labeled the swap as a payer swap, but the is_payer flag of 0.1353 (< 1) indicates a receiver swap. He computed Fixed − Floating instead of Floating − Fixed, and also made an arithmetic error in the subtraction. The correct PV is positive $290,274. |

**Summary:** Marcus's memo contains five distinct errors: (1) use of draft rather than confirmed yield data, (2) wrong spread duration formula (missing factor of 2), (3) stale/generic CDS model parameters, (4) misidentification of swap direction, and (5) arithmetic error in the swap PV subtraction. The spread duration error cascades into the DTS calculation, producing a total of five incorrect output values from five root causes.