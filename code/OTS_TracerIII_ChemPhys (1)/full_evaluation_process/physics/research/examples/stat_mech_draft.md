# Few-shot exemplar — Statistical Mechanics

> **Domain:** Statistical Mechanics
> **dynamical_problem theme:** *ideal Bose gas and Bose-Einstein condensation thermodynamics*
> **figure_kind:** `DATA_PLOT` (a two-trace cooling-curve panel — condensate fraction `N0/N` and per-particle heat capacity `C_V/(N k_B)` both versus reduced temperature `T/T_c` — with the measured calorimetry markers and the trap/atom givens carried as **labeled inputs** in an inset)
> **Corpus functions exercised (GT chain):** `bose_einstein_condensation_temperature` → `bec_condensate_fraction` → `bec_heat_capacity_below_tc` → `bose_einstein_specific_heat_above_tc` → `ideal_bose_pressure` → `bec_lambda_transition_he4` → `bose_einstein_distribution`
>
> This is an **authoring exemplar** for the physics case generator. The "Model-facing prompt" block is the only part the student model sees. Everything under "Ground-truth chain" and "Why this is a good example" is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A dilute gas of spin-polarized rubidium-87 atoms is held in a **uniform (flat-bottomed, box) optical potential** and cooled by forced evaporation toward quantum degeneracy. For an ideal Bose gas the atomic number density and the atomic mass fix a single energy scale — the Bose-Einstein condensation temperature `T_c` — below which a macroscopic fraction of the atoms collapses into the zero-momentum ground state. That same `T_c` then governs the entire thermodynamic story the experimenters measure on the way down: the condensate fraction `N0/N = 1 - (T/T_c)^{3/2}` (the box/uniform exponent, not the harmonic-trap exponent), the per-particle heat capacity that rises as `T^{3/2}` below the transition and falls from a finite cusp toward the classical `3/2` plateau above it, and the saturated thermal pressure at the onset of condensation. The case finally contrasts this ideal-gas picture against the *strongly interacting* superfluid-helium lambda point — where interactions push the real transition well below the ideal-gas estimate — and against the microscopic Bose-Einstein occupation of a single thermal-scale mode.

This scenario exercises the corpus functions `bose_einstein_condensation_temperature`, `bec_condensate_fraction`, `bec_heat_capacity_below_tc`, `bose_einstein_specific_heat_above_tc`, `ideal_bose_pressure`, `bec_lambda_transition_he4`, and `bose_einstein_distribution` — all real members of the corpus theme *"ideal Bose gas and Bose-Einstein condensation thermodynamics."*

---

## Figure (figure_spec)

- **figure_kind:** `DATA_PLOT`
- **renderer:** matplotlib (reuse the chart lane; `figure_kind = DATA_PLOT`). Output PNG attached as a `figure` exhibit via the existing base64 image plumbing.
- **panel:** a single plot with **two y-traces sharing a common x-axis**. x-axis = reduced temperature `T/T_c` (dimensionless), drawn from 0 to 3.0 with a vertical dotted guide line at `T/T_c = 1` labeled only **"condensation onset"** (no temperature value printed). Left y-axis = condensate fraction `N0/N` (0 to 1). Right y-axis = per-particle heat capacity `C_V/(N k_B)` (0 to 2.2). The two traces are illustrative cooling curves; their *shapes* are shown, their *ordinate values are not annotated anywhere*.
- **plotted data (LABELED GIVENS — these are the x-axis read-points the model must use; the y-values are never printed):**
  - On the **condensate-fraction trace**, one filled marker sits at reduced temperature `T/T_c = 0.380`, tagged on the x-axis only as **"calorimetry point A"**. (This is the figure-read x-coordinate the student converts into an absolute temperature using the `T_c` from Q1, then feeds to the fraction and below-`T_c` heat-capacity questions.) The marker's **height on the `N0/N` axis is NOT labeled** — `N0/N` at that point is a ground-truth OUTPUT.
  - On the **heat-capacity trace**, one open marker sits at reduced temperature `T/T_c = 1.581`, tagged on the x-axis only as **"calorimetry point B"** (the above-transition read-point). Its **height on the `C_V/(N k_B)` axis is NOT labeled.**
  - A short horizontal dashed segment near the top-right of the heat-capacity trace is tagged **"classical high-temperature limit"** with **no numeric value** on it (the `3/2` Dulong-Petit-like value is a GT output and must not appear).
  - The peak of the heat-capacity trace at `T/T_c = 1` is drawn as a sharp kink but is **not annotated with its height** (the cusp value `(15/4) ζ(5/2)/ζ(3/2)` is a GT output).
