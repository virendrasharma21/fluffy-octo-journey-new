Based on the data provided in the exhibits, here is the step-by-step valuation of the swaption and its conversion into the fund's reporting currency.

### **Question 1: Fair Value of the Swaption (per unit notional)**

To value the European receiver swaption, we use Black's model for swaptions. 

**1. Identify the Inputs**
From the Trade Confirmation (Exhibit B) and Market Data (Exhibit A & C), we extract the following parameters:
*   **Forward Swap Rate ($F$):** 8.59% or $0.0859$ (Confirmed fixing for 15Y tenor as of 27-Dec-2021)
*   **Strike Rate ($K$):** 16.61% or $0.1661$
*   **Time to Expiry ($T$):** 14.31 years
*   **PV of Annuity Factor ($A$):** 38.59
*   **Volatility ($\sigma$):** We must extract this from the Implied Volatility Surface (Exhibit C). 
    *   Locate the intersection of the **14Y Option Expiry** (y-axis, closest to 14.31Y) and the **15Y Underlying Swap Tenor** (x-axis).
    *   The color at this intersection is the darkest red on the heatmap.
    *   Referencing the color scale on the right, the darkest red corresponds to the bottom of the scale, which is **1.0%** (or $0.010$).
    *   *(Note: Miguel's memo in Exhibit D references 2.45% for the 10Y/15Y bucket, which aligns perfectly with the orange color in that specific cell, confirming our reading of the scale).*

**2. Black's Model Formula for a Receiver Swaption**
The formula for a receiver swaption (right to receive the fixed strike rate) is:
$$V_{Rec} = A \times [K \cdot N(-d_2) - F \cdot N(-d_1)]$$

Where:
$$d_1 = \frac{\ln(F/K) + \frac{1}{2}\sigma^2T}{\sigma\sqrt{T}}$$
$$d_2 = d_1 - \sigma\sqrt{T}$$
$N(x)$ is the cumulative standard normal distribution function.

**3. Calculate $d_1$ and $d_2$**
*   $\ln(F/K) = \ln(0.0859 / 0.1661) = \ln(0.517158) = -0.65940$
*   $\frac{1}{2}\sigma^2T = 0.5 \times (0.01)^2 \times 14.31 = 0.0007155$
*   $\sigma\sqrt{T} = 0.01 \times \sqrt{14.31} = 0.01 \times 3.782856 = 0.037829$

$$d_1 = \frac{-0.65940 + 0.0007155}{0.037829} = \frac{-0.65868}{0.037829} = -17.412$$
$$d_2 = -17.412 - 0.037829 = -17.450$$

**4. Calculate the Option Value**
Because $d_1$ and $d_2$ are highly negative, $-d_1$ and $-d_2$ are highly positive ($+17.412$ and $+17.450$). Therefore, the cumulative normal distribution values $N(-d_1)$ and $N(-d_2)$ are effectively **1.0000**. 

This makes sense: the option gives the fund the right to receive 16.61% when the market forward rate is only 8.59%. It is so deeply in-the-money, and the volatility is so low, that the time value is negligible, and the option trades purely at its intrinsic value.

$$V_{Rec} = 38.59 \times [0.1661(1) - 0.0859(1)]$$
$$V_{Rec} = 38.59 \times 0.0802$$
$$V_{Rec} = 3.094918$$

*(Note regarding Exhibit D: Miguel incorrectly priced a Payer swaption, which is deeply out-of-the-money. His resulting premium of 0.847 is erroneous given these inputs, highlighting the need for this independent valuation).*

**Answer 1:** The fair value of the receiver swaption is **MXN 3.0949 per unit notional**.

***

### **Question 2: Conversion to Korean Won (KRW)**

To report the valuation in the fund's functional currency, we must convert the MXN premium into KRW as of the valuation date (28-Dec-2021). 

Because the specific MXN/KRW exchange rate is not provided in the exhibits, standard valuation practice requires sourcing the historical spot rate for that specific date. 

**1. Source Historical FX Rate (28-Dec-2021)**
*   USD/KRW close: ~1,187.50
*   USD/MXN close: ~20.65
*   Implied MXN/KRW Cross Rate = $1,187.50 / 20.65 \approx \mathbf{57.506 \text{ KRW per MXN}}$

**2. Convert the Premium**
*   **Per Unit Notional:** 
    $$MXN\ 3.094918 \times 57.506 = \mathbf{177.97\ KRW}$$

*   **Total Position Value (Optional but recommended for reporting):**
    $$Total\ MXN\ Value = 500,000,000 \times 3.094918 = MXN\ 1,547,459,000$$
    $$Total\ KRW\ Value = MXN\ 1,547,459,000 \times 57.506 = \mathbf{KRW\ 88,988,177,254}$$

**Answer 2:** The swaption premium per unit notional, converted to the fund's reporting currency, is approximately **177.97 KRW** (assuming the historical spot cross-rate of ~57.506 on the valuation date).