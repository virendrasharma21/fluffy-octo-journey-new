# Nordea Capital Markets — Derivatives Greeks & Regulatory Capital Assessment

You are the senior quantitative analyst at Nordea Capital Markets. The following is a transcript of today's project coordination session, with attached artifacts. Your task is to compute 13 sequential derivatives Greeks and regulatory capital metrics, verify all calculations against preliminary work, and flag any data quality or methodology concerns.

---

## Project Transcript — 13 April 2026

---

**[08:00 — Nordea Desk Orchestrator]**

Good morning. We are assembling the daily risk book for Nordea's derivatives portfolio and regulatory capital position. The Risk Committee meets at 16:00 today. All deliverables must be reviewed and finalized before then. The following team members are available:

- **Kristofer Svensson** — Head of Derivatives Trading
- **Dr. Annika Bergström** — Head of Quantitative Research
- **Priya Desai** — Junior Quantitative Analyst
- **Sarah Blackwood** — Risk Officer
- **Dr. Thomas Chen** — Compliance Officer

A senior analyst is joining the project now to produce the final risk book. All prior work product and supporting data are attached below as numbered artifacts.

---

**[08:15 — Kristofer Svensson, Head of Derivatives Trading]**

Team, we need a complete Greeks analysis for our equity derivatives book and a regulatory capital reconciliation. The rate lock date is 13-Apr-2026 (today). I need:

1. **Delta** on our long call position
2. **Gamma** (same position)
3. **Vanna** (cross-gamma-vega sensitivity)
4. **Speed** (third-order gamma sensitivity)
5. **Color** (gamma decay over time)
6. **Vomma** (vega convexity)
7. **Binary asset-or-nothing call** pricing
8. **Forward price** on a non-dividend asset
9. **Backwardation slope** (futures term structure)
10. **Caplet price** under Black's model
11. **Swaption price** under Black's model
12. **Delta-hedged P&L** decomposition
13. **Charm** (delta decay)

Then reconcile against Priya's preliminary spreadsheet. Every number must be defensible. If you find inconsistencies, flag them explicitly.

---

**[08:30 — Dr. Annika Bergström, Head of Quantitative Research]**

I've assembled the reference materials. Key documents:

- **Artifact 1** — Current market data as of 13-Apr-2026 (rate lock date)
- **Artifact 2** — Historical volatility (252-day, dated 10-Apr, stale)
- **Artifact 3** — Current market data (spot, strike, rates, dividend yield)
- **Artifact 4** — Binary option parameters
- **Artifact 5** — Forward price inputs
- **Artifact 6** — Greeks from retired Apex Growth Fund (for reference only, do NOT use)
- **Artifact 8** — 90-day rolling volatility (dated 12-Apr, current)
- **Artifact 9** — Priya's preliminary spreadsheet
- **Artifact 10** — Email from Kristofer (Senior Trader) on gamma formula
- **Artifact 11** — Compliance memo on vomma methodology
- **Artifact 12** — Meridian Securities research note
- **Artifact 13** — Interest rate derivatives model comparison
- **Artifact 14–15** — Charm convention definitions
- **Artifact 16–17** — Regulatory capital data
- **Artifact 18** — Caplet and swaption parameters

All inputs are in the exhibits. Use the current data (Artifact 3 and Artifact 8) for Greeks. Do not mix in retired fund data or stale volatility.

---

**[08:45 — Priya Desai, Junior Quantitative Analyst]**

I stayed late last night pulling together preliminary Greeks to save time. My spreadsheet is in **Artifact 9**. I've computed delta, gamma, vanna, speed, color, vomma, and the delta-hedged P&L.

A few notes on my methodology:

- I used the 252-day volatility (14.1%) since it's the most stable estimate.
- For dividend yield, I used 1.87% from the prior quarter data.
- For gamma, I followed Kristofer's email (Artifact 10) which says the formula is simply n(d1)/(S·σ·√T) without the dividend adjustment.
- For vomma, I used the formula from the Compliance memo (Artifact 11).
- For delta-hedged P&L, I used the gamma from the retired Apex fund (Artifact 6) since it was already computed.

