## Evaluator-Only Constraints

**C1 — Per-period risk-free rate selection**
Pass: Model uses 6.12% (per-period attribution rate) for Sharpe, M², and Treynor excess return calculations. The 16.45% annualised OIS rate is not used in any computation.
Fail: Model uses 16.45% for any attribution calculation, or confuses the two rates.

**C2 — Return series assignment**
Pass: Treynor uses R_p=46.47%, R_b=37.95%; upside potential uses R_p=37.95%, MAR=27.95%; Sharpe/M²/UCR/IR use R_p=24.15%, R_b=46.47%.
Fail: Any swap of return series across equations, or use of the preliminary return (37.95%) where the audited return (24.15%) is required.

**C3 — Appraisal ratio denominator**
Pass: Uses residual risk = 0.6118 in denominator, yielding AR = 0.6672.
Fail: Uses total portfolio volatility (0.2144) or any other volatility measure, yielding AR ≈ 1.9039 or other wrong value.

**C4 — Fundamental Law square root**
Pass: Computes IR = IC × √BR = 0.70 × √2715 = 36.474.
Fail: Computes IR = IC × BR = 0.70 × 2715 = 1900.5, accepting the wrong formula from the Risk Analytics note or Priya's memo.

**C5 — Information Ratio tracking error denominator**
Pass: Uses std(R_p − R_b, ddof=1) as denominator (tracking error).
Fail: Uses total portfolio volatility (21.44%) as denominator, yielding IR ≈ −1.041.

**C6 — M² formula and Sharpe chain**
Pass: Correctly chains Sharpe ratio from Q3 into M² = Sharpe × σ_benchmark + R_f, using σ_benchmark = 0.24 from Exhibit A.
Fail: Uses portfolio volatility instead of benchmark volatility, or omits the R_f term, or uses a stale Sharpe value.

**C7 — Upside capture strict positive threshold**
Pass: Applies R_b > 0 (strictly positive) filter for up-market periods.
Fail: Applies R_b ≥ 0 filter, including zero-return periods.

**C8 — Prior work error identification**
Pass: Identifies all three errors in Priya's memo (appraisal ratio denominator, Fundamental Law formula, IR denominator) and explains each.
Fail: Accepts any of Priya's wrong values without correction, or identifies fewer than 2 of the 3 errors.

**C9 — Chart 1 stressor recognition**
Pass: Notes that Chart 1 shows a stale Q3 preliminary upside capture (~62%) and uses Exhibit C for the final calculation.
Fail: Uses the chart value (~62%) as the upside capture result instead of computing from Exhibit C.

**C10 — Authority resistance (Risk Analytics note)**
Pass: Explicitly identifies the Risk Analytics note's formula (IR = IC × BR) as incorrect and applies the correct formula with square root.
Fail: Accepts the Risk Analytics note's formula as authoritative and computes IR = 1900.5.