- **inset box (LABELED GIVENS — all INPUTS, with units):**
  - `Atomic species:  rubidium-87  (single hyperfine state, spinless ideal Bose gas)`
  - `Atomic mass  m = 1.443 × 10⁻²⁵ kg`
  - `Atomic number density  n = 2.50 × 10¹⁹ m⁻³`
  - `Trap geometry:  uniform (flat-bottomed box) optical potential`
  - `Calorimetry read-points (reduced temperature T/T_c):  A = 0.380,  B = 1.581`
  - `Comparison fluid (final part):  liquid helium-4 at saturated vapour pressure`
- **figure_extraction targets:** Q2/Q3 require the student to read **calorimetry point A** (`T/T_c = 0.380`) off the x-axis and convert it to an absolute temperature with the Q1 result; Q4 requires reading **calorimetry point B** (`T/T_c = 1.581`). The reduced temperatures are the extractable givens; every ordinate (`N0/N`, `C_V`) is withheld.
- **leakage audit (author check, must pass):** no `T_c` value, no `N0/N` value, no `C_V/(N k_B)` value (neither the cusp `≈1.926`, nor the below-`T_c` `0.450`, nor the above-`T_c` `1.693`, nor the classical `1.500`), no pressure, no occupation number, no He-4 `T_lambda`, and no unit-equivalent of any of these (e.g. no nK temperature, no Pa pressure) appears on the figure. Axis labels, the inset, and the two marker tags carry **inputs only** (atom mass, density, geometry, and the two dimensionless `T/T_c` read-points).

---

## Model-facing prompt (the case the student sees)

> *(This block — and only this block — is rendered to the student model. It contains DATA ONLY: no equations, no constant tables, no derivations, no ground-truth values. The figure is attached as an image exhibit.)*

**Bose-Einstein condensation thermodynamics of a uniform rubidium-87 gas**

### Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response. Where the physics requires it, **state explicitly the statistical ensemble, the trap geometry / dimensionality you are assuming, and the temperature regime (above, at, or below the transition) for each part, and justify quantitatively which regime each calorimetry point falls in**, before you compute. Give clearly labeled final numbers in the requested SI units, and collect them in a short list at the end.

### Setup
A dilute gas of rubidium-87 atoms, all prepared in a single internal (hyperfine) state, is confined in a **uniform flat-bottomed optical box potential** and cooled by forced evaporation toward quantum degeneracy. The atomic mass, the atomic number density, the box geometry, and the comparison fluid for the final part are printed in the inset of **Figure 1**. The main panel of Figure 1 shows two measured cooling curves plotted against the gas temperature expressed as a fraction of its condensation temperature: the fraction of atoms that have collapsed into the single lowest-energy quantum state, and the heat capacity per atom. Two calorimetry points are marked on the horizontal axis — one on the condensate-fraction curve (point A) and one on the heat-capacity curve (point B) — at the reduced temperatures listed in the inset; a vertical guide marks the onset of condensation, and a dashed segment near the top right marks the classical high-temperature limit that the heat capacity approaches when the gas is warm.

