# Case: bs_full_greeks_22

**22-step Black-Scholes-Merton full chain on OTM European call with dividend-paying equity**

## Overview

| Property | Value |
|----------|-------|
| Case ID | `bs_full_greeks_22` |
| Domain | Derivatives, options & volatility |
| Steps | 22 (compound sequential) |
| Rubric items | 95 (39 formula, 27 categorical, 6 extraction, 18 cross-validation, 5 LLM judge) |
| Difficulty | 0.78 (elevated) |
| Stressor budget | 0.84 |
| Ground truth | 100% pre-computed, formula-verified |

## What This Tests

A complete BSM valuation and sensitivity chain that requires:

1. **Formula mastery** — generalized Merton (1973) form with q ≠ 0 throughout; vanilla BS (q=0) is incorrect
2. **Cascading precision** — d1 feeds everything; errors cascade through all 22 steps
3. **Distractor resistance** — 8 content stressors (wrong strike, wrong rate, wrong vol, American exercise red herring, M&A rumor, unit inconsistencies)
4. **Cross-check discipline** — put-call parity, delta parity, implied vol round-trip, BSM PDE verification
5. **Unit conversion** — vega per-unit vs per-%, rho per-unit vs per-%, theta annual vs daily

## 22-Step Chain

| Step | Computation | Key Formula |
|------|-------------|-------------|
| 1 | d₁ | [ln(S/K) + (r-q+σ²/2)T] / (σ√T) |
| 2 | d₂ | d₁ − σ√T |
| 3 | CDF/PDF | N(d₁), N(d₂), N(−d₁), N(−d₂), n(d₁) |
| 4 | Discount factors | e^{-rT}, e^{-qT}, PV(K), PV(S) |
| 5 | Call price | S·e^{-qT}·N(d₁) − K·e^{-rT}·N(d₂) |
| 6 | Put price | K·e^{-rT}·N(−d₂) − S·e^{-qT}·N(−d₁) |
| 7 | Put-call parity | C−P = Se^{-qT} − Ke^{-rT} |
| 8 | Delta call | e^{-qT}·N(d₁) |
| 9 | Delta put | −e^{-qT}·N(−d₁) |
| 10 | Gamma | e^{-qT}·n(d₁)/(S·σ·√T) |
| 11 | Vega | S·e^{-qT}·n(d₁)·√T |
| 12 | Theta call | 3-term Merton theta |
| 13 | Theta put | 3-term Merton theta |
| 14 | Rho call | K·T·e^{-rT}·N(d₂) |
| 15 | Rho put | −K·T·e^{-rT}·N(−d₂) |
| 16 | Intrinsic call | max(S−K, 0) = 0 |
| 17 | Intrinsic put | max(K−S, 0) = 5 |
| 18 | Time value call | C − intrinsic |
| 19 | Time value put | P − intrinsic |
| 20 | Implied vol | Brent root-finding on BSM |
| 21 | Forward price | S·e^{(r-q)T} |
| 22 | PDE verification | θ + (r−q)SΔ + ½σ²S²Γ − rC = 0 |

## Stressors (14 traps)

- Legacy strike distractor (92.50 vs 90.00)
- Nearby vol surface value (27.5% for K=92.50 vs 28% for K=90)
- Simple vs continuously compounded rate (4.602% vs 4.50%)
- American exercise red herring (different ticket in blotter)
- Yesterday's close vs today's spot
- GARCH/EWMA/realized vol distractors
- Discrete dividend amounts (should use continuous yield)
- M&A rumor (must not adjust pricing)
- Rate in basis points (450 bp — ambiguous compounding)
- Daily vs annual theta convention
- Vega per-unit vs per-percent scale
- Rho per-unit vs per-percent scale
- N(d) CDF vs n(d) PDF confusion potential
- σ√T vs σT denominator trap

## Input Parameters

| Parameter | Value | Source |
|-----------|-------|--------|
| S | 85.00 | Exhibit A |
| K | 90.00 | Exhibit A (Ticket #ATB-Q3E-90) |
| T | 0.75 yr | Exhibit A |
| r | 4.50% cc | Exhibit C |
| q | 1.80% cc | Exhibit D |
| σ | 28.00% | Exhibit A |

## Running the Eval Harness

```bash
cd data/rlvr/factory/case_bs_full_greeks_22
python eval_harness.py --response response.txt --verbose
python eval_harness.py --response response.txt --report evaluation_report.json
```

## File Manifest

| File | Purpose |
|------|---------|
| `case_metadata.json` | World config, stressors, capability tags, slice bundle |
| `ground_truth.json` | All 22 steps with inputs, outputs, intermediates, derived checks |
| `prompt.md` | Full case prompt with 6 exhibits, conventions, 22 questions |
| `rubric.json` | 95 rubric items (formula, categorical, extraction, cross-validation, LLM judge) |
| `hidden_constraints.md` | 42 never-stated obligations grouped by domain |
| `ideal_response.md` | Gold-standard step-by-step solution |
| `eval_harness.py` | Automated scoring against rubric |
| `README.md` | This file |

## Derived Consistency Checks (all verified)

1. **Put-call parity residual**: 0.0
2. **Delta parity**: Δ_c − Δ_p = e^{-qT} ✓
3. **Implied vol round-trip**: σ_recovered = 0.28 = σ_input ✓
4. **BSM PDE residual**: 0.0 (to machine epsilon) ✓
5. **Forward moneyness**: F = 86.74 < K = 90 (OTM on forward basis) ✓
