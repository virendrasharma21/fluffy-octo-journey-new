# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-24T16:56:38Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 23 |
| Pass | 13 |
| Fail | 2 |
| Skip | 5 |
| Warn | 3 |
| Raw score | 80.6% |
| Weighted score | 54.8% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 75.0% | 3/1/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 3/0/1/0 |
| 5 | Structural Verification | 50.0% | 1/1/0/3 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 77.5% | 12 | 1 | 0 |
| Reasoning & Reflexivity | 62.3% | 6 | 1 | 0 |
| structural | 36.4% | 1 | 1 | 3 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `gt_001` | `eq:black-swaption-price` | Correct numeric output for Black Swaption Price | expected=0.00018284917239240733 model=0.000182 rel_err=0.4644114% context=21.32 × 0.00000856 ≈ 0.000182 |
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=3, prompt=4, ideal=8 |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=15 vs ideal=21 steps with math |
| Structural Verification | `struct_dependency_chain` | `all` | Cross-step dependency citations at same level as ideal response | model=7 vs ideal=15 dependency citations |
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=458 vs ideal=780 words (59%) |