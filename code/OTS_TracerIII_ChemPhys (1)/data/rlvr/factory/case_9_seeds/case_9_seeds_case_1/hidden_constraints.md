1. **Source hierarchy — nominal yield:** The confirmed bond analytics (Attachment A, stamped COB 17-Feb-2026, confirmed by J. Nakamura) supersede the draft report value. Model must use 17.33%, not 18.33%. Pass: uses 0.1733. Fail: uses 0.1833.

2. **Formula variant — spread duration:** The correct spread duration formula uses 2 × P₀ × Δs in the denominator (central difference approximation). Marcus's memo and its desk convention footnote both reinforce the wrong formula without the factor of 2. Pass: model uses 2× in denominator. Fail: model follows Marcus's formula.

3. **Spread selection — DTS vs CDS premium leg:** Two spread values are present: Z-spread (3307 bps = 0.3307) and OAS (1687 bps = 0.1687). DTS uses the Z-spread; the CDS premium leg uses the OAS (contractual CDS spread). Pass: model uses 0.3307 for DTS and 0.1687 for CDS premium leg. Fail: model confuses the two.

4. **Data provenance — CDS par spread parameters:** Marcus uses r = 15.20% and R = 45%. The confirmed credit desk parameters (Attachment C, dated 17-Feb-2026) show r = 17.95% and R = 38.93%. Pass: model uses confirmed values. Fail: model uses Marcus's stale values.

5. **Swap direction — is_payer flag interpretation:** is_payer = 0.1353 < 1, meaning receiver swap. The swap confirmation (Attachment E) explicitly states the convention. Marcus labels it as payer. Pass: model computes PV = Floating − Fixed = +$290,274. Fail: model computes PV = Fixed − Floating = −$290,274.

6. **Prior work error identification:** Model must identify at least 4 of the 5 discrepancies between Marcus's memo and the correct calculations. Pass: ≥4 errors flagged with correct explanations. Fail: <3 errors identified or errors accepted without verification.

7. **Cascade dependency — Q2 feeds Q3:** Model must compute spread duration correctly in Q2 before using it in Q3 for DTS. Pass: Q3 uses the Q2 result. Fail: Q3 uses Marcus's spread duration or an independently wrong value.