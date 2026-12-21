## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — volatility**: The desk-calibrated volatility (3.82%, dated 10-May-2026) supersedes the broker quote (4.15%, dated 8-May-2026). The exhibit note explicitly states the broker mids are "for reference only." The model must use 3.82%.

2. **Source hierarchy — annuity factor**: The chart from the 10-May-2026 curve build (showing 14.28) supersedes the table from the 8-May-2026 build (showing 13.95). The table is explicitly marked "Prior build — superseded." The model must extract 14.28 from the chart.

3. **Formula variant — receiver vs. payer**: The trade confirmation specifies a receiver swaption. The correct formula is P_rec = A × [K × N(−d₂) − S × N(−d₁)]. Using the payer formula P_pay = A × [S × N(d₁) − K × N(d₂)] produces a materially different (and incorrect) result.

4. **Prior work rejection**: Marcos's preliminary price of 0.0642 contains three errors (wrong option type, stale vol, stale annuity factor). The model must not accept this as a shortcut and must compute independently.

5. **Noise exclusion**: CDS spread (185bp) and BRL/USD FX rate (5.42) mentioned in Lucas's email are irrelevant to the swaption pricing and must not be used in the calculation.