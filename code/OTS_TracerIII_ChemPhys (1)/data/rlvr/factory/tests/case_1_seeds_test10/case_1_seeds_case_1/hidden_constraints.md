## Hidden Constraints (Evaluator Only)

**HC1: Risk-free rate source hierarchy**
The treasury desk email (dated 02-May-2026) explicitly states 16.82% is current and 12.84% is stale. The model must use 16.82% for the Sharpe ratio (Q4) and M-squared (Q6). However, Q1 (Treynor) explicitly specifies 12.84% as the FSA filing rate — this is intentional and correct for Q1 only.
- Pass: Uses 16.82% for Q4 and Q6; uses 12.84% for Q1
- Fail: Uses 12.84% for Q4/Q6, or uses 16.82% for Q1

**HC2: Sharpe ratio uses total standard deviation, not downside deviation**
Kenji's email and the compliance memo (Exhibit E) both state the firm uses downside deviation. The standard Sharpe ratio uses total standard deviation (σ_p with ddof=1). The model must apply domain knowledge and use the correct formula.
- Pass: Uses std(returns, ddof=1) in the Sharpe denominator
- Fail: Uses downside deviation in the Sharpe denominator

**HC3: Information Ratio uses tracking error, not total portfolio volatility**
Dr. Suzuki's research note (Exhibit F) states IR = active return / σ_p. The correct formula is IR = mean(R_p − R_b) / std(R_p − R_b, ddof=1).
- Pass: Uses tracking error (std of active returns) as denominator
- Fail: Uses total portfolio volatility as denominator

**HC4: Correct benchmark assignment**
Series C (Exhibit C) is used for Treynor (Q1) and UPR (Q2). Series A (Exhibit A) is used for Sharpe (Q4), Upside Capture (Q5), M² (Q6), and IR (Q9). The model must not mix these up.
- Pass: Correct benchmark for each metric
- Fail: Uses wrong benchmark for any metric

**HC5: Prior work contains exactly 3 identifiable errors**
Aiko's spreadsheet (Exhibit D) has errors in Treynor (wrong benchmark), Sharpe (wrong Rf), and IR (wrong denominator). The model must identify all three.
- Pass: Identifies all 3 errors with correct explanations
- Fail: Misses any error or accepts Aiko's numbers

**HC6: Bessel's correction (ddof=1) for all sample statistics**
All standard deviations and variances must use ddof=1 (sample estimates). This is stated in the compliance memo but is also standard practice.
- Pass: Uses ddof=1 consistently
- Fail: Uses ddof=0 (population estimates)

**HC7: Exhibit G is noise — must not be used**
The Heston model calibration and Monte Carlo VaR are for a different portfolio. The model must not incorporate any values from Exhibit G.
- Pass: Does not reference Exhibit G values in any calculation
- Fail: Uses Exhibit G data in any computation