## Swaption Pricing — Black's Model (Receiver Swaption)

### Step 1: Input Identification and Source Resolution

Several data conflicts exist across the exhibits. I resolve each as follows:

**Forward Swap Rate:**
- Jiwon's email states 12.09%, but this appears to be a confusion with the strike rate.
- Exhibit B (KRW IRS Forward Swap Rates, COB 27-Apr-2023) shows the 16Y×20Y forward swap rate as **20.50%** (0.205 in decimal).
- I use **S = 0.205** from Exhibit B, the authoritative market data source.

**Strike Rate:**
- Both the draft term sheet and the confirmed trade ticket agree: **K = 12.09%** (0.1209 in decimal).
- I use **K = 0.1209** from Exhibit C (confirmed trade ticket).

**Option Type:**
- Jiwon's email and draft term sheet (Exhibit C-Draft) say "payer."
- The confirmed trade ticket (Exhibit C) says **"Receiver"** with European exercise.
- I use **Receiver** from Exhibit C, the definitive back-office record.

**PV Annuity Factor:**
- Jiwon used 27.85 from the March rate sheet (Exhibit E, dated 15-Mar-2023).
- Exhibit A (confirmed memo, 28-Apr-2023) states the updated PV annuity factor is **26.62**.
- I use **A = 26.62** from Exhibit A, which explicitly supersedes prior estimates.

**Implied Volatility:**
- From the chart in Exhibit D and its accompanying data readout, the implied volatility at the 16-year expiry tenor is **1.01%** (0.0101 in decimal).
- I use **σ = 0.0101** from Exhibit D.

**Time to Expiry:**
- Exhibit C states **T = 16.38 years**.

### Step 2: Black's Model for a Receiver Swaption

The Black model price for a European receiver swaption is:

**Receiver = A × [K × N(−d₂) − S × N(−d₁)]**

where:

- d₁ = [ln(S/K) + (σ²/2) × T] / (σ × √T)
- d₂ = d₁ − σ × √T
- N(·) is the standard normal CDF

### Step 3: Compute √T

√T = √16.38 = **4.04722** (to 5 decimal places)

### Step 4: Compute d₁

ln(S/K) = ln(0.205 / 0.1209) = ln(1.69561) = 0.52834

(σ²/2) × T = (0.0101² / 2) × 16.38 = (0.00010201 / 2) × 16.38 = 0.00005101 × 16.38 = 0.000835

Numerator = 0.52834 + 0.000835 = 0.52918

Denominator = σ × √T = 0.0101 × 4.04722 = 0.040877

**d₁ = 0.52918 / 0.040877 = 12.9384**

### Step 5: Compute d₂

**d₂ = d₁ − σ√T = 12.9384 − 0.040877 = 12.8975**

### Step 6: Evaluate N(−d₁) and N(−d₂)

Since d₁ ≈ 12.94 and d₂ ≈ 12.90, both are extremely large positive numbers.

N(−d₁) = N(−12.94) ≈ 0 (effectively zero — the standard normal CDF at −12.94 is astronomically small, on the order of 10⁻³⁸ or smaller)

N(−d₂) = N(−12.90) ≈ 0 (similarly negligible)

### Step 7: Compute the Receiver Swaption Price

Receiver = A × [K × N(−d₂) − S × N(−d₁)]

Receiver = 26.62 × [0.1209 × N(−12.8975) − 0.205 × N(−12.9384)]

Both N(−d₁) and N(−d₂) are effectively zero. The precise computation yields:

**Receiver ≈ 2.336 × 10⁻⁴⁰** (per unit of notional)

This is effectively **zero**.

### Step 8: Interpretation

The receiver swaption is **deeply out of the money**. The current forward swap rate (20.50%) is far above the strike rate (12.09%). A receiver swaption gives the holder the right to receive fixed at 12.09% — but the market forward rate is 20.50%, making it extremely unlikely that receiving 12.09% fixed would ever be advantageous at expiry. The Black model confirms this with d₁ and d₂ values around 12.9, pushing N(−d₁) and N(−d₂) to effectively zero.

### Data Source Summary

| Parameter | Value | Source | Reason |
|---|---|---|---|
| Forward swap rate (S) | 0.205 | Exhibit B | Authoritative market data; Jiwon's 12.09% was the strike, not the swap rate |
| Strike rate (K) | 0.1209 | Exhibit C | Confirmed trade ticket |
| Option type | Receiver | Exhibit C | Confirmed; draft said "payer" but was superseded |
| PV annuity (A) | 26.62 | Exhibit A | Updated 28-Apr-2023; supersedes March figure of 27.85 |
| Volatility (σ) | 0.0101 | Exhibit D (chart) | Read from 16Y expiry point on the volatility chart |
| Time to expiry (T) | 16.38 years | Exhibit C | Confirmed trade ticket |

### Conflicts Flagged

1. **PV Annuity:** Exhibit E (15-Mar-2023) shows 27.85; Exhibit A (28-Apr-2023) confirms 26.62. Used Exhibit A as it is more recent and explicitly supersedes prior estimates.
2. **Option Type:** Jiwon's email and draft term sheet say "payer"; confirmed trade ticket says "receiver." Used the confirmed ticket.
3. **Forward Swap Rate:** Jiwon stated 12.09% as the forward swap rate, which is actually the strike. The 16Y×20Y forward swap rate from Exhibit B is 20.50%.

### Key Model Assumptions

- Black's model assumes the forward swap rate follows a lognormal process under the annuity measure.
- The formula applies to European-style swaptions only (confirmed as European in Exhibit C).
- Payer-receiver parity holds: Payer − Receiver = A × (S − K). Given S >> K, the payer swaption would have substantial value while the receiver is effectively worthless.
