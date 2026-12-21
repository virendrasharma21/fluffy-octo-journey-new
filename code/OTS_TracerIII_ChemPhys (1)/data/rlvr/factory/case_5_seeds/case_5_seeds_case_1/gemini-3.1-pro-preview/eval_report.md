# RLVR Evaluation Report — `case_5_seeds_case_1`

**Evaluated:** 2026-05-27T12:15:43Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_5_seeds\case_5_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 55 |
| Pass | 36 |
| Fail | 0 |
| Skip | 18 |
| Warn | 1 |
| Raw score | 98.6% |
| Weighted score | 95.8% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 5/0/17/0 |
| 2 | Extraction Verification | 100.0% | 11/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 16/0/1/0 |
| 5 | Structural Verification | 90.0% | 4/0/0/1 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 100.0% | 32 | 0 | 0 |
| Reasoning & Reflexivity | 100.0% | 21 | 0 | 0 |
| structural | 86.4% | 4 | 0 | 1 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=11 vs ideal=18 steps with math |