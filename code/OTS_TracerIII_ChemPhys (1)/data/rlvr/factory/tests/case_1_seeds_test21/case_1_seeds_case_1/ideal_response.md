## Swaption Pricing — BOR-SW-2026-0547

### Step 1: Input Selection

I need to identify the correct inputs from the appendices. Several conflicts exist:

**Forward Swap Rate (S):**
- Appendix B (confirmed, 23-May-2026): **S = 0.1724** (17.24%)
- Appendix E (stale, 15-Dec-2025): S = 0.1485 (14.85%)

→ I use **S = 0.1724** from Appendix B. This is the confirmed rate-lock as of the valuation date. Appendix E is from Q4 2025 and is explicitly noted as historical reference.

**Strike Rate (K):**
- Appendix C (trade ticket): **K = 0.0951** (9.51%)

→ I use **K = 0.0951** from Appendix C. No conflict.

**Time to Expiry (T):**
- Appendix C: 18.61 years
- Appendix D: 18.61 years (European exercise)

→ I use **T = 18.61 years**. Both appendices agree. I note that Appendix D also references a Bermudan variant (BOR-SW-2026-0548) with first exercise at 5.0 years — this is a different trade and is irrelevant.

**PV Annuity Factor (A):**
- Appendix A (confirmed by middle office, 23-May-2026): **A = 21.32**
- Appendix F (J. Park's memo, preliminary flat-curve model): A = 19.87

→ I use **A = 21.32** from Appendix A. The middle office confirmed this against Bloomberg on the valuation date. The 19.87 figure was from a preliminary flat-curve run that was superseded.

**Lognormal Implied Volatility (σ):**
- From the volatility data table in Appendix B, reading the lognormal (Black) implied volatility at the 18.61-year expiry: **σ = 0.0455** (4.55%)
- Appendix E (stale, Q4 2025): σ = 0.0482 (4.82%) — this is outdated.
- The data table also shows normal (Bachelier) volatility of 7.82% at the same expiry. I must use lognormal vol for Black's model.

→ I use **σ = 0.0455** from the data table in Appendix B.

**Option Type:**
- Appendix C (trade ticket): **Receiver swaption**

→ This is a **receiver** swaption. J. Park's memo (Appendix F) incorrectly priced it as a payer swaption. The receiver formula is:

**Receiver Price = A × [K × N(−d₂) − S × N(−d₁)]**

### Step 2: Compute √T

√T = √18.61 = **4.3139**

### Step 3: Compute d₁

d₁ = [ln(S/K) + 0.5 × σ² × T] / (σ × √T)

ln(S/K) = ln(0.1724 / 0.0951) = ln(1.81283) = 0.59508

0.5 × σ² × T = 0.5 × (0.0455)² × 18.61 = 0.5 × 0.00207025 × 18.61 = 0.5 × 0.038527 = 0.019264

Numerator = 0.59508 + 0.019264 = 0.61434

Denominator = 0.0455 × 4.3139 = 0.19628

d₁ = 0.61434 / 0.19628 = **3.1289**

### Step 4: Compute d₂

d₂ = d₁ − σ × √T = 3.1289 − 0.19628 = **2.9326**

### Step 5: Compute N(−d₁) and N(−d₂)

Since d₁ = 3.1289 and d₂ = 2.9326 are both large positive numbers:

N(d₁) = N(3.1289) ≈ 0.99912
N(d₂) = N(2.9326) ≈ 0.99832

N(−d₁) = 1 − N(d₁) = 1 − 0.99912 = 0.00088
N(−d₂) = 1 − N(d₂) = 1 − 0.99832 = 0.00168

### Step 6: Compute Receiver Swaption Price

Receiver Price = A × [K × N(−d₂) − S × N(−d₁)]

= 21.32 × [0.0951 × 0.00168 − 0.1724 × 0.00088]

= 21.32 × [0.00015977 − 0.00015171]

= 21.32 × 0.00000806

= **0.0001719** (approximately)

More precisely, using the exact normal CDF values:

N(−d₁) = N(−3.12890) and N(−d₂) = N(−2.93261)

Using precise CDF values:
- N(−3.12890) ≈ 0.000878
- N(−2.93261) ≈ 0.001682

Receiver Price = 21.32 × [0.0951 × 0.001682 − 0.1724 × 0.000878]
= 21.32 × [0.00015996 − 0.00015139]
= 21.32 × 0.00000857
= **0.00018285**

### Result

**Receiver Swaption Price ≈ 0.000183 per unit of notional** (i.e., approximately 0.0183% of notional).

For the KRW 50 billion notional: Premium ≈ KRW 50,000,000,000 × 0.000183 ≈ KRW 9,142,459.

### Discrepancies Identified

1. **J. Park's memo (Appendix F) used the payer formula** instead of the receiver formula. The trade ticket (Appendix C) clearly states this is a receiver swaption. The payer price would be approximately 1.65 per unit notional — orders of magnitude larger because the forward swap rate (17.24%) is far above the strike (9.51%), making the payer deeply in-the-money and the receiver deeply out-of-the-money.

2. **J. Park used A = 19.87** (flat-curve preliminary) instead of the confirmed **A = 21.32** from Appendix A.

3. **Appendix E provides a stale forward swap rate of 14.85%** from Q4 2025. The confirmed current rate is 17.24% per Appendix B.

4. **Appendix E provides stale lognormal vol of 4.82%** vs the current 4.55% from the data table in Appendix B.

5. The Bermudan variant in Appendix D is a separate trade (BOR-SW-2026-0548) and is irrelevant to this European swaption pricing.

6. The CDS spreads and credit-adjusted swap rates in Appendix E are irrelevant to Black's model pricing, which does not incorporate counterparty credit risk directly.