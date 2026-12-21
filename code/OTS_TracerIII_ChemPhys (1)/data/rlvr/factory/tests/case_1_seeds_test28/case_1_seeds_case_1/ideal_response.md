## Q1: Black's Model — Payer Swaption Fair Value (SEK)

**Identifying the correct inputs:**

I need to carefully select the right data sources:

- **Forward swap rate (S₀):** The confirmed trade ticket (28-Apr-2023) shows S₀ = 17.15% = 0.1715. This is the current mid-market rate from Nordea's curve.
- **Strike rate (K):** The confirmed trade ticket shows K = 4.86% = 0.0486. I reject the old September 2022 indicative term sheet which showed 5.20% — that was superseded by the confirmed trade.
- **Time to expiry (T):** 26.24 years, per the confirmed trade ticket.
- **PV Annuity Factor (A₀):** The April 2023 rate analytics report (dated 28-Apr-2023, reviewed by K. Lindström) shows A₀ = 49.21. I reject the March 2023 memo value of 47.85 — that is from last month's curve build (31-Mar-2023) and is stale.
- **Implied volatility (σ):** Reading from the SEK Swaption Implied Volatility Surface chart at the 26Y expiry × 10Y tenor intersection, I read approximately **2.56%** = 0.0256. I do not use Kenji Tanaka's email figure of 3.42% — his "quick check" may reference a different tenor/expiry point or a normal vol convention that doesn't match the lognormal vol shown on the surface.
- **Option type:** European payer swaption.

**Formula — Black's Model for Payer Swaption:**

V_payer = A₀ × [S₀ × N(d₁) − K × N(d₂)]

where:
- d₁ = [ln(S₀ / K) + ½σ²T] / (σ√T)
- d₂ = d₁ − σ√T

**Step 1: Compute √T**

√T = √26.24 = 5.1225

**Step 2: Compute d₁**

ln(S₀ / K) = ln(0.1715 / 0.0486) = ln(3.52880) = 1.26148

½σ²T = 0.5 × (0.0256)² × 26.24 = 0.5 × 0.00065536 × 26.24 = 0.008594

d₁ = (1.26148 + 0.008594) / (0.0256 × 5.1225)
   = 1.27008 / 0.13114
   = 9.6812

**Step 3: Compute d₂**

d₂ = 9.6812 − 0.13114 = 9.5501

**Step 4: Evaluate N(d₁) and N(d₂)**

Both d₁ = 9.6812 and d₂ = 9.5501 are extremely large. N(d₁) ≈ 1.0000 and N(d₂) ≈ 1.0000.

**Step 5: Compute swaption value**

V_payer = 49.21 × [0.1715 × 1.0000 − 0.0486 × 1.0000]
        = 49.21 × [0.1715 − 0.0486]
        = 49.21 × 0.1229
        = **6.0479 SEK** (per 100 notional)

**Result: Payer swaption fair value = SEK 6.0479 (per SEK 100 notional)**

**Notes on data selection:**
- Rejected the September 2022 term sheet strike of 5.20% in favor of the confirmed 4.86%.
- Rejected the March 2023 annuity factor of 47.85 in favor of the current April 2023 value of 49.21.
- Rejected Kenji Tanaka's email vol of 3.42% in favor of the chart-derived 2.56%.
- The swaption is European-style, so Black's model is appropriate. American or Bermudan exercise would require different methods.
- Both swap rate and strike rate are strictly positive, so the log term in d₁ is well-defined.

---

## Q2: FX Conversion — SEK to AUD

Sakura Life reports in AUD. The swaption is denominated in SEK. I need to convert the fair value from SEK to AUD.

**Exchange rate determination:**

As of 28 April 2023, the SEK/AUD exchange rate was approximately **0.1468 AUD per SEK** (equivalently, about 6.81 SEK per AUD). This reflects the prevailing cross rate on that date.

**Conversion:**

Value in AUD = Value in SEK × (AUD per SEK)
             = 6.0479 × 0.1468
             = **0.8878 AUD** (per 100 notional equivalent)

**Result: Payer swaption fair value = AUD 0.8878 (per SEK 100 notional, converted at SEK/AUD = 0.1468)**
