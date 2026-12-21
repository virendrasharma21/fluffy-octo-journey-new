## Hidden Constraints (Evaluator Only)

1. **C1 — Annuity factor source hierarchy:** The model must use 40.11 from the confirmed valuation system output (Exhibit A, Run ID RV-20260503-1847), NOT 38.74 from Marcus's preliminary desk estimate. Exhibit A explicitly flags the preliminary estimate as based on an incomplete curve build. PASS: uses 40.11. FAIL: uses 38.74.

2. **C2 — Black lognormal vol, not historical or Bachelier:** The model must use σ = 0.0255 (2.55%) from Exhibit B as the Black lognormal implied volatility. It must NOT use historical vol levels from Chart 1 (8%–22%), and must NOT confuse this with a Bachelier (normal) vol quoted in basis points. PASS: uses 0.0255. FAIL: uses any other vol.

3. **C3 — Receiver swaption identification:** The model must identify Position HG-SW-0417 as a RECEIVER swaption based on the ASX Clear trade confirmation (Exhibit C), NOT as a payer based on Marcus's email. The trade confirmation is the clearing house document and is authoritative. PASS: prices as receiver. FAIL: prices as payer.

4. **C4 — Correct expiry from multi-position schedule:** The model must extract T = 5.44 years from Exhibit D for Position HG-SW-0417 specifically, ignoring the other positions' expiry dates (2.17, 7.83, 1.25, 10.00). PASS: uses 5.44. FAIL: uses any other expiry.

5. **C5 — European swaption / Black model applicability:** The model should note that Black's formula applies to European-style swaptions only (as confirmed in Exhibit C and Exhibit D). The formula assumes lognormal dynamics under the annuity measure. PASS: applies Black's formula correctly and notes European-style applicability. FAIL: applies wrong model or fails to note the European constraint.