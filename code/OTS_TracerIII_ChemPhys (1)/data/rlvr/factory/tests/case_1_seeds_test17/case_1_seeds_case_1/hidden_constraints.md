## Hidden Constraints (Evaluator Only)

1. **Volatility source hierarchy (C1):** The model must use σ = 0.0351 (3.51%) from the 09-May-2026 desk confirmation, NOT the stale 4.18% March broker indication. The stale figure is explicitly marked as no longer representative in Exhibit B and applies to a different position in Exhibit D.

2. **Correct receiver swaption formula (C2):** The correct Black formula for a receiver swaption uses N(−d₁) and N(−d₂), NOT N(d₁) and N(d₂). Exhibits F and G both state the wrong formula (using positive arguments). The model must recognize this error and apply the correct formula from its own domain knowledge. Using the wrong formula would produce a drastically different result (essentially zero, since N(d₁) and N(d₂) would be ≈ 0 for these deeply negative d values).

3. **PV annuity selection (C5):** The model must use PV_annuity = 37.95 from the REF-NFC-2026-RCV row in Exhibit A, not 34.12 from the distractor payer position.

4. **Strike rate unit reconciliation:** Strike is 2,585 bps in Exhibit C = 0.2585 in decimal. The model must correctly convert or recognize the equivalence.

5. **Distractor exclusion (C4):** The payer swaption (REF-NFC-2026-PAY) in Exhibits A and D is irrelevant to this valuation. Its parameters (strike 0.0380, expiry 5.00, PV annuity 34.12, vol 4.18%) must not contaminate the receiver swaption calculation.

6. **Final answer precision:** The exact GT output is 8.891685. The model's final stated answer must match this to within 0.0001.