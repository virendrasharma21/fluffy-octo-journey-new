Here is the complete walkthrough for your Q1 2023 capital adequacy package. 

I have reviewed the attachments and Kenji’s preliminary memo. Kenji is a great analyst, but it looks like he used a few outdated rates from his Q3 2022 model and missed a couple of structural nuances in the regulatory formulas. I have flagged his errors and provided the corrected calculations below.

*(Note: I noticed that the "Projected Stress Losses" exactly match the "Leverage Exposure Measure" [5,310,768], and the "SCB Floor" exactly matches the "Eligible Liabilities" [1,188,468]. I am assuming these are coincidences in the source data rather than typos, and I have calculated the metrics exactly as the line items dictate.)*

---

### **Q1. Countercyclical Capital Buffer (CCyB)**

**Kenji’s Error:** Kenji used an outdated CCyB rate of 1.50%. According to Attachment A, the supervisory authority confirmed a new rate of **1.37% (0.0137)** effective 01-Jan-2023.

**Correct Calculation:**
The CCyB amount is calculated by multiplying the current Risk-Weighted Assets (RWA) by the effective CCyB rate.
*   **RWA:** 965,822
*   **CCyB Rate:** 1.37% (0.0137)
*   **Formula:** 965,822 × 0.0137

**Corrected CCyB Amount:** **13,231.76** (CAD thousands)

---

### **Q2. Stress Capital Buffer (SCB) Ratio**

**Kenji’s Error:** Kenji mentioned that the SCB is "just stress losses divided by RWA." This is incorrect. The SCB must account for **Pre-Provision Net Revenue (PPNR)**, which offsets losses, and **Planned Dividends**, which further deplete capital. Finally, the calculated amount must be compared against the regulatory SCB Floor.

**Correct Calculation:**
First, we calculate the net stress capital depletion amount:
*   **Projected Stress Losses:** 5,310,768
*   **Less PPNR:** (1,245,600)
*   **Plus Planned Dividends:** 312,400
*   **Net Stress Capital Depletion:** 5,310,768 - 1,245,600 + 312,400 = **4,377,568** (CAD thousands)

Next, we check this against the SCB Floor for Sakura Pacific REIT (Attachment B):
*   **Calculated Depletion:** 4,377,568
*   **SCB Floor:** 1,188,468
*   Since 4,377,568 > 1,188,468, we use the calculated depletion amount.

Finally, we convert this to a ratio using the starting RWA:
*   **Formula:** Net Stress Capital Depletion / Starting RWA
*   **Calculation:** 4,377,568 / 965,822 = 4.53247...

**Corrected SCB Ratio:** **453.25%** 
*(Note: If your specific supervisory framework requires the SCB to be calculated via the "Max Decline in CET1 Ratio" method using trough Stressed RWA [1,869,239], the ratio would be 256.95%. However, based on Kenji's note, the standard simplified net depletion over current RWA is expected here).*

---

### **Q3. MREL/TLAC Ratio**

**Kenji’s Error:** Kenji’s math for the RWA-based ratio is correct (123.05%). However, under standard MREL/TLAC frameworks, the ratio must be evaluated against **both** RWA and the Leverage Exposure Measure. Kenji forgot to calculate the leverage-based ratio.

**Correct Calculation:**
**1. RWA-Based MREL/TLAC Ratio:**
*   **Eligible Liabilities & Own Funds:** 1,188,468
*   **RWA:** 965,822
*   **Calculation:** 1,188,468 / 965,822 = 1.2305
*   **RWA Ratio:** **123.05%**

**2. Leverage-Based MREL/TLAC Ratio:**
*   **Eligible Liabilities & Own Funds:** 1,188,468
*   **Leverage Exposure Measure:** 5,310,768
*   **Calculation:** 1,188,468 / 5,310,768 = 0.22378...
*   **Leverage Ratio:** **22.38%**

You should report both ratios in your Q1 package to ensure full compliance.

---

### **Q4. G-SIB Surcharge-Adjusted Capital**

**Kenji’s Error:** Similar to the CCyB, Kenji used an outdated G-SIB surcharge rate of 1.50%. Attachment A confirms the effective G-SIB Surcharge rate for 2023 is **1.24% (0.0124)**.

**Correct Calculation:**
To find the surcharge-adjusted capital, we apply the correct G-SIB surcharge rate to the Base Capital.
*   **Base Capital:** 5,310,768
*   **G-SIB Surcharge Rate:** 1.24% (0.0124)
*   **Formula:** Base Capital × (1 + G-SIB Surcharge Rate)
*   **Calculation:** 5,310,768 × 1.0124

**Corrected G-SIB Surcharge-Adjusted Capital:** **5,376,621.52** (CAD thousands)