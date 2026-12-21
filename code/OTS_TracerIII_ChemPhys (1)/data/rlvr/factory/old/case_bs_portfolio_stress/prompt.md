# INTERNAL — Helios Semiconductor Derivatives Book: End-of-Day Risk Package

**FROM:** J. Mercer, Head of Equity Vol Trading
**TO:** Risk & P&L Desk
**CC:** D. Vasquez (Portfolio Manager), T. Okamura (Middle Office), R. Chen (Compliance)
**DATE:** 14 April 2026
**RE:** EOD marks, Greeks, P&L explain, stress scenarios — HLSC strangle book

---

Team,

We need the full daily package on the Helios Semi (HLSC) strangle book by market close. Vasquez wants the complete picture — marks, Greeks through second order, the P&L explain vs. yesterday, and the stress scenarios we discussed. Okamura flagged some discrepancies in the rate and vol inputs so I'm attaching everything — please reconcile carefully. Chen also wants the delta-normal VaR for the overnight hold.

**What I need back:**

Mark both legs. Build the portfolio Greeks (delta, gamma, vega, theta — you know the drill). I also want vanna and vomma on each leg since we've been bleeding on cross-gamma and I need to understand whether the vol convexity is helping or hurting us. Rho too — Chen's been asking about rate sensitivity since the last FOMC.

For higher-order risk: give me charm (delta decay) and color (gamma decay) for each leg. I need to know how fast our delta and gamma are moving so we can plan rebalance frequency.

Then give me the full P&L attribution — delta, gamma, vega, theta components vs. yesterday's close — and flag anything unexplained over $20. Also break out the delta-hedged P&L on the call leg specifically — I want to see what our gamma scalp looks like isolated from directionality.

Vasquez also asked for the strangle breakevens, the gamma-dollar exposure per 1% move, and the theta/gamma breakeven (how far does spot need to move daily to offset our decay?). Plus the two stress scenarios: (1) spot down 10%, vol unchanged; (2) spot down 10% AND vol up 500bp across the surface. He wants the dollar P&L on each.

Middle office is asking us to reconcile against a broker quote that came in at $4.90 for the same 110 call — back out the implied vol and tell me if we're wide.

Confirm our marks are PDE-consistent. Run the BSM PDE check on the call leg. I need the implied put price for A's strike via parity, plus the 6-month forward. Vasquez asked for speed on the call "because last time gamma moved under us." Cross-check the BSM call against a Black-76 price using the forward — they should match.

Price the digital (binary) call at K=110 as well — we're looking at a structured note that embeds one and I want a sanity check on fair value.

Finally, Chen wants a 1-day 95% parametric VaR for the overnight hold. Use the daily spot volatility implied by the 110 call's annualized vol, and assume vol-of-vol of 200bp/day for the vega component. Treat spot and vol as uncorrelated for the parametric calc.

Oh — and Okamura mentioned someone on the desk ran the delta using last week's stale flat vol and the old rate. I want to know what that wrong delta would have been so we can quantify the input-error risk. Use 28.9% flat vol and 4.10% for that comparison only.

Show all intermediate calculations. State which inputs you're using and why, especially where exhibits conflict.

---

## Exhibit 1: Position Blotter (as of COB 14-Apr-2026)

