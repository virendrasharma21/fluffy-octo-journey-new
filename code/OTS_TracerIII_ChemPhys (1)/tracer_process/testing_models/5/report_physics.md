# Physics Stump Audit — `stumped_physics_all.json` (round 5, 40 cases, Grok 4.3)

> **REVISED 2026-08-07 (rev 2).** The original pass reported **24 blockers (60 %)**. All 24 were then put through an adversarial **defense pass** — a second independent physicist per case, tasked with *overturning* the flag and required to re-verify every number. **13 of the 24 did not survive** and have been reclassified as MINOR. The corrected count is **11 blockers (27.5 %)**. Section 3.4 lists every cleared case and why the original call failed. Rev-1 numbers are superseded wherever they appear below.

**Date:** 2026-08-06
**Corpus:** `tracer_process/testing_models/5/stumped_physics_all.json` — 40 cases
**Model under test:** Grok 4.3 · **Grading rule:** model passes if within **1 % relative** of `final_answer`

---

## 1. Method

Each case was independently re-derived from `input_text` alone — **not** by replaying `solution_process` — with real numerics (Python/scipy/mpmath), then compared against `final_answer` at the 1 % gate. Eight parallel auditors covered 5 cases each; the highest-impact claims were then re-verified first-hand by the lead (§6).

The question asked of every case was:

> Would a competent physicist, reading **only** `input_text`, land within 1 % of `final_answer`?

If yes → the stump is **real**. If no → the stump is **false** and the case is unusable as RLVR signal.

**Stressors are features, not defects.** Every case is deliberately loaded with planted traps: stale-authority values ("an older calibration report lists…"), irrelevant constants, cross-domain distractors, unit mixes, over-precise decoys, and cognitive-load preambles. A trap that the golden *resists* is a working stressor and was scored OK. A case was only failed when the **golden itself** consumed the trap, or when the trap left the intended answer genuinely undecidable.

**Rev-2 addition — the adversarial defense pass.** Every BLOCKER from rev 1 was then handed to a second, independent physicist who had not seen the first analysis, was given the accusation verbatim, and was instructed to **overturn it if honestly possible** — re-verifying every number rather than trusting the prosecution's arithmetic. A flag was upheld only if the defense could not save the case. Three tests decided most of the reversals:

1. **Graded-value test.** Only `final_answer` is graded. A wrong intermediate inside `solution_process` is cosmetic, never a blocker.
2. **Data-inertness test.** If the rival reading leaves supplied numbers unused while the golden's route consumes them, the prompt *has* selected the golden's route — the case is not ambiguous.
3. **Well-posedness test.** A synthetic value that merely looks physically odd (an efficiency above 1, a half-life matching no isotope) is a defect only if it makes the asked quantity ill-defined or forces a competent model to answer something else.

**13 of 24 flags fell.** The bar for UPHELD is: `final_answer` provably wrong on the stated data; **or** the prompt genuinely cannot select between routes that differ by >1 %; **or** the ask is ill-defined / its answer format contradicts the graded value.

---

## 2. Verdict summary

| Verdict | Count | Share |
| ------- | ----- | ----- |
| **BLOCKER — unusable, remove or fix before training** | **11** | **27.5 %** |
| MINOR — usable as-is, fix at leisure | 24 | 60.0 % |
| OK — clean, real stump | 5 | 12.5 % |
| **Total** | **40** | 100 % |

**11 of 40 stumps (27.5 %) are false** — Grok's physics was correct or defensible and it was failed by a defect in the case, not by a failure of reasoning. The remaining 29 are usable: the stump is real and the case grades correctly, though 24 carry a repairable wart.

### 2.1 Revision history

| | rev 1 | rev 2 (current) |
| - | ----- | --------------- |
| BLOCKER | 24 (60.0 %) | **11 (27.5 %)** |
| MINOR | 11 (27.5 %) | **24 (60.0 %)** |
| OK | 5 (12.5 %) | 5 (12.5 %) |

**13 of rev 1's 24 blocker calls were overturned** on adversarial review (54 % false-alarm rate). The dominant cause was the prosecution attacking a **worked-step display slip** inside `solution_process` rather than the graded `final_answer`, followed by declaring a route "ambiguous" when the prompt's own supplied data does select it. See §3.4.

The surviving blockers stratify into three confidence tiers:

| Tier | Meaning | Count | Cases |
| ---- | ------- | ----- | ----- |
| **A** | Golden is **provably wrong** — arithmetic or physics error in the GT itself | **5** | 1303, 124, 1365, 1332, 1496 |
| **B** | **Graded sink ≠ terminal ask** — the ask forbids the graded answer's form | **1** | 867 |
| **C** | **Unpinned** convention/model — two defensible readings differ by >1 % | **5** | 927, 1230, 1478, 759, 579 |

Tier A is the priority: those goldens are wrong training targets and will actively teach bad physics.

---

## 3. Unusable cases (BLOCKER)

### Tier A — golden provably wrong

