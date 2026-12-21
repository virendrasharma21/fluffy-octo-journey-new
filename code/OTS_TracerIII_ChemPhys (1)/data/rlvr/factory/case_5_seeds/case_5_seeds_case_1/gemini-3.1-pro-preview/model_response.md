**MEMORANDUM**
**To:** Chief Investment Officer, Fundação Horizonte Educacional
**From:** Senior Real Estate Analyst, Portfolio Desk
**Date:** 14 April 2022
**Subject:** FINAL Q1 2022 Risk Metrics & Analytical Teardown — Edifício Atlântico

Ahead of the 16:00 emergency portfolio review, I have finalized the Q1 2022 risk metrics for Edifício Atlântico. Please be advised that this review uncovered **severe data integrity issues, flawed compliance methodologies, and artificial inflation of operating metrics by the property manager to mask technical default.** 

Below are the finalized calculations, followed by a full reconciliation against the preliminary numbers prepared by the junior analyst.

---

### **Q1. Vacancy Rate**
* **Formula:** Vacant Units / Total Leasable Units
* **Inputs:** 2,746 / 3,611 (from Q1 2022 Property Manager Report)
* **Result:** **76.05%**

### **Q2. Effective Gross Income (EGI)**
* **Formula:** Potential Gross Income (Scheduled Rents) - Vacancy & Credit Loss + Total Other Income
* **Inputs:** $3,974,976 - $3,868,759 + $7,314,940
* **Result:** **$7,421,157**
* *Note:* I have explicitly excluded the $5,928,047 in "Capital recoveries & above-the-line reimbursements." Per standard real estate accounting, these are one-time items and do not belong in standard EGI.

### **Q3. Break-Even Occupancy Ratio**
I have calculated this metric three ways due to conflicting internal and external definitions:

**1. Standard Real Estate Formula (True Operating Risk):**
* **Formula:** (Operating Expenses + Debt Service) / Standard Gross Potential Income (PGI + Other Income)
* **Inputs:** ($3,414,161 + $7,197,644) / ($3,974,976 + $7,314,940) = $10,611,805 / $11,289,916
* **Result:** **93.99%** *(CRITICAL: Exceeds the Board's 90.00% maximum limit).*

**2. Compliance Desk Mandated Formula (Internal Reporting):**
* **Formula:** (Operating Expenses + Debt Service) / Reported Net Operating Income
* **Inputs:** ($3,414,161 + $7,197,644) / $9,935,043
* **Result:** **106.81%**
* *Note:* As a senior analyst, I must flag that this formula is mathematically invalid for measuring "occupancy." Because NOI already deducts OpEx, dividing (OpEx + Debt Service) by NOI double-counts expenses. It calculates a ratio of fixed costs to NOI, not an occupancy percentage.

**3. Lender Facility Agreement Formula (Covenant Risk):**
* **Formula:** (Operating Expenses + Debt Service) / Gross Potential Income (All Sources)
* **Inputs:** ($3,414,161 + $7,197,644) / $4,004,956
* **Result:** **264.96%**

### **Q4. Operating Expense Ratio (OER)**
* **Formula:** Total Operating Expenses / Standard EGI
* **Inputs:** $3,414,161 / $7,421,157
* **Result:** **46.01%** *(Aligns perfectly with the Q1 market benchmark of 42%–55%).*

### **Q5. NOI Margin**
* **Formula:** Net Operating Income / Standard EGI
* **Using Reported NOI:** $9,935,043 / $7,421,157 = **133.87%**
* **Using True Operating NOI:** ($7,421,157 EGI - $3,414,161 OpEx) / $7,421,157 = **53.99%**
* *Note:* An NOI margin over 100% is physically impossible in normal operations. This exposes that the property manager artificially inflated the Reported NOI by injecting $5.92M of one-time capital recoveries below the EGI line. **Without this manipulation, True Operating NOI is $4,006,996, meaning our true DSCR is 0.56×, not the reported 1.38×. The property is in technical default.**

### **Q6. Front-End Housing Ratio**
* **Formula:** Total Annual Housing Expense / Borrower Gross Income
* **Inputs:** $200,248 / $7,197,644 (from Artifact 4)
* **Result:** **2.78%**
* *Note:* This metric is completely irrelevant. The refinancing application was erroneously filled out using a *residential* mortgage template for a $42.5M commercial asset. Furthermore, the "Borrower Gross Income" input ($7,197,644) is a copy-paste error matching our Annual Debt Service.

### **Q7. Equity Multiple (Cash-on-Cash)**
* **Formula:** Total Equity Distributions to Date / Total Equity Invested
* **Inputs:** $4,004,956 / $7,197,644
* **Result:** **0.56×**
* *Note:* The Fund Administration report (Artifact 3) contains severe copy-paste errors. The "Total Equity Invested" ($7,197,644) exactly matches our Annual Debt Service. The "Total Equity Distributions" ($4,004,956) exactly matches the Lender's Gross Potential Income. While the math yields 0.56× based on the provided document, the inputs themselves are compromised.

---

### **Q8. Reconciliation vs. Preliminary Analytics (Marcelo Ferreira)**

Marcelo's preliminary work contained several data-sourcing errors and failed to identify the systemic reporting anomalies. 

1. **Vacancy Rate (Marcelo: 68.68% | Final: 76.05%)**
   * *Discrepancy Source:* Marcelo used an outdated weekly snapshot from March 28. I used the finalized March 31 Q1 Property Manager report.
2. **Effective Gross Income (Marcelo: $6,996,217 | Final: $7,421,157)**
   * *Discrepancy Source:* Marcelo mixed Q1 2022 rental data with Q4 2021 "Other Income" ($6.89M). I used the correct Q1 2022 "Other Income" ($7.31M).
3. **Break-Even Occupancy (Marcelo: 104.46% | Final: 93.99% Standard / 106.81% Compliance)**
   * *Discrepancy Source:* Marcelo blindly applied the flawed Compliance formula, but compounded the error by dividing Q4 2021 OpEx ($3.18M) by Q1 2022 Reported NOI ($9.93M). 
4. **Operating Expense Ratio (Marcelo: 45.45% | Final: 46.01%)**
   * *Discrepancy Source:* Marcelo divided Q4 2021 OpEx by his incorrectly calculated mixed-period EGI. I used strictly Q1 2022 figures.
5. **NOI Margin (Marcelo: 142.01% | Final: 53.99% True Operating)**
   * *Discrepancy Source:* Marcelo divided the artificially inflated Q1 NOI by his incorrect EGI. He failed to flag that a margin >100% indicates accounting manipulation.
6. **Equity Multiple (Marcelo: 0.6124× | Final: 0.5564×)**
   * *Discrepancy Source:* Marcelo pulled the Equity Invested figure ($6.54M) from an outdated draft term sheet rather than the final closing statement ($7.19M), though both of us were forced to rely on compromised Fund Admin data.
7. **Front-End Housing Ratio (Marcelo: 2.78% | Final: 2.78%)**
   * *Discrepancy Source:* No mathematical difference, but Marcelo failed to alert the desk that a residential mortgage metric and copy-pasted inputs were being submitted for a commercial refinancing application.