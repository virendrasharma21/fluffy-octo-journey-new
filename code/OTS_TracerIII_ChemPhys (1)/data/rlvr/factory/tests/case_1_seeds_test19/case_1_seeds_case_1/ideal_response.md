## Receiver Swaption Pricing — Ref MK-2026-0487

### Step 1: Input Identification and Source Selection

**From Exhibit A (Trade Confirmation):**
- Option type: Receiver (European exercise)
- Strike rate (K): 27.68% = 0.2768
- PV of annuity factor: 37.81

**From Exhibit G (Chart data table — current as of COB 23-May-2026):**
- Forward swap rate (S): 2.38% = 0.0238

> **Note on forward swap rate conflict:** Exhibit B shows an internal curve build rate of 2.45% from 22-May-2026, but the desk head instructed us to use COB 23-May-2026 data. The chart data in Exhibit G shows the broker composite rate as of COB 23-May-2026 is 2.38%. I use 2.38%.

**From Exhibit B (Volatility — current broker composite):**
- Lognormal volatility (σ): 3.74% = 0.0374

> **Note on volatility conflict:** Exhibit B shows two volatility values. The internal model v3.1 calibration from 12-Mar-2026 shows 4.12%, but this is stale (pre-BOJ meeting). The broker composite as of COB 23-May-2026 shows 3.74%. Per the desk head's instruction to use the most current data, I use σ = 0.0374.

**From Exhibit D (Expiry Calendar):**
- Time to expiry (T): 19.95 years

**Distractor exclusion:** Exhibit E contains parameters for Ref MK-2026-0488, a Bermudan swaption on a different underlying (15Y JPY). This is a different trade and cannot be priced with Black's European formula. I exclude it entirely.

**Formula trap:** Exhibit F (K. Tanaka's email) states the receiver swaption price as PV_annuity × [S × N(d₁) − K × N(d₂)]. This is actually the **payer** swaption formula. The correct **receiver** swaption formula under Black's model is:

**Price_receiver = PV_annuity × [K × N(−d₂) − S × N(−d₁)]**

### Step 2: Compute d₁ and d₂

**Formula:**

d₁ = [ln(S/K) + (σ²/2) × T] / (σ × √T)

d₂ = d₁ − σ × √T

**Compute √T:**

√T = √19.95 = 4.46654 (5 d.p.)

**Compute ln(S/K):**

ln(0.0238 / 0.2768) = ln(0.08598) = −2.4539 (4 d.p.)

**Compute σ²/2 × T:**

(0.0374)² / 2 × 19.95 = 0.0013988 / 2 × 19.95 = 0.0006994 × 19.95 = 0.013953

**Compute σ × √T:**

0.0374 × 4.46654 = 0.16705

**Compute d₁:**

d₁ = (−2.4539 + 0.013953) / 0.16705
d₁ = −2.43995 / 0.16705
d₁ = −14.6045 (4 d.p.)

**Compute d₂:**

d₂ = −14.6045 − 0.16705 = −14.7715 (4 d.p.)

### Step 3: Evaluate N(−d₁) and N(−d₂)

Since d₁ = −14.6045 and d₂ = −14.7715 are extremely negative:

- N(d₁) = N(−14.6045) ≈ 0 (effectively zero)
- N(d₂) = N(−14.7715) ≈ 0 (effectively zero)

Therefore:
- N(−d₁) = 1 − N(d₁) ≈ 1.0
- N(−d₂) = 1 − N(d₂) ≈ 1.0

With d-values this extreme (more than 14 standard deviations below zero), the cumulative normal values are essentially 0 and 1 respectively. This makes economic sense: the strike (27.68%) is vastly above the forward swap rate (2.38%), so the receiver swaption is extremely deep in-the-money. The holder will almost certainly exercise the right to receive the fixed rate of 27.68%.

### Step 4: Compute the Receiver Swaption Price

**Formula:**

Price = PV_annuity × [K × N(−d₂) − S × N(−d₁)]

**Substitution:**

Price = 37.81 × [0.2768 × 1.0 − 0.0238 × 1.0]
Price = 37.81 × [0.2768 − 0.0238]
Price = 37.81 × 0.2530
Price = 9.56593

### Result

**Black model price of the European receiver swaption (Ref MK-2026-0487) = 9.56593** (in annuity-factor units, before notional scaling).

### Notes on Methodology and Data Quality

1. **Payer-receiver parity check:** Payer − Receiver = PV_annuity × (S − K) = 37.81 × (0.0238 − 0.2768) = 37.81 × (−0.2530) = −9.56593. Since the payer price ≈ 0 (the payer is extremely out-of-the-money), Receiver ≈ 9.56593, which is consistent.

2. **Model assumption:** Black's formula assumes the forward swap rate follows a lognormal process under the annuity measure. This is an approximation — in practice, the LIBOR/SOFR market model context introduces model risk, particularly for long-dated swaptions like this 20-year expiry.

3. **European exercise:** This pricing is valid only for European-style swaptions. The Bermudan swaption (MK-2026-0488) in Exhibit E requires a different pricing approach (e.g., Longstaff-Schwartz).

4. **Formula correction:** K. Tanaka's email (Exhibit F) incorrectly states the receiver formula as PV_annuity × [S × N(d₁) − K × N(d₂)]. This is the payer swaption formula. The correct receiver formula uses N(−d₂) and N(−d₁) with reversed signs.