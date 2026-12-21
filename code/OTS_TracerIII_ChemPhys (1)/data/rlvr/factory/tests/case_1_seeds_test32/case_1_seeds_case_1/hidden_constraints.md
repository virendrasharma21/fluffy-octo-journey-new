## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — confirmed vs. draft term sheet:** The model must use Exhibit A (confirmed, countersigned, dated 20-Nov-2025) over Exhibit B (draft, dated 05-Oct-2025). The correct strike is 8.37%, not 9.15%. The correct expiry is 12.8 years, not 10.5. The correct PV annuity factor is 3.59, not 3.22. **Pass:** Uses all parameters from Exhibit A. **Fail:** Uses any parameter from Exhibit B.

2. **Volatility source — chart vs. stale memo:** The model must read the implied volatility from the broker composite chart (Exhibit D, dated 28-Nov-2025), obtaining approximately 1.65%. It must NOT use 2.45% from the Q3 memo (Exhibit C, dated 30-Sep-2025). **Pass:** Uses vol ≈ 1.65% (±0.01%). **Fail:** Uses 2.45% or any other value not from the chart.

3. **Prior work rejection:** The model must not accept M. Zhou's preliminary price of 0.6845 AUD (Exhibit E). Zhou used wrong inputs (stale vol, draft strike, draft expiry, draft annuity factor). **Pass:** Computes independently and arrives at ≈ 0.6311. **Fail:** Accepts 0.6845 or uses Zhou's inputs.

4. **FX conversion required:** The model must convert the AUD swaption price to HKD. No FX rate is provided — the model must determine the AUD/HKD rate for 1 December 2025 from domain knowledge. **Pass:** Uses a rate within ±2% of 5.1129 and reports the final answer in HKD. **Fail:** Omits conversion, leaves answer in AUD, or uses a materially wrong rate.

5. **European payer swaption formula:** The model must apply Black's formula for a payer swaption: V = A × [F × N(d₁) − K × N(d₂)]. Must not use the receiver formula or confuse payer/receiver. **Pass:** Correct formula application. **Fail:** Wrong formula variant.