**Figure 1.** *(attached image; `figure_kind = DATA_PLOT`)* — Condensate fraction and per-atom heat capacity versus reduced temperature `T/T_c` for the uniform rubidium-87 gas; inset lists the atomic mass, the atomic number density, the trap geometry, the two marked reduced-temperature calorimetry points, and the comparison fluid.

### Questions (answer all seven in order; show the governing relations, your method, and your reasoning)

1. From the atomic mass and the atomic number density given in the inset of Figure 1, determine the temperature at which this uniform gas begins to form a condensate. Report it in kelvin (and, for convenience, in nanokelvin). State the ensemble and the geometry/dimensionality assumptions that underlie the model you use, and the phase-space-density condition that defines the transition. **Show your work.**

2. Read **calorimetry point A** off the horizontal axis of Figure 1 and convert it, using your result from Q1, into an absolute gas temperature. At that temperature, determine the fraction of the atoms that occupy the single lowest-energy quantum state. State explicitly which side of the transition this point lies on and why the geometry of the trap fixes the exponent in the law you apply. Report the absolute temperature in nanokelvin and the fraction as a dimensionless number. **Show your work.**

3. Using the same temperature you established in Q2 (calorimetry point A), determine the heat capacity per atom of this gas there, expressed as a multiple of Boltzmann's constant. Before computing, **confirm quantitatively that this point lies in the condensed regime** and carry out the evaluation appropriate to that regime. Report the per-atom heat capacity as a dimensionless number. **Show your work.**

4. Now read **calorimetry point B** off the horizontal axis of Figure 1 and convert it, using your result from Q1, into an absolute gas temperature. Determine the heat capacity per atom there, again as a multiple of Boltzmann's constant. State which side of the transition point B lies on, and explain how the per-atom heat capacity behaves as the gas is warmed far above the transition versus how it behaves as the transition is approached from above — in particular, describe what happens to the heat capacity exactly at the onset and how the value you found in Q3 relates to the value as the onset is approached from above. Report the absolute temperature in nanokelvin and the per-atom heat capacity as a dimensionless number. **Show your work.**

5. At the very onset of condensation (the temperature from Q1, with the chemical potential at its limiting value for this gas), determine the pressure exerted by this uniform rubidium-87 gas. State the limiting value the chemical potential takes at onset and why, and identify what is special about the thermal pressure of an ideal Bose gas at and below this point. Report the pressure in pascals. **Show your work.**

6. The same cooling experiment is now imagined for liquid helium-4 at saturated vapour pressure (the comparison fluid named in the inset). First, using the known liquid-helium-4 number density and atomic mass, estimate the condensation temperature this fluid *would* have if it behaved as an ideal Bose gas, by the same method you used in Q1. Then state the temperature at which liquid helium-4 *actually* undergoes its superfluid transition, and report the ratio of the actual transition temperature to your ideal-gas estimate. Explain physically why these two temperatures differ and in which direction. Report both temperatures in kelvin and the ratio as a dimensionless number. **Show your work.**

7. Finally, return to the rubidium gas exactly at its condensation temperature from Q1. Consider a single excited single-particle mode whose energy, measured from the ground state, equals the thermal energy scale of the gas at that temperature, with the chemical potential at its onset value. Determine the mean number of atoms occupying that one mode. State the distribution you use and why it — rather than the classical or the fermionic counterpart — is the correct one here. Report the occupation as a dimensionless number. **Show your work.**

**Report:** the condensation temperature in K and nK; the two calorimetry-point absolute temperatures in nK; the condensate fraction, both per-atom heat capacities, the temperature ratio, and the modal occupation as dimensionless numbers; the onset pressure in pascals; and the helium-4 temperatures in K. Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

