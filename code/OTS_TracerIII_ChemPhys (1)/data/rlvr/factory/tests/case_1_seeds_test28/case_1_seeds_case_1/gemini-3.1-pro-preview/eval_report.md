# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-25T12:45:49Z  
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
| Weighted score | 72.5% |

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
| Domain Knowledge | 51.3% | 10 | 5 | 0 |
| Reasoning & Reflexivity | 39.6% | 4 | 3 | 0 |
| structural | 95.5% | 4 | 0 | 1 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `gt_001` | `eq:black-swaption-price` | Correct numeric output for Black Swaption Price | expected=6.047909000000001 model=30239545 rel_err=499999900.0% context=V = SEK 30,239,545 |
| Formula Verification | `int_003` | `eq:black-swaption-price` | Intermediate 'd1' in Black Swaption Price | expected=9.681233300504818 model=10.318 rel_err=6.57733038% context=d_1 = 1.268517 / 0.12294 = 10.318 |
| Formula Verification | `int_004` | `eq:black-swaption-price` | Intermediate 'd2' in Black Swaption Price | expected=9.550097316122194 model=10.195 rel_err=6.75283887% context=d_2 = 10.318 - 0.12294 = 10.195 |
| Formula Verification | `fx_016` | `fx:currency_conversion` | Final output converted from SEK to AUD | expected=0.8878330412000002 model=4414532 rel_err=497225368.65718055% context=AUD Value = SEK 30,239,545 / 6.85 = AUD 4, |
| Extraction Verification | `ext_011` | `eq:black-swaption-price` | Correctly extract var:volatility-2 | context=implied volatility of approximately 2.40% (or 0.024) |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_exhibit_references` | `all` | Response references exhibits at same level as ideal response | Found 0 exhibit reference(s) (fallback) |