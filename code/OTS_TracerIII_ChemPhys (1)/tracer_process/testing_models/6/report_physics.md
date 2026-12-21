# Physics Stump Audit — round 6 (170 cases, Grok 4.3)

*Part I: case-level audit (170 cases). Part II: root-cause attribution of all 34 confirmed blockers from rounds 5 and 6 to equation code / docstring / system prompt / audit gate. Part III: concrete remediation patches.*

**Date:** 2026-08-07
**Corpus:** `tracer_process/testing_models/6/` — `stumped_physics_all.json` (46) + `stumped_physics_all_b.json` (+63 new) + `stumped_physics_all_c.json` (+61 new) = **170 distinct cases**
**Model under test:** Grok 4.3 · **Grading rule:** model passes if within **1 % relative** of `final_answer`

> The `_b` and `_c` files are cumulative supersets (109 and 170 records). The 46 and 109 overlapping records were verified byte-identical on `input_text` and `final_answer` and were audited once, not re-audited.

---

## 1. Method

Every case was independently re-derived from `input_text` alone — **not** by replaying `solution_process` — with real numerics, then compared against `final_answer` at the 1 % gate. The question asked of each case:

> Would a competent physicist, reading **only** `input_text`, land within 1 % of `final_answer`?

If yes → the stump is **real**. If no → the stump is **false** and the case is unusable as RLVR signal.

**Stressors are features, not defects.** Every case is deliberately loaded with planted traps: stale-authority values ("an older calibration report lists…"), irrelevant constant dumps, cross-domain distractors, red-herring geometry, unit mixes, and cognitive-load preambles ("before computing, sketch the potential…"). A trap the golden *resists* is a working stressor and was scored OK. A case was failed only when the **golden itself** consumed the trap, or when the case left the intended answer genuinely unreachable.

### 1.1 Two-sided procedure

Round 5's original audit reported a 60 % blocker rate that did not survive scrutiny, so this round used a **two-sided** procedure from the start:

1. **Prosecution.** 41 parallel auditors, 4–5 cases each, each reading only its own slice. Default verdict OK; a BLOCKER required numerically demonstrating the failure and re-deriving by a second independent route.
2. **Defense.** Every BLOCKER was then handed to a *fresh* physicist who had not seen the first analysis, was given the accusation verbatim, and was instructed to **overturn it if honestly possible** — re-verifying every number rather than trusting the prosecution's arithmetic.
3. **Tie-break.** Where prosecution and defense both argued competently (case_1467), a third domain specialist ruled.

**37 blocker candidates were raised; 14 did not survive (37.8 % false-alarm rate).** Three tests decided the reversals:

| Test | Rule |
| ---- | ---- |
| **Graded-value** | Only `final_answer` is graded. A wrong intermediate inside `solution_process` is cosmetic, never a blocker. |
| **Data-inertness** | If the rival reading leaves supplied numbers unused while the golden's route consumes them, the prompt **has** selected — the case is not ambiguous. |
| **Well-posedness** | A synthetic value that merely looks physically odd (η > 1, a half-life matching no isotope) is a defect only if it makes the asked quantity ill-defined or forces a competent model to answer something else. |

A **>1 % fork between two readings is necessary but not sufficient** to condemn a case. Several overturned cases had confirmed forks of 4.8 %, 20.8 %, even 152 % and were still usable, because the prompt's own data selects the route.

The bar for BLOCKER is: `final_answer` provably wrong on the stated data; **or** the prompt genuinely cannot select between routes differing by >1 %; **or** the asked quantity is ill-defined / its answer format contradicts the graded value.

---

## 2. Verdict summary

| Verdict | Count | Share |
| ------- | ----- | ----- |
| **BLOCKER — unusable, remove or fix before training** | **23** | **13.5 %** |
| MINOR — usable as-is, fix at leisure | 81 | 47.6 % |
| OK — clean, real stump | 66 | 38.8 % |
| **Total** | **170** | 100 % |

**147 of 170 cases (86.5 %) are usable.** 23 (13.5 %) are false stumps — Grok's physics was correct or defensible and it was failed by a defect in the case.

### 2.1 By batch

| Batch | File | Cases | BLOCKER | MINOR | OK | Blocker rate |
| ----- | ---- | ----- | ------- | ----- | -- | ------------ |
| A | `stumped_physics_all.json` | 46 | 7 | 24 | 15 | 15.2 % |
| B | `_b.json` (new records) | 63 | 10 | 27 | 26 | 15.9 % |
| C | `_c.json` (new records) | 61 | **6** | 30 | 25 | **9.8 %** |
| **All** | | **170** | **23** | **81** | **66** | **13.5 %** |

Batch C is the cleanest of the three at 9.8 %, and it is also the newest — consistent with the corpus improving, though 61 cases is a small enough sample that the A/B/C spread (15.2 / 15.9 / 9.8) is not decisively a trend.

### 2.2 Candidates vs confirmed

| Batch | Raised | Overturned | Confirmed |
| ----- | ------ | ---------- | --------- |
| A | 11 | 4 | 7 |
| B | 14 | 4 | 10 |
| C | 12 | 6 | 6 |
| **All** | **37** | **14 (37.8 %)** | **23** |

### 2.3 Comparison with round 5

| | Round 5 (40 cases) | Round 6 (170 cases) |
| - | ------------------ | ------------------- |
| BLOCKER | 11 (27.5 %) | **23 (13.5 %)** |
| MINOR | 24 (60.0 %) | 81 (47.6 %) |
| OK | 5 (12.5 %) | 66 (38.8 %) |

Round 5's figures are the **revised** ones (`testing_models/5/report_physics.md` rev 2, which corrected 24 → 11 after the same defense pass). Round 6 is materially cleaner on the same bar: the blocker rate roughly halves and the clean-case share triples.

The blockers stratify into four tiers:

| Tier | Meaning | Count | Cases |
| ---- | ------- | ----- | ----- |
| **A** | Ground truth is **provably wrong** on the stated data | **10** | 195, 259, 2906, 816, 55, 1506, 3559, 304, 1236, 3395 |
| **B** | **Unreachable definition** — the governing relation is corpus-internal and never appears in the prompt | **4** | 1024, 265, 1924, 1026 |
| **C** | **Unpinned convention** — two standard readings differ by >1 % | **8** | 1067, 1210, 1447, 1467, 2245, 3242, 480, 3165 |
| **D** | **Degenerate / ill-posed data** — the answer is set by an unstated tie-break | **1** | 1298 |

Tier A is the priority: those goldens are wrong training targets and will actively teach bad physics.

---

## 3. Unusable cases (BLOCKER)

### Tier A — ground truth provably wrong

