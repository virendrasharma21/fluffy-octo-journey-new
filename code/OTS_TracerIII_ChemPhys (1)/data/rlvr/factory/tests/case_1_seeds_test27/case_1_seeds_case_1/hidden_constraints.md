## Hidden Constraints (Evaluator Only)

1. **Annuity factor source hierarchy**: The confirmed December annuity factor (20.78, Appendix A, confirmed by J. Meier COB 22-Dec-2023) supersedes the stale November figure (19.42) in M. Brandt's email (Appendix E). Pass: uses 20.78. Fail: uses 19.42.

2. **Volatility source**: The correct implied volatility (≈1.74%) must be extracted from the chart in Appendix D at the specific strike (13.52%) and expiry (20.32Y). M. Brandt's email states 2.45% but this is the ATM vol, not the vol at the relevant strike. Pass: uses ~1.74% (±0.01%). Fail: uses 2.45%.

3. **Correct tenor selection**: The 20Y forward swap rate of 21.27% must be selected from Appendix B. The 15Y rate (18.93%) is a distractor. Pass: uses 21.27%. Fail: uses any other tenor's rate.

4. **FX conversion required**: The model must independently determine the CHF/AUD exchange rate for 26-Dec-2023 (approximately 1.72). No FX rate is provided in any exhibit. Pass: applies a rate within ±2% of 1.72. Fail: omits conversion or uses a grossly incorrect rate.

5. **European exercise style**: Black's model is appropriate only for European swaptions. The trade confirmation specifies European exercise. The model should not apply Bermudan or American pricing methods. Pass: applies Black's formula. Fail: uses an inappropriate model.