| # | Case | Problem | Required fix | Equations used |
| - | ---- | ------- | ------------ | -------------- |
| 1 | **case_1303**<br>Photonics — laser transparency | Golden reports the **upper-state density N₂**, not the **inversion ΔN** the question asks for. `solution_process` Step 5 literally writes "…then the inversion density ΔN = N₂ − N₁", then Step 6 substitutes N₂ and never subtracts. Golden 2.31351e27; true ΔN = **8.150107e26** (+183.9 %). Proof: at the golden's implied split (N₂=3.0628e27, N₁=7.4925e26) the net gain is **+1.0054e5 m⁻¹**, not zero — that is not transparency. 5/5 Grok runs gave 8.150e26 and were failed. | Set `final_answer` = **8.15011e26** m⁻³; fix Steps 6/11 to ΔN = N_tot(σ_abs−σ_em)/(σ_abs+σ_em). Or reword the ask to "upper-laser-level population density" — but then stop calling it an inversion. | g = σ_em N₂ − σ_abs N₁ = 0; N₁+N₂ = N_tot; N₂ = N_tot σ_abs/(σ_abs+σ_em); ΔN = N_tot(σ_abs−σ_em)/(σ_abs+σ_em) |
| 2 | **case_124**<br>GR — Hawking evaporation | Golden uses **N = 27 species in the mass-loss constant α** but the **single-species** formula for the luminosity — silently dropping the 27. Verified: single-species P = **1.684686e6 W** = golden exactly; with N=27, P = **4.548653e7 W**, which is also exactly what the golden's own ODE requires (αc²/M² = 4.548653e7). The golden violates its own `dM/dt = −P/c²` by a factor of 27.000. Grok trial 3 gave the correct 4.556e7 and was failed. | Set `final_answer` = **4.54865e7** W; fix Steps 19/21 to P = N·ħc⁶/(15360πG²M²). Also add k_B to the constants block (σ_SB is supplied but unusable without it). | T_H = ħc³/(8πGMk_B); A = 16πG²M²/c⁴; P = NσAT_H⁴ = Nħc⁶/(15360πG²M²); dM/dt = −α/M²; M³ = M₀³ − 3αt |
| 3 | **case_1365**<br>Quantum — thermal-loss channel capacity | Golden uses the **wrong argument** in the bosonic entropy: g₂((1−η)n̄) = 0.80235 instead of g₂(n̄) = 4.54455. The subtracted entropy is that of the **environment thermal input mode** (n̄ = 8.0901), not of the output added noise. Golden 4.43642 vs correct **0.69422** (+539 %). Verified two ways: closed form, and an exact Gaussian symplectic computation of I_c for a TMSV probe (residual eigenvalue → 8.090100 = n̄). Collateral: the case's "refute the textbook's <3 bit claim" payload inverts — 0.694 does not contradict it. | Set `final_answer` = **0.6942**; correct the equation to Q ≥ max{0, log₂[η/(1−η)] − g₂(n̄)}. **Mirror into the corpus equation** — every thermal-loss-channel case inherits this bug. | Q ≥ log₂[η/(1−η)] − g(n̄); g(x) = (x+1)log₂(x+1) − x log₂x; σ_AB symplectic eigenvalues |
| 4 | **case_1332**<br>MHD — Braginskii ion viscosity | Golden inserts a **spurious √2** in the ion–ion collision time (that is the *electron* normalization: τ_e carries 4√(2π), τ_i carries 4√π — the like-particle reduced mass makes τ_i *larger*, not smaller). Golden 31.8207 vs correct **45.00 Pa·s** (−29.3 %, exactly 1/√2). Confirmed against three independent NRL forms (τ_i = 6.3366e-4 / 6.3515e-4 / 6.3312e-4 s, all agreeing to <0.2 %). Prompt names "Braginskii" explicitly, so the convention is pinned and the golden violates it. | Set `final_answer` = **45.00** Pa·s; remove the √2 from τ_i. Also delete "hydrogen" from the prompt — it contradicts the given Z = 3.0 and m_i = 23.45 u. | η₀ = 0.96 n_i k T_i τ_i; τ_i = 12π^{3/2}ε₀²√m_i (kT_i)^{3/2}/(n_i Z⁴e⁴ lnΛ) |
| 5 | **case_1496**<br>Astrophysics — ambipolar diffusion | Golden drives the drift with magnetic **pressure** B²/(2μ₀) instead of the Lorentz force density B²/(μ₀L) — giving **exactly 2×** the standard timescale. Golden 3.64206e16 s vs correct **1.82103e16 s** (ratio 2.000000). The prompt's own physics statement ("field frozen to the ions, neutrals drift through under mutual drag") *is* the j×B-vs-drag balance, which yields the un-doubled form. 5/5 Grok runs gave 1.821–1.824e16. | Set `final_answer` = **1.82103e16** s; fix Step 4 to use B²/(μ₀L). | η_AD = B²/(μ₀γρ_iρ_n); t_AD = L²/η_AD = μ₀γρ_iρ_nL²/B²; ρ_n = 2m_p n_n; ρ_i = m_p n_i |

### Tier B — graded sink ≠ terminal ask

| # | Case | Problem | Required fix | Equations used |
| - | ---- | ------- | ------------ | -------------- |
| 6 | **case_867**<br>Photonics — fiber V-number | **Graded sink ≠ ask.** The prompt's only ask is verbatim: *"determine whether the fiber is single-mode at this wavelength. State your answer as either 'single-mode' or 'multi-mode'."* That second sentence does not merely fail to request a number — it **affirmatively forbids one** by fixing the answer format to a two-element categorical set. `final_answer` is the **intermediate V-number 145.683** with `answer_unit: ""`. The golden's own Step 12 answers correctly ("highly multimode") and then exports the wrong sink. All 5 Grok runs answered "multi-mode" — physically correct (V = 145.68 ≫ 2.405, ≈10 600 guided modes) *and* compliant with the stated format — and were failed 5/5. `question_type` is "numerical" on a categorical ask. | Change the terminal ask only, leaving all data, stressors and GT untouched: replace the last sentence with *"compute the fiber's V-number (normalized frequency) at this wavelength, to four significant figures"*, keeping `final_answer` = 145.683. The single-/multi-mode determination is then correctly demoted to an implicit never-stated check. | V = 2πa·NA/λ; single-mode iff V < 2.405; M ≈ V²/2 |

### Tier C — unpinned convention / model (>1 % fork)

