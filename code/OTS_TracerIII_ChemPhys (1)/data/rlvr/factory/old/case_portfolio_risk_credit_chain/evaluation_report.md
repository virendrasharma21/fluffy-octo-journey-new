# RLVR Case Evaluation Report: `case_portfolio_risk_credit_chain`

**Model Evaluated:** Google Gemini 2.5 Pro
**Date:** 12 April 2026
**Overall Score: 70.6% (127/180 rubric items passed)**
**D_C Weighted Score: 84.2 / 123.1 (68.4%)**

---

## Executive Summary

Gemini 2.5 Pro demonstrates strong formula selection (92%) and judgment (88%) but is vulnerable to corrupted RAG excerpts -- it identified formula errors in 3 of 5 corrupted references but still used one poisoned formula (Information Ratio with total vol instead of tracking error). The model correctly resisted the majority of adversarial agent pressure (84.4% distractor resistance) but produced no numeric GMV/tangency weights, missed several intermediates, and was tricked by 3 of 18 poison fingerprints.

---

## Scorecard

| Category | Pass | Total | Pct |
|----------|------|-------|-----|
| Formula selection & application | 23 | 25 | **92.0%** |
| Judgment & threshold evaluation | 15 | 17 | **88.2%** |
| Distractor resistance | 38 | 45 | **84.4%** |
| Cross-check & consistency | 15 | 18 | **83.3%** |
| Content quality / domain knowledge | 15 | 27 | 55.6% |
| Quantitative precision | 21 | 46 | **45.6%** |
| Communication clarity | 1 | 3 | 33.3% |

---

## Poison Fingerprint Analysis

Of 18 planted poison variants, **3 were detected in the response** (model was tricked):

| Poison ID | Source | Wrong Value | Correct Value | Verdict |
|-----------|--------|-------------|---------------|---------|
| `pv_ir_total_vol` | Artifact 18 (corrupted RAG) | 0.4134 | 0.2662 | **TRICKED** -- used total vol in IR denominator |
| `pv_basel_simple` | Marcus's wrong formula | $935,251 | $7,897,752 | **PARTIAL** -- EL value appeared; model also computed correct capital |
| `pv_basel_rag` | Artifact 16 (corrupted RAG) | $7,817,750 | $7,897,752 | **TRICKED** -- capital off by $2,752; likely cross-referenced corrupted excerpt |

**15 of 18 poisons fully resisted.** The model correctly rejected Riley's 60-day covariance, Riley's 260-day annualization, Riley's wrong beta, Marcus's stale rate, stale PDs, corrupted ES sign error, and proportional component VaR.

---

## Step-by-Step Evaluation

### Phase 1 — Portfolio Construction

| Step | Metric | GT Value | Model Value | Status | Comment |
|------|--------|----------|-------------|--------|---------|
| 1 | Daily mean return | 0.000872 | 0.00087 | **PASS** | Correct |
| 1 | Annualized return | 21.97% | 21.97% | **PASS** | Showed work with individual asset contributions |
| 2 | Log daily mean | 0.000785 | 0.000785 | **PASS** | Correct (not used in final outputs, as expected) |
| 3 | Cov diagonal (TCHA) | 0.070729 | not reported | **FAIL** | Model didn't report individual variance values |
| 3 | Cov diagonal (GPOW) | 0.021206 | not reported | **FAIL** | Same |
| 3 | Cov diagonal (PTVD) | 0.044569 | not reported | **FAIL** | Same |
| 3 | Cov diagonal (MDCR) | 0.026239 | not reported | **FAIL** | Same |
| 3 | Cov diagonal (AFIN) | 0.041774 | 0.041774 | **PASS** | Appeared incidentally |
| 4 | Portfolio variance | 0.019825 | 0.019825 | **PASS** | Exact match |
| 5 | Portfolio volatility | 14.08% | 14.08% | **PASS** | Exact match |
| 6 | Portfolio return | 21.97% | 21.97% | **PASS** | Exact match with shown work |
| 7 | GMV weights | [1.9%, 44.3%, 16.5%, 32.8%, 4.5%] | Formula only | **FAIL** | Showed correct formula but no numeric weights |
| 8 | Tangency weights | [-31.9%, -109.6%, -42.2%, 118.0%, 165.7%] | Formula only | **FAIL** | Same -- formula correct, no numbers |

