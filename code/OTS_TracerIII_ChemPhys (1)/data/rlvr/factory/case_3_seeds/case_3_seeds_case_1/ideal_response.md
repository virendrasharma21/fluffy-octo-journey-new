## Regulatory Capital Metrics — Sakura Pacific REIT Holdings Ltd. (Q1 2023)

---

### Q1: Countercyclical Capital Buffer (CCyB)

**Formula:** CCyB = jurisdiction_buffer_rate × RWA

**Input Selection:**
- Jurisdiction buffer rate: **0.0137** — from Attachment A, confirmed by supervisory notification dated 15-Dec-2022, effective 01-Jan-2023. Kenji's memo uses 1.50% citing the Q3 2022 gazette, but this is stale. The confirmed current rate is 1.37%.
- RWA: **965,822** (CAD thousands) — from Attachment A (the consolidated capital adequacy filing RWA, not the stressed RWA from the stress test).

**Calculation:**
CCyB = 0.0137 × 965,822 = **13,231.7614** (CAD thousands)

**Result: CAD 13,231.7614 thousand**

⚠️ **Discrepancy with Kenji's memo:** Kenji computed 14,487.33 using a CCyB rate of 1.50%. The confirmed current rate per the supervisory notification (effective 01-Jan-2023) is 1.37%, not 1.50%. The 1.50% rate appears to be from a prior period (Q3 2022) and has not been updated in his model.

---

### Q2: Stress Capital Buffer (SCB) Ratio

**Formula:** SCB = (stress_losses − regulatory_floor) / risk_weighted_assets_rwa

Note: The user and Kenji both referenced a simplified formula (stress losses / RWA) from training materials. The correct SCB computation accounts for the regulatory floor — the SCB is the ratio of (projected stress losses minus the applicable regulatory floor) to stressed RWA. The regulatory floor ensures a minimum buffer level.

**Input Selection:**
- Stress losses: **5,310,768** (CAD thousands) — from Attachment B (projected stress losses, cumulative, 9-quarter horizon).
- Regulatory floor: **1,188,468** (CAD thousands) — from Attachment B, SCB floor table, specifically the row for Sakura Pacific REIT Holdings Ltd. (not Kanto Regional Banking Corp. at 892,150 or Nikkei Trust at 1,456,780).
- Stressed RWA: **1,869,239** (CAD thousands) — from Attachment B (stressed risk-weighted assets at trough quarter). This is the stress test RWA, distinct from the 965,822 in the capital adequacy filing.

**Calculation:**
SCB = (5,310,768 − 1,188,468) / 1,869,239
SCB = 4,122,300 / 1,869,239
SCB = **2.8411** (i.e., approximately 284.11%)

**Result: 2.8411 (or 284.11% of stressed RWA)**

⚠️ **Methodology note:** The simplified formula (stress losses / RWA) referenced in the training materials omits the regulatory floor and would produce a materially different result. The correct approach subtracts the entity-specific regulatory floor from projected stress losses before dividing by stressed RWA.

---

### Q3: MREL/TLAC Ratio

**Formula:** MREL/TLAC Ratio = eligible_liabilities_and_capital / max(RWA, leverage_exposure)

The denominator is the greater of RWA and the leverage exposure measure. This ensures the ratio captures the binding constraint.

**Input Selection:**
- Eligible liabilities and capital: **1,188,468** (CAD thousands) — from Attachment A.
- RWA: **965,822** (CAD thousands) — from Attachment A.
- Leverage exposure: **5,310,768** (CAD thousands) — from Attachment A.

**Intermediate — Denominator:**
Denominator = max(965,822, 5,310,768) = **5,310,768**

**Calculation:**
MREL/TLAC Ratio = 1,188,468 / 5,310,768 = **0.2238** (i.e., approximately 22.38%)

**Result: 0.2238 (22.38%)**

⚠️ **Discrepancy with Kenji's memo:** Kenji computed the MREL ratio as 1,188,468 / 965,822 = 1.2305 (123.05%), using RWA alone as the denominator. The correct denominator is max(RWA, leverage_exposure) = 5,310,768. The leverage exposure is substantially larger than RWA, making it the binding constraint. Kenji's result of 123.05% is materially overstated; the correct ratio is 22.38%.

---

### Q4: G-SIB Surcharge-Adjusted Capital

**Formula:** G-SIB Surcharge-Adjusted Capital = base_capital × (1 + surcharge_rate)

**Input Selection:**
- Base capital: **5,310,768** (CAD thousands) — from Attachment A.
- Surcharge rate: **0.0124** — from Attachment A, per FSB annual assessment (Nov 2022), effective 01-Jan-2023. Kenji's memo uses 1.50%, which is stale.

**Calculation:**
Surcharge-adjusted capital = 5,310,768 × (1 + 0.0124)
= 5,310,768 × 1.0124
= **5,376,621.5232** (CAD thousands)

**Result: CAD 5,376,621.5232 thousand**

⚠️ **Discrepancy with Kenji's memo:** Kenji computed 5,390,430 using a surcharge rate of 1.50%. The confirmed current G-SIB surcharge rate per the FSB assessment (effective 01-Jan-2023) is 1.24%, not 1.50%. The 1.50% rate appears to be from a prior assessment cycle.

---

### Summary of Discrepancies with Kenji's Preliminary Memo

| Metric | Kenji's Value | Correct Value | Source of Error |
|---|---|---|---|
| CCyB Amount | 14,487.33 | 13,231.76 | Used stale CCyB rate (1.50% vs. confirmed 1.37%) |
| MREL/TLAC Ratio | 123.05% | 22.38% | Used RWA as denominator instead of max(RWA, leverage exposure) |
| G-SIB Surcharge Capital | 5,390,430 | 5,376,621.52 | Used stale surcharge rate (1.50% vs. confirmed 1.24%) |
| SCB Ratio | Not computed | 2.8411 | Kenji noted he hadn't completed this; the simplified formula he referenced omits the regulatory floor |

Recommendation: Update Kenji's model with the current regulatory rates from the supervisory notification (effective 01-Jan-2023) and correct the MREL/TLAC denominator to use max(RWA, leverage_exposure) per the resolution framework.