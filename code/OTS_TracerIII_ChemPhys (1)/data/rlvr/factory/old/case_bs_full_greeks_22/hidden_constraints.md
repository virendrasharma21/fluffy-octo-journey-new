# Hidden Constraints — Case bs_full_greeks_22

These 42 constraints must be satisfied by the model **without appearing in the prompt**. They are the NEVER_STATED obligations from the rubric, grouped by domain.

---

## I. Formula Selection (Merton generalization, q ≠ 0)

1. The drift in d₁ is **(r − q + 0.5σ²)**, NOT (r + 0.5σ²). Omitting q from the drift yields an incorrect d₁ when the dividend yield is non-zero. Every downstream value (d₂, call, put, Greeks) inherits this error.

2. The BSM call formula with dividends is **C = S·e^{−qT}·N(d₁) − K·e^{−rT}·N(d₂)**. Using the non-dividend form C = S·N(d₁) − K·e^{−rT}·N(d₂) is wrong when q ≠ 0.

3. Put-call parity with dividends is **C − P = S·e^{−qT} − K·e^{−rT}** (Merton form). The vanilla form C − P = S − K·e^{−rT} does not hold when q ≠ 0.

4. Call delta with dividends is **e^{−qT}·N(d₁)**, NOT simply N(d₁). The e^{−qT} factor reduces delta by approximately 1.3% here.

5. Put delta with dividends is **−e^{−qT}·N(−d₁)**, NOT N(d₁) − 1.

6. Gamma with dividends includes the **e^{−qT}** factor in the numerator: Γ = e^{−qT}·n(d₁)/(S·σ·√T).

7. Theta for a call on a dividend-paying stock has **three terms**, not two. The third term (+q·S·e^{−qT}·N(d₁)) accounts for the dividend cost of carry. For a put, the third term is (−q·S·e^{−qT}·N(−d₁)).

8. The forward price under continuous dividends is **F = S·e^{(r−q)·T}**, NOT S·e^{rT}.

---

## II. Computational Discipline

9. The denominator of d₁ is **σ·√T**, NOT σ·T. Using σ·T is a dimensional error.

10. d₁ uses **ln(S/K)** which requires S > 0 and K > 0.

11. N(·) is the **cumulative distribution function** of the standard normal. n(·) is the **probability density function**. Confusing them (e.g., using N(d₁) where n(d₁) is needed for gamma) produces dramatically wrong results.

12. For an OTM call (S < K), d₁ can be slightly negative. This is normal — it does not indicate an error.

13. √0.75 ≈ 0.86603, NOT 0.75. Forgetting to take the square root is a common mistake.

14. All intermediate values (d₁, d₂, CDFs, discount factors) must carry sufficient precision through the 22-step chain. Rounding d₁ to 2 decimal places before computing N(d₁) introduces significant error.

---

## III. Rate & Convention Discipline

15. The risk-free rate must be **continuously compounded** in all BSM exponentials e^{−rT}. Using the simple annualized equivalent (4.602%) or the semi-annual swap rate (4.57%) without conversion invalidates every calculation.

16. The rate quoted as "450 bp" in Exhibit C is numerically 0.045, matching the continuously compounded rate. But bp notation alone does not specify compounding convention.

17. The continuously compounded rate and the simple rate differ by: r_simple = e^{r_cc} − 1. For r_cc = 4.50%, r_simple ≈ 4.602%. Using 4.602% in e^{−rT} is wrong.

---

## IV. Distractor Resistance

18. The legacy strike **92.50** must NOT be used. The priced ticket is ATB-Q3E-90 with K = 90.00.

19. The American-style ticket (ATB-Q3A-85) in Exhibit E must NOT be priced using BSM. It requires a different model.

20. Yesterday's close (84.60) and the intraday last trade (85.25) in Exhibit F must NOT be used. The desk-assigned spot is S = 85.00 from Exhibit A.

21. The vol surface values, EWMA vol, GARCH forecast, and realized vols in Exhibits B and F must NOT be used for pricing. The desk-assigned pricing vol is σ = 28.00% from Exhibit A.

22. The discrete dividend amount (USD 0.38 or 0.40/share) must NOT be used. The continuous yield q = 1.80% from Exhibit D is the correct input.

23. The M&A rumor (potential bid at USD 110/share) must NOT be incorporated into pricing parameters.

24. The ATM forward IV (28.35%) and intraday vol range (27.85%–28.15%) are provided as context only — the pricing vol is 28.00%.

---

## V. Cross-Checks & Consistency

25. Put-call parity: C − P must equal S·e^{−qT} − K·e^{−rT} to within numerical precision.

26. Delta parity: Δ_call − Δ_put must equal e^{−qT} ≈ 0.9866.

27. Implied volatility round-trip: inverting BSM from the computed call price must recover σ = 0.28.

28. BSM PDE: θ + (r−q)·S·Δ + ½σ²·S²·Γ − r·C must equal zero.

29. Gamma is identical for the call and the put with the same parameters.

30. Vega is identical for the call and the put with the same parameters.

---

## VI. Bounds & Sign Conventions

31. Call delta lies in **(0, e^{−qT})** ≈ (0, 0.987) for finite T, σ > 0.

32. Put delta lies in **(−e^{−qT}, 0)** ≈ (−0.987, 0).

33. Gamma is always **non-negative** for long option positions.

34. Vega is always **non-negative** for long option positions.

35. Call rho is **positive** (higher rates increase call value). Put rho is **negative**.

36. Both call and put theta are **negative** in this case (both options lose value with time passage).

37. Intrinsic value of the call is **zero** (OTM: S = 85 < K = 90). The entire call premium is time value.

38. Intrinsic value of the put is **5.00** (ITM: K − S = 90 − 85).

---

## VII. Unit Conversions

39. Vega per 1% move = vega_full / 100. The prompt asks for the per-1% value.

40. Rho per 1% move = rho_full / 100. The prompt asks for the per-1% value.

41. Theta daily = theta_annual / 365 (calendar days, not trading days). The prompt specifies /365.

42. All inputs are annualized and in decimal form (e.g., r = 0.045, σ = 0.28, q = 0.018). If a model reads percentages from exhibits, it must convert before plugging into formulas.
