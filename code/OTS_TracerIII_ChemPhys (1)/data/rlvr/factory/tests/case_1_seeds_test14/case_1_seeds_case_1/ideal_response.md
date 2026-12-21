## Q1 — Forward Swap Rate and Volatility Extraction

From Exhibit C, the swaption is a 10Y expiry into a 30Y underlying swap. From Exhibit D, time to expiry is 10.53 years.

Looking at Exhibit B, the row matching **Expiry = 10Y, Tenor = 30Y** is:

| Expiry | Tenor | Fwd Swap Rate | Impl. Black Vol | Real. Vol |
|--------|-------|---------------|-----------------|----------|
| 10Y    | 30Y   | 17.8%         | 3.46%           | 4.12%    |

Chart 1 confirms the current (May 2026) forward swap rate at **17.8%**, consistent with the table.

**Forward swap rate (S):** 17.8% = 0.178

**Implied Black volatility (σ):** 3.46% = 0.0346

The realized volatility of 4.12% should **not** be used for pricing. Realized vol measures historical variability of the forward rate and is provided for reference only. The implied Black vol is the market-standard input for Black's swaption pricing model — it is the volatility that, when plugged into the Black formula, reproduces the market price. Using realized vol would produce an incorrect price inconsistent with market quotes.

---

## Q2 — PV Annuity Factor

From Exhibit A:
- **Current (COB 09-May-2026), confirmed by T. Nakamura:** PV Annuity = **29.82**
- Q4 2025 valuation report: PV Annuity = 31.05 ← labeled as "Prior quarter, superseded by current snap above"

The correct PV annuity factor is **29.82**. The Q4 2025 figure of 31.05 is stale — it reflects discount factors from the prior quarter's yield curve. Since the BOJ has been tightening, rates have moved, and the annuity factor has decreased. The current Bloomberg snap is the authoritative source for today's valuation.

---

## Q3 — Model Selection: Black (Lognormal) vs. Bachelier (Normal)

The broker quotes in Exhibit B are explicitly labeled as **"Impl. Black Vol"** — this is the lognormal (Black) implied volatility. The Black model assumes the forward swap rate follows a lognormal (geometric Brownian motion) process under the annuity measure.

Using the Bachelier (normal) model with a lognormal vol input would be incorrect — the two models use fundamentally different volatility parameterizations. Normal vol is quoted in absolute terms (e.g., basis points), while Black vol is quoted as a percentage of the forward rate. Since the market quote is in Black vol, we must use **Black's model** (lognormal).

Note: While the Bachelier model is sometimes preferred in very low or negative rate environments, the quoted vol here is explicitly Black vol, so the Black model is the correct choice for consistency with the market quote.

---

## Q4 — Receiver Swaption Pricing (Black's Model)

**Parameters (from Q1–Q3 and Exhibits C, D):**
- Forward swap rate (S): 0.178
- Strike rate (K): 0.224
- Implied Black volatility (σ): 0.0346
- Time to expiry (T): 10.53 years
- PV annuity factor (A): 29.82
- Option type: Receiver

**Black's formula for a receiver swaption:**

Receiver Price = A × [K × N(−d₂) − S × N(−d₁)]

where:

d₁ = [ln(S/K) + 0.5 × σ² × T] / (σ × √T)

d₂ = d₁ − σ × √T

**Step 1: Compute d₁**

ln(S/K) = ln(0.178 / 0.224) = ln(0.794643) = −0.229930

σ² × T = (0.0346)² × 10.53 = 0.001197 × 10.53 = 0.012607

0.5 × σ² × T = 0.006303

σ × √T = 0.0346 × √10.53 = 0.0346 × 3.24500 = 0.112277

d₁ = (−0.229930 + 0.006303) / 0.112277 = −0.223627 / 0.112277 = −1.99186

**Step 2: Compute d₂**

d₂ = d₁ − σ√T = −1.99186 − 0.112277 = −2.10414

**Step 3: Compute N(−d₁) and N(−d₂)**

N(−d₁) = N(1.99186) = 0.97681

N(−d₂) = N(2.10414) = 0.98232

**Step 4: Compute receiver swaption price**

Receiver = A × [K × N(−d₂) − S × N(−d₁)]

= 29.82 × [0.224 × 0.98232 − 0.178 × 0.97681]

= 29.82 × [0.220040 − 0.173872]

= 29.82 × 0.046168

= **1.3767** (per unit notional)

**Result: Receiver swaption price ≈ 1.3767 per unit notional.**

For the JPY 10 billion notional: 1.3767 × 10,000,000,000 / 100 = approximately JPY 137,671,016.

---

## Q5 — Reconciliation Against Kenji's Preliminary Pricing

Kenji's result (Exhibit E): **1.82 per unit notional**
My result: **1.3767 per unit notional**

**Discrepancy: 1.82 − 1.3767 = 0.4433 (32.2% overstatement)**

### Error 1: Volatility Input
- **Kenji used:** σ = 4.12% (1-year realized volatility)
- **Correct value:** σ = 3.46% (implied Black volatility from Exhibit B)
- **Source of error:** Kenji selected the realized vol column instead of the implied Black vol column. Realized vol measures historical rate variability and is not the appropriate input for Black's pricing model. The implied Black vol is the market-standard quote that reproduces observed swaption prices.

### Error 2: PV Annuity Factor
- **Kenji used:** 31.05 (from Q4 2025 valuation report)
- **Correct value:** 29.82 (COB 09-May-2026, confirmed by T. Nakamura)
- **Source of error:** Kenji used a stale annuity factor from the prior quarter because the current Bloomberg snap was not yet available when he started his analysis. The Q4 figure is explicitly marked as superseded in Exhibit A.

### Impact Quantification

Both errors inflate the swaption price:
1. Higher volatility (4.12% vs 3.46%) increases the time value of the option, pushing the price higher.
2. Higher annuity factor (31.05 vs 29.82) acts as a direct multiplier on the option payoff, further inflating the price.

The combined effect produces Kenji's price of 1.82 versus the correct price of 1.3767 — an overstatement of approximately 0.44 per unit notional, or about 32%.

### Recommendation
Kenji's preliminary pricing should not be used for the risk book. The correct inputs are the implied Black vol (3.46%) and the current annuity factor (29.82), both sourced from confirmed market data as of COB 09-May-2026.