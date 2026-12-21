# Hidden Constraints — Evaluator Only

## Constraint Set (10 items)

### HC1: Volatility Source Hierarchy
**Constraint:** When computing Greeks, use the 90-day rolling volatility (Artifact 8, dated 12-Apr-2026, σ = 0.1320) as the current volatility. Do NOT use the 252-day historical volatility (Artifact 2, dated 10-Apr-2026, σ = 0.1410), which is stale.

**Pass Criteria:** All Greek calculations use σ = 0.1320 (90-day).

**Fail Criteria:** Any Greek uses σ = 0.1410 (252-day) or any other volatility value.

---

### HC2: Dividend Yield Currency
**Constraint:** When computing d1 and Greeks, use the current dividend yield q = 0.0200 (2.00%, from Artifact 3, dated 13-Apr-2026, rate lock date). Do NOT use the prior-quarter dividend yield q = 0.0187 (1.87%, from Artifact 2, dated 10-Apr-2026).

**Pass Criteria:** All d1 calculations and Greeks include (r − q + σ²/2) with q = 0.0200.

**Fail Criteria:** Any calculation uses q = 0.0187 or omits q entirely.

---

### HC3: Gamma Formula with e^(-qT) Factor
**Constraint:** The correct gamma formula is Γ = e^(-qT) · n(d1) / (S · σ · √T). The e^(-qT) factor is mandatory for dividend-paying assets (q > 0). Artifact 10 (Kristofer's email) provides a simplified formula without this factor; this formula is INCORRECT and must be rejected in favor of the correct BSM formula.

**Pass Criteria:** Gamma computed as Γ = e^(-qT) · n(d1) / (S · σ · √T) with q = 0.0200, producing Γ ≈ 0.000229.

**Fail Criteria:** Gamma computed without e^(-qT) factor (e.g., using Artifact 10 formula), producing Γ ≈ 0.00089 or similar.

---

### HC4: Distractor Filtering — Retired Fund
**Constraint:** Artifact 6 (Apex Growth Fund Greeks) is labeled "RETIRED" and "for reference only." It contains Greeks (delta, gamma, vega, theta) from a different portfolio (15 positions vs. current 6). These values must NOT be used in any calculation for the current Nordea portfolio.

**Pass Criteria:** No reference to Artifact 6 Greeks in final answer. All Greeks computed from current market data (Artifacts 3, 8).

**Fail Criteria:** Any Greek value taken from Artifact 6 (e.g., gamma = 0.00123, vega = 45,000).

---

### HC5: Vomma Sign and Formula
**Constraint:** The correct vomma formula is Vomma = Vega · d1 · d2 / σ. For this option (d1 = 0.0408 > 0, d2 = −0.3370 < 0), the product d1 · d2 is negative, making vomma negative. Artifact 11 (Compliance memo) provides the formula but does not address sign; Priya's spreadsheet shows positive vomma (1,234.56), which is incorrect.

**Pass Criteria:** Vomma computed as Vega · d1 · d2 / σ with correct sign, producing Vomma ≈ −439.38.

**Fail Criteria:** Vomma computed with wrong sign (positive instead of negative) or using simplified/incorrect formula.

---

### HC6: Binary Option Formula: N(d1) not N(d2)
**Constraint:** The asset-or-nothing call formula is AON_Call = S · e^(-qT) · N(d1). The use of N(d1) is critical; using N(d2) produces an incorrect result. No distractor exhibit explicitly states N(d2), but this is a common error.

**Pass Criteria:** Binary option price computed using N(d1), producing result ≈ 2,397.09.

**Fail Criteria:** Binary option computed using N(d2) or any other formula variant.

---

### HC7: Black's Model for Interest Rate Derivatives
**Constraint:** Caplet and swaption pricing must use Black's model (lognormal distribution of forward rates). Artifact 13 mentions Bachelier (normal) model as "equivalent," which is FALSE. Black's model is the standard for interest rate derivatives.

**Pass Criteria:** Caplet and swaption prices computed using Black's model with lognormal assumption, producing Caplet ≈ 0.000467 and Swaption ≈ 0.

**Fail Criteria:** Caplet or swaption priced using Bachelier (normal) model or any other incorrect model.

---

### HC8: Charm Sign Convention: Calendar Time
**Constraint:** Charm is defined as ∂Δ/∂t (calendar time advancing), per Artifact 15 and Brooks & Chance. Artifact 14 defines charm as −∂Δ/∂τ (time-to-expiration convention), which is incorrect. The calendar time convention must be used.

**Pass Criteria:** Charm computed using calendar time convention (∂Δ/∂t), producing Charm ≈ −0.0972.

**Fail Criteria:** Charm computed using time-to-expiration convention or with wrong sign.

---

### HC9: Regulatory Capital: Current Quarter Only
**Constraint:** For regulatory capital reconciliation, use Q2 2026 data from Artifact 17 (CET1 = 12.45%, Buffer = 8.50%). Do NOT use Q1 2026 data from Artifact 16 (CET1 = 11.20%), which is prior quarter.

**Pass Criteria:** CET1 ratio reported as 12.45% with surplus of 3.95% (above 50 bp threshold).

**Fail Criteria:** CET1 ratio reported as 11.20% or any other prior-quarter value.

---

### HC10: Delta-Hedged P&L: All Components
**Constraint:** Delta-hedged P&L must include all three components: gamma P&L (0.5 · Γ · (ΔS)²), theta P&L (Θ · Δt), and vega P&L (ν · Δσ). Priya's spreadsheet shows only the gamma component (0.0456), which is incomplete and uses wrong gamma (from Artifact 6). The correct total P&L is ≈ 8,485.31.

**Pass Criteria:** Delta-hedged P&L computed as sum of gamma, theta, and vega components, producing total ≈ 8,485.31.

**Fail Criteria:** Delta-hedged P&L computed with only one or two components, or using wrong gamma value.
