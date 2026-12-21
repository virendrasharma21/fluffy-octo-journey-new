# RLVR Evaluation Report — `case_9_seeds_case_2`

**Evaluated:** 2026-06-01T10:41:45Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_9_seeds\case_9_seeds_case_2\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 51 |
| Pass | 20 |
| Fail | 12 |
| Skip | 14 |
| Warn | 5 |
| Raw score | 60.8% |
| Weighted score | 58.7% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 20.0% | 1/4/12/0 |
| 2 | Extraction Verification | 82.4% | 14/3/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 50.0% | 5/5/2/0 |
| 5 | Structural Verification | 50.0% | 0/0/0/5 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 63.4% | 20 | 12 | 0 |
| Reasoning & Reflexivity | 44.0% | 6 | 9 | 0 |
| structural | 50.0% | 0 | 0 | 5 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `gt_001` | `eq:break-even-inflation` | Correct numeric output for Break Even Inflation | expected=0.0822 model=0.0806 rel_err=1.94647202% context=BEI = 13.59% − 5.53% = **8.06%** (or 806 bps) |
| Formula Verification | `int_016` | `eq:cds-par-spread` | Intermediate 'dt' in Cds Par Spread | expected=0.25 model=None rel_err=0.0% context=Par Spread = (1 - R) × λ = 0.6260 × 0.2664 = 0.166766 |
| Formula Verification | `int_017` | `eq:cds-par-spread` | Intermediate 'pv_protection' in Cds Par Spread | expected=0.41372292017152634 model=None rel_err=0.0% context=Par Spread = (1 - R) × λ ... risk-free rate cancels out |
| Formula Verification | `int_018` | `eq:cds-par-spread` | Intermediate 'pv01' in Cds Par Spread | expected=2.399157504322824 model=None rel_err=0.0% context=Par Spread = (1 - R) × λ = 0.6260 × 0.2664 = 0.166766 |
| Extraction Verification | `ext_006` | `eq:break-even-inflation` | Correctly extract var:real-yield | context=Real Yield (ILB, cc): 553 bps (5.53%) |
| Extraction Verification | `ext_028` | `eq:cds-par-spread` | Correctly extract var:risk-free-rate-2 | context=Par Spread = (1 - R) × λ ... risk-free rate cancels out |
| Extraction Verification | `ext_030` | `eq:cds-par-spread` | Correctly extract var:cds-maturity | context=No mention of CDS maturity value 11.09 anywhere in the response |
| LLM Judge | `ic_004` | `eq:break-even-inflation` | The BEI includes both expected inflation and an inflation risk premium. It is no | The response does not mention that BEI includes an inflation risk premium in addition to expected inflation, nor does it |
| LLM Judge | `ic_009` | `eq:duration-times-spread-dts` | DTS is primarily used for corporate bonds and credit instruments where spread ri | The response does not discuss that DTS is primarily used for corporate/credit instruments and is less meaningful for ris |
| LLM Judge | `ic_010` | `eq:duration-times-spread-dts` | DTS is most useful when spread changes are proportional rather than absolute. Em | The response does not discuss the proportional spread change assumption or the empirical evidence that DTS is a better p |
| LLM Judge | `ic_020` | `eq:cds-par-spread` | Quarterly payment frequency (dt = 0.25) is assumed, consistent with standard CDS | The response does not explicitly state or assume quarterly payment frequency (dt = 0.25) for the par spread calculation  |
| LLM Judge | `ic_022` | `eq:cds-par-spread` | The non-separability insight of Duffie and Singleton (1999): hazard rate and rec | The response does not discuss the non-separability insight of Duffie and Singleton (1999) — that hazard rate and recover |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=7, prompt=7, ideal=8 |
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=22 vs ideal=33 steps with math |
| Structural Verification | `struct_dependency_chain` | `all` | Cross-step dependency citations at same level as ideal response | model=4 vs ideal=10 dependency citations |
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=781 vs ideal=1486 words (53%) |
| Structural Verification | `struct_exhibit_references` | `all` | Response references exhibits at same level as ideal response | Found 0 exhibit reference(s) (fallback) |