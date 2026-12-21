# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-24T20:15:03Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 25 |
| Pass | 16 |
| Fail | 2 |
| Skip | 5 |
| Warn | 2 |
| Raw score | 85.0% |
| Weighted score | 83.8% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 6/0/4/0 |
| 2 | Extraction Verification | 66.7% | 4/2/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 100.0% | 3/0/1/0 |
| 5 | Structural Verification | 80.0% | 3/0/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 89.9% | 13 | 2 | 0 |
| Reasoning & Reflexivity | 100.0% | 7 | 0 | 0 |
| structural | 77.3% | 3 | 0 | 2 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Extraction Verification | `ext_010` | `None` | Correctly extract var:forward-swap-rate from Exhibit B | context=Forward Swap Rate ($F$): 12.46% or $0.1246$ *(Source: Appendix A |
| Extraction Verification | `ext_012` | `None` | Correctly extract var:option-type-2 from Exhibit C | LLM extraction failed: Expecting value: line 1 column 1 (char 0) |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=2, prompt=2, ideal=3 |
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=434 vs ideal=739 words (59%) |