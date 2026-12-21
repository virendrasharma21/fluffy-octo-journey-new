# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-24T17:55:01Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 23 |
| Pass | 15 |
| Fail | 2 |
| Skip | 6 |
| Warn | 0 |
| Raw score | 88.2% |
| Weighted score | 76.5% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 4/0/4/0 |
| 2 | Extraction Verification | 83.3% | 5/1/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 2/0/2/0 |
| 5 | Structural Verification | 80.0% | 4/1/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 93.0% | 11 | 1 | 0 |
| Reasoning & Reflexivity | 100.0% | 6 | 0 | 0 |
| structural | 63.6% | 4 | 1 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Extraction Verification | `ext_011` | `None` | Correctly extract var:volatility-2 from Exhibit B | context=N/A - model extracted volatility from Exhibit D, not Exhibit B |
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=3, prompt=4, ideal=11 |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|