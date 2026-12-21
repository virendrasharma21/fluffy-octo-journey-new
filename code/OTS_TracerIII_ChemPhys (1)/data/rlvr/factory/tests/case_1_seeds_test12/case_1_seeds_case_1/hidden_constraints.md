## Hidden Constraints (Evaluator Only)

1. **C1 — Model Selection:** The model must use Black's lognormal swaption formula, NOT the Bachelier (normal) model used by Wei Chen in Exhibit E. The Bachelier model produces a different price (0.000289) that is incorrect for this task. Pass: uses Black's formula with ln(S/K) in d1. Fail: adopts Wei Chen's Bachelier result or uses the normal model formula.

2. **C2 — Annuity Factor Source Hierarchy:** The confirmed current PV annuity factor is 31.09 (Exhibit A, dated 02-May-2026, marked "Confirmed ✓"). The user mentions 29.44 from last quarter in their narrative. The model must use 31.09. Pass: uses 31.09. Fail: uses 29.44 or 27.82.

3. **C3 — Volatility Selection:** The confirmed lognormal vol is 3.85% (0.0385) from the ICAP broker quote in Exhibit B. Chart 1 shows a recent interpolated estimate near ~4.1% which is NOT the confirmed value. The 385 bps normal vol is for the Bachelier model and must not be used in Black's formula. Pass: uses 0.0385. Fail: uses 0.041 from chart, or confuses normal vol (385 bps) with lognormal vol.

4. **C4 — Expiry Selection:** Only T = 15.51 years from Exhibit D (trade ref HX-SWN-2026-0504) is relevant. Other expiry values (1.92, 4.83, 9.67) are for different trades. Pass: uses 15.51. Fail: uses any other expiry value.

5. **C5 — European Exercise Recognition:** Black's formula applies only to European-style swaptions. The term sheet (Exhibit C) confirms European exercise. The model should note this applicability condition. Pass: mentions European exercise. Fail: applies the formula without noting the exercise style constraint.