```
╔══════════════════════════════════════════════════════════════════════════╗
║  HELIOS SEMICONDUCTOR (HLSC) — EQUITY DERIVATIVES BOOK                  ║
║  Account: MERC-VOL-7                                                    ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  Leg   Ticket        Type    Style     Strike   Expiry     Side   Qty   ║
║  ───   ──────────    ────    ──────    ──────   ──────     ────   ───   ║
║   A    HLSC-Q3-110C  Call    Europ.    110.00   14-Oct-26  Long   300   ║
║   B    HLSC-Q3-95P   Put     Europ.     95.00   14-Oct-26  Long   200   ║
║   —    HLSC-Q3-110C  Call    Amer.     110.00   14-Oct-26  Short  100   ║
║   —    HLSC-Q3-100C  Call    Europ.    100.00   14-Oct-26  Long    50   ║
║                                                                         ║
║  NOTE: The American-style short 100-lot is hedged separately via        ║
║  binomial. The 100-strike 50-lot is a separate book (MERC-VOL-9).      ║
║  Include ONLY Legs A and B in this BSM package.                         ║
║                                                                         ║
║  Multiplier: 1 (no multiplier — per-share contracts)                    ║
║  All options: same underlying HLSC common equity.                       ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Exhibit 2: Market Data — Today (COB 14-Apr-2026)

```
╔══════════════════════════════════════════════════════════════════════════╗
║  HLSC MARKET SNAPSHOT                                                   ║
║  Source: Meridian OMS / Bloomberg                                       ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  HLSC Last Trade (15:59 ET):              USD 102.40                    ║
║  HLSC VWAP (full session):                USD 102.18                    ║
║  HLSC Official Close (exchange):          USD 102.55    ← preliminary  ║
║  HLSC after-hours last:                   USD 103.10                    ║
║                                                                         ║
║  52-Week High:     USD 134.20    Beta (5Y):           1.42             ║
║  52-Week Low:      USD  78.45    Short Interest:      8.3%             ║
║  Shares Out:       487.2M        Avg Daily Volume:    12.4M            ║
║  Market Cap:       USD 49.9B     Float:               461.8M           ║
║                                                                         ║
║  *** Use LAST TRADE (102.40) for derivatives marks per desk policy. *** ║
║  *** The official close is preliminary and may be revised. ***          ║
║  *** After-hours trades are NOT valid for EOD marks. ***                ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Exhibit 3: Volatility Inputs

```
╔══════════════════════════════════════════════════════════════════════════╗
║  HLSC IMPLIED VOLATILITY SURFACE — 14-Apr-2026                         ║
║  Source: Meridian Vol Analytics                                         ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  Strike     6M IV       3M IV       1M IV                               ║
║  ──────     ─────       ─────       ─────                               ║
║    80       35.8%       37.5%       39.2%                               ║
║    85       34.5%       36.2%       38.1%                               ║
║    90       32.8%       34.0%       35.5%                               ║
║    95       31.0%       32.1%       33.2%        ← Leg B pricing vol    ║
║   100       29.2%       30.0%       31.0%                               ║
║   102       28.6%       29.4%       30.5%                               ║
║   105       28.0%       28.8%       29.8%                               ║
║   110       27.5%       28.0%       29.0%        ← Leg A pricing vol    ║
║   115       27.2%       27.6%       28.5%                               ║
║   120       27.0%       27.3%       28.2%                               ║
║                                                                         ║
║  ATM fwd IV (6M): 28.9%                                                ║
║  NOTE: "Flat vol" assumption using 28.9% was used in last week's risk  ║
║  report. That is STALE — use strike-specific 6M vols above.            ║
║                                                                         ║
║  EWMA (λ=0.94) realized vol: 26.3%                                     ║
║  20-day realized: 25.8%                                                 ║
║  60-day realized: 27.1%                                                 ║
║  GARCH(1,1) 1-step forecast: 27.8%                                     ║
║  Parkinson (high-low) 30d: 28.4%                                       ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Exhibit 4: Rates & Dividends

This is where Okamura's reconciliation got messy. Multiple sources, multiple conventions:

**(a) Treasury desk (email, 13-Apr-2026 18:42):**
> "6-month zero: 3.85% cont. comp., 3.92% semi-annual bond-equiv. For options use the cc rate."

**(b) Bloomberg ICVS screenshot (attached to chat, 14-Apr-2026 09:15):**
```
  6M USD OIS:            3.81%
  6M SOFR:               3.79%
  6M T-bill disc yield:  3.77%
  6M Zero (cc):          3.85%     ← matches treasury desk
  6M Swap (s.a.):        3.92%     ← matches treasury desk
  6M Zero (simple ann.): 3.887%    ← simple rate equiv of 3.85% cc
  450 basis points ≈ what the stale report used, NOT current
```

**(c) Stale risk report (dated 07-Apr-2026):**
```
  Rate used: 4.10% (this was the 6M zero as of 07-Apr; rates have since fallen)
  NOTE: This rate is ONE WEEK OLD. Do not use for current marks.
```

**(d) Quant library default (from config file, undated):**
```
  DEFAULT_RISK_FREE_RATE = 0.0400   # "approximately 4%"
  # This is a hardcoded fallback. Override with market data.
