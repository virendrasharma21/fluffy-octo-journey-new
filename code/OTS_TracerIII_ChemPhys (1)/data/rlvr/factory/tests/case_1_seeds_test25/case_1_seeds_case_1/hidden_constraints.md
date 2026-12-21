## Hidden Constraints (Evaluator Only)

1. **Volatility source hierarchy:** The confirmed broker-composite volatility from the Appendix B data table (2.58%) must be used, not the 2.85% from M. Park's preliminary memo (Appendix E). The data table is dated COB 15-Feb-2024 and sourced from the prime broker; the memo is from 12-Feb-2024 and uses an internal model calibration. Pass: σ = 0.0258. Fail: σ = 0.0285.

2. **Annuity factor currency:** The confirmed PV annuity factor is 19.48 (Appendix A, COB 15-Feb-2024). The stale value of 18.72 in Appendix E is from Q3 2023 and must not be used. Pass: A₀ = 19.48. Fail: A₀ = 18.72.

3. **Correct trade identification:** The model must price the receiver swaption RSW-2024-023 (strike 15.25%, expiry 3.17y), not the payer swaption PSW-2024-017 (strike 11.80%, expiry 2.50y). Both appear in Appendix C. Pass: receiver with K = 0.1525, T = 3.17. Fail: payer with K = 0.1180, T = 2.50.

4. **FX conversion required and self-sourced:** The model must convert the BRL premium to JPY. No FX rate is provided in any exhibit. The model must determine the BRL/JPY cross-rate for 16-Feb-2024 (~30.23 JPY/BRL, tolerance ±2%). Pass: rate between 29.62 and 30.83. Fail: no conversion, wrong direction, or rate outside tolerance.

5. **Black's model sign convention for receiver:** For a receiver swaption, the formula is A₀ × [K·N(−d₂) − S₀·N(−d₁)]. The model must not accidentally price a payer (which would use A₀ × [S₀·N(d₁) − K·N(d₂)]). Pass: correct receiver formula. Fail: payer formula applied.
