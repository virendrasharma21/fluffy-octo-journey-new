# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-24T17:22:56Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 23 |
| Pass | 16 |
| Fail | 1 |
| Skip | 6 |
| Warn | 0 |
| Raw score | 94.1% |
| Weighted score | 96.9% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 4/0/4/0 |
| 2 | Extraction Verification | 83.3% | 5/1/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 2/0/2/0 |
| 5 | Structural Verification | 100.0% | 5/0/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 92.8% | 11 | 1 | 0 |
| Reasoning & Reflexivity | 100.0% | 6 | 0 | 0 |
| structural | 100.0% | 5 | 0 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Extraction Verification | `ext_009` | `None` | Correctly extract var:annuity-factor from Exhibit A | LLM extraction failed: Extra data: line 9 column 1 (char 700) |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|