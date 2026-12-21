# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-26T11:10:42Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 17 |
| Fail | 1 |
| Skip | 5 |
| Warn | 2 |
| Raw score | 90.0% |
| Weighted score | 84.7% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 83.3% | 5/1/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 3/0/1/0 |
| 5 | Structural Verification | 80.0% | 3/0/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 91.6% | 14 | 1 | 0 |
| Reasoning & Reflexivity | 100.0% | 7 | 0 | 0 |
| structural | 77.3% | 3 | 0 | 2 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `fx_015` | `fx:currency_conversion` | Correct FX rate EUR/NOK on 2026-01-09 | expected=11.7765 model=None rel_err=0.0% context=multiplying EUR 0.00 by *any* EUR/NOK exchange rate will result in zero |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=2, prompt=2, ideal=3 |
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=524 vs ideal=888 words (59%) |