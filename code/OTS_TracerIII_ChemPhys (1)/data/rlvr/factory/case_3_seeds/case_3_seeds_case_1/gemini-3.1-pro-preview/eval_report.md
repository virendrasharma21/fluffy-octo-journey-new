# RLVR Evaluation Report — `case_3_seeds_case_1`

**Evaluated:** 2026-05-27T10:32:03Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_3_seeds\case_3_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 22 |
| Pass | 10 |
| Fail | 4 |
| Skip | 6 |
| Warn | 2 |
| Raw score | 68.8% |
| Weighted score | 57.2% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 2/0/5/0 |
| 2 | Extraction Verification | 100.0% | 5/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 25.0% | 1/3/1/0 |
| 5 | Structural Verification | 60.0% | 2/1/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 80.5% | 8 | 3 | 0 |
| Reasoning & Reflexivity | 68.1% | 3 | 3 | 0 |
| structural | 40.9% | 2 | 1 | 2 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| LLM Judge | `ic_002` | `eq:countercyclical-capital-buffer` | The CCyB is an add-on to the CET1 capital requirement. Under Basel III, the tota | The response does not mention that the CCyB is an add-on to the CET1 capital requirement, nor does it describe the Basel |
| LLM Judge | `ic_004` | `eq:countercyclical-capital-buffer` | Applies to banks and bank holding companies subject to Basel III. For internatio | The response does not mention that the effective CCyB rate for internationally active banks is a weighted average across |
| LLM Judge | `ic_008` | `eq:stress-capital-buffer` | The resulting SCB ratio is added to the bank's minimum CET1 requirement (4.5%) a | The response does not explain that the SCB ratio is added to the 4.5% minimum CET1 requirement and any G-SIB surcharge t |
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=4, prompt=5, ideal=5 |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=10 vs ideal=15 steps with math |
| Structural Verification | `struct_dependency_chain` | `all` | Cross-step dependency citations at same level as ideal response | no ideal response profile available |