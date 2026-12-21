## Q1: Stress Loss on the Trading Book Portfolio

**Formula:** Stress Loss = Current Portfolio Value − Stressed Portfolio Value

**Input identification:**

The confirmed Q2 2025 portfolio valuations are in Exhibit A (Risk Analytics Division, as of 30-Jun-2025, confirmed by IPV team on 02-Jul-2025). Marcus Reeves's preliminary memo (Exhibit C) uses a Q1 2025 internal model run value of $3,218,400 thousands for the current portfolio — this is stale. The confirmed Q2 figure is $3,041,649 thousands.

The stressed portfolio value is $5,057,027 thousands (same in both Exhibit A and Exhibit C, as the Fed scenario parameters are applied to the same position set).

**Inputs from Exhibit A:**
- Current portfolio value: $3,041,649 thousands
- Stressed portfolio value: $5,057,027 thousands

**Calculation:**
Stress Loss = $3,041,649 − $5,057,027 = −$2,015,378 thousands

**Result: −$2,015,378 thousands**

**Note:** The negative stress loss indicates that the portfolio value actually *increases* under the severely adverse scenario. This is an unusual but not impossible result — it can occur when a portfolio has significant short positions, hedges, or fixed-income holdings that appreciate under the stress scenario's interest rate path (e.g., a sharp rate decline in the severely adverse scenario causing bond prices to rise). In standard stress testing frameworks (Basel III, CCAR/DFAST), stress scenarios are designed to be adverse, so a positive stress loss (i.e., a decline in value) is the typical expectation. The negative result here warrants further investigation but is mathematically correct given the confirmed valuations.

---

## Q2: Stress Capital Buffer (SCB) Ratio

**Formula:** SCB = max(Projected Stress Losses, Regulatory Floor) / Risk-Weighted Assets

The SCB framework requires comparing the projected stress losses against a regulatory floor, and using the greater of the two. This is a critical step that Marcus Reeves's preliminary analysis omitted.

**Input identification:**

- **Projected stress losses (firm-wide):** $5,690,239 thousands (from Exhibit A — this is the firm-wide figure submitted to the Fed, not the trading book stress loss computed in Q1)
- **Regulatory floor (current cycle):** $6,558,011 thousands (from Exhibit B — the Fed's DFAST 2025 notification letter). This is an institution-specific elevated floor imposed by the Fed due to Ridgeline's supervisory assessment, substantially exceeding the standard 2.5%-of-RWA floor. Note: Exhibit D references a prior-cycle floor of $4,838,000 thousands from DFAST 2024 — this is stale and must not be used.
- **Risk-weighted assets (Q2 2025):** From the data table in Exhibit F, the Q2 2025 RWA is $6,454,869 thousands. Marcus's memo uses $6,312,000 thousands, which is the Q1 2025 figure.

**Calculation:**

Step 1 — Apply the floor comparison:
max($5,690,239, $6,558,011) = $6,558,011 thousands

The regulatory floor exceeds the projected stress losses, so the floor governs.

Step 2 — Compute the SCB ratio:
SCB = $6,558,011 / $6,454,869 = **1.015979** (approximately 101.60%)

**Result: SCB ratio = 1.0160 (101.60%)**

**Note:** This SCB ratio is added to the bank's minimum CET1 requirement of 4.5% (and any applicable G-SIB surcharge, though Ridgeline is not a G-SIB per Exhibit D) to determine the total CET1 requirement. An SCB of ~101.6% is extraordinarily high and reflects the institution-specific elevated regulatory floor imposed by the Fed due to Ridgeline's supervisory concerns (model risk and concentration risk from rapid trading book expansion). Under normal circumstances, the standard 2.5%-of-RWA floor would produce a much lower SCB, but the Fed's institution-specific floor of $6,558,011 thousands — which is approximately 101.6% of RWA — drives this result. This elevated floor effectively requires Ridgeline to hold CET1 capital of approximately 106.1% of RWA (4.5% minimum + 101.6% SCB), signaling severe capital stress and likely triggering immediate distribution restrictions and remediation requirements. The board should scrutinize the underlying assumptions and engage with the Fed on the supervisory assessment driving this floor.

---

## Q3: Reconciliation Against Marcus Reeves's Preliminary Analysis

### Discrepancy 1: Current Portfolio Value
- **Marcus's value:** $3,218,400 thousands (Q1 2025 internal model run)
- **Correct value:** $3,041,649 thousands (Q2 2025, confirmed by IPV team)
- **Source of difference:** Marcus used a stale Q1 2025 figure because the Q2 confirmed valuations were not yet available when he prepared his analysis over the weekend. The Q2 figure is $176,751 thousands lower.
- **Impact on stress loss:** Marcus computed stress loss as −$1,838,627 thousands; the correct figure is −$2,015,378 thousands (a difference of $176,751 thousands).

### Discrepancy 2: Risk-Weighted Assets
- **Marcus's value:** $6,312,000 thousands (Q1 2025 quarterly filing)
- **Correct value:** $6,454,869 thousands (Q2 2025, from the data table in Exhibit F)
- **Source of difference:** Marcus used the Q1 2025 RWA from the prior quarterly filing. The Q2 2025 RWA increased by approximately $142,869 thousands, reflecting growth in risk exposures during the quarter.

### Discrepancy 3: SCB Formula — Omission of Regulatory Floor
- **Marcus's approach:** SCB = Projected Stress Losses / RWA = $5,690,239 / $6,312,000 = 0.9015 (90.15%)
- **Correct approach:** SCB = max(Projected Stress Losses, Regulatory Floor) / RWA = max($5,690,239, $6,558,011) / $6,454,869 = 1.0160 (101.60%)
- **Source of difference:** Marcus omitted the regulatory floor comparison entirely. Under the Fed's SCB framework, the SCB is the *greater* of the projected stress losses and the regulatory floor, divided by RWA. The institution-specific regulatory floor ($6,558,011 thousands) exceeds the projected stress losses ($5,690,239 thousands), so the floor governs. Additionally, Marcus used the prior-cycle floor context from the compliance memo rather than the current-cycle elevated floor from the Fed's notification letter.
- **Impact:** Marcus's SCB of 0.9015 understates the correct SCB of 1.0160 by approximately 11.45 percentage points.

### Summary of Data Source Decisions
| Input | Source Used | Reason |
|---|---|---|
| Current portfolio value | Exhibit A ($3,041,649 thousands) | Confirmed Q2 2025 valuation, reconciled to GL, verified by IPV |
| Stressed portfolio value | Exhibit A ($5,057,027 thousands) | Same confirmed source; consistent across Exhibits A and C |
| Projected stress losses | Exhibit A ($5,690,239 thousands) | Firm-wide figure submitted to Fed; consistent across Exhibits A and C |
| Regulatory floor | Exhibit B ($6,558,011 thousands) | Current-cycle Fed notification letter; institution-specific elevated floor; Exhibit D references prior cycle |
| Risk-weighted assets | Exhibit F data table ($6,454,869 thousands) | Q2 2025 value from the data table accompanying the quarterly RWA chart; Exhibit C uses stale Q1 figure |