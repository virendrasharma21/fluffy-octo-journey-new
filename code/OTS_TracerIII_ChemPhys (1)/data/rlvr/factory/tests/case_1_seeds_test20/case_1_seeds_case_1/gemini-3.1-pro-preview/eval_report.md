# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-24T16:12:50Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 23 |
| Pass | 14 |
| Fail | 3 |
| Skip | 6 |
| Warn | 0 |
| Raw score | 82.4% |
| Weighted score | 73.5% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 50.0% | 2/2/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 2/0/2/0 |
| 5 | Structural Verification | 80.0% | 4/1/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 86.0% | 10 | 2 | 0 |
| Reasoning & Reflexivity | 76.0% | 4 | 2 | 0 |
| structural | 63.6% | 4 | 1 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_003` | `eq:black-swaption-price` | Intermediate 'd1' in Black Swaption Price | expected=5.113350266141135 model=5.088 rel_err=0.49576627% context=d_1 = 0.258158 / 0.050739 = 5.088 |
| Formula Verification | `int_004` | `eq:black-swaption-price` | Intermediate 'd2' in Black Swaption Price | expected=5.062611597455408 model=5.037 rel_err=0.50589695% context=d2 = 5.088 - 0.050739 = 5.037 |
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=2, prompt=6, ideal=2 |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|