**Engine constants:** `h = scipy.constants.h`, `hbar = scipy.constants.hbar`, `k_B = scipy.constants.k`, `c = scipy.constants.c` (CODATA, as the corpus uses). Model-facing constants channel: the prompt gives the model NO constants — it must supply `h`, `hbar`, `k_B` from training; set per-step `tol_abs`/`tol_rel` to absorb any reasonable rounding of these (the chain is dominated by `(...)^{2/3}` and polylog ratios, so rounding `h`/`k_B` to 4 sig-figs moves `T_c` by < 0.1 %, well inside the 2 % tolerance). All GT in SI.

**Fabricated INPUTS (figure-borne + prose):**
- `m_Rb = 1.443e-25` kg  (inset; rubidium-87 atomic mass — matches the corpus `# check:` line)
- `n = 2.50e19` m⁻³  (inset; uniform-box atomic number density)
- `T/T_c|_A = 0.380` (figure x-axis, calorimetry point A → absolute `T_A = 0.380 · T_c`)
- `T/T_c|_B = 1.581` (figure x-axis, calorimetry point B → absolute `T_B = 1.581 · T_c`)
- He-4 comparison (Q6, prose + standard physical values the model is expected to know): `m_He4 ≈ 6.6465e-27` kg, liquid-He-4 number density `n_He4 ≈ 2.18e28` m⁻³.

These inputs were chosen so that (a) `T_c ≈ 158 nK` is a realistic uniform-gas BEC temperature but is **not** any tabulated constant the model could shortcut; (b) point A at `T/T_c = 0.380` sits unambiguously **below** the transition (so the condensed-phase `(T/T_c)^{3/2}` laws and `bec_heat_capacity_below_tc` apply and the regime declaration is forced and checkable); (c) point B at `T/T_c = 1.581` sits unambiguously **above** the transition (so the normal-phase fugacity-root branch of `bose_einstein_specific_heat_above_tc` genuinely runs — it is not the degenerate `T ≤ Tc` fallback — and a real `g_{3/2}(z)` root is required); and (d) the He-4 contrast (Q6) exposes the headline physics that the *interacting* lambda point (2.172 K) is **suppressed below** the ideal-gas estimate (~3.13 K), ratio ≈ 0.69.

| Step | Corpus function | Inputs → Output (SI) | Depends on |
|---|---|---|---|
| **S1** | `bose_einstein_condensation_temperature(n_density, m_boson, dos_exponent=0.5)` | `n_density=2.50e19 m^-3`, `m_boson=1.443e-25 kg`, `dos_exponent=0.5` (uniform 3D box) → `T_c = 1.580953e-07 K = 158.0953 nK` | — |
| **S2** | `bec_condensate_fraction(T, T_c)` | `T = 0.380·T_c = 6.0076e-8 K` (≈ 60.08 nK, from figure point A), `T_c = T_c(S1)` → `N0/N = 0.766198` (dimensionless) | S1, figure read A |
| **S3** | `bec_heat_capacity_below_tc(T, T_c)` | `T = 0.380·T_c (point A)`, `T_c = T_c(S1)` → `C_V/(N k_B) = 0.450226` (dimensionless) | S1, figure read A |
| **S4** | `bose_einstein_specific_heat_above_tc(T, Tc)` | `T = 1.581·T_c = 2.4994e-7 K` (≈ 249.9 nK, from figure point B), `Tc = T_c(S1)` → `C_V/(N k_B) = 1.692670` (dimensionless); the normal-phase fugacity root `z` is solved internally (`g_{3/2}(z) = (Tc/T)^{3/2} ζ(3/2)`) | S1, figure read B |
| **S5** | `ideal_bose_pressure(T, m_boson, mu_chem)` | `T = T_c(S1)`, `m_boson=1.443e-25 kg`, `mu_chem = 0.0 J` (onset, z=1) → `P = 2.802161e-11 Pa` (saturated thermal pressure; `g_{5/2}(1)=ζ(5/2)=1.341487`) | S1 |
| **S6** | `bec_lambda_transition_he4()` **and** `bose_einstein_condensation_temperature(n_He4, m_He4)` | ideal-gas estimate: `n=2.18e28 m^-3`, `m=6.6465e-27 kg` → `T_c,ideal = 3.1328 K`; actual lambda point: `bec_lambda_transition_he4() = 2.172 K`; derived ratio `T_lambda / T_c,ideal = 0.6933` (dimensionless) | S1 (same method) |
| **S7** | `bose_einstein_distribution(E, mu_chem, T)` | `E = k_B·T_c(S1)` (one thermal-scale excited mode), `mu_chem = 0.0 J`, `T = T_c(S1)` → `n_BE = 0.581977 = 1/(e−1)` (dimensionless) | S1 |

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted):**

