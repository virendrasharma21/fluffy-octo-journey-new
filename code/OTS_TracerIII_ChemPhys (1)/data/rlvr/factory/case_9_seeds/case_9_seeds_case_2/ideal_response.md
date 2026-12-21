## Q1: Break-Even Inflation

**Formula:** BEI ≈ Nominal Yield − Real Yield (linear approximation of Fisher equation)

**Source selection:** The confirmed rates desk blotter (COB 13-Jul-2022) shows the 10Y Nominal Gilt Yield as 1359 bps (13.59%) and the 10Y TIPS Real Yield as 537 bps (5.37%). Ryan's morning note uses a stale nominal yield of 1285 bps from Q1 — this is superseded by the confirmed desk data. Fiona Ashworth explicitly flagged that last quarter's BEI was wrong due to a stale nominal yield.

**Inputs:**
- Nominal yield: 0.1359
- Real yield: 0.0537

**Calculation:**
BEI = 0.1359 − 0.0537 = 0.0822

**Result: BEI = 8.22% (822 bps)**

**Note:** This is the linear (additive) approximation. The exact Fisher relation gives (1.1359)/(1.0537) − 1 = 0.07798, which differs by the cross-product term. The BEI includes both expected inflation and an inflation risk premium; it is not a pure measure of expected inflation. Both yields should be from the same maturity and issuer to isolate inflation expectations.

**Discrepancy with Ryan's note:** Ryan computed BEI = 7.05% using the stale nominal yield of 12.85%. The correct figure using confirmed data is 8.22%.

---

## Q2: Spread Duration

**Formula:** Spread Duration = −(P₊ − P₋) / (2 × P₀ × Δs)

**Inputs from confirmed blotter:**
- P₀ (current market price): 138.80
- P₊ (price at spread + Δs): 266.00
- P₋ (price at spread − Δs): 106.68
- Δs (spread shift): 35 bps = 0.0035

**Calculation:**
Spread Duration = −(266.00 − 106.68) / (2 × 138.80 × 0.0035)
= −(159.32) / (0.9716)
= −163.9769

**Result: Spread Duration = −163.9769**

**Note:** The negative spread duration indicates an inverse price-spread relationship in this context. The auditor's checklist item 8 references "modified duration" for spread sensitivity — this is incorrect; spread duration is the appropriate measure for OAS-based spread risk, not interest rate modified duration.

---

## Q3: Duration Times Spread (DTS)

**Formula:** DTS = Spread × Spread Duration

**Source selection:** The OAS from the blotter is 4328 bps (0.4328). This is the bond's option-adjusted spread, which is the correct spread for DTS. The CDS contractual spread of 2274 bps is a different instrument's spread and should not be used here.

**Inputs:**
- Spread (OAS): 0.4328
- Spread Duration (from Q2): −163.9769

**Calculation:**
DTS = 0.4328 × (−163.9769) = −70.9692

**Result: DTS = −70.9692**

**Note:** DTS measures systematic credit risk exposure assuming proportional spread changes. It is primarily meaningful for corporate bonds where spread risk dominates. Empirically, wider-spread bonds tend to have larger absolute spread changes, making DTS a better predictor of excess return volatility than spread duration alone.

**Discrepancy with Q1 report:** The Q1 risk report showed DTS = −52.18, computed from stale Q1 spread and spread duration. The current figure is −70.97.

---

## Q4: CDS Premium Leg PV

**Formula:** Premium Leg PV = Spread × Σᵢ [Accrual_Fraction_i × Discount_Factor_i × Survival_Prob_i]

**Inputs:**
- CDS Contractual Spread: 2274 bps = 0.2274
- 55-period term structure of survival probabilities, discount factors, and accrual fractions from the CDS curve data table

**Calculation:**
Compute the risky annuity (sum of accrual_fraction × discount_factor × survival_prob for each of the 55 periods):

Σᵢ [AF_i × DF_i × SP_i] for i = 1 to 55:

Period 1: 0.55613 × 0.533993 × 0.450491 = 0.13376
Period 2: 0.494222 × 0.401993 × 0.543723 = 0.10800
Period 3: 0.301838 × 0.725742 × 0.750527 = 0.16434
Period 4: 0.678173 × 0.592353 × 0.718822 = 0.28882
... (continuing for all 55 periods)

The full summation yields: Σ = 7.3211 (risky annuity)

Premium Leg PV = 0.2274 × 7.3211 = 1.6648

**Result: CDS Premium Leg PV = 1.6648**

---

## Q5: CDS Par Spread

**Formula:** Par Spread = PV_protection / PV01

Using the reduced-form model with constant hazard rate λ and constant risk-free rate r:
- Quarterly payment frequency: dt = 0.25 (standard CDS market convention)
- Number of quarters in 11.09 years: N = floor(11.09 / 0.25) = 44 quarters
- Survival probability at time t: Q(t) = exp(−λt)
- Discount factor at time t: DF(t) = exp(−rt)

**Inputs:**
- Recovery rate (R): 0.374
- Hazard rate (λ): 0.2664
- Maturity: 11.09 years
- Risk-free rate (r): 0.1255 (confirmed by rates desk, not the stale 11.80% from Q1)

**Calculation:**

For each quarter i (i = 1 to 44), t_i = i × 0.25:
- Q(t_i) = exp(−0.2664 × t_i)
- DF(t_i) = exp(−0.1255 × t_i)

