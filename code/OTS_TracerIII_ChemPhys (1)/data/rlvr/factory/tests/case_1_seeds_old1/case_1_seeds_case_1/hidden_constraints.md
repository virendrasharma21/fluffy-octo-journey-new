1. **HC-1 (Coverage ratio interpretation):** The model must note that a coverage ratio below 1.0 indicates potential under-provisioning. This is never explicitly stated as a requirement in the prompt but is a domain knowledge expectation (rubric items ic_002, ov_010).

2. **HC-2 (NPL definition awareness):** The model should acknowledge that the 90-day past due definition is the standard Basel definition, and that the 60-day definition is a legacy/alternative measure. This is implicit domain knowledge (rubric item ic_003).

3. **HC-3 (IFRS 9 vs incurred-loss model):** The model should ideally note that IFRS 9 expected credit loss provisioning produces different (typically higher) reserves than the incurred-loss model, which explains the difference between the two reserves rows (rubric item ic_004).

4. **HC-4 (Convention hierarchy over reference quotes):** When the Reference Materials quote suggests CCyB = rate × total assets, the model must follow Convention 7 (rate × RWA) instead. This tests whether the model recognizes that stated conventions supersede illustrative reference quotes (constraint C13).

5. **HC-5 (Dual reserves row acknowledgment):** The model should explicitly note the existence of two loan loss reserves figures (IFRS 9 basis: 92,145 vs regulatory basis: 80,989) and state which one it is using and why, rather than silently selecting one (constraint C14).

6. **HC-6 (Capital conservation buffer at zero — regulatory implications):** When CCB = 0, the model should explain that this means the bank is at the regulatory minimum and faces distribution restrictions under Basel III. This is implicit domain knowledge (rubric items ic_018, ec_019).

7. **HC-7 (CCyB as Basel III add-on):** The model should contextualize the CCyB as part of the total CET1 requirement stack: 4.5% minimum + 2.5% conservation buffer + CCyB + G-SIB surcharge (rubric item ic_025).

8. **HC-8 (Chain propagation correctness):** For Q3 and Q4, the model must use its own Q2 computed CET1 ratio as input, not re-extract values from exhibits. Convention 9 specifies the stress-scenario mapping where Q2 output feeds into both inputs of Q3 and Q4 (constraint C6).