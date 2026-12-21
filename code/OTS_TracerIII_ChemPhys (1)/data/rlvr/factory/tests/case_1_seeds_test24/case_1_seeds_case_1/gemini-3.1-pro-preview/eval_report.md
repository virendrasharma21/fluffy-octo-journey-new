# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-24T18:36:49Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 16 |
| Fail | 1 |
| Skip | 6 |
| Warn | 2 |
| Raw score | 89.5% |
| Weighted score | 79.8% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 83.3% | 5/1/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 2/0/2/0 |
| 5 | Structural Verification | 80.0% | 3/0/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 82.3% | 13 | 1 | 0 |
| Reasoning & Reflexivity | 57.4% | 5 | 1 | 0 |
| structural | 77.3% | 3 | 0 | 2 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `gt_001` | `eq:black-swaption-price` | Correct numeric output for Black Swaption Price | expected=8.346309131977868e-13 model=0.0 rel_err=100.0% context=V ≈ 0.0000 KRW per unit notional |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=2, prompt=2, ideal=3 |
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=471 vs ideal=848 words (56%) |