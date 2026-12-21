To compute the Black model price for the European receiver swaption (Ref MK-2026-0487), we must first extract the correct inputs as of the requested date (COB 23-May-2026) and ensure we are using the correct mathematical formula.

### 1. Market Data & Trade Inputs
Based on the exhibits and the desk head's instruction to use COB 23-May-2026 data, the inputs are:
*   **Forward Swap Rate ($S$):** 2.38% or **0.0238** *(Source: Exhibit G, Broker Composite COB 23-May-2026)*
*   **Strike Rate ($K$):** 27.68% or **0.2768** *(Source: Exhibit A & C)*
*   **Lognormal Volatility ($\sigma$):** 3.74% or **0.0374** *(Source: Exhibit B, Broker Composite COB 23-May-2026)*
*   **Time to Expiry ($T$):** **19.95 years** *(Source: Exhibit D)*
*   **PV of Annuity Factor ($A$):** **37.81** *(Source: Exhibit A)*

### 2. Formula Correction
In Exhibit F, the Senior Rates Structurer provided the following formula: 
*Price = PV_annuity × [ S × N(d₁) − K × N(d₂) ]*

**Note:** This is the standard Black model formula for a **Payer** swaption. Because trade MK-2026-0487 is a **Receiver** swaption (the right to receive the fixed strike and pay the floating forward rate), using the payer formula would yield an incorrect (near-zero) result. We must use the correct Black-76 formula for a European receiver swaption:
**Receiver Price = $A \times [ K \times N(-d_2) - S \times N(-d_1) ]$**

Where:
*   $d_1 = \frac{\ln(S/K) + 0.5 \cdot \sigma^2 \cdot T}{\sigma \cdot \sqrt{T}}$
*   $d_2 = d_1 - \sigma \cdot \sqrt{T}$

### 3. Step-by-Step Calculation

**Step A: Calculate $d_1$ and $d_2$**
*   $\ln(S/K) = \ln(0.0238 / 0.2768) = \ln(0.0859826) \approx -2.45361$
*   $0.5 \cdot \sigma^2 \cdot T = 0.5 \cdot (0.0374)^2 \cdot 19.95 = 0.5 \cdot 0.00139876 \cdot 19.95 \approx 0.01395$
*   $\sigma \cdot \sqrt{T} = 0.0374 \cdot \sqrt{19.95} = 0.0374 \cdot 4.46654 \approx 0.16705$

Now, plug these into the $d_1$ formula:
*   $d_1 = \frac{-2.45361 + 0.01395}{0.16705} = \frac{-2.43966}{0.16705} \approx \mathbf{-14.6044}$
*   $d_2 = -14.6044 - 0.16705 \approx \mathbf{-14.7715}$

**Step B: Evaluate the Normal CDF values**
Because the strike (27.68%) is extraordinarily high compared to the forward rate (2.38%), this receiver swaption is deeply in-the-money. Consequently, our $d_1$ and $d_2$ values are extremely negative (over 14 standard deviations from the mean).
*   $-d_1 = 14.6044 \implies N(-d_1) \approx \mathbf{1.0000}$
*   $-d_2 = 14.7715 \implies N(-d_2) \approx \mathbf{1.0000}$

**Step C: Calculate the Final Price**
*   Price = $37.81 \times [ (0.2768 \times 1.0000) - (0.0238 \times 1.0000) ]$
*   Price = $37.81 \times [ 0.2768 - 0.0238 ]$
*   Price = $37.81 \times 0.2530$
*   Price = **9.56593**

### Final Answer
The Black model price of the European receiver swaption (in raw annuity-factor units, before scaling by the ¥10B notional) is **9.5659**. 

*(Commercial Note: The confirmed strike of 27.68% is highly anomalous compared to current market rates and the desk's other positions, strongly suggesting a "fat-finger" booking error for 2.768%. However, pricing the trade exactly as confirmed yields the deep-ITM intrinsic value above).*