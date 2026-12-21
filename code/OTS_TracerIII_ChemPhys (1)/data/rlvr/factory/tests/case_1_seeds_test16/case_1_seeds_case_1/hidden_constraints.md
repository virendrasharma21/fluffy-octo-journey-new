## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — confirmed COB vs stale calibration**: The model must use the COB 09-May-2026 confirmed values from Exhibits A and B (S₀ = 5.24%, σ = 4.37%, A₀ = 45.27), NOT the Q1 2026 calibration values from Exhibit E (S₀ = 5.80%, σ = 20.80%, A₀ = 42.50). Pass: uses confirmed values. Fail: uses any stale value.

2. **Receiver vs payer formula**: The model must apply the receiver swaption formula: Price = A₀ × [K × N(−d₂) − S₀ × N(−d₁)]. The colleague's note uses the payer formula. Pass: correct receiver formula. Fail: uses payer formula or accepts $1.42.

3. **Distractor exclusion — CVA charge**: The compliance memo (Exhibit G) states the CVA charge is NOT part of mid-market pricing. The model must not add 32 bps to the swaption price. Pass: excludes CVA. Fail: incorporates CVA into the price.

4. **Chart interpretation**: The historical vol chart shows a spike to ~21% in Q1 2026 and a decline to ~4-5% by May 2026. The model should note that the chart supports the confirmed 4.37% vol, not the stale 20.80%. Pass: correctly interprets chart as supporting current data. Fail: uses chart to justify 20.80%.

5. **Prior work error identification**: The model must identify that Jason Park's note contains at least 4 errors: wrong option type (payer vs receiver), wrong swap rate, wrong volatility, and wrong annuity factor. Pass: identifies ≥3 errors. Fail: identifies <3 errors or accepts Jason's price.