| # | Case | Problem | Required fix | Equations used |
| - | ---- | ------- | ------------ | -------------- |
| 7 | **case_927**<br>CMP — Laue diffraction condition | The **sign convention of the Laue residual is not pinned** and the two textbook forms differ by 2\|G\|² = **8.31 %**: Kittel's final form 2k·G − \|G\|² = −1.9910e24 (golden) vs the Ashcroft–Mermin k′ = k + G form 2k·G + \|G\|² = −1.8255e24. A word-by-word search of `input_text` finds **no** defining relation, no "using Δ ≡ …", no sign convention, no k_out expression — the entire ask is the bare phrase *"Calculate the scalar quantity that tests the diffraction condition for this reflection."* Both residual forms are canonical readings of it. | Pin the quantity in the ask: *"Calculate the Laue residual Δ ≡ 2 k_in·G − \|G\|² for this reflection. Report your answer in m⁻² to four significant figures in scientific notation."* Keep both the −330.0 Å⁻¹ and \|k_in\| = 698.2 Å⁻¹ stressors unchanged — they work as designed. | Δ = 2k_in·G ∓ \|G\|²; \|k_out\|² − \|k_in\|² with k_out = k_in + G |
| 8 | **case_1230**<br>Plasma — ion thermal velocity | *"Thermal velocity"* is never defined, and the standard conventions differ by **41–73 %**: golden's 1-D rms √(k_BT/m) = 4.51632e4; most-probable √(2k_BT/m) = **6.38714e4** (Chen's *Introduction to Plasma Physics*, and most plasma-kinetics texts); 3-D rms √(3k_BT/m) = 7.82262e4. No supplied datum discriminates — all four candidate formulas consume exactly the same three inputs (T, A, e), so **nothing is inert under the rival reading**. 5/5 Grok used √(2k_BT/m), executed it correctly (ratio to golden = 1.41420 = √2), and were failed. Purely definitional. | Pin it: "Determine the one-dimensional thermal speed of this ion species, defined by v_th = √(k_BT/m)." Keep 4.51632e4. | m = A·u; E = e·T[eV]; v_th = √(k_BT/m) |
| 9 | **case_1478**<br>Comp. physics — LDA correlation energy | *"Within the local-density approximation (LDA)"* names a **class, not a functional**, and supplies no coefficients anywhere. The golden silently uses **Chachiyo (2016)**, a modern non-default form. At 4 s.f. with a 1 % gate, the parametrization *is* the answer. The three de-facto standards all fail the gate: PZ81 −0.0184649 (**1.327 %**), PW92 −0.0184696 (**1.352 %**), VWN5 −0.0184426 (**1.205 %**) — and, decisively, they agree **with each other to 0.146 %** and all sit outside the gate on the same side. The golden is the lone outlier, not one option among a scattered set. 5/5 Grok used PZ81. | Name the functional: "Use the Chachiyo (2016) LDA correlation parametrization ε_c(r_s) = a ln(1 + b/r_s + b/r_s²) with a = (ln2−1)/(2π²) and b = 20.4562557." Keep −0.0182231 Ha. (Alternative: retarget the golden to PW92, −0.018470, and name it.) | ε_c^PZ = γ/(1+β₁√r_s+β₂r_s); ε_c^PW92 (Padé-log); ε_c^Chachiyo = a ln(1+b/r_s+b/r_s²) |
| 10 | **case_759**<br>Semiconductors — breakdown field | The scaling **exponent p = 2.5 is nowhere in the prompt** and nothing selects it. A single anchor point (1.12 eV → 1e7 V/m) is consistent with **every** exponent — one point cannot determine a power law. The Hudgins-type law has **two branches** — E_c ∝ E_g^2.5 (indirect) and E_g^2.0 (direct) — and the gap type is never stated: 2.58121e8 vs **1.34728e8 V/m, a 91.6 % spread**. p = 2.0 is not an exotic invention but the other branch of the very same empirical law, applicable to direct-gap wide-bandgap materials — exactly what a 4.111 eV material with κ = 1.5 W/(m·K) could be. Grok picked p ∈ {1, 1.5, 1.5, 2}; none could recover 2.5 from the text. | Add the relation verbatim: *"This material has an **indirect** bandgap; use the empirical scaling E_BD = 1.0×10⁷·(E_g/1.12 eV)^2.5 V/m."* Stating "indirect gap" alone suffices only if the Hudgins law is also named; pinning the closed form is safer. | E_BD = 1e7·(E_g/1.12 eV)^p V/m |
| 11 | **case_579**<br>Soft matter — micelle aggregation number | **Rounding convention unpinned, and the gap exceeds the gate.** Exact model output N = **61.5964** — fractional part 0.5964, i.e. the value sits on the *wrong* side of the half-integer for the golden. The prompt says only *"Report your answer as an integer"*; the truncate rule the golden invokes appears **only in `solution_process`**, invisible to the solver. Nearest-integer is the default reading and gives 62: \|62−61\|/61 = **1.639 % > 1 %** ⇒ automatic fail. All 5 Grok runs took the default. | Re-fabricate so floor and round coincide comfortably: keep v_tail = 521.5 Å³ and set l_tail = **19.66 Å** ⇒ N = 61.03 (floor = round = 61, both conventions inside 1 %). Alternative one-line patch: append "report the largest whole number of tails that fits inside the core (i.e. truncate)". **Do not** merely flip `final_answer` to 62 — that just penalises the opposite convention. | V_core = (4/3)πl_tail³; N_agg = V_core/v_tail |

### 3.4 Cleared on review — rev 1 blocker calls that did **not** survive

These 13 were flagged BLOCKER in rev 1 and overturned. Each is now **MINOR** (see §4): the stump is real and the case grades correctly. The "why the call failed" column is the finding that killed the original accusation.

