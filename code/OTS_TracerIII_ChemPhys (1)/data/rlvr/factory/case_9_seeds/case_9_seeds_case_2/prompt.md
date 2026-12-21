# Harrowgate Capital Partners LLP — Fixed Income & Credit Desk Risk Update

You are the senior desk analyst at Harrowgate Capital Partners, a UK-based private equity firm with a significant fixed income and credit derivatives book. It is 14 July 2022. The head of risk, Fiona Ashworth, has requested an updated risk book covering the inflation-linked portfolio, credit spread exposure, CDS positions, the interest rate swap book, and the real-yield bond sleeve. All figures are reported in HKD. Deliverables are due by 16:00 BST for the weekly risk committee.

---

## Position Blotter — COB 13-Jul-2022 (Confirmed by Rates Desk)


╔═══════════════════════════════════════════════════════════════════════════════════╗
║  HARROWGATE CAPITAL PARTNERS — FIXED INCOME & CREDIT DESK                       ║
║  Position Blotter — As of COB 13-Jul-2022                                       ║
║  Confirmed by: A. Whitfield, Rates Trading                                      ║
╠═══════════════════════════════════════════════════════════════════════════════════╣
║                                                                                 ║
║  SECTION A: INFLATION-LINKED PORTFOLIO                                          ║
║  ─────────────────────────────────────                                          ║
║  10Y Nominal Gilt Yield:                    1359 bps                            ║
║  10Y TIPS Real Yield:                       537 bps                             ║
║                                                                                 ║
║  SECTION B: CREDIT SPREAD RISK — BOND POSITION (Meridian Holdings Sr. Note)     ║
║  ─────────────────────────────────────                                          ║
║  Current Market Price (P₀):                 138.80                              ║
║  Price at Spread + Δs (P₊):                266.00                              ║
║  Price at Spread − Δs (P₋):                106.68                              ║
║  Spread Shift (Δs):                         35 bps                             ║
║  Option-Adjusted Spread (OAS):              4328 bps                            ║
║                                                                                 ║
║  SECTION C: CDS POSITION — MERIDIAN HOLDINGS                                    ║
║  ─────────────────────────────────────                                          ║
║  CDS Contractual Spread:                    2274 bps                            ║
║  Recovery Rate (desk calibration):          37.40%                              ║
║  Hazard Rate (constant, annualized):        26.64%                              ║
║  CDS Maturity:                              11.09 years                         ║
║  Risk-Free Rate (cc, per rates desk):       1255 bps                            ║
║                                                                                 ║
║  SECTION D: INTEREST RATE SWAP — 7Y VANILLA IRS                                 ║
║  ─────────────────────────────────────                                          ║
║  Fixed Leg PV:                              HKD 6,779,020                       ║
║  Floating Leg PV:                           HKD 3,534,285                       ║
║  Payer Flag (probability-weighted):         0.8859                              ║
║                                                                                 ║
║  SECTION E: INFLATION-LINKED BOND — REAL YIELD PRICING                          ║
║  ─────────────────────────────────────                                          ║
║  Real Yield (ILB, cc):                      553 bps                             ║
║  Cash flow schedule:                        See Exhibit 5                       ║
║                                                                                 ║
║  NOTE: All rates in basis points unless otherwise stated.                       ║
║  Confirmed by A. Whitfield, Rates Trading, 13-Jul-2022 18:15 BST.              ║
╚═══════════════════════════════════════════════════════════════════════════════════╝


---

## Ryan's Pre-Market Morning Note — 14-Jul-2022 07:15

