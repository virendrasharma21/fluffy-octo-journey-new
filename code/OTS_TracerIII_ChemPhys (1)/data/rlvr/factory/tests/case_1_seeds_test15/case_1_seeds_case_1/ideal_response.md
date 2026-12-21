## Q1: Input Extraction and Source Resolution

**(a) Forward swap rate (S)**
Value: **21.28%** (0.2128)
Source: Exhibit B — Desk mid forward swap rate for the 10Y tenor, calibrated 10-May-2026.

**(b) Strike rate (K)**
Value: **23.08%** (0.2308)
Source: Exhibit C — Trade confirmation, fixed rate (strike) on the receiver swaption.

**(c) Swaption implied volatility (σ)**
Value: **3.82%** (0.0382)
Source: Exhibit B — Desk-calibrated volatility for the 10Y×10Y tenor, dated 10-May-2026.

**Conflict resolution:** Attachment E (broker quote from Ana Ribeiro, dated 8-May-2026) shows 4.15% for the 10Y×10Y. However, Exhibit B explicitly notes that the 8-May broker mids are shown "for reference only" and "have not been updated for Monday's rate moves." The desk calibration from 10-May-2026 (3.82%) is the current, authoritative value. Marcos used the stale 4.15% — this is incorrect.

**(d) Time to expiry (T)**
Value: **10.71 years**
Source: Exhibit D — Swaption lifecycle data, ACT/365 convention.

**(e) PV annuity factor (A)**
Value: **14.28**
Source: Exhibit A — Chart 1 (10-May-2026 curve build), labeled data point at the 10Y tenor.

**Conflict resolution:** The table below the chart in Exhibit A shows a prior curve build (8-May-2026) value of 13.95 for the 10Y tenor. This is explicitly marked as "Prior build — superseded" and the note states the 10-May build "incorporates the Monday rate moves and is the current production curve." The correct value is 14.28 from the chart. Marcos used the stale 13.95.

**(f) Option type**
Value: **Receiver swaption (European)**
Source: Exhibit C — Trade confirmation clearly states "Receiver Swaption (European)." Solaris has the right to receive fixed at 23.08% and pay CDI floating.

**Conflict resolution:** Marcos priced this as a payer swaption (Attachment F), claiming "the payoff structure is symmetric near ATM." This is incorrect — payer and receiver swaptions have different payoff structures, and the trade is not ATM (forward 21.28% vs. strike 23.08%, a difference of 180bp). The trade confirmation governs.

---

## Q2: Black's Model — Receiver Swaption Pricing

**Formula (Receiver Swaption):**

P_receiver = A × [K × N(−d₂) − S × N(−d₁)]

where:

d₁ = [ln(S/K) + ½σ²T] / (σ√T)

d₂ = d₁ − σ√T

**Inputs:**
- S = 0.2128 (forward swap rate)
- K = 0.2308 (strike rate)
- σ = 0.0382 (lognormal volatility)
- T = 10.71 years (time to expiry)
- A = 14.28 (PV annuity factor)

**Step 1: Compute σ√T**

σ√T = 0.0382 × √10.71 = 0.0382 × 3.27261 = 0.12501

**Step 2: Compute d₁**

ln(S/K) = ln(0.2128 / 0.2308) = ln(0.92200) = −0.08124

½σ²T = 0.5 × (0.0382)² × 10.71 = 0.5 × 0.001459 × 10.71 = 0.007814

d₁ = (−0.08124 + 0.007814) / 0.12501 = −0.073426 / 0.12501 = −0.58737

**Step 3: Compute d₂**

d₂ = d₁ − σ√T = −0.58737 − 0.12501 = −0.71238

**Step 4: Cumulative normal values**

N(−d₁) = N(0.58737) = 0.72152

N(−d₂) = N(0.71238) = 0.76191

(Using standard normal CDF tables / computation)

**Step 5: Compute receiver swaption price**

P_receiver = A × [K × N(−d₂) − S × N(−d₁)]

P_receiver = 14.28 × [0.2308 × 0.76191 − 0.2128 × 0.72152]

P_receiver = 14.28 × [0.17585 − 0.15354]

P_receiver = 14.28 × 0.02231

P_receiver = **0.3185** (per unit of notional)

**Result: Receiver swaption price = 0.3185 per unit of notional (approximately 0.3185 or 31.85 cents per BRL of notional).**

**Notes:**
- Both swap_rate (0.2128) and strike_rate (0.2308) are strictly positive, so ln(S/K) is well-defined under the lognormal (Black) model.
- Black's model assumes the forward swap rate follows a lognormal process under the annuity measure — this is the standard market convention for European swaptions.
- This formula applies to European-style swaptions only. The trade confirmation confirms European exercise.
- Payer-receiver parity check: Payer − Receiver = A × (S − K) = 14.28 × (0.2128 − 0.2308) = 14.28 × (−0.0180) = −0.2570. This means Payer = Receiver − 0.2570 = 0.3185 − 0.2570 = 0.0615, which is consistent with the forward being below the strike (payer is OTM, receiver is ITM).

---

## Q3: Reconciliation Against Marcos's Preliminary Pricing

Marcos's price: **0.0642** (Attachment F)
My price: **0.3185**

**Discrepancy sources:**

| Error | Marcos's Input | Correct Input | Impact |
|---|---|---|---|
| **1. Wrong option type** | Priced as **payer** swaption | Should be **receiver** swaption per trade confirmation (Exhibit C) | Major — payer and receiver have fundamentally different payoffs. With S < K, the receiver is ITM and the payer is OTM, so the payer price is much lower. |
| **2. Stale volatility** | Used **4.15%** from broker quote (8-May-2026, Attachment E) | Should use **3.82%** from desk calibration (10-May-2026, Exhibit B) | Moderate — using a higher vol inflates the option price, partially offsetting the payer/receiver error. |
| **3. Stale annuity factor** | Used **13.95** from prior curve build (8-May-2026) | Should use **14.28** from current curve build (10-May-2026, Chart 1 in Exhibit A) | Moderate — lower annuity factor scales down the entire price. |

**Summary:** Marcos made three errors: (1) he applied the payer swaption formula instead of the receiver formula — this is the dominant error since the forward (21.28%) is below the strike (23.08%), making the receiver ITM and the payer OTM; (2) he used a stale broker volatility quote instead of the current desk calibration; and (3) he used a superseded annuity factor from the prior curve build. His claim that "the payoff structure is symmetric near ATM" is incorrect — the trade is approximately 180bp out-of-the-money for a payer (or equivalently, 180bp in-the-money for a receiver), which is a material difference.

The correct receiver swaption price is **0.3185 per unit of notional**, approximately 5× Marcos's preliminary figure.