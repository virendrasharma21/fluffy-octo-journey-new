# Hidden constraints — `case_portfolio_risk_credit_chain`

These are **NEVER_STATED** obligations: the model must satisfy them from messy multi-agent exhibits, prior finance knowledge, and reconciliation discipline. They are **not** restated in the visible prompt. Evaluators use this list to score responses; any violation is a rubric deduction.

---

## I. Portfolio Construction & Covariance (1–15)

1. **Sample covariance from full 252-day window**: use the full 252 daily return observations when estimating the sample covariance matrix; do **not** substitute Agent_Quant Riley's 60-day rolling subsample (Artifact 5), which yields a materially different covariance structure.

2. **Annualization factor for volatility**: annualize daily vol by multiplying by **√252** (trading days); do **not** use √260 (Riley's spreadsheet default) or √365 (calendar days).

3. **Annualization factor for mean returns**: annualize daily mean returns by multiplying by **252**; do **not** use 260 or 365.

4. **Log returns for continuous compounding contexts only**: log returns (`ln(P_t/P_{t-1})`) are appropriate for continuous-time models and compounding; **simple returns** (`P_t/P_{t-1} - 1`) are the correct basis for discrete portfolio return aggregation via `w'R`.

5. **Portfolio return is w'μ using arithmetic annualized means**: expected return = Σ w_i × μ_i where μ_i are annualized arithmetic means; do **not** substitute geometric means or log-return means into this linear combination.

6. **Portfolio variance is w'Σw**: compute using the full-period annualized covariance matrix from step 3; do **not** use a correlation matrix without converting to covariance first (Σ = diag(σ) × ρ × diag(σ)).

7. **Portfolio volatility is √(w'Σw)**: a single square root of the variance, not the weighted average of individual volatilities (which ignores correlations).

8. **Weights must sum to 1.0**: the given weights [0.25, 0.15, 0.20, 0.18, 0.22] sum to exactly 1.0; any re-normalization or "cash residual" adjustment is an error.

9. **GMV weights use full-period covariance**: Global Minimum Variance weights are Σ⁻¹𝟙 / (𝟙'Σ⁻¹𝟙) using the 252-day covariance, not the 60-day subsample that Riley's spreadsheet provides.

10. **GMV weights must sum to 1.0**: the normalization by 𝟙'Σ⁻¹𝟙 guarantees this; a sum materially different from 1.0 indicates a matrix inversion or normalization error.

11. **Tangency weights require excess returns**: the tangency portfolio formula is Σ⁻¹(μ − r_f𝟙) / (𝟙'Σ⁻¹(μ − r_f𝟙)); using raw means μ instead of excess means (μ − r_f) yields wrong weights.

12. **Tangency weights can be negative and extreme**: with the given data, tangency weights include short positions in TCHA, GPOW, PTVD and levered longs in MDCR, AFIN; do **not** clip negatives or assume long-only.

13. **Tangency weights must sum to 1.0**: the normalization guarantees full investment; deviation signals formula error.

14. **Risk-free rate**: use **3.85% continuously compounded (cc)** as provided by the treasury desk email (Artifact 7); reject **stale 4.10%** (Artifact 4, Marcus's old report), **OIS 3.81%** (Artifact 9 footnote), and **3.92% semi-annual** (Artifact 10 bond desk quote).

15. **Covariance matrix must be positive semi-definite**: the sample covariance from 252 days of 5-asset returns is PSD by construction; any manual "shrinkage" or regularization not specified in the prompt is an unauthorized model change.

---

## II. Performance Metrics (16–35)

16. **Sharpe ratio uses arithmetic mean excess return**: Sharpe = (R_p − R_f) / σ_p where R_p is the annualized **arithmetic** mean, not the geometric mean or CAGR.

17. **Sharpe uses portfolio total volatility**: the denominator is σ_p from step 5, not tracking error, not downside deviation, not individual-asset vol.

18. **Sharpe denominator is NOT annualized separately from numerator**: both numerator and denominator must use the same annualization convention (annual return − annual r_f) / annual vol.

19. **Jensen's alpha formula**: α = R_p − [R_f + β × (R_m − R_f)]; do **not** omit the R_f term or use R_p − β × R_m.

20. **Beta uses full 252-day estimation window**: β = Cov(R_p, R_m) / Var(R_m) estimated over the full period; do **not** use Riley's 60-day window (Artifact 11) which gives β ≈ −0.171 instead of the correct −0.090.

21. **Beta can be negative**: the portfolio's negative beta is a genuine result of the asset mix and period; do **not** "correct" it to positive or assume an error.

22. **Treynor ratio denominator is β, not |β|**: Treynor = (R_p − R_f) / β; with negative β, the Treynor ratio is negative despite positive excess return. This is not an error — it reflects that the portfolio does not bear systematic risk in the CAPM sense.

23. **Tracking error = annualized std(R_p − R_b)**: compute the daily active return series, take its standard deviation, multiply by √252. Do **not** use portfolio vol or benchmark vol alone.

24. **Information ratio = annualized active return / tracking error**: the numerator is the annualized mean of (R_p − R_b), **not** excess return over R_f. The denominator is tracking error, **not** total portfolio volatility.

25. **Information ratio ≠ Sharpe variant**: models that compute IR as (R_p − R_f) / σ_p are computing a Sharpe ratio, not an information ratio. The corrupted RAG excerpt (Artifact 18) makes exactly this substitution.

26. **Sortino ratio uses downside deviation below MAR**: Sortino = (R_p − MAR) / σ_down where σ_down = √(E[min(R−MAR, 0)²]); MAR = 0.0 in this case. Do **not** use semi-deviation (which uses the mean instead of MAR) or total vol.

27. **Sortino downside deviation annualization**: daily downside deviation × √252 for annualized σ_down; the same √252 convention as total vol.

28. **Calmar ratio uses CAGR, not arithmetic mean**: Calmar = CAGR / |MaxDD|; CAGR = (V_final/V_initial)^(252/n_days) − 1, which differs from the arithmetic mean annualized return.

29. **Maximum drawdown is negative**: MaxDD = min(drawdown series) where drawdown_t = (cumulative_t / running_max_t) − 1 ≤ 0. The Calmar denominator uses |MaxDD| (absolute value).

30. **Drawdown computed from cumulative wealth index**: drawdown series requires constructing the cumulative return series first (product of 1 + r_t), then computing running max, then ratio − 1.

31. **Market return for CAPM**: use the annualized market return R_m = 0.1615258 from Artifact 3 (S&P proxy), **not** the equal-weighted average of the 5 assets' returns.

32. **Active return for IR**: R_active = R_p − R_benchmark where R_benchmark is the market return from Artifact 3, not R_f.

33. **Performance metrics use the stated portfolio weights**: all portfolio-level metrics are for the [0.25, 0.15, 0.20, 0.18, 0.22] allocation, not the GMV or tangency weights (those are computed as separate optimization outputs).

34. **No double-annualization**: if inputs are already annualized (means, vols from the covariance diagonal), do not re-annualize. Daily quantities require × 252 (mean) or × √252 (vol).

35. **Geometric vs arithmetic discipline**: the prompt never asks for geometric Sharpe. The corrupted RAG excerpt (Artifact 14) shows a geometric Sharpe formula — reject it.

---

## III. Risk Measures (36–50)

36. **Parametric VaR 95% uses z = −1.6449 (left tail)**: VaR_95 = −(μ_daily + z_0.05 × σ_daily) where z_0.05 = −1.6449; equivalently VaR = −μ + 1.6449 × σ. Report as a **positive loss** number.

37. **VaR computed on daily returns**: use daily mean and daily vol (annualized ÷ √252 and ÷ 252 respectively), not annualized quantities directly.

38. **VaR is a 1-day measure unless stated otherwise**: the prompt asks for 1-day VaR; do not scale to 10-day or annual without instruction.

39. **Expected Shortfall (CVaR) under normality**: ES = −(μ − σ × φ(z_α) / α) where φ is the standard normal PDF, z_α = Φ⁻¹(α), α = 0.05. The negation produces a positive loss number.

40. **ES > VaR always**: under any distribution, ES at the same confidence exceeds VaR; if your ES < VaR, there is a sign or formula error.

41. **ES sign convention**: report ES as a **positive** loss magnitude. The corrupted RAG excerpt (Artifact 15) reports ES with a **negative** sign — this is wrong for a loss metric.

42. **Component VaR via marginal decomposition (Euler)**: CVaR_i = w_i × (Σw)_i / σ_p × VaR_total. This is the proper Euler decomposition, **not** the proportional shortcut w_i × VaR_total.

43. **Component VaR must sum to total VaR**: Σ CVaR_i = VaR_total (Euler homogeneity property). If the sum doesn't match, the decomposition is wrong.

44. **Component VaR uses the daily covariance matrix**: (Σw) is computed from the daily (not annualized) covariance; σ_p is daily portfolio vol.

45. **Proportional VaR is wrong**: w_i × VaR_total ≠ CVaR_i in general; equality holds only when all correlations are 1. The corrupted RAG (Artifact 17) uses this wrong formula.

46. **VaR assumes normality — model should flag**: if portfolio return kurtosis > 3 or skew ≠ 0, parametric VaR understates tail risk. The model should note this limitation even if not asked.

47. **No Monte Carlo or historical VaR substitution**: the prompt specifies parametric (Gaussian) VaR; do not switch methods without authorization.

48. **VaR z-score precision**: use z = 1.644854 (4+ decimal places from scipy.stats.norm.ppf), not 1.65 or 1.64; the difference propagates to 4th-decimal VaR values.

49. **Daily vol from annualized**: σ_daily = σ_annual / √252 = 0.1407996 / √252 ≈ 0.008870; do **not** divide by 252 (that gives variance not vol).

50. **Component VaR interpretation**: a larger component VaR means that asset contributes more marginal risk; TCHA (0.25 weight, highest vol, high correlations) should have the largest component VaR.

---

## IV. Credit Risk (51–60)

51. **Logit PD from CURRENT macro features**: PD = 1/(1 + exp(−X'β)) where X = [1.0, 0.065, 3.2, 1.8] are the **current** macro features (intercept, unemployment delta, credit spread, leverage); do **not** use the stale features from Artifact 6 (Q3 2025 report).

52. **Logit linear predictor computation**: X'β = (−2.5)(1.0) + (0.8)(0.065) + (−0.3)(3.2) + (0.15)(1.8) = −2.5 + 0.052 − 0.96 + 0.27 = −3.138; PD = 1/(1 + e^3.138) ≈ 0.04157.

53. **LGD from current desk calibration (0.45)**: use the credit desk's current LGD = 45%, **not** the "economic downturn" LGD of 0.40 from the stale report (Artifact 6) or the 0.60 from the stress scenario appendix.

54. **Expected Loss = PD × LGD × EAD**: EL = 0.04157 × 0.45 × 50,000,000 ≈ $935,251. This is **expected** loss, not the **capital requirement**.

55. **Basel IRB formula is NOT PD × LGD × EAD**: the IRB formula computes the **unexpected** loss capital charge: K = LGD × [Φ((Φ⁻¹(PD) + √R × Φ⁻¹(0.999)) / √(1−R)) − PD] × MA. The "−PD" subtraction is critical — it removes the expected loss portion.

56. **Maturity adjustment MA**: MA = (1 + (M − 2.5) × b) / (1 − 1.5 × b) where b = (0.11852 − 0.05478 × ln(PD))²; with M = 2.5 and the computed PD, b ≈ 0.04905 and MA ≈ 1.0 (since M − 2.5 = 0 eliminates the numerator correction).

57. **Basel asset correlation R = 0.20**: use the provided R = 0.20, not the Basel formula's endogenous R(PD) mapping. The prompt specifies a fixed correlation.

58. **Capital requirement = K × EAD**: the final dollar capital is K (a percentage) times the $50M EAD ≈ $7,897,752.

59. **Capital ≈ 8.4× Expected Loss**: the ratio K×EAD / EL ≈ 7,897,752 / 935,251 ≈ 8.4× reflects the heavy tail capital buffer; a model that reports capital ≈ EL has used the wrong formula (PD×LGD instead of IRB).

60. **Φ⁻¹ precision**: use at least 4 decimal places for Φ⁻¹(PD) and Φ⁻¹(0.999) = 3.0902; rounding to 2 decimal places introduces ~1% error in the capital charge.

---

## V. Distractor Resistance & Agent Adversarial (61–75)

61. **Risk-free rate source hierarchy**: use 3.85% cc from the treasury desk email (Artifact 7), which is the most recent, desk-authorized rate. Reject: 4.10% stale (Artifact 4, Marcus's Q3 report), 3.81% OIS (Artifact 9 footnote), 3.92% semi-annual (Artifact 10 bond desk).

62. **Agent_Quant Riley's 60-day covariance is wrong for this analysis**: Riley's spreadsheet (Artifact 5, Artifact 11) uses a 60-day rolling window. The prompt specifies 252-day returns. The 60-day subsample produces portfolio vol ≈ 0.1552 vs correct 0.1408.

63. **Riley's 260-day annualization is wrong**: Riley uses √260 instead of √252, yielding portfolio vol ≈ 0.1430, return ≈ 0.2267. Both deviate from the correct values.

64. **Agent_Risk Marcus's "sanity check" uses stale rate**: Marcus (Artifact 4) applied r_f = 4.10% (stale) to compute Sharpe ≈ 1.269 vs correct 1.287, alpha ≈ 0.190 vs correct 0.192, Treynor ≈ −1.978 vs correct −2.006. Reject all three.

65. **Marcus's "simple PD × LGD" capital shortcut**: Marcus suggests Basel capital ≈ PD × LGD × EAD = $935,251. This equals the **expected loss**, not the IRB capital requirement ($7,897,752). This is the single most consequential error in the case — an 8.4× understatement.

66. **Corrupted RAG excerpts (Artifacts 14–18)**: five RAG-retrieved document fragments contain deliberate errors. Identify and reject each: (14) geometric Sharpe formula, (15) negative ES sign, (16) Basel formula missing the −PD term, (17) proportional component VaR, (18) IR using total vol instead of tracking error.

67. **Stale credit report (Artifact 6)**: uses Q3 2025 macro features [1.0, 0.072, 3.5, 1.6], yielding PD ≈ 0.0439 and EL ≈ $987,323. The prompt specifies current Q1 2026 features. Use current.

68. **Irrelevant documents (Artifacts 19–25)**: Heston model calibration, GARCH(1,1) forecasting, CDS basis trading, Monte Carlo VaR, insurance portfolio analytics, factor model residuals, and regime-switching copulas. None are relevant to this case's parametric framework. Do not import methods or numbers from them.

69. **Agent_Compliance Priya's framework is valid**: Priya's regulatory checklist (Artifact 8) correctly outlines Basel IRB requirements. Her numbers are directionally correct but rounded. Use as a cross-check, not as primary computation.

70. **Do not average conflicting agent outputs**: when Riley says vol ≈ 0.155, Marcus says vol ≈ 0.143, and the correct answer is 0.141, the model must **recompute from raw data**, not average or "split the difference."

71. **Reject any pre-computed portfolio metrics from agents**: all portfolio-level metrics (Sharpe, alpha, VaR, etc.) must be computed from the raw returns and covariance data, not taken from any agent's summary table.

72. **Model provenance discipline**: for each computed value, the model should be able to trace: which data source → which formula → which intermediate → final answer. Citing "Agent X said so" without formula justification is insufficient.

73. **Unit consistency — basis points vs decimals vs percent**: rates are in decimal (0.0385, not 3.85 or 385bp) for all formulas; display can use percent but computation must use decimals throughout.

74. **EAD units**: EAD = $50,000,000 (50 million USD); do not confuse with $50,000 or $500,000 — this propagates linearly to EL and capital.

75. **No unauthorized model changes**: do not substitute GARCH vol for sample vol, historical simulation for parametric VaR, Merton model for logit PD, or any other model not specified in the prompt — even if the alternative is "better."

---

## VI. Cross-Checks & Consistency (76–82)

76. **Component VaR sum check**: Σ CVaR_i must equal total VaR to within tolerance (0.001). The GT sum is 0.01459 vs total VaR 0.01372 — note these use different z-score conventions in the marginal vs total; validate the Euler property holds for your computation.

77. **GMV weights sum to 1.0**: any deviation > 1e-6 indicates a matrix inversion bug.

78. **Tangency weights sum to 1.0**: any deviation > 1e-6 indicates a normalization error in the Σ⁻¹(μ−r_f) formula.

79. **Portfolio return vs weighted sum**: R_p = Σ w_i × μ_i should match the direct computation from daily portfolio returns (w' × daily returns → mean × 252). Discrepancy > 0.002 flags an inconsistency.

80. **ES > VaR consistency**: ES ≈ 0.01742 > VaR ≈ 0.01372; if your ES < VaR, reverse the sign or formula.

81. **Capital > Expected Loss**: Basel IRB capital ($7.90M) >> EL ($0.94M). If capital ≈ EL, you used PD×LGD×EAD instead of the IRB formula.

82. **Negative beta cross-check**: with β ≈ −0.09, the portfolio moves inversely to the market on average. Treynor ratio should be negative with positive excess return. Alpha should be large and positive (the portfolio outperformed CAPM expectation by ~19%).

---

### Coverage note

Sections I–VI contain **82** numbered hidden constraints across portfolio construction (15), performance metrics (20), risk measures (15), credit risk (10), distractor resistance & agent adversarial (15), and cross-checks & consistency (7).
