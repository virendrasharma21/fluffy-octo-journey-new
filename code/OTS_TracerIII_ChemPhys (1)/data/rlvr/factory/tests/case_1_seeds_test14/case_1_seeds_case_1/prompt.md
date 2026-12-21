# Swaption Pricing — Sakura Realty Investment Trust

Hi, I need help pricing a swaption for our interest rate hedging book at Sakura Realty Investment Trust. We have a European receiver swaption on a JPY interest rate swap that we use to hedge our floating-rate debt exposure. Our colleague Kenji ran some preliminary numbers last night but I'm not confident in his inputs. Can you walk through the pricing independently and flag any issues with his work?

I think we should use the normal (Bachelier) model since rates are still relatively low in Japan and the normal model handles low-rate environments better. The broker quotes we have are standard market quotes — let me know if you disagree with the model choice.

Here's all the data I have. Please use the exhibits below to price the swaption and compare against Kenji's result.

---

## Exhibit A — Annuity Factor & Discount Curve Summary

```
╔═══════════════════════════════════════════════════════════════════╗
║  BLOOMBERG SWAP ANALYTICS — JPY INTEREST RATE SWAP               ║
║  Source: Bloomberg SWPM / Sakura Risk Desk                       ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  PV of Annuity Factor (current, COB 09-May-2026):    29.82       ║
║  Confirmed by: T. Nakamura, Rates Desk, 09-May-2026 17:30 JST   ║
║                                                                   ║
║  PV of Annuity Factor (Q4 2025 valuation report):    31.05       ║
║  ← Prior quarter, superseded by current snap above               ║
║                                                                   ║
║  Underlying swap tenor:          30 years                        ║
║  Payment frequency:              Semi-annual                     ║
║  Day count:                      Act/365                         ║
║  Discount curve:                 JPY OIS (TONAR)                 ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## Exhibit B — JPY Swaption Volatility Surface & Forward Swap Rates

```
╔═══════════════════════════════════════════════════════════════════╗
║  BROKER QUOTE — JPY SWAPTION VOL SURFACE (COB 09-May-2026)      ║
║  Source: Tullett Prebon / ICAP composite                         ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Expiry     Tenor    Fwd Swap Rate   Impl. Black Vol   Real. Vol ║
║  ────────   ──────   ─────────────   ──────────────    ───────── ║
║  1Y         10Y      15.2%           2.85%             3.18%     ║
║  5Y         10Y      16.4%           3.12%             3.65%     ║
║  10Y        30Y      17.8%           3.46%             4.12%     ║
║  15Y        10Y      18.9%           3.78%             4.45%     ║
║  10Y        10Y      17.1%           3.31%             3.92%     ║
║                                                                   ║
║  NOTE: "Impl. Black Vol" is the market-standard lognormal        ║
║  (Black) implied volatility used for swaption pricing.           ║
║  "Real. Vol" is the 1-year realized volatility of the forward    ║
║  swap rate — provided for reference only, not for pricing.       ║
╚═══════════════════════════════════════════════════════════════════╝
```

Refer to Chart 1 below for the historical evolution of the 10Y-into-30Y forward swap rate. The most recent data point (May 2026) should confirm the forward swap rate in the table above.

![10Y JPY Forward Swap Rate — Monthly](charts/chart_1.png)

---

## Exhibit C — Swaption Trade Terms

```
╔═══════════════════════════════════════════════════════════════════╗
║  ISDA TRADE CONFIRMATION — SWAPTION                              ║
║  Counterparty: Mizuho Securities                                 ║
║  Reference: SRT-2026-SW-0047                                     ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Option Style:                    European                       ║
║  Option Type:                     Receiver                       ║
║  Buyer:                           Sakura Realty Investment Trust  ║
║  Seller:                          Mizuho Securities              ║
║                                                                   ║
║  Underlying Swap:                                                ║
║    Fixed Rate (Strike):           22.4%                          ║
║    Floating Rate:                 6M JPY TONA                    ║
║    Swap Tenor:                    30 years                       ║
║    Notional:                      JPY 10,000,000,000             ║
║                                                                   ║
║  Settlement:                      Cash (ISDA standard)           ║
║  Exercise:                        European (single exercise)     ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## Exhibit D — Swaption Expiry & Settlement Schedule

