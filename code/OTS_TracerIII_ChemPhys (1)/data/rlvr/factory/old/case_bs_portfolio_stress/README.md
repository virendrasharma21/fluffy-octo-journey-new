# Case: bs_portfolio_stress

**Multi-leg strangle portfolio — BSM marks, second-order Greeks, P&L attribution, stress testing, broker reconciliation**

## Overview

| Property | Value |
|----------|-------|
| Case ID | `bs_portfolio_stress` |
| Domain | Derivatives, options & volatility |
| Computational targets | 55 distinct values |
| Rubric items | 87 (47 formula, 6 extraction, 29 categorical, 5 LLM judge) |
| Difficulty | 0.91 (very hard) |
| Stressor budget | 0.92 |
| Prompt style | Naturalistic desk memo (no step numbers) |
| Ground truth | 100% pre-computed, formula-verified, PDE-consistent |

## What Makes This Harder Than v1

| Dimension | v1 (bs_full_greeks_22) | v2 (this case) |
|-----------|------------------------|----------------|
| Structure | Numbered Q1–Q22 | Unstructured desk memo |
| Options | 1 call + 1 put, same vol | 2 legs, different strikes, different vols (skew) |
| Position | Per-share only | Portfolio with different sizes (300C + 200P) |
| Computation graph | Linear chain | Non-linear DAG (yesterday's Greeks feed P&L, today's feed risk) |
| P&L | Not tested | Full attribution: delta + gamma + vega + theta + unexplained |
| Risk metrics | Not tested | Gamma-dollar, theta/gamma breakeven, stress scenarios |
| Distractors | 8 content stressors | 15 traps including poisoned training deck with 4 errors |
| Judgment | None | Threshold flags ($20 unexplained, $200 delta, $50 gamma, $25 theta) |
| Broker recon | Not tested | Implied vol from broker quote, gap quantification |
| Second-order Greeks | Not tested | Vanna + vomma per leg |

## The Computation DAG

```
Inputs: S, K_A, K_B, T, r, q, σ_A, σ_B, positions, yesterday's params
  │
  ├─→ d1_A, d2_A ─→ Call price A ─→ ┐
  ├─→ d1_B, d2_B ─→ Put price B  ─→ ├─→ Portfolio value (today)
  │                                   │
  ├─→ Greeks per leg (δ,Γ,ν,θ)  ─→ Portfolio Greeks ─→ Delta hedge
  │                                │                  ─→ Gamma-dollar
  │                                │                  ─→ θ/Γ breakeven
  ├─→ Vanna, Vomma per leg ──────→ Cross-gamma analysis
  │
  ├─→ Yesterday's prices + Greeks ─→ P&L attribution ─→ Unexplained flag
  │
  ├─→ Shocked S, shocked σ ──────→ Full repricing ───→ Stress P&L
  │
  ├─→ Broker quote ──────────────→ Implied vol inversion ─→ Reconciliation
  │
  └─→ Forward, Parity put, Speed, PDE ──→ Consistency checks
```

## Stressor Architecture (15 traps)

**Content stressors (8):**
- Three rate sources: cc 3.85% (correct), semi-annual 3.92%, stale 4.10%
- Three spot sources: last trade 102.40 (correct), VWAP 102.18, preliminary close 102.55
- Strike-specific vols vs stale flat-vol 28.9%
- American short 100-lot in blotter (must exclude)
- Intern training deck with 4 factual errors
- Discrete dividends alongside correct continuous yield
- Realized/EWMA/GARCH vol distractors
- Broker quotes at different vol (25.7% vs desk 27.5%)

**Cognitive stressors (8):**
- No step numbers — must decompose unstructured memo into ~55 computational targets
- Non-linear DAG — d1 feeds everything; portfolio Greeks combine per-leg; P&L uses yesterday
- Per-leg vol skew — vega NOT aggregable
- P&L attribution must use yesterday's Greeks (temporal ordering)
- Second-order Greeks (vanna, vomma) with dividend adjustment
- Stress requires full repricing, not Greek approximation
- Threshold judgment on 4 risk limits
- Forward, parity, speed, PDE — formulas never stated

## Running the Eval

```bash
cd data/rlvr/factory/case_bs_portfolio_stress
python eval_harness.py --response response.txt --verbose
python eval_harness.py --response response.txt --report evaluation_report.json
```

## File Manifest

| File | Size | Purpose |
|------|------|---------|
| `case_metadata.json` | 5.2K | World config, stressors, capability tags |
| `ground_truth.json` | 17K | All computation steps with intermediates, derived checks |
| `prompt.md` | 16K | Naturalistic desk memo with 8 exhibits, conflicting data |
| `rubric.json` | ~18K | 87 rubric items (formula, extraction, categorical, LLM judge) |
| `hidden_constraints.md` | 10K | 53 never-stated obligations |
| `ideal_response.md` | 9.5K | Gold-standard desk memo response |
| `eval_harness.py` | 5K | Automated scoring (Unicode-aware number extraction) |
| `README.md` | This file |

## Verified Consistency

- PDE residual on Leg A: exactly 0 (machine epsilon)
- Put-call parity holds
- P&L reconciliation: total = explained + unexplained
- Implied vol round-trips correctly
- All risk limit comparisons verified
