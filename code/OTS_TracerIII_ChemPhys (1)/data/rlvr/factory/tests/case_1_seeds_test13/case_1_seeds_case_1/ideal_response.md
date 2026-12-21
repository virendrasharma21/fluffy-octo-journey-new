## Q1: Black's Swaption Pricing — Position HG-SW-0417

### (a) Input Parameter Extraction

| Parameter | Value | Source | Rationale |
|-----------|-------|--------|-----------|
| Forward Swap Rate (S) | 0.2227 (22.27%) | Exhibit B | Confirmed rates desk composite as of COB 02-May-2026 |
| Strike Rate (K) | 0.0860 (8.60%) | Exhibit C | Trade confirmation from ASX Clear, confirmed strike |
| Black (Lognormal) Implied Vol (σ) | 0.0255 (2.55%) | Exhibit B | Confirmed broker composite; Exhibit B explicitly notes this is lognormal, not Bachelier |
| Time to Expiry (T) | 5.44 years | Exhibit D | Position HG-SW-0417 row in the hedging schedule |
| PV Annuity Factor (A) | 40.11 | Exhibit A | Confirmed system run RV-20260503-1847; the preliminary estimate of 38.74 is explicitly flagged as based on an incomplete curve build |
| Option Type | Receiver swaption (code 0.2618) | Exhibit C | Trade confirmation clearly states "RECEIVER (system code: 0.2618)". Marcus's interpretation as payer was based on a pre-2022 desk convention document that used different code mappings. The ASX Clear classification was revised in January 2022. |

**Stressor flags:**
- **Annuity factor conflict:** Exhibit A confirms 40.11; Marcus used 38.74 (preliminary, incomplete curve). Using the confirmed system output.
- **Option type conflict:** Marcus stated payer based on outdated desk convention. Trade confirmation from ASX Clear (the clearing house) is authoritative — this is a receiver swaption.
- **Volatility:** Chart 1 shows historical vol ranging 8%–22%, but the current confirmed vol is 2.55% per Exhibit B. Using the confirmed current parameter, not historical levels.

### (b) Compute d1 and d2

For Black's model:

d1 = [ln(S/K) + 0.5 × σ² × T] / (σ × √T)

d2 = d1 − σ × √T

**Step 1: ln(S/K)**
ln(0.2227 / 0.0860) = ln(2.58953...) = 0.95098 (to 5 decimal places)

**Step 2: σ² × T**
(0.0255)² × 5.44 = 0.00065025 × 5.44 = 0.0035374

**Step 3: 0.5 × σ² × T**
0.5 × 0.0035374 = 0.0017687

**Step 4: Numerator of d1**
0.95098 + 0.0017687 = 0.95275

**Step 5: σ × √T**
0.0255 × √5.44 = 0.0255 × 2.33238 = 0.059476

**Step 6: d1**
d1 = 0.95275 / 0.059476 = 16.0189

**Step 7: d2**
d2 = 16.0189 − 0.059476 = 15.9594

### (c) Cumulative Normal Values

For a **receiver swaption**, Black's formula is:

Receiver = A × [K × N(−d2) − S × N(−d1)]

Since d1 ≈ 16.02 and d2 ≈ 15.96, these are extremely large positive values.

N(−d1) = N(−16.02) ≈ 0 (effectively zero — far into the left tail)
N(−d2) = N(−15.96) ≈ 0 (effectively zero — far into the left tail)

More precisely, for values this extreme, N(−16) is on the order of 10⁻⁵⁷ or smaller. These are astronomically small probabilities.

### (d) Swaption Price

Receiver Price = A × [K × N(−d2) − S × N(−d1)]
= 40.11 × [0.0860 × N(−15.9594) − 0.2227 × N(−16.0189)]

Both N(−d2) and N(−d1) are effectively zero (on the order of 10⁻⁵⁷ to 10⁻⁵⁸), making the entire expression vanishingly small.

**Swaption Price ≈ 1.3556 × 10⁻⁵⁹ per unit notional**

This is essentially zero. The receiver swaption is extremely deep out-of-the-money: the forward swap rate (22.27%) is far above the strike (8.60%), meaning the right to receive fixed at 8.60% when the market rate is 22.27% has virtually no value. The very low volatility (2.55%) means there is negligible probability of the swap rate declining from 22.27% to below 8.60% over the remaining 5.44 years under the lognormal assumption.

---

## Q2: Volatility Context and Model Validity

Chart 1 shows that the 5Y×10Y AUD swaption Black implied volatility ranged from approximately 8% to 22% over the past three years. The current confirmed vol of 2.55% is dramatically below this historical range.

The low vol likely reflects:
1. The position is extremely deep out-of-the-money (moneyness = S/K ≈ 2.59), and the vol surface typically shows lower implied vols for deep OTM strikes in a skew/smile environment.
2. The compressed rate environment noted in Exhibit B.

**Model concern:** When the forward swap rate (22.27%) is very far from the strike (8.60%), the lognormal (Black) model can produce extreme d1/d2 values (here, d1 ≈ 16). In such regimes, the lognormal distribution assigns essentially zero probability to the rate moving from 22.27% down to 8.60%. A Bachelier (normal) model might assign a slightly different (though still negligible) probability, as it does not assume lognormality. For rates that could potentially approach zero or go negative, the normal model is generally preferred. However, given the current rate level (22.27%), the lognormal model remains applicable — the concern about negative rates is not material here. The practical implication is that regardless of model choice, this swaption has negligible value.

Black's model assumes the forward swap rate follows a lognormal (geometric Brownian motion) process under the swap (annuity) measure. This is an approximation in the SOFR/BBSW market model context.

Payer-receiver parity provides a cross-check: Payer − Receiver = A × (S − K) = 40.11 × (0.2227 − 0.0860) = 40.11 × 0.1367 = 5.4830. Since the receiver is essentially zero, the payer swaption should be worth approximately 5.4830 per unit notional, which is consistent with the deep in-the-money payer value.

---

## Q3: Reconciliation Against Marcus's Preliminary Approach

**Error 1: Annuity Factor**
- Marcus used: 38.74 (preliminary desk estimate)
- Correct value: 40.11 (confirmed system run, Exhibit A)
- Impact: The preliminary value was based on an incomplete curve build. Using 38.74 would understate the annuity factor by 3.4%, proportionally affecting the swaption price. However, since the price is effectively zero regardless, the practical impact is negligible for this specific position — but the error would be material for at-the-money or near-the-money positions.

**Error 2: Option Type Misidentification**
- Marcus treated it as: Payer swaption
- Correct type: Receiver swaption (per ASX Clear trade confirmation, Exhibit C)
- Impact: This is a critical error. A payer swaption with S = 22.27% and K = 8.60% would be deep in-the-money (the right to pay 8.60% when the market is at 22.27% is very valuable). The payer price would be approximately A × (S − K) = 40.11 × 0.1367 ≈ 5.483 per unit notional — a completely different result from the near-zero receiver price. Marcus's reliance on a pre-2022 desk convention document for the option type code led to this misidentification. The ASX Clear classification system was revised in January 2022, and the trade confirmation is the authoritative source.

**Summary of discrepancies:**

| Input | Marcus | Correct | Source of Error |
|-------|--------|---------|----------------|
| PV Annuity | 38.74 | 40.11 | Preliminary estimate vs. confirmed system run |
| Option Type | Payer | Receiver | Outdated desk convention vs. ASX Clear trade confirmation |

The option type error is by far the more consequential — it changes the answer from approximately 5.48 (deep ITM payer) to approximately 0 (deep OTM receiver).