| Case | rev-1 charge | Why the call failed | Residual (now MINOR) |
| ---- | ------------ | ------------------- | -------------------- |
| **case_1136** — Troyon beta | sink ≠ ask (β_N vs β_max) | **Nomenclature defect, not ground-truth defect.** β_N does drift toward 2.800 under the strict definition, but the graded 4.000474 = β_max in % is uniquely determined by the stated data and is not a wrong answer to anything. | Rename the sink to "β_max, in percent"; set `answer_unit` = `%` |
| **case_1170** — ¹H Larmor | inverted authority stressor | All prosecution numbers confirmed (γ = 2.010e8 is −24.9 % off the proton value and matches no nuclide) — but that is a **design preference, not a defect**. Stated data governs; the case grades consistently. | Prefer planting wrong values on the *stale* source; not blocking |
| **case_932** — ⁶⁰Co decay | impossible half-life | Same class: 951.2 s matches no ⁶⁰Co state, but nothing establishes that the graded λ is unreachable from the stated data. | Strip the nuclide identity, or keep as a deliberate authority trap |
| **case_204** — acceleration onset | flatness contradiction | The rival (0.7735) **discards a supplied measurement**, and the premise that flatness contaminates the golden is physically false — the acceleration condition uses Ω_m and Ω_Λ directly, not Ω_k. | Delete one of the two flatness assertions |
| **case_586** — Kerr efficiency | extremal vs a = 0.998M | Both branches reproduced exactly (0.42265 / 0.320994), but the UPHELD bar requires the prompt **cannot** select — and "maximally rotating (extremal)" does select a = M. | Delete the redundant "a = 0.998 M (nearly extremal)" clause |
| **case_809** — PLL ω_n | type-II vs type-I | The 841.9× (= √R) spread is real, but only the golden's route consumes the stated K_pd unit; the rival requires overriding a supplied datum as a typo. | Reconcile the topology wording with K_pd's stated units |
| **case_1397** — KCL junction | unit contract + undecidable | `final_answer` is arithmetically exact, and −5.81954 A **is** −5819.54 mA — a unit *label* mismatch, not a physics error. | Set `answer_unit` = "mA" to match the prompt's "in milliamperes" |
| **case_102** — Airy isostasy | unit contract + fill density | −1659.37 is exactly h·ρ_c/(ρ_m−ρ_c) and is the physically correct **signed** result under the golden's declared "z upward positive" frame; a surface depression is compensated by an anti-root. | Reconcile `answer_unit` ("m") with the prompt's "in kilometers" |
| **case_1492** — metamaterial ρ_eff | unpinned constitutive model | The 16.8 % gap is **entirely a normalization the prompt explicitly fixes** — *"relative to the host air density ρ₀"* — and the rival normalization contradicts its own ω→0 limit. | Write the constitutive model out explicitly |
| **case_113** — spectral index | slow-roll convention | **The two formulas are the same result in two labellings.** With ε_V = 0.0218, η_V = −0.0478 ⇒ η_H = η_V − ε_V = −0.0696, and 1 − 4(0.0218) + 2(−0.0696) = **0.7736 = the golden identically**. No conflict exists. | Define ε and η explicitly |
| **case_1158** — adiabatic compression | γ = 1.381 vs 7/5 | The 4.77 % gap is real, but a gap only kills the case if the prompt fails to select — and the golden's route is the one the prompt's ideal-diatomic framing picks. | State that the 2021 measurement is context only |
| **case_264** — Hooke's law | sign convention | The prompt **does** select: the route carries the sign through the stated signed extension. Models that answered +561.782 dropped the input's sign rather than adopting a different axis. | Append an explicit sign convention for safety |
| **case_56** — piezoelectric V | sign convention | Same: the sign is delivered by the stated signed input through the canonical g₃₃ relation. The models that answered +62.86 dropped the input's sign. | Pin the poling direction for safety |

---

## 4. Usable but flawed (MINOR — keep, fix at leisure)

These pass the 1 % gate and the stumps are real, but each carries a defect worth repairing.

