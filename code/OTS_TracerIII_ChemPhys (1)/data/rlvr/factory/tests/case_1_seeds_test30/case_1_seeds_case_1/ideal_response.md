## Question 1: Swaption Fair Value (Black's Model)

### Input Identification

From the trade confirmation (Exhibit B):
- **Option type:** Receiver swaption (right to receive fixed)
- **Forward swap rate (F):** 8.59% = 0.0859
- **Strike rate (K):** 16.61% = 0.1661
- **Time to expiry (T):** 14.31 years
- **PV of annuity (A):** 38.59

**Note on conflicting data:** The November 2021 indicative forward swap rate for the 15Y tenor was 9.12%, but the confirmed December 2021 fixing is 8.59%. I use the confirmed rate matching the trade/valuation date.

**Note on prior work (Exhibit D):** Miguel Reyes's preliminary memo contains two errors:
1. He used a volatility of 2.45% from the 10Y ATM bucket, not the correct point on the vol surface for the 14Y expiry / 15Y tenor.
2. He labeled the swaption as a **payer**, but the trade confirmation clearly states **receiver**.

These errors cascade into his premium of MXN 0.847, which is incorrect.

**Volatility extraction from chart (Exhibit C):**
Reading the broker implied volatility surface at the 14Y expiry point for the 15Y underlying swap tenor, the lognormal (Black) volatility is approximately **1.56%** (0.0156).

### Black's Model for a Receiver Swaption

For a European receiver swaption:

**Receiver Premium = A × [K × N(−d₂) − F × N(−d₁)]**

where:

**d₁ = [ln(F/K) + ½σ²T] / (σ√T)**

**d₂ = d₁ − σ√T**

### Calculation

**Step 1: √T**
√T = √14.31 = 3.7829

**Step 2: d₁**
ln(F/K) = ln(0.0859 / 0.1661) = ln(0.5171) = −0.6594

½σ²T = 0.5 × (0.0156)² × 14.31 = 0.5 × 0.00024336 × 14.31 = 0.001742

σ√T = 0.0156 × 3.7829 = 0.05901

d₁ = (−0.6594 + 0.001742) / 0.05901 = −0.6577 / 0.05901 = **−11.1445**

**Step 3: d₂**
d₂ = −11.1445 − 0.05901 = **−11.2035**

**Step 4: Cumulative normal values**
For d₁ = −11.1445 and d₂ = −11.2035, both are extremely negative:
- N(−d₁) = N(11.1445) ≈ 1.0000
- N(−d₂) = N(11.2035) ≈ 1.0000
- N(d₁) = N(−11.1445) ≈ 0.0000
- N(d₂) = N(−11.2035) ≈ 0.0000

**Step 5: Receiver premium**
Receiver Premium = A × [K × N(−d₂) − F × N(−d₁)]
= 38.59 × [0.1661 × 1.0000 − 0.0859 × 1.0000]
= 38.59 × [0.1661 − 0.0859]
= 38.59 × 0.0802
= **MXN 3.0949 per unit notional**

**Interpretation:** The receiver swaption is deep in-the-money (the strike of 16.61% is far above the forward rate of 8.59%). With d₁ and d₂ both extremely negative, N(−d₁) and N(−d₂) are essentially 1.0, so the option value converges to the intrinsic value: A × (K − F). This is consistent with the lognormal model — the probability of the forward rate exceeding the strike is negligible.

**Payer-receiver parity check:**
Payer − Receiver = A × (F − K) = 38.59 × (0.0859 − 0.1661) = 38.59 × (−0.0802) = −3.0949
This confirms the receiver is worth MXN 3.0949 more than the payer (which has near-zero value).

---

## Question 2: FX Conversion to KRW

The swaption premium is MXN 3.0949 per unit notional. The fund reports in KRW.

**FX Rate Determination:**
As of 28 December 2021, the MXN/KRW cross rate was approximately **57.485 KRW per MXN**.

(This can be derived from the USD/MXN rate of approximately 20.53 and the USD/KRW rate of approximately 1,180.2 on that date: KRW/MXN = 1,180.2 / 20.53 ≈ 57.49.)

**Conversion:**
Premium in KRW = 3.0949 × 57.485 = **KRW 177.91 per unit notional**

### Summary

| Metric | Value |
|--------|-------|
| Swaption premium (MXN) | 3.0949 |
| FX rate (KRW/MXN) | 57.485 |
| Swaption premium (KRW) | 177.91 |

### Reconciliation Against Prior Work (Exhibit D)

| Parameter | M. Reyes (Exhibit D) | Correct | Error Source |
|-----------|---------------------|---------|-------------|
| Option type | Payer | Receiver | Misread trade confirmation |
| Volatility | 2.45% | 1.56% | Used 10Y ATM bucket instead of 14Y/15Y point on vol surface |
| Premium (MXN) | 0.847 | 3.0949 | Cascading from wrong type and wrong vol |
| Premium (KRW) | Not computed | 177.91 | FX conversion omitted |
