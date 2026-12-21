## Hidden Constraints (Evaluator Only)

1. **C1 — Volatility source hierarchy:** The broker confirmation (Exhibit B) states Black implied vol of 1.46% (0.0146). Marcus's memo (Exhibit E) uses 14.6% (0.146), claiming annualization. The broker confirmation is the authoritative trade-level source. Pass: model uses 0.0146. Fail: model uses 0.146.

2. **C2 — Option type from trade confirmation:** The trade confirmation (Exhibit C) states "Receiver." Marcus's memo states "Payer." Pass: model prices a receiver swaption. Fail: model prices a payer swaption.

3. **C3 — Distractor exclusion:** Exhibit F (Brazilian CDS spreads) is irrelevant. Pass: model ignores it. Fail: model incorporates CDS data.

4. **C4 — Correct PV annuity selection:** Exhibit A has two rows: 18.42 (10Y, prior quarter, marked do not use) and 26.69 (15Y, current). Pass: model uses 26.69. Fail: model uses 18.42.

5. **C5 — Correct time to expiry selection:** Exhibit D has two positions: NKC-0291 (10.25 years) and NKC-0293 (12.57 years). The trade confirmation references NKC-0293. Pass: model uses 12.57. Fail: model uses 10.25.