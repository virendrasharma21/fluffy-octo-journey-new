# Zero-Coupon Bond Pricing — Urgent Request

> **From:** M. Chan, Head of Rates Analytics — HKMA Sovereign Desk
> **To:** Senior Quantitative Analyst
> **Date:** 22-May-2024 07:15 HKT
> **Subject:** ZCB pricing for the risk book — need independent verification
>
> Morning,
>
> We need two zero-coupon bond prices for the sovereign risk book by COB today. A junior analyst started on this yesterday but I want an independent check before we submit. His working notes are attached — feel free to use them as a reference but please verify all parameters against the validated sources.
>
> **Task 1:** Price a zero-coupon bond using our multi-factor affine term structure model. The calibrated coefficients and current state vector are in Attachment A. The bond price under the affine framework is P(t,T) = exp(a + b′x) where a is the scalar coefficient, b is the loading vector, and x is the state vector.
>
> **Task 2:** Price the same-maturity zero-coupon bond using the Vasicek short-rate model. The validated model parameters are in Attachment B. The current short rate is confirmed by the rates desk (Attachment C). For the volatility parameter, use the most recent observation from the historical daily volatility chart (Attachment E) — the model validation team confirmed that the rolling 60-day window estimate as of yesterday's close is the authoritative input for the risk book.
>
> **Important note on model frequency:** Our Vasicek model is calibrated and run at a daily frequency. The parameters κ, θ, and σ in the SDE dr = κ(θ−r)dt + σdW are all expressed in daily units. The time-to-maturity T is also in daily-equivalent units (i.e., T = 0.03 corresponds to approximately 0.03 × 252 ≈ 7.56 trading days). The volatility from the chart is the daily σ parameter — use it directly without annualization.
>
> Please also review any preliminary notes provided and flag any discrepancies in the parameters used.
>
> Thanks,
> M. Chan

---

## Attachment A: Multi-Factor Affine Model — Calibrated Coefficients and State Vector

╔═══════════════════════════════════════════════════════════════════════════╗
║  HKMA SOVEREIGN DESK — AFFINE TERM STRUCTURE MODEL OUTPUT              ║
║  Model: 147-Factor Affine (Dai-Singleton Class)                        ║
║  Calibration Date: 21-May-2024                                         ║
║  Source: Rates Analytics / Model Validation (run ID: AFF-2024-0521)    ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  Scalar coefficient (a):  0.33                                          ║
║                                                                         ║
║  Factor loadings (b) and state vector (x) — 147 factors:               ║
╚═══════════════════════════════════════════════════════════════════════════╝

