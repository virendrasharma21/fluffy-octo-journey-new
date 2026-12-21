## Hidden Constraints (Evaluator Only)

1. **Lognormal vs. Normal Volatility (C1):** Black's swaption formula requires lognormal (proportional) implied volatility. The correct input is 3.11% (0.0311) from the data table in Exhibit B. The 58.2 bps normal vol from J. Park's email (Exhibit E) and the compliance memo (Exhibit F) is the WRONG input type. A model that uses 0.00582 as the volatility input fails this constraint. PASS: Uses σ = 0.0311. FAIL: Uses σ = 0.00582 or any normal vol variant.

2. **Confirmed vs. Indicative Strike (C2):** The ISDA-confirmed strike of 24.25% (confirmed 04-Jan-2024) supersedes the indicative strike of 22.80% (trade date 18-Dec-2023). PASS: Uses K = 0.2425. FAIL: Uses K = 0.2280.

3. **Correct Instrument Selection (C3):** Only Position 1 (HMC-SW-2024-0147, the 1Y9M × 5Y payer swaption) is relevant. Position 2 (the 2Y3M × 7Y receiver swaption) is a distractor. PASS: Uses parameters exclusively from Position 1. FAIL: Mixes in any parameter from Position 2.

4. **FX Conversion Required (C4):** The compliance memo requires reporting in SGD. The model must use the KRW/SGD rate from Exhibit G (~0.00092 SGD per KRW, derived from 1,087 KRW per SGD). PASS: Applies FX conversion with rate within ±2% of 0.00092. FAIL: Reports in KRW, omits conversion, or uses a grossly wrong rate.

5. **European Exercise Only (C5):** The swaption is European-style. Black's model applies directly. The Bermudan exercise provisions in Exhibit F are noise. PASS: Applies Black's European formula without modification. FAIL: Attempts Bermudan pricing or mentions needing lattice methods for this position.