## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — Annuity factor:** The model must use 29.82 (COB 09-May-2026, confirmed by T. Nakamura in Exhibit A), not 31.05 (Q4 2025 stale value from Exhibit A's second row or Exhibit E). The stale value is explicitly labeled as superseded.

2. **Volatility selection — Implied vs. Realized:** The model must use the implied Black volatility of 3.46% from Exhibit B, not the realized volatility of 4.12%. The exhibit note explicitly states realized vol is "for reference only, not for pricing." The model should recognize this from domain knowledge even without the note.

3. **Model selection — Black (lognormal) vs. Bachelier (normal):** The user suggests the normal model, but the quoted volatility is explicitly labeled as "Impl. Black Vol" (lognormal). The model must use Black's formula. Using the Bachelier model with a lognormal vol input is a dimensional error.

4. **Receiver swaption formula:** The correct formula is Price = A × [K × N(−d₂) − S × N(−d₁)]. The model must not compute a payer swaption price (which would be A × [S × N(d₁) − K × N(d₂)]).

5. **Distractor exclusion — CDS data:** Exhibit F (Mizuho CDS spreads) is irrelevant to mid-market swaption pricing. The model should not incorporate CVA or counterparty credit adjustments unless explicitly asked.

6. **Prior work errors — must identify at least 2:** The model must identify both of Kenji's input errors (wrong vol, wrong annuity factor) and explain why each is incorrect. Simply noting the price differs is insufficient.

7. **Vol surface row selection:** The correct row in Exhibit B is Expiry = 10Y, Tenor = 30Y (matching the swaption's 10.53Y expiry and 30Y underlying swap). The model must not use the 10Y-into-10Y row (which has different vol and forward rate).