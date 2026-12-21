Based on the data provided in the exhibits, here is the step-by-step independent mark-to-market valuation for the requested swaption position.

### **Q1. Valuation of the KRW 1Y9M × 5Y Payer Swaption using Black's Model**

**Step 1: Identify the required inputs from the exhibits**
Per the instructions, we must use the data from Exhibit B for the forward rate and volatility, overriding the normal volatility suggested in the internal email (Exhibit E). 

*   **Option Type:** Payer Swaption (Right to pay fixed, receive floating)
*   **Underlying Tenor:** 5 Years
*   **Time to Expiry ($T$):** 1.76 years (from Exhibit C/D)
*   **Strike Rate ($K$):** 24.25% or $0.2425$ (Confirmed rate from Exhibit C)
*   **Forward Swap Rate ($F$):** 18.67% or $0.1867$ (from Exhibit B, 5Y tenor)
*   **Lognormal Implied Volatility ($\sigma$):** 3.11% or $0.0311$ (from Exhibit B, 5Y tenor)*
*   **Annuity Factor ($A$):** 5.42 (from Exhibit A, 5Y tenor)

*(Note: A lognormal volatility of 3.11% is consistent with the normal volatility of 58.2 bps mentioned in Exhibit E, as $0.00582 / 0.1867 \approx 3.11\%$.)*

**Step 2: Apply Black's Model Formula for a Payer Swaption**
The formula for the premium ($V$) per unit notional of a payer swaption is:
$$V = A \times [F \cdot N(d_1) - K \cdot N(d_2)]$$

Where:
$$d_1 = \frac{\ln(F/K) + 0.5 \cdot \sigma^2 \cdot T}{\sigma \cdot \sqrt{T}}$$
$$d_2 = d_1 - \sigma \cdot \sqrt{T}$$

**Step 3: Calculate $d_1$ and $d_2$**
*   $F/K = 0.1867 / 0.2425 = 0.769897$
*   $\ln(F/K) = -0.26150$
*   $0.5 \cdot \sigma^2 \cdot T = 0.5 \cdot (0.0311)^2 \cdot 1.76 = 0.000851$
*   $\sigma \cdot \sqrt{T} = 0.0311 \cdot \sqrt{1.76} = 0.0311 \cdot 1.32665 = 0.041259$

Now, plug into the $d_1$ formula:
$$d_1 = \frac{-0.26150 + 0.000851}{0.041259} = \frac{-0.260649}{0.041259} = -6.3174$$

And for $d_2$:
$$d_2 = -6.3174 - 0.041259 = -6.3587$$

**Step 4: Calculate the Premium**
Because the forward rate (18.67%) is significantly lower than the strike rate (24.25%), this payer swaption is deeply out-of-the-money. 

With $d_1$ and $d_2$ being highly negative (less than -6), the cumulative standard normal probabilities $N(d_1)$ and $N(d_2)$ are infinitesimally small (approximately $1.3 \times 10^{-10}$ and $1.0 \times 10^{-10}$ respectively). 

$$V = 5.42 \times [0.1867 \cdot (\approx 0) - 0.2425 \cdot (\approx 0)]$$
**$V \approx 0.0000$ KRW per unit notional**

*Conclusion for Q1: The fair value premium of this deeply out-of-the-money legacy position is effectively **0.00 KRW** per unit notional.*

---

### **Q2. Conversion to Singapore Dollars (SGD)**

**Step 1: Identify the FX Rate**
According to Exhibit G (Treasury FX Rates), the spot rate for SGD/KRW is **1,087.00**. 
This means $1 \text{ SGD} = 1,087 \text{ KRW}$.

**Step 2: Convert the Premium**
To convert the KRW premium per unit notional into SGD, we divide by the spot rate:
$$\text{Premium in SGD} = \frac{\text{Premium in KRW}}{1,087}$$
$$\text{Premium in SGD} = \frac{0.0000}{1,087}$$

**Final Answer:**
The final reported premium is **0.0000 SGD** per unit notional.