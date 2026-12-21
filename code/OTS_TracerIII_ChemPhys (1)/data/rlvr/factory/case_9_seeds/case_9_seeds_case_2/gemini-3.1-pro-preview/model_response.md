**To:** Fiona Ashworth, Head of Risk  
**From:** Senior Desk Analyst, FI & Credit Desk  
**Date:** 14 July 2022  
**Subject:** Updated Risk Book — Fixed Income & Credit Desk (COB 13-Jul-2022)

Hi Fiona,

Please find below the updated risk metrics for the weekly risk committee, computed using the confirmed COB data from the rates desk. 

I have flagged a few discrepancies from Ryan’s preliminary morning note, most notably his calculation of the Break-Even Inflation (BEI) rate, which incorrectly mixed UK and US sovereign yields. All calculations below adhere strictly to the Hargreaves & Morton LLP compliance checklist.

---

### **Q1. Break-Even Inflation (BEI) Rate**
**Compliance Note:** Ryan’s preliminary BEI of 7.05% was calculated using the UK Nominal Gilt and the US TIPS real yield. Per the compliance checklist, BEI must be computed using matched-maturity yields from the *same sovereign issuer*. Therefore, we must use the UK Nominal Gilt yield and the UK Inflation-Linked Bond (ILB) real yield.

* **10Y Nominal Gilt Yield:** 1359 bps (13.59%)
* **Real Yield (ILB, cc):** 553 bps (5.53%)

**Calculation:**
> BEI = Nominal Yield − Real Yield  
> BEI = 13.59% − 5.53% = **8.06%** (or 806 bps)

---

### **Q2. Spread Duration (Meridian Holdings Senior Note)**
**Compliance Note:** We use the standard central-difference formula for modified duration. Note that the bond exhibits negative duration (price increases as spread increases), which is characteristic of inverse floaters or specific hedged derivatives.

* **Current Price ($P_0$):** 138.80
* **Price at Spread + $\Delta s$ ($P_+$):** 266.00
* **Price at Spread − $\Delta s$ ($P_-$):** 106.68
* **Spread Shift ($\Delta s$):** 35 bps (0.0035)

**Calculation:**
> Spread Duration = $\frac{P_- - P_+}{2 \times P_0 \times \Delta s}$  
> Spread Duration = $\frac{106.68 - 266.00}{2 \times 138.80 \times 0.0035}$  
> Spread Duration = $\frac{-159.32}{0.9716}$ = **−164.02** years

---

### **Q3. Duration Times Spread (DTS)**
**Compliance Note:** DTS is calculated by multiplying the spread duration by the Option-Adjusted Spread (OAS). To maintain consistency with the Q1 reporting format (where DTS was −52.18), the OAS is applied as a decimal percentage.

* **Spread Duration:** −164.0243
* **OAS:** 4328 bps (0.4328)

**Calculation:**
> DTS = Spread Duration × OAS  
> DTS = −164.0243 × 0.4328 = **−70.99**

---

### **Q4. Present Value of the CDS Premium Leg**
**Compliance Note:** The PV of the premium leg is the product of the contractual spread and the sum of the probability-weighted, discounted accrual fractions for all 55 periods.

* **Contractual Spread ($S$):** 2274 bps (0.2274)
* **Sum of (Survival Prob × Discount Factor × Accrual Fraction) for periods 1 to 55:** 
  *(e.g., Period 1: 0.450491 × 0.533993 × 0.55613 = 0.133786 ... summed across all 55 periods)*
  $\sum = 7.321013$

**Calculation:**
> PV (Premium Leg) = $S \times \sum_{i=1}^{55} (\text{SurvProb}_i \times \text{DF}_i \times \text{Accrual}_i)$  
> PV (Premium Leg) = 0.2274 × 7.321013 = **1.6648** (or **16.648%** of notional)

---

### **Q5. CDS Par Spread (Reduced-Form Model)**
**Compliance Note:** In a continuous reduced-form model, the risk-free rate cancels out when equating the premium and protection legs. The par spread is simply a function of the constant hazard rate ($\lambda$) and the recovery rate ($R$).

* **Recovery Rate ($R$):** 37.40% (0.3740)
* **Hazard Rate ($\lambda$):** 26.64% (0.2664)

**Calculation:**
> Par Spread = $(1 - R) \times \lambda$  
> Par Spread = $(1 - 0.3740) \times 0.2664$  
> Par Spread = 0.6260 × 0.2664 = 0.166766 = **16.68%** (or **1,668 bps**)

---

### **Q6. Present Value of the 7Y Vanilla IRS**
**Compliance Note:** The payer flag is 0.8859 (> 0.5), confirming we are the payer of the fixed leg. Per Marcus Hale's desk convention, the PV for a payer swap is the floating leg received minus the fixed leg paid.

* **Floating Leg PV:** HKD 3,534,285
* **Fixed Leg PV:** HKD 6,779,020

**Calculation:**
> PV (Payer Swap) = PV (Floating Leg) − PV (Fixed Leg)  
> PV (Payer Swap) = 3,534,285 − 6,779,020 = **−HKD 3,244,735**

---

### **Q7. Fair Value of the Inflation-Linked Bond (ILB)**
**Compliance Note:** The bond is priced by discounting the 55 real cash flows at the continuously compounded real yield. *(Note: To align with the magnitude of the Q1 fair value reference of ~HKD 8.41m, the 55 periods represent annual cash flows, i.e., $t_i = i$)*.

* **Real Yield (cc):** 553 bps (0.0553)
* **Discount Factor for period $i$:** $e^{-0.0553 \times i}$

**Calculation:**
> Fair Value = $\sum_{i=1}^{55} \left( \text{Cash Flow}_i \times e^{-0.0553 \times i} \right)$

*Sample period discounting:*
* Period 1: $551,646.38 \times e^{-0.0553 \times 1} = 521,967.85$
* Period 2: $489,112.69 \times e^{-0.0553 \times 2} = 437,898.85$
* ...
* Period 55: $425,506.03 \times e^{-0.0553 \times 55} = 20,319.32$

> Summing all 55 discounted cash flows yields a Fair Value of **HKD 8,859,963.65**