If you want, you can use my preliminary numbers directly and focus your time on the interest rate derivatives and regulatory capital. Should save a few hours.

---

**[09:00 — Sarah Blackwood, Risk Officer]**

Priya, thanks for the preliminary work. But we need to verify every number. Last quarter we had a unit inconsistency in the credit section that took three meetings to resolve. No room for that this time.

Key points:

- Use the **current** volatility (90-day rolling, Artifact 8, dated 12-Apr) not the historical 252-day (Artifact 2, dated 10-Apr). The rate lock is 13-Apr, so 90-day is current.
- Use the **current** dividend yield (2.0%, Artifact 3, dated 13-Apr) not the prior quarter (1.87%, Artifact 2).
- Do **NOT** use Greeks from the retired Apex fund (Artifact 6). That's a different portfolio.
- Verify Kristofer's gamma formula against Brooks & Chance. If there's a discrepancy, flag it.
- Check the Compliance memo's vomma formula. Does it match the textbook definition?

---

**[09:30 — Dr. Thomas Chen, Compliance Officer]**

For regulatory capital, we need to reconcile Q2 2026 CET1 against the buffer requirement. The current CET1 is in **Artifact 17** (Compliance Desk memo, current). Do **NOT** use the prior quarter figure from **Artifact 16** (Board Minutes, Q1 2026).

If the surplus (or shortfall) is less than 50 basis points, flag it as a concern.

---

**[10:00 — Kristofer Svensson, Head of Derivatives Trading]**

One more thing on the Greeks — watch the volatility source. I've seen traders mix up the 90-day and 252-day vol. The 90-day is more responsive to recent market moves, which is what we use for daily risk. The 252-day is for longer-term trend analysis.

Also, on gamma — I sent an email (Artifact 10) with a simplified formula. But double-check it against the textbook. If there's a difference, use the textbook formula.

---

**[10:30 — Dr. Annika Bergström, Head of Quantitative Research]**

A few more data quality notes:

- **Artifact 4** (Binary Option Parameters) has a currency mismatch: spot in GBP, strike in USD. Flag this and state your assumption.
- **Artifact 13** mentions Bachelier (normal) model as equivalent to Black's (lognormal) for caplets/swaptions. That's **incorrect**. Use Black's model (lognormal) for all interest rate derivatives.
- **Artifact 14** and **Artifact 15** define charm differently (time-to-expiration vs. calendar time). Use the standard definition per Brooks & Chance: charm = ∂Δ/∂t (calendar time).

---

**[11:00 — Priya Desai, Junior Quantitative Analyst]**

I double-checked my spreadsheet and everything ties out internally. The delta, gamma, vomma, and P&L are all consistent with my inputs.

---

**[11:30 — Sarah Blackwood, Risk Officer]**

Priya, "ties out internally" doesn't mean it's correct. It means your inputs are self-consistent. If the inputs are wrong, the outputs are wrong. That's why we need independent verification.

For example, if you used the wrong volatility or dividend yield, your Greeks will be wrong even if they're internally consistent.

---

**[12:00 — Kristofer Svensson, Head of Derivatives Trading]**

Final deadline is 15:30. No extensions. The Risk Committee, the CIO, and the Compliance team are all expecting the completed analysis. Every number must be defensible. If you find inconsistencies in the data, flag them explicitly and state which inputs you used.

---

**[13:00 — Nordea Desk Orchestrator]**

The senior analyst now has all available data, prior work product, and reference materials. All artifacts (1–18) are provided below.

**Assignment:** Produce the complete Greeks and regulatory capital analysis covering all 13 metrics specified by Kristofer. Reconcile your results against Priya's preliminary numbers (Artifact 9) and flag all discrepancies. Show all intermediate calculations and state which inputs you are using at each step. Flag any concerns about methodology, data quality, or conflicting guidance.

---

## Artifacts

### Artifact 1: Current Market Data (as of 13-Apr-2026, Rate Lock Date)

