# RLVR Evaluation Report — `case_8_seeds_case_1`

**Evaluated:** 2026-05-27T12:38:30Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_8_seeds\case_8_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 35 |
| Pass | 16 |
| Fail | 6 |
| Skip | 12 |
| Warn | 1 |
| Raw score | 71.7% |
| Weighted score | 69.4% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 66.7% | 2/1/9/0 |
| 2 | Extraction Verification | 70.0% | 7/3/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 80.0% | 4/1/3/0 |
| 5 | Structural Verification | 70.0% | 3/1/0/1 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 74.8% | 13 | 5 | 0 |
| Reasoning & Reflexivity | 79.7% | 6 | 2 | 0 |
| structural | 63.6% | 3 | 1 | 1 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `int_008` | `eq:short-rate-bond-pricing-pde` | Intermediate 'A' in Short Rate Bond Pricing Pde | expected=1.0000043141519788 model=None rel_err=0.0% context=No PDE-based computation found; model used analytical Vasice |
| Extraction Verification | `ext_013` | `eq:short-rate-bond-pricing-pde` | Correctly extract var:number-of-steps | LLM extraction failed: 'NoneType' object is not subscriptable |
| Extraction Verification | `ext_014` | `eq:short-rate-bond-pricing-pde` | Correctly extract var:spatial-grid-size | LLM extraction failed: 'NoneType' object is not subscriptable |
| Extraction Verification | `ext_017` | `eq:short-rate-bond-pricing-pde` | Correctly extract var:daily-volatility | context=σ (Volatility): 1.10 (Read from the Attachment E chart at the May 2024 mark) |
| LLM Judge | `ic_009` | `eq:short-rate-bond-pricing-pde` | The implementation uses the Vasicek closed-form: B(t,T) = (1-exp(-κ(T-t)))/κ and | The response computes B(t,T) = (1-exp(-κT))/κ correctly matching the Vasicek form, but the A(t,T) formula used is A = (θ |
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=14 vs ideal=30 steps with math |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_dependency_chain` | `all` | Cross-step dependency citations at same level as ideal response | no ideal response profile available |