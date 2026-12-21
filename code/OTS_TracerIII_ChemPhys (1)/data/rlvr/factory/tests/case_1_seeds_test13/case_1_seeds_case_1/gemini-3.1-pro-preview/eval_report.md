# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-09T13:02:06Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 26 |
| Pass | 19 |
| Fail | 1 |
| Skip | 6 |
| Warn | 0 |
| Raw score | 95.0% |
| Weighted score | 96.2% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 1/0/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 66.7% | 2/1/1/0 |
| 4 | LLM Judge | 100.0% | 5/0/1/0 |
| 5 | Structural Verification | 100.0% | 5/0/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail |
|---|---|---|---|
| Domain Knowledge | 92.2% | 14 | 1 |
| Reasoning & Reflexivity | 88.1% | 8 | 1 |
| structural | 100.0% | 5 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description |
|---|---|---|---|
| Categorical Coverage | `ec_009` | `eq:black-swaption-price` | If swap_rate or strike_rate is very close to zero, the lognormal model produces  |