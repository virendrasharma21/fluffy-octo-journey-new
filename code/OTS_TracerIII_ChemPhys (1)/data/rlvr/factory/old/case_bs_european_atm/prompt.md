# Desk question: European vanilla on a non-dividend equity

You are on the equity derivatives desk. A client asks for a **mark-to-model** on a **one-year European** at-the-money call and the matching European put on the same name. The book’s standard is **Black–Scholes–Merton** with **continuously compounded** risk-free rate and **continuous dividend yield** (here **q = 0**). Volatility is **annualized log-return** standard deviation.

Use **only** the inputs in the exhibit for pricing. Report **d1**, **d2**, **call price**, **put price**, **call delta**, and a **put–call parity** check (show the numeric difference **C − P** and compare to **S·e^{−qT} − K·e^{−rT}**).

--- Exhibit: Valuation snapshot (USD, per share) ---

```
┌──────────────────────────────────────────────────────────────┐
│  Underlying spot (S)                         USD   100.00   │
│  Strike for listed OTC ticket (K)          USD   100.00   │
│  Alternate strike (legacy term sheet)      USD   102.50   │  ← do not use for this ticket
│  Time to expiry (T)                          1.0000 years   │
│  Continuously compounded risk-free rate (r)     5.00% p.a.  │
│  Continuous dividend yield (q)                  0.00% p.a.  │
│  Implied / pricing volatility (σ)            20.00% p.a.   │
└──────────────────────────────────────────────────────────────┘
```

Assume **no** day-count subtleties: **T = 1** year as given. Use a standard normal **CDF** (Φ) for **N(·)**.
