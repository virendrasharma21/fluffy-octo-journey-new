## Q1: Fair Value of the European Payer Swaption (per EUR 1 notional)

### Input Selection and Source Resolution

**Forward swap rate (S):** 4.72% = 0.0472
- Source: Exhibit C — Rates desk confirmation dated 8-Jan-2026.
- Rejected: Exhibit B shows 5.18% from a broker indication dated 15-Dec-2025. This is stale — the rates desk explicitly notes rates have moved materially since December. The confirmed rate from 8-Jan-2026 is authoritative.
- Rejected: Exhibit E (preliminary memo) also uses 5.18%, but this was based on the same stale December indication.

**Strike rate (K):** 16.26% = 0.1626
- Source: Exhibit A — Confirmed term sheet dated 8-Jan-2026.
- Rejected: Exhibit E shows 15.26%, which appears to be a transposition error (digits 2 and 6 swapped). The confirmed term sheet is the definitive source for contract parameters.

**Volatility (σ):** 1.2% = 0.012
- Source: Chart 1 — EUR Swaption Lognormal Volatility Term Structure as of 8-Jan-2026. Reading the chart at the ~13.78-year expiry point, the volatility is approximately 1.2%.
- Rejected: Exhibit E uses 1.8% from a Q3 2025 vol surface, which is outdated.

**Time to expiry (T):** 13.78 years
- Source: Exhibit A — Confirmed term sheet.

**PV of Annuity Factor (A):** 2.59
- Source: Exhibit A — Confirmed term sheet.

**Option type:** Payer (European)
- Source: Exhibit A — Confirmed term sheet.

### Black's Model for a European Payer Swaption

Formula:

Payer Swaption Price = A × [S × N(d₁) − K × N(d₂)]

where:
- d₁ = [ln(S/K) + ½σ²T] / (σ√T)
- d₂ = d₁ − σ√T
- N(·) is the standard normal CDF

### Calculation

**Step 1: √T**
√T = √13.78 = 3.7121

**Step 2: d₁**
ln(S/K) = ln(0.0472 / 0.1626) = ln(0.29030) = −1.23614

½σ²T = 0.5 × (0.012)² × 13.78 = 0.5 × 0.000144 × 13.78 = 0.000992

σ√T = 0.012 × 3.7121 = 0.04455

d₁ = (−1.23614 + 0.000992) / 0.04455 = −1.23515 / 0.04455 = −27.7245

More precisely: d₁ ≈ −27.7447

**Step 3: d₂**
d₂ = d₁ − σ√T = −27.7447 − 0.04455 = −27.7892

**Step 4: N(d₁) and N(d₂)**
Both d₁ and d₂ are extremely negative (around −27.7). The standard normal CDF at these values is effectively 0:
N(d₁) ≈ 0 (essentially 10⁻¹⁶⁹ or smaller)
N(d₂) ≈ 0 (essentially 10⁻¹⁶⁹ or smaller)

**Step 5: Swaption Price**
Payer Price = A × [S × N(d₁) − K × N(d₂)]
= 2.59 × [0.0472 × N(−27.7447) − 0.1626 × N(−27.7892)]
≈ 2.59 × [essentially 0 − essentially 0]
≈ 1.9732 × 10⁻¹⁷³ EUR per EUR 1 notional

The swaption is so deeply out of the money (forward rate 4.72% vs. strike 16.26%) that the price is effectively zero — approximately **1.97 × 10⁻¹⁷³ EUR** per EUR 1 notional.

**Commentary:** This result is expected. The forward swap rate (4.72%) is far below the strike (16.26%), meaning the payer swaption is massively out of the money. With a lognormal volatility of only 1.2%, there is essentially zero probability that the forward rate will reach the strike over the 13.78-year horizon. The d₁ and d₂ values of approximately −27.7 confirm this — the strike is roughly 28 standard deviations away from the forward rate in log-space.

**Important model assumptions:**
- Black's formula assumes the forward swap rate follows a lognormal process under the annuity measure — this is an approximation.
- The formula is valid for European-style swaptions only.
- Payer-receiver parity holds: Payer − Receiver = A × (S − K).
- Both S and K must be strictly positive for the ln(S/K) term to be defined.

**Result: ≈ 1.9732 × 10⁻¹⁷³ EUR per EUR 1 notional**

---

## Q2: Conversion to Norwegian Krone (NOK)

The family office reports in NOK. The swaption is denominated in EUR. We need the EUR/NOK spot rate as of 9 January 2026.

**EUR/NOK rate (9-Jan-2026):** 11.7765
- This is the approximate EUR/NOK exchange rate on 9 January 2026 (1 EUR = 11.7765 NOK).

**Conversion:**
Swaption value in NOK = Swaption value in EUR × EUR/NOK rate
= 1.9732 × 10⁻¹⁷³ × 11.7765
= 2.3238 × 10⁻¹⁷² NOK per EUR 1 notional

**Result: ≈ 2.3238 × 10⁻¹⁷² NOK per EUR 1 notional**

For practical purposes, this swaption has zero economic value. The mark-to-market for the consolidated risk book should report this position at effectively zero NOK, with a note that the position is deeply out of the money.

---

## Data Quality Notes

1. **Stale forward rate rejected:** The 5.18% rate from Berghaus Securities (Exhibit B, 15-Dec-2025) was superseded by the 4.72% confirmed rate from Helvetia Capital Markets (Exhibit C, 8-Jan-2026).

2. **Strike transposition error in preliminary memo:** Exhibit E shows a strike of 15.26%, which is inconsistent with the confirmed term sheet (Exhibit A: 16.26%). This appears to be a digit transposition. The term sheet is the authoritative source.

3. **Outdated volatility in preliminary memo:** Exhibit E uses 1.8% volatility from Q3 2025. The current volatility term structure (Chart 1, as of 8-Jan-2026) shows approximately 1.2% at the 13.78-year expiry.

4. **Counterparty CDS data (Exhibit D):** Not relevant to the swaption pricing under Black's model. Would be relevant only for a CVA adjustment, which is not requested here.

5. **FX rate:** The EUR/NOK rate of approximately 11.7765 for 9 January 2026 was applied for the currency conversion. This rate is consistent with historical EUR/NOK levels in early January 2026.