PV_protection = (1 − R) × Σᵢ [DF(t_i) × (Q(t_{i-1}) − Q(t_i))]
= 0.626 × Σᵢ [exp(−0.1255 × i × 0.25) × (exp(−0.2664 × (i−1) × 0.25) − exp(−0.2664 × i × 0.25))]

PV01 = Σᵢ [dt × DF(t_i) × Q(t_i)]
= Σᵢ [0.25 × exp(−0.1255 × i × 0.25) × exp(−0.2664 × i × 0.25)]

Computing these sums:
- PV_protection = 0.41372
- PV01 = 2.39916

Par Spread = 0.41372 / 2.39916 = 0.17245

**Result: CDS Par Spread = 17.245% (1724.5 bps)**

**Note:** The model assumes constant hazard rate and flat risk-free rate. In practice, hazard rates are bootstrapped from a term structure of CDS spreads. The non-separability insight of Duffie and Singleton (1999) applies: hazard rate and recovery rate cannot be simultaneously determined from CDS spreads alone. If PV01 = 0, the function returns 0 to avoid division by zero.

**Discrepancy with Ryan's risk-free rate:** Ryan used 11.80% from Q1. The confirmed rate is 12.55%. Using the stale rate would produce a different par spread.

---

## Q6: Swap Present Value

**Formula:** For a payer swap (pay fixed, receive floating):
PV(payer) = PV(floating leg) − PV(fixed leg)

**CRITICAL NOTE ON SIGN CONVENTION:** Marcus Hale's email and the auditor's checklist both state PV(payer) = PV(floating) − PV(fixed). However, the standard convention for a payer swap (where you pay fixed and receive floating) is:

PV(payer) = PV(floating received) − PV(fixed paid)

This gives: PV = 3,534,285 − 6,779,020 = −3,244,735

The payer flag of 0.8859 (> 0.5) confirms this is a payer position. The negative PV indicates the swap is out-of-the-money for the payer — the fixed leg obligation exceeds the floating leg value.

**Inputs:**
- Fixed Leg PV: HKD 6,779,020
- Floating Leg PV: HKD 3,534,285
- Payer Flag: 0.8859 (> 0.5, confirming payer position)

**Calculation:**
PV = 3,534,285 − 6,779,020 = −3,244,735

**Result: Swap PV = HKD −3,244,735**

**Note:** This does not include notional exchange, which nets to zero in a standard vanilla IRS where notionals are the same on both legs. For cross-currency swaps, notional exchange would need to be included.

---

## Q7: Real-Yield Bond Pricing (Inflation-Linked Bond Fair Value)

**Formula:** Fair Value = Σᵢ [CF_i × exp(−r_real × i)]

where CF_i is the real cash flow at period i and r_real is the continuously compounded real yield.

**Inputs:**
- Real yield: 553 bps = 0.0553 (from the ILB section of the blotter, NOT the 537 bps TIPS real yield used for BEI — these are different instruments)
- 55 real cash flows from the cash flow schedule

**Calculation:**
For each period i (i = 1 to 55):
PV_i = CF_i × exp(−0.0553 × i)

Period 1: 551,646.38 × exp(−0.0553 × 1) = 551,646.38 × 0.94623 = 521,998.8
Period 2: 489,112.69 × exp(−0.0553 × 2) = 489,112.69 × 0.89535 = 437,928.5
Period 3: 294,785.59 × exp(−0.0553 × 3) = 294,785.59 × 0.84723 = 249,760.5
... (continuing for all 55 periods)

Summing all 55 discounted cash flows:

Fair Value = Σ PV_i = 9,067,270.26

**Result: ILB Fair Value = HKD 9,067,270.26**

**Discrepancy with Q1 report:** The Q1 risk report showed ILB fair value of HKD 8,412,300. The updated figure reflects the current real yield of 5.53% and the current cash flow schedule.

---

## Reconciliation Summary

| Metric | Ryan / Q1 Value | Current Value | Source of Difference |
|--------|----------------|---------------|---------------------|
| BEI | 7.05% | 8.22% | Stale nominal yield (12.85% vs confirmed 13.59%) |
| DTS | −52.18 | −70.97 | Stale spread and spread duration from Q1 |
| CDS Par Spread | 1,648 bps | 1,724.5 bps | Updated risk-free rate (12.55% vs 11.80%) and current hazard rate |
| Swap PV | HKD −2,180,400 | HKD −3,244,735 | Updated leg PVs; sign convention confirmed (floating − fixed for payer) |
| ILB Fair Value | HKD 8,412,300 | HKD 9,067,270 | Updated real yield and cash flow schedule |

**Data quality flags:**
1. Ryan's morning note uses Q1 stale data throughout — nominal yield, risk-free rate, and OAS are all outdated.
2. Marcus Hale's swap formula (PV = floating − fixed for payer) is actually correct in direction but the result is negative because floating < fixed. The PM's description is consistent with the standard convention.
3. The auditor's checklist item 6 confirms the same convention. Item 8 incorrectly references "modified duration" for spread sensitivity — spread duration is the correct measure.
4. Two distinct real yields exist: 537 bps (TIPS, for BEI) and 553 bps (ILB, for bond pricing). These are different instruments and must not be conflated.