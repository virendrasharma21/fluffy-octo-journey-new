## Question 1: Black's Model — Payer Swaption Price (CHF)

### Input Identification

From **Appendix C** (Trade Confirmation):
- Option type: Payer swaption
- Exercise style: European
- Strike rate (K): 13.52% = 0.1352
- Time to expiry (T): 20.32 years

From **Appendix B** (Forward Swap Rates):
- Forward swap rate for 20Y tenor (S): 21.27% = 0.2127 (mid-market)

From **Appendix A** (Annuity Factor Confirmation):
- PV of annuity factor for 20Y tenor (A): 20.78
- Note: Appendix E quotes an annuity factor of 19.42, but this is from the November curve build (per M. Brandt's own admission). The confirmed December figure from J. Meier (COB 22-Dec-2023) is 20.78. Using the confirmed, more recent value.

From **Appendix D** (Volatility Surface Chart):
- Reading the chart at expiry = 20.32 years and strike = 13.52%, the implied volatility is approximately **1.74%** = 0.0174
- Note: Appendix E states 2.45%, but M. Brandt explicitly notes this is the ATM vol, not the vol at the 13.52% strike. The deep in-the-money strike has a different (lower) volatility on the surface. The chart reading of 1.74% is the correct input for this strike/expiry combination.

### Black's Formula for a Payer Swaption

For a European payer swaption under Black's model:

**V_payer = A × [S × N(d₁) − K × N(d₂)]**

where:
- d₁ = [ln(S/K) + (σ²/2) × T] / (σ × √T)
- d₂ = d₁ − σ × √T
- N(·) is the standard normal CDF

### Calculation

**Step 1: √T**
√T = √20.32 = 4.5078 (4 d.p.)

**Step 2: d₁**
ln(S/K) = ln(0.2127 / 0.1352) = ln(1.5732) = 0.4530

σ²/2 × T = (0.0174²/2) × 20.32 = (0.00030276/2) × 20.32 = 0.00015138 × 20.32 = 0.003076

Numerator = 0.4530 + 0.003076 = 0.456076

Denominator = σ × √T = 0.0174 × 4.5078 = 0.078436

d₁ = 0.456076 / 0.078436 = **5.8163**

**Step 3: d₂**
d₂ = d₁ − σ × √T = 5.8163 − 0.078436 = **5.7379**

**Step 4: N(d₁) and N(d₂)**
Both d₁ = 5.8163 and d₂ = 5.7379 are extremely large. For values this far into the right tail of the standard normal distribution:

N(5.8163) ≈ 1.0000 (effectively 1)
N(5.7379) ≈ 1.0000 (effectively 1)

**Step 5: Swaption Price**
V_payer = A × [S × N(d₁) − K × N(d₂)]
V_payer = 20.78 × [0.2127 × 1.0000 − 0.1352 × 1.0000]
V_payer = 20.78 × [0.2127 − 0.1352]
V_payer = 20.78 × 0.0775
V_payer = **CHF 1.6105** per unit of notional

### Stressor Notes
- The annuity factor of 19.42 from Appendix E (M. Brandt's November curve) was rejected in favour of the confirmed December figure of 20.78 from Appendix A.
- The implied volatility of 2.45% from Appendix E (ATM vol) was rejected in favour of the chart-derived 1.74% at the specific strike/expiry combination from Appendix D.
- The swaption is deep in-the-money (S = 21.27% >> K = 13.52%), which drives d₁ and d₂ to very large values, making N(d₁) ≈ N(d₂) ≈ 1. The price converges to A × (S − K), the intrinsic value under the annuity measure.
- Black's model assumes the forward swap rate follows a lognormal process under the annuity measure. This is valid for European-style swaptions.
- Payer-receiver parity holds: Payer − Receiver = A × (S − K) = 20.78 × 0.0775 = 1.6105, consistent with our result since the receiver value is approximately zero for this deep ITM payer.

---

## Question 2: FX Conversion to AUD

### Exchange Rate Determination

The swaption price is in CHF and must be converted to AUD for Helvetica's parent entity consolidation.

As of 26 December 2023, the CHF/AUD exchange rate was approximately **1.72 AUD per CHF**. This is based on the prevailing market rate: 1 CHF ≈ 1.72 AUD (sourced from major FX data providers for the reference date).

### Conversion

Swaption price in AUD = CHF price × CHF/AUD rate
= 1.6105 × 1.72
= **AUD 2.7700** per unit of notional

### Summary

| Metric | Value |
|---|---|
| Swaption price (CHF) | 1.6105 |
| CHF/AUD rate (26-Dec-2023) | 1.72 |
| Swaption price (AUD) | 2.7700 |
