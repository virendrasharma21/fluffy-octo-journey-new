# RLVR Evaluation Report — `case_10_seeds_case_1`

**Evaluated:** 2026-06-01T12:28:31Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_10_seeds\case_10_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 28 |
| Pass | 14 |
| Fail | 4 |
| Skip | 9 |
| Warn | 1 |
| Raw score | 76.3% |
| Weighted score | 79.3% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 2/0/8/0 |
| 2 | Extraction Verification | 100.0% | 5/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 57.1% | 4/3/1/0 |
| 5 | Structural Verification | 70.0% | 3/1/0/1 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 91.3% | 11 | 3 | 0 |
| Reasoning & Reflexivity | 87.7% | 6 | 3 | 0 |
| structural | 68.2% | 3 | 1 | 1 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| LLM Judge | `ic_003` | `eq:stress-loss` | In standard stress testing frameworks (Basel III, CCAR), stress scenarios are de | The response shows stressed_value ($5,057,027) > current_value ($3,041,649), yielding a stress gain rather than a loss.  |
| LLM Judge | `ic_007` | `eq:stress-capital-buffer` | In the US Federal Reserve's SCB framework, the floor is 2.5% of RWA. If regulato | The response treats the regulatory floor as a fixed currency amount ($6,558,011) rather than as 2.5% of RWA. Under the U |
| LLM Judge | `ic_010` | `eq:stress-capital-buffer` | The resulting SCB ratio is added to the bank's minimum CET1 requirement (4.5%) a | The response does not mention that the SCB ratio is added to the 4.5% minimum CET1 requirement and any G-SIB surcharge t |
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=4 vs ideal=12 steps with math |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=491 vs ideal=1029 words (48%) |