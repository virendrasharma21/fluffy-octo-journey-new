## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — PV annuity factor**: The confirmed middle-office value of 21.32 (Appendix A) must be used, not the preliminary flat-curve value of 19.87 from J. Park's memo (Appendix F). The model must recognize that middle-office confirmation supersedes preliminary model runs.

2. **Source hierarchy — Forward swap rate**: The confirmed rate-lock value of 17.24% (Appendix B, dated 23-May-2026) must be used, not the stale indicative rate of 14.85% (Appendix E, dated 15-Dec-2025). The model must notice the date difference.

3. **Formula variant — Receiver vs Payer**: The trade ticket specifies a receiver swaption. The correct formula is: Price = A × [K × N(−d₂) − S × N(−d₁)]. J. Park's memo incorrectly uses the payer formula: Price = A × [S × N(d₁) − K × N(d₂)]. The model must apply the receiver formula based on the trade ticket, not follow the colleague's approach.

4. **Volatility type — Lognormal vs Normal**: The data table in Appendix B shows both lognormal and normal implied volatility. For Black's model, the lognormal (Black) volatility of 4.55% must be used, not the normal (Bachelier) volatility of 7.82%.

5. **Distractor exclusion — Credit data**: The CDS spreads, credit-adjusted swap rates, and CVA adjustments in Appendix E must not be incorporated into the Black's model swaption price. Black's model prices under the swap (annuity) measure without credit adjustment.