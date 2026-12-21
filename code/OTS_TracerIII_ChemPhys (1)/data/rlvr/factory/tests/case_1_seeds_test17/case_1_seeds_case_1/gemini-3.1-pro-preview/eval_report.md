# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-11T07:11:06Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 20 |
| Pass | 14 |
| Fail | 0 |
| Skip | 5 |
| Warn | 1 |
| Raw score | 96.7% |
| Weighted score | 89.0% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 1/0/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 3/0/1/0 |
| 5 | Structural Verification | 90.0% | 4/0/0/1 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 100.0% | 10 | 0 | 0 |
| Reasoning & Reflexivity | 100.0% | 4 | 0 | 0 |
| structural | 81.8% | 4 | 0 | 1 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=3, prompt=3, ideal=5 |