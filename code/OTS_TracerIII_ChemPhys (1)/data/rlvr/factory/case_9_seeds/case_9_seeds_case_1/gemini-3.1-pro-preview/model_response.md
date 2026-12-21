Here are the independent computations for the six metrics based on the confirmed analytics, followed by a reconciliation against Marcus’s preliminary numbers.

### **Q1. Break-Even Inflation Rate**
The standard market convention for Break-Even Inflation (BEI) is the simple difference between the nominal yield and the real yield of a comparable inflation-linked bond.
* **Nominal Yield:** 17.33%
* **Real Yield:** 13.44%
* **BEI** = 17.33% − 13.44% = **3.89%**
*(Note: Using the exact Fisher equation, BEI = (1.1733 / 1.1344) - 1 = 3.43%, but Marcus's memo indicates the desk uses the simple difference convention).*

### **Q2. Spread Duration**
The formula for effective spread duration is: 
**SD = (P_down − P_up) / (2 × P₀ × Δs)**
* **P_down:** 268.63
* **P_up:** 41.00
* **P₀:** 174.55
* **Δs:** 76 bps = 0.0076

**SD** = (268.63 − 41.00) / (2 × 174.55 × 0.0076) 
**SD** = 227.63 / 2.65316 = **85.80**

### **Q3. Duration Times Spread (DTS)**
DTS is calculated by multiplying the Spread Duration by the Z-spread.
* **Spread Duration:** 85.7958
* **Z-Spread:** 3307 bps (or 0.3307 in decimal)

**DTS** = 85.7958 × 0.3307 = **28.37** 
*(Note: If quoted in basis points, this is 283,740 bps. I am using the decimal format to match Marcus's output).*

### **Q4. Present Value of the CDS Premium Leg**
The PV of the premium leg is the contractual spread multiplied by the Risky PV01 (RPV01). The RPV01 is the sum of the products of the Accrual Fraction, Survival Probability, and Discount Factor for all 51 periods.
* **Contractual Spread (S):** 1687 bps = 0.1687
* **Sum of (Accrual × Survival × Discount) for periods 1 to 51:** 6.863051

**PV (Premium Leg)** = 0.1687 × 6.863051 = **1.1578** (or **115.78%** per unit of notional)

### **Q5. CDS Par Spread**
Using the continuous reduced-form model, the par spread ($s$) is independent of the risk-free rate and maturity, and is approximated by the hazard rate multiplied by the loss given default:
**s = λ × (1 − R)**
* **Hazard Rate (λ):** 0.3304
* **Recovery Rate (R):** 38.93% = 0.3893

**s** = 0.3304 × (1 − 0.3893) = 0.3304 × 0.6107 = 0.201775 = **20.18%**

### **Q6. Present Value of the Interest Rate Swap**
First, we determine the swap direction. The `is_payer` flag is 0.1353. Because 0.1353 < 1, the entity is a **receiver**. 
According to the explicit valuation convention in the Attachment E NOTE: *"PV to the entity is computed as Floating − Fixed when is_payer < 1 (receiver)"*.
* **Floating Leg PV:** $8,950,792
* **Fixed Leg PV:** $8,660,518

**Swap PV** = $8,950,792 − $8,660,518 = **$290,274**

***

### **Q7. Comparison & Discrepancy Flagging**

Here is the reconciliation against Marcus’s preliminary memo, flagging all errors:

**1. Break-Even Inflation**
* **Marcus:** 4.89% | **Correct:** 3.89%
* **Error:** Marcus used the unconfirmed draft nominal yield of 18.33%. You must use the confirmed COB nominal yield of 17.33%.

**2. Spread Duration**
* **Marcus:** 42.90 | **Correct:** 85.80
* **Error:** Marcus used the wrong formula. In his first attempt, he forgot the factor of `2` in the denominator. In his second attempt, he incorrectly divided by `4` (his denominator of 5.3048 is exactly $4 \times P_0 \times \Delta s$). The correct denominator is $2 \times P_0 \times \Delta s$ (2.65316).

**3. Duration Times Spread (DTS)**
* **Marcus:** 14.19 | **Correct:** 28.37
* **Error:** Marcus carried over his incorrect spread duration (42.90) into the DTS calculation. 

**4. CDS Par Spread**
* **Marcus:** 19.45% | **Correct:** 20.18%
* **Error:** Marcus used outdated/incorrect inputs. He used a standard IG recovery rate of 45% instead of the entity-specific confirmed recovery rate of 38.93%. He also referenced an incorrect risk-free rate (15.20% instead of 17.95%), though this cancels out in the continuous model. Finally, he made a math error even with his own inputs (0.3304 × 0.55 = 18.17%, not 19.45%).

**5. Swap PV**
* **Marcus:** −$312,450 | **Correct:** $290,274
* **Error:** Marcus made three distinct errors here:
  1. **Misidentification:** He assumed it was a payer swap, but `is_payer` < 1 means Vortex is a receiver.
  2. **Wrong Formula:** He used Fixed − Floating. Per the confirmation note, a receiver swap PV is calculated as Floating − Fixed.
  3. **Arithmetic Error:** Even using his incorrect formula, $8,660,518 − $8,950,792 equals −$290,274, not −$312,450.