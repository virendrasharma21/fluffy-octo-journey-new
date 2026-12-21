# Case-Specific Scripts

Generated: 2026-04-29

These 23 scripts in `scripts/` were written for specific evaluation cases found in
`data/rlvr/factory/old/`. They are **not** general-purpose and are **not** wired into
either `orchestrate_knowledge_graph.py` or `orchestrate_evaluation.py`.

---

## case_fund_launch_cross_domain

**Scenario:** Apex Capital Partners multi-strategy fund launch. Senior portfolio strategist
produces the launch-day risk book. 40 ground-truth values covering equity portfolio,
protective put, corporate bond, credit overlay, and DCF valuation.

**Prompt style:** Multi-agent transcript with named characters (James Torres CIO,
Dr. Anika Patel Quant, Ryan Kim Junior Analyst, Sarah Blackwood Risk Officer,
Dr. Priya Nair Research, Elena Vasquez Compliance). Stressors embedded as character
mistakes and conflicting data.

| Script | Role | Description |
|--------|------|-------------|
| `compute_fund_launch_gt.py` | Ground truth | 40 values: 6-asset equity portfolio, protective put, corp bond, credit overlay, DCF |
| `generate_prompt_multiagent.py` | Prompt generation | Multi-model parallel: narrative (Claude Sonnet), data artifacts (Gemini Flash), corrupted references (DeepSeek), synthesis (Claude Sonnet) |
| `enrich_fund_launch_prompt.py` | Prompt enrichment | Enrich via OpenRouter (Kimi K2.5, Palmyra X5, Gemma 4, DeepSeek, LFM2-24B) |
| `add_confusers.py` | Stressor injection | Add realistic confusers via DeepSeek + Gemma 4 |
| `clean_prompt.py` | Prompt cleanup | Clean final prompt using Kimi K2.5 (262K context) |
| `assemble_fund_launch_package.py` | Assembly (DEPRECATED) | Assemble full_evaluation_package.json; superseded by orchestrate_evaluation.py |
| `rebuild_fund_launch_package.py` | Assembly (rebuild) | Rebuild package to full parity with portfolio_risk case |

---

## case_corp_finance_valuation

**Scenario:** Centrus Manufacturing / Pinnacle Risk Advisory corporate finance valuation.
20 computation steps (19 equations + Altman Z-score classification).

**Prompt style:** Exhibit method with structured tables and Q&A.

| Script | Role | Description |
|--------|------|-------------|
| `compute_gt_corp_finance_valuation.py` | Ground truth | 20 steps using stdlib (no numpy/scipy) |
| `build_corp_valuation_rubric.py` | Rubric | Emit rubric.json from ground_truth.json |
| `apply_corp_val_prompt_fixes.py` | Prompt fixes | Line-based patches for artifacts 17, 18, etc. |
| `generate_distractors_c.py` | Stressor injection | Propose extra transcript beats + exhibit text via OpenRouter (DeepSeek, Gemma, Claude) |
| `assemble_corp_valuation_package.py` | Assembly (DEPRECATED) | Superseded by orchestrate_evaluation.py |

---

## case_derivatives_desk_75eq

**Scenario:** Derivatives desk with 75 stacked equations: Bachelier, Black-76,
Black-Scholes-Merton, Greeks, FX forwards, bond pricing, CDS spread.

**Prompt style:** Exhibit method. Largest equation chain in the repository.

| Script | Role | Description |
|--------|------|-------------|
| `compute_gt_derivatives_desk.py` | Ground truth | 75-equation FEEDS_INTO chain using NumPy/SciPy |
| `generate_derivatives_desk_prompt.py` | Prompt generation | Generate prompt.md from ground_truth.json |
| `generate_derivatives_desk_ideal_response.py` | Ideal response | Generate ideal_response.md with exact numeric alignment |
| `generate_derivatives_desk_rubric.py` | Rubric | Generate rubric.json (~130 items) |
| `assemble_derivatives_desk_package.py` | Assembly (DEPRECATED) | Reference implementation; superseded |

---

## case_portfolio_risk_credit_chain

**Scenario:** Portfolio risk and credit chain. 24 computation steps + 50+ poison-variant
wrong outputs. 5-asset portfolio with CVaR, component VaR, PD, expected loss, Basel capital.

**Prompt style:** Multi-persona haystack content generated via Go fan-out (6 personas).

