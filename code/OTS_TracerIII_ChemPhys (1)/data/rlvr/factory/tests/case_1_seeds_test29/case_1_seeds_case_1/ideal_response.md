## Q1: Receiver Swaption Fair Value (JPY)

### Input Selection

**Forward swap rate (S):** 12.22% = 0.1222 — from Exhibit B (swap desk confirmed rate, COB 20-Jan-2025). The ALM manager's email (Exhibit C) cited 12.50%, but this was described as a "rough estimate off last week's curve" and is superseded by the confirmed desk rate.

**Strike rate (K):** 21.79% = 0.2179 — from Exhibit A (trade confirmation).

**Time to expiry (T):** 18.02 years — from Exhibit A.

**PV of annuity factor (A):** 11.23 — from Exhibit A.

**Implied volatility (σ):** Reading from the ATM implied volatility surface chart in Exhibit E at the 18Y expiry tenor, the value is approximately **4.45%** = 0.0445. Note: The Q3 2024 report (Exhibit D) shows 5.12% for the 18Y tenor, but that is stale data from September 2024. The ALM manager's email also referenced this stale figure. The current surface must be used.

**Option type:** European **receiver** swaption — from Exhibit A. Note: Kenji Tanaka's preliminary memo (Exhibit F) incorrectly priced this as a payer swaption. The trade confirmation clearly states "European Receiver Swaption."

### Formula — Black's Model for a Receiver Swaption

For a receiver swaption:

Premium = A × [K × N(−d₂) − S × N(−d₁)]

where:

d₁ = [ln(S/K) + 0.5 × σ² × T] / (σ × √T)

d₂ = d₁ − σ × √T

### Calculation

**Step 1: √T**

√T = √18.02 = 4.24500 (≈ 4.2450)

**Step 2: d₁**

ln(S/K) = ln(0.1222 / 0.2179) = ln(0.56080) = −0.57907

0.5 × σ² × T = 0.5 × (0.0445)² × 18.02 = 0.5 × 0.0019803 × 18.02 = 0.5 × 0.035684 = 0.017842

Numerator = −0.57907 + 0.017842 = −0.56123

Denominator = σ × √T = 0.0445 × 4.24500 = 0.18890

d₁ = −0.56123 / 0.18890 = **−2.9673**

**Step 3: d₂**

d₂ = d₁ − σ × √T = −2.9673 − 0.18890 = **−3.1562**

**Step 4: Normal CDF values**

N(−d₁) = N(2.9673) = 0.99849

N(−d₂) = N(3.1562) = 0.99920

(Since d₁ and d₂ are both deeply negative, −d₁ and −d₂ are large positive numbers, so N(−d₁) and N(−d₂) are both very close to 1.)

**Step 5: Premium**

Premium = A × [K × N(−d₂) − S × N(−d₁)]

= 11.23 × [0.2179 × 0.99920 − 0.1222 × 0.99849]

= 11.23 × [0.21773 − 0.12202]

= 11.23 × 0.09571

= **1.0748 JPY per unit notional**

### Stressor Notes

1. **Rejected Kenji's memo (Exhibit F):** He used the payer swaption formula (S × N(d₁) − K × N(d₂)), the wrong forward rate (12.50%), and the stale Q3 vol (5.12%). All three inputs/methodology choices are incorrect.
2. **Rejected ALM manager's forward rate:** 12.50% was a rough estimate; the confirmed desk rate is 12.22%.
3. **Rejected Q3 2024 vol:** 5.12% is from September 2024. The current surface (Exhibit E chart) shows approximately 4.45% at the 18Y tenor.

---

## Q2: USD Conversion

### FX Rate Determination

The valuation date is 21 January 2025. The JPY/USD spot exchange rate on that date was approximately **0.00642 USD per JPY** (equivalently, approximately 155.8 JPY per USD). This is the prevailing market rate for that date.

### Conversion

USD fair value = JPY premium × JPY/USD rate

= 1.0748 × 0.00642

= **0.006900 USD per unit notional**

(equivalently, approximately $0.0069 per unit notional, or ≈ 0.69 cents)

### Summary

| Metric | Value |
|---|---|
| Receiver swaption premium (JPY) | ¥1.0748 per unit notional |
| JPY/USD spot rate (21-Jan-2025) | 0.00642 |
| Receiver swaption premium (USD) | $0.006900 per unit notional |