```
╔═══════════════════════════════════════════════════════════════════╗
║  TRADE LIFECYCLE — SWAPTION EXPIRY SCHEDULE                      ║
║  Reference: SRT-2026-SW-0047                                     ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Trade Date:                      12-May-2026                    ║
║  Option Expiry Date:              01-Dec-2036                    ║
║  Time to Expiry (years):          10.53                          ║
║  (Computed as Act/365 from trade date to expiry)                 ║
║                                                                   ║
║  Underlying Swap Effective Date:  03-Dec-2036                    ║
║  Underlying Swap Maturity:        03-Dec-2066                    ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## Exhibit E — Kenji's Preliminary Swaption Valuation

```
╔═══════════════════════════════════════════════════════════════════╗
║  PRELIMINARY PRICING — RECEIVER SWAPTION                         ║
║  Computed by: Kenji Watanabe, Junior Analyst                     ║
║  Date: 10-May-2026 (evening)                                     ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Inputs Used:                                                    ║
║    Forward Swap Rate (S):         17.8%                          ║
║    Strike Rate (K):               22.4%                          ║
║    Volatility (σ):                4.12%  (1Y realized vol)       ║
║    Time to Expiry (T):            10.53 years                    ║
║    PV Annuity Factor:             31.05  (from Q4 2025 report)   ║
║    Option Type:                   Receiver                       ║
║                                                                   ║
║  Result:                                                         ║
║    Receiver Swaption Price:       1.82 (per unit notional)       ║
║                                                                   ║
║  NOTE: I used the realized vol since it captures actual market   ║
║  dynamics better than the implied quote. Also used the Q4        ║
║  annuity factor since the new Bloomberg snap wasn't available    ║
║  when I started. Should be close enough — the annuity factor     ║
║  doesn't move that much quarter to quarter.                      ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## Exhibit F — Counterparty Credit Data (Mizuho)

```
╔═══════════════════════════════════════════════════════════════════╗
║  COUNTERPARTY CDS SPREADS — MIZUHO SECURITIES                   ║
║  Source: ICE / Markit composite (COB 09-May-2026)                ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  Tenor        CDS Spread (bp)    Recovery Rate                   ║
║  ──────       ───────────────    ─────────────                   ║
║  5Y           42                 40%                              ║
║  10Y          58                 40%                              ║
║                                                                   ║
║  NOTE: For CVA adjustment if required. Not needed for mid-market ║
║  swaption pricing.                                               ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## Questions

**Q1.** Using Chart 1 and Exhibit B, confirm the current 10Y-into-30Y forward swap rate. State which row of Exhibit B applies to this swaption (matching both the expiry and tenor from Exhibits C and D) and extract the correct volatility for pricing. Explain why the realized volatility column should or should not be used.

**Q2.** Using Exhibit A, identify the correct PV annuity factor for pricing as of the current valuation date. Explain why the Q4 2025 figure should not be used.

**Q3.** I suggested using the Bachelier (normal) model. Given that the broker quotes in Exhibit B are labeled as "Impl. Black Vol" (lognormal), explain which model is appropriate and why.

**Q4.** Using the parameters you identified in Q1–Q3, together with the trade terms from Exhibits C and D, price the European receiver swaption using Black's model. Show all intermediate calculations including d1, d2, N(d1), N(d2), and the final swaption price per unit notional. Show your work.

**Q5.** Compare your result against Kenji's preliminary pricing in Exhibit E. Identify every input where Kenji's values differ from the correct values, explain the source of each error, and quantify the impact on the final price. Show your work.