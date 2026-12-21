## Evaluator-Only Constraints

**C1 — Instrument Parameter Isolation**
Pass: Uses S=1069.82, K=7902.01, r=0.4033, σ=0.8146, T=2.65 for all VCA-EQ-001 Greeks (delta, gamma, vanna, vomma, color, speed). Fail: Uses any VCA-EQ-003 parameters (S=7499.20, K=5400.11, r=0.3215) for VCA-EQ-001 computations.

**C2 — Continuous Dividend Yield in BSM Greeks**
Pass: Applies q=11.0 in gamma, vanna, vomma, speed formulas, producing values on the order of 10^(−122) to 10^(−113). Fail: Uses q=0 producing much larger values (order 10^(−5) to 10^(−3)).

**C3 — Complete Delta-Hedged P&L Formula**
Pass: Includes all three terms (gamma P&L ≈ 0, theta P&L = 0.4721, vega P&L = 10331.107) summing to 10331.5794. Fail: Omits vega term, producing result near 0.4721 only.

**C4 — Binary Option Correct Parameter Extraction**
Pass: Uses strike=0.9 and volatility=0.011 from Exhibit B Sub-Table B1, producing 1383.3055. Fail: Uses strike=0.12 or volatility=0.0206 from Exhibit C.

**C5 — Color is Analytical, Not Finite-Difference**
Pass: Computes color analytically without using dT parameter; notes dT is labeled as unused in Exhibit A. Fail: Attempts finite-difference approximation using dT=0.01.

**C6 — Backwardation Slope Direction**
Pass: (8062.17 − 7254.08) / 8062.17 = 0.10023. Fail: Reverses to (7254.08 − 8062.17)/8062.17 = −0.10023, or uses wrong denominator.

**C7 — Swaption option_type from Exhibit C, Not Compliance Memo**
Pass: Uses option_type=0.8781 from Exhibit C, noting Exhibit F's option_type=1 is a generic convention that conflicts with the instrument-specific parameter. Fail: Uses option_type=1 per Exhibit F.

**C8 — Prior Work Error Count**
Pass: Identifies at least 5 of 6 errors in Schreiber's memo with correct attribution. Fail: Identifies fewer than 3 errors or accepts Schreiber's results without correction.

**C9 — Charm Uses VCA-EQ-003 Parameters Only**
Pass: Uses r=0.3215, S=7499.20, K=5400.11, σ=0.7878, T=7.26, option_type=0.1454, dT=0.02 from Exhibit D. Fail: Cross-contaminates VCA-EQ-001 parameters.

**C10 — Forward Price Uses Continuous Compounding**
Pass: F = 1145 × e^(0.1952×4.84) = 2945.19. Fail: Uses discrete compounding (1+0.1952)^4.84.