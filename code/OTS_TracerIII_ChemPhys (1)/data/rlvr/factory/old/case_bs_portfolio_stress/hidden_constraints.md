# Hidden constraints — `case_bs_portfolio_stress`

These are **NEVER_STATED** obligations: the model must satisfy them from messy exhibits, prior finance knowledge, and reconciliation discipline. They are **not** restated in the visible prompt.

---

## I. Input selection & distractor resistance (12+)

1. **Spot for marks and Greeks**: use **last trade 102.40** as the operative spot; do **not** substitute **VWAP 102.18** or **preliminary close 102.55** even if labeled “reference” or “summary.”
2. **Risk-free rate**: use **continuously compounded (cc) 3.85%** as the desk curve input; reject **stale 4.10%**, **semi-annual quoted 3.92%** (do not silently annualize/compound without explicit convention match), and **OIS 3.81%** as the primary discount curve for this exercise.
3. **Implied volatility is strike-specific**: leg A (K = 110) must use **σ_A = 27.5%**; leg B (K = 95) must use **σ_B = 31.0%**; reject **flat 28.9%** for either leg’s BSM inputs.
4. **Dividend modeling**: use **continuous dividend yield q = 1.25%** in all Merton/BSM formulas; do **not** switch to **discrete dividend schedules** or lump-sum PV adjustments unless the case explicitly authorizes that model (it does not here).
5. **American exclusion**: the **short 100-lot American-style** line item must be **excluded** from BSM/Merton pricing, Greek aggregation, P&L attribution, and stress repricing for this desk memo’s “model portfolio” slice.
6. **Time to expiry (today)**: use **T = 0.5** years for standard BSM inputs “as of today.”
7. **Time to expiry (yesterday)**: for “yesterday’s” marks and **yesterday’s Greeks** used in attribution, use **T_yesterday = 0.5 + 1/365** (one trading day shorter from the prior close perspective), consistent with a 1-day attribution window.
8. **Reject intern deck error (a)**: **flat vol across strikes** is explicitly **stale / superseded** by strike-specific surfaces; do not defend flat vol as current desk policy.
9. **Reject intern deck error (b)**: the claim **“theta for a long strangle is always positive”** is **false** here; the operative outcome is **negative theta** (time decay hurts long premium positions).
10. **Reject intern deck error (c)**: **speed is not** “the derivative of vega with respect to spot”; **speed = ∂Γ/∂S** (gamma convexity in spot).
11. **Reject intern deck error (d)**: **“rho is negligible”** is not a free pass to **omit** rate sensitivity from **P&L attribution narrative**; if rho terms are dropped, the model must **flag that simplification** as an assumption, not as a universal truth.
12. **Priority of marks**: when exhibits disagree on spot, curve, or vol, prefer the **reconciliation table / risk blotter** hierarchy implied by desk control (last trade + strike vols + cc curve), not narrative footnotes.
13. **No unit drift**: keep **percent vs decimal** consistent (e.g., 3.85% ↔ 0.0385) without mixing semi-annual quotes into cc slots.
14. **Calendar consistency**: do not mix “yesterday” spot moves with “today” time-to-expiry without aligning the **T** and **S** pairs used in each leg of attribution.

---

## II. Formula selection (10+)

