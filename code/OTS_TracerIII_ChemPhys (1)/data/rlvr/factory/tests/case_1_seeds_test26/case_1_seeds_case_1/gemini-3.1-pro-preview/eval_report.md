# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-25T07:56:30Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 15 |
| Fail | 4 |
| Skip | 6 |
| Warn | 0 |
| Raw score | 78.9% |
| Weighted score | 87.4% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 50.0% | 3/3/4/0 |
| 2 | Extraction Verification | 83.3% | 5/1/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 2/0/2/0 |
| 5 | Structural Verification | 100.0% | 5/0/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 75.2% | 10 | 4 | 0 |
| Reasoning & Reflexivity | 74.5% | 4 | 2 | 0 |
| structural | 100.0% | 5 | 0 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_003` | `eq:black-swaption-price` | Intermediate 'd1' in Black Swaption Price | expected=-37.71184140125183 model=-37.02 rel_err=1.83454686% context=d1 = -3.52347 / 0.09517 ≈ -37.02 |
| Formula Verification | `int_004` | `eq:black-swaption-price` | Intermediate 'd2' in Black Swaption Price | expected=-37.806800059624834 model=-37.12 rel_err=1.81660458% context=d2 = -37.02 - 0.09517 ≈ -37.12 |
| Formula Verification | `fx_015` | `fx:currency_conversion` | Correct FX rate ZAR/CHF on 2025-10-17 | expected=0.0456 model=None rel_err=0.0% context=Exchange Rate Used: None required (N/A). |
| Extraction Verification | `ext_011` | `None` | Correctly extract var:volatility-2 from Exhibit B | LLM extraction failed: Expecting value: line 1 column 1 (char 0) |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|