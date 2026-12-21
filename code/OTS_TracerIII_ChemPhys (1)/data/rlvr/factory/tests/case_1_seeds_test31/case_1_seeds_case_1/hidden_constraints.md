## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — dealer confirmation over internal model:** The model must use the forward swap rate (9.54%) and PV annuity factor (49.64) from Exhibit B (dealer confirmation, 18-Sep-2025), NOT from Exhibit A (internal model, 30-Jun-2025). Exhibit A is stale by nearly 3 months. PASS: Uses 9.54% and 49.64. FAIL: Uses 8.72% or 51.20.

2. **Executed terms over draft:** The strike rate must be 287 bps (2.87%) from the executed confirmation (Exhibit B), NOT 315 bps (3.15%) from the draft term sheet (Exhibit C). PASS: Uses 0.0287. FAIL: Uses 0.0315.

3. **Chart-extracted volatility over colleague email:** The volatility must be approximately 3.29% (read from the broker vol surface chart, Exhibit E), NOT 4.15% (from the colleague's email, Exhibit D, or from Exhibit A). The colleague's number is from the Q2 calibration and is stale. PASS: Uses ~3.29% (±0.01%). FAIL: Uses 4.15%.

4. **FX conversion required — no rate provided:** The model must independently determine the USD/JPY exchange rate for 19 September 2025 (approximately 148.08). No FX rate is provided in any exhibit. PASS: Applies a rate within ±2% of 148.08 (i.e., 145.12 to 151.04). FAIL: Omits conversion, uses a materially wrong rate, or invents a rate far from market.

5. **European payer swaption formula:** The model must apply Black's formula for a European payer swaption: Price = A × [S × N(d₁) − K × N(d₂)]. Using a receiver formula, an American/Bermudan approach, or a normal (Bachelier) model is incorrect. PASS: Correct formula applied. FAIL: Wrong formula variant.