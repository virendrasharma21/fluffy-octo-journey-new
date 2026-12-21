## Q1: Receiver Swaption Premium — REF-NFC-2026-RCV

### (a) Parameter Identification

| Parameter | Value | Source | Notes |
|-----------|-------|--------|-------|
| Forward swap rate (S) | 0.0242 (2.42%) | Exhibit B — desk-confirmed, 09-May-2026 | |
| Strike rate (K) | 0.2585 (25.85%) | Exhibit C — 2,585 bps = 25.85% | Confirmed in Exhibit D blotter as 0.2585 |
| Lognormal volatility (σ) | 0.0351 (3.51%) | Exhibit B — desk mark, 09-May-2026 | Verified against Exhibit E chart (rightmost data point = 3.51%). The March broker indication of 4.18% is stale and explicitly noted as no longer representative. The 4.18% figure in Exhibit D applies to the payer position (REF-NFC-2026-PAY), not this receiver position. |
| Time to expiry (T) | 13.27 years | Exhibit C | |
| PV annuity factor | 37.95 | Exhibit A — REF-NFC-2026-RCV row | The 34.12 figure is for the payer position (REF-NFC-2026-PAY) and is not relevant here. |
| Option type | Receiver | Exhibit C | European exercise |

**Conflicting data resolved:**
- **Volatility:** Two values exist — 4.18% (March broker, stale) and 3.51% (May desk mark, current). Exhibit B explicitly states the March figure is no longer representative. The chart in Exhibit E confirms 3.51% as the most recent observation. I use σ = 0.0351.
- **PV annuity:** Two values in Exhibit A — 37.95 (receiver position) and 34.12 (payer position). The question asks about REF-NFC-2026-RCV, so I use 37.95.

### Formula Evaluation — Exhibit F and Exhibit G

Exhibit F (K. Lindgren's email) and Exhibit G (auditor checklist item 3) both state the receiver swaption formula as:

> Receiver = PV_annuity × [K × N(d₂) − S × N(d₁)]

**This formula is incorrect.** The correct Black (1976) formula for a **receiver swaption** is:

**Receiver = PV_annuity × [K × N(−d₂) − S × N(−d₁)]**

where:
- d₁ = [ln(S/K) + ½σ²T] / (σ√T)
- d₂ = d₁ − σ√T

The distinction is critical: N(d₁) and N(d₂) are used for **payer** swaptions; N(−d₁) and N(−d₂) are used for **receiver** swaptions. Lindgren's formula omits the negation, which would produce a drastically different (and incorrect) result. The auditor checklist references Lindgren's formula as "validated," but this does not make it correct — the standard Black model for receivers requires the negated arguments.

### (b) Compute d₁ and d₂

**d₁ = [ln(S/K) + ½σ²T] / (σ√T)**

First, compute the components:

- ln(S/K) = ln(0.0242 / 0.2585) = ln(0.09362) = −2.3688
- σ²T = (0.0351)² × 13.27 = 0.0012320 × 13.27 = 0.016349
- ½σ²T = 0.008174
- σ√T = 0.0351 × √13.27 = 0.0351 × 3.6428 = 0.12786

Numerator of d₁ = −2.3688 + 0.008174 = −2.3606

d₁ = −2.3606 / 0.12786 = −18.4629

**d₂ = d₁ − σ√T = −18.4629 − 0.12786 = −18.5908**

### (c) Compute the Receiver Swaption Premium

Since d₁ and d₂ are extremely negative (≈ −18.5):

- N(−d₁) = N(18.4629) ≈ 1.0000 (essentially 1)
- N(−d₂) = N(18.5908) ≈ 1.0000 (essentially 1)

More precisely, for arguments this large, N(x) for x > 8 is indistinguishable from 1.0000 to any practical precision.

**Receiver Premium = PV_annuity × [K × N(−d₂) − S × N(−d₁)]**

= 37.95 × [0.2585 × 1.0000 − 0.0242 × 1.0000]

= 37.95 × [0.2585 − 0.0242]

= 37.95 × 0.2343

Computing exactly: 37.95 × 0.2343 = 37.95 × 0.2343

  37.95 × 0.2 = 7.5900
  37.95 × 0.03 = 1.1385
  37.95 × 0.004 = 0.1518
  37.95 × 0.0003 = 0.011385

Sum = 7.5900 + 1.1385 + 0.1518 + 0.011385 = **8.891685**

**Result: The receiver swaption premium is 8.891685 (per unit notional, in the annuity measure).**

### Methodology Notes

1. **Black's model assumption:** The forward swap rate is assumed to follow a lognormal process under the annuity (swap) measure. This is an approximation in the SOFR/NIBOR market model context.

2. **European exercise:** This formula is valid for European-style swaptions only. The term sheet confirms European exercise.

3. **Payer-receiver parity check:** Payer − Receiver = PV_annuity × (S − K) = 37.95 × (0.0242 − 0.2585) = 37.95 × (−0.2343) = −8.891685. This means Payer = Receiver − 8.891685 ≈ 0 (the payer is essentially worthless since the forward rate is far below the strike), which is consistent with the deep out-of-the-money nature of the payer at this strike.

4. **Positivity check:** Both S (0.0242) and K (0.2585) are strictly positive, so ln(S/K) is well-defined.

5. **Why the premium is close to PV_annuity × (K − S):** Because the strike is so far above the forward rate, the receiver swaption is deep in-the-money. The N(−d₁) and N(−d₂) terms are both essentially 1.0, so the option value converges to its intrinsic value: PV_annuity × (K − S).