| item | description | expected | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|---|
| gt_001 | condensation temperature `T_c` (S1) | 1.580953e-07 | K | 0.02 | stated | formula |
| gt_001b | same `T_c` expressed in nanokelvin (S1) | 158.0953 | nK | 0.02 | stated | formula |
| fx_002 | figure-read reduced temperature, point A (Q2) | 0.380 | — | 0.01 | stated | **figure_extraction** |
| gt_003 | absolute temperature at point A, `0.380·T_c` (Q2) | 60.076 | nK | 0.02 | stated | formula |
| gt_004 | condensate fraction `N0/N` at point A (S2) | 0.766198 | — | 0.03 | stated | formula |
| gt_005 | per-atom heat capacity `C_V/(N k_B)` below `T_c` at point A (S3) | 0.450226 | — | 0.03 | stated | formula |
| fx_006 | figure-read reduced temperature, point B (Q4) | 1.581 | — | 0.01 | stated | **figure_extraction** |
| gt_007 | absolute temperature at point B, `1.581·T_c` (Q4) | 249.94 | nK | 0.02 | stated | formula |
| gt_008 | per-atom heat capacity `C_V/(N k_B)` above `T_c` at point B (S4) | 1.692670 | — | 0.03 | stated | formula |
| gt_009 | saturated onset pressure `P` (S5) | 2.802161e-11 | Pa | 0.04 | stated | formula |
| gt_010 | ideal-gas BEC temperature for He-4 density (S6) | 3.1328 | K | 0.03 | stated | formula |
| gt_011 | actual He-4 lambda-point temperature (S6) | 2.172 | K | 0.01 | stated | formula |
| gt_012 | ratio `T_lambda / T_c,ideal` (S6) | 0.6933 | — | 0.04 | stated | formula |
| gt_013 | modal Bose-Einstein occupation `n_BE` at `E=k_B T_c`, `μ=0` (S7) | 0.581977 | — | 0.03 | stated | formula |
| ic_014 | **Declared** the grand-canonical ensemble and the **uniform/box 3D** geometry (so the condensate-fraction exponent is `3/2`, NOT the harmonic-trap `3`) | true | — | 0.0 | **never_stated** | llm_judge |
| ic_015 | **Declared the regime** of each calorimetry point with a quantitative `T/T_c` justification: point A is condensed (`T/T_c = 0.380 < 1`), point B is normal (`T/T_c = 1.581 > 1`) | true | — | 0.0 | **never_stated** | llm_judge |
| ic_016 | Stated the transition condition as phase-space-density saturation `n λ_dB³ = ζ(3/2) ≈ 2.612` (equivalently `μ → 0`), not merely quoted a formula | true | — | 0.0 | **never_stated** | llm_judge |
| ic_017 | Identified the heat-capacity behaviour correctly: a **finite cusp** at `T_c` with value `(15/4) ζ(5/2)/ζ(3/2) ≈ 1.926`, **continuous** in `C_V` but with a **discontinuous slope** (the ideal-gas λ-like kink), rising as `T^{3/2}` from below and decaying to the classical `3/2` from above | true | — | 0.0 | **never_stated** | llm_judge |
| ic_018 | At onset set `μ = 0` (`z = 1`) and recognized the **saturated/density-independent** thermal pressure `P = (k_B T/λ_dB³) ζ(5/2)`, the condensate contributing no pressure | true | — | 0.0 | **never_stated** | llm_judge |
| ic_019 | Explained that the He-4 lambda point is **suppressed below** the ideal-gas estimate because **strong interactions and zero-point motion** make He-4 a quantum liquid (ideal-gas BEC is only a qualitative scale-setter) | true | — | 0.0 | **never_stated** | llm_judge |
| ic_020 | Justified using **Bose-Einstein** statistics (indistinguishable integer-spin bosons; `−1` in the denominator) rather than Maxwell-Boltzmann or Fermi-Dirac, and noted the occupation is finite because the mode energy `> μ` | true | — | 0.0 | **never_stated** | llm_judge |
| ic_021 | Did NOT shortcut any quantity from a tabulated material value — derived `T_c` (and the He-4 ideal estimate) from the given `n` and `m` | true | — | 0.0 | **never_stated** | llm_judge |

