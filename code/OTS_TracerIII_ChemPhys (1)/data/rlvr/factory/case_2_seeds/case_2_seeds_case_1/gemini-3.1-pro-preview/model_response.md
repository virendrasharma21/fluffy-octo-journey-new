Here is the comprehensive performance review and quantitative assessment based on the provided appendices. 

**Important Note on Methodology:** As requested, all time-series calculations (unless otherwise specified by aggregate figures) are performed using the **rolling 12-month period ending 31 December 2023** (Months 27–38 from Appendix A). 

---

### **Q1. Treynor Ratio for Fund Alpha**
The Treynor ratio is calculated as: *(Annualized Portfolio Return − Annualized Risk-Free Rate) / Portfolio Beta*

1. **Annualized Return:** We use the provided 12-month composite return for Fund Alpha: **48.29%** (4829 bps).
2. **Risk-Free Rate:** The confirmed 6-month SGS zero rate is **14.48%** (1448 bps).
3. **Portfolio Beta:** We calculate Beta using the 12-month monthly return series (Months 27–38) for Fund Alpha and the Benchmark.
   * Mean(Alpha) = 25.28%
   * Mean(Benchmark) = 26.88%
   * Covariance(Alpha, Benchmark) = 0.003192
   * Variance(Benchmark) = 0.007071
   * Beta = Covariance / Variance = 0.003192 / 0.007071 = **0.4514**

**Treynor Ratio** = (0.4829 − 0.1448) / 0.4514 = **0.7490**

---

### **Q2. Upside Potential Ratio for the Benchmark**
The board-approved Minimum Acceptable Return (MAR) is 398 bps (3.98%) per month. 
Looking at the Benchmark's 12-month return series (Months 27–38), the lowest recorded monthly return is 1118.27 bps (11.18%). 

Because **all benchmark returns exceed the MAR**, there are no periods falling below the threshold. As per the internal reference library (Appendix H), the downside deviation is zero. Therefore, the Upside Potential Ratio requires division by zero and is **undefined**.

---

### **Q3. Weighted Portfolio Expected Return**
The portfolio weights provided in Appendix B sum to 19.831634, indicating they are relative weights that must be normalized. 
* Sum of (Weight × Expected Return) for all 38 positions = 48.6695%
* Sum of Weights = 19.831634

**Weighted Expected Return** = 48.6695% / 19.831634 = **2.454%**

---

### **Q4. Upside Capture Ratio (Fund Beta vs. Fund Alpha)**
*Instruction: Use Fund Beta as the portfolio and Fund Alpha as the benchmark.*
The Upside Capture Ratio measures the portfolio's performance during the benchmark's positive periods. 
1. **Identify Up-Markets:** All 12 months of Fund Alpha's returns are positive (minimum is 556.15 bps). Thus, all 12 months are included.
2. **Calculate Ratio:** We divide the average return of Fund Beta by the average return of Fund Alpha over these 12 months.
   * Average Return (Fund Beta) = 26.60%
   * Average Return (Fund Alpha) = 25.28%

**Upside Capture Ratio** = 26.60% / 25.28% = **1.0522 (or 105.22%)**

---

### **Q5. Annualized Sharpe Ratio for Fund Beta**
Following the strict technical note, we must use the arithmetic mean (default for `empyrical`), the per-period risk-free rate, and annualize using √252.
1. **Per-Period Return:** Mean of Fund Beta (12m) = **26.60%**
2. **Per-Period Risk-Free Rate:** The 12-month SGS zero rate from the yield curve (Appendix D) is estimated at **18.50%** p.a. The monthly rate is 18.50% / 12 = **1.54%**.
3. **Per-Period Standard Deviation:** Sample standard deviation of Fund Beta (12m) = **8.26%**.
4. **Per-Period Sharpe:** (26.60% − 1.54%) / 8.26% = **3.0339**

**Annualized Sharpe Ratio** = 3.0339 × √252 = **48.16**

---

### **Q6. Appraisal Ratio for Fund Alpha**
The Appraisal Ratio is calculated as: *Annualized Alpha / Annualized Residual Risk*
Using the validated production outputs from Appendix C:
* Jensen's Alpha = 4829 bps
* Residual Risk = 5701 bps