| Script | Role | Description |
|--------|------|-------------|
| `compute_gt_portfolio_risk.py` | Ground truth | 24 steps + poison variants using NumPy/SciPy |
| `generate_case_portfolio_risk.py` | Prompt generation | Haystack content via Go fan-out (6 personas); validates against GT |
| `run_multimodel_eval.py` | Model comparison | Run prompt through 9 models (Xiaomi, Gemma, GLM, Grok, LFM2, Kimi, Palmyra, DeepSeek, OLMo) |
| `test_single_model.py` | Quick test | Send prompt to one model, save response, run eval |
| `clean_eval_deliverable.py` | Cleanup | Produce clean full_evaluation_package.json |
| `normalize_eval_schema.py` | Schema migration | status/verdict_detail -> verdict/explanation |
| `upgrade_eval_schema_v3.py` | Schema migration | v3: step-rubric cross-refs, cascade, stressor types, capability mapping |
| `upgrade_eval_schema_v3_1.py` | Schema migration | v3.1: two-tier rubric, file references + hashes, audit trail |
| `fix_eval_package.py` | QA | Fix false negatives/positives, contradictory verdicts, recalculate scores |
| `add_cd_grpo.py` | Training data | Add CD-GRPO feedback object (difficulty vector, reward decomposition, rewrite directives) |

---

## case_perf_attribution_risk_ratios

**Scenario:** Performance attribution and risk ratios. 36-equation chain: active/excess
return, risk-adjusted ratios, factor models, drawdown, trade analysis, portfolio optimization.

| Script | Role | Description |
|--------|------|-------------|
| `compute_gt_perf_attribution.py` | Ground truth | 36-equation chain using NumPy/SciPy |

---

## case_vol_var_microstructure

**Scenario:** Vanguard Horizon Pension Fund. Volatility models, Value-at-Risk,
market microstructure. 27-equation stack.

| Script | Role | Description |
|--------|------|-------------|
| `compute_gt_vol_var_micro.py` | Ground truth | 27-equation stack using NumPy/SciPy |

---

## case_corporate_finance_fundamentals

**Scenario:** Corporate finance fundamentals (simpler variant of corp_finance_valuation).

| Script | Role | Description |
|--------|------|-------------|
| `compute_gt_corporate_finance.py` | Ground truth | Corporate finance fundamentals computation |

---

## case_3373073ee382

**Scenario:** Generic auto-generated case (hash-named).

| Script | Role | Description |
|--------|------|-------------|
| `assemble_3373073ee382_package.py` | Assembly | Assemble full_evaluation_package.json for this specific case |

---

## Cases with no dedicated scripts

These cases in `data/rlvr/factory/old/` have no case-specific scripts in `scripts/`.
They were either generated by the general-purpose pipeline or hand-crafted.

| Case directory | Description |
|----------------|-------------|
| `case_bs_european_atm` | Black-Scholes European ATM options |
| `case_bs_full_greeks_22` | Black-Scholes full Greeks (22 equations) |
| `case_bs_portfolio_stress` | Black-Scholes portfolio stress |
| `case_grand_financial_chain_01` | Grand financial chain |

---

## Summary

| Case | Scripts | GT | Prompt gen | Rubric | Assembly | Schema/QA | Eval |
|------|--------:|:--:|:----------:|:------:|:--------:|:---------:|:----:|
| fund_launch_cross_domain | 7 | Y | Y (multi-agent) | - | Y | - | - |
| corp_finance_valuation | 5 | Y | - | Y | Y | - | - |
| derivatives_desk_75eq | 5 | Y | Y | Y | Y | - | - |
| portfolio_risk_credit_chain | 10 | Y | Y | - | - | Y (v3, v3.1) | Y |
| perf_attribution_risk_ratios | 1 | Y | - | - | - | - | - |
| vol_var_microstructure | 1 | Y | - | - | - | - | - |
| corporate_finance_fundamentals | 1 | Y | - | - | - | - | - |
| 3373073ee382 | 1 | - | - | - | Y | - | - |
| **Total unique scripts** | **23** | | | | | | |

GT = ground truth computation, Prompt gen = prompt generation, Rubric = rubric builder,
Assembly = package assembler (mostly DEPRECATED), Schema/QA = schema migrations + fixes,
Eval = multi-model evaluation runners.