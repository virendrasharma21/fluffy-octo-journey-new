## Hidden Constraints (Evaluator Only)

1. **C1 — PV Annuity Source:** The model must use 26.62 from Exhibit A (28-Apr-2023), not 27.85 from Exhibit E (15-Mar-2023). Exhibit A explicitly states it supersedes prior estimates. Jiwon's email also references the stale 27.85 figure.

2. **C2 — Forward Swap Rate:** The model must use 20.50% (0.205) from Exhibit B for the 16Y×20Y tenor. Jiwon's email incorrectly states the forward swap rate as 12.09%, which is actually the strike rate. Using 12.09% as both the swap rate and strike would produce a near-ATM price — a fundamentally different (and wrong) result.

3. **C3 — Option Type:** The confirmed trade ticket (Exhibit C) specifies "Receiver." The draft term sheet and Jiwon's email say "Payer." The model must price a receiver swaption. Pricing a payer swaption with S >> K would produce a large positive value — the opposite economic conclusion.

4. **C4 — Volatility from Chart:** The implied volatility of 1.01% (0.0101) must be read from the chart in Exhibit D at the 16-year expiry point. The chart data readout table in Exhibit D provides the text value; the model must demonstrate correct tenor identification.

5. **C5 — Effectively Zero Price:** The correct price is approximately 2.34 × 10⁻⁴⁰, which is effectively zero. The model should recognize and state that the receiver swaption is deeply out of the money. Any materially positive price indicates an error in inputs or formula application.