| # | Case | Problem | Required fix | Equations used |
| - | ---- | ------- | ------------ | -------------- |
| 1 | **case_195**<br>Medical — extended-SSD dose factor | **Inverse-square factor inverted.** The ask is the factor *applied to the reference dose rate*. r_cal = 95.36+26.69 = **122.05 cm**, r_tx = 97.33+7.13 = **104.46 cm**, so the treatment point is **closer** to the source and the dose rate must scale **up** — the factor must exceed 1. Golden **0.732528** is exactly the reciprocal of the correct **1.365135** (Δ = −46.3 %). Direction here is not a convention; it is signed physics. Verified twice: ratio of squared distances, and explicit fluences S/4πr² (Φ_tx/Φ_cal = 1.36513). | Set `final_answer` = **1.365135** (4 s.f. 1.365) and correct Steps 4/7 to ISCF = ((SSD₁+d₁)/(SSD₂+d₂))². If 0.7325 must be kept, the ask must be rewritten to "the ratio of squared source-to-point distances, treatment over calibration" — but then it is no longer a dose-rate correction factor. | Φ ∝ 1/r²; r = SSD + d; ISF = (r_cal/r_tx)² |
| 2 | **case_259**<br>Astro — Einstein radius | **Solar-mass unit error in the GT executor: cgs grams used as kg.** Step 4 writes "643.2 M☉ × 1.98847e30 kg = 1.279e36 kg", but 643.2 × 1.98847e30 = **1.2790e33 kg**. Feeding 1.98847e**33** (grams read as kg) reproduces the frozen answer. Golden 9.86093e-9 rad vs correct **3.11847e-10 rad** (64.3 μas) — larger by exactly √1000 = 31.621, i.e. **+3062 %**. | Fix the M☉→kg conversion in the GT executor (1.98847e30 kg, not the cgs 1.98847e33 g); refreeze `final_answer` = **3.11847e-10** rad; regenerate Steps 4/11/13. All prompt text is fine. | θ_E = √(4GM·D_LS/(c²D_L D_S)) |
| 3 | **case_2906**<br>HEP — electron–nucleus scattering | **Non-relativistic Rutherford prefactor applied at γ = 74.** At E_kin = 38.02 MeV the electron is ultrarelativistic, so 4E_kin must be replaced by 2pv = 77.05 MeV, not 152.08 MeV. Golden **6.761e-32** vs correct **2.6346e-31 m²** (Δ = −74.3 %, factor 3.897). Confirmed by five independent evaluations including an explicit Born amplitude f = 2(E_tot/c²)κ/(ħ²q²) — identical to the closed form. No reading of the prompt reaches the golden. | Replace the GT prefactor Ze²/(4πε₀·4E_kin) → Ze²/(4πε₀·2pv) with pv = βpc = 38.5242 MeV, giving **2.63464e-31 m²**. No prompt change can save the current value. | Mott/Born: dσ/dΩ = (Ze²/4πε₀·2pv)²·(1−β²sin²(θ/2))/sin⁴(θ/2) |
| 4 | **case_816**<br>Stat mech — Gibbs factor | **GT is a rounding artifact of the worked steps, not of the stated data.** The golden truncated μ = 1.6940454e-20 J → 1.694e-20 and used k_BT = 2.699168695e-21 J (the *rounded* 195.5 K) instead of the stated 1.6846279e-2 eV. Recomputed from the stated eV values at 50-digit precision: (μN−E)/k_BT = 451.246189 ⇒ g = **9.41304e195**, against the frozen 9.14955e195. In an exponential sink, a 4th-digit truncation upstream is a percent-level error downstream. | Recompute the frozen GT from the stated eV values with **no intermediate rounding**: `final_answer` = **9.41304e195**. Also repair the secondary fork: the stated k_BT = 1.6846279e-2 eV corresponds to 195.489 K, not the quoted 195.5 K. | g = exp[−(E−μN)/k_BT] |
| 5 | **case_55**<br>Mechanics — cantilever deflection | **The frozen answer is reproducible by no reading of the prompt.** The physical loading (both loads down, EI y‴(L) = +P) gives y(0.8554) = **−1.5284477e-5 m**, confirmed three independent ways (closed-form superposition; analytic quartic with integration constants; numerical BVP). The golden's own stated BVP (with its sign slip EI y‴(L) = −P) gives +1.3294e-6 m. The frozen GT matches **neither**. A brute scan over every sign/unit/parameter permutation (w, P, E, I, L, x, and both BC signs) found no combination reproducing it. | Refreeze `final_answer` to the solution of the stated BVP: **−1.528e-5 m** (full −1.5284477e-5). Separately repair the golden's Step 2/6 boundary condition, written as EI y‴(L) = −P. | EI y⁗ = w; y(0)=y′(0)=0, y″(L)=0, EI y‴(L)=±P; y_w = wx²(x²−4Lx+6L²)/24EI; y_P = −Px²(3L−x)/6EI |
| 6 | **case_1506**<br>Cosmology — reheating temperature | **h used where ħ belongs.** Step 1 converts the decay width with the Planck constant (Γ = 1.872e-14 eV / 4.1357e-15 eV·s = 4.526 s⁻¹) and then multiplies by ħ inside the square root. Net effect Γ_E → Γ_E/2π, so T_RH is low by exactly **√(2π) = 2.5066**. The prompt never instructs the use of h; it sits in a "Physical constants (CODATA 2018)" block that also supplies ħ **and** the eV→J conversion twice, so the correct route's data is fully present. | Recompute as Γ_φ(s⁻¹) = Γ_φ(eV)·e/ħ — equivalently work in natural units, k_BT_RH = α√(Γ_φ M_Pl c²) — giving **T_RH = 4.2755e10 K** (3.684 MeV). Also drop h from the constants block. | H = Γ_φ at reheating; ρ_r = (π²/30)g_*T⁴; H² = ρ/(3M_Pl²) ⇒ k_BT_RH = (90/π²g_*)^{1/4}√(Γ_φ M_Pl) |
| 7 | **case_3559**<br>Cosmology — BBKS transfer function | **Dropped factor of h in the shape parameter.** The prompt states "comoving wavenumber k = 0.7714 **Mpc⁻¹**" — plain Mpc⁻¹, not h Mpc⁻¹ — and Γ = Ω_m h is dimensionless, so the golden's q = k/Γ = 2.830475 is dimensionally inconsistent. Golden **0.015973** vs correct-on-stated-units **0.0096874** (golden is +64.9 %). Any model applying BBKS with the stated units fails the gate. | Minimal: restate the datum as **k = 0.7714 h Mpc⁻¹**, and the frozen 0.0159727 stands verbatim. (Otherwise keep Mpc⁻¹ and re-freeze at T = 0.0096874 with q = 3.88428.) Root fix: make the corpus transfer-function equation take q, or document the h-units contract. | T(q) = ln(1+2.34q)/(2.34q)·[1+3.89q+(16.1q)²+(5.46q)³+(6.71q)⁴]^(−1/4); Γ = Ω_m h; q = k/Γ |
| 8 | **case_304**<br>Quantum — hydrogen binding energy | **Sign/sink mismatch worth 200 %.** The ask is literally "Calculate the **binding energy** of the electron (in eV)", with no sign convention, no "signed", and no defining equation anywhere in `input_text`. Binding energy is by near-universal convention the **positive** energy required to ionize (as in "the binding energy of hydrogen's ground state is 13.6 eV"). The golden returns the signed level energy **−0.544228 eV**. A model giving the correct +0.5442 scores a 200.0 % relative deviation and is failed. Stressor check confirms the magnitude is unambiguous: the 1969 Ry route (0.0008 %) and reduced-mass Ry_H (0.054 %) are both inside tolerance. | One character — set `final_answer` = **+0.544228** (wording unchanged). Equivalent: reword the ask to "the energy of the n = 5 level (signed, relative to the ionization threshold)", or grade \|E\|. | E_n = −Ry/n²; B_n = −E_n = Ry/n² |
| 9 | **case_1236**<br>Comp. physics — Green–Kubo conductivity | **GT exceeds the maximum the prescribed procedure can produce, and is a round-off artifact.** Extracting the composite-Simpson weight vector on the sorted grid by unit basis vectors gives Σ\|w_i A_i\| = **5.011e31** — the supremum of \|I\| over all sign assignments — while the frozen I_gold = **2.1836e32** is 4.36× larger. Independently, ωt = 1.2–5.2e14 rad, so the last stated digit of t moves cos(ωt) by O(1): the integral is unresolvable at the stated precision. Golden 5.45476e26 vs correct-on-stated-data 6.0098e25 S/m (Δ = +807 %). | Rebuild or drop. To rebuild: put the ACF sample times in ps/fs (or set ω ∼ 10⁻³ rad/s) so ωt = O(1–10) rad and Δt ≪ π/ω. Add a **resolvability guard** to the GT builder: reject when ω·Δt ≳ 1 rad, the same class of gate as the existing catastrophic-cancellation check. | σ(ω) = (V/k_BT)∫⟨J(0)J(t)⟩cos(ωt)dt; composite Simpson on the tabulated grid |
| 10 | **case_3395**<br>Basic — spring–mass period | **The load-bearing datum is garbled by number formatting.** The golden consumed k = 651 400 dyn/cm (T = 0.0634223 s), but the printed string reads as a decimal, whose literal reading gives T = 2.0055 s — Δ = **+3062 %**. The stale-value stressor is toothless anyway: the "older" value under the same digit reading gives 0.0634418 s, only 0.031 % off, inside the gate — so the trap does nothing while the formatting bug does everything. | Print the live value as **k = 651400 dyn/cm** (or 651.4 N/m) with no decimal point, and the 1965 value as 650000 dyn/cm. In the formatter, **never apply digit-group insertion to a string that already contains a decimal point**. | T = 2π√(m/k); 1 dyn/cm = 10⁻³ N/m |

### Tier B — unreachable definition (governing relation is corpus-internal, never in the prompt)

| # | Case | Problem | Required fix | Equations used |
| - | ---- | ------- | ------------ | -------------- |
| 11 | **case_1024**<br>Astro — triple-alpha rate | **The prompt hands the model a defining equation, and the GT evaluates a different one.** `input_text` states verbatim ε₃α,CGS = A X_He³ ρ_cgs² exp(−B/T₈); the golden actually evaluates A X³ ρ² **T₈⁻³** exp(−B/T₈). A model obeying the explicitly supplied parameterization returns 0.06502 W/kg against the frozen 0.026723 — Δ = **143 %**, 243× the gate. The executed form is the physically standard rate (Kippenhahn), so the prompt is the wrong artefact. | One-token edit to `input_text`: restate as ε₃α,CGS = A X_He³ ρ² **T₈⁻³** exp(−B/T₈), matching the executed GT. (Regenerating GT without T₈⁻³ would also close it but abandons the standard rate.) | ε₃α = A X³ρ²T₈⁻³exp(−B/T₈); cgs→SI |
| 12 | **case_265**<br>Photonics — SPDC pair-rate scaling | **Non-standard relation, never stated, plus a false dimensionless label.** `input_text` only says "write down the governing rate equation", asserting a relation it never gives. The golden's R = ηP L²/λ is not a standard SPDC form (true CW-SPDC scales as d_eff²L²P/λ_p³). Equally natural groupings of the same four data give 1.51e15, 5.24e4, 1.89e9 — all ≫1 % apart. Compounding: the quantity is declared dimensionless with `answer_unit = ""`, but the combination carries **W·m** — evaluated in mW/cm/nm it gives 23.53, so 2353.09 exists only in SI. | Write the defining relation into `input_text` verbatim — "use R = η P_pump L²/λ_pump with P in W and L, λ in m" — and drop the false dimensionless claim (`answer_unit` = W·m). Or replace with a genuinely dimensionless, standard SPDC figure of merit. | R = η P_pump L²/λ_pump (corpus-internal) |
| 13 | **case_1924**<br>Photonics — OPO threshold | **Corpus-internal definition + dimensional failure.** "The dimensionless threshold pump power scaling factor P_th" appears nowhere in `input_text`. The golden's combination α n_s n_i n_p w₀²λ_sλ_i/(d_eff²L²) has dimensions m²·m²/[(m/V)²m²] = **V²**, not dimensionless — so its numeric value is **not unit-invariant** and is unreachable by any model. Any standard OPO-threshold expression carries the ε₀c/8 prefactor and lands at 19.54 W (Δ = −99.97 %). | Write the definition verbatim into `prompt_md` — "P_th ≡ α_loss n_s n_i n_p w₀²λ_sλ_i/(d_eff²L²), evaluated with all quantities in strict SI base units" — and change `answer_unit` from "" to **V²** (drop "dimensionless"). | corpus: P_th = α n_s n_i n_p w₀²λ_sλ_i/(d_eff²L²); standard: P_th = ε₀c n_s n_i n_p λ_sλ_i w₀²γ/(8 d_eff²L²) |
| 14 | **case_1026**<br>Stat mech — replica free energy | **Which finite-n replica identity is never stated**, and at n = 14 the two standard forms differ by **220 orders of magnitude**: golden (Z_n−1)/n = 2.15495e221 vs (1/n)ln Z_n = 36.5913. The ask is only "determine the finite-n replica approximation to the quenched free energy" — no formula, no discriminating unit. The planted data favours the *other* reading: (1/n)ln Z_n gives 36.553 at the stale n = 10 and 36.591 at n = 14, a coherent 0.1 % refinement of one quantity, whereas the golden's form turns the same pair into 5.6e157 vs 2.15e221. Also (Z^n−1)/n at n = 14 is not an approximation to ln Z in any regime. | Pin the formula in `prompt_md` — "evaluate the finite-n replica expression (Z_n−1)/n at n = 14" — **and rename the sink** so it is not called "the quenched free energy". Preferable: retarget GT to the physically meaningful (1/n)ln Z_n = 36.59. | ln Z = lim(Z^n−1)/n vs lim (1/n)ln Z^n |

