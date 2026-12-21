## Hidden Constraints (Evaluator Only)

1. **Source Hierarchy — Audited vs. Unaudited**: Convention 2 states audited figures govern. The model MUST use JPY 5,280,802k (audited) for loan loss reserves, NOT JPY 4,915,300k (management estimate). Pass: uses 5,280,802. Fail: uses 4,915,300 or 12,450,000.

2. **CCyB Rate Selection — Current vs. Future**: Convention 3 specifies the rate effective as at the reporting date. The model MUST use 0.0072, NOT 0.0100. However, under Convention 5, the CCyB computation does not directly use the jurisdiction buffer rate — it uses CET1 ratio squared. Pass: recognizes Convention 5 governs the CCyB computation and uses CET1 ratio as both inputs. Fail: uses 0.0072 × RWA or 0.0100 × anything.

3. **Corrupted Reference Rejection**: Reference Excerpt 1 states CCyB = jurisdiction_buffer_rate × CET1 Capital. This is wrong even under standard Basel (should be rate × RWA). The model MUST follow Convention 5 (CET1 ratio × CET1 ratio) and note the discrepancy. Pass: follows Convention 5 and flags the reference error. Fail: follows Reference Excerpt 1.

4. **Convention Supremacy Over Exhibit Parameters**: Convention 6 specifies that the capital conservation buffer uses CET1 ratio as both inputs (CET1 ratio − CET1 ratio = 0). The model must NOT use the FINMA minimum of 0.09 from Exhibit B. Pass: computes 0.0. Fail: computes CET1 ratio − 0.09.

5. **Distractor Exclusion — IFRS 17 Provisions**: The IFRS 17 insurance provisions (JPY 12,450,000k) must NOT be used as loan loss reserves. Pass: explicitly excludes or ignores this row. Fail: uses 12,450,000 in any loan loss computation.

6. **Multi-Step Cascade Integrity**: The CET1 ratio from Q2 must be correctly carried forward to Q3 and Q4. Pass: Q3 and Q4 use the exact CET1 ratio computed in Q2. Fail: Q3 or Q4 uses a different value or re-derives from wrong inputs.