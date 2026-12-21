# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-25T10:45:50Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 19 |
| Fail | 2 |
| Skip | 4 |
| Warn | 0 |
| Raw score | 90.5% |
| Weighted score | 94.9% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 66.7% | 4/2/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 4/0/0/0 |
| 5 | Structural Verification | 100.0% | 5/0/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 90.4% | 14 | 2 | 0 |
| Reasoning & Reflexivity | 79.7% | 6 | 2 | 0 |
| structural | 100.0% | 5 | 0 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_003` | `eq:black-swaption-price` | Intermediate 'd1' in Black Swaption Price | expected=5.816310836985133 model=5.8189 rel_err=0.04451555% context=d_1 = 0.4562 / 0.0784 ≈ 5.8189 |
| Formula Verification | `int_004` | `eq:black-swaption-price` | Intermediate 'd2' in Black Swaption Price | expected=5.737875620404824 model=5.7405 rel_err=0.04573783% context=d_2 = 5.8189 - 0.0784 = 5.7405 |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|