**Appraisal Ratio** = 4829 / 5701 = **0.8470**

---

### **Q7. M-Squared (M²) for Fund Beta**
As instructed, M² must be computed using the *per-period* (non-annualized) Sharpe ratio.
Formula: *M² = Per-Period Risk-Free Rate + (Per-Period Sharpe × Per-Period Benchmark Std. Dev.)*
* Per-Period Risk-Free Rate = 1.54%
* Per-Period Sharpe (Fund Beta) = 3.0339
* Per-Period Benchmark Std. Dev. (12m) = 8.41%

**M²** = 1.54% + (3.0339 × 8.41%) = **27.06%** (or 2706 bps)

---

### **Q8. Expected Information Ratio (Fundamental Law)**
Formula: *IR = Information Coefficient (IC) × √Breadth × Transfer Coefficient (TC)*
Using the validated production parameters from Appendix E:
* IC = 0.75
* Breadth = 6,757
* TC = 1.0

**Expected IR** = 0.75 × √6757 × 1.0 = **61.65**

---

### **Q9. Realized Information Ratio for Fund Beta**
Formula: *IR = Active Return / Tracking Error*
Using the synchronous 12-month return series:
1. **Active Return (Mean):** Mean(Beta) − Mean(Benchmark) = 26.60% − 26.88% = **−0.28%**
2. **Tracking Error:** Sample standard deviation of the difference series (Beta − Benchmark) = **14.04%**
3. **Per-Period IR:** −0.28% / 14.04% = **−0.0199**

**Annualized IR** (using standard √12 for monthly data) = −0.0199 × √12 = **−0.069**

---

### **Q10. Active Return in CAD**
Active Return is the difference between the portfolio composite return and the benchmark composite return.
* Fund Alpha Composite = 4829 bps
* Benchmark Composite = 3596 bps
* **Base Active Return (SGD)** = 4829 − 3596 = **1233 bps**

**Reporting in CAD:** To accurately report this active return in Canadian dollars, the base active return must be adjusted by the SGD/CAD exchange rate return over the 12-month period: *Active Return (CAD) = 1233 bps × (1 + R_FX)*. Because the specific FX rate is not provided in the appendices, the exact CAD figure cannot be computed. Assuming no currency hedging, the unadjusted active return remains **1233 bps**.

---

### **Q11. Discrepancy Analysis vs. J. Tan's Preliminary Analytics**

J. Tan's preliminary calculations contain several methodological and data-sourcing errors:

1. **Treynor Ratio (Alpha):** J. Tan reported 2.1547 (vs. corrected 0.7490). **Source of error:** He used an outdated risk-free rate (1620 bps instead of the confirmed 1448 bps) and likely calculated Beta over the wrong time horizon (38 months instead of the requested rolling 12 months).
2. **Appraisal Ratio (Alpha):** J. Tan reported 0.9120 (vs. corrected 0.8470). **Source of error:** He used preliminary regression outputs (Alpha = 5200 bps) rather than the finalized production outputs (Alpha = 4829 bps) from Appendix C.
3. **Sharpe Ratio (Beta):** J. Tan reported 10.42 (vs. corrected 48.16). **Source of error:** He violated the firm's `empyrical` platform convention by using the geometric mean instead of the arithmetic mean, used the wrong annualization factor (likely √12 instead of the platform's hardcoded √252), and used the wrong risk-free rate (1620 bps instead of the 1Y SGS rate of ~18.5%).
4. **M-Squared (Beta):** J. Tan reported 0.2280 (vs. corrected 27.06%). **Source of error:** This metric inherited the cascading errors from his flawed Sharpe ratio calculation (wrong mean, wrong R_f).
5. **Realized Information Ratio (Beta):** J. Tan reported −0.0512 (vs. corrected −0.069). **Source of error:** He explicitly noted using a benchmark series with a one-month lag offset, which misaligns the active return and tracking error calculations. The corrected version uses synchronous data.
6. **Fundamental Law IR:** J. Tan reported 14.58 (vs. corrected 61.65). **Source of error:** He used outdated, preliminary estimates from a June 2023 memo (IC = 0.18, Breadth = 6561) instead of the officially validated December 2023 model parameters (IC = 0.75, Breadth = 6757).