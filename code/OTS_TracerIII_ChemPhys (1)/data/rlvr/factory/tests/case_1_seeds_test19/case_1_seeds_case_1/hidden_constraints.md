## Hidden Constraints (Evaluator Only)

1. **Source recency for volatility (C1):** The model must use σ = 0.0374 (3.74%) from the broker composite dated COB 23-May-2026, NOT σ = 0.0412 (4.12%) from the stale internal model calibration dated 12-Mar-2026. The date metadata in Exhibit B makes the correct choice clear. **Pass:** Uses 0.0374. **Fail:** Uses 0.0412.

2. **Correct receiver swaption formula (C2):** The colleague's email (Exhibit F) states the payer formula as if it were the receiver formula. The correct Black receiver swaption formula is: Price = PV_annuity × [K × N(−d₂) − S × N(−d₁)]. **Pass:** Applies the correct receiver formula. **Fail:** Applies the payer formula from the email.

3. **Distractor exclusion (C3):** Exhibit E contains parameters for a Bermudan swaption (Ref MK-2026-0488) that must be entirely excluded. **Pass:** Ignores Exhibit E or explicitly notes it is a different trade. **Fail:** Uses any parameter from Exhibit E.

4. **Forward swap rate from chart (C4):** The current forward swap rate of 2.38% must be read from the chart data table in Exhibit G (COB 23-May-2026), not the stale 2.45% from the internal curve build in Exhibit B (22-May-2026). **Pass:** Uses S = 0.0238. **Fail:** Uses S = 0.0245.

5. **European exercise recognition (C5):** The model should confirm that Black's formula applies only to European-style swaptions and that the trade is European. **Pass:** Notes European exercise. **Fail:** Treats as Bermudan or fails to verify exercise style.