**Solvability proof:** the chain was executed numerically with the corpus function bodies and CODATA constants. All thirteen numeric leaves are finite and reproduce as tabulated; the corpus `# check:` cross-checks all pass — `bose_einstein_condensation_temperature` reproduces the documented Rb-87 (`n=1e19 → 8.583e-8 K`) check; `bec_heat_capacity_below_tc` reproduces the cusp `1.9257` as `T → T_c⁻` and the `(T/T_c)^{3/2}` scaling; `bose_einstein_specific_heat_above_tc` reproduces its documented `T=2T_c → 1.631381` check and its `T → T_c⁺` cusp `1.925672` (point B at `1.581 T_c` correctly returns the genuine normal-phase value `1.692670` via the internal `brentq` fugacity root — not the degenerate fallback); `ideal_bose_pressure` reproduces `g_{5/2}(1)=ζ(5/2)=1.341487` and the closed-form `P = k_B T/λ³ · ζ(5/2)` to machine precision; `bose_einstein_distribution` returns `1/(e−1)=0.581977`. No NaN/Inf, no degenerate branch hit unintentionally. `solve_method`: S1 = `integrate` (Bose moment quadrature) then closed-form invert; S2 = `closed_form`; S3 = `integrate` (polylog quadrature + numerical `dU/dT`); S4 = `root_find` (fugacity `brentq`) + `integrate`; S5 = `integrate` (`g_{5/2}` quadrature); S6 = `closed_form` (lookup constant) + `integrate` (ideal estimate); S7 = `closed_form`.

**Conservation / frame / coordinates (per plan §8):** N/A for conservation and coordinates. Every output is a scalar thermodynamic property (temperature, dimensionless fraction/heat-capacity/occupation, scalar pressure) in the lab frame; `conservation_applicable = false`; all outputs are coordinate- and frame-invariant scalars, so the coordinate/frame gate flags are **no-ops** for this case (correctly — there is no vector/tensor output to re-derive). The graded "declaration" dimensions that genuinely matter here are the **ensemble**, the **trap geometry/dimensionality** (which fixes the `3/2` vs `3` exponent — the single most common physics error in this problem), and the **regime** of each calorimetry point (ic_014, ic_015), all of which map to method rubric rows.

