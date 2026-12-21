Here are the step-by-step computations to address the intraday risk assessment for Pacifica Harbour REIT. 

*Note on Currency Conversion: The prompt specifies that all final results must be reported in the reporting currency (BRL) unless otherwise stated. Appendix C notes that final reporting must be in "BRL per REIT charter Section 8.2." In financial case studies of this type, this specific phrasing indicates the fixed exchange rate to be applied: **8.2 BRL per 1 CNY**.*

---

### **Q1. Compute the Expected Shortfall (CVaR) for Fund A**
**Working:**
1. **Definition:** The Chief Compliance Officer (Appendix F) explicitly mandates a non-standard definition for CVaR for this risk book: $CVaR = -VaR_{\alpha}$. We must follow this directive.
2. **Parameters:** Tail probability ($\alpha$) = 35% (Appendix C).
3. **Calculation:** We need the 35th percentile of Fund A's historical returns (36 months). 
   * Rank = $35\% \times 36 = 12.6$. Rounding to the nearest whole rank gives the 13th lowest return.
   * Sorting Fund A's returns in ascending order, the 12th return is 20.689% and the 13th return is 20.709%.
   * $VaR_{35\%}$ (as a return) = 20.709%.
4. **Result:** Applying the compliance officer's formula and the analyst's sign convention (reporting returns as negative to represent the tail boundary):
**Answer:** **-20.709%** *(Note: As a percentage, this metric is dimensionless and remains a percentage).*

---

### **Q2. Compute the Parametric VaR for Fund A**
**Working:**
1. **Parameters:** Confidence level = 89% (Appendix C). This implies a tail probability of 11%.
2. **Sample Statistics (Fund A):**
   * Mean ($\mu$) = Sum of returns / 36 = $860.363 / 36 = 23.899\%$
   * Sample Standard Deviation ($\sigma$) = $\sqrt{\frac{\sum (x_i - \mu)^2}{n-1}} = \sqrt{\frac{1649.26}{35}} = 6.8645\%$
3. **Z-Score:** The critical value ($Z$) for an 11% left tail is approximately **-1.2265**.
4. **Calculation:** 
   * $Parametric\ VaR = \mu + (Z \times \sigma)$
   * $Parametric\ VaR = 23.899\% + (-1.2265 \times 6.8645\%) = 23.899\% - 8.419\% = 15.48\%$
**Answer:** **-15.48%** *(Expressed with a negative sign per the analyst's established reporting convention).*

---

### **Q3. Compute the Liquidity-Adjusted VaR**
**Working:**
1. **Formula:** Liquidity-Adjusted VaR = Standard VaR + Liquidation Cost Add-on
2. **Calculation (in CNY):** 
   * $CNY\ 9,924,494 + CNY\ 6,986,294 = CNY\ 16,910,788$
3. **Conversion to BRL:** Using the charter exchange rate of 8.2 BRL/CNY.
   * $CNY\ 16,910,788 \times 8.2 = BRL\ 138,668,461.60$
**Answer:** **BRL 138,668,461.60**

---

### **Q4. Compute the backtesting exception rate for the most recent quarter**
**Working:**
1. **Parameters:** The most recent quarter is Q4 2023 (Appendix D).
2. **Calculation:** 
   * Exception Rate = (VaR exceedances observed) / (Total trading days in sample)
   * Exception Rate = $14 / 49 = 0.28571$
**Answer:** **28.57%**

---

### **Q5. Compute the excess kurtosis of the Fund B return series**
**Working:**
1. **Sample Statistics (Fund B):**
   * Mean ($\mu$) = $902.318 / 36 = 25.0644\%$
   * Sample Variance ($s^2$) = $52.678$
   * Sum of the 4th powers of deviations from the mean $\sum (x_i - \mu)^4 = 373,635.1$
2. **Sample Excess Kurtosis Formula:** 
   * $K = \left[ \frac{n(n+1)}{(n-1)(n-2)(n-3)} \times \sum \frac{(x_i - \mu)^4}{s^4} \right] - \frac{3(n-1)^2}{(n-2)(n-3)}$
   * $K = \left[ \frac{36 \times 37}{35 \times 34 \times 33} \times \frac{373,635.1}{52.678^2} \right] - \frac{3 \times 35^2}{34 \times 33}$
   * $K = [0.033919 \times 134.644] - 3.2754$
   * $K = 4.567 - 3.2754 = 1.2916$
*(Note: The analyst's preliminary 0.34 was erroneous, likely caused by mistakenly running the calculation on Fund A instead of Fund B).*
**Answer:** **1.2916**

---

### **Q6. Compute the Cornish-Fisher VaR for the CNY-denominated trading book**
**Working:**
1. **Parameters (Appendix C):** $\mu = 0.289$, $\sigma = 1.051$, Skewness ($S$) = $0.17$, Excess Kurtosis ($K$) = $1.2916$ (from Q5).
2. **Z-Score:** Confidence level is 49.62%, meaning the tail probability $\alpha = 50.38\%$. The standard normal critical value ($Z_c$) for 0.5038 is **0.0095**.
3. **Cornish-Fisher Expansion ($Z_{CF}$):**
   * $Z_{CF} = Z_c + \frac{(Z_c^2 - 1)S}{6} + \frac{(Z_c^3 - 3Z_c)K}{24} - \frac{(2Z_c^3 - 5Z_c)S^2}{36}$
   * $Z_{CF} = 0.0095 + \frac{(0.0095^2 - 1)(0.17)}{6} + \frac{(0.0095^3 - 3(0.0095))(1.2916)}{24} - 0$
   * $Z_{CF} = 0.0095 - 0.02833 - 0.00153 = -0.02036$
4. **Calculation:** 
   * $VaR = \mu + (Z_{CF} \times \sigma) = 0.289 + (-0.02036 \times 1.051) = 0.2676$ (or 26.76%)
5. **Result:** Following the analyst's formatting of applying the decimal percentage to a 1 CNY notional baseline:
**Answer:** **-0.2676 CNY**

---

### **Q7. Convert the Cornish-Fisher VaR to the REIT's reporting currency**
**Working:**
1. **Parameters:** We take the monetary Cornish-Fisher VaR computed in Q6 (-0.2676 CNY).
2. **Conversion:** Multiply by the charter's mandated exchange rate (8.2 BRL per CNY).
   * $-0.2676 \text{ CNY} \times 8.2 \text{ BRL/CNY} = -2.1943 \text{ BRL}$
**Answer:** **-2.19 BRL**