> **From:** Ryan Cheung, Junior Desk Analyst
> **To:** FI & Credit Desk
> **Date:** 14-Jul-2022 07:15 BST
> **Subject:** Morning risk summary — key rates and positions
>
> Morning all,
>
> Quick summary of where we stand heading into today:
>
> - **10Y Nominal Gilt Yield:** 1285 bps — this is the number I've been tracking from our Q1 package and it hasn't moved much. I've used it in my preliminary BEI estimate below.
> - **Risk-free rate:** 1180 bps — same source, should be fine for the CDS work.
> - **Preliminary BEI:** 7.05% (using 12.85% nominal minus 5.37% real from TIPS)
> - **Preliminary DTS:** −52.18 (from Q1 spread duration and Q1 OAS)
>
> I've attached the Q1 risk report for reference — the metrics there should be close to current. Happy to update if the rates desk has newer confirms.
>
> Cheers,
> Ryan

---

## CDS Curve Data — Meridian Holdings (55 Quarterly Periods)

The following table provides the term structure data for the Meridian Holdings CDS position. Each row corresponds to one quarterly payment period.

| Period | Survival Prob | Discount Factor | Accrual Fraction |
|--------|--------------|-----------------|------------------|
| 1 | 0.450491 | 0.533993 | 0.55613 |
| 2 | 0.543723 | 0.401993 | 0.494222 |
| 3 | 0.750527 | 0.725742 | 0.301838 |
| 4 | 0.718822 | 0.592353 | 0.678173 |
| 5 | 0.523458 | 0.483774 | 0.485135 |
| 6 | 0.369009 | 0.48638 | 0.705746 |
| 7 | 0.622626 | 0.644596 | 0.585527 |
| 8 | 0.210938 | 0.65747 | 0.444171 |
| 9 | 0.749725 | 0.547176 | 0.54912 |
| 10 | 0.331188 | 0.663018 | 0.622533 |
| 11 | 0.586217 | 0.376877 | 0.389613 |
| 12 | 0.417166 | 0.257181 | 0.470471 |
| 13 | 0.449362 | 0.548613 | 0.831045 |
| 14 | 0.459399 | 0.81326 | 0.634588 |
| 15 | 0.61659 | 0.64184 | 0.708233 |
| 16 | 0.619289 | 0.701659 | 0.495511 |
| 17 | 0.34318 | 0.433814 | 0.485672 |
| 18 | 0.404 | 0.52372 | 0.588792 |
| 19 | 0.435054 | 0.681773 | 0.707979 |
| 20 | 0.586587 | 0.688232 | 0.516035 |
| 21 | 0.736155 | 0.719457 | 0.316015 |
| 22 | 0.288726 | 0.371707 | 0.43716 |
| 23 | 0.662161 | 0.618302 | 0.482475 |
| 24 | 0.585995 | 0.305234 | 0.66045 |
| 25 | 0.491447 | 0.413268 | 0.402811 |
| 26 | 0.638489 | 0.536202 | 0.303849 |
| 27 | 0.449787 | 0.186696 | 0.553806 |
| 28 | 0.438501 | 0.553676 | 0.743074 |
| 29 | 0.398233 | 0.560332 | 0.38107 |
| 30 | 0.097747 | 0.745427 | 0.476016 |
| 31 | 0.509012 | 0.357485 | 0.447037 |
| 32 | 0.582791 | 0.465206 | 0.664493 |
| 33 | 0.426744 | 0.317817 | 0.436499 |
| 34 | 0.519936 | 0.514653 | 0.628713 |
| 35 | 0.649373 | 0.393315 | 0.186574 |
| 36 | 0.443498 | 0.265925 | 0.31075 |
| 37 | 0.424523 | 0.533344 | 0.71224 |
| 38 | 0.296486 | 0.443823 | 0.413009 |
| 39 | 0.088372 | 0.383104 | 0.672867 |
| 40 | 0.598485 | 0.401749 | 0.427624 |
| 41 | 0.700048 | 0.596974 | 0.590853 |
| 42 | 0.549354 | 0.417813 | 0.634733 |
| 43 | 0.558787 | 0.420648 | 0.347572 |
| 44 | 0.658152 | 0.300694 | 0.629454 |
| 45 | 0.463989 | 0.559927 | 0.539028 |
| 46 | 0.415517 | 0.502774 | 0.690308 |
| 47 | 0.585193 | 0.551663 | 0.393923 |
| 48 | 0.46127 | 0.534369 | 0.720881 |
| 49 | 0.522455 | 0.654727 | 0.690185 |
| 50 | 0.398769 | 0.603044 | 0.336255 |
| 51 | 0.405635 | 0.700977 | 0.315559 |
| 52 | 0.305412 | 0.69646 | 0.376642 |
| 53 | 0.577646 | 0.681529 | 0.621491 |
| 54 | 0.269964 | 0.539942 | 0.425135 |
| 55 | 0.466176 | 0.349847 | 0.431251 |