**24 cases total: the 11 below, plus the 13 cleared in §3.4** (1136, 1170, 932, 204, 586, 809, 1397, 102, 1492, 113, 1158, 264, 56 — their residual fixes are in that table's last column). Three of the cleared cases are worth prioritising because their residual is a one-line metadata fix that would otherwise trip a unit-aware grader: **1397** (`answer_unit` "A" vs prompt "milliamperes") and **102** (`answer_unit` "m" vs prompt "kilometers"), alongside **409** below.

| Case | Issue | Fix |
| ---- | ----- | --- |
| **case_409** — Abbe resolution | **Unit contract broken** (same bug class as 1397/102): prompt says *"Report your answer in nanometres"*, `final_answer` = 1.30956e-7 with `answer_unit` = "m" — a **10⁹× mismatch**. Physics and value are correct, so this is only fatal if the grader is not unit-aware. Also "coherent radiation" pushes solvers to λ/NA (100 % off). | Make prompt and `answer_unit` agree; replace "coherent radiation" with "quasi-monochromatic illumination". |
| **case_156** — magnetic anisotropy | Golden transposed digits in the angle conversion: it used π−θ = 0.0874926 rad (= 5.0130°) instead of 0.0872926 rad (= 5.0015°). Correct value **103.749 J/m³**; golden is +0.458 % — inside the gate, so the stump survives. | Set `final_answer` = 103.749; fix Steps 6/12/14–17. |
| **case_1033** — tidal heating | Golden truncated n to 4 s.f. **before raising it to the 5th power**, propagating 0.028 % into 0.138 %. Correct **11.7511 W**; golden 11.7349 (passes). At the requested 4 s.f. the right answer is 11.75, not 11.73. | Recompute with full-precision n; set `final_answer` = 11.7511. |
| **case_900** — white-dwarf degeneracy pressure | Golden value correct to 3e-4 %. But the prompt calls the gas "ultra-relativistic" when x = p_F/m_ec = **0.266** — the UR limit gives 5.98e19 Pa, **4.82× off**. Decided in the golden's favour only by the next clause ("full relativistic energy-momentum relation"). The planted non-rel estimate (1.5e22 Pa) is also wrong by **1180×**. | Delete "ultra-relativistic"; correct the decoy estimate to ≈1.271e19 Pa; delete the wrong "order of magnitude" gloss in Step 8. |
| **case_1213** — reactor buckling | "One-group **diffusion/age** theory" is loose; the slash invites the full age-diffusion transcendental, whose root is **3.17551 m⁻² (−7.4 %)**. 5/5 Grok took that branch. Golden's migration-area form is canonical, so decidable. Also the L_d stressor moves the answer only 0.76 % — no teeth. | Say "modified one-group with M² = L_d² + τ_age"; widen the L_d decoy to >1 %. |
| **case_1131** — reactor buckling | Same class: "the one-group analysis **below** is sufficient" dangles (no analysis is in `input_text`). Competing age-diffusion root = 5.7798 m⁻² (**−6.6 %**); 5/5 Grok took it. | Replace with an explicit model pin. |
| **case_1417** — phonon boundary scattering | Factor-of-2 convention unpinned: golden's ν = v_s/L vs the mean-chord ν = v_s/2L (**−50 %**); 4/5 Grok took the latter. Golden's form is the canonical Casimir/Callaway reading, so not fatal. | One-line pin: "ν_B ≡ v_s/L, the inverse single ballistic transit time". |
| **case_1276** — ring resonator linewidth | Datum mislabelled: "free spectral range (in wavelength) λ_FSR = 1.984066e6 nm" is really the round-trip optical path n_gL = 1.984 mm. Under the literal reading the case is uncomputable (needs the operating λ); 2/5 Grok fabricated λ = 1550 nm. Self-refuting, so uniquely decodable. | Relabel as "round-trip optical path n_gL = 1.984066 mm" or "ν_FSR = 1.5110e11 Hz". |
| **case_286** — DLVO stability ratio | Golden exact. Residual: the supplied a = 50 nm and κ⁻¹ = 9.6 nm are exactly and only the inputs of the Reerink–Overbeek prefactor, giving W/(2κa) = 8.499e4 — **10.4× lower** and defensible. Approximation level not pinned. | Append: "Use the sharp-barrier (Arrhenius) form; neglect the 1/(2κa) prefactor." |
| **case_784** — mode-locked f_rep | Prose typo only: Step 11 prints the denominator as 0.35447772 vs the correct 0.354468972. `final_answer` is exact. | Correct the printed intermediate. |
| **case_1750** — TCP dose–response | Golden exact and canonical. But the TCP model is unnamed, and the *linear*-logit form (same TCP(D₅₀)=½ and same γ₅₀ slope) gives 0.005526, a **factor 4.7** away; 3/5 Grok took that branch — so this is not a clean stump. Also Step prints the dose ratio as 1.733510 vs the true 1.733712. | Name the model: "use the log-logistic TCP = 1/[1 + (D₅₀/D)^{4γ₅₀}]"; fix the printed ratio. |

---

## 5. Clean cases (OK — real stumps, no action)

| Case | Physics | Why the stump is real |
| ---- | ------- | --------------------- |
| **case_196** — Strömgren sphere | R = (3S_*/(4πα_B n_H²))^{1/3} | Grok took the superseded 1965 α_B (+10.2 %) or botched the cube root. Stressors (yr→s, stellar-wind decoys) all handled correctly by the golden. |
| **case_1007** — Petschek reconnection | M = π/(8 ln S) | Model-selection trap (Sweet–Parker vs Petschek) correctly pinned by "the shock structure that develops"; contradictory S vs L·v_A/η resolved by "is **measured** to be". Only 2/5 Grok found it. |
| **case_677** — Fabry–Pérot FSR | ν_FSR = c/(2nd) | Grok's failures were pure exponent slips (8.042e6 vs 8.042e9) from the correct formula. |
| **case_653** — Peierls–Nabarro stress | τ_PN = 2G e^{−2πw/b} | The prompt's own edge/screw note pins the 2G prefactor. Grok dropped the factor 2 (153 Pa) or wrongly imported 1/(1−ν) (231/462 Pa). |
| **case_392** — reactor buckling | B_m² = (k∞−1)/(L²+τ) | Clean. (Note: 2/5 Grok trials already graded correct, so this is at most a 3/5 stump.) |

---

## 6. What was verified first-hand

Beyond the eight parallel audits, the following were re-computed directly by the lead auditor, and every one confirmed the finding:

| Check | Result |
| ----- | ------ |
| case_124 Hawking power | single-species P = **1.684686e6 W** = golden exactly; N=27 gives **4.548653e7 W**; energy-conservation cross-check αc²/M² = 4.548653e7 ⇒ golden violates its own ODE by 27.000× |
| case_1303 transparency | N₂ = **2.313505e27** = golden exactly; ΔN = **8.150107e26**; at the golden's implied split net gain = **+1.0054e5 m⁻¹** ≠ 0 |
| case_867 ask sentence | verbatim: *"State your answer as either 'single-mode' or 'multi-mode'"* — graded value is 145.683 |
| case_1332 Braginskii τ_i *(rev 2)* | no-√2 form back-derives the NRL prefactor to **2.078e7 vs NRL 2.09e7** (0.6 %); the √2 form gives 1.469e7 (−30 %). Confirms η₀ = **45.00 Pa·s**, golden −29.3 % |
| case_1365 channel capacity *(rev 2)* | exact 4×4 Gaussian symplectic evaluation of I_c for a TMSV probe converges to **0.6942205** with residual eigenvalue → 8.0901000 = n̄ exactly — derived from first principles, not from a citation |
| case_1478 LDA *(rev 2)* | PZ81 / PW92 / VWN5 agree **with each other to 0.146 %** and all lie outside the 1 % gate on the same side ⇒ golden is the lone outlier |
| case_1397 / 102 / 409 ask sentences | verbatim *"in milliamperes"* / *"in kilometers"* / *"in nanometres"* vs `answer_unit` = A / m / m |
| Corpus-wide unit scan (all 40) | exactly **3** prompt-unit ↔ `answer_unit` mismatches (1397, 102, 409); the other 5 unit-demanding prompts match |

---

## 7. Summary of problem classes

*(Counts are rev-2 confirmed blockers. Cases cleared in §3.4 appear in italics as MINOR, since the class is still worth an authoring gate even where it did not make the case unusable.)*

| # | Problem class | Cases | Count | Systemic fix |
| - | ------------- | ----- | ----- | ------------ |
| **P1** | **Unpinned convention / model** — two textbook-standard definitions both fit the prompt and differ by >1 % (thermal velocity, LDA functional, breakdown exponent, Laue sign) | 927, 1230, 1478, 759 · *(minor: 1492, 113, 1158, 1417, 1213, 1131, 1750, 286)* | **4 B + 8 M** | Prompt must **name the formula or convention** whenever competing standards differ by >1 %. Add an authoring gate: if the GT equation has a named-variant family, the variant must appear in `prompt_md`. |
| **P2** | **Golden arithmetic / physics error** — GT is provably wrong (dropped species factor, N₂-for-ΔN, √2, ×2, wrong entropy argument) | 1303, 124, 1365, 1332, 1496 · *(minor: 156, 1033)* | **5 B + 2 M** | Fix the goldens **and mirror into the corpus equations** (1365's g₂ bug and 1496's 2× will recur in every sibling case). Add a dimensional/limit self-check to GT build: e.g. verify `P = −c²dM/dt`, verify net gain = 0 at transparency. |
| **P3** | **Graded sink ≠ terminal ask** — `final_answer` is an intermediate, or its *form* violates the ask's stated answer format | 867 · *(minor: 1136)* | **1 B + 1 M** | Assert at export time that the graded quantity matches the ask; reject `question_type: numerical` when the ask fixes a categorical answer set ("state your answer as either X or Y"); reject `answer_unit: ""` when the value carries units. |
| **P4** | **Unpinned rounding convention** — magnitude correct, graded value differs by >1 % (floor vs round) | 579 · *(minor: 264, 56 — sign, cleared)* | **1 B + 2 M** | For integer sinks, **never fabricate a value within ±0.1 of a .5 boundary**; re-fabricate rather than pin. For signed sinks, per the standing directive, grade the invariant \|value\| or pin the convention. |
| **P5** | **Implausible constant dressed as authoritative** — a named nuclide/constant carries a value far from its accepted one | *(minor: 932, 1170, 1158)* | **0 B + 3 M** | Cleared as blockers (stated data governs), but still worth a rule: an authority-insertion stressor built on a named nuclide, isotope, or fundamental constant should plant the wrong value on the **stale** source. |
| **P6** | **Self-contradictory case data** — prompt asserts a model its own numbers strain | *(minor: 204, 586, 809)* | **0 B + 3 M** | All three cleared: the prompt does select in each. Still add a cheap consistency gate — flatness ⇒ ΣΩ = 1; "extremal" ⇒ a = M; declared topology ⇒ dimensionally consistent gains. |
| **P7** | **Unit contract broken** — prompt demands one unit, `answer_unit` carries another | *(minor: 1397, 102, 409)* | **0 B + 3 M** | Cleared as blockers (the value is right; only the label disagrees) but **the cheapest fix in the whole report**: one regex asserting the unit named in the prompt's "report in X" clause equals `answer_unit`. **3/8 unit-demanding prompts fail this today** — and any unit-aware grader would turn all three into real false stumps. |
| **P8** | **Toothless stressor** — the planted decoy moves the answer <1 %, so it cannot discriminate | 196 (α_B ok), 392 (0.07 %), 1213 (0.76 %), 677 (0.07 %), 1492 (0.02 %), 56 (1e-6 %) | 6 | Require every stale-value stressor to move the graded answer by >1 %, else it is decoration. |

### Root-cause rollup

| Origin of defect | Blockers | Share of 11 |
| ---------------- | -------- | ----------- |
| **Golden or corpus-equation error** (P2) | 5 | 45.5 % |
| **Authoring / prompt underspecification** (P1, P4) | 5 | 45.5 % |
| **Sink/ask mismatch at export** (P3) | 1 | 9.1 % |

The rev-2 picture is materially different from rev 1: with the false alarms removed, **wrong goldens and unnamed conventions are equal-largest at 45.5 % each**, and the "self-contradictory data" and "inverted stressor" classes — 7 of rev 1's 24 blockers — collapse to zero. Those were audit artefacts, not corpus defects.

### Highest-yield fixes, in order

1. **Fix the 5 wrong goldens and mirror them into the corpus equations** (1303, 124, 1365, 1332, 1496). The 1365 entropy-argument bug and the 1496 factor-of-2 are equation-level and will recur in every sibling case built from the same functions. This is now **45 % of all blockers** and is the only class that actively teaches wrong physics.
2. **Add the "name the variant" authoring gate (P1)** — 4 blockers and 8 minors hinge on an unnamed convention.
3. **Add the unit-contract assertion (P7)** — deterministic, one regex, catches 3/40 today. Zero blockers under the current grader, but it is one grader change away from three false stumps.
4. **Add the sink-matches-ask assertion (P3)**, including the categorical-answer-set check that case_867 needs.
5. **For integer sinks, re-fabricate away from .5 boundaries (P4)** rather than pinning the rounding rule in prose.

---

## 8. Bottom line

**29 of 40 cases (72.5 %) are usable** — 5 clean and 24 with cosmetic-to-moderate flaws that still pass the 1 % gate.

**11 of 40 (27.5 %) are false stumps.** In each of these Grok's physics was correct or defensible, and it was failed by a defect in the case: a wrong golden (5), an unnamed convention (5), or a graded sink whose *form* the ask forbade (1). Training on this set as-is would reward the policy for reproducing five wrong physics results — a dropped 27-species factor in Hawking luminosity, N₂ mislabelled as a population inversion, a √2-wrong Braginskii ion viscosity, a 2× ambipolar diffusion timescale, and a 539 %-wrong thermal-loss channel capacity. Those five are the ones that matter most: they are equation-level and will recur in every sibling case built from the same corpus functions.

**On rev 1's 60 % figure.** It was wrong, and the way it was wrong is instructive. Thirteen of the twenty-four calls did not survive a defense pass whose only instruction was "try to overturn this." The two failure modes were (i) auditing `solution_process` instead of `final_answer` — a display slip in a worked step is invisible to the grader — and (ii) declaring a route ambiguous without applying the data-inertness test: if the rival route leaves supplied numbers unused, the prompt *has* selected. A >1 % fork between two readings is necessary but not sufficient to condemn a case; several cleared cases had confirmed forks of 4.8 %, 31.7 %, even 152 %. Any future audit round should run the same two-sided procedure before its headline number is quoted.

---

# Part II — Is `make_question_multistep: 0.2` the problem? (cross-round analysis, rounds 3/4/5)

## 9. Headline answer

**No. The flag is not what is hurting you, and setting it to 0 would change nothing.**

The proof is a natural experiment already in your data. Rounds 3 and 4 were generated **before the multistep feature existed** (`a1b8fdcc2` "add stressor of dynamics and multisteps", 2026-08-02; `f38f9561e` gated it on a verified `y_as_x` allowlist and created `multistep_verified_edges.json`, 2026-08-03). Both rounds contain **zero** chained cases — every record is `_seeds_case_1_1` with a single backing function, and the literal string `multistep` occurs in 0/151 and 0/150 records. Yet both rounds exhibit **the same defect taxonomy, in the same proportions, as round 5.**

A cause that is absent in two rounds cannot explain defects those rounds share with the third.

## 10. Cross-round comparison

| | Round 3 (151) | Round 4 (150) | Round 5 (40) |
| - | ------------- | ------------- | ------------ |
| Defective cases | 47 (31.1 %) | 54 (36.0 %) | 35 (87.5 %) |
| of which BLOCKER | 19 | 33 | **11** *(rev 2; was 24)* |
| **MULTISTEP-caused** | **0 / 47 (0 %)** | **0 / 54 (0 %)** | **0 / 11 blockers** |
| **VALUE/RANGE-caused** | 7 / 47 (14.9 %) | 8 / 54 (14.8 %) | 8 / 35 (22.9 %) |

*Round 5's higher headline **defective** rate is partly a bar difference — this audit counted every cosmetic worked-step slip — and partly a 40-case sample. The **class distribution** is the comparable quantity, and it is stable.*

*Two rev-2 caveats on this table. (1) Round 5's blocker count is now 11, which brings its blocker rate (27.5 %) into line with rounds 3 (12.6 %) and 4 (22.0 %) rather than towering over them — the original 60 % was largely an artefact of a one-sided audit. (2) Rounds 3 and 4 were scored by the same one-sided procedure and have **not** been re-audited; their 19 and 33 blocker counts should be treated as upper bounds until they get the same defense pass. **The conclusion of Part II is unaffected and in fact strengthened**: multistep remains implicated in 0 blockers across all three rounds, and the shrinking of round 5's count removes the only round that looked anomalous.*

### Defect classes by round (share of that round's defects)

| Class | R3 | R4 | R5 |
| ----- | -- | -- | -- |
| **P1 unpinned convention** | 25.5 % (12) | 27.8 % (15) | **31.4 % (11)** |
| **P2 golden wrong** | 21.3 % (10) | 14.8 % (8) | 20.0 % (7) |
| **P3 sink != ask** | 19.1 % (9) | 22.2 % (12) | 5.7 % (2) |
| P7 unit contract | 10.6 % (5) | 9.3 % (5) | 8.6 % (3) |
| P8 other (degenerate / noise / missing datum) | 14.9 % (7) | 11.1 % (6) | 0 % |
| P6 incoherent data | 4.3 % (2) | 5.6 % (3) | 11.4 % (4) |
| P4 sign / rounding | 4.3 % (2) | 5.6 % (3) | 8.6 % (3) |
| P5 inverted stressor | 0 % | 3.7 % (2) | **8.6 % (3)** |

**P1 is the single largest class in all three rounds.** It has nothing to do with chaining or with value ranges — it is prompt text failing to name the convention or model the GT used.

## 11. Round 5's multistep cases, specifically

The exported cases record no multistep marker, so the lane was reconstructed by matching each case's backing function against the 143 verified `y_as_x` edges. The detector validates on `case_1276`, whose sink `photonics_cavity_linewidth_fn` is the exact downstream of the allowlist edge `ring_resonator_finesse -> photonics_cavity_linewidth_fn` (compute finesse, feed into linewidth).

| | multistep candidates (6) | all other cases (34) |
| - | ---------------------- | -------------------- |
| BLOCKER | 2 — `case_124`, `case_1158` | 22 |
| MINOR | 3 — `case_1276`, `case_1213`, `case_1131` | 8 |
| OK | 1 — `case_392` | 4 |
| **blocker rate** | **33 %** | **65 %** |

Chained candidates are **half as defective** as the rest. Neither of their two blockers is a routing failure: `case_1158` is an unpinned gamma (a stressor-semantics defect) and `case_124`'s lost factor-27 sits inside a single Hawking function.

*Caveat: `knowledge_points` is an LLM-generated label and is unreliable in ~10 % of cases — `case_156`, `case_1478` and `case_204` are all mislabelled "Renormalization Group Evolution". The detector therefore has label noise, but not enough to reverse a 33 % vs 65 % gap.*

## 12. The flag that **is** doing what you feared multistep would do

Round 3 contains 5 BLOCKERs plus 1 MAJOR in which **the graded sink is not the terminal ask because a frame-change was bolted on in prose to a frame-free GT**: `case_1232` (`torricelli`), `case_1360` (`hele_shaw`), `case_2779` (`fisher_kpp_wave_speed`), `case_2799` (`slow_light_group_index`), `case_492` (`klein_gordon_dispersion`). None of those functions has an observer or boost parameter, so the prompt asks for a moving-frame quantity while `final_answer` is the lab-frame value.

That is Hypothesis A's exact signature — produced by the **frame-change flag**, not by multistep. The operative risk is therefore the reverse of the owner's worry: **multistep is safe today because its allowlist is verified, while the ungated P3 surface it would share is already being exploited by another flag.** Land the terminal-ask <-> graded-sink assertion before raising the multistep probability.

## 13. The input-range JSON and the chosen ranges

**Partly implicated — a real but secondary lever, and one specific sub-mode is a genuine new regression.**

Value-caused defects are stable at ~15 % of defects in rounds 3 and 4 and rise to ~23 % in round 5. The sub-modes that fire across all rounds:

| Sub-mode | R3 | R4 | R5 |
| -------- | -- | -- | -- |
| Out-of-validity-regime draw | `case_62` (Delta' > 0 kills the root), `case_97` (M 30 orders below floor), `case_114` (joint gamma*t = 6.8e4) | `case_1` (t >> t_c), `case_199` (alpha = 517498 vs max 2.0), `case_1948` (j = 5.96, n = 54) | — |
| Cross-input incoherence | `case_25` ("opaque" slab with tau = 4.117) | `case_1385` (f vs Re/eps), `case_2957` (F_inc vs L*/a by 1.5e5), `case_1547` (r_s = 144.2 m inside a = 0.56 m) | **`case_204`, `case_586`, `case_927`, `case_809`** |
| Degenerate / toothless draw | `case_147` (GT = 1.000 for every input), `case_18` | `case_3413` (scalar range on a matrix fn -> GT = 0), `case_440` (I >> I_c) | `case_1492`, `case_1213` |
| Ambiguity-boundary draw | `case_48` (33.4197 -> floor, 1.27 % vs a 1 % band) | `case_2620` (M_w ~ 0.62 turns a 0.037 offset into 5.95 %) | **`case_579`** (61.596, floor vs round straddles the band) |
| Wrong physical branch admitted | — | `case_3424` (`input_domain` advertises a pFET V_th0 into an NMOS-only formula) | — |
| **Named entity given an impossible constant** | **0** | **0** | **3 — `case_932` (Co-60 at 951.2 s), `case_1170` (gamma(H-1) = 2.010e8), `case_1158` (gamma = 1.381 for N2)** |

### 13.1 Two findings worth acting on

**(a) The cross-input coherence gap was knowingly left open, and round 5 duly re-exhibited it.** Round 4's Part III closed the *out-of-regime draw* sub-mode — `check_input_domain_bands` had two independent defects (wrong key, and an env var set nowhere); both were fixed and the gate is now default-on. But Part III explicitly records that **nothing binds coupled inputs**, so `case_1385`, `case_2957` and `case_1547` "would still ship today". Round 5 then produced four fresh instances of exactly that class. This is confirmed, not speculative.

The structural reason is visible in the file itself. `_physics_input_domain.json` carries a `couplings` key on 1815 of 3121 entries, but the couplings encode **single-variable bounds**, not cross-input relations. The canonical entry is literally:

```json
"couplings": ["must hold: n >= 1"]
```

Nothing in that schema can express `Omega_m + Omega_Lambda = 1`, `|k| = sqrt(kx^2+ky^2+kz^2)`, `a <= M`, or `K_pd is in A/rad when the topology is a charge pump`. The coherence class is **structurally uncatchable** as currently specified — this is a missing constraint *type*, not a mis-tuned range.

Coupling coverage does not predict defects (blocker rate 52 % with couplings vs 69 % without, n = 36), which is consistent with the couplings being near-vacuous.

**(b) "Named entity given an impossible constant" is new in round 5.** Both prior audits state this mode has no surface — round 4's because "the fabricator writes anonymous scenarios". Round 5 names Co-60, H-1 and N2 and then hands each a fabricated constant that contradicts the named entity. This is the one class where the timing evidence lines up: `_physics_input_domain.json` first lands 2026-08-04 (`ebeabca78`), is edited again in the stumped_4 fix commit (`394ce8d95`, 08-06), and was rewritten on disk at 21:24 on 08-06 — 53 minutes before round 5's stumped file was written at 22:17.

## 14. Answer to the question asked

| Question | Answer |
| -------- | ------ |
| Are these cases multistep? | **No.** R3 and R4 contain zero chained cases; R5 has ~6 candidates out of 40. |
| Is `make_question_multistep: 0.2` harming you? | **No — leave it on.** Chained candidates in R5 have a 33 % blocker rate vs 65 % for the rest, and the identical defect taxonomy appears in two rounds that had no chaining at all. |
| Is it the input-range JSON and the chosen ranges? | **Partly — about 15 % of defects in R3/R4, ~23 % in R5.** Two specific gaps: cross-input coherence (knowingly unclosed, four fresh R5 instances) and the new named-entity/impossible-constant mode (three R5 instances, zero in R3/R4). |
| Then what is actually hurting you? | **P1 unpinned convention (25–31 % of defects in every round, still ungated) plus P3 sink != ask (19–22 % in R3/R4, only partly gated).** Together they are 45–50 % of all defects across three rounds, and neither has a value or routing component. |

### Ranked actions

1. **Deterministic terminal-ask <-> graded-sink assertion.** Closes P3, closes the frame-change hole in R3, and is the precondition for safely raising the multistep probability.
2. **A cross-input coherence constraint type in `_physics_input_domain.json`.** The `couplings` field exists but only expresses single-variable bounds; it needs relations over >= 2 inputs.
3. **A named-entity constant check.** If a prompt names a nuclide, isotope, molecule or material, any constant attributed to it must match the accepted literature value — and any authority-insertion stressor must plant the wrong value on the *stale* source only.
4. **A deterministic gate for P1.** Currently LLM-judged via C43's trigger vocabulary; it is the largest class in all three rounds and the only one that has never been closed.
5. **Leave `make_question_multistep` at 0.2.**