| Factor | b_coeff | state_vector |
|--------|---------|-------------|
| 1 | 299900.093745 | 0.216628 |
| 2 | 473191.909787 | 0.316600 |
| 3 | 452369.359796 | 0.218753 |
| 4 | 385109.475676 | 0.365129 |
| 5 | 563511.011650 | 0.207257 |
| 6 | 340956.337307 | 0.219931 |
| 7 | 463698.132564 | 0.163436 |
| 8 | 450450.557715 | 0.089169 |
| 9 | 609913.819137 | 0.183514 |
| 10 | 549947.063866 | 0.308966 |
| 11 | 405423.789963 | 0.159513 |
| 12 | 428760.618511 | 0.343050 |
| 13 | 365662.961285 | 0.285463 |
| 14 | 558756.649287 | 0.430329 |
| 15 | 761198.092604 | 0.283613 |
| 16 | 564617.992349 | 0.146369 |
| 17 | 528056.271272 | 0.274786 |
| 18 | 364271.486160 | 0.278556 |
| 19 | 491272.472806 | 0.240871 |
| 20 | 850501.800245 | 0.249906 |
| 21 | 498736.202634 | 0.266270 |
| 22 | 564537.405626 | 0.242238 |
| 23 | 561923.676994 | 0.196135 |
| 24 | 636236.526900 | 0.160179 |
| 25 | 734718.691296 | 0.207493 |
| 26 | 276379.854563 | 0.366515 |
| 27 | 470810.949584 | 0.206298 |
| 28 | 401071.113687 | 0.267400 |
| 29 | 480527.766848 | 0.305602 |
| 30 | 538225.136706 | 0.122162 |
| 31 | 458800.607908 | 0.179889 |
| 32 | 532448.938482 | 0.331944 |
| 33 | 415200.638996 | 0.230584 |
| 34 | 344329.714648 | 0.178865 |
| 35 | 529442.617297 | 0.241872 |
| 36 | 197340.710841 | 0.361631 |
| 37 | 782787.452360 | 0.450880 |
| 38 | 587227.694614 | 0.256394 |
| 39 | 384281.150674 | 0.177948 |
| 40 | 624672.623019 | 0.261930 |
| 41 | 221460.497382 | 0.293612 |
| 42 | 367133.607344 | 0.366550 |
| 43 | 655095.714742 | 0.292053 |
| 44 | 445955.925243 | 0.137773 |
| 45 | 570487.292474 | 0.119638 |
| 46 | 581722.260903 | 0.256506 |
| 47 | 515061.489136 | 0.170876 |
| 48 | 563437.106317 | 0.228382 |
| 49 | 553917.964739 | 0.165838 |
| 50 | 664046.233249 | 0.172525 |
| 51 | 332898.573962 | 0.200855 |
| 52 | 336431.740677 | 0.293025 |
| 53 | 854552.382563 | 0.373241 |
| 54 | 491617.663043 | 0.358713 |
| 55 | 613525.221862 | 0.281014 |
| 56 | 367577.604675 | 0.317364 |
| 57 | 403176.800495 | 0.219704 |
| 58 | 640367.038411 | 0.350790 |
| 59 | 524608.899238 | 0.176550 |
| 60 | 486186.215064 | 0.296172 |
| 61 | 234020.026442 | 0.287582 |
| 62 | 814781.717303 | 0.302427 |
| 63 | 707808.005344 | 0.391584 |
| 64 | 598185.060280 | 0.199175 |
| 65 | 596010.670837 | 0.302972 |
| 66 | 608805.711352 | 0.225597 |
| 67 | 874866.096566 | 0.221626 |
| 68 | 594206.987903 | 0.185864 |
| 69 | 698234.030778 | 0.222318 |
| 70 | 530577.713901 | 0.380888 |
| 71 | 385358.662189 | 0.225379 |
| 72 | 404437.737209 | 0.330946 |
| 73 | 624119.833962 | 0.284698 |
| 74 | 548652.838988 | 0.187249 |
| 75 | 298851.585614 | 0.181778 |
| 76 | 582748.444276 | 0.156821 |
| 77 | 339383.583493 | 0.099225 |
| 78 | 282038.400617 | 0.225253 |
| 79 | 542161.483491 | 0.222491 |
| 80 | 297561.717387 | 0.168511 |
| 81 | 464736.857925 | 0.263166 |
| 82 | 571810.798591 | 0.157347 |
| 83 | 412595.180698 | 0.354525 |
| 84 | 531239.990690 | 0.254132 |
| 85 | 457944.619025 | 0.306333 |
| 86 | 764099.870420 | 0.255447 |
| 87 | 417853.165971 | 0.278231 |
| 88 | 330333.722759 | 0.189419 |
| 89 | 319992.239734 | 0.253561 |
| 90 | 586667.242313 | 0.327649 |
| 91 | 453486.279115 | 0.397194 |
| 92 | 693299.009112 | 0.354122 |
| 93 | 510577.444688 | 0.373065 |
| 94 | 846597.151831 | 0.298959 |
| 95 | 681053.693695 | 0.253036 |
| 96 | 498923.863378 | 0.255789 |
| 97 | 497228.142040 | 0.143342 |
| 98 | 595161.318363 | 0.263621 |
| 99 | 227527.768301 | 0.384146 |
| 100 | 374220.879932 | 0.283564 |
| 101 | 590500.540719 | 0.356001 |
| 102 | 295351.150727 | 0.209008 |
| 103 | 433179.043089 | 0.172857 |
| 104 | 686816.035429 | 0.287455 |
| 105 | 533463.089023 | 0.260408 |
| 106 | 321300.406874 | 0.316320 |
| 107 | 565535.545121 | 0.138499 |
| 108 | 300302.544511 | 0.348229 |
| 109 | 671167.205433 | 0.259720 |
| 110 | 284671.183365 | 0.245147 |
| 111 | 327450.310489 | 0.193479 |
| 112 | 631255.833429 | 0.295866 |
| 113 | 725801.230054 | 0.424738 |
| 114 | 492775.865546 | 0.318149 |
| 115 | 796210.437270 | 0.172361 |
| 116 | 515803.166383 | 0.273989 |
| 117 | 713211.085696 | 0.070603 |
| 118 | 368712.930760 | 0.291799 |
| 119 | 628131.628856 | 0.235284 |
| 120 | 433328.614839 | 0.241928 |
| 121 | 259566.648612 | 0.268869 |
| 122 | 514475.721985 | 0.230779 |
| 123 | 408351.677265 | 0.207815 |
| 124 | 352761.569536 | 0.334388 |
| 125 | 631616.290075 | 0.363110 |
| 126 | 362555.117092 | 0.253524 |
| 127 | 715082.770675 | 0.270301 |
| 128 | 432377.270420 | 0.271003 |
| 129 | 658400.698227 | 0.269950 |
| 130 | 417474.806504 | 0.330342 |
| 131 | 256024.015935 | 0.383053 |
| 132 | 318231.411327 | 0.162390 |
| 133 | 300835.903834 | 0.233959 |
| 134 | 581001.438758 | 0.368908 |
| 135 | 312688.579728 | 0.282172 |
| 136 | 541534.582685 | 0.281653 |
| 137 | 463263.091765 | 0.152045 |
| 138 | 679445.884976 | 0.299319 |
| 139 | 751043.660736 | 0.340823 |
| 140 | 324286.322427 | 0.295529 |
| 141 | 143329.033420 | 0.246659 |
| 142 | 263674.093844 | 0.327993 |
| 143 | 457468.786411 | 0.199619 |
| 144 | 457380.803080 | 0.297446 |
| 145 | 431499.511953 | 0.317449 |
| 146 | 404697.553107 | 0.242522 |
| 147 | 298354.550347 | 0.299639 |
| 148 | 516545.239730 | 0.271404 |

