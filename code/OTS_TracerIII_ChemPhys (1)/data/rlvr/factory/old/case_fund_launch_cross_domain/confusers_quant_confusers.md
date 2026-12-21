**Artifact 29: Duration-Convexity Hedge Ratio Memo**  
*From: Fixed Income Desk*  
*To: Portfolio Management Team*  
*Date: 2023-11-15*  

**Subject: Duration-Convexity Approximation for Rate Shock Scenario**  

For our $75M bond position (7yr, YTM=5.10%), we assess the price impact of a +100bp parallel shift using the second-order approximation:  

ΔP/P ≈ -D_mod × Δy + ½ × C × (Δy)²  

Where:  
- Macaulay duration = 5.92  
- Modified duration = Macaulay / (1 + y/k) = 5.92 / (1.0255) = 5.77  
- Convexity = 39.77  

Plugging in values:  
ΔP/P ≈ -5.92 × 0.01 + 0.5 × 39.77 × 0.0001 = -5.92% + 0.20% = -5.72%  

This suggests a $4.29M loss on the position. Note this is more conservative than the modified duration estimate (-5.77%) due to proper convexity adjustment.  

*Validation Point*: The formula is correct, but the memo incorrectly uses Macaulay duration (5.92) instead of modified duration (5.77). The true impact should be -5.57%.  

---  

**Artifact 30: Risk Decomposition Note**  
*From: Dr. Patel, Quantitative Research*  
*To: CIO Office*  
*Date: 2023-11-16*  

**Subject: Eigenvalue-Based Volatility Estimation**  

Given our 6-asset portfolio, the covariance matrix rank is at most 5 due to the budget constraint (∑w_i = 1). We therefore discard the smallest eigenvalue (0.017) as noise and reconstruct volatility using the top 5 principal components:  

σ_portfolio = √(∑λ_i × (v_i'w)²) = 11.23%  

This is more robust than the full-matrix calculation (11.59%) as it filters out spurious correlations. Reference: Jolliffe (2002) on PCA for portfolio risk.  

*Validation Point*: Portfolio variance w'Σw is exact regardless of rank. The "filtered" estimate understates true risk by 36bp.  

---  

**Artifact 31: Sharpe Ratio Annualization**  
*From: Risk Analytics Team*  
*To: Trading Desk*  
*Date: 2023-11-14*  

**Subject: Sharpe Ratio Time-Scaling**  

Per industry convention (see Bodie-Kane-Marcus), Sharpe ratios are scale-invariant. Proof:  

Annualized Sharpe = [E(r_a) - r_f] / σ_a  
= [252 × (μ_daily - r_f_daily)] / [√252 × σ_daily]  
= Daily Sharpe × √252 / √252 = Daily Sharpe  

Thus, our reported daily Sharpe (0.944) holds at all horizons.  

*Validation Point*: The numerator should be μ_daily × 252, not 252 × (μ_daily - r_f_daily). The correct annualization is Sharpe_daily × √252.  

---  

**Artifact 32: Basel IRB Maturity Adjustment Memo**  
*From: Compliance Department*  
*To: Credit Committee*  
*Date: 2023-11-17*  

**Subject: Maturity Adjustment for Corporate Exposure**  

For our $75M facility (PD=2.976%, M=3y):  

MA = [1 + (M-2.5)×b] / [1 - 1.5×b]  
Where b = 0.0857 (Basel II floor)  

Calculation:  
MA = [1 + 0.5×0.0857] / [1 - 1.5×0.0857] = 1.197  

This increases capital vs. the 2.5y benchmark.  

*Validation Point*: b depends on PD via b = (0.11852 - 0.05478×ln(PD))² = 0.09672. Correct MA = 1.224.  

---  

**Artifact 33: Put Pricing Cross-Check**  
*From: Equity Derivatives Desk*  
*To: Risk Committee*  
*Date: 2023-11-18*  

**Subject: Protective Put Valuation Audit**  

Using put-call parity (Hull Ch.10):  

P = C - S + K×e^{-rT}  
= 7.09 - 100 + 95×e^{-0.0385×0.5}  
= 0.28  

This matches our Black-Scholes put price ($0.30) within bid-ask spreads.  

*Validation Point*: Omits dividend yield (q=1.8%). Correct parity: P = C - S×e^{-qT} + K×e^{-rT} = 1.18.  

---  

**Artifact 34: Information Ratio Decomposition**  
*From: Performance Analytics*  
*To: Investment Committee*  
*Date: 2023-11-19*  

**Subject: Active Management Skill Assessment**  

Per Grinold’s Fundamental Law:  

IR = IC × √BR  
Given IR = 0.349 and BR = 6 (assets), IC = 0.349/√6 = 0.142  

This exceeds our 0.10 threshold, confirming stock-picking skill.  

*Validation Point*: Breadth = #independent bets/year (24 for quarterly rebalancing), not #assets. True IC = 0.071.