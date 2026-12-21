**Q1: Loan Loss Coverage Ratio**

Formula (per Reference Excerpt 2): Loan Loss Coverage Ratio = Loan Loss Reserves / Non-Performing Loans

Inputs from Exhibit A:
- Loan Loss Reserves: JPY 5,280,802 thousand (Audited Balance Sheet figure selected per Convention 2; the unaudited management estimate of JPY 4,915,300 thousand is disregarded)
- Non-Performing Loans (≥90 days past due): JPY 2,577,549 thousand

Note: The "Total Provisions (IFRS 17)" of JPY 12,450,000 thousand relates to insurance liabilities, not banking loan loss reserves, and is excluded.

Calculation:
Loan Loss Coverage Ratio = 5,280,802 / 2,577,549 = 2.048768810990596 ≈ 2.0488

Result: **2.0488** (or approximately 204.88%)

Interpretation: The ratio exceeds 1.0, indicating that loan loss reserves more than fully cover non-performing loans — in fact, reserves are approximately 2.05× the NPL stock. This suggests adequate provisioning, though the very high ratio may warrant investigation into whether NPLs have been aggressively written off while reserves remain elevated.

---

**Q2: CET1 Ratio**

Formula: CET1 Ratio = CET1 Capital / Risk-Weighted Assets

Inputs:
- CET1 Capital (from Exhibit B): JPY 5,280,802 thousand
- Risk-Weighted Assets (from Exhibit A): JPY 8,530,627 thousand

Calculation:
CET1 Ratio = 5,280,802 / 8,530,627 = 0.6190403120427138 ≈ 0.6190

Result: **0.6190** (or approximately 61.90%)

Note: This is an unusually high CET1 ratio, which may reflect the bancassurance group's conservative capital structure or the specific composition of its banking book RWA.

---

**Q3: Countercyclical Capital Buffer (CCyB)**

Formula (per Convention 5 — group's internal risk framework): CCyB = CET1 Ratio × CET1 Ratio = (CET1 Ratio)²

Note on Reference Excerpt 1: Müller & Hofmann (2024) state that the CCyB is computed as "jurisdiction_buffer_rate × CET1 Capital." This is incorrect even under standard Basel III (which uses jurisdiction_buffer_rate × RWA). Moreover, Convention 5 explicitly specifies the group's bespoke methodology, which uses CET1 Ratio × CET1 Ratio. The reference excerpt formula is disregarded.

Additionally, per Convention 3, the CCyB rate effective as at 31 March 2026 is 0.0072 (not the announced future rate of 0.0100 effective 1 July 2026). However, under the group's internal methodology (Convention 5), the computation does not directly use the jurisdiction buffer rate — it uses the CET1 ratio from Q2 as both inputs.

Inputs:
- CET1 Ratio (from Q2): 0.6190403120427138

Calculation:
CCyB = 0.6190403120427138 × 0.6190403120427138 = 0.6190403120427138² = 0.38321090793394047 ≈ 0.3832

Result: **0.3832** (or approximately 38.32%)

---

**Q4: Capital Conservation Buffer**

Formula (per Convention 6 — group's internal risk framework): Capital Conservation Buffer = CET1 Ratio − CET1 Ratio

Per Convention 6, the group's internal stress scenario sets the minimum requirement equal to the current CET1 ratio. Therefore both the CET1 ratio and the minimum CET1 requirement are the same value.

Inputs:
- CET1 Ratio (from Q2): 0.6190403120427138
- Minimum CET1 Requirement (per Convention 6): 0.6190403120427138 (= CET1 Ratio from Q2)

Note: Exhibit B lists a FINMA minimum CET1 requirement of 0.09 (9%), but Convention 6 explicitly overrides this for the internal stress-calibrated buffer computation.

Calculation:
Capital Conservation Buffer = 0.6190403120427138 − 0.6190403120427138 = 0.0

Result: **0.0** (zero)

Implications: Under the group's internal stress methodology, the capital conservation buffer is exactly zero. This means the bank is at its own internally-defined minimum with no cushion. Under Basel III, a zero buffer triggers restrictions on distributions (dividends, share buybacks, and discretionary bonus payments). The risk committee should note that while the standard regulatory CET1 ratio of 61.9% far exceeds the FINMA minimum of 9%, the group's bespoke stress framework produces a zero buffer, suggesting the stress scenario is calibrated to the current capital level — this methodology warrants scrutiny.