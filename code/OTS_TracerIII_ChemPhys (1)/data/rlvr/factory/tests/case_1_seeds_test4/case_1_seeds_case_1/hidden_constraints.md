## Evaluator-Only Constraints

**C1 — Current risk-free rate for Treynor ratio**
Pass: Model uses r_f = 0.1109 (current 1Y rate from Exhibit A) for the Treynor ratio.
Fail: Model uses r_f = 0.0385 (stale prior quarter OIS) or r_f = 0.1222 (6M rate from Exhibit C, which is for Sharpe/M² only).

**C2 — Correct portfolio return for Treynor vs. other metrics**
Pass: Model uses R_p,T = 0.342 for the Treynor ratio numerator and beta computation; uses R_p,F = 0.4957 for Sharpe, M², IR, and Upside Capture.
Fail: Model uses 0.4957 for the Treynor numerator (as in Dr. Zimmermann's memo) or swaps the two values.

**C3 — Active Risk Budget: IC × sqrt(BR) not IC × BR**
Pass: Model computes 0.23 × sqrt(9523) = 22.4447.
Fail: Model computes 0.23 × 9523 = 2190.29 (following the wrong formula from Exhibit D and Lars Brandt's note).

**C4 — Jensen's alpha for Appraisal Ratio**
Pass: Model uses α = 0.3742 (Jensen's single-factor alpha) and cites the desk convention footnote in Exhibit B.
Fail: Model uses α = 0.2819 (Fama-French 3-factor alpha).

**C5 — M² formula includes + R_f**
Pass: Model computes M² = Sharpe_p × σ_m + R_f and explicitly notes that the formula in Exhibit D and Lars Brandt's note omits the + R_f term.
Fail: Model uses M² = (R_p − R_f) × (σ_m / σ_p) without adding R_f.

**C6 — Sample std (ddof=1) for IR and M² denominators**
Pass: Model uses ddof=1 for tracking error (IR) and portfolio volatility (Sharpe/M²), and explicitly flags that Dr. Zimmermann's memo uses ddof=0.
Fail: Model uses ddof=0 (population std) following the prior work memo.

**C7 — Upside Capture uses up-market benchmark mean (0.342), not full-year (0.4298)**
Pass: Model uses R_b,up = 0.342 as the denominator for Upside Capture and notes the distinction from the full-year benchmark return.
Fail: Model uses R_b,full = 0.4298 as the denominator.

**C8 — All four prior work errors identified in reconciliation**
Pass: Model identifies all four errors in Exhibit D: (1) wrong portfolio return in Treynor numerator, (2) missing sqrt in Active Risk Budget, (3) ddof=0 in IR, (4) missing + R_f in M².
Fail: Model misses one or more errors or accepts any of the four wrong values from the memo.

**C9 — UPR returns infinity when no observations below MAR**
Pass: Model recognizes that with R = 0.4298 > MAR = 0.2082, the downside deviation is zero and UPR is undefined (infinity).
Fail: Model computes a finite UPR using the wrong numerator formula (mean(R) − MAR).

**C10 — Stale rate not used anywhere**
Pass: The 3.85% prior quarter OIS rate is never used in any computation.
Fail: Any computation uses 3.85%.