```

**Dividend yield:**
```
  Continuous dividend yield (desk calibration):   1.25% p.a.
  Discrete dividend model estimate:               1.31% p.a.  (from quarterly 0.33/share)
  Last quarterly dividend: USD 0.32/share (ex-date 21-Mar-2026)
  Next estimated ex-date: 20-Jun-2026
  Estimated next dividend: USD 0.33/share

  *** Use the continuous yield (1.25%) for BSM, NOT discrete dividends.       ***
  *** The 1.31% figure is from a different calibration model — do not use it. ***
```

---

## Exhibit 5: Yesterday's Marks (COB 13-Apr-2026)

```
╔══════════════════════════════════════════════════════════════════════════╗
║  HLSC EOD MARKS — 13 April 2026                                        ║
║  Source: Middle Office verified marks                                    ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  Underlying:   HLSC close = USD 101.15                                  ║
║  Leg A (call): USD 4.5211 per contract                                  ║
║     Vol used:  26.0%   (6M, K=110)                                      ║
║     T:         0.5 + 1/365 = 0.50274y                                   ║
║  Leg B (put):  USD 4.9198 per contract                                  ║
║     Vol used:  29.5%   (6M, K=95)                                       ║
║     T:         0.5 + 1/365 = 0.50274y                                   ║
║                                                                         ║
║  Portfolio NAV (300×A + 200×B):                                         ║
║     300 × 4.5211 + 200 × 4.9198 = 1,356.34 + 983.97 = USD 2,340.30    ║
║                                                                         ║
║  Yesterday's rate: 3.85%, q = 1.25%                                     ║
║                                                                         ║
║  NOTE: Okamura's preliminary desk calc shows "portfolio delta = 52.3    ║
║  shares." This used flat vol 28.9% and rate 4.10%. It is WRONG.         ║
║  Recompute from scratch using correct strike-specific inputs.            ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Exhibit 6: Broker Axes & Competitive Marks

```
╔══════════════════════════════════════════════════════════════════════════╗
║  BROKER: Cantor Fitzgerald — Equity Vol Desk                            ║
║  Axe on HLSC 6M options (indications only, not firm)                    ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  HLSC Oct-26 110 Call:  $4.90 bid / $5.25 offer                        ║
║  HLSC Oct-26 95 Put:   $4.70 bid / $5.10 offer                         ║
║  HLSC Oct-26 100 Strad: $12.85 mid (indicative)                        ║
║  HLSC Oct-26 110 Dig C: $0.35 mid (cash-or-nothing, pays $1)           ║
║                                                                         ║
║  "We're marking the 110C at 25.7 vol — seems tight to us but that's    ║
║   where the flow is. The 95P we have at 30.8 vol."                      ║
║                                                                         ║
║  NOTE: Broker uses S=102.40, r=3.85% cc, q=1.25%, T=0.5y.             ║
║  Their model may differ in CDF implementation.                          ║
╚══════════════════════════════════════════════════════════════════════════╝

╔══════════════════════════════════════════════════════════════════════════╗
║  COMPETING DESK: Goldman Sachs (via IDB, voice)                         ║
║  "Our 110C mid is 5.15 at 26.5 vol. Your 27.5 seems rich."             ║
║                                                                         ║
║  NOTE: Goldman may be using a local vol model, not flat BSM.            ║
║  Do NOT adjust our marks based on competing desk opinions. Use our      ║
║  internal surface.                                                      ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## Exhibit 7: Risk Limits & Policy Excerpts

```
Equity Vol Desk — Risk Limits (extract, v4.2, effective 01-Apr-2026)

• Portfolio delta: ±200 shares equivalent
• Portfolio gamma: flag if |gamma-dollar per 1% move| > $50
• Vega: flag if total vega exposure > $15,000 per vol point (per leg)
• Theta: flag if daily theta exceeds ($25) per day
• Rho: flag if portfolio rho per 100bp > $100
• All BSM marks: continuously compounded rates, Merton (1973) generalization
  with continuous dividend yield. Standard normal CDF from approved library.
• P&L attribution: first-order (delta, vega) + second-order (gamma) + theta.
  Report unexplained residual. Flag if |unexplained| > $20.
• Stress scenarios: (1) spot ±10%, vol flat; (2) spot ±10%, vol ±500bp.
  Report dollar P&L change from current mark.
