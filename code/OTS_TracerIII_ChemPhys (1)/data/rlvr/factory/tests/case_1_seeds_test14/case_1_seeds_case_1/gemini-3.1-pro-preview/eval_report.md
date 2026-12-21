# RLVR Evaluation Report — `case_1_seeds_case_1`

**Evaluated:** 2026-05-10T18:28:02Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_1_seeds\case_1_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 26 |
| Pass | 16 |
| Fail | 3 |
| Skip | 7 |
| Warn | 0 |
| Raw score | 84.2% |
| Weighted score | 90.3% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 100.0% | 1/0/4/0 |
| 2 | Extraction Verification | 100.0% | 6/0/0/0 |
| 3 | Categorical Coverage | 33.3% | 1/2/1/0 |
| 4 | LLM Judge | 75.0% | 3/1/2/0 |
| 5 | Structural Verification | 100.0% | 5/0/0/0 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail |
|---|---|---|---|
| Domain Knowledge | 79.4% | 11 | 3 |
| Reasoning & Reflexivity | 67.2% | 5 | 3 |
| structural | 100.0% | 5 | 0 |

## Failed Items

| Pass | Item ID | Equation | Description |
|---|---|---|---|
| Categorical Coverage | `ec_006` | `eq:black-swaption-price` | As time_to_expiry → 0, the swaption price converges to the intrinsic value: PV_a |
| Categorical Coverage | `ec_007` | `eq:black-swaption-price` | As volatility → 0, the price converges to the discounted intrinsic value. |
| LLM Judge | `ov_011` | `eq:black-swaption-price` | Did the agent correctly apply: Payer-receiver parity holds: Payer - Receiver = P |