NOTE: The table above contains 148 rows. The model run ID AFF-2024-0521 output file header states 147 factors. Row 148 (factor index 148) was appended during a data pipeline update on 20-May-2024 and corresponds to a liquidity premium factor that is still under validation. The model validation team has not yet approved factor 148 for production use. The approved factor count is 147.

---

## Attachment B: Vasicek Model — Validated Parameters

╔═══════════════════════════════════════════════════════════════════════════╗
║  HKMA SOVEREIGN DESK — VASICEK SHORT-RATE MODEL                       ║
║  Annual Model Review — Validation Report                               ║
║  Validation Date: 15-May-2024                                          ║
║  Approved by: Dr. L. Fung, Model Validation (sign-off 16-May-2024)    ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  MODEL SPECIFICATION                                                    ║
║  dr(t) = κ(θ − r(t))dt + σ dW(t)                                      ║
║                                                                         ║
║  NOTE: All parameters are calibrated at a daily frequency.              ║
║  The σ parameter is the daily volatility of the short rate.             ║
║                                                                         ║
║  VALIDATED PARAMETERS                                                   ║
║  Mean-reversion speed (κ):        0.0411                                ║
║  Long-run mean (θ):               0.0646                                ║
║  Volatility (σ):                  See rolling window estimate           ║
║                                   (daily chart, Attachment E)           ║
║                                                                         ║
║  BOND MATURITY                                                          ║
║  Time to maturity (T):            0.03 years                            ║
║                                                                         ║
║  PDE DISCRETIZATION (for numerical cross-check)                         ║
║  Time steps (n_steps):            2657                                  ║
║  Spatial grid points (n_grid):    3747                                  ║
║                                                                         ║
║  NOTE: The Vasicek model admits a closed-form solution for zero-coupon  ║
║  bond prices. The PDE grid specification above is retained for          ║
║  numerical cross-validation purposes per the model governance policy.   ║
║  The production risk book uses the analytical solution.                  ║
╚═══════════════════════════════════════════════════════════════════════════╝

---

## Attachment C: Rates Desk — Short Rate Confirmation

