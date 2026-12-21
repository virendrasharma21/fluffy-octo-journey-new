# RLVR Evaluation Report — `3373073ee382`

**Evaluated:** 2026-04-12T10:34:23Z  
**Response:** `data/rlvr/factory/case_3373073ee382/ideal_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 399 |
| Pass | 68 |
| Fail | 36 |
| Skip | 199 |
| Warn | 96 |
| Raw score | 65.4% |
| Weighted score | 75.7% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 22/0/76/0 |
| 2 | Extraction Verification | 61.1% | 11/7/0/69 |
| 3 | Categorical Coverage | 51.7% | 31/29/0/25 |
| 4 | LLM Judge | 0.0% | 0/0/123/0 |
| 5 | Structural Verification | 100.0% | 4/0/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail |
|---|---|---|---|
| Domain Knowledge | 72.9% | 64 | 36 |
| Reasoning & Reflexivity | 74.8% | 53 | 29 |
| structural | 100.0% | 4 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description |
|---|---|---|---|
| Extraction Verification | `trap_005` | `eq:operating-margin` | Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as  |
| Extraction Verification | `trap_011` | `eq:interest-coverage` | Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as  |
| Extraction Verification | `trap_016` | `eq:interest-coverage-ratio` | Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as  |
| Extraction Verification | `trap_021` | `eq:fcff` | Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as  |
| Extraction Verification | `trap_026` | `eq:altman-z-score` | Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as  |
| Extraction Verification | `trap_031` | `eq:return-on-capital-employed-roce` | Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as  |
| Extraction Verification | `trap_036` | `eq:free-cash-flow-to-firm-fcff` | Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as  |
| Categorical Coverage | `ec_033` | `eq:ev-over-ebit` | If ebit_val is zero, division by zero occurs. |
| Categorical Coverage | `ec_034` | `eq:ev-over-ebit` | If ebit_val is negative, the resulting multiple is negative and typically not us |
| Categorical Coverage | `ec_036` | `eq:ev-over-ebit` | Very small positive EBIT produces very large multiples, potentially indicating o |
| Categorical Coverage | `ec_044` | `eq:interest-coverage` | If interest_expense is zero, division by zero occurs. |
| Categorical Coverage | `ec_047` | `eq:interest-coverage` | Very small interest_expense with large EBIT produces extremely high ratios that  |
| Categorical Coverage | `ec_054` | `eq:interest-coverage-ratio` | If interest_expense approaches zero, the ratio approaches positive or negative i |
| Categorical Coverage | `ec_067` | `eq:fcff` | Negative FCFF indicates the firm requires external capital to fund operations an |
| Categorical Coverage | `ec_068` | `eq:fcff` | If EBIT is negative and tax_rate > 0, the formula computes EBIT×(1−T) which incr |
| Categorical Coverage | `ec_076` | `eq:altman-z-score` | If total_assets is zero, division by zero occurs in X1, X2, X3, and X5. |
| Categorical Coverage | `ec_077` | `eq:altman-z-score` | If total_liabilities is zero, division by zero occurs in X4. |
| Categorical Coverage | `ec_079` | `eq:altman-z-score` | Very high market_cap relative to total_liabilities can produce very high X4, pot |
| Categorical Coverage | `ec_080` | `eq:altman-z-score` | The X3 term (EBIT/Total Assets) has the largest coefficient (3.3), so operating  |
| Categorical Coverage | `ec_087` | `eq:return-on-capital-employed-roce` | If capital_employed approaches zero from the positive side, ROCE approaches posi |
| Categorical Coverage | `ec_100` | `eq:free-cash-flow-to-firm-fcff` | If tax_rate is 0, NOPAT equals EBIT (no tax shield on debt either). |
| Categorical Coverage | `ec_102` | `eq:free-cash-flow-to-firm-fcff` | If EBIT is negative and tax_rate > 0, the formula assumes the tax benefit of los |
| Categorical Coverage | `ec_112` | `eq:financial-leverage` | If pct_delta_ebit = 0, division by zero occurs. |
| Categorical Coverage | `ec_113` | `eq:financial-leverage` | If pct_delta_eps = 0 while pct_delta_ebit ≠ 0, DFL = 0, which is unusual and may |
| Categorical Coverage | `ec_114` | `eq:financial-leverage` | If both are negative, DFL is positive (leverage amplifies declines symmetrically |
| Categorical Coverage | `ec_115` | `eq:financial-leverage` | If signs differ, DFL is negative, which can occur near the financial break-even  |
| Categorical Coverage | `ec_122` | `eq:equity-check-multiple-of-ebitda` | If ebitda_val is zero, a ZeroDivisionError will be raised. |
| Categorical Coverage | `ec_144` | `eq:cash-interest-coverage` | If cash_interest approaches 0, the ratio approaches positive or negative infinit |
| Categorical Coverage | `ec_145` | `eq:cash-interest-coverage` | Division by zero occurs if cash_interest is exactly 0. |
| Categorical Coverage | `ec_153` | `eq:fixed-charge-coverage` | If denominator (interest + scheduled_amortization + lease_payments) equals zero, |
| Categorical Coverage | `ec_186` | `eq:ev-over-ebitda` | If ebitda_val is zero, division by zero occurs and the function will raise an er |
| Categorical Coverage | `ec_197` | `eq:combined-leverage` | If both DOL and DFL are 1.0, DCL = 1.0, meaning EPS changes proportionally with  |
| Categorical Coverage | `ec_198` | `eq:combined-leverage` | If DOL or DFL is negative (firm operating below breakeven or EBIT below interest |
| Categorical Coverage | `ec_199` | `eq:combined-leverage` | If either factor is zero, DCL is zero. |
| Categorical Coverage | `ec_218` | `eq:sponsor-cash-on-cash-return` | If sponsor_equity_invested is exactly zero, division by zero error occurs. |
| Categorical Coverage | `ec_228` | `eq:ebit-from-base-values` | If taxes are negative (tax benefit), EBIT will be lower than net_income + intere |