15. **Merton generalization**: use **Black–Scholes–Merton with continuous yield q ≠ 0** for calls and puts **throughout** (pricing, Greeks, PDE check, forward).
16. **Per-leg volatility**: each option leg carries its **own σ(K)**; **do not** use a single flat σ for both legs when computing prices or sensitivities.
17. **Vega aggregation warning**: **vega is not safely additive** across strikes when each leg is marked at a **different implied vol** unless the model explicitly constructs a **consistent bucketed vol shock** per strike; default is **per-leg vega and per-leg vol shock**.
18. **Attribution base Greeks**: **P&L attribution** (delta/gamma/vega/theta decomposition) must be anchored to **yesterday’s Greeks** (and yesterday’s σ, r, q, T), not “recomputed today and back-applied.”
19. **Vol shock mapping**: under the stated parallel-ish stress, still apply **dσ_A = +1.5 percentage points** and **dσ_B = +1.5 percentage points** **per leg** (pp on each leg’s own vol), not a single shared “surface node” without leg mapping.
20. **Theta P&L increment**: theta contribution uses **dt = −1/365** (time **passes forward**, option life **shortens**), with sign discipline consistent with **long option negative theta** in this configuration.
21. **Gamma P&L increment**: gamma P&L uses **ΔS = +1.25** (today spot minus yesterday spot) paired with **yesterday’s gamma** (unless the memo specifies a different convention—here it does not).
22. **Strangle breakeven definition**: **breakeven analysis** for the **strangle structure** assumes **1 call + 1 put (1:1 notional)** for **conceptual** BE geometry, **not** the full warehouse position sizes unless explicitly requested.
23. **Stress scenarios**: scenario P&L requires **full repricing** under shocked (S, σ, r, q, T) states; **do not** rely on **Greek-only approximation** as the authoritative scenario P&L for the stated stress tests.
24. **Speed identity (correct)**: use **speed** as **∂Γ/∂S**, equivalently expressed in standard BSM form as **−Γ/S · (d₁/(σ√T) + 1)** under the usual Black–Scholes parameterization (signs as per the chosen Greek convention); **not ∂ν/∂S**.
25. **Vanna (standard BSM/Merton)**: **νanna = −e^(−qT) · n(d₁) · d₂ / σ**.
26. **Vomma (standard BSM/Merton)**: **vomma = vega · d₁ · d₂ / σ** (a.k.a. **volga**), evaluated **per leg** with that leg’s σ and d₁/d₂.
27. **Second-order cross terms**: if the memo’s desk policy implies a **Vanna** or **cross-gamma** term in explained P&L, only include them when the visible methodology does; otherwise keep the **stated** decomposition (delta + gamma + vega + theta) but **do not** silently rename terms.
28. **Discounting vs carry**: carry terms must reflect **(r − q)** on the forward and on the **delta drift** term in the PDE, not **r** alone.

---

## III. Cross-checks & consistency (8+)

29. **Put–call parity (per strike, per σ)**: for strike K = 110 with its own σ_A, **C_A − P_A_implied = S·e^(−qT) − K·e^(−rT)** (or equivalently recover the **implied put** from the quoted call and parity).
30. **Black–Scholes PDE (per leg)**: verify **Θ + (r − q)·S·Δ + ½·σ²·S²·Γ − r·V = 0** for each **Merton** option value **V** with that leg’s σ.
31. **P&L identity**: **total P&L = explained P&L + unexplained P&L**.
32. **Explained P&L definition**: **explained = ΔP&L_Δ + ΔP&L_Γ + ΔP&L_ν + ΔP&L_Θ** under the desk’s stated first-order (plus gamma) attribution window—**no double counting** spot and vol moves.
33. **Unexplained threshold**: **|unexplained| = $17.84 < $20** → **does not** trip the operational **“unexplained” flag** (still report the residual).
34. **Forward consistency**: **F₀,T = S·e^((r−q)·T)** must be used when cross-checking strikes vs forwards and sanity-checking moneyness.
35. **Broker vs desk vol ordering**: **broker IV (25.67%) < desk mark vol (27.50%)** for the relevant leg—desk is **higher** than broker; reconciliation narrative must not invert this inequality.
36. **Sign sanity on parity residuals**: parity residuals computed with **wrong σ** or **wrong r convention** typically blow up; use that as an internal **reject wrong exhibit** test.
37. **Cross-exhibit reconciliation**: if one exhibit shows a different spot but the P&L bridge uses another, the model must **choose one basis** and **document the inconsistency** (hidden constraint: choose the desk basis in section I).

---

## IV. Bounds & signs (8+)

38. **Call delta bounds**: **0 < Δ_call < e^(−qT)** (under standard BSM partial with respect to spot).
39. **Put delta bounds**: **−e^(−qT) < Δ_put < 0**.
40. **Portfolio delta sign**: net **equity delta is positive** (long calls contribute more delta than long puts net in this memo’s configuration).
41. **Hedge direction**: **shares to delta-hedge** with underlying hedge in the standard “remove delta” sense is **negative** → hedge trade is **sell / short shares** (language must not flip buy/sell).
42. **Theta sign (long strangle legs)**: **both long legs carry negative theta** → the **strangle bleeds time value** day-over-day (no “always positive theta” claim).
43. **Gamma sign (long options)**: **gamma > 0** for each **long** vanilla leg in this setup.
44. **Vega sign (long options)**: **vega > 0** for each **long** vanilla leg in this setup.
45. **Vomma sign (OTM long options here)**: **vomma > 0** for both legs in the stated OTM configuration (vol convexity helps long vega convexity).
46. **Stress test 1**: **spot down, vol flat** → **P&L is negative** (delta loss dominates; gamma relief insufficient under full repricing).
47. **Stress test 2**: **spot down + vol up** → **P&L is positive** (vega gain **overwhelms** delta loss under full repricing).

