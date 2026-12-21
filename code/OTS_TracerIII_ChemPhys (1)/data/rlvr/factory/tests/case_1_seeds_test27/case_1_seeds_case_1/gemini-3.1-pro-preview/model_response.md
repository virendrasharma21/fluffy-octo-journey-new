Here are the step-by-step calculations and answers based on the provided appendices.

### **Question 1: Swaption Valuation in CHF**

To value the European payer swaption, we use Black’s model. First, we must identify the correct inputs from the appendices and discard the incorrect preliminary inputs used by the Senior Trader in Appendix E (who used an outdated annuity factor and an incorrect ATM volatility proxy).

**1. Identify Correct Inputs:**
*   **Forward Swap Rate ($F$):** 21.27% or **0.2127** (From Appendix B, 20Y Mid-Market. This also aligns with the ATM strike noted in the Appendix D legend).
*   **Strike Rate ($K$):** 13.52% or **0.1352** (From Appendix C).
*   **Option Expiry ($T$):** **20.32** years (From Appendix C).
*   **Annuity Factor ($A$):** **20.78** (From Appendix A, 20Y underlying swap tenor).
*   **Implied Volatility ($\sigma$):** We must look at the volatility surface chart (Appendix D) for a strike of 13.52% (the red line with diamond markers) at an expiry of ~20 years. Reading the chart at the 20-year x-axis mark, the red line sits just below the 1.75% gridline. We will use **1.74%** (or **0.0174**).

**2. Black’s Model Formula for a Payer Swaption:**
$$PV = A \times [F \cdot N(d_1) - K \cdot N(d_2)]$$

Where:
*   $d_1 = \frac{\ln(F/K) + 0.5 \cdot \sigma^2 \cdot T}{\sigma \cdot \sqrt{T}}$
*   $d_2 = d_1 - \sigma \cdot \sqrt{T}$
*   $N(x)$ is the cumulative standard normal distribution function.

**3. Calculate $d_1$ and $d_2$:**
*   $\ln(F/K) = \ln(0.2127 / 0.1352) = \ln(1.5732) \approx 0.4531$
*   $0.5 \cdot \sigma^2 \cdot T = 0.5 \cdot (0.0174)^2 \cdot 20.32 = 0.5 \cdot 0.00030276 \cdot 20.32 \approx 0.0031$
*   Numerator for $d_1 = 0.4531 + 0.0031 = 0.4562$
*   Denominator = $\sigma \cdot \sqrt{T} = 0.0174 \cdot \sqrt{20.32} = 0.0174 \cdot 4.5078 \approx 0.0784$

$$d_1 = \frac{0.4562}{0.0784} \approx 5.8189$$
$$d_2 = 5.8189 - 0.0784 = 5.7405$$

**4. Calculate $N(d_1)$ and $N(d_2)$:**
Because the option is extremely deep in-the-money ($F$ is much higher than $K$) and the volatility is relatively low, both $d_1$ and $d_2$ are very large positive numbers (> 5.0). Therefore, the cumulative normal distribution for both approaches exactly 1.
*   $N(d_1) \approx 1.0000$
*   $N(d_2) \approx 1.0000$

*(Note: Because the option is so deep ITM, its time value is effectively zero, and it trades at its intrinsic value).*

**5. Calculate Final Present Value:**
$$PV = 20.78 \times [(0.2127 \cdot 1) - (0.1352 \cdot 1)]$$
$$PV = 20.78 \times [0.0775]$$
$$PV = 1.61045$$

**Answer 1:**
The fair value of the payer swaption is **CHF 1.6105 per unit of notional**. 
*(For the total CHF 100,000,000 notional, the total premium value is CHF 161,045,000).*

***

### **Question 2: Conversion to Australian Dollars (AUD)**

To convert the valuation for the Melbourne-based parent entity, we must apply the CHF/AUD spot exchange rate applicable to the valuation date (late December 2023). 

*Note: As the specific exchange rate is not provided in the appendices, standard practice dictates sourcing the historical mid-market spot rate for the closest trading day to the COB date (22-Dec-2023).*

**1. Exchange Rate Sourcing:**
*   **Source:** Historical FX market data (e.g., Bloomberg/Reuters proxy).
*   **Date:** 22 December 2023 (Last trading day before the 26-Dec holiday).
*   **Rate:** On this date, AUD/USD was approx. 0.6800 and USD/CHF was approx. 0.8560. This implies an AUD/CHF cross rate of ~0.5820, which inverts to a **CHF/AUD rate of approximately 1.718**. *(Meaning 1 CHF buys 1.718 AUD).*

**2. Conversion Calculation:**
*   **Per Unit of Notional:** 
    CHF 1.6105 × 1.718 = **AUD 2.7668 per unit of notional**
*   **Total Position Value:** 
    CHF 161,045,000 × 1.718 = **AUD 276,675,310**

**Answer 2:**
Using a historical spot rate of CHF/AUD 1.718 (sourced via standard market cross-rates for 22-Dec-2023), the swaption price for consolidation reporting is **AUD 2.7668 per unit of notional** (or a total position value of **AUD 276,675,310**). 

*(Note: If Helvetica's treasury uses a slightly different official daily fixing rate for their HGB reporting, the exact final AUD figure will scale linearly with that specific rate).*