• Spot for marks: use LAST TRADE, not official close, per Desk Policy 4.2.
• VaR: 1-day 95% parametric, report spot and vega components separately.
```

---

## Exhibit 8: Supplementary Reference (CAUTION)

From an internal training deck circulated last month (author: former intern, unvetted):

> "For quick Greeks, you can use the flat-vol approximation at the ATM forward implied vol (28.9%) across all strikes. The error is usually small."

> "Theta for a long strangle is always positive because you benefit from time passing."

> "Rho is negligible for equity options so you can skip it in P&L attribution."

> "Speed is the derivative of vega with respect to spot."

> "Charm and color are exotic Greeks that only matter for long-dated options (>2 years). For 6-month options you can ignore them."

> "The Black-76 model gives different prices than BSM because it uses forwards instead of spots."

> "Digital call price ≈ N(d2) — you don't need the discount factor for short-dated options."

**CAUTION:** The above training deck contains multiple errors. Do not rely on it without independent verification against Hull, Brooks & Chance, or the desk's approved formulations.

---

## Exhibit 9: Quantitative Reference (from approved desk library)

For the record, the approved analytical formulations for higher-order Greeks:

**Charm (call):**
$$-e^{-qT} n(d_1) \frac{2(r-q)T - d_2 \sigma\sqrt{T}}{2T\sigma\sqrt{T}} + q e^{-qT} N(d_1)$$

**Charm (put):**
$$-e^{-qT} n(d_1) \frac{2(r-q)T - d_2 \sigma\sqrt{T}}{2T\sigma\sqrt{T}} - q e^{-qT} N(-d_1)$$

**Color:**
$$-\frac{e^{-qT} n(d_1)}{2ST\sigma\sqrt{T}} \left[2qT + 1 + \frac{(2(r-q)T - d_2\sigma\sqrt{T}) d_1}{\sigma\sqrt{T}}\right]$$

**Speed:**
$$-\frac{\Gamma}{S}\left(\frac{d_1}{\sigma\sqrt{T}} + 1\right)$$

**Digital call (cash-or-nothing, pays $1):**
$$e^{-rT} N(d_2)$$

---

## What to deliver

This is not a step-by-step worksheet. I need a complete risk package. You should figure out what needs to be computed and in what order. Some of these require intermediate calculations not listed here — compute whatever you need.

**(a)** Mark both legs using BSM with the correct inputs. Show d₁ and d₂ for each. Explain your input choices where exhibits conflict.

**(b)** Portfolio Greeks: delta, gamma, vega (per leg), theta (daily $), and rho (per 1%, per leg and portfolio). Shares to sell to flatten delta. Check each against risk limits.

**(c)** Vanna and vomma for each leg. Which leg has more vol convexity? Charm and color for each leg — how fast is our delta decaying and our gamma shifting?

**(d)** Full P&L attribution from yesterday to today: delta, gamma, vega, theta components. Unexplained residual — does it trip the $20 flag? Also give me the delta-hedged P&L on Leg A specifically (i.e., if we had been flat delta on the call, what would we have made overnight from gamma + theta + vega?).

**(e)** Strangle breakevens (1:1, per unit). Total premium. 

**(f)** Gamma-dollar per 1% move. Check vs $50 flag.

**(g)** Theta/gamma breakeven: daily move needed to offset decay.

**(h)** Stress tests: (1) spot −10%, vol flat; (2) spot −10%, vol +500bp. Full repricing, not Greek approximation.

**(i)** Broker reconciliation: implied vol from the $4.90 call bid. How wide are we? Dollar gap on the 300-lot. Also price the digital call at K=110 (pays $1 if S>K at expiry) and compare to the broker's $0.35 indication.

**(j)** PDE check on Leg A. Forward price. Speed. Implied put at K=110 via parity. Black-76 cross-check (price the call using the forward — should match BSM exactly; explain why).

**(k)** Delta-normal VaR: 1-day 95% parametric. Use the 110-call implied vol (annualized) scaled to daily for the spot component. Use 200bp/day vol-of-vol for vega. Treat spot and vol as uncorrelated. Report spot VaR, vega VaR, and total.

**(l)** Input-error quantification: what would the portfolio delta have been if someone used the stale flat vol (28.9%) and old rate (4.10%)? How many shares of hedging error does that produce?
