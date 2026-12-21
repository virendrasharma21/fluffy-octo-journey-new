# RLVR Evaluation Report — `case_2_seeds_case_1`

**Evaluated:** 2026-05-26T11:55:30Z  
**Response:** `C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\case_2_seeds\case_2_seeds_case_1\gemini-3.1-pro-preview\model_response.md`

## Summary

| Metric | Value |
|--------|-------|
| Total items | 79 |
| Pass | 13 |
| Fail | 24 |
| Skip | 40 |
| Warn | 2 |
| Raw score | 35.9% |
| Weighted score | 30.4% |

## Pass Scores

| Pass | Name | Score | P/F/S/W |
|------|------|-------|---------|
| 1 | Formula Verification | 13.3% | 2/13/23/0 |
| 2 | Extraction Verification | 46.2% | 6/7/0/0 |
| 3 | Categorical Coverage | 0.0% | 0/0/0/0 |
| 4 | LLM Judge | 66.7% | 4/2/17/0 |
| 5 | Structural Verification | 40.0% | 1/2/0/2 |

## Category Breakdown

| Category | Weighted Score | Pass | Fail | Warn |
|---|---|---|---|---|
| Domain Knowledge | 31.5% | 12 | 22 | 0 |
| Reasoning & Reflexivity | 30.6% | 6 | 13 | 0 |
| structural | 27.3% | 1 | 2 | 2 |

## Failed Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Formula Verification | `gt_001` | `eq:treynor-ratio` | Correct numeric output for Treynor Ratio | expected=-2.3329245146049136 model=None rel_err=0.0% context=Treynor: Wei used Port A instead of Alpha, or calculated Be |
| Formula Verification | `int_002` | `eq:treynor-ratio` | Intermediate 'excess_portfolio' in Treynor Ratio | expected=0.2173716875 model=None rel_err=0.0% context=Treynor: Wei used Port A instead of Alpha, or calculated Beta inco |
| Formula Verification | `int_003` | `eq:treynor-ratio` | Intermediate 'beta_p' in Treynor Ratio | expected=-0.09317561975930988 model=None rel_err=0.0% context=Treynor: Wei used Port A instead of Alpha, or calculated B |
| Formula Verification | `gt_014` | `eq:upside-capture` | Correct numeric output for Upside Capture | expected=1.108972907123086 model=None rel_err=0.0% context=Upside Capture: Wei likely made an arithmetic error |
| Formula Verification | `gt_016` | `eq:sharpe-ratio` | Correct numeric output for Sharpe Ratio | expected=46.76236459175687 model=38.567 rel_err=17.52555642% context=Annualized Sharpe = 38.567 |
| Formula Verification | `gt_028` | `eq:m-squared-modigliani` | Correct numeric output for M Squared Modigliani | expected=0.2430926857067264 model=0.2571 rel_err=5.76212906% context=M^2 = 0.2571 |
| Formula Verification | `int_029` | `eq:m-squared-modigliani` | Intermediate 'excess_p' in M Squared Modigliani | expected=0.20494134374999998 model=None rel_err=0.0% context=Sharpe_p (unannualized) = 2.42949, StdDev(Alpha) = 0.084756 |
| Formula Verification | `int_030` | `eq:m-squared-modigliani` | Intermediate 'sigma_p' in M Squared Modigliani | expected=0.06957182345053825 model=None rel_err=0.0% context=StdDev(Alpha) = 0.084756 is reported but sigma_p is not |
| Formula Verification | `int_031` | `eq:m-squared-modigliani` | Intermediate 'sigma_m' in M Squared Modigliani | expected=0.06514217096050438 model=None rel_err=0.0% context=M^2 = 0.2571 (sigma_m not explicitly shown) |
| Formula Verification | `int_032` | `eq:m-squared-modigliani` | Intermediate 'sharpe' in M Squared Modigliani | expected=2.9457520815981204 model=2.42949 rel_err=17.52564599% context=Sharpe_p (unannualized) = 2.42949 |
| Formula Verification | `gt_037` | `eq:information-ratio` | Correct numeric output for Information Ratio | expected=0.279080932333627 model=0.27388 rel_err=1.86359286% context=IR = 0.27388 |
| Formula Verification | `fx_050` | `fx:currency_conversion` | Correct FX rate MXN/NOK on 2024-07-12 | expected=0.606 model=None rel_err=0.0% context=IR computed in MXN... requires no conversion |
| Formula Verification | `fx_051` | `fx:currency_conversion` | Final output converted from MXN to NOK | expected=0.16912304499417796 model=None rel_err=0.0% context=as a unitless ratio, it requires no conversion |
| Extraction Verification | `ext_008` | `eq:treynor-ratio` | Correctly extract var:benchmark-returns-2 | context=Treynor: Wei used Port A instead of Alpha, or calculated Beta incorrectly. |
| Extraction Verification | `ext_009` | `eq:treynor-ratio` | Correctly extract var:log-returns | context=No explicit log-returns extraction found in the response |
| Extraction Verification | `ext_011` | `eq:upside-potential-ratio` | Correctly extract var:minimum-acceptable-return | context=UPR: Wei used a simplified downside deviation |
| Extraction Verification | `ext_042` | `eq:portfolio-return` | Correctly extract var:expected-returns | context=No explicit expected-returns extraction found in response |
| Extraction Verification | `ext_046` | `eq:portfolio-return` | Correctly extract var:wls-weights | context= |
| Extraction Verification | `ext_047` | `eq:upside-capture` | Correctly extract var:benchmark-returns-2 | context=No explicit benchmark returns extraction found in the response |
| Extraction Verification | `ext_048` | `eq:upside-capture` | Correctly extract var:log-returns | context=No explicit log-returns extraction found in the response |
| LLM Judge | `ic_038` | `eq:information-ratio` | IR = mean(R_p − R_b) / std(R_p − R_b, ddof=1). The denominator is the tracking e | The response uses StdDev(Port A) = 0.080498 as the denominator (total volatility of the portfolio), not the tracking err |
| LLM Judge | `ic_039` | `eq:information-ratio` | The Information Ratio is analogous to the Sharpe ratio but replaces the risk-fre | The response explicitly states IR uses total volatility (StdDev(Port A)) rather than tracking error, contradicting the c |
| Structural Verification | `struct_q_coverage` | `all` | All question/computation sections addressed in response | model=6, prompt=10, ideal=11 |
| Structural Verification | `struct_formula_display` | `all` | Mathematical work shown at same level as ideal response | model=6 vs ideal=38 steps with math |

## Warn Items

| Pass | Item ID | Equation | Description | Detail |
|---|---|---|---|---|
| Structural Verification | `struct_length_sanity` | `all` | Response length consistent with ideal response | model=244 vs ideal=1869 words (13%) |
| Structural Verification | `struct_exhibit_references` | `all` | Response references exhibits at same level as ideal response | Found 0 exhibit reference(s) (fallback) |