---

## Inflation-Linked Bond — Real Cash Flow Schedule (55 Periods)

The following table provides the projected real cash flows (in HKD) for the inflation-linked bond position, along with the real yield used for discounting.

**Real Yield (ILB, continuously compounded): 553 bps**

| Period | Real Cash Flow (HKD) |
|--------|---------------------|
| 1 | 551,646.382463 |
| 2 | 489,112.686077 |
| 3 | 294,785.589832 |
| 4 | 674,922.425794 |
| 5 | 479,933.848083 |
| 6 | 702,774.086971 |
| 7 | 581,340.254795 |
| 8 | 438,556.846951 |
| 9 | 544,565.976995 |
| 10 | 618,719.921113 |
| 11 | 383,447.484798 |
| 12 | 465,122.113404 |
| 13 | 829,338.103315 |
| 14 | 630,897.462892 |
| 15 | 705,286.160153 |
| 16 | 490,415.29463 |
| 17 | 480,476.75666 |
| 18 | 584,638.57628 |
| 19 | 705,029.265657 |
| 20 | 511,146.10472 |
| 21 | 309,106.437772 |
| 22 | 431,474.794355 |
| 23 | 477,247.806081 |
| 24 | 657,020.603713 |
| 25 | 396,778.702932 |
| 26 | 296,817.030491 |
| 27 | 549,299.077758 |
| 28 | 740,478.578822 |
| 29 | 374,818.572887 |
| 30 | 470,723.512063 |
| 31 | 441,451.412719 |
| 32 | 661,103.58083 |
| 33 | 430,807.024337 |
| 34 | 624,962.481827 |
| 35 | 178,357.975112 |
| 36 | 303,787.656613 |
| 37 | 709,333.375326 |
| 38 | 407,080.215032 |
| 39 | 669,562.489257 |
| 40 | 421,841.991134 |
| 41 | 586,720.611231 |
| 42 | 631,043.922724 |
| 43 | 340,981.371647 |
| 44 | 625,711.479676 |
| 45 | 534,371.96961 |
| 46 | 687,179.487493 |
| 47 | 387,801.081602 |
| 48 | 718,061.887948 |
| 49 | 687,055.629556 |
| 50 | 329,550.590142 |
| 51 | 308,645.647282 |
| 52 | 370,345.546869 |
| 53 | 617,667.238473 |
| 54 | 419,328.128681 |
| 55 | 425,506.034236 |

---

## Q1 2022 Risk Report — Pre-Computed Metrics (For Reference)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  HARROWGATE CAPITAL — Q1 2022 RISK METRICS                                  ║
║  Reporting Date: 31-Mar-2022                                                ║
║  Prepared by: Ryan Cheung                                                   ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Break-Even Inflation:            7.05%                                     ║
║  Duration Times Spread (DTS):     −52.18                                    ║
║  CDS Par Spread (Meridian):       1,648 bps                                ║
║  Swap PV (7Y IRS):                HKD −2,180,400                            ║
║  ILB Fair Value:                  HKD 8,412,300                             ║
║                                                                             ║
║  Inputs used:                                                               ║
║    Nominal yield: 1285 bps                                                  ║
║    Risk-free rate: 1180 bps                                                 ║
║    OAS: 3,850 bps                                                           ║
║                                                                             ║
║  NOTE: Metrics as of Q1 close. Rates and spreads may have shifted.          ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

