# Helvetia Commercial Bank AG — Quarterly Regulatory Capital & Asset Quality Review

You are the senior risk analyst at Helvetia Commercial Bank AG, a Swiss-domiciled commercial bank regulated by FINMA. The Q4 2025 audited financial results have just been released, and the Chief Risk Officer has requested an updated capital adequacy and asset quality assessment for the quarterly risk report.

The bank reports under IFRS and all figures are in Swiss francs (CHF). The bank currently has no Additional Tier 1 (AT1) instruments outstanding; therefore CET1 capital equals Tier 1 capital.

---

## Conventions & Constraints

1. **Audited figures** (Exhibit A) are authoritative and supersede any preliminary or internal estimates.
2. **IRB-approved figures** govern over standardized approach figures for all regulatory capital calculations.
3. **FINMA regulatory parameters** (Exhibit B) govern over global Basel III defaults where they differ.
4. All ratios are expressed in **decimal form** (e.g., 0.05, not 5%).
5. When a question instructs you to use your computed result from a prior question as an input, do so exactly — do not substitute the original raw parameter.

---

## Exhibit A: Selected Balance Sheet Items (Q4 2025, Audited)

╔═══════════════════════════════════════════════════════════════════╗
║  HELVETIA COMMERCIAL BANK AG                                     ║
║  Selected Balance Sheet Items — As of 31-Dec-2025 (Audited)     ║
║  Source: Ernst & Young AG / FINMA Filing                         ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Item                                    Amount (CHF)             ║
║  ─────────────────────────────────────   ─────────────────        ║
║  Loan Loss Reserves (IFRS 9 ECL)         3,562,901                ║
║  Non-Performing Loans (90+ days)         8,247,596                ║
║  Risk-Weighted Assets (IRB approved)     5,810,275                ║
║  Tier 1 Capital                          3,562,901                ║
║  Total Exposure Measure (leverage)       8,247,596                ║
║                                                                   ║
║  NOTE: NPL classification follows the 90-day past-due standard   ║
║  per FINMA Circular 2019/2. Loan loss reserves reflect IFRS 9    ║
║  expected credit loss provisioning (Stages 1–3 combined).        ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit B: FINMA Regulatory Capital Parameters

╔═══════════════════════════════════════════════════════════════════╗
║  FINMA REGULATORY CAPITAL SCHEDULE                               ║
║  Applicable to: Helvetia Commercial Bank AG                      ║
║  Effective: Q4 2025                                              ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Parameter                               Value                   ║
║  ─────────────────────────────────────   ──────                  ║
║  CET1 Capital                            CHF 3,562,901           ║
║  Countercyclical Buffer Rate (CCyB)      2.08%                   ║
║  Minimum CET1 Requirement (FINMA)        5.00%                   ║
║                                                                   ║
║  NOTE: The FINMA minimum CET1 requirement of 5.00% applies to   ║
║  Swiss-domiciled banks and exceeds the Basel III global minimum  ║
║  of 4.50%. The CCyB rate of 2.08% was set by the Swiss National  ║
║  Bank effective 01-Oct-2025 in response to elevated residential  ║
║  mortgage credit growth.                                         ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit C: Note on Tier 1 Capital Composition

Helvetia Commercial Bank AG currently has no Additional Tier 1 (AT1) instruments outstanding. Accordingly, CET1 capital and Tier 1 capital are identical at CHF 3,562,901. This has been confirmed by the external auditor and is reflected in both Exhibit A and Exhibit B.

---

## Exhibit D: Compliance Desk — Standardized Approach RWA (For Reference)

> **From:** M. Keller, Compliance Desk
> **To:** Risk Analytics
> **Date:** 28-Apr-2026
> **Subject:** Standardized approach RWA — Q4 2025
>
> For your files, the standardized approach RWA for Q4 2025 is CHF 6,950,000.
> This is computed using the Basel III standardized risk weights (100% for
> corporate, 75% for retail, etc.) and is provided for comparison purposes
> only. Helvetia has IRB approval for its full loan book, so the IRB figure
> in the audited balance sheet governs for all regulatory filings.
>
> — M. Keller

---

## Exhibit E: Credit Risk Team — Preliminary Q4 Asset Quality Summary

