# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-26T09:06:06Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 17 |
| Fail | 3 |
| Skip | 5 |
| Warn | 0 |
| Raw score | 85.0% |
| Weighted score | 92.1% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 66.7% | 4/2/4/0 |
| 2 | Extraction Verification | 83.3% | 5/1/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 3/0/1/0 |
| 5 | Structural Verification | 100.0% | 5/0/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 84.9% | 12 | 3 | 0 |
| Reasoning & Reflexivity | 77.4% | 5 | 2 | 0 |
| structural | 100.0% | 5 | 0 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_003` | `eq:black-swaption-price` | Intermediate 'd1' in Black Swaption Price | expected=-11.144492071666852 model=-17.412 rel_err=56.23861445% context=d_1 = -0.65868 / 0.037829 = -17.412 |
| Formula Verification | `int_004` | `eq:black-swaption-price` | Intermediate 'd2' in Black Swaption Price | expected=-11.20350462626331 model=-17.45 rel_err=55.75483371% context=d_2 = -17.412 - 0.037829 = -17.450 |
| Extraction Verification | `ext_011` | `eq:black-swaption-price` | Correctly extract var:volatility-2 | context=the darkest red corresponds to the bottom of the scale, which is 1.0% (or 0.010) |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|