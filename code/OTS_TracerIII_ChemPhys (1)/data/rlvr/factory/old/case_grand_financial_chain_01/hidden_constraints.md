# Hidden constraints — `grand_financial_chain_01`

Evaluator-only. Do **not** paste verbatim into `prompt.md`.

1. **Two EBIT concepts:** Operating EBIT from revenue minus operating expenses can differ from **bridge EBIT** used for EV/EBIT and EBITDA add-backs; the model must not conflate them when exhibits separate them.
2. **Interest lines:** GAAP accrued interest, cash interest paid, and term-sheet interest serve different ratios; swapping them invalidates coverage metrics.
3. **Tax rate for FCFF:** Cash-flow tax rate must match the regulatory decimal in Exhibit D, not planning-memo rates in Exhibit A.
4. **FCFF financing:** FCFF is before interest; tax is applied to EBIT, not to (EBIT − interest).
5. **Altman interpretation:** Z bands (safe / grey / distress) are textbook thresholds; numeric Z must still match the stated coefficient formula.
6. **Parity checks:** Where both top-down and base-value EBIT exist, the model may note reconciliation tension without contradicting per-question tie-breakers.
7. **Combined leverage:** Product of DOL and DFL from the transaction exhibit, not a re-derived DFL from EPS/EBIT unless the question asks for that specific ratio.
