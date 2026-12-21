 scaling = 15.8745
- Annualized Sharpe = 38.567

**Q6. Active Risk Budget**
- IC = 0.98
- Breadth = 9,308
- IR = 0.98 * sqrt(9308) = 94.548

**Q7. Appraisal Ratio**
- Alpha = 0.0125
- Residual Risk = 0.1638
- Ratio = 0.07631

**Q8. M-squared**
- Sharpe_p (unannualized) = 2.42949
- StdDev(Alpha) = 0.084756
- r_f = 0.0512
- M^2 = 0.2571

**Q9. Information Ratio**
- Mean(Port A) = 0.246769
- Mean(Alpha) = 0.224722
- StdDev(Port A) = 0.080498
- IR = 0.27388
- Note on currency: Unitless ratio.

**Q10. Reconciliation**
- Treynor: Wei used Port A instead of Alpha, or calculated Beta incorrectly.
- UPR: Wei used a simplified downside deviation (likely mean downside instead of root mean square).
- Weighted Return: Wei excluded two sub-funds.
- Upside Capture: Wei likely made an arithmetic error or used a different benchmark.
- Sharpe: Wei used the wrong r_f (1.36% instead of current 5.12%) and failed to apply the sqrt(252) annualization convention.
- Active Risk Budget: Wei used the outdated Breadth (5,450 instead of 9,308).
- Appraisal Ratio: Wei inverted the formula (Residual Risk / Alpha).
- M-squared: Wei used the wrong r_f (1.36%) and likely the wrong Sharpe input.
- Information Ratio: Wei computed it in MXN and got 0.1847, likely using tracking error instead of total volatility. Compliance requested NOK conversion, but as a unitless ratio, it requires no conversion.

The plan is solid. I will format the output professionally as requested.
