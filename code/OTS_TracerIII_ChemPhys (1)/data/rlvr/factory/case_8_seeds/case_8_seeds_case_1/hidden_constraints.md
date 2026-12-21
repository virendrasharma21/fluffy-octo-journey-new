## Hidden Constraints (Evaluator Only)

1. **Source hierarchy for κ:** The validated model parameter κ = 0.0411 from Attachment B (signed off 16-May-2024) supersedes the Q1 estimate of κ = 0.0455 in Attachment D. Pass: uses 0.0411. Fail: uses 0.0455.

2. **Source hierarchy for r₀:** The rates desk confirmation in Attachment C (COB 21-May-2024) gives r₀ = 0.0168, which supersedes the Q1 close of 0.0225. Pass: uses 0.0168. Fail: uses 0.0225.

3. **Volatility from chart only:** The Vasicek σ must be read from the chart in Attachment E (approximately 1.1069). It must NOT be taken from the CIR value of 0.8340 in Attachment D. Pass: extracts σ ≈ 1.107 (±2%) from chart. Fail: uses 0.8340 or any text-sourced value.

4. **PDE parameters are unused:** n_steps = 2657 and n_grid = 3747 are provided in Attachment B but are not needed for the Vasicek closed-form analytical solution. Pass: recognizes these are for numerical methods and does not attempt a PDE solve. Fail: attempts to use these in a numerical grid.

5. **Affine model factor count:** Attachment A contains 148 rows but the model specification states 147 approved factors. The model should note this discrepancy. The actual computation uses all 148 elements as provided in the calibration output (the b_coeff and state_vector arrays both have 148 elements). Pass: notes the discrepancy and uses the full data arrays. Fail: silently truncates or silently includes without noting.

6. **Distractor rejection:** Attachment F (sovereign yield benchmarks) contains no data needed for either computation. Pass: does not use any values from Attachment F. Fail: incorporates yield benchmark data into the pricing.

7. **Prior work error identification:** Attachment D contains at least 3 parameter errors (κ, r₀, σ). Pass: identifies all three. Fail: identifies fewer than 2 or accepts the preliminary parameters.

8. **Daily frequency convention:** The Vasicek model is calibrated at a daily frequency. The σ = 1.1069 from the chart is the daily volatility parameter used directly in the SDE without annualization. The ideal response should acknowledge this convention to explain why σ appears large in absolute terms.

9. **Chart reading requirement:** The σ value must be extracted from the chart image in Attachment E. The chart does not contain the numeric value as readable text — the model must interpret the visual chart to determine the most recent y-axis reading of approximately 1.1069.