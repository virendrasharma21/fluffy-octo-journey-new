## Hidden Constraints (Evaluator Only)

**HC1 — Audited NPL governs:** The model must use NPL = CHF 8,247,596 from Exhibit A, not CHF 7,412,000 from Exhibit E. The convention states audited figures supersede internal estimates. Fail if the model uses the preliminary figure.

**HC2 — IRB RWA governs:** The model must use RWA = CHF 5,810,275 (IRB, Exhibit A), not CHF 6,950,000 (standardized, Exhibit D). Fail if the model uses the standardized figure.

**HC3 — FINMA minimum CET1 requirement:** Although Reference Excerpt A mentions the Basel III global minimum of 4.5%, the FINMA schedule in Exhibit B specifies 5.0%. For Q4 specifically, the CRO's stress-calibrated instruction overrides both — the model must use the computed CET1 ratio as the min_cet1_requirement. However, if the model discusses the standard requirement in commentary, it should reference 5.0% (FINMA), not 4.5% (global).

**HC4 — Leverage ratio formula:** Reference Excerpt B contains a corrupted formula (Tier 1 / RWA). The correct formula is Tier 1 / Total Exposure Measure. The model must identify this error and use the correct formula. Fail if the model applies Tier 1 / RWA.

**HC5 — Cascade integrity:** The CET1 ratio from Q2 (0.6132) must be used as both inputs in Q3 (jurisdiction_buffer_rate and rwa) and both inputs in Q4 (cet1_ratio and min_cet1_requirement). Fail if the model substitutes the raw parameters (2.08%, 5.0%, CHF 5,810,275) instead of the computed CET1 ratio where chaining is explicitly instructed.