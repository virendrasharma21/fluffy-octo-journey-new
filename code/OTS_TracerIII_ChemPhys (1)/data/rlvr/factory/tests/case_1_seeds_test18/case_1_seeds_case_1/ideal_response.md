## Q1: Black's Model — Receiver Swaption Price for NKC-0293

### Input Extraction

From **Exhibit A** (Swap Curve Analytics):
- PV Annuity Factor = 26.69 (15Y underlying, confirmed by desk — the 10Y figure of 18.42 is for a different tranche and is not used)

From **Exhibit B** (Broker Confirmation — SEB):
- Forward Swap Rate (S) = 0.117 (11.70%)
- Black Implied Volatility (σ) = 0.0146 (1.46%) — this is the lognormal Black implied vol as quoted by the broker. It is NOT a daily vol requiring annualization.

From **Exhibit C** (Trade Confirmation):
- Option Type = **Receiver**
- Strike Rate (K) = 0.2444 (24.44%)

From **Exhibit D** (Expiry Schedule):
- Time to Expiry (T) = 12.57 years (position NKC-0293, matching the trade confirmation ID)

**Note:** Exhibit F (Brazilian CDS spreads) is irrelevant to this swaption pricing and is excluded.

### Formula — Black's Model for a Receiver Swaption

For a European receiver swaption under Black's model:

Receiver Price = PV_annuity × [K × N(−d₂) − S × N(−d₁)]

where:

d₁ = [ln(S/K) + (σ²/2) × T] / (σ × √T)

d₂ = d₁ − σ × √T

### Step 1: Compute √T

√T = √12.57 = 3.5454 (more precisely, 3.54541958)

### Step 2: Compute d₁

ln(S/K) = ln(0.117 / 0.2444) = ln(0.47873) = −0.73697

σ² / 2 = (0.0146)² / 2 = 0.00021316 / 2 = 0.00010658

(σ² / 2) × T = 0.00010658 × 12.57 = 0.001340

Numerator = −0.73697 + 0.001340 = −0.73563

Denominator = σ × √T = 0.0146 × 3.54542 = 0.05176

d₁ = −0.73563 / 0.05176 = **−14.2049**

### Step 3: Compute d₂

d₂ = d₁ − σ × √T = −14.2049 − 0.05176 = **−14.2567**

### Step 4: Cumulative Normal Values

Both d₁ and d₂ are extremely negative (around −14.2). For values this far into the left tail of the standard normal distribution:

N(d₁) ≈ 0 (effectively zero)
N(d₂) ≈ 0 (effectively zero)

Therefore:
N(−d₁) ≈ 1.0
N(−d₂) ≈ 1.0

### Step 5: Compute Receiver Swaption Price

Receiver Price = PV_annuity × [K × N(−d₂) − S × N(−d₁)]
              = 26.69 × [0.2444 × 1.0 − 0.117 × 1.0]
              = 26.69 × [0.2444 − 0.117]
              = 26.69 × 0.1274
              = **3.4003**

**Result: Receiver swaption price = 3.4003 per unit notional**

### Interpretation

The forward swap rate (11.70%) is far below the strike rate (24.44%), making this receiver swaption deeply in-the-money. The extremely low volatility (1.46%) combined with the long expiry means d₁ and d₂ are deeply negative, so N(−d₁) and N(−d₂) are essentially 1.0. The swaption price converges to its intrinsic value: PV_annuity × (K − S) = 26.69 × (0.2444 − 0.117) = 3.4003.

This is consistent with the lognormal (Black) model assumption that the forward swap rate follows geometric Brownian motion under the annuity measure. The formula applies to European-style swaptions only. Payer-receiver parity holds: Payer − Receiver = PV_annuity × (S − K).

---

## Q2: Reconciliation Against Marcus's Preliminary Pricing (Exhibit E)

Marcus reported a payer swaption price of SEK 1.82. My independent calculation yields a receiver swaption price of 3.4003. The discrepancies are:

### Discrepancy 1: Option Type
- **Marcus used:** Payer swaption
- **Correct (per Exhibit C trade confirmation):** Receiver swaption
- **Source of error:** Marcus labeled the position as "we're long the right to pay fixed," but the trade confirmation (NKC-IRD-2026-0293) explicitly states the option type is "Receiver" — i.e., the right to receive fixed. This is a fundamental misidentification of the trade.

### Discrepancy 2: Black Implied Volatility
- **Marcus used:** 14.6% (0.146), claiming he "converted the broker's daily vol quote to annual"
- **Correct (per Exhibit B broker confirmation):** 1.46% (0.0146)
- **Source of error:** The SEB broker confirmation explicitly states the Black implied volatility is 1.46% on a lognormal (Black) basis. This is already the correct input for Black's model — it is not a daily volatility requiring annualization. Marcus appears to have multiplied by 10 (or otherwise misread the quote), producing a vol input that is 10× too high. The broker confirmation is the authoritative trade-level source and should be used as-is.

### Impact of Errors
Both errors materially affect the price:
1. Using the wrong option type (payer vs. receiver) changes the formula entirely — for a deeply in-the-money receiver, the payer would be deeply out-of-the-money.
2. Using 14.6% vol instead of 1.46% would change d₁ and d₂ significantly, though for this deeply ITM receiver the price is dominated by intrinsic value regardless.

**Conclusion:** Marcus's preliminary price of SEK 1.82 is incorrect. The correct receiver swaption price is **3.4003 per unit notional**. Both the option type and the volatility input in his memo must be corrected.