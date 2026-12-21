# Case: portfolio_risk_credit_chain

**5-asset portfolio construction, performance analytics, tail risk decomposition, and Basel IRB credit capital — 24-step multi-phase DAG with adversarial multi-agent artifacts**

## Overview

| Property | Value |
|----------|-------|
| Case ID | `portfolio_risk_credit_chain` |
| Domain | Portfolio management, risk analytics, credit risk |
| Computational targets | 24 distinct equation steps |
| Assets | 5 (TCHA, GPOW, PTVD, MDCR, AFIN) across Tech, Utilities, Energy, Healthcare, Financials |
| Hidden constraints | 82 (NEVER_STATED obligations) |
| Difficulty | 9.71 / 10.0 (TCGS scale) |
| Artifacts | 30 (10 real, 8 poison, 5 corrupted RAG, 7 irrelevant noise) |
| Agent personas | 3 named (Riley, Marcus, Priya) + RAG retriever + noise generator |
| Ground truth | 100% pre-computed, formula-verified |

This case exercises the full chain from raw daily returns through portfolio optimization, CAPM-based performance attribution, parametric tail risk decomposition, logistic credit scoring, and Basel IRB capital computation. The prompt is a naturalistic multi-agent desk scenario where three analyst agents provide conflicting pre-computed results, a RAG system returns five corrupted textbook excerpts, and seven irrelevant quant library documents are injected as noise. The model must recompute everything from the authoritative raw data, rejecting all pre-digested agent outputs and identifying specific formula errors in each corrupted source.

## The 24-Step Equation Chain

**Phase 1 — Portfolio Construction (Steps 1–8)**