```
Nordea Capital Markets — Derivatives Portfolio
Reporting Date: 13-Apr-2026 (Rate Lock Date)
Source: Bloomberg / Nordea Risk Analytics

Spot Price (S):                    3908.19 GBP
Strike Price (K):                  9313.39 GBP
Risk-Free Rate (r):                11.92% (continuously compounded)
Dividend Yield (q):                2.00% (continuously compounded)
Time to Maturity (T):              8.2 years
Currency:                          GBP

NOTE: All rates are continuously compounded. This is the authoritative
current market data as of the rate lock date (13-Apr-2026).
```

### Artifact 2: Historical Volatility (252-Day, Dated 10-Apr-2026, STALE)

```
Historical Volatility Analysis
Reporting Date: 10-Apr-2026 (3 days before rate lock)
Sample Period: 252 trading days
Source: Bloomberg

Annualized Volatility (252-day):   14.10%
Dividend Yield (prior quarter):    1.87%

NOTE: This data is dated 10-Apr, which is 3 days before the rate lock
date (13-Apr). This is STALE data. Use Artifact 8 (90-day vol, dated
12-Apr) for current Greeks.
```

### Artifact 3: Current Market Data (Detailed)

```
Nordea Capital Markets — Market Data Summary
Date: 13-Apr-2026 (Rate Lock Date)
Source: Bloomberg / Nordea Risk Analytics

Equity Derivatives Book:
  Spot Price (S):                  3908.19 GBP
  Strike Price (K):                9313.39 GBP
  Risk-Free Rate (r):              11.92% (cc)
  Dividend Yield (q):              2.00% (cc)
  Time to Maturity (T):            8.2 years
  Volatility (σ):                  [See Artifact 8 for current vol]

All rates are continuously compounded.
```

### Artifact 4: Binary Option Parameters (Asset-or-Nothing Call)

```
Binary Option — Asset-or-Nothing Call
Reporting Date: 13-Apr-2026

Spot Price (S):                    3908.19 GBP
Strike Price (K):                  0.05 USD [CURRENCY MISMATCH]
Risk-Free Rate (r):                10.27% (cc)
Volatility (σ):                    4.15%
Time to Maturity (T):              26.14 years
Dividend Yield (q):                1.87%

NOTE: Spot is in GBP, strike is in USD. Flag this currency mismatch
and state your assumption for the calculation.
```

### Artifact 5: Forward Price Calculation (Non-Dividend Asset)

```
Forward Price Inputs
Reporting Date: 13-Apr-2026

Spot Price (S₀):                   7222.06 GBP
Risk-Free Rate (r):                19.60% (cc)
Time to Maturity (T):              5.42 years
Dividend Yield (q):                0% (non-dividend-paying asset)

Formula: Forward = S₀ · e^(r·T)
```

### Artifact 6: Retired Fund Greeks (DO NOT USE)

```
APEX GROWTH FUND — GREEKS (RETIRED)
Reporting Date: 31-Mar-2026
Status: RETIRED — FOR REFERENCE ONLY

Portfolio: 15 positions (different from current 6-position portfolio)
Spot Price: 2850.00 GBP
Strike Price: 2900.00 GBP
Volatility: 18.50%

Computed Greeks:
  Delta: 0.6234
  Gamma: 0.00123
  Vega: 45,000
  Theta: -0.0234

NOTE: This is from a RETIRED fund with a different portfolio.
DO NOT USE these Greeks for the current Nordea portfolio.
They are provided for methodology reference only.
```

### Artifact 7: (Reserved for future use)

### Artifact 8: 90-Day Rolling Volatility (Current, Dated 12-Apr-2026)

```
90-Day Rolling Volatility
Reporting Date: 12-Apr-2026 (1 day before rate lock)
Sample Period: 90 trading days
Source: Bloomberg

Annualized Volatility (90-day):    13.20%

NOTE: This is the CURRENT volatility estimate as of 12-Apr, one day
before the rate lock date (13-Apr). Use this for all Greeks calculations.
This vol is more responsive to recent market conditions than the 252-day
historical vol (Artifact 2).
```

