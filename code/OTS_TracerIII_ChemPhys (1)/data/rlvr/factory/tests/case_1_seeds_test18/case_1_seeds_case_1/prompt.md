# Swaption Pricing Help

Hi — I'm on the rates desk at Nordvik Capital Macro Fund. We have a European swaption position that needs to be marked using Black's model, and I want to verify the price independently. My colleague Marcus already ran a preliminary pricing (see Exhibit E below), but our head trader wants a second pair of eyes on it before we submit the mark. I'll share the relevant data below.

Could you price this swaption using Black's model and show your full working? Also, please compare your result against Marcus's preliminary number and flag any discrepancies you find.

---

## Exhibit A: Swap Curve Analytics — PV Annuity Factors

Source: Nordvik Risk Analytics / Bloomberg SWPM  
As of: 23-May-2026

╔═══════════════════════════════════════════════════════════════╗
║  UNDERLYING SWAP — PRESENT VALUE OF ANNUITY                 ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Swap Tenor          PV Annuity Factor                      ║
║  ──────────          ─────────────────                      ║
║  10Y underlying      18.42  ← prior quarter, do not use    ║
║  15Y underlying      26.69  ← current, confirmed by desk   ║
║                                                             ║
║  NOTE: The 15Y annuity factor (26.69) corresponds to the    ║
║  underlying swap on the swaption being priced. The 10Y      ║
║  figure is from a different tranche and is retained for      ║
║  reference only.                                            ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit B: Broker Confirmation — Forward Swap Rate and Volatility

Source: Skandinaviska Enskilda Banken (SEB) — OTC Derivatives Desk  
Trade Reference: SEB-SWN-2026-04817  
Date: 23-May-2026

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION BROKER QUOTE — CONFIRMED                          ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Forward Swap Rate (mid):           11.70%  (0.117)         ║
║  Black Implied Volatility (mid):     1.46%  (0.0146)        ║
║                                                             ║
║  Quote basis: lognormal (Black)                             ║
║  Confirmed by: A. Lindström, SEB Rates Trading              ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit C: Trade Confirmation — Swaption Terms

Source: Nordvik Capital — Trade Operations  
Confirmation ID: NKC-IRD-2026-0293  
Date: 23-May-2026

╔═══════════════════════════════════════════════════════════════╗
║  EUROPEAN SWAPTION — TRADE CONFIRMATION                     ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Option Type:                  Receiver                     ║
║  Strike Rate:                  24.44%  (0.2444)             ║
║  Underlying:                   15Y fixed-for-floating swap  ║
║  Settlement:                   Physical delivery            ║
║  Exercise Style:               European                     ║
║                                                             ║
║  Confirmed by: Trade Operations, Nordvik Capital             ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit D: Swaption Expiry Schedule

Source: Nordvik Capital — Portfolio Management System  
As of: 23-May-2026

╔═══════════════════════════════════════════════════════════════╗
║  SWAPTION EXPIRY SCHEDULE                                   ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Position ID     Underlying    Time to Expiry (years)       ║
║  ──────────      ──────────    ──────────────────────       ║
║  NKC-0291        10Y swap      10.25                        ║
║  NKC-0293        15Y swap      12.57                        ║
║                                                             ║
║  NOTE: Position NKC-0293 corresponds to the trade in        ║
║  Exhibit C (Confirmation ID NKC-IRD-2026-0293).             ║
╚═══════════════════════════════════════════════════════════════╝

---

## Exhibit E: Marcus's Preliminary Swaption Pricing Memo

> **From:** Marcus Eriksson, Junior Rates Analyst  
> **To:** Rates Desk  
> **Date:** 22-May-2026  
> **Subject:** Preliminary mark — NKC-0293 swaption
>
> Team,
>
> I ran a quick Black model pricing on the NKC-0293 swaption last night. Here are my inputs and result:
>
> - Forward swap rate: 11.70% (from SEB quote)
> - Strike: 24.44%
> - Black implied vol: 14.6% (annualized — I converted the broker's daily vol quote to annual)
> - Time to expiry: 12.57 years
> - PV annuity: 26.69
> - Option type: Payer (we're long the right to pay fixed)
>
> **Result: Payer swaption price = SEK 1.82 per unit notional**
>
> Let me know if this looks right. I can update if needed.
>
> — Marcus

---

## Exhibit F: Market Context — Brazilian Sovereign Credit

Source: Bloomberg / ICE  
As of: 23-May-2026

╔═══════════════════════════════════════════════════════════════╗
║  BRAZILIAN SOVEREIGN CDS SPREADS                            ║
╠═══════════════════════════════════════════════════════════════╣
║                                                             ║
║  Tenor       CDS Spread (bp)    Recovery                    ║
║  ─────       ──────────────     ────────                    ║
║  5Y          185                40%                         ║
║  10Y         210                40%                         ║
║                                                             ║
║  NOTE: Provided for macro context on the fund's EM          ║
║  sovereign exposure. Not directly related to the            ║
║  swaption position.                                         ║
╚═══════════════════════════════════════════════════════════════╝

---

## Questions

**Q1.** Using the data in Exhibits A through D, price the European swaption on position NKC-0293 using Black's swaption pricing model. Make sure you select the correct parameters for this specific position from each exhibit. Report the swaption price per unit notional. Show your full working, including all intermediate steps (d1, d2, cumulative normal values).

**Q2.** Compare your result against Marcus's preliminary price in Exhibit E. Identify all discrepancies between your inputs/methodology and his, and explain the source of each difference.