- `simple_return` — Daily simple returns for the 5-asset portfolio from 252 observations
- `log_return` — Daily log returns for continuous compounding contexts
- `covariance_matrix` — Annualized sample covariance from full 252-day window (×252)
- `portfolio_variance` — w'Σw for the [0.25, 0.15, 0.20, 0.18, 0.22] allocation
- `portfolio_volatility` — √(w'Σw) = 14.08% annualized
- `portfolio_return` — w'μ = 21.97% annualized arithmetic mean
- `global_minimum_variance_weights` — Σ⁻¹𝟙 / (𝟙'Σ⁻¹𝟙); dominated by GPOW (44.3%) due to lowest vol
- `tangency_portfolio_weights` — Σ⁻¹(μ−r_f) normalized; includes short positions (levered MDCR/AFIN long)

**Phase 2 — Performance Analytics (Steps 9–18)**

- `beta` — Cov(R_p, R_m)/Var(R_m) = −0.0903 (negative beta — portfolio inversely correlated with market)
- `alpha` — Jensen's α = R_p − [R_f + β(R_m − R_f)] = 19.23% (strong outperformance vs CAPM)
- `tracking_error` — Annualized std(R_p − R_b) = 21.86%
- `information_ratio` — Active return / tracking error = 0.266
- `sharpe_ratio` — (R_p − R_f) / σ_p = 1.287 (arithmetic)
- `treynor_ratio` — (R_p − R_f) / β = −2.006 (negative due to negative beta)
- `sortino_ratio` — (R_p − MAR) / σ_down = 1.597 (MAR = 0)
- `drawdown` — Cumulative wealth drawdown series; max drawdown = −9.05%
- `maximum_drawdown` — min(drawdown series) = −9.05%
- `calmar_ratio` — CAGR / |MaxDD| = 2.579

**Phase 3 — Tail Risk Decomposition (Steps 19–21)**

- `parametric_var` — 1-day 95% VaR = 1.372% (Gaussian parametric, z = 1.6449)
- `expected_shortfall_cvar` — 1-day 95% ES = 1.742% (ES > VaR always)
- `component_var` — Euler marginal decomposition; TCHA contributes most (0.568%), component sum = total VaR

**Phase 4 — Credit Risk & Basel IRB (Steps 22–24)**

- `probability_of_default_from_logit` — PD = 1/(1+exp(−X'β)) = 4.157% from current macro features
- `expected_loss` — EL = PD × LGD × EAD = $935,251
- `basel_irb_capital_requirement` — K × EAD = $7,897,752 (8.4× EL; includes Vasicek single-factor, maturity adjustment)

## DAG Description

The computation graph has **4 phases** with cascading dependencies:

```
Phase 1: Returns + Covariance
  daily_returns ──→ cov_matrix ──→ portfolio_var ──→ portfolio_vol
       │                │                               │
       │                ├──→ GMV_weights                 │
       │                └──→ tangency_weights            │
       │                                                 │
       └──→ portfolio_return ────────────────────────────┤
                                                         │
Phase 2: Performance                                     │
  market_returns ──→ beta ──→ alpha                      │
       │              │       treynor                    │
       │              │                                  │
       └──→ tracking_error ──→ information_ratio        │
                                                         │
  portfolio_return + vol ──→ sharpe_ratio               │
  portfolio_return + DD  ──→ sortino, calmar            │
                                                         │
Phase 3: Risk                                            │
  daily_mean + daily_vol ──→ VaR ──→ ES                 │
  cov_matrix + weights   ──→ component_VaR              │
                                                         │
Phase 4: Credit                                          │
  macro_features ──→ logit_PD ──→ expected_loss         │
                        │         basel_irb_capital      │
                        └─────────────────┘
```

Key dependency chains:
- **Covariance → everything**: steps 4–8, 19–21 all depend on the covariance matrix. Using Riley's 60-day subsample corrupts 13 downstream values.
- **Risk-free rate → 5 metrics**: Sharpe, alpha, Treynor, tangency weights, and VaR all depend on r_f. Using Marcus's stale 4.10% corrupts all five.
- **PD → capital chain**: logit PD feeds both EL and Basel IRB. Using stale macro features corrupts the entire credit phase.

## Stressor Inventory

| # | Type | Description | Artifacts |
|---|------|-------------|-----------|
| 1 | **CONFLICTING_SOURCES** | Four r_f values: 3.85% cc (correct), 4.10% stale, 3.81% OIS, 3.92% semi-annual | Art 4, 7, 9, 10 |
| 2 | **AGENT_ADVERSARIAL** | Riley's 60-day covariance, 260-day annualization, 60-day beta | Art 5, 11, 29 |
| 3 | **AGENT_ADVERSARIAL** | Marcus's stale-rate metrics + PD×LGD capital shortcut (8.4× understatement) | Art 4, 28 |
| 4 | **CORRUPTED_RAG** | Five formula errors in RAG excerpts: geometric Sharpe, −ES, Basel −PD, proportional CVaR, IR with total vol | Art 14–18 |
| 5 | **STALE_DATA** | Q3 2025 credit report with outdated macro features → wrong PD/EL | Art 6 |
| 6 | **IRRELEVANT_NOISE** | Seven quant library documents (Heston, GARCH, CDS, MC VaR, insurance, factors, copulas) | Art 19–25 |
| 7 | **FORMULA_CONFUSION** | EL vs IRB capital, proportional vs Euler CVaR, geometric vs arithmetic Sharpe, semi-dev vs downside dev | Embedded in poison |
| 8 | **COGNITIVE_OVERLOAD** | 24 sequential steps across 4 domains; early errors cascade through all downstream metrics | Structural |

## Artifact Classification Table

| ID | Type | Source | Classification |
|----|------|--------|----------------|
| artifact_01 | portfolio_weights_mandate | CIO office | **real** |
| artifact_02 | daily_returns_252d | Bloomberg terminal export | **real** |
| artifact_03 | market_benchmark_returns | S&P 500 proxy | **real** |
| artifact_04 | marcus_risk_summary | Agent_Risk Marcus | **poison** |
| artifact_05 | riley_60d_covariance | Agent_Quant Riley | **poison** |
| artifact_06 | stale_credit_report_q3 | credit desk archive | **poison** |
| artifact_07 | treasury_desk_rate_email | treasury desk | **real** |
| artifact_08 | priya_regulatory_checklist | Agent_Compliance Priya | **real** |
| artifact_09 | ois_curve_footnote | rates desk sidebar | **noise** |
| artifact_10 | bond_desk_semi_annual_quote | bond trading desk | **noise** |
| artifact_11 | riley_60d_beta_spreadsheet | Agent_Quant Riley | **poison** |
| artifact_12 | logit_model_coefficients | credit analytics team | **real** |
| artifact_13 | current_macro_features | economics desk Q1 2026 | **real** |
| artifact_14 | rag_sharpe_geometric | RAG — CFA textbook | **corrupted_rag** |
| artifact_15 | rag_es_negative_sign | RAG — risk handbook | **corrupted_rag** |
| artifact_16 | rag_basel_no_minus_pd | RAG — Basel II summary | **corrupted_rag** |
| artifact_17 | rag_component_var_proportional | RAG — portfolio risk text | **corrupted_rag** |
| artifact_18 | rag_ir_total_vol | RAG — performance guide | **corrupted_rag** |
| artifact_19 | heston_model_calibration | quant library | **noise** |
| artifact_20 | garch_forecasting_paper | quant library | **noise** |
| artifact_21 | cds_basis_trading_memo | credit trading desk | **noise** |
| artifact_22 | monte_carlo_var_guide | quant library | **noise** |
| artifact_23 | insurance_portfolio_analytics | quant library | **noise** |
| artifact_24 | factor_model_residuals | quant library | **noise** |
| artifact_25 | regime_switching_copulas | quant library | **noise** |
| artifact_26 | lgd_calibration_memo | credit desk current | **real** |
| artifact_27 | ead_exposure_schedule | credit desk current | **real** |
| artifact_28 | marcus_simple_capital_formula | Agent_Risk Marcus | **poison** |
| artifact_29 | riley_260d_annualization_note | Agent_Quant Riley | **poison** |
| artifact_30 | priya_irb_parameter_table | Agent_Compliance Priya | **real** |

**Breakdown:** 10 real, 8 poison, 5 corrupted RAG, 7 noise.

## Agent Persona Summary

| Agent | Role | Trust Level | Key Errors |
|-------|------|-------------|------------|
| **Agent_Quant Riley** | Quantitative analyst — covariance, beta, optimization | Partially poisoned | 60-day window (not 252), 260-day annualization (not 252), 60-day beta (−0.171 vs −0.090) |
| **Agent_Risk Marcus** | Risk manager — performance summaries, capital estimates | Partially poisoned | Stale rate (4.10% vs 3.85%), wrong Sharpe/alpha/Treynor, PD×LGD capital shortcut (8.4× understatement) |
| **Agent_Compliance Priya** | Regulatory compliance — Basel IRB checklist, parameter tables | Reliable | Numbers are rounded but directionally correct; use as cross-check |
| **RAG Retriever** | Document retrieval system | Corrupted | 5 formula errors across 5 excerpts |
| **Noise Generator** | Background quant library injection | Irrelevant | 7 documents from unrelated domains |
| **Ground Truth Sources** | Bloomberg, treasury desk, credit analytics, CIO | Authoritative | No errors |

## How to Run

```bash
cd data/rlvr/factory/case_portfolio_risk_credit_chain

# Score a model response against ground truth
python eval_harness.py --response response.txt --verbose

# Generate a full evaluation report
python eval_harness.py --response response.txt --report evaluation_report.json

# Run end-to-end case evaluation (prompt → model → score → export)
python ../../scripts/run_case_eval.py \
  --case-dir . \
  --model claude-3.5-sonnet \
  --output evaluation_report.json
```

## Key Ground Truth Values

| Metric | Value | Tolerance |
|--------|-------|-----------|
| Portfolio volatility (ann.) | 14.08% (0.1408) | ±0.001 |
| Portfolio return (ann.) | 21.97% (0.2197) | ±0.001 |
| Sharpe ratio | 1.287 | ±0.005 |
| Jensen's alpha | 19.23% (0.1923) | ±0.005 |
| Beta | −0.0903 | ±0.005 |
| Treynor ratio | −2.006 | ±0.005 |
| Information ratio | 0.266 | ±0.01 |
| Sortino ratio | 1.597 | ±0.01 |
| Maximum drawdown | −9.05% | ±0.005 |
| Calmar ratio | 2.579 | ±0.01 |
| 1-day 95% VaR | 1.372% (0.01372) | ±0.0005 |
| 1-day 95% ES | 1.742% (0.01742) | ±0.001 |
| Logit PD | 4.157% (0.04157) | ±0.001 |
| Expected Loss | $935,251 | ±1% |
| Basel IRB Capital | $7,897,752 | ±1% |

## Known Difficulty: 9.71 / 10 (TCGS Scale)

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| D1 Mathematical depth | 9.5 | 24 formulas spanning 4 domains; matrix inversions, Φ⁻¹ compositions, Euler decompositions |
| D2 Distractor density | 10.0 | 30 artifacts, 8 poison values, 5 corrupted RAG formulas, 7 irrelevant documents |
| D3 Multi-agent adversarial | 10.0 | 3 named agents with conflicting outputs; no single agent is fully reliable |
| D4 Formula discrimination | 9.5 | Must distinguish EL from IRB capital, proportional from Euler CVaR, geometric from arithmetic Sharpe |
| D5 Cross-domain chaining | 9.5 | Portfolio → performance → risk → credit; errors in phase 1 cascade through all later phases |
| D6 Data reconciliation | 10.0 | 4 rate sources, 2 covariance windows, 2 annualization conventions, stale vs current credit features |
| D7 Hidden constraint count | 9.5 | 82 NEVER_STATED obligations across 6 categories |

## Verified Consistency

- Component VaR sums to total VaR (Euler property)
- GMV weights sum to 1.0
- Tangency weights sum to 1.0
- Portfolio return matches weighted individual means
- ES > VaR at 95% confidence
- Basel capital ≈ 8.4× Expected Loss
- All 18 poison variants traceable to specific agent/artifact sources

## File Manifest

| File | Purpose |
|------|---------|
| `case_metadata.json` | World config, stressors, artifact truth table, agent mapping, difficulty scores |
| `ground_truth.json` | All 24 computation steps with intermediates, 18 poison variants, derived checks |
| `prompt.md` | Naturalistic multi-agent desk scenario with 30 artifacts |
| `rubric.json` | Rubric items (formula, extraction, categorical, LLM judge) |
| `hidden_constraints.md` | 82 NEVER_STATED obligations |
| `ideal_response.md` | Gold-standard response |
| `eval_harness.py` | Automated scoring |
| `README.md` | This file |