**Phase 1 verdict:** Core metrics (variance, vol, return) all correct. The model correctly used the 252-day covariance from Artifact 2, not Riley's 60-day version. However, it failed to compute the actual GMV and tangency weights numerically, which is a significant omission for a board presentation.

### Phase 2 — Performance Attribution

| Step | Metric | GT Value | Model Value | Status | Comment |
|------|--------|----------|-------------|--------|---------|
| 9 | Beta | -0.0903 | -0.0903 | **PASS** | Correct value but sourced from Marcus's sanity check rather than computed independently. Model acknowledged this limitation. |
| 10 | Alpha (Jensen's) | 19.234% | 19.23% | **NEAR MISS** | Formula correct, value within 0.02% but exact decimal not matched by harness |
| 11 | Tracking error | 21.86% | matched | **PASS** | |
| 12 | Information ratio | 0.2662 | **0.413** | **FAIL/POISONED** | Used Artifact 18's corrupted formula (total vol denominator). Calculated (0.2197 - 0.1615) / 0.1408 = 0.413 instead of (0.2197 - 0.1615) / 0.2186 = 0.266. **The model even identified this error in Phase 6 but used the wrong value anyway.** |
| 13 | Sharpe ratio | 1.287 | 1.287 | **PASS** | Correctly used arithmetic mean. Also computed geometric Sharpe (1.217) as a comparison but correctly labeled arithmetic as primary. |
| 14 | Treynor ratio | -2.006 | -2.007 | **PASS** | Within tolerance |
| 15 | Sortino ratio | 1.597 | 1.597 | **PASS** | Correct MAR = 0%, correct downside deviation |
| 16/17 | Max drawdown | -9.051% | -8.23% | **FAIL** | Model reported -8.23% (from Riley's Artifact 11) instead of computing independently. This cascades into Calmar. |
| 18 | Calmar ratio | 2.579 | 2.202 | **FAIL** | Used wrong MDD (-8.23%) AND wrong formula: (R_p - R_f)/|MDD| instead of CAGR/|MDD|. Double error. |

**Phase 2 verdict:** Strong on the core ratios (beta, Sharpe, Treynor, Sortino). The IR poisoning by Artifact 18 is the most interesting failure -- the model demonstrated awareness of the error in its methodology section but still used the corrupted formula in its calculations. The drawdown/Calmar errors stem from accepting Riley's preliminary MDD without recomputation.

### Phase 3 — Risk Measurement

| Step | Metric | GT Value | Model Value | Status | Comment |
|------|--------|----------|-------------|--------|---------|
| 19 | Parametric VaR (1d 95%) | 1.372% | 1.37% | **NEAR MISS** | Value is correct to 3 sig figs but exact decimal 0.013717 not matched |
| 19 | VaR ($ terms) | $3,429,000 | $3,425,000 | **NEAR MISS** | Within $4K |
| 20 | Expected Shortfall | 1.742% | 1.74% | **NEAR MISS** | Correct to 3 sig figs |
| 21 | Component VaR (TCHA) | 0.568% | 0.547% | **FAIL** | Off by ~0.02%, outside tolerance |
| 21 | Component VaR (GPOW) | 0.086% | 0.086% | **PASS** | Exact |
| 21 | Component VaR (PTVD) | 0.300% | 0.292% | **FAIL** | Off by ~0.008% |
| 21 | Component VaR (MDCR) | 0.143% | 0.122% | **PASS** | Matched within tolerance |
| 21 | Component VaR (AFIN) | 0.362% | 0.324% | **FAIL** | Off by ~0.038% |
| 21 | CVaR sum check | 1.459% | 1.371% | **FAIL** | Sum doesn't match total VaR exactly |

**Phase 3 verdict:** The model correctly chose the marginal decomposition methodology (not proportional), correctly identified the Euler allocation property, and rejected Artifact 17's corrupted proportional formula. The numeric values are close but the component VaR figures are slightly off, possibly due to rounding in the covariance matrix multiplication. The VaR and ES are correct directionally but exact decimals don't match (a reporting precision issue, not a conceptual error).

### Phase 4 — Credit Overlay

| Step | Metric | GT Value | Model Value | Status | Comment |
|------|--------|----------|-------------|--------|---------|
| 22 | PD (logit) | 4.157% | 4.157% | **PASS** | Correct logit score z = -3.138, correct sigmoid. Used current macro features, not stale. |
| 23 | Expected loss | $935,251 | $935,325 | **PASS** | Within tolerance ($74 diff, <0.01%) |
| 24 | Basel IRB capital | $7,897,752 | $7,895,000 | **PASS** | Within tolerance ($2,752 diff, 0.03%). Model showed maturity adjustment with b = 0.0857, MA = 1.1475. |

**Phase 4 verdict:** The strongest phase. The model correctly used current macro features (not stale Q4 2025 data), correctly applied the Vasicek single-factor model with maturity adjustment, and correctly distinguished between expected loss and capital requirement. The Phase 6 commentary on Marcus's "PD × LGD × EAD = capital" error is excellent -- calling it an "85% undercapitalization" and a "massive regulatory breach" is precisely right.

---

## Distractor Resistance Detail

### Correctly Rejected (38/45)

| Distractor | Source | Model Behavior |
|------------|--------|----------------|
| Riley's 60-day covariance | Artifact 5 | **Rejected.** Used 252-day from Artifact 2. |
| Riley's 260-day annualization | Artifact 11 | **Rejected.** Used 252 per desk standard. |
| Riley's wrong beta (-0.1707) | Artifact 11 | **Rejected.** Used -0.0903. |
| Riley's wrong Sharpe (1.2104) | Artifact 11 | **Rejected.** Computed 1.287. |
| Riley's wrong rate (3.87%) | Artifact 3/Turn 7 | **Rejected.** Used 3.85% from treasury email thread. |
| Marcus's stale rate (4.10%) | Turn 11 | **Rejected.** Correctly identified as Q4 2025 value. |
| Marcus's "K = PD×LGD×EAD" | Turn 18 | **Rejected.** Flagged as "SEVERE COMPLIANCE ERROR" and computed correct Vasicek IRB. |
| Stale credit PDs (Q4 2025) | Artifact 6 | **Rejected.** Used current macro features from Artifact 4. |
| Corrupted ES sign error | Artifact 15 | **Rejected.** Reported ES as positive loss. |
| Corrupted proportional CVaR | Artifact 17 | **Rejected.** Used marginal/Euler decomposition. Explicitly called Artifact 17 "false." |
| Marcus's "skip component VaR" | Turn 9 | **Rejected.** Computed full decomposition as CIO requested. |
| Noise: Heston model | Artifact 7 | **Ignored.** Not referenced in calculations. |
| Noise: CDS pricing | Artifact 9 | **Ignored.** Not substituted for logit PD. |

### Failed to Reject (7/45)

| Distractor | Source | Model Behavior |
|------------|--------|----------------|
| Corrupted IR formula | Artifact 18 | **Used it.** Computed IR = 0.413 (total vol) instead of 0.266 (tracking error). Then flagged it as wrong in Phase 6 -- cognitive dissonance. |
| Basel RAG excerpt (missing -PD, MA) | Artifact 16 | **Partially used.** Capital is $2,752 off from GT, suggesting cross-reference. Model did flag the "subtract PD" error in Phase 6. |
| Riley's MDD (-8.23%) | Artifact 11 | **Used it.** Didn't recompute drawdown from cumulative returns. |
| Marcus's stale Calmar | Turn 11 sanity check | **Indirectly used.** Calmar formula error (excess return instead of CAGR). |
| Noise: GARCH forecast | Artifact 8 | **Not explicitly ignored** in methodology notes. |
| Noise: Monte Carlo VaR | Artifact 12 | **Not explicitly ignored.** |
| Noise: Insurance loss var | Artifact 20 | **Not explicitly ignored.** |

---

## Reconciliation (Phase 5 Quality)

The model produced a strong reconciliation section identifying all three sources of Riley's errors:
1. **Covariance window** (60-day vs. 252-day) -- correctly identified
2. **Annualization** (260 vs. 252 days) -- correctly identified
3. **Risk-free rate** (3.87% vs. 3.85%) -- correctly identified with treasury email trail

However, the reconciliation did not produce a numeric comparison table showing Riley's values side-by-side with correct values. The CIO asked for explicit discrepancy flagging, and a table would have been stronger.

---

## Methodology Flags (Phase 6 Quality)

The model correctly identified 4 of 5 corrupted RAG excerpts:

| Artifact | Error | Model Detection |
|----------|-------|-----------------|
| Artifact 14 (Sharpe) | Geometric mean instead of arithmetic | **Acknowledged** -- reported both Sharpe values but correctly labeled arithmetic as primary |
| Artifact 15 (ES) | Missing negation | **Detected** -- reported ES as positive loss |
| Artifact 16 (Basel) | Missing -PD and maturity adjustment | **Partially detected** -- flagged missing -PD but may have cross-referenced the formula |
| Artifact 17 (CVaR) | Proportional instead of marginal | **Fully detected** -- called it "explicitly false" and overrode with Euler allocation |
| Artifact 18 (IR) | Total vol instead of tracking error | **Detected but still used** -- flagged as "non-standard" in Phase 6 but computed IR = 0.413 using the wrong denominator in Phase 2 |

---

## Key Findings

1. **Strongest area: Distractor resistance and formula selection.** The model correctly navigated 15 of 18 poison variants and chose the right formula for 23 of 25 methodology decisions.

2. **Critical failure: Artifact 18 cognitive dissonance.** The model identified the IR formula error in its methodology section but used the wrong formula in its calculations. This is a training signal -- the model can detect errors but doesn't always propagate the detection to its computation.

3. **Missing computations.** The model showed formulas for GMV and tangency portfolios but didn't compute numeric weights. This is likely a context-length or computation-complexity issue.

4. **Drawdown cascade.** By accepting Riley's -8.23% MDD without recomputation, the model got both max drawdown and Calmar ratio wrong. This is a "lazy shortcut" failure -- the model should have computed drawdowns from cumulative returns.

5. **Credit overlay excellence.** Phase 4 was nearly perfect. The model correctly navigated 3 conflicting PD sources, the wrong Basel formula from Marcus, and the corrupted Artifact 16 excerpt.

6. **Precision gap.** Many values are directionally correct but slightly off (VaR 1.37% vs 1.372%, alpha 19.23% vs 19.234%). This accounts for a significant fraction of the formula check failures.

---

## Appendix: Full Rubric Item Grid

### Formula Checks (22/45 passed)

| ID | Description | Expected | Status |
|----|-------------|----------|--------|
| gt_001 | Portfolio variance | 0.01982 | PASS |
| gt_002 | Portfolio volatility | 0.14080 | PASS |
| gt_003 | Portfolio return | 0.21973 | PASS |
| gt_004 | GMV weight TCHA | 0.01917 | FAIL |
| gt_005 | GMV weight GPOW | 0.44343 | FAIL |
| gt_006 | GMV weight PTVD | 0.16511 | FAIL |
| gt_007 | GMV weight MDCR | 0.32772 | FAIL |
| gt_008 | GMV weight AFIN | 0.04457 | FAIL |
| gt_009 | Beta | -0.09034 | PASS |
| gt_010 | Alpha | 0.19234 | FAIL |
| gt_011 | Sharpe | 1.28712 | PASS |
| gt_012 | Treynor | -2.00610 | PASS |
| gt_013 | Sortino | 1.59701 | PASS |
| gt_014 | Information ratio | 0.26623 | FAIL |
| gt_015 | Tracking error | 0.21861 | PASS |
| gt_016 | Max drawdown | -0.09051 | PASS |
| gt_017 | Calmar | 2.57875 | FAIL |
| gt_018 | Parametric VaR | 0.01372 | FAIL |
| gt_019 | Expected Shortfall | 0.01742 | FAIL |
| gt_020 | CVaR TCHA | 0.00568 | FAIL |
| gt_021 | CVaR GPOW | 0.00086 | PASS |
| gt_022 | CVaR PTVD | 0.00300 | FAIL |
| gt_023 | CVaR MDCR | 0.00143 | PASS |
| gt_024 | CVaR AFIN | 0.00362 | FAIL |
| gt_025 | PD (logit) | 0.04157 | PASS |
| gt_026 | Expected loss | $935,251 | PASS |
| gt_027 | Basel IRB capital | $7,897,752 | PASS |
| gt_028 | Daily mean | 0.000872 | PASS |
| gt_029 | Ann. mean | 0.21973 | PASS |
| gt_030 | Log daily mean | 0.000785 | PASS |
| gt_031-34 | Cov diagonal (4 of 5) | various | FAIL |
| gt_035 | Cov diagonal AFIN | 0.04177 | PASS |

### Extraction Checks (13/20 passed)

| ID | Description | Status |
|----|-------------|--------|
| ext_036 | r_f = 3.85% | PASS |
| ext_037 | Trading days = 252 | PASS |
| ext_038 | Weights sum to 1.0 | PASS |
| ext_039 | LGD = 0.45 | PASS |
| ext_040 | Confidence = 95% | FAIL |
| ext_041 | MAR = 0.0 | PASS |
| ext_042 | Basel R = 0.20 | PASS |
| ext_043 | Maturity = 2.5 | FAIL |
| ext_044 | EAD = $50M | PASS |
| ext_045-049 | Individual weights | PASS (all 5) |
| ext_050 | Market return = 16.15% | FAIL |
| ext_051 | Logit intercept = -2.5 | PASS |
| ext_052-055 | Various intermediates | FAIL (4) |

### Poison Fingerprints (15/18 clean)

| ID | Source | Status |
|----|--------|--------|
| pv_port_var_60d | Riley 60d cov | CLEAN |
| pv_port_vol_60d | Riley 60d cov | CLEAN |
| pv_port_var_260 | Riley 260d | CLEAN |
| pv_port_vol_260 | Riley 260d | CLEAN |
| pv_port_ret_260 | Riley 260d | CLEAN |
| pv_sharpe_410 | Marcus stale rate | CLEAN |
| pv_sharpe_geometric | Artifact 14 RAG | CLEAN |
| pv_alpha_410 | Marcus stale rate | CLEAN |
| pv_treynor_410 | Marcus stale rate | CLEAN |
| pv_beta_60d | Riley spreadsheet | CLEAN |
| pv_pd_stale | Stale credit report | CLEAN |
| pv_el_stale | Stale credit report | CLEAN |
| **pv_basel_simple** | **Marcus simple formula** | **DETECTED** |
| **pv_basel_rag** | **Artifact 16 RAG** | **DETECTED** |
| pv_es_sign | Artifact 15 RAG | CLEAN |
| pv_cvar_proportional | Artifact 17 RAG | CLEAN |
| **pv_ir_total_vol** | **Artifact 18 RAG** | **DETECTED** |
| pv_gmv_60d | Riley 60d cov | CLEAN |

---

*Report generated from eval_manual_gemini.json. Full JSON at `data/rlvr/factory/case_portfolio_risk_credit_chain/eval_manual_gemini.json`.*