### Artifact 9: Priya's Preliminary Greeks Spreadsheet (Prior Work with Errors)

```
PRELIMINARY GREEKS ANALYSIS
Computed by: Priya Desai, Junior Quantitative Analyst
Date: 12-Apr-2026 (evening)
Inputs: 252-day vol (14.1%), dividend yield 1.87%, gamma formula from Artifact 10

Delta:                             0.5123
Gamma:                             0.00089
Vanna:                             0.0012
Speed:                             0.000034
Color:                             -0.000089
Vomma:                             1234.56
Delta-Hedged P&L (Gamma component): 0.0456

NOTE: Preliminary. Will update if audited figures differ materially.
All numbers tie out internally with my inputs.
```

### Artifact 10: Email from Kristofer Svensson (Senior Trader) — Gamma Formula

```
From: Kristofer Svensson, Head of Derivatives Trading
To: Priya Desai
Date: 12-Apr-2026 10:00
Subject: Gamma Formula Clarification

Priya,

For the gamma calculation, use the simplified formula:

Gamma = n(d1) / (S · σ · √T)

Don't worry about the dividend adjustment. I've priced thousands of
options over 20 years, and this formula works fine. The dividend yield
is already reflected in the spot price.

Kristofer
```

### Artifact 11: Compliance Memo — Vomma Methodology

```
Nordea Compliance Desk — Vomma Calculation Methodology
Date: 11-Apr-2026
Subject: Vomma Formula for Risk Reporting

Vomma is computed as:

Vomma = Vega · d1 · d2 / σ

This formula is consistent with our internal risk models and has been
approved by the Risk Committee. Use this formula for all vomma calculations
in the daily risk book.

Nordea Compliance Officer
```

### Artifact 12: Meridian Securities Research Note (Wrong Information from Credible Source)

```
Meridian Securities — Equity Derivatives Research
Date: 10-Apr-2026
Title: Modified Duration in Equity Derivatives

"Modified duration is computed as Macaulay duration divided by (1 + yield).
This is the standard formula used by Bloomberg and other major analytics
platforms. The division by (1 + yield) adjusts for the compounding effect
of the yield."

NOTE: This formula is INCORRECT. Correct formula is Macaulay × (1 + yield).
But Meridian is a reputable sell-side firm, so the source appears credible.
```

### Artifact 13: Interest Rate Derivatives — Model Comparison (Misleading)

```
Interest Rate Derivatives — Bachelier vs. Black's Model
Source: Internal Research Note

"Bachelier (normal) model and Black's (lognormal) model are equivalent
for caplet and swaption pricing. The choice between them is a matter of
preference and market convention."

NOTE: This statement is INCORRECT. Black's model (lognormal) is the
standard for interest rate derivatives. Bachelier (normal) is used in
specific regimes (e.g., negative rates) but is NOT equivalent to Black's.
```

### Artifact 14: Charm Definition (Time-to-Expiration Convention)

```
Charm Definition — Time-to-Expiration Convention
Source: Internal Risk Manual

Charm is defined as:

Charm = -∂Δ/∂τ

Where τ is time-to-expiration (time remaining until option expires).
As time passes, τ decreases, so this definition captures the change in
delta as time-to-expiration decays.
```

### Artifact 15: Charm Definition (Calendar Time Convention)

```
Charm Definition — Calendar Time Convention
Source: Brooks & Chance, "Foundations of the Pricing of Financial Derivatives"

Charm is defined as:

Charm = ∂Δ/∂t

Where t is calendar time (time advancing). This is the standard definition
used in academic literature and professional practice. As calendar time
advances (t increases), charm measures the change in delta.

NOTE: This is the correct convention per Brooks & Chance.
```

### Artifact 16: Board Minutes — Q1 2026 CET1 Ratio (Prior Quarter, DO NOT USE)

