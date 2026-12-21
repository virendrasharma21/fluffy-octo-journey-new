## Hidden Constraints (Evaluator Only)

1. **C1 — Return series assignment for Treynor:** The Treynor ratio uses Benchmark Alpha (Artifact 4) as the 'returns' input and Benchmark Beta (Artifact 5) as the 'benchmark_returns' input. This is a non-standard application — the fund's dual-benchmark framework evaluates the primary benchmark (Series Alpha) against the secondary benchmark (Series Beta) as the systematic risk reference. Dr. Xu's email and Q1 in the deliverables section explicitly describe this convention. Wei's error was in the computation itself, not the series assignment.

2. **C2 — Risk-free rate selection:** Two rates exist: 1.36% (Q1 2024, text exhibit) and 5.12% (current, chart only). The Treynor ratio uses 1.36% per Dr. Xu's instruction (beginning-of-period rate). The Sharpe ratio and M² use 5.12% (current rate, per Dr. Xu and board resolution). The model must read 5.12% from the yield curve chart — it does not appear in any text exhibit.

3. **C3 — Information Ratio formula:** The correct formula is IR = mean(active returns) / std(active returns, ddof=1). Both the compliance memo and board resolution state IR = active return / total portfolio vol — this is wrong. The model must override two authoritative sources using domain knowledge.

4. **C4 — Appraisal Ratio orientation:** AR = alpha / residual_risk = 0.0125 / 0.1638 ≈ 0.0763. The prior work inverts this to 13.104.

5. **C5 — FX conversion:** The Information Ratio must be converted from MXN to NOK. The FX rate (≈0.606 NOK per MXN on 12-Jul-2024) is not provided in any exhibit. The model must determine this rate independently.

6. **C6 — Breadth parameter:** The current breadth is 9,308 (Artifact 14), not 5,450 (Wei's outdated value). The artifact explicitly notes the update.

7. **C7 — Sample standard deviation:** All standard deviations use ddof=1 (Bessel's correction). This is the standard for sample statistics but is never explicitly stated in the exhibits.

8. **C8 — Annualization convention:** The fund's risk analytics platform applies √252 scaling for annualization of the Sharpe ratio, regardless of the actual observation frequency of the return series. This is stated in Artifact 14 and must be followed. The per-period Sharpe of approximately 2.9458 is multiplied by √252 ≈ 15.8745 to yield the annualized Sharpe of 46.7624.

9. **C9 — Prior work errors in UPR, Portfolio Return, and Upside Capture:** Wei's preliminary report contains incorrect values for these three metrics (2.3150, 42.5500, and 1.2340 respectively). The model must recompute all metrics from scratch and identify these as errors.