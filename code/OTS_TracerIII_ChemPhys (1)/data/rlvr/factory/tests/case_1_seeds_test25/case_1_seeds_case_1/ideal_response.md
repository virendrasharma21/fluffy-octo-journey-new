## Question 1: Receiver Swaption Premium (BRL per unit notional)

**Model:** Black's model for European swaptions.

**Input extraction:**

| Parameter | Value | Source |
|---|---|---|
| Forward swap rate (S₀) | 12.46% = 0.1246 | Appendix A — confirmed by prime broker COB 15-Feb-2024 |
| Strike rate (K) | 15.25% = 0.1525 | Appendix C — Trade RSW-2024-023 (receiver swaption) |
| PV of annuity factor (A₀) | 19.48 | Appendix A — confirmed by prime broker COB 15-Feb-2024 |
| Implied volatility (σ) | 2.58% = 0.0258 | Appendix B — broker composite data table, 15-Feb-2024 reading |
| Time to expiry (T) | 3.17 years | Appendix C / Appendix D — Trade RSW-2024-023 |
| Option type | Receiver | Appendix C — Trade RSW-2024-023 |

**Note on data conflicts:**
- Appendix E (M. Park's memo dated 12-Feb-2024) uses σ = 2.85% from an internal model run and an annuity factor of 18.72 from Q3 2023. Both are stale. The confirmed broker-composite volatility from the data table in Appendix B (dated COB 15-Feb-2024) is 2.58%, and the confirmed annuity factor (Appendix A, COB 15-Feb-2024) is 19.48. I use the confirmed values.
- Appendix C contains two swaptions. Trade PSW-2024-017 is a payer swaption with strike 11.80% and expiry 2.50 years — this is not the position being valued. I use RSW-2024-023 (receiver, strike 15.25%, expiry 3.17 years).

**Black's formula for a receiver swaption:**

Receiver Premium = A₀ × [K × N(−d₂) − S₀ × N(−d₁)]

where:

d₁ = [ln(S₀ / K) + ½σ²T] / (σ√T)

d₂ = d₁ − σ√T

**Step 1: Compute √T**

√T = √3.17 = 1.7804

**Step 2: Compute d₁**

ln(S₀ / K) = ln(0.1246 / 0.1525) = ln(0.81705) = −0.20215

½σ²T = 0.5 × (0.0258)² × 3.17 = 0.5 × 0.00066564 × 3.17 = 0.5 × 0.0021100 = 0.0010550

d₁ = (−0.20215 + 0.0010550) / (0.0258 × 1.7804)
   = −0.20110 / 0.04593
   = −4.3757

**Step 3: Compute d₂**

d₂ = d₁ − σ√T = −4.3757 − 0.04593 = −4.4216

**Step 4: Evaluate N(−d₁) and N(−d₂)**

Since d₁ = −4.3757, we need N(−d₁) = N(4.3757). For such a large positive argument, N(4.3757) ≈ 0.999994.

Since d₂ = −4.4216, we need N(−d₂) = N(4.4216). Similarly, N(4.4216) ≈ 0.999995.

**Step 5: Compute receiver premium**

Receiver = A₀ × [K × N(−d₂) − S₀ × N(−d₁)]
         = 19.48 × [0.1525 × 0.999995 − 0.1246 × 0.999994]
         = 19.48 × [0.152499 − 0.124599]
         = 19.48 × 0.027900
         = 0.5435

**Result: Receiver swaption premium = BRL 0.5435 per unit of notional.**

(More precisely, 0.5435 BRL per BRL 1 notional.)

**Note:** The forward swap rate (12.46%) is well below the strike (15.25%), so this receiver swaption is deep in-the-money. The premium is dominated by the intrinsic value component A₀ × (K − S₀) = 19.48 × (0.1525 − 0.1246) = 19.48 × 0.0279 = 0.5435, with negligible time value given the very low volatility (2.58%). This is consistent with d₁ and d₂ being deeply negative, pushing N(−d₁) and N(−d₂) very close to 1.

---

## Question 2: Conversion to JPY

The swaption premium must be reported in JPY for the Tokyo risk desk.

**FX Rate Determination:**

As of 16 February 2024, the BRL/JPY cross-rate was approximately 30.229 JPY per BRL. This can be derived from the USD/BRL rate (~4.97 BRL per USD) and the USD/JPY rate (~150.24 JPY per USD) prevailing on that date:

BRL/JPY = USD/JPY ÷ USD/BRL = 150.24 / 4.97 ≈ 30.23 JPY per BRL

**Conversion:**

Premium in JPY = Premium in BRL × BRL/JPY rate
               = 0.5435 × 30.229
               = 16.4295 JPY per unit of notional

**Result: Receiver swaption premium = JPY 16.43 per unit of notional.**

(More precisely, ¥16.4292 per JPY 1-equivalent notional.)

---

## Methodology Notes

1. **European exercise only:** Black's model is appropriate for this European-style swaption. American or Bermudan swaptions require lattice or simulation methods.
2. **Lognormal assumption:** Black's formula assumes the forward swap rate follows a lognormal process under the annuity measure. This is an approximation in the DI1 market model context.
3. **Payer-receiver parity check:** Payer − Receiver = A₀ × (S₀ − K) = 19.48 × (0.1246 − 0.1525) = 19.48 × (−0.0279) = −0.5435. This means Receiver − Payer = 0.5435, which is consistent with the receiver being more valuable when S₀ < K.
4. **Both swap rate and strike are strictly positive**, satisfying the requirement for the ln(S₀/K) term in d₁ to be defined.