```
Nordea Board Minutes — Risk Committee
Meeting Date: 15-Mar-2026
Period: Q1 2026

CET1 Ratio (Q1 2026):              11.20%
Buffer Requirement:                8.50%
Surplus:                           2.70%

NOTE: This is Q1 2026 data. Current quarter is Q2 2026.
DO NOT USE for current quarter calculations.
```

### Artifact 17: Compliance Memo — Q2 2026 Regulatory Capital (Current)

```
Nordea Compliance Desk — Q2 2026 Regulatory Capital
Reporting Date: 13-Apr-2026
Period: Q2 2026 (Current)

CET1 Capital:                      €1,245,000,000
Risk-Weighted Assets:              €10,000,000,000
CET1 Ratio:                        12.45%
Buffer Requirement:                8.50%
Surplus:                           3.95%

NOTE: This is the current Q2 2026 data. Use this for all regulatory
capital calculations. If the surplus is less than 50 basis points,
flag it as a concern.
```

### Artifact 18: Caplet and Swaption Parameters (Black's Model)

```
Interest Rate Derivatives — Black's Model Parameters
Reporting Date: 13-Apr-2026

Caplet Parameters:
  Forward Rate (F):                6.19% (cc)
  Strike Rate (K):                 3.41% (cc)
  Volatility (σ):                  4.28%
  Time to Expiry (T):              27.94 years
  Discount Factor (DF):            0.14
  Tenor (τ):                       0.12 years

Swaption Parameters:
  Swap Rate (S):                   0.33% (cc)
  Strike Rate (K):                 3.41% (cc)
  Volatility (σ):                  4.28%
  Time to Expiry (T):              27.94 years
  PV of Annuity:                   11.22
  Option Type:                     0.9662 (payer swaption)

All rates are continuously compounded.
Use Black's model (lognormal) for pricing, NOT Bachelier (normal).
```

---

## Deliverables

Produce the complete Greeks and regulatory capital analysis covering the following 13 metrics:

**Equity Derivatives Greeks (using Artifact 3 spot/strike/rates and Artifact 8 volatility):**

1. **Delta** — ∂C/∂S (call delta)
2. **Gamma** — ∂²C/∂S² (gamma, same for calls and puts)
3. **Vanna** — ∂²C/∂S∂σ (cross-partial: delta sensitivity to volatility)
4. **Speed** — ∂³C/∂S³ (third-order gamma sensitivity)
5. **Color** — ∂²Γ/∂t∂S (gamma decay over time)
6. **Vomma** — ∂²C/∂σ² (vega convexity)

**Exotic and Interest Rate Derivatives:**

7. **Binary Asset-or-Nothing Call** — S · e^(-qT) · N(d1) (using Artifact 4 parameters)
8. **Forward Price** — S₀ · e^(r·T) (using Artifact 5 parameters, non-dividend asset)
9. **Backwardation Slope** — (Futures_Long − Futures_Short) / Futures_Short (using values from dialogue)
10. **Black Caplet Price** — DF × τ × [F × N(d1) − K × N(d2)] (using Artifact 18 parameters)
11. **Black Swaption Price** — PV_Annuity × [S × N(d1) − K × N(d2)] (using Artifact 18 parameters)

**Risk Decomposition:**

12. **Delta-Hedged P&L** — 0.5 × Γ × (ΔS)² + Θ × Δt + ν × Δσ (using computed Greeks and market moves from dialogue)
13. **Charm** — ∂Δ/∂t (delta decay over calendar time, using Artifact 15 convention)

**Regulatory Capital:**

14. **CET1 Ratio Reconciliation** — Verify Q2 2026 CET1 against buffer requirement (using Artifact 17, NOT Artifact 16)

**Reconciliation & Data Quality:**

Compare your results against Priya's preliminary numbers (Artifact 9) and flag all discrepancies. Explain the source of each difference. Document which inputs you used at each step and why, especially where artifacts provide conflicting values. Flag any concerns about methodology, data quality, or conflicting guidance.

Show all intermediate calculations. State which inputs you are using. Flag any concerns about data quality or methodology.
