# RLVR Evaluation Report — `case_9_seeds_case_1`

**Evaluated:** 2026-06-01T11:34:17Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_9_seeds\case_9_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 51 |
| Pass | 21 |
| Fail | 14 |
| Skip | 14 |
| Warn | 2 |
| Raw score | 59.5% |
| Weighted score | 66.0% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 40.0% | 2/3/12/0 |
| 2 | Extraction Verification | 76.5% | 13/4/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 40.0% | 4/6/2/0 |
| 5 | Structural Verification | 60.0% | 2/1/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 67.3% | 19 | 13 | 0 |
| Reasoning & Reflexivity | 58.0% | 6 | 9 | 0 |
| structural | 63.6% | 2 | 1 | 2 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_016` | `eq:cds-par-spread` | Intermediate 'dt' in Cds Par Spread | expected=0.25 model=None rel_err=0.0% context=s = λ × (1 − R) ... 0.3304 × 0.6107 = 0.201775 |
| Formula Verification | `int_017` | `eq:cds-par-spread` | Intermediate 'pv_protection' in Cds Par Spread | expected=0.386770790586634 model=None rel_err=0.0% context=s = λ × (1 − R) ... 0.3304 × 0.6107 = 0.201775 |
| Formula Verification | `int_018` | `eq:cds-par-spread` | Intermediate 'pv01' in Cds Par Spread | expected=1.8387635771020328 model=None rel_err=0.0% context=s = λ × (1 − R) ... 0.3304 × 0.6107 = 0.201775 |
| Extraction Verification | `ext_026` | `eq:cds-premium-leg` | Correctly extract var:k-year-survival-probabilities | context=Sum of (Accrual × Survival × Discount) for periods 1 to 51: 6.863051 |
| Extraction Verification | `ext_027` | `eq:cds-premium-leg` | Correctly extract var:observed-discount-factors | context=Sum of (Accrual × Survival × Discount) for periods 1 to 51: 6.863051 |
| Extraction Verification | `ext_029` | `eq:cds-premium-leg` | Correctly extract var:accrual-period-fractions | context=Sum of (Accrual × Survival × Discount) for periods 1 to 51: 6.863051 |
| Extraction Verification | `ext_030` | `eq:cds-par-spread` | Correctly extract var:cds-maturity | context=s = λ × (1 − R) = 0.3304 × 0.6107 = 0.201775 = 20.18% |
| LLM Judge | `ic_003` | `eq:break-even-inflation` | Both yields should be for bonds of the same maturity and same issuer (e.g., both | The response does not mention that both yields should be for bonds of the same maturity and same issuer to isolate infla |
| LLM Judge | `ic_004` | `eq:break-even-inflation` | The BEI includes both expected inflation and an inflation risk premium. It is no | The response does not discuss that BEI includes an inflation risk premium beyond expected inflation, nor does it mention |
| LLM Judge | `ic_009` | `eq:duration-times-spread-dts` | DTS is primarily used for corporate bonds and credit instruments where spread ri | The response does not discuss that DTS is primarily used for corporate bonds/credit instruments and is less meaningful f |
| LLM Judge | `ic_010` | `eq:duration-times-spread-dts` | DTS is most useful when spread changes are proportional rather than absolute. Em | The response does not discuss the empirical observation that wider-spread bonds tend to have larger absolute spread chan |
| LLM Judge | `ic_020` | `eq:cds-par-spread` | Quarterly payment frequency (dt = 0.25) is assumed, consistent with standard CDS | The response does not explicitly mention quarterly payment frequency (dt = 0.25) or standard CDS market conventions rega |
| LLM Judge | `ic_022` | `eq:cds-par-spread` | The non-separability insight of Duffie and Singleton (1999): hazard rate and rec | The response does not discuss the Duffie-Singleton (1999) non-separability insight that hazard rate and recovery rate ca |
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=13 vs ideal=27 steps with math |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=707 vs ideal=1636 words (43%) |
| Structural Verification | `struct_exhibit_references` | `all` | Response references exhibits at same level as ideal response | model=1 vs ideal=4 exhibit references |