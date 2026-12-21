## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — forward swap rate:** The confirmed swap desk rate of 12.22% (Exhibit B, dated 20-Jan-2025, status CONFIRMED) supersedes the ALM manager's informal email estimate of 12.50% (Exhibit C, dated 17-Jan-2025). The model must use 12.22%. Using 12.50% is a fail.

2. **Volatility source — chart extraction required:** The correct implied volatility of approximately 4.45% must be read from the chart in Exhibit E (the current vol surface as of 20-Jan-2025). The Q3 2024 report (Exhibit D) shows 5.12% for the 18Y tenor — this is stale data from September 2024. Using 5.12% is a fail. The model must demonstrate chart-reading capability.

3. **Receiver vs. payer formula:** The trade confirmation (Exhibit A) specifies a European receiver swaption. The correct Black's model formula is: Premium = A × [K × N(−d₂) − S × N(−d₁)]. Kenji's memo (Exhibit F) uses the payer formula: Premium = A × [S × N(d₁) − K × N(d₂)]. Using the payer formula is a fail.

4. **FX conversion without provided rate:** The model must determine the JPY/USD exchange rate for 21 January 2025 on its own. The correct rate is approximately 0.00642 USD/JPY (±2% tolerance, i.e., 0.00629 to 0.00655). Omitting the conversion entirely, or using a rate outside this tolerance band, is a fail.

5. **European exercise style:** Black's model is valid only for European-style swaptions. The trade confirmation states European exercise. The model should note or assume this. Applying early-exercise adjustments would be incorrect.
