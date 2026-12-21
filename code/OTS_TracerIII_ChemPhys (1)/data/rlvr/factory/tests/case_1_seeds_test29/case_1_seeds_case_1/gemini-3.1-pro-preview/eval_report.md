# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-25T20:56:20Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 16 |
| Fail | 2 |
| Skip | 7 |
| Warn | 0 |
| Raw score | 88.9% |
| Weighted score | 86.4% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 66.7% | 4/2/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 1/0/3/0 |
| 5 | Structural Verification | 100.0% | 5/0/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 72.7% | 11 | 2 | 0 |
| Reasoning & Reflexivity | 100.0% | 5 | 0 | 0 |
| structural | 100.0% | 5 | 0 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `fx_015` | `fx:currency_conversion` | Correct FX rate JPY/USD on 2025-01-21 | expected=0.00642 model=None rel_err=0.0% context=this specific exchange rate is not provided in any of the exhibits |
| Formula Verification | `fx_016` | `fx:currency_conversion` | Final output converted from JPY to USD | expected=0.00690032361777836 model=None rel_err=0.0% context=the conversion cannot be finalized with a numerical value |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|