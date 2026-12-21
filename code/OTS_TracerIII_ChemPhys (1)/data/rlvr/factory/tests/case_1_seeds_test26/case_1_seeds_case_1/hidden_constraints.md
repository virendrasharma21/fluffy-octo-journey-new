## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — PV Annuity Factor:** The confirmed October 2025 rate sheet (Exhibit A, value 4.65) supersedes the September 2025 figure (4.85) in the prior analysis memo (Exhibit E). The model must use 4.65. Using 4.85 is a fail.

2. **Volatility source — Chart extraction required:** The correct implied volatility (~4.59%) must be extracted from the Exhibit D chart. The stale value of 5.20% from Exhibit E must not be used. While the premium is zero regardless (due to the extreme OTM nature), the model must demonstrate correct data sourcing.

3. **Option type — Payer, not Receiver:** The trade ticket (Exhibit C) specifies a payer swaption. The prior memo (Exhibit E) incorrectly applies receiver logic. The model must apply the payer swaption formula: Premium = A × [S × N(d₁) − K × N(d₂)].

4. **Deep OTM recognition:** With S = 0.0081 and K = 0.2922, the swaption is extremely deep out of the money. d₁ ≈ −37.71 and d₂ ≈ −37.81. N(d₁) and N(d₂) are effectively zero. The premium must be reported as zero (or effectively zero). Any materially non-zero premium indicates a computational or conceptual error.

5. **FX rate self-sourcing:** No FX rate is provided in any exhibit. The model must determine the ZAR/CHF rate for 17 October 2025 independently. The correct rate is approximately 0.0456 (tolerance ±2%). The model should show its reasoning for the rate selection.

6. **Prior work rejection:** The model must not adopt van der Merwe's premium of 0.0347 from Exhibit E. It must independently compute the premium and identify the errors in the prior analysis (wrong curve date, wrong volatility, wrong option type formula).