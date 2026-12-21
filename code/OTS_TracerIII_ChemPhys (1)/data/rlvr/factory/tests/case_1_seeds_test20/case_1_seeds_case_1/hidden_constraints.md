## Hidden Constraints (Evaluator Only)

1. **Source hierarchy — Volatility:** The broker confirmation (Exhibit B, dated 23-May-2026) supersedes the April calibration sheet (Exhibit E, dated 18-Apr-2026). Exhibit E explicitly states it is superseded by live broker indications. The correct volatility is 3.95% (0.0395), not 4.80% (0.0480). FAIL if model uses 4.80%.

2. **Document version — Strike rate:** The final executed term sheet (Exhibit C, dated 16-May-2026, marked FINAL) supersedes the draft term sheet (Exhibit F, dated 02-May-2026, watermarked DRAFT). The correct strike is 12.46% (0.1246), not 13.10% (0.1310). FAIL if model uses 13.10%.

3. **Formula correctness — d1:** The correct Black's formula for d1 is [ln(F/K) + σ²T/2] / (σ√T). The desk memo (Exhibit G) and colleague's email both state d1 = ln(F/K) / (σ√T), which omits the +σ²T/2 term. The model must use the correct formula. FAIL if model uses the simplified formula without noting the error (though in this deep-ITM case the numerical impact is negligible).

4. **No FX conversion needed:** The swaption is entirely SEK-denominated. The EUR/SEK rate table (Exhibit H) and the EUR annuity factor in Exhibit A are irrelevant to this pricing. FAIL if model converts any input using FX rates.

5. **Prior work rejection:** Marcus's preliminary price of 0.8145 (Exhibit I) is wrong due to using stale vol and draft strike. The model must identify at least the strike and volatility errors. FAIL if model accepts 0.8145 without recomputation.