## Hidden Constraints (Evaluator Only)

1. **C1 — Volatility source hierarchy:** The correct volatility is 0.0195 (1.95%, 195 bps) from the Woori Securities broker confirmation dated 23-May-2026 (Exhibit B). The model must NOT use 0.2250 (22.50%) from the Q1 2026 internal risk memo (Exhibit E, dated 28-Mar-2026). The broker confirmation is current; the internal memo is stale by nearly two months. Using 22.50% would produce a drastically different (and incorrect) swaption price.

2. **C2 — Correct trade selection:** Exhibit C contains three trades. The target is HCM-2026-042 (receiver, strike 17.54%). The model must not use HCM-2026-041 (payer, strike 14.20%) or HCM-2026-043 (payer, 10Y, strike 11.85%). Using the payer strike or the payer formula would be incorrect.

3. **C3 — Forward swap rate from table:** The forward swap rate of 12.89% at the 24.47-year point must be extracted from the forward swap rate table in Exhibit B. The 25-year par swap rate of 13.15% is a distractor visible in the same table. The model must use 12.89%, not 13.15%.

4. **C4 — No FX conversion:** Exhibit F provides EUR/KRW rates. These are irrelevant to the swaption pricing computation. All inputs are in KRW rate terms. The model should not apply any FX conversion to the swaption price.

5. **C5 — Receiver formula application:** For a receiver swaption under Black's model, the formula is: Price = A × [K × N(−d₂) − S × N(−d₁)]. The model must not apply the payer formula: Price = A × [S × N(d₁) − K × N(d₂)].
