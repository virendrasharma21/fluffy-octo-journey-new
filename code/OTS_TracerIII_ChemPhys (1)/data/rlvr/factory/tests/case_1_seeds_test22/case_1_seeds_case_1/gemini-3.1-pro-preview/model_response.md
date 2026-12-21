To compute the fair value of the receiver swaption (Trade Ref HCM-2026-042) under Black’s model, we must first extract the relevant parameters from the provided exhibits. 

**Step 1: Identify the Inputs**
*   **Option Type:** Receiver Swaption (from Exhibit C & D)
*   **Strike Rate ($K$):** 17.54% or $0.1754$ (from Exhibit C & D)
*   **Forward Swap Rate ($F$):** 12.89% or $0.1289$ (from Exhibit B. We use the forward swap rate, not the par swap rate, for pricing swaptions. The relevant tenor is 24.47 years).
*   **Time to Expiry ($T$):** 24.47 years (from Exhibit D and aligned with the specific tenor provided in the Exhibit B curve data).
*   **Volatility ($\sigma$):** 1.95% or $0.0195$ (from Exhibit B's broker confirmation. We use the market-implied lognormal volatility provided for the mark, ignoring the internal estimates in Exhibit E).
*   **Annuity Factor ($A$):** 4.94 (from Exhibit A for the 24.47-year tenor).

**Step 2: State Black’s Model Formula for a Receiver Swaption**
The formula for the price of a receiver swaption per unit of notional is:
$$V = A \times [K \cdot N(-d_2) - F \cdot N(-d_1)]$$

Where:
$$d_1 = \frac{\ln(F/K) + 0.5 \sigma^2 T}{\sigma \sqrt{T}}$$
$$d_2 = d_1 - \sigma \sqrt{T}$$
$N(\cdot)$ is the cumulative standard normal distribution function.

**Step 3: Calculate $d_1$ and $d_2$**
First, compute the components:
*   $\ln(F/K) = \ln(0.1289 / 0.1754) = \ln(0.73489) \approx -0.30803$
*   $0.5 \cdot \sigma^2 \cdot T = 0.5 \cdot (0.0195)^2 \cdot 24.47 = 0.5 \cdot 0.00038025 \cdot 24.47 \approx 0.00465$
*   $\sigma \sqrt{T} = 0.0195 \cdot \sqrt{24.47} = 0.0195 \cdot 4.94672 \approx 0.09646$

Now, calculate $d_1$:
$$d_1 = \frac{-0.30803 + 0.00465}{0.09646} = \frac{-0.30338}{0.09646} \approx -3.1451$$

Next, calculate $d_2$:
$$d_2 = -3.1451 - 0.09646 \approx -3.2416$$

**Step 4: Determine $N(-d_1)$ and $N(-d_2)$**
Since $d_1$ and $d_2$ are highly negative, $-d_1$ and $-d_2$ are highly positive. The option is deep in-the-money with very low volatility.
*   $-d_1 = 3.1451 \implies N(3.1451) \approx 0.99917$
*   $-d_2 = 3.2416 \implies N(3.2416) \approx 0.99941$

*(Note: Because the values are so close to 1, the option is essentially trading at its discounted intrinsic value).*

**Step 5: Calculate the Option Value ($V$)**
Substitute the values back into Black's formula:
$$V = 4.94 \times [0.1754 \cdot (0.99941) - 0.1289 \cdot (0.99917)]$$
$$V = 4.94 \times [0.175296 - 0.128793]$$
$$V = 4.94 \times 0.046503$$
$$V \approx 0.22972$$

**Final Answer:**
The fair value of the receiver swaption is **0.2297** per unit notional (or 22.97% of the notional amount).