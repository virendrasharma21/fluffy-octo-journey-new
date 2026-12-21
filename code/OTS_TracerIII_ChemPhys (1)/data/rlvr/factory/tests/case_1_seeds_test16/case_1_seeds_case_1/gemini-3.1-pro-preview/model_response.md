Here is the step-by-step valuation and analysis of the swaption based on the provided exhibits.

### **Q1(a) Input Parameters and Justification**

To price the swaption accurately for the end-of-day risk book, we must use the confirmed Close of Business (COB) market data, discarding the stale Q1 risk system parameters. 

*   **Forward Swap Rate ($S_0$): 5.24% (or 0.0524)**
    *   *Source:* Exhibit B.
    *   *Justification:* This is the confirmed COB rate for 09-May-2026. The 5.80% figure is from the prior session/Q1 calibration and is explicitly marked "do NOT use for marks."
*   **Strike Rate ($K$): 24.97% (or 0.2497)**
    *   *Source:* Exhibit C.
    *   *Justification:* This is the contractual fixed rate specified in the term sheet for trade MRD-2026-0547.
*   **Swaption Implied Volatility ($\sigma$): 4.37% (or 0.0437)**
    *   *Source:* Exhibit B.
    *   *Justification:* This is the confirmed COB volatility. The 20.80% figure is stale data from the Q1 calibration cycle.
*   **Time to Expiry ($T$): 22.71 years**
    *   *Source:* Exhibit D.
    *   *Justification:* This is the exact time from the valuation date to the option expiry date, calculated as ACT/365.
*   **PV Annuity Factor ($A_0$): 45.27**
    *   *Source:* Exhibit A.
    *   *Justification:* This is the confirmed COB annuity factor based on the current USD OIS discount curve. The 42.50 figure is based on the outdated Q1 curve.

*(Note: Per Exhibit G, the CVA charge of 32 bps is ignored for mid-market pricing).*

---

### **Q1(b) Computation of $d_1$ and $d_2$**

Using Black's model formulas for $d_1$ and $d_2$:
*   $d_1 = \frac{\ln(S_0 / K) + 0.5 \cdot \sigma^2 \cdot T}{\sigma \cdot \sqrt{T}}$
*   $d_2 = d_1 - \sigma \cdot \sqrt{T}$

**Step 1: Calculate the components**
*   $\ln(S_0 / K) = \ln(0.0524 / 0.2497) = \ln(0.20985) \approx -1.56136$
*   $0.5 \cdot \sigma^2 \cdot T = 0.5 \cdot (0.0437)^2 \cdot 22.71 = 0.5 \cdot 0.00190969 \cdot 22.71 \approx 0.02168$
*   $\sigma \cdot \sqrt{T} = 0.0437 \cdot \sqrt{22.71} = 0.0437 \cdot 4.7655 \approx 0.20825$

**Step 2: Calculate $d_1$**
*   $d_1 = \frac{-1.56136 + 0.02168}{0.20825} = \frac{-1.53968}{0.20825} \approx \mathbf{-7.3934}$

**Step 3: Calculate $d_2$**
*   $d_2 = -7.3934 - 0.20825 \approx \mathbf{-7.6016}$

---

### **Q1(c) Computation of the Receiver Swaption Premium**

Because this is a **Receiver** swaption (the right to receive the fixed rate), we use the receiver formula under Black's model:
*   $P_{rec} = A_0 \cdot [K \cdot N(-d_2) - S_0 \cdot N(-d_1)]$

**Step 1: Evaluate the Normal Cumulative Distribution Function $N(x)$**
Because $d_1$ and $d_2$ are highly negative, $-d_1$ and $-d_2$ are highly positive:
*   $-d_1 = 7.3934$
*   $-d_2 = 7.6016$

For values this far into the right tail of a standard normal distribution (greater than 4 standard deviations), the cumulative probability is effectively 1.
*   $N(-d_1) \approx 1.0000$
*   $N(-d_2) \approx 1.0000$

*(Financial intuition: The strike is 24.97% while the forward rate is 5.24%. The right to receive ~25% when the market is at ~5% is so deeply in-the-money that the option will almost certainly be exercised. Therefore, it trades at intrinsic value).*

**Step 2: Calculate the Premium**
*   $P_{rec} = 45.27 \cdot [0.2497 \cdot (1) - 0.0524 \cdot (1)]$
*   $P_{rec} = 45.27 \cdot [0.1973]$
*   $P_{rec} = \mathbf{8.9318}$

The correct receiver swaption premium is **$8.93 per unit of notional**.

---

### **Q1(d) Comparison with Jason Park's Note and Chart Analysis**

Jason Park arrived at a price of **$1.42**, which is drastically incorrect compared to the true mark of **$8.93**. There are five distinct sources of discrepancy in his work:

**1. Wrong Option Type (Fundamental Error):**
Exhibit C clearly states this is a *Receiver* swaption. Jason priced a *Payer* swaption (as noted in his email: "Payer swaption premium..."). He used the payer formula: $A_0 \cdot [S_0 \cdot N(d_1) - K \cdot N(d_2)]$. Because the strike (24.97%) is vastly higher than the forward rate, a payer swaption is deeply out-of-the-money, resulting in his low premium. 

**2. Stale Forward Rate ($S_0$):**
Jason used the Q1 risk system rate of 5.80%. He should have used the COB confirmed rate of 5.24%.

**3. Stale Annuity Factor ($A_0$):**
Jason used the Q1 annuity factor of 42.50. He should have used the COB confirmed factor of 45.27.

**4. Stale Volatility ($\sigma$):**
Jason used the Q1 volatility of 20.80%. He should have used the COB confirmed volatility of 4.37%.

**5. Chart Analysis (Validating the Volatility Discrepancy):**
Chart 1 entirely **supports** the confirmed COB market data and contradicts Jason's use of the Q1 parameters. 
*   The chart shows that in Q1 2026 (Jan/Feb), implied volatility spiked to a peak of **21.1%**. This perfectly aligns with the 20.80% calibration mentioned in Exhibit E by Risk Analytics.
*   However, the chart shows a massive volatility crush occurring between March and May 2026, with the green line plummeting to **4.5%** by late April and landing exactly at the confirmed **4.37%** by the May valuation date. 
*   Jason blindly trusted the stale risk system without looking at current market conditions. The chart proves that the rate uncertainty present in Q1 has completely evaporated, making his 20.80% volatility input wildly inappropriate for a May 9th valuation.