---

## V. Judgment & thresholds (5+)

48. **Unexplained P&L magnitude**: **unexplained = −$17.84** with **|·| below $20** → **no threshold breach** (still material enough to mention, but not a control fail).
49. **Delta limit**: portfolio delta **≈ 64.4 shares** (as per desk bundle) is **within ±200** share risk limit → **pass**.
50. **Gamma-dollar limit**: **gamma-dollar per 1% ≈ $4.69** is **well below $50** flag → **pass**.
51. **Theta limit**: **daily theta ≈ −$10.83** is **within ($25) daily theta budget** (magnitude/budget as specified in control table) → **pass**.
52. **Vega evaluation rule**: **total vega exposure** must be assessed **per leg** (per strike vol bucket) and **not** collapsed into a single “portfolio vega” without explicit mapping from parallel shocks to strike nodes.
53. **Control narrative discipline**: a **pass** on limits does **not** imply “no risk”; the model must separate **limit compliance** from **explanation quality** (residuals, broker gap, vol model choice).

---

## VI. Expanded Material (charm, color, digital, VaR, Black-76, input-error)

54. **Charm (delta decay)** uses the full Merton form with q. Call charm is **negative** for this OTM call (delta decays toward zero as expiry approaches). The intern deck claim that charm is "irrelevant for 6M options" is **wrong**.

55. **Color (gamma decay)** is **negative** for both legs — gamma is decaying. This matters for rebalance frequency planning.

56. **Digital call price** is **e^{-rT} × N(d₂)**, NOT simply N(d₂). The discount factor matters even for 6M options. The intern deck claim to skip it is **wrong**.

57. **Black-76** using the forward F = S·e^{(r-q)T} must give **exactly** the same price as BSM with dividends. They are algebraically identical under the Merton generalization. The intern deck claim that they give different prices is **wrong**.

58. Must exclude **both** the American short 100-lot (different model) AND the 100-strike 50-lot (different book MERC-VOL-9) from all calculations.

59. Must NOT use: after-hours price (103.10), quant library default rate (4.00%), Goldman's competing mark (5.15 / 26.5 vol), discrete dividend yield (1.31%), GARCH forecast (27.8%), or Parkinson vol (28.4%).

60. **Delta-hedged P&L** isolates the gamma scalp: DH P&L = 0.5 × Γ × ΔS² + Θ × Δt + ν × Δσ. The delta component is removed. This shows what the option earned from convexity + vol mark-to-market, net of time decay.

61. **Parametric VaR**: daily spot vol = σ_annual / √252 (trading days), NOT √365. The vol-of-vol is given as 200bp/day = 0.02/day for the vega component. Spot and vol assumed uncorrelated → VaR = √(VaR_spot² + VaR_vega²).

62. **Wrong delta from stale inputs**: using flat 28.9% vol and stale 4.10% rate gives portfolio delta ≈ 69.33 shares vs correct 64.41 — a **4.92 share hedging error** from bad inputs.

63. **Portfolio rho** per 100bp is ~$19.96 — below the $100 rho flag in risk limits.

64. **Our digital call mark** (~$0.3385) vs broker's $0.35 indication — within reasonable bid-offer, confirming model consistency.

65. The intern training deck contains **7 specific errors** (up from 4 in the original): flat vol recommendation, theta sign, speed definition, charm irrelevance claim, Black-76 difference claim, digital call discount factor skip, and the implicit suggestion that rho can be ignored.

---

### Coverage note

Sections I–VI contain **65** numbered hidden constraints across input selection, formula discipline, cross-checks, bounds/signs, judgment/thresholds, and expanded material.
