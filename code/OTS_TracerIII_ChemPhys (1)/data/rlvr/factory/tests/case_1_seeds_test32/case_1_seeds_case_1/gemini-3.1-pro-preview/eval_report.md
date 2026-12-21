# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-26T10:04:08Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 14 |
| Fail | 5 |
| Skip | 5 |
| Warn | 1 |
| Raw score | 72.5% |
| Weighted score | 70.3% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 33.3% | 2/4/4/0 |
| 2 | Extraction Verification | 83.3% | 5/1/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 3/0/1/0 |
| 5 | Structural Verification | 90.0% | 4/0/0/1 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 59.7% | 10 | 5 | 0 |
| Reasoning & Reflexivity | 77.4% | 5 | 2 | 0 |
| structural | 81.8% | 4 | 0 | 1 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_003` | `eq:black-swaption-price` | Intermediate 'd1' in Black Swaption Price | expected=19.19732330255322 model=20.56 rel_err=7.09826404% context=d_1 = 1.1330 / 0.0551 ≈ 20.56 |
| Formula Verification | `int_004` | `eq:black-swaption-price` | Intermediate 'd2' in Black Swaption Price | expected=19.138291107947225 model=20.51 rel_err=7.16735305% context=d2 = 20.56 - 0.0551 ≈ 20.51 |
| Formula Verification | `fx_015` | `fx:currency_conversion` | Correct FX rate AUD/HKD on 2025-12-01 | expected=5.1129 model=None rel_err=0.0% context=exhibits do *not* contain the prevailing AUD/HKD spot exchange rate |
| Formula Verification | `fx_016` | `fx:currency_conversion` | Final output converted from AUD to HKD | expected=3.2268636738 model=None rel_err=0.0% context=exhibits do *not* contain the prevailing AUD/HKD spot exchange rat |
| Extraction Verification | `ext_011` | `eq:black-swaption-price` | Correctly extract var:volatility-2 | context=the implied volatility is exactly 1.54% (or 0.0154) |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=2, prompt=2, ideal=3 |