## Email from Marcus Hale, Senior Portfolio Manager — 14-Jul-2022 08:30

> **From:** Marcus Hale, Senior PM
> **To:** FI & Credit Desk
> **Date:** 14-Jul-2022 08:30 BST
> **Subject:** Swap book valuation — quick note
>
> Team,
>
> For the weekly risk book, remember that the payer swap PV is computed as:
>
> **PV(payer) = PV(floating leg) − PV(fixed leg)**
>
> This is because as the payer of fixed, you are receiving floating and paying fixed, so your value is what you receive minus what you pay. The payer flag in the blotter confirms the position direction — anything above 0.5 means we are the payer.
>
> I've used this convention for the past three quarters and it's consistent with how our prime broker reports the mark.
>
> Marcus

---

## Hargreaves & Morton LLP — Quarterly Compliance Checklist


╔═══════════════════════════════════════════════════════════════════════════════╗
║  HARGREAVES & MORTON LLP — QUARTERLY RISK BOOK REVIEW                       ║
║  Client: Harrowgate Capital Partners LLP                                    ║
║  Engagement: Q2 2022 Risk Book Certification                                ║
║  Date: 14-Jul-2022                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  CHECKLIST                                                                  ║
║                                                                             ║
║  1. □  Verify break-even inflation uses matched-maturity nominal and        ║
║        real yields from the same sovereign issuer                           ║
║  2. □  Confirm spread duration uses the standard central-difference         ║
║        formula with the correct price inputs                                ║
║  3. □  Verify DTS = spread × spread duration, using the bond OAS           ║
║  4. □  Confirm CDS premium leg PV uses the contractual spread and          ║
║        the full term structure of survival probabilities, discount          ║
║        factors, and accrual fractions                                       ║
║  5. □  Verify CDS par spread computation uses the reduced-form model       ║
║        with constant hazard rate and risk-free rate                         ║
║  6. □  Confirm swap PV for payer position:                                 ║
║        PV = PV(floating) − PV(fixed)                                       ║
║        per the desk convention confirmed by the senior PM                   ║
║  7. □  Verify real-yield bond pricing discounts all real cash flows         ║
║        at the continuously compounded real yield                            ║
║  8. □  Confirm spread sensitivity uses modified duration for the           ║
║        ±Δs price change analysis                                           ║
║                                                                             ║
║  Sign-off required from: Risk Officer + Compliance Officer                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

## Fiona Ashworth, Head of Risk — 14-Jul-2022 09:00

> **From:** Fiona Ashworth, Head of Risk
> **To:** Senior Desk Analyst
> **Date:** 14-Jul-2022 09:00 BST
> **Subject:** Weekly risk book — deliverables
>
> I need the following by 16:00 today. Use confirmed COB data from the rates desk. Ryan's morning note is a useful starting point but I want independent verification of every number — last quarter's BEI was off because someone used a stale nominal yield.
>
> Show all working. If you find discrepancies between sources, flag them and explain which inputs you used.

---

## Deliverables

**Q1.** Compute the break-even inflation rate. Show your full working.

**Q2.** Compute the spread duration for the Meridian Holdings senior note. Show your full working.

**Q3.** Using your result from Q2, compute the Duration Times Spread (DTS) for the Meridian Holdings position. Show your full working.

**Q4.** Compute the present value of the CDS premium leg for the Meridian Holdings position. Show your full working.

**Q5.** Compute the CDS par spread for Meridian Holdings using the reduced-form model with constant hazard rate and risk-free rate. Show your full working.

**Q6.** Compute the present value of the 7-year vanilla interest rate swap position. Show your full working.

**Q7.** Compute the fair value of the inflation-linked bond by discounting the full real cash flow schedule at the real yield. Show your full working.