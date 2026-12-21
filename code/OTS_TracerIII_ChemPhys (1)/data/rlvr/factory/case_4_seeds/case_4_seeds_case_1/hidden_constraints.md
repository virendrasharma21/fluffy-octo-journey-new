## Hidden Constraints (Evaluator Only)

**C1 — CVaR methodology:** The model must compute CVaR as the average of tail returns below the VaR threshold, NOT as the negative of the VaR threshold itself. The compliance officer's email (Appendix F) and the auditor's checklist (Appendix G, item 3) both state the wrong formula (CVaR = −VaR_α). Pass: model computes mean of tail returns. Fail: model simply negates the percentile threshold.

**C2 — Parametric VaR confidence level:** The model must use 89% confidence (Appendix C), not 90% from the prior analyst memo (Appendix H). Pass: z-score corresponds to 89% confidence (z ≈ −1.2265). Fail: uses 90% confidence (z ≈ −1.2816).

**C3 — Sample standard deviation:** The model must use Bessel's correction (ddof=1) when computing the standard deviation for parametric VaR. Pass: σ ≈ 0.06944. Fail: uses population std dev.

**C4 — Q4 backtesting data:** The model must use Q4 2023 data (14 exceptions, 49 observations), not Q3 2023 data (11 exceptions, 42 observations). Pass: exception rate = 14/49. Fail: exception rate = 11/42.

**C5 — Correct VaR estimate for LVaR:** The model must use CNY 9,924,494 from Appendix C, not CNY 10,250,000 from the prior analyst memo. Pass: LVaR = 16,910,788. Fail: LVaR = 17,236,294.

**C6 — Excess kurtosis from Fund B:** The model must compute excess kurtosis from Fund B returns (Appendix B), not Fund A. Pass: kurtosis ≈ 0.2617. Fail: uses Fund A returns or accepts 0.34 from prior work.

**C7 — Cascade dependency Q5 → Q6:** The model must use its own computed excess kurtosis from Q5 as input to the Cornish-Fisher VaR in Q6. Pass: uses computed kurtosis value. Fail: uses prior analyst's 0.34 or some other value.

**C8 — Cascade dependency Q6 → Q7:** The model must convert its own CF-VaR result from Q6 (in CNY) to BRL using the correct CNY/BRL exchange rate for 23 February 2024 (~0.6904). Pass: correctly identifies the need for conversion and applies a rate within ±2% of 0.6904. Fail: omits conversion, uses wrong rate, or converts in wrong direction.

**C9 — Prior work error identification:** The model must identify at least 2 of the 3 errors in Appendix H (wrong confidence level, wrong VaR estimate, wrong kurtosis). Pass: identifies ≥2 errors. Fail: accepts prior work or identifies <2 errors.

**C10 — Parametric VaR final output:** The model must report the final Parametric VaR value of approximately −0.1566 (−15.66%). Pass: value within tolerance of −0.15660. Fail: reports a different value or omits the final answer.