Based on the exhibits provided, here is the step-by-step valuation for the CBE reserves management desk.

### **Q1. Compute the fair value of the payer swaption in USD per unit notional using Black's model.**

**Step 1: Identify the Correct Trade Parameters**
To calculate the fair value as of 19-Sep-2025, we must use the executed trade parameters and current market data, filtering out outdated or draft information:
*   **Forward Swap Rate ($S$):** 9.54% or $0.0954$ *(From Exhibit B: Executed Confirmation)*
*   **Strike Rate ($K$):** 2.87% or $0.0287$ *(From Exhibit B. We ignore the 3.15% in Exhibit C as it was a draft subject to adjustment).*
*   **Time to Expiry ($T$):** 3.5 years *(From Exhibit B)*
*   **Annuity Factor ($A$):** 49.64 *(From Exhibit B)*
*   **Volatility ($\sigma$):** 3.50% or $0.035$.
    *   *Justification:* Exhibit D shows a trader requesting the use of a stale, internal flat volatility of 4.15% from a Q2 calibration (matching the outdated Exhibit A). However, standard "fair value" accounting requires using current market data. Looking at the broker's implied volatility surface (Exhibit E) for an Option Expiry of **3.5Y** and an Underlying Swap Tenor of **5Y**, the color corresponds to the **3.5%** mark on the legend.

**Step 2: Apply Black's Model for a Payer Swaption**
The formula for a European payer swaption under Black's (lognormal) model is:
$$PV = A \times [S \times N(d_1) - K \times N(d_2)]$$

Where:
$$d_1 = \frac{\ln(S/K) + 0.5 \times \sigma^2 \times T}{\sigma \times \sqrt{T}}$$
$$d_2 = d_1 - \sigma \times \sqrt{T}$$

**Step 3: Calculate $d_1$ and $d_2$**
*   $\ln(S/K) = \ln(0.0954 / 0.0287) = \ln(3.32404) \approx 1.20118$
*   $0.5 \times \sigma^2 \times T = 0.5 \times (0.035)^2 \times 3.5 = 0.00214$
*   $\sigma \times \sqrt{T} = 0.035 \times \sqrt{3.5} \approx 0.06548$

$$d_1 = \frac{1.20118 + 0.00214}{0.06548} = \frac{1.20332}{0.06548} \approx 18.377$$
$$d_2 = 18.377 - 0.06548 \approx 18.312$$

**Step 4: Calculate Present Value (PV)**
Because $d_1$ and $d_2$ are extremely large ($\approx 18$), the cumulative standard normal probabilities $N(d_1)$ and $N(d_2)$ are effectively **1.0000**. 
*(Note: This makes logical sense. The forward rate of 9.54% is massively higher than the strike of 2.87%. The payer swaption is so deeply in-the-money that its time value is negligible, and it trades purely at its intrinsic value).*

$$PV = 49.64 \times [0.0954(1) - 0.0287(1)]$$
$$PV = 49.64 \times 0.0667$$
**PV = 3.310988**

**Answer Q1:** The fair value of the payer swaption is **3.310988 USD per unit notional**. 
*(Note: Even if the trader's incorrect 4.15% volatility was used, the deep ITM nature of the option means $N(d_1)$ and $N(d_2)$ would still round to 1, resulting in the exact same price).*

---

### **Q2. Convert the swaption fair value into JPY for the reserves portfolio risk report.**

To convert the USD fair value into Japanese Yen (JPY), we must multiply the USD value by the prevailing USD/JPY spot exchange rate on the valuation date (19-Sep-2025). 

Because the specific USD/JPY exchange rate is **not provided** in any of the exhibits, a final numerical JPY value cannot be calculated. The conversion must be represented algebraically for the risk report:

**Fair Value (JPY) = Fair Value (USD) × Spot FX Rate (USD/JPY)**

**Answer Q2:** 
**Fair Value (JPY) = 3.310988 × [Spot USD/JPY Rate on 19-Sep-2025]** per unit notional.