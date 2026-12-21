# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-24T15:43:22Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 23 |
| Pass | 16 |
| Fail | 2 |
| Skip | 4 |
| Warn | 1 |
| Raw score | 86.8% |
| Weighted score | 86.8% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 4/0/4/0 |
| 2 | Extraction Verification | 66.7% | 4/2/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 4/0/0/0 |
| 5 | Structural Verification | 90.0% | 4/0/0/1 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 87.4% | 12 | 2 | 0 |
| Reasoning & Reflexivity | 100.0% | 8 | 0 | 0 |
| structural | 86.4% | 4 | 0 | 1 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Extraction Verification | `ext_010` | `None` | Correctly extract var:forward-swap-rate from Exhibit B | context=Forward Swap Rate ($S$): 2.38% or **0.0238** *(Source: Exhibit G, Broker Composite COB 23-May-2026)* |
| Extraction Verification | `ext_013` | `None` | Correctly extract var:swaption-strike from Exhibit C | LLM extraction failed: Expecting value: line 1 column 1 (char 0) |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=12 vs ideal=20 steps with math |