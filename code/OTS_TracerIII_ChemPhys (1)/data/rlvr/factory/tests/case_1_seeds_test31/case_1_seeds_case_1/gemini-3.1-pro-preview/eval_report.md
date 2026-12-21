# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-26T09:41:27Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 13 |
| Fail | 6 |
| Skip | 4 |
| Warn | 2 |
| Raw score | 66.7% |
| Weighted score | 54.0% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 33.3% | 2/4/4/0 |
| 2 | Extraction Verification | 83.3% | 5/1/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 4/0/0/0 |
| 5 | Structural Verification | 60.0% | 2/1/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 61.6% | 11 | 5 | 0 |
| Reasoning & Reflexivity | 79.7% | 6 | 2 | 0 |
| structural | 45.5% | 2 | 1 | 2 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_003` | `eq:black-swaption-price` | Intermediate 'd1' in Black Swaption Price | expected=19.54623091374035 model=18.377 rel_err=5.98187404% context=d1 = 1.20332 / 0.06548 ≈ 18.377 |
| Formula Verification | `int_004` | `eq:black-swaption-price` | Intermediate 'd2' in Black Swaption Price | expected=19.484680649727917 model=18.312 rel_err=6.01847508% context=d2 = 18.377 - 0.06548 ≈ 18.312 |
| Formula Verification | `fx_015` | `fx:currency_conversion` | Correct FX rate USD/JPY on 2025-09-19 | expected=148.08 model=None rel_err=0.0% context=the specific USD/JPY exchange rate is **not provided** in any of the exh |
| Formula Verification | `fx_016` | `fx:currency_conversion` | Final output converted from USD to JPY | expected=490.29110304 model=None rel_err=0.0% context=Fair Value (JPY) = 3.310988 × [Spot USD/JPY Rate on 19-Sep-2025] |
| Extraction Verification | `ext_011` | `eq:black-swaption-price` | Correctly extract var:volatility-2 | context=Volatility (σ): 3.50% or 0.035 |
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=6 vs ideal=13 steps with math |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=2, prompt=2, ideal=3 |
| Structural Verification | `struct_dependency_chain` | `all` | Cross-step dependency citations at same level as ideal response | model=2 vs ideal=7 dependency citations |