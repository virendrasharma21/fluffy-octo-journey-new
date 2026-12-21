## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — Annuity factor:** The April 2023 rate analytics report (A₀ = 49.21) supersedes the March 2023 derivatives desk memo (47.85). The model must use 49.21. Using 47.85 is a fail on data selection.

2. **Source hierarchy — Strike rate:** The confirmed April 2023 trade ticket (K = 4.86%) supersedes the September 2022 indicative term sheet (5.20%). The model must use 0.0486.

3. **Chart extraction — Volatility:** The correct implied volatility is 2.56% (0.0256), readable from the volatility surface chart at the 26Y expiry × 10Y tenor intersection. Kenji Tanaka's email states 3.42% — this is wrong. The model must extract the value from the chart, not from the email.

4. **FX conversion required:** The swaption value is in SEK; the reporting currency is AUD. The model must independently determine the SEK/AUD rate for 28-Apr-2023 (≈ 0.1468, tolerance ±2%) and convert. No FX rate is provided in any exhibit.

5. **European exercise only:** Black's model is valid for European swaptions. The trade confirmation explicitly states European exercise. The model should note this assumption.