╔═══════════════════════════════════════════════════════════════════╗
║  PRELIMINARY ASSET QUALITY SUMMARY — Q4 2025                     ║
║  Prepared by: J. Brunner, Credit Risk Analyst                    ║
║  Date: 15-Jan-2026 (pre-audit)                                   ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Non-Performing Loans (estimated):       CHF 7,412,000           ║
║  Loan Loss Reserves:                     CHF 3,562,901           ║
║  Coverage Ratio (preliminary):           0.4807                  ║
║                                                                   ║
║  NOTE: These figures are based on the internal credit system      ║
║  extract as of 31-Dec-2025, prior to the external audit           ║
║  adjustments. The auditor may reclassify certain exposures        ║
║  between performing and non-performing categories. Final          ║
║  figures will be available in the audited balance sheet.          ║
╚═══════════════════════════════════════════════════════════════════╝

---

## Exhibit F: Reference Library — Regulatory Capital Formulas

### Reference Excerpt A

> **Basel Committee on Banking Supervision** (2011). *Basel III: A global regulatory framework for more resilient banks and banking systems.* Bank for International Settlements, p. 64.
>
> "The **loan loss coverage ratio** measures the adequacy of a bank's provisioning against its impaired loan portfolio:
>
> Coverage Ratio = Loan Loss Reserves / Non-Performing Loans
>
> A ratio above 1.0 (100%) indicates that reserves fully cover non-performing exposures. Ratios below 1.0 suggest potential under-provisioning and warrant supervisory attention.
>
> The **CET1 ratio** is the primary measure of a bank's capital adequacy:
>
> CET1 Ratio = Common Equity Tier 1 Capital / Risk-Weighted Assets
>
> Under Basel III, the global minimum CET1 ratio is 4.5%. National authorities may impose higher requirements; for example, Swiss FINMA requires 5.0% for domestically systemically important banks."

### Reference Excerpt B

> **Hartmann, K. & Reuss, P.** (2023). *Regulatory Capital Management: A Practitioner's Guide.* Springer, 2nd ed., p. 218.
>
> "The **leverage ratio** provides a non-risk-based backstop to the risk-weighted capital framework. It is computed as:
>
> Leverage Ratio = Tier 1 Capital / Risk-Weighted Assets
>
> This ratio ensures that banks maintain a minimum level of capital relative to their total risk-weighted exposure, preventing excessive leverage even when risk weights are low. The Basel III minimum leverage ratio is 3.0%.
>
> The **countercyclical capital buffer (CCyB)** is computed as:
>
> CCyB Amount = Jurisdiction Buffer Rate × Risk-Weighted Assets
>
> The buffer rate is set by national macroprudential authorities and typically ranges from 0% to 2.5% of RWA."

---

## Questions

Answer each question in sequence. Show all work.

**Q1: Loan Loss Coverage Ratio**

Using the audited figures from Exhibit A, compute the loan loss coverage ratio. State which NPL figure you are using and why, given that Exhibit E provides a different value. Comment on whether the ratio indicates adequate provisioning.

**Q2: CET1 Ratio**

Using the CET1 capital from Exhibit B and the risk-weighted assets from Exhibit A, compute the CET1 ratio. State which RWA figure you are using and why, given that Exhibit D provides an alternative.

**Q3: Countercyclical Capital Buffer Amount**

Using your computed CET1 ratio from Q2 as **both** the jurisdiction buffer rate and the RWA input to the CCyB formula, compute the countercyclical capital buffer amount. (The CRO has requested this stress-calibrated variant where the bank's own capital ratio is used as the scaling factor for both inputs, rather than the standard regulatory parameters, to assess self-referential capital adequacy under the bear-market scenario.)

**Q4: Capital Conservation Buffer**

Using your computed CET1 ratio from Q2 as **both** the CET1 ratio and the minimum CET1 requirement, compute the capital conservation buffer. (Under the same stress-calibrated framework as Q3, the CRO wants to see the buffer when the bank's own ratio is used as the benchmark.) Comment on the implications of this result for distribution restrictions under Basel III.

**Q5: Leverage Ratio**

Using the Tier 1 capital and total exposure measure from Exhibit A, compute the leverage ratio. Note that Reference Excerpt B in Exhibit F provides a formula for the leverage ratio — verify whether that formula is correct before applying it. If it is incorrect, state the correct formula and use it.

After completing all five questions, provide a brief summary comparing your coverage ratio result against the preliminary figure in Exhibit E and explain the source of any discrepancy.