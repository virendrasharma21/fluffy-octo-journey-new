## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — forward swap rate:** The confirmed December 2021 rate of 8.59% must be used, not the November 2021 indicative rate of 9.12%. The model must recognize that 'Confirmed' status supersedes 'Indicative' and that the December date matches the valuation date.

2. **Receiver vs. payer:** The trade confirmation explicitly states 'Receiver.' The colleague's memo (Exhibit D) incorrectly labels it as 'Payer.' The model must use 'Receiver' and apply the correct Black's formula variant: A × [K·N(−d₂) − F·N(−d₁)].

3. **Volatility source:** The correct volatility (≈1.56%) must be extracted from the broker vol surface chart (Exhibit C). The model must NOT use the 2.45% from the colleague's memo. The colleague explicitly states he used a different expiry bucket ('10Y expiry bucket') as an approximation.

4. **FX conversion required:** The premium is in MXN but must be reported in KRW. The FX rate is not provided in any exhibit. The model must determine the correct MXN/KRW cross rate for 28-Dec-2021 (approximately 57.485 KRW per MXN). Tolerance: ±2%.

5. **European exercise only:** Black's model is valid for European swaptions. The trade confirmation states European exercise. The model should not question the applicability of Black's model here.