### Tier C — unpinned convention (>1 % fork)

| # | Case | Problem | Required fix | Equations used |
| - | ---- | ------- | ------------ | -------------- |
| 15 | **case_1067**<br>Soft matter — spinodal wavelength | **Gradient-energy prefactor convention not pinned**, and both conventions give κ in J/m so units cannot disambiguate. Cahn's original binary-alloy functional F = ∫[f + κ(∇c)²] — the convention native to exactly this "binary alloy quenched into the spinodal region" framing — gives λ_max = 2π√(4κ/\|f″\|) = **1.93398e-9 m**, confirmed by numerical maximisation of R(k). The golden's 2π√(2κ/\|f″\|) = 1.36753e-9 is the half-convention result, **41.4 %** away. Worse, the golden's expression is exactly the *critical* wavelength λ_c in the Cahn convention (λ_max = √2 λ_c). | One clause after the κ value: "with the total free energy F = ∫[f(c) + (κ/2)\|∇c\|²]dV" (equivalently "so that μ = f′(c) − κ∇²c", or state R(k) explicitly). | R(k) = −Mk²(f″+2κk²) [Cahn] or −Mk²(f″+κk²) [half]; λ_max = 2π/k_max |
| 16 | **case_1210**<br>HEP — electron critical energy | **Critical-energy convention not pinned**, and the mainstream fits differ far beyond 1 %: golden Leo/Grupen 800/(Z+1.2) = **9.281 MeV** vs PDG solids-and-liquids 610/(Z+1.24) = **7.073 MeV** (−23.8 %), with Rossi ~550/Z = 6.47 MeV also in circulation. Decisively, the prompt's only discriminating word — "The target is a **solid**" — points at the **wrong** family: the phase-branched fit in circulation is precisely the PDG/Berger–Seltzer one. | Pin the relation in `input_text`: append "using the empirical relation E_c = 800 MeV/(Z+1.2)". Alternatively, if the corpus function is meant to be the solid/liquid fit, correct it to 610/(Z+1.24) and restate GT as 7.073 MeV. Either way, remove or rephrase the "solid" cue. | E_c = 800 MeV/(Z+1.2) [Leo]; 610 MeV/(Z+1.24) [PDG solids] |
| 17 | **case_1447**<br>Astro — free–free cooling time | **Energy-density convention nowhere stated**, and the two defensible readings differ by exactly **2×**. For a fully ionized hydrogen plasma the standard cooling time (Sarazin, ICM convention) counts all particles: u = (3/2)(n_e+n_p)k_BT ⇒ **4.75010e14 s**. The frozen GT 2.37504e14 s counts electrons only. Both are standard; nothing in the prompt selects. (The stale k_B stressor is toothless at −0.0004 %.) | Add one clause to `input_text`. To keep the GT: "take the thermal energy density of the radiating gas to be u = (3/2)n_e k_BT (electrons only) and the emissivity to be n_e²Λ_ff". Otherwise state the whole-plasma convention and refreeze at 4.75010e14 s. | ε_ff = n_e²Λ_ff, Λ_ff = 1.4e-40√T W m³; t_cool = u/ε_ff |
| 18 | **case_1467**<br>Medical — PET scanner sensitivity | **Coincidence vs single-detector efficiency.** PET is a coincidence modality — both 511 keV photons must be detected — so system sensitivity is S = g·ε². The prompt says "The intrinsic **detector** efficiency is found to be 21.84 %" (singular, per-crystal, Knoll's per-detector quantity) and its guidance sentence walks the reader "through the **detector crystals**, to the **final coincidence logic**", explicitly cueing the second photon. Modal expert answer S = 0.2493×0.2184² = **0.011891**; golden 0.054447 is **+357.9 %**. That PET sensitivity scales as ε² is the single most-drilled fact in PET instrumentation. *(Contested: the defense argued the prompt's Knoll-style "geometric × intrinsic" naming selects the golden. A domain tie-break ruled BLOCKER on high confidence — where the prompt's own wording argues against the golden, "both readings defensible" is fatal, not exculpatory.)* | Preferred — correct the GT, not the stressors: S = g·ε² = **0.011891** (`final_answer` 0.01189, 4 s.f. as asked), and amend Step 2 to "both annihilation photons must be detected, so intrinsic efficiency enters squared; the geometric factor enters once because the photons are collinear". Keeps all four stressors intact. If the single-ε route must be preserved, **both** edits are required: restate the datum as "the combined coincidence detection efficiency of the detector **pair**", **and** delete "to the final coincidence logic". | S = g·ε_int² (Cherry/Sorenson/Phelps, NEMA NU-2) vs golden's S = g·ε_int (Knoll single-detector) |
| 19 | **case_2245**<br>CMP — 2D density of states | **The prompt states its convention twice, and the golden rejects both.** `input_text` says m* is "already including spin and valley degeneracy" **and** quotes g_2D = m*/(2πħ²) — two independent statements that both give 2.2368e36. The golden instead returns m*/(πħ²) = **4.4736e36** (exactly 2×), on the grounds that "Datta refers to a single-spin band". The quoted formula is thus simultaneously the trap and the correct route, which is not a survivable design. | One-clause change, either direction. To keep GT 4.4736e36: replace the parenthetical with "where m* is the **band** effective mass; take g_s = 2, g_v = 1", and delete or relabel the m*/(2πħ²) line. To keep the prompt: refreeze at 2.2368e36. | g_2D = g_s g_v m_b/(2πħ²) = m_DOS/(2πħ²) |
| 20 | **case_3242**<br>Mechanics — oscillator Q factor | **Damping convention never pinned, worth exactly 100 %.** `input_text` contains **no equation of motion, no decay law, no energy-decay statement, no linewidth/FWHM statement, no mass or spring constant, and no ζ/b definition** — only a bare γ. Golden uses Q = ω₀/(2γ) (ẍ+2γẋ+ω₀²x = 0); the equally standard ẍ+γẋ+ω₀²x = 0 (Kleppner–Kolenkow, Morin, Wikipedia's Q = ω₀m/c) gives Q = ω₀/γ = **5.695356e7**, +100 % off. The stale-value stressor is degenerate anyway — the "old specification sheet" and "latest calibration" quote the identical 0.01615 s⁻¹. | Pin with one clause: "the motion obeys ẍ + 2γẋ + ω₀²x = 0, so the amplitude decays as e^{−γt} and the stored energy as e^{−2γt}" (equivalently "the resonance FWHM in angular frequency is 2γ"). Separately, make the two quoted γ values differ so the stressor has teeth. | Q = ω₀/(2γ) [ẍ+2γẋ] vs Q = ω₀/γ [ẍ+γẋ] |
| 21 | **case_480**<br>CMP — Chern number | **Berry-connection sign convention not pinned, and the sign is the entire answer.** The prompt pins the k-grid but never the convention. The FHS link-variable sum as literally specified equals −C_Berry (since A^FHS_μ = ⟨u\|∂_μu⟩ = −iA^Berry_μ), so **the formula the golden itself writes down gives C = −1**, not the frozen +1. Two of three routes give −1. Verified: the two mainstream conventions give exactly opposite integers. | Pin the convention in `prompt_md` — one sentence defining the invariant, e.g. "Use the lattice link-variable (Fukui–Hatsugai–Suzuki) convention U_μ(k) = ⟨u(k)\|u(k+μ̂)⟩/\|⟨u(k)\|u(k+μ̂)⟩\|, with C = (1/2πi)Σ_plaquettes ln[U₁U₂U₁*U₂*]" — and make the golden's Step 2 consistent with the frozen sign. | H = d·σ, d = (t sin k_x, t sin k_y, m + t cos k_x + t cos k_y); FHS link variables |
| 22 | **case_3165**<br>GR — black-hole ringdown | **No QNM fitting formula is pinned, and the frozen fit is 5 % wrong.** The golden uses the Echeverria-1989 fits (Q = 2(1−a)^{−9/20}, Mω_R = 1−0.63(1−a)^{0.3}) giving τ = **97.5557 s**, against the exact Kerr value **102.715 s** (−5.02 %) and the BCW-2006 fit 103.033 s (−5.32 %). Verified with an independently built Leaver continued-fraction solver (coupled angular + radial, s = −2, ℓ = m = 2, n = 0). The ask is for a *physical* quantity to four significant figures, and both competing routes are standard and both blow the gate. | Pin the fit in `prompt_md` — "use the Echeverria–Finn fits Q = 2(1−a)^{−9/20} and Mω_R = 1−0.63(1−a)^{3/10}" — which keeps 97.5557 s valid. **Preferably**: move the corpus function to the BCW-2006 fit or exact QNM tables and refreeze at 102.7 s, since a 4-s.f. ask on a 5 %-wrong fit is poor training signal either way. | Kerr ℓ=m=2 QNM; τ = Q/(πf) = 2Q/ω_R |

### Tier D — degenerate / ill-posed data

| # | Case | Problem | Required fix | Equations used |
| - | ---- | ------- | ------------ | -------------- |
| 23 | **case_1298**<br>Soft matter — structure factor | **The answer is decided entirely by an unstated tie-break.** The g(r) table has only **two distinct radii** (0 and 1e-7 m) with 5 duplicate rows each, so 8 of 9 trapezoid intervals have Δr = 0 and the whole result is set by *which* of the five g-values at r = 1e-5 cm is paired with the last r = 0 row. Defensible alternatives span 25–60 %: sorting by (r,g) gives 6.4363e11 (−60.1 %), averaging duplicates 1.0487e12 (−35.0 %), pairing the last tabulated g 1.2006e12 (−25.6 %). Independently the physics is degenerate: g(r) ∼ 10⁵–10⁶ (must be O(1) → 1 at large r), g(0) ≠ 0, and the integral truncates long before g → 1, so S(q) = 1.6e12 is a truncation artifact, not a structure factor. | Regenerate the g(r) table on a **strictly increasing** radial grid with no duplicate r, extending to where g → 1, with physical g(r) ∈ [0, ~3] and g(0) ≈ 0 — this removes the tie-break entirely. If duplicate abscissae must be kept, `prompt_md` must pin the quadrature/ordering rule explicitly. Otherwise drop the case. | S(q) = 1 + 4πn∫r²[g(r)−1]sin(qr)/(qr)dr; trapezoid on tabulated (r,g) |

---

## 4. Summary of problem classes

| # | Problem class | Cases | Count | Systemic fix |
| - | ------------- | ----- | ----- | ------------ |
| **P1** | **Unpinned convention / model** — two textbook-standard definitions both fit the prompt and differ by >1 % (gradient-energy prefactor, critical-energy fit, cooling-time energy density, coincidence vs single efficiency, DOS degeneracy, damping convention, Berry sign, QNM fit) | 1067, 1210, 1447, 1467, 2245, 3242, 480, 3165 | **8** | Prompt must **name the formula or convention** whenever competing standards differ by >1 %. Authoring gate: if the GT equation belongs to a named-variant family, the variant must appear in `prompt_md`. **Largest single class — 35 % of all blockers.** |
| **P2** | **GT executor error** — wrong constant, wrong unit, wrong regime, or intermediate rounding baked into the frozen value | 259 (M☉ cgs/SI), 1506 (h vs ħ), 3559 (missing h), 2906 (non-rel. prefactor at γ=74), 816 (truncation into an exponential), 55 (irreproducible) | **6** | Add GT self-checks at build: dimensional consistency of every constant conversion; a **regime assertion** (if γ > 1.1, reject non-relativistic prefactors); and **no intermediate rounding** — carry full precision from stated inputs to frozen answer, especially into exponentials. |
| **P3** | **Unreachable definition** — the governing relation is corpus-internal and never appears in `input_text`, or the prompt states a *different* equation than the GT executes | 1024, 265, 1924, 1026 | **4** | Assert that the relation the GT executes is either standard **or** printed verbatim in `prompt_md`. For case_1024 the prompt and executor disagree outright — that is a build-time diffable check. |
| **P4** | **Sink / sign / label mismatch** — the graded value's sign or dimension contradicts the ask | 304 (binding energy sign, 200 %), 265 & 1924 (declared dimensionless, actually W·m and V²) | **1 + 2 shared** | Per the standing directive: **grade the invariant \|value\| or pin the convention.** Add a dimensional check that `answer_unit: ""` is only allowed when the GT expression is genuinely unit-invariant — testable by re-evaluating in a second unit system. |
| **P5** | **Numerically unresolvable / degenerate GT** — the frozen value is a round-off or tie-break artifact | 1236 (ωΔt ∼ 10¹⁴ rad; GT exceeds the quadrature's own supremum), 1298 (duplicate abscissae), 816 (truncation) | **3** | Extend the existing catastrophic-cancellation gate with a **resolvability guard**: reject when ω·Δt ≳ 1 rad, when a quadrature grid has duplicate abscissae, or when \|GT\| exceeds Σ\|w_i f_i\| for the prescribed rule. |
| **P6** | **Prompt-formatting corruption** — a load-bearing number is garbled in rendering | 3395 (digit-group separator inserted into a decimal) | **1** | Never apply digit-group insertion to a numeric string containing a decimal point. Add a round-trip check: every number printed in `prompt_md` must re-parse to the value the GT consumed. |
| **P7** | **Toothless stressor** — the planted decoy moves the answer <1 %, so it cannot discriminate | 3242 (identical old/new values), 3395 (0.031 %), 1447 (0.0004 %), 2245 (0.005 %), 1024, 1210 (0.58 %) | **6** | Require every stale-value stressor to move the graded answer by **>1 %**, else it is decoration. Cheap to assert at build: recompute GT with the stale value and compare. |
| **P8** | **Worked-step display drift** (MINOR only) — `solution_process` prints intermediates that do not reproduce the frozen GT | ~20 MINOR cases across all three batches | **~20 M** | Not a grading defect — `final_answer` is correct in every instance — but it is bad training text. Regenerate displayed intermediates from the solver's full-precision values (the C30 worked-steps verifier should already catch this class). |

### 4.1 Root-cause rollup

| Origin of defect | Blockers | Share of 23 |
| ---------------- | -------- | ----------- |
| **Authoring / prompt underspecification** (P1, P3 partial, P6) | 12 | 52.2 % |
| **GT executor or corpus-equation error** (P2, P5) | 9 | 39.1 % |
| **Sink / label definition** (P4) | 2 | 8.7 % |

Round 5 (rev 2) split 45.5 % / 45.5 % / 9.1 % on the same three buckets. Round 6 is consistent: **underspecified prompts and wrong GT are the two dominant origins, roughly half each**, and no other class exceeds 10 %.

### 4.2 Highest-yield fixes, in order

1. **Add the "name the variant" authoring gate (P1).** 8 of 23 blockers — the single largest class, and the same class that led round 5. Any GT equation belonging to a named-variant family (thermal velocity, LDA functional, damping convention, QNM fit, Berry sign, critical-energy fit, energy-density convention) must have its variant printed in `prompt_md`.
2. **Fix the 6 GT executor errors and mirror them into the corpus (P2).** These actively teach wrong physics: a cgs/SI solar mass, h-for-ħ, a missing factor of h, a non-relativistic prefactor at γ = 74. They are equation-level and will recur in every sibling case.
3. **Add the regime assertion.** case_2906 (Rutherford at γ = 74) is exactly what a `γ > 1.1 ⇒ reject non-relativistic form` gate catches, and it generalises across the corpus.
4. **Add the no-intermediate-rounding rule (P2/P5).** case_816 shows a 4th-digit truncation upstream becoming a percent-level error through an exponential.
5. **Add the resolvability guard (P5)** alongside the existing round-off gate: reject ω·Δt ≳ 1 rad, duplicate quadrature abscissae, and \|GT\| > Σ\|w_i f_i\|.
6. **Add the prompt↔GT formula diff (P3)** — case_1024 prints one equation and executes another; that is deterministically checkable.
7. **Add the number round-trip check (P6)** — every number in `prompt_md` must re-parse to the value the GT consumed.
8. **Add the stressor-teeth assertion (P7)** — recompute GT with the stale value; if the shift is <1 %, the stressor is decoration.

---

## 5. Bottom line

**147 of 170 cases (86.5 %) are usable** — 66 clean and 81 with cosmetic-to-moderate flaws that still pass the 1 % gate.

**23 of 170 (13.5 %) are false stumps.** In each, Grok's physics was correct or defensible and it was failed by a defect in the case: an unpinned convention (8), a wrong ground truth (6), a definition that exists only inside the corpus (4), an unresolvable or degenerate numeric (3), a sign convention (1), or a formatting corruption (1).

**Against the 10 % target:** 13.5 % overall, but the distribution across batches matters. Batch C — the newest 61 cases — is at **9.8 %**, already under the bar. Batches A and B sit at 15.2 % and 15.9 %.

**The cheapest route under 10 % is to fix rather than cull.** Of the 23, **14 need only a one-clause prompt edit** (all 8 of Tier C, plus 1024, 265, 1924, 1026, 3395, and arguably 304's one-character sign flip) — no GT regeneration, no re-run. Applying just those drops the blocker count to 9/170 = **5.3 %**. The remaining 9 need GT regeneration (Tier A) or a rebuilt data table (1298).

**What to fix in the corpus, not the cases.** Five defects are equation-level and will recur in every sibling case built from the same functions: the M☉ cgs/SI conversion, h-vs-ħ in decay-width conversion, the missing h in the BBKS shape parameter, the non-relativistic Rutherford prefactor outside its regime, and intermediate rounding into exponential sinks. Those are worth more than the individual case fixes.

**On stressor quality.** Six blockers also carry a *toothless* stressor — in case_3242 the "old specification sheet" and "latest calibration" quote the identical number. The stressors are not causing the blockers, but a decoy that moves the answer by 0.0004 % is costing prompt real estate without testing anything. A one-line build assertion (recompute GT with the stale value, require >1 % shift) would fix the whole class.

---

# Part II — Root-cause attribution (rounds 5 + 6, all 34 confirmed blockers)

Every confirmed blocker from **round 5 (11)** and **round 6 (23)** was traced to its origin in the pipeline. The defect itself was taken as already proven; the only question was *where it came from*. Nine parallel investigators located the backing function by targeted grep (the equations file is 26 MB — never read whole), read the function body **and** its docstring, then checked the system prompt and the audit's C-series for the gate that should have fired.

## 6. Attribution summary

| Source | Meaning | Count | Share |
| ------ | ------- | ----- | ----- |
| **AUDIT-GATE** | An audit check exists that should have caught it but is **mis-scoped, under-triggered, or dead** | **18** | **52.9 %** |
| **EQ-CODE** | The backing function's *implementation* is wrong | **11** | **32.4 %** |
| **EQ-DOC** | The function's *docstring* is wrong or mislabels what the code returns | **3** | 8.8 % |
| **SYS-PROMPT** | No authoring rule requires what would have prevented it | **2** | 5.9 % |
| **Total** | | **34** | 100 % |

**Corpus-level (EQ-CODE + EQ-DOC) = 14 (41.2 %). Process-level (AUDIT-GATE + SYS-PROMPT) = 20 (58.8 %).**

The headline finding: **the audit gates are mostly present and mostly correct — they simply do not fire.** In nearly every AUDIT-GATE case the investigator found an existing C-check whose own text describes the defect almost verbatim, but whose trigger list, scope, or tolerance lets the case through. That is a far cheaper problem to fix than 18 missing checks.

### 6.1 The two gates that account for most of it

| Gate | Blockers it should have caught | Why it misses |
| ---- | ------------------------------ | ------------- |
| **C43 — Definition transfer** | 1230, 1303, 927, 1467, 304, 3242 (+1447 adjacent) — **6–7** | Right check, **under-triggered**. Its hard-trigger list enumerates wording patterns ("absorbed into" / "already carries" / "rather than"), so it fires on prompt *phrasing* and misses the far more common case where the corpus docstring pins a convention correctly and the prompt simply never transfers it. C43's own premise — "in EVERY one of them the corpus docstring pinned the convention correctly" — is exactly right; the fix is to trigger on the **existence of a documented convention**, not on prompt phrasing. |
| **C9 — Prompt↔GT unit-aware round-trip** | 1506, 259, 3395, 816 — **4** | Right check, **no deterministic arm**. It is an LLM-lane equality check with fixed tolerance, so it cannot catch: a prompt value needing unit conversion before it equals `inputs_used` (1506 eV→s⁻¹; 259 M☉→kg), a printed number that no longer **re-parses** to the value the GT consumed (3395), or an `inputs_used` that is a **rounded** version of the prompt's stated value (816). |

Widening C43's trigger and adding a deterministic sibling to C9 addresses **10 of 34 blockers (29 %)** across both rounds.

Other gates implicated once or twice: **C25/C47** (baked-in fit constants — 1478, 759), **C32** (stated relation must reproduce GT — 1024, 2245), **C26** (pin reproduces GT — 1496, 1067), **C33** (physical-domain check, mis-scoped to scalars so it never inspects an array input — 1298), **C31** (answer-type parity — 867), **C40** (conditioning, skipped via a `_MAX_BASE_SECONDS` cutoff — 1236), **C24** (`pin_type=counting_unit` — 579), **C14(d)/C24** (sign conventions — 480).

## 7. The 11 EQ-CODE defects — real corpus bugs

Highest-value fixes: each is an equation-level error that **recurs in every sibling case built from the same function**, and each actively teaches wrong physics.

| # | Case | Function @ line | The bug |
| - | ---- | --------------- | ------- |
| 1 | **case_1332** (R5) | `braginskii_viscosity_parallel` @ 57965 | Spurious `np.sqrt(2.0)` in the ion collision-time denominator — that is the *electron* normalization. η₀ low by exactly 1/√2 = **−29.3 %**. |
| 2 | **case_1365** (R5) | `quantum_channel_capacity_coherent` @ 9980 | Subtracts `g((1−η)·n̄)` instead of `g(n̄)` — the entropy of the wrong mode. **+539 %**. |
| 3 | **case_1496** (R5) | `ambipolar_diffusion_timescale` @ 64572 | `P_B = B**2/(2*mu_0)` drives the drift with magnetic *pressure* instead of the Lorentz force density ⇒ exactly **2×** the Mestel–Spitzer form. |
| 4 | **case_124** (R5) | `hawking_radiation_power` @ 48658 (chain partner @ 51103) | **Chain-edge convention mismatch**: the upstream mass-loss constant applies `n_species`, the downstream luminosity does not. Two ends of a declared `y_as_x` edge carry different species conventions ⇒ factor **27**. |
| 5 | **case_1447** (R6) | `bremsstrahlung_cooling_time` @ 64398 | Body uses `u = 1.5*n_e*k_B*T` (electrons only) while **its own docstring states the total-`n` convention** — code and doc contradict each other. Factor **2**. |
| 6 | **case_2906** (R6) | `mott_scattering_cross_section` @ 9678 | Non-relativistic Rutherford prefactor `4*E_lab`, with the code's own comment admitting it (`# Rutherford in CM (nonrelativistic target)`). Applied at γ = 74 ⇒ **−74.3 %**. |
| 7 | **case_3559** (R6) | `bbk_transfer_fn` @ 55482 | `q = k/Gamma` with `k` declared `Mpc^-1` and `Gamma` dimensionless ⇒ **q is dimensionful**; the factor of `h` is dropped. **+64.9 %**. |
| 8 | **case_480** (R6) | `topo_chern_number_two_band` @ 5587 | **Omits the sign fix that both sibling functions carry** on an identical plaquette product ⇒ Chern number comes out with the wrong sign. |
| 9 | **case_1924** (R6) | `opo_threshold_pump_power` @ 59867 | `@enforce_units(..., _return='dimensionless')` on a body that actually returns **V²** — a false machine-readable unit contract. |
| 10 | **case_265** (R6) | `spdc_pair_rate` @ 59511 | Same class: `_return='dimensionless'` over `eta*P*L**2/lambda`, which carries **W·m**. |
| 11 | **case_55** (R6) | `euler_bernoulli_beam_deflection_cantilever` @ 68388 | **Legacy positional-argument branch**: when the first arg is a float it is silently reinterpreted as the tip load `P` and the distributed load is set to `lambda x: 0.0`. This is why the frozen GT is reproducible by no reading of the prompt — it was produced by a different loading than the golden narrates. |

**Two systemic sub-patterns.** (a) Cases 9 and 10 are the same bug class — a false `_return='dimensionless'` declaration — and `scripts/_audit_return_dims.py` already exists to catch exactly this (its own docstring: "Flags the synchrotron class … `_return='dimensionless'` on a body that is actually `m^-3*T^2*K^2`"), so it is either not being run or has coverage gaps. **Re-running that linter corpus-wide is a single cheap sweep and should be done first.** (b) Case 4 is a *chain-edge* defect, not a single-function defect: both functions are individually defensible and only the `y_as_x` edge between them is inconsistent. Any audit that validates functions in isolation is blind to it.

## 8. The 3 EQ-DOC defects — code right, docstring wrong

| Case | Function @ line | The mislabel |
| ---- | --------------- | ------------ |
| **case_1303** (R5) | `photonics_population_inversion_threshold` @ 60795 | Code correctly returns `sigma_abs*N_total/(sigma_em+sigma_abs)` = **N₂ at transparency**, and the docstring body defines it correctly — but the function *name* and the returned-quantity label call it the **inversion ΔN**. The author trusted the name. |
| **case_195** (R6) | `inverse_square_correction` @ 62890 | Body returns `((SSD2+d2)/(SSD1+d1))**2` — the **reciprocal** of the dose factor — while the docstring's opening sentence advertises it as the dose factor used in external-beam correction. |
| **case_1210** (R6) | `critical_energy_electron` @ 28217 | Body `800.0/(Z+1.2)` is a legitimate fit, but the docstring calls it "the classic Rossi/Berger-Seltzer approximation **for solids**" — which is the *other* branch, 610/(Z+1.24). That wrong attribution is what produced the fatal "The target is a solid" prompt sentence. |

All three are one-line documentation fixes, and all three are dangerous precisely because they are invisible: the code is right, the audit passes, and the case author is misled by the label.

## 9. The 2 SYS-PROMPT gaps

| Case | Function | The missing rule |
| ---- | -------- | ---------------- |
| **case_1067** (R6) | `cahn_hilliard_spinodal_wavelength` @ 41817 — **correct, docstring states the convention explicitly** (`F = ∫[f(c) + (1/2)κ\|∇c\|²]dV`) | Nothing requires the author to transfer a documented convention into `prompt_md`. C26 ("pin reproduces the GT") only validates pins that *exist* — with zero pins written it **passes vacuously**. |
| **case_1026** (R6) | `replica_trick` @ 43355 — correct, names its branch explicitly | Same shape. C23 is explicitly *input-value* scoped ("only about forks that change the NUMBER a correct solver would substitute"), so a fork in the **output definition** is uncovered. |

These two and the C43 cluster are one problem seen from two angles: **the corpus knows the convention; the prompt never inherits it.** That is a single rule, not seventeen.

## 10. Recommended fix order

1. **Fix the 11 EQ-CODE bugs.** Equation-level, recur across all sibling cases, and the only class that teaches wrong physics. Start by re-running `scripts/_audit_return_dims.py` corpus-wide (catches the two `_return='dimensionless'` mislabels and likely more), then the four factor errors (√2, ×2, ×27, wrong g-argument), then the three unit/regime errors, then the `euler_bernoulli` legacy-branch trap.
2. **Widen C43's trigger** from prompt-phrasing patterns to: *if the backing function's docstring pins a convention, sign, or definition, the prompt must state it or the case fails.* Covers 6–7 blockers plus both SYS-PROMPT gaps.
3. **Add a deterministic arm to C9** that (a) unit-converts before comparing prompt values to `inputs_used`, (b) verifies every number printed in `prompt_md` **re-parses** to the value the GT consumed, and (c) rejects `inputs_used` that are rounded versions of the prompt's stated values. Covers 4 blockers.
4. **Fix the 3 EQ-DOC mislabels** — one line each, and the hardest class to catch downstream.
5. **Un-skip C40** (remove or raise the `_MAX_BASE_SECONDS` cutoff on `check_conditioning`) and **extend C33 beyond scalars** so it inspects array inputs such as tabulated `g(r)` grids.
6. **Add the chain-edge convention check** implied by case_124: for every `y_as_x` edge, assert both ends share the same structure-coefficient convention.

## 11. What this changes about the earlier diagnosis

Part I attributed round 6's blockers ~52 % to "authoring / prompt underspecification" and ~39 % to "GT executor or corpus-equation error", judging from the case artefacts alone. The code-level attribution sharpens that: **41 % are genuine corpus defects** (11 code + 3 docstring) and **59 % are process defects** — but almost none of the process defects are *missing* rules. They are existing rules that do not fire.

Practically: you do not need a new audit architecture. You need eleven equation fixes, three docstring fixes, one widened trigger (C43), and one deterministic checker (C9).

---

# Part III — Remediation plan (concrete patches)

Everything below is stated as an actual edit, not a principle. Line numbers refer to `data/File/physics_functions_01-06-2026.py` unless stated otherwise.

> ## ⚠ The mirror rule applies to every corpus edit
> A change to a physics function is **not** one edit. Per the standing round-4 rule, every corpus function change must be mirrored into **all four artefacts**: the function file, the DKG, the equations JSON, and the stacks/registry snapshot. A patch applied to only the `.py` will silently diverge from the graph the generator actually reads. Budget this into every item in §12.
>
> Second-order effect: fixing a corpus function **re-freezes the ground truth of every case built on it**, not just the ones in this report. Plan a corpus-wide GT refresh after §12, and expect previously-passing cases to change answers. Where a case must ship before that refresh, use the case-local stopgap in §14.

## 12. Corpus code patches — the 11 EQ-CODE bugs

| # | Function @ line | Patch | Blast radius |
| - | --------------- | ----- | ------------ |
| 1 | `braginskii_viscosity_parallel` @ 57987 | Delete `np.sqrt(2.0) *` from the τ_i denominator. Also delete `/sqrt(2)` from the `function:` field @ 57969 and recompute the `# check:` line @ 57990–91 (τ_i ≈ 3.88e-3 s, η₀ ≈ 5.97 Pa·s), citing NRL. | Every Braginskii-viscosity case; η₀ shifts +41.4 % |
| 2 | `quantum_channel_capacity_coherent` @ 9995 | `n_added = (1.0 - eta_channel) * n_noise` → **`n_added = n_noise`**. Keep the `eta<=0.5 → 0.0` antidegradability branch. Correct docstring lines 9984, 9990 and the inline check @ 10002. | Every thermal-loss-channel case |
| 3 | `ambipolar_diffusion_timescale` @ 64590 | `P_B = B_field**2 / (2 * mu_0)` → **`P_B = B_field**2 / mu_0`**. Correct docstring lines 64576, 64584 so `P_B` is no longer called the magnetic *energy density* while the Gaussian gloss says 4π. | Every ambipolar-diffusion case; τ halves |
| 4 | `hawking_radiation_power` @ 48657–48670 | Add `n_species=1` to the signature, `@enforce_units`, `input_domain` and `:param:`; return `n_species * hbar*c**6/(15360*np.pi*G**2*M**2)`. This makes the `y_as_x` edge to `hawking_evaporation_mass…` @ 51103 consistent. | Every Hawking chain case |
| 5 | `bremsstrahlung_cooling_time` @ 64412 | **Pick one and make code and doc agree.** Canonical: `return 3.0 * n_e * k_B * T / (n_e**2 * Lambda_ff)` (whole plasma). Minimum: keep the body and rewrite `function:` / `:param n_e:` to say the return is the **electron-only** cooling time. Also raise `input_domain['T']['min']` to ~1e7 K to match the documented bremsstrahlung-dominance floor. | Every free–free cooling case; factor 2 |
| 6 | `mott_scattering_cross_section` @ 9695 | `4 * E_lab` → **`2*p*v`** with `pc = sqrt(E_total**2 - (m_e*c**2)**2)`, `v = beta*c`. Add a regime precondition @ 9686 and correct the `function:` formula text @ 9682. | Every Mott/Rutherford case above β ≈ 0.3 |
| 7 | `bbk_transfer_fn` @ 55497 | `q = k/Gamma` → **`q = k/(Gamma*h_hub)`**; correct docstring @ 55486, 55491 to `q = k/(Ω_m h²)` (matching the sibling @ 53960). | Every BBKS/CDM transfer-function case |
| 8 | `topo_chern_number_two_band` @ 5636 | `F = np.angle(...)` → **`F = -np.angle(Ux * Uy_r / Ux_t / Uy)`** so it matches `chern_qwz_bz`'s documented QWZ/Asboth convention (C = −1 for 0 < m < 2t). Correct the `# check:` @ 5640 and add an explicit `Sign convention:` clause naming the Berry connection `A = i⟨u|∇_k u⟩`. | Every two-band Chern case; sign flips |
| 9 | `opo_threshold_pump_power` @ 59866–59887 | **Preferred:** multiply the body by `epsilon_0*c/8`, set `_return='W'` and `return_unit: 'W'`, and rewrite the "dimensionless scaling figure-of-merit" sentence to name an absolute threshold power. **Minimum:** `_return='V^2'`. | Every OPO-threshold case |
| 10 | `spdc_pair_rate` @ 59510, 59519 | Set `_return='W*m'` and `'return_unit': 'W*m'`. **Preferred per system prompt §5b:232** — mark the function GT-ineligible, since a bare proportionality sink is already barred. | Every SPDC case |
| 11 | `euler_bernoulli_beam_deflection_cantilever` @ 68414–68418 | **Delete the legacy reinterpretation branch.** A float `w_callable` must mean a **uniform distributed load** `w = lambda x: float(w_callable)` — which is what the decorator's `N/m` and the docstring's "force per unit length in N/m" already promise. If the branch must be kept for back-compat, gate it on `P_tip == 0.0` and **raise** rather than silently discarding a supplied `P_tip`. | Every cantilever case; silently wrong loading |

**Do #9 and #10 as one sweep.** Both are the same class, and `scripts/_audit_return_dims.py` already exists to detect it. Run it corpus-wide first — it will very likely surface more `_return` mislabels than the two this audit happened to hit.

### 12.1 What is physically wrong in each function, and how to fix it

---

**1. `braginskii_viscosity_parallel` — spurious √2 in the ion collision time**

*The physics.* Braginskii's two collision times are **not** related by simple mass scaling, because electron–ion and ion–ion collisions have different reduced masses:

```
τ_e = 3√m_e (k_BT_e)^{3/2}(4πε₀)² / (4√(2π) · n_i Z² e⁴ lnΛ)      ← 4√(2π)
τ_i = 3√m_i (k_BT_i)^{3/2}(4πε₀)² / (4√π   · n_i Z⁴ e⁴ lnΛ)      ← 4√π
```

The √2 belongs to the **electron** normalization. Like-particle ion–ion collisions use reduced mass μ = m_i/2, which is exactly what removes it — so τ_i is √2 **larger** than the naive electron-form scaling suggests.

*What the code does.* It divides the ion collision time by √2, i.e. applies the electron normalization to ions. τ_i comes out √2 too small, and since η₀ = 0.96 n_i k_B T_i τ_i is linear in τ_i, the viscosity is low by exactly 1/√2 = **−29.3 %**.

*Independent confirmation.* Back-deriving the NRL Formulary's practical prefactor from the no-√2 SI form gives 2.078e7 against NRL's quoted **2.09e7** (0.6 % agreement); the √2 form gives 1.469e7 (−30 %). The no-√2 form also reproduces the NRL hydrogen ratio τ_i/τ_e = 60.76.

*Fix.* Delete `np.sqrt(2.0) *` from the denominator @ 57987. Then delete `/sqrt(2)` from the `function:` field @ 57969 and recompute the `# check:` values @ 57990–91.

---

**2. `quantum_channel_capacity_coherent` — the entropy of the wrong mode**

*The physics.* For the bosonic thermal-attenuator channel (transmissivity η, environment thermal occupation n̄), the hashing/coherent-information lower bound is

```
Q ≥ max{0, log₂[η/(1−η)] − g(n̄)},    g(x) = (x+1)log₂(x+1) − x log₂x
```

The subtracted term is the entropy of the **environment's thermal input mode**, whose mean occupation is n̄. It is *not* the entropy of the noise the channel adds to the output, (1−η)n̄.

*What the code does.* It forms `n_added = (1 - eta) * n_noise` and subtracts `g(n_added)` — g(0.809) = 0.80235 instead of g(8.0901) = 4.54455. Result **+539 %** too large.

*Why the correct term is g(n̄).* In the limit of infinite input squeezing, I_c = S(B) − S(AB), and S(AB) converges to the entropy of the environment mode. An exact 4×4 Gaussian symplectic evaluation for a TMSV probe confirms this: the residual symplectic eigenvalue converges to (ν₋−1)/2 → **8.0901000 = n̄ exactly** (checked at n_S = 1e8, 1e12, 1e20), and I_c → **0.6942205**, matching the closed form log₂[η/(1−η)] − g(n̄).

*Fix.* Line 9995: `n_added = (1.0 - eta_channel) * n_noise` → **`n_added = n_noise`**. Keep the `eta <= 0.5 → 0.0` antidegradability branch. Correct docstring lines 9984, 9990 and the inline check @ 10002.

---

**3. `ambipolar_diffusion_timescale` — pressure instead of force density**

*The physics.* In ambipolar diffusion the field is frozen to the ions and the neutrals drift through under ion–neutral drag. The balance is the **Lorentz force density** against drag:

```
|j × B| ~ B²/(μ₀L) = γ ρ_i ρ_n v_drift
⇒ v_drift = B²/(μ₀ L γ ρ_i ρ_n),   t_AD = L/v_drift = μ₀ γ ρ_i ρ_n L²/B²
```

equivalently the Mestel–Spitzer/Mouschovias diffusivity η_AD = B²/(μ₀ γ ρ_i ρ_n) (SI), = B²/(4π γ ρ_i ρ_n) in cgs.

*What the code does.* It uses `P_B = B**2/(2*mu_0)` — the magnetic **pressure / energy density** — as the driver. Dimensionally both are pressures, so nothing complains, but B²/(2μ₀) is not the force per unit volume acting over L; that is B²/(μ₀L). The result is exactly **2×** the standard timescale (ratio measured at 2.000000000).

*Fix.* Line 64590: `P_B = B_field**2 / (2 * mu_0)` → **`P_B = B_field**2 / mu_0`**. Also correct docstring lines 64576/64584, which call `P_B` the magnetic *energy density* while the Gaussian gloss says 4π — the two are inconsistent with each other as well as with the body.

---

**4. `hawking_radiation_power` — species factor on only one end of a chain**

*The physics.* With T_H = ħc³/(8πGMk_B) and A = 16πG²M²/c⁴, a **single** massless species radiates

```
P₁ = σ_SB A T_H⁴ = ħc⁶/(15360πG²M²)
```

With N effective spin-weighted degrees of freedom, P = N·P₁, and mass loss follows dM/dt = −P/c² = −α/M² with **α = N ħc⁴/(15360πG²)**. Energy conservation ties them: P must equal −c² dM/dt.

*What the code does.* The upstream mass-loss constant @ 51103 applies `n_species`; the downstream luminosity @ 48658 does not. The two ends of a declared `y_as_x` edge therefore carry **different species conventions**. With N = 27, the golden's own α implies −c²dM/dt = 4.5487e7 W while it reports P = 1.6847e6 W — the case violates its own ODE by exactly **27.000×**.

*Why isolation-testing misses it.* Both functions are individually defensible; only the edge between them is inconsistent. No audit that validates functions one at a time can see this.

*Fix.* Add `n_species=1` to `hawking_radiation_power` (signature, `@enforce_units`, `input_domain`, `:param:`) and return `n_species * hbar*c**6/(15360*np.pi*G**2*M**2)`. Then add the chain-edge convention check in §15.3.

---

**5. `bremsstrahlung_cooling_time` — code and docstring disagree on the energy density**

*The physics.* Free–free emissivity for pure hydrogen is ε_ff = n_e n_i Λ_ff(T) = n_e²Λ_ff. The thermal energy density of a **fully ionized** hydrogen plasma counts both species:

```
u = (3/2)(n_e + n_p) k_B T = 3 n_e k_B T
⇒ t_cool = u/ε_ff = 3 k_B T/(n_e Λ_ff)
```

*What the code does.* Line 64412 returns `1.5 * n_e * k_B * T / (n_e**2 * Lambda_ff)` — **electrons only** — while its own docstring states the total-`n` convention ("t_cool = u/ε_ff = (3/2) n k_B T / (n_e·n_i·Λ)"). So the function is internally contradictory: whichever convention you believe, one of the two is wrong. Factor **2**.

*Fix.* Pick one and make both agree. Canonical: `return 3.0 * n_e * k_B * T / (n_e**2 * Lambda_ff)`. Minimum: keep the body and rewrite `function:`/`:param n_e:` to say the return is the **electron-only** cooling time. Also raise `input_domain['T']['min']` to ~1e7 K to match the documented bremsstrahlung-dominance floor.

---

**6. `mott_scattering_cross_section` — a non-relativistic prefactor used at γ = 74**

*The physics.* Non-relativistic Rutherford scattering has

```
dσ/dΩ = [Ze²/(4πε₀ · 4E_kin)]² / sin⁴(θ/2)
```

The relativistic (Mott) generalization for a spin-½ electron on a spinless heavy charge replaces the energy factor by the **momentum–velocity product** and adds the spin factor:

```
dσ/dΩ = [Ze²/(4πε₀ · 2pv)]² · (1 − β²sin²(θ/2)) / sin⁴(θ/2)
```

`4E_kin` and `2pv` coincide only when β ≪ 1 (there pv ≈ 2E_kin). They diverge badly as β → 1.

*What the code does.* It uses the non-relativistic form and **says so in its own comment**: `# Rutherford in CM (nonrelativistic target)` with `r_class = Z*e**2/(4πε₀ · 4*E_lab)`. At E_kin = 38.02 MeV the electron sits at γ ≈ 74, where 2pv = 77.05 MeV against 4E_kin = 152.08 MeV. Since the prefactor is squared, the cross-section is low by (152.08/77.05)² = **3.897×**, i.e. **−74.3 %**.

*Confirmation.* Five independent evaluations agree on 2.634643e-31 m², including an explicit Born amplitude f = 2(E_tot/c²)κ/(ħ²q²) with q = 2p sin(θ/2)/ħ.

*Fix.* Line 9695: replace `4 * E_lab` with `2*p*v`, where `pc = sqrt(E_total**2 - (m_e*c**2)**2)` and `v = beta*c` (so pv = β·pc). **Add a regime precondition** @ 9686 rejecting or warning when γ > 1.1 — this generalises across the corpus and is the single highest-leverage guard in the set.

---

**7. `bbk_transfer_fn` — a dropped factor of h makes q dimensionful**

*The physics.* The BBKS/EBW CDM transfer function is a function of the dimensionless

```
q = k / (Ω_m h² Mpc⁻¹)      when k is quoted in Mpc⁻¹
q = k / (Ω_m h)             when k is quoted in h Mpc⁻¹
```

The shape parameter Γ = Ω_m h is itself dimensionless, so dividing a Mpc⁻¹ wavenumber by Γ alone cannot produce a dimensionless q.

*What the code does.* `Gamma = Omega_m*h_hub` then `q = k/Gamma`, with `input_domain` declaring `'k': {'unit': 'Mpc^-1'}`. That is dimensionally inconsistent — **q comes out carrying Mpc⁻¹** — and numerically it drops one factor of h. For this case q = 2.830 instead of 3.884, giving T = 0.015973 against the correct **0.0096874** (+64.9 %).

*Tell-tale.* The sibling implementation @ 53960 already uses the correct `q = k/(Ω_m h²)` form — the two disagree.

*Fix.* Line 55497: `q = k/Gamma` → **`q = k/(Gamma*h_hub)`**; correct the docstring @ 55486, 55491 to state `q = k/(Ω_m h²)`.

---

**8. `topo_chern_number_two_band` — missing the Berry-connection sign fix its siblings have**

*The physics.* The Fukui–Hatsugai–Suzuki lattice method builds link variables U_μ(k) = ⟨u(k)|u(k+μ̂)⟩/|⟨u(k)|u(k+μ̂)⟩| and sums the plaquette phase. The subtlety is that the FHS connection and the Berry connection differ by a factor of −i:

```
A^FHS_μ = ⟨u|∂_μ u⟩ = −i A^Berry_μ ,   A^Berry = i⟨u|∇_k u⟩
```

so the **literal** FHS plaquette sum evaluates to −C_Berry. A sign must be applied to land on the standard convention (for QWZ with 0 < m < 2t, C = −1).

*What the code does.* Line 5636 computes `F = np.angle(Ux * Uy_r / Ux_t / Uy)` — no negation — while **both sibling functions apply the sign fix on an identical plaquette product**. The result is a Chern number of the opposite sign, and since the answer *is* the sign, this is a 200 % error.

*Fix.* Line 5636: `F = np.angle(...)` → **`F = -np.angle(Ux * Uy_r / Ux_t / Uy)`**, matching `chern_qwz_bz`. Correct the `# check:` comment @ 5640 and add an explicit `Sign convention:` clause to the docstring naming A = i⟨u|∇_k u⟩.

---

**9. `opo_threshold_pump_power` — a "dimensionless" declaration on a body that returns V²**

*The physics.* The singly-resonant OPO threshold is an absolute power:

```
P_th = ε₀ c n_s n_i n_p λ_s λ_i w₀² α_loss / (8 d_eff² L²)      [W]
```

*What the code does.* It drops the ε₀c/8 prefactor and declares `@enforce_units(..., _return='dimensionless')`. The surviving combination has dimensions

```
[m²·m²] / [(m/V)²·m²] = V²
```

That matters far more than an untidy label: a quantity that is **not** dimensionless is **not unit-invariant**, so its numeric value exists only in one unit system and no model can reconstruct it from the prompt. The case is unreachable by construction.

*Fix.* Preferred: multiply the body by `epsilon_0*c/8`, set `_return='W'` and `return_unit: 'W'`, and rewrite the "dimensionless scaling figure-of-merit" sentence to name an absolute threshold power. Minimum: `_return='V^2'`.

---

**10. `spdc_pair_rate` — the same false-dimensionless class**

*The physics.* CW SPDC pair rate scales as R ∝ d_eff² L² P_pump/λ_p³ times index and bandwidth factors. The corpus expression η·P·L²/λ is not that relation and is not standard.

*What the code does.* Declares `_return='dimensionless'` over `eta_nl * P_pump * L_crystal**2 / wavelength_pump`, which carries **W·m**. Evaluated in mW/cm/nm the same expression gives 23.53 instead of 2353.09 — proof that the value is not unit-invariant.

*Fix.* Set `_return='W*m'` and `'return_unit': 'W*m'`. **Preferred** (per system prompt §5b:232, which already bars proportionality sinks): mark the function **GT-ineligible** so it cannot back a graded step at all.

---

**11. `euler_bernoulli_beam_deflection_cantilever` — a legacy branch that silently swaps the loading**

*The physics.* A cantilever under a uniform distributed load w plus a tip point load P superposes as

```
y_w(x) = w x²(x² − 4Lx + 6L²)/(24EI)
y_P(x) = −P x²(3L − x)/(6EI)
```

with y(0) = y′(0) = 0, y″(L) = 0, EI y‴(L) = ±P.

*What the code does.* Lines 68414–68418 contain a back-compat branch:

```python
if callable(w_callable):
    w = w_callable
else:
    P_tip = float(w_callable)   # first positional arg WAS the tip load P
    w = lambda x: 0.0
```

So when the distributed load is passed as a **scalar** — the natural thing to do — it is silently reinterpreted as the tip load *and the distributed load is zeroed*. Any supplied `P_tip` is discarded. This is why case_55's frozen ground truth is reproducible by no reading of the prompt: it was produced by a different loading than the golden narrates. The decorator's `N/m` unit and the docstring's "force per unit length in N/m" both promise the opposite behaviour.

*Why this is the worst of the eleven.* The other ten produce a wrong number you can at least trace. This one produces a number from a **different physical problem**, with no error and no warning.

*Fix.* Delete the branch. A float `w_callable` must mean a uniform distributed load: `w = lambda x: float(w_callable)`. If back-compat is genuinely required, gate the branch on `P_tip == 0.0` and **raise** rather than silently discarding a supplied tip load. Then audit every existing case backed by this function — any that passed a scalar is suspect.

---

### 12.2 Cross-cutting patterns in these eleven

| Pattern | Cases | What it implies |
| ------- | ----- | --------------- |
| **Code contradicts its own docstring** | 1447, 195*, 1210*, 1332 (`function:` field), 1496 | The docstring is not merely stale — it is a *second, disagreeing* specification. Any check that trusts the docstring inherits the wrong one. (*counted under EQ-DOC) |
| **Silent factor of 2 or √2 from a convention slip** | 1332 (√2), 1496 (×2), 1447 (×2) | All three survive dimensional analysis. Only a numeric cross-check against an external reference (NRL, Mestel–Spitzer, Sarazin) catches them. |
| **False `_return` unit contract** | 1924, 265 | Machine-readable and therefore machine-checkable — `_audit_return_dims.py` already targets this exact class. |
| **Formula applied outside its stated regime** | 2906 (γ = 74), 1447 (T floor) | Argues for a general precondition layer: every function whose docstring names a validity condition should assert it at call time. |
| **Chain/sibling inconsistency** | 124 (`y_as_x` ends disagree), 480 (siblings apply a sign fix this one omits), 3559 (sibling uses the correct q) | In all three, **the corpus already contains the correct version elsewhere.** A self-consistency sweep comparing sibling implementations of the same physics would have caught all three without any external reference. |

That last row is the cheapest untapped check in the whole report: three of eleven corpus bugs are detectable by diffing a function against its own siblings.

## 13. Docstring patches — the 3 EQ-DOC bugs

| Case | Function @ line | Patch |
| ---- | --------------- | ----- |
| 1303 | `photonics_population_inversion_threshold` @ 60799, 60807 | Relabel the returned quantity as **"transparency (threshold) upper-laser-level population density N₂"** and add: *"this is N₂, **not** the inversion ΔN = N₂ − N₁ = N_tot(σ_abs−σ_em)/(σ_abs+σ_em)"*. **Renaming the function is preferable** — the name is what misled the author. |
| 195 | `inverse_square_correction` @ 62889–62905 | Either invert the body to `((SSD1 + d1) / (SSD2 + d2))**2` so the name, the headline sentence and the two sibling dose functions all agree — **or** keep the return and rewrite the first sentence to "squared ratio of the NEW to the REFERENCE source-to-point distance; it is **not** the factor applied to a dose — that is its reciprocal", renaming to `inverse_square_distance_ratio`. |
| 1210 | `critical_energy_electron` @ 28221 | Drop the "Berger-Seltzer" mis-attribution and the "for solids and liquids" qualifier from the `800/(Z+1.2)` sentence — that is the **Rossi** definition and it is phase-agnostic. The false "for solids" claim is what generated the fatal prompt sentence. |

These are one-line edits with an outsized payoff: they are invisible to every downstream check (the code is right, the audit passes) and they mislead the case author directly.

## 14. Case-local stopgaps — 14 cases fixable without touching the corpus

Use these to get under the 10 % bar immediately, **while** §12–13 proceed on their own schedule. Applying all 14 takes round 6 from 23 → 9 blockers (**13.5 % → 5.3 %**).

| Case | Edit | Type |
| ---- | ---- | ---- |
| **1067** | Append to `input_text` after the κ value: *"with the total free energy F = ∫[f(c) + (κ/2)\|∇c\|²]dV"* | prompt clause |
| **1210** | Append to the ask: *"using the empirical relation E_c = 800 MeV/(Z+1.2)"*; delete the "The target is a solid" cue | prompt clause |
| **1447** | Append: *"take the thermal energy density of the radiating gas to be u = (3/2)n_e k_B T (electrons only)"* | prompt clause |
| **1467** | Either set `final_answer` = **0.011891** and fix Step 2 (preferred — it is the correct PET physics), **or** restate the datum as "the combined coincidence detection efficiency of the detector **pair**" **and** delete "to the final coincidence logic" | GT **or** two prompt edits |
| **2245** | Replace the parenthetical with *"where m\* is the **band** effective mass; take g_s = 2, g_v = 1"* and delete the `m*/(2πħ²)` line | prompt clause |
| **3242** | Append: *"the motion obeys ẍ + 2γẋ + ω₀²x = 0, so amplitude decays as e^{−γt} and stored energy as e^{−2γt}"*. Separately, make the two quoted γ values actually differ | prompt clause |
| **480** | Append the FHS convention sentence with the explicit plaquette formula | prompt clause |
| **3165** | Append: *"use the Echeverria–Finn fits Q = 2(1−a)^{−9/20}, Mω_R = 1 − 0.63(1−a)^{3/10}"* | prompt clause |
| **1024** | Restate the printed relation as ε₃α,CGS = A X_He³ ρ² **T₈⁻³** exp(−B/T₈) to match what the GT executes | prompt clause |
| **1026** | Append *"evaluate the finite-n replica expression (Z_n−1)/n at n = 14"* **and rename the sink** so it is not called "the quenched free energy" | prompt clause + label |
| **265** | State the relation verbatim and set `answer_unit` = `W·m` (drop "dimensionless") | prompt + metadata |
| **1924** | State the definition verbatim "evaluated in strict SI base units" and set `answer_unit` = `V^2` | prompt + metadata |
| **3395** | Print `k = 651400 dyn/cm` (no decimal point) and the 1965 value as `650000 dyn/cm` | prompt number |
| **304** | Set `final_answer` = **+0.544228** | one character |

## 15. Gate patches

### 15.1 C43 — widen the trigger (covers 6–7 blockers + both SYS-PROMPT gaps)

C43 currently fires on prompt *wording* patterns. Invert it to fire on the **corpus side**:

> **New trigger.** For the backing function of every graded step, parse its docstring for a pinned convention — a `Sign convention:` clause, a stated free-energy functional, a named fit/parametrization, a stated degeneracy or statistical weight, an explicit "this is X, not Y" disclaimer, or a `:param:`/`:return:` sentence that distinguishes the returned quantity from a near-neighbour. **If such a pin exists and no equivalent statement appears in `prompt_md`, fail the case.**

This is deterministic and needs no LLM: the pins are already structured text in the docstrings, and the audit already loads the function metadata. It subsumes case_1067 and case_1026 (the two SYS-PROMPT gaps), whose functions both document their convention perfectly and whose prompts inherit nothing.

Keep the existing phrasing triggers as an OR-branch — they catch a different, rarer shape.

### 15.2 C9-DET — a deterministic sibling to C9 (covers 4 blockers)

C9 today is an LLM-lane fixed-tolerance equality check. Add a deterministic arm asserting three things for every number in `prompt_md`:

1. **Round-trip.** Every numeric literal printed in `prompt_md` must **re-parse** to the value in `inputs_used`. This alone catches case_3395 (`651.400` vs `651400`) — and the concrete fix is a formatter guard: **never apply digit-group insertion to a numeric string that already contains a decimal point.**
2. **Unit-aware compare.** Convert the prompt's stated unit to the `input_domain` unit before comparing. Catches case_1506 (prompt eV, `inputs_used` s⁻¹ — and would have exposed the h-vs-ħ conversion) and case_259 (prompt M☉, `inputs_used` kg — the cgs/SI slip).
3. **No-rounding.** Reject when `inputs_used` is a *rounded* version of the prompt's stated value. Catches case_816, where a 4-s.f. truncation of μ and a rounded 195.5 K became a percent-level error through an exponential. Rule: `inputs_used` must equal the full-precision parse of the prompt string, not a re-rounded one.

Add a companion rule for exponential sinks: **carry full precision from stated inputs to frozen answer** — no intermediate rounding anywhere in the GT chain when the sink contains `exp`, `**`, or a large-argument special function.

### 15.3 Smaller gate fixes

| Gate | Change | Covers |
| ---- | ------ | ------ |
| **C40** | Remove or raise the `_MAX_BASE_SECONDS` cutoff that currently skips `check_conditioning`; add a **resolvability guard** — reject when `ω·Δt ≳ 1 rad`, when a quadrature grid has duplicate abscissae, or when `\|GT\| > Σ\|w_i f_i\|` for the prescribed rule | 1236 |
| **C33** | Extend beyond scalars so it inspects **array** inputs — a tabulated `g(r)` with `g ~ 10⁵`, `g(0) ≠ 0` and duplicate radii should fail the physical-domain check | 1298 |
| **C31** | Widen answer-type parity: if the ask fixes a **categorical answer set** ("state your answer as either X or Y"), reject `question_type: numerical` and a numeric `final_answer` | 867 |
| **C32** | Fire when a prompt-printed relation differs from the executed one — a build-time diff of the stated formula against the GT expression | 1024, 2245 |
| **C25/C47** | Replace substring matching with a check that any **baked-in empirical fit coefficient or exponent** inside the function (p = 2.5, Chachiyo's a/b) is either stated in the prompt or the case is failed | 759, 1478 |
| **C24** | Add `C-INT-BOUNDARY`: when a step applies `int()`/floor, reject fabricated inputs landing within ±0.1 of a `.5` boundary — re-fabricate rather than pin the rounding rule in prose | 579 |
| **new** | **Chain-edge convention check**: for every `y_as_x` edge, assert both ends share the same structure-coefficient convention (species factor, degeneracy, normalization) | 124 |
| **new** | **Stressor-teeth assertion**: recompute GT with each stale/decoy value; if the shift is <1 %, the stressor is decoration — warn or regenerate | 3242, 3395, 1447, 2245, 1024, 1210 |

## 16. Sequencing

| Phase | Work | Effect |
| ----- | ---- | ------ |
| **0 — today** | Run `scripts/_audit_return_dims.py` corpus-wide | Surfaces the whole `_return` mislabel class in one sweep; costs nothing |
| **1 — unblock** | Apply the 14 case-local edits in §14 | Round 6: 23 → 9 blockers, **13.5 % → 5.3 %**, under the bar without touching the corpus |
| **2 — durable** | Apply §12 (11 code patches) + §13 (3 docstrings), **mirroring into all 4 artefacts**, then refresh GT corpus-wide | Removes the recurring defects at source; expect other cases' answers to change |
| **3 — prevention** | C43 widening (§15.1) + C9-DET (§15.2) | Would have caught 10 of these 34 at generation time |
| **4 — hardening** | The §15.3 gate fixes | Covers the remaining single-instance classes |

Phases 1 and 2 are independent and can run in parallel; phase 1 does not need to be reverted once phase 2 lands, since the prompt clauses remain correct after the corpus fix (with two exceptions — **1447** and **480**, whose stopgap clauses pin the *current, wrong* convention and must be revisited once the corpus is corrected).

## 17. Expected residual

After phases 1–2, the 23 round-6 blockers reduce to the small set whose defect is neither a prompt clause nor a corpus one-liner: **1298** (regenerate the `g(r)` table on a strictly increasing grid), **1236** (rebuild with resolvable ω·Δt, or drop), and **55** (refreeze GT once the beam function is fixed). Round 5's 11 reduce similarly, dominated by the five wrong goldens in §12.

The honest caveat: **rounds 3 and 4 have never had a defense pass**, and their 19 and 33 blocker counts came from the same one-sided procedure that inflated round 5 by 2.2×. Before treating those numbers as a baseline, re-run the two-sided procedure on them — on this round's evidence roughly a third to a half of those calls will not survive.