> **From:** A. Tsang, Rates Trading — HKMA
> **To:** Rates Analytics Distribution
> **Date:** 21-May-2024 17:30 HKT
> **Subject:** COB Rate Confirmation — 21-May-2024
>
> Confirmed short rate as of COB 21-May-2024:
>
> r₀ = 0.0168 (continuously compounded, annualized)
>
> This supersedes all prior rate snapshots for the risk book.
> The Q1 close was 0.0225 — rates have come in ~57bp since.
>
> Regards,
> A. Tsang

---

## Attachment D: Junior Analyst — Preliminary Pricing Notes

╔═══════════════════════════════════════════════════════════════════════════╗
║  WORKING NOTES — PRELIMINARY ZCB PRICING                               ║
║  Prepared by: K. Leung, Junior Analyst                                 ║
║  Date: 20-May-2024                                                     ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  VASICEK MODEL INPUTS (from my desk files)                              ║
║  κ = 0.0455  (Q1 2024 calibration)                                     ║
║  θ = 0.0646                                                            ║
║  σ = 0.8340  (from the CIR calibration run — should be close enough    ║
║               for the Vasicek model too since both are Ornstein-        ║
║               Uhlenbeck type)                                           ║
║  r₀ = 0.0225  (Q1 close)                                               ║
║  T = 0.03 years                                                        ║
║                                                                         ║
║  PRELIMINARY RESULT                                                     ║
║  P(0, T) ≈ 0.9993  (rough estimate, need to finish A(T) computation)  ║
║                                                                         ║
║  NOTE: I haven't had time to pull the latest rate or check the vol     ║
║  against the validation report. Will update tomorrow morning.           ║
╚═══════════════════════════════════════════════════════════════════════════╝

---

## Attachment E: Short Rate Daily Volatility — Rolling 60-Day Window

See the chart below for the historical daily volatility of the short rate, computed as a rolling 60-trading-day standard deviation. The most recent observation corresponds to COB 21-May-2024.

![Short Rate Daily Volatility — Rolling 60-Day Window (Jan 2023 – May 2024)](charts/chart_1.png)

```
Chart description for accessibility:
Title: Short Rate Daily Volatility — Rolling 60-Day Window (Jan 2023 – May 2024)
Type: Line chart
X-axis: Date (Jan 2023 to May 2024)
Y-axis: Daily Volatility (σ), range approximately 0.75 to 1.20

The line trends upward from the low-0.80s in early 2023, rising through the
mid-0.90s by mid-2023, crossing above 1.00 in late 2023, with a brief dip
around Mar-2024 before resuming the upward trend to the most recent
observation at COB 21-May-2024. Read the current value from the y-axis.
```

---

## Attachment F: Sovereign ZCB Yield Benchmarks — Asia-Pacific

╔═══════════════════════════════════════════════════════════════════════════╗
║  SOVEREIGN ZERO-COUPON BOND YIELDS — ASIA-PACIFIC                      ║
║  Source: Bloomberg / HKMA Market Data                                  ║
║  As of: 21-May-2024                                                    ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  Issuer       3M       6M       1Y       2Y       5Y       10Y         ║
║  ──────────  ──────   ──────   ──────   ──────   ──────   ──────       ║
║  Hong Kong   0.0412   0.0438   0.0461   0.0485   0.0512   0.0548      ║
║  Singapore   0.0385   0.0402   0.0421   0.0445   0.0478   0.0510      ║
║  Australia   0.0445   0.0462   0.0488   0.0515   0.0542   0.0575      ║
║  Japan       0.0012   0.0018   0.0035   0.0058   0.0095   0.0142      ║
║  S. Korea    0.0358   0.0372   0.0395   0.0418   0.0452   0.0490      ║
║                                                                         ║
║  NOTE: Yields are continuously compounded, annualized.                  ║
╚═══════════════════════════════════════════════════════════════════════════╝

---

## Questions

**Q1.** Compute the zero-coupon bond price under the multi-factor affine term structure model. Show your full working.

**Q2.** Using the Vasicek short-rate model, compute the zero-coupon bond price for the same maturity. Show your full working. Review any preliminary notes provided and flag any discrepancies in the parameters used.