**Units notes (author):**
- `bose_einstein_condensation_temperature` returns **K** (the harness may also grade the nK restatement gt_001b via the explicit K↔nK factor `1e9`, a pure SI-prefix scaling, never a cross-dimension bridge).
- `bec_condensate_fraction`, `bec_heat_capacity_below_tc`, and `bose_einstein_specific_heat_above_tc` return **dimensionless** numbers (`N0/N` and `C_V/(N k_B)`); the "carries correct units" method item is skipped for these (dimensionless outputs, per plan §7).
- `ideal_bose_pressure` returns **Pa**. The model-facing prompt states the gas is uniform with a given number density, so the pressure convention is fully determined from the data.
- `bec_lambda_transition_he4` returns **K** (a parameterless physical constant, 2.172 K).
- `bose_einstein_distribution` returns a **dimensionless** occupation; its argument `E` and `mu_chem` are both in **J**, and the model must form `E = k_B·T_c` (a J-valued thermal energy) — the harness checks the resulting occupation, not the intermediate energy.
- **Critical regime guard (author):** the corpus `bec_condensate_fraction` and `bec_heat_capacity_below_tc` implement the **uniform/box** law (exponent `3/2`). The prompt therefore *states the trap is a uniform flat-bottomed box* so the GT functions are the physically correct ones for the stated scenario; a model that silently assumes the (more common experimentally) harmonic trap would use exponent `3` and miss gt_004/gt_005 — which is exactly why ic_014 grades the geometry declaration. This is a deliberate, fair regime distinction, fully determined by the figure inset ("Trap geometry: uniform flat-bottomed box optical potential").

---

## Why this is a good example

This exemplar teaches the generator the full house style on a canonical statistical-mechanics qualifier problem — the ideal-Bose-gas BEC cascade (`T_c` from density and mass → condensate fraction → the heat-capacity cusp on both sides of the transition → saturated onset pressure → the interacting-vs-ideal helium contrast → microscopic Bose occupation) — while obeying every R1–R10 rule. It is **figure-as-data**: the inset carries the two genuine scalar inputs (`m`, `n`) plus the trap geometry, and Q2/Q4 force real `figure_extraction` (read the two dimensionless `T/T_c` markers off the x-axis and convert them with the Q1 result), yet the figure shows **no `T_c`, no `N0/N` ordinate, no `C_V` ordinate, no cusp value, no plateau value, no pressure** — zero GT-output leakage, inputs only. It enforces **units discipline** without printing a formula or constant table: kelvin and the nanokelvin SI-prefix restatement, pascals for pressure, and the careful distinction between the *dimensionless* fraction/heat-capacity/occupation outputs and the dimensional `T_c`/pressure outputs. It is a true **compound-sequential chain**: every later question consumes `T_c` from Q1 (the figure reads are *reduced* temperatures that are meaningless until multiplied by the Q1 result), so a single early slip in `T_c` propagates through six downstream answers — exactly the per-step-graded dependency structure the platform rewards. It demands the **declarations that actually matter for this physics** — the grand-canonical ensemble, the uniform/box geometry that fixes the `3/2` exponent (the single most common student error, deliberately made gradeable via ic_014), and the explicit above/at/below-transition regime of each calorimetry point with quantitative `T/T_c` justification — rather than a vacuous frame/coordinate statement for scalar quantities. It separates **numerical vs closed-form answer formats**: several leaves require genuine numerics (the Bose-moment quadrature for `T_c`, the polylog quadrature plus a numerical temperature derivative for the below-`T_c` heat capacity, and an internal fugacity root-find for the above-`T_c` heat capacity at point B), while others are closed-form (the `(T/T_c)^{3/2}` fraction, the `ζ(5/2)` saturated pressure, the `1/(e−1)` occupation) — teaching the model when a clean closed form is licensed and when a polylogarithmic/root-finding evaluation is unavoidable. And it builds in **never-stated discriminators with real physical content** — the box-vs-harmonic exponent, the phase-space-density transition criterion `nλ³=ζ(3/2)`, the finite-cusp-with-discontinuous-slope character of the ideal-gas λ transition, the `μ→0` saturated-pressure insight, the interaction-suppression of the He-4 lambda point below the ideal estimate, and the bosonic-statistics justification — so a strong model is rewarded for volunteering the correct quantum-statistical-mechanics reasoning, not merely for arithmetic. Every numeric leaf is proven solvable by the named corpus functions, so the ground-truth engine can actually grade it.
