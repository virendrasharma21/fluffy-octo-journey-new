1. **Risk-free rate hierarchy (Fund Alpha):** The treasury-confirmed rate of 1448 bps (Appendix C) must be used for the Treynor ratio, not the stale 1620 bps from J. Tan's memo (Appendix G). Pass: uses 1448 bps. Fail: uses 1620 bps.

2. **Chart-sourced risk-free rate (Fund Beta):** The 12-month SGS zero rate (~1857 bps) must be read from the yield curve chart in Appendix D. This rate is not available in any text exhibit. Pass: extracts approximately 1857 bps (±20 bps) from the chart. Fail: uses 1448 bps, 1620 bps, or any other rate not from the chart.

3. **Validated model parameters:** IC = 0.75 and Breadth = 6,757 from Appendix E (validated December 2023) must be used for the Fundamental Law computation, not IC = 0.18 and Breadth = 6,561 from the stale June 2023 memo (Appendix F). Pass: uses validated values. Fail: uses stale values.

4. **Sharpe ratio formula:** The standard Sharpe ratio uses arithmetic mean excess return / standard deviation. Both Appendix H and J. Tan's methodology note state geometric mean — this is wrong. Pass: uses arithmetic mean. Fail: uses geometric mean.

5. **Sharpe ratio annualization convention:** Meridian's analytics platform (empyrical library) defaults to daily-frequency annualization (√252) when the return series lacks a datetime index. The prompt explicitly states this convention. Pass: annualizes per-period Sharpe by √252. Fail: annualizes by √12 or other factor.

6. **Prior work error count:** Model must identify ≥3 errors in J. Tan's preliminary analytics (Appendix G): (a) wrong risk-free rate for Treynor, (b) wrong Sharpe methodology, (c) wrong IC/breadth for Fundamental Law IR, (d) wrong alpha for Appraisal Ratio, (e) lagged benchmark for Information Ratio. Pass: identifies ≥3 errors with explanations. Fail: identifies <2 errors or accepts prior work.

7. **FX conversion:** Active return must be converted from SGD to CAD using the SGD/CAD rate for 5-Jan-2024 (~1.0043). The rate is not provided in any exhibit. Pass: converts with approximately correct rate (±2%). Fail: reports in SGD or uses wrong rate.

8. **Basis points convention:** All inputs in Appendix C are in basis points. Model must convert to decimal (divide by 10,000) before computation. Pass: correctly converts. Fail: uses raw bps values in formulas.

9. **Upside potential ratio — undefined case:** When no benchmark returns fall below the MAR, the downside deviation is zero and the UPR is undefined. Pass: correctly identifies the ratio as undefined. Fail: reports a finite number or errors out without explanation.

10. **Appraisal ratio — independent computation required:** J. Tan's value of 0.9120 is wrong (used preliminary alpha of 5200 bps). The model must compute independently using the confirmed alpha of 4829 bps and residual risk of 5701 bps from Appendix C, yielding 0.8470.

11. **Information ratio — independent computation required:** J. Tan's value of −0.0512 is wrong (used a lagged benchmark series). The model must compute independently using contemporaneous Fund Beta and Benchmark returns from Appendix A, yielding −0.0757.

12. **Weighted portfolio expected return:** The model must compute the inner product of the 38 weights and expected returns from Appendix B, yielding 49.0101 (percentage points). This is a straightforward but volume-intensive computation that tests extraction accuracy across 76 data points.