# Few-shot exemplar — High Energy & Particle Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches the generator (a) **figure-as-data** — a labelled `DATA_PLOT` cross-section spectrum that carries INPUTS only, never an output or any component/magnitude/order-of-magnitude of one; (b) a **long compound-sequential chain** in which each answer is consumed by the next (7 graded sub-questions, the true roots being the figure identity, the figure-extracted calibration point, and the appendix givens); (c) strict **R9 DATA-ONLY** hygiene — no formulas, no constant tables (no CODATA/PDG sheet, no Gamow-factor worksheet, no Sommerfeld-parameter definition, no Maxwell–Boltzmann definition), no derivations, and no ground-truth-output value in ANY unit, prose **or** figure label, anywhere in the model-facing prompt; (d) an **explicit regime/frame/coordinate declaration** demanded up front where the physics requires it (center-of-mass energy is the kinematic variable; sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail is the mechanism); and (e) the **numerical-vs-closed-form answer-format discipline** with per-step tolerances and scientific-notation format for the small/large magnitudes. It is grounded in the corpus `dynamical_problem` theme **"thermonuclear reaction rates and the Gamow window in stellar burning,"** so the ground-truth engine can execute it end-to-end with the exact corpus functions, GT frozen **before** any scenario prose.
>
> **Domain:** High Energy & Particle Physics — Nuclear Astrophysics / Thermonuclear Reactions
> **Corpus theme:** `thermonuclear reaction rates and the Gamow window in stellar burning`
> **Corpus functions exercised (GT chain), all verified present with the stated signatures and return units:**
> `coulomb_barrier_height(Z1, Z2, A1, A2, r0=1.25) -> MeV`;
> `reduced_mass(m1, m2) -> kg` (SI cross-check for the author-formed `mu_amu`; see Step 2);
> `gamow_peak_energy(Z1, Z2, T_keV, mu_amu) -> keV`;
> `gamow_window_width(E_0, T_keV) -> keV`;
> `s_factor_parameterization(sigma, E_cm_keV, eta) -> keV*barn`;
> `fusion_cross_section_parameterized(E_keV, S_factor_keV_barn, Z1, Z2, reduced_mass_amu) -> barn`;
> `astrophysical_s_factor(S_E_callable, Z1, Z2, mu_amu, T_keV, E_max_keV) -> m^3/s` (**named "s_factor" in the corpus but it returns the Maxwellian reactivity ⟨σv⟩** — it performs the `scipy.integrate.quad` Gamow-window integral; the author must not be misled by the name);
> `thermonuclear_reaction_rate(n1, n2, sigma_v_avg) -> m^-3 s^-1`.
> **figure_kind:** `DATA_PLOT` — a measured fusion cross-section spectrum σ(E_cm) on log–log axes from an underground-accelerator campaign (renderer: **matplotlib**, the finance line/scatter chart lane generalized; `role = data_source`).
> **Format vehicle:** F6 — Exam / Problem Set (a nuclear-astrophysics qualifier item with a data appendix).
> **chain_disclosure:** explicit ("answer in order; each part uses your earlier results").

---

## Dynamical problem

The core of a 1.5-solar-mass main-sequence star burns hydrogen through the **CNO cycle**, whose rate-limiting bottleneck is the proton-capture reaction **¹⁴N(p,γ)¹⁵O**. An underground-accelerator group — the kind of deep, low-background facility built specifically to push charged-particle cross sections down toward stellar energies — has measured the bare-nucleus fusion cross section of this reaction over a band of center-of-mass energies and published the spectrum. The case characterizes the reaction from the classical Coulomb obstacle through to the stellar burning rate. The student must, in order: compute the **classical Coulomb barrier** the proton and the nitrogen nucleus must overcome; form the **reduced mass** of the pair; locate the **Gamow-peak energy** and the **Gamow-window width** — the narrow band of center-of-mass energies where essentially all the fusion actually occurs at the core temperature; convert one measured cross-section point read off the published spectrum into the slowly varying **astrophysical S-factor**; use that S-factor to **predict the cross section down at the Gamow-peak energy** (orders of magnitude below where it can be measured directly); fold the S-factor through the Maxwell–Boltzmann distribution to obtain the **thermally averaged reactivity** ⟨σv⟩; and finally combine that reactivity with the core ion densities to obtain the **volumetric reaction rate** that powers the star.

This is hard for an un-augmented model in exactly the way case1 (TOV) is. The reactivity ⟨σv⟩ is obtained by **numerically integrating the sharply peaked Gamow-window integrand** (`scipy.integrate.quad`, precisely what the corpus `astrophysical_s_factor` does), so a tool-less model can at best approximate it with the saddle-point/Gaussian estimate ⟨σv⟩ ∝ exp(−3E₀/kT), while a strong model reproduces the integral. The discriminating physics claims are **never-stated reasoning the model must volunteer**: that the Gamow peak sits **far below** the Coulomb barrier and **far above** kT (so the reaction is pure sub-barrier quantum tunnelling of the high-energy Maxwell–Boltzmann tail, not classical barrier-crossing); that the **center-of-mass energy** — not the lab energy — is the relevant kinematic variable for both the cross section and the rate; that the S-factor is introduced precisely **because** it varies slowly enough to extrapolate to energies where σ(E) cannot be measured; and that the resulting CNO rate carries an **extreme temperature sensitivity** (rate ∝ Tᵛ with a large, E₀-set exponent ν), which is why the CNO cycle dominates in hot, massive-star cores. None of those are stated in the prompt.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — a measured cross-section **spectrum**, σ versus center-of-mass energy, rendered as discrete data points with error bars on **log–log axes** (the canonical way nuclear-astrophysics cross sections are published), **not** a schematic. **Renderer:** matplotlib (the finance scatter/line chart lane generalized; `role = data_source`; a publication-quality PNG at 150 dpi). The figure is generated **per case** from the fabricated INPUT values and shows **only inputs** — it must contain **no** Coulomb-barrier value, **no** Gamow-peak energy or window width, **no** S-factor, **no** extrapolated cross section at the Gamow peak, **no** reactivity, **no** reaction rate, and **no** component, order-of-magnitude, or barn-/m³ s⁻¹-equivalent of any of those outputs.

**Scene.** A single set of log–log axes.
- **x-axis:** center-of-mass energy `E_cm`, in keV, **log scale**, spanning roughly 80 keV to 1000 keV (the measured laboratory band — deliberately well **above** the stellar Gamow window, which the model must compute and will find lies off the left edge of the measured data).
- **y-axis:** fusion cross section `σ`, in barn, **log scale**, spanning the steeply falling measured values; the curve drops by several orders of magnitude from right to left as the Coulomb barrier shuts the reaction off — this steep fall is the visual motivation for the S-factor. The y-axis **numeric tick labels are removed** (axis line, title and unit present; gridline values stripped) so no cross-section magnitude can be read off the ordinate except at the one explicitly annotated calibration point.
- A series of ~8 **measured data points** with vertical error bars trace the falling cross section across the measured band (these are context: they show the trend and that the data stop well above the burning window). They are placed monotonically (a smooth steep fall, no resonance bump — this is the non-resonant region) and styled identically except for the one highlighted marker.
- **One** data point is drawn as a larger filled marker and is **explicitly annotated with its coordinates** — both its center-of-mass energy (on the x-axis, via a dropped vertical guide line to the axis with the value printed at the foot) and its measured cross-section value (printed in a text box next to the marker). This is the single calibration point the model must read off and convert; it is an **input** — the measured σ at a known E_cm.
- A short caption identifies the reaction and cues the regime ("bare-nucleus cross section, non-resonant region; underground-accelerator data").

**Labelled givens (every label is an INPUT with units — no outputs):**

| Label on figure | Symbol | Value | Unit | Role in chain |
|---|---|---|---|---|
| Energy of the highlighted calibration point (x-axis, via the dropped guide line) | `E_meas` | **120** | keV (center-of-mass) | **figure_extraction**: read the highlighted point's abscissa; it is the energy at which S(E) is evaluated and feeds `s_factor_parameterization` |
| Measured cross section at the highlighted point (printed beside the marker) | `σ_meas` | **1.09 × 10⁻¹⁰** | barn | **figure_extraction**: read the highlighted point's ordinate label; feeds `s_factor_parameterization` |
| Reaction identity — projectile (caption) | ¹H | `Z₁ = 1, A₁ = 1` | (dimensionless) | sets charges/masses for barrier, reduced mass, Gamow peak |
| Reaction identity — target (caption) | ¹⁴N | `Z₂ = 7, A₂ = 14` | (dimensionless) | sets charges/masses for barrier, reduced mass, Gamow peak |

**Other inputs that live in the prompt data block (not on the figure):**

| Quantity | Symbol | Value | Unit | Role |
|---|---|---|---|---|
| Stellar core temperature (as thermal energy) | `kT` | 2.5 | keV | feeds `gamow_peak_energy`, `gamow_window_width`, `astrophysical_s_factor` |
| Proton number density in the core | `n_p` | 5.0 × 10³¹ | m⁻³ | feeds `thermonuclear_reaction_rate` |
| ¹⁴N number density in the core | `n_N` | 3.0 × 10²⁷ | m⁻³ | feeds `thermonuclear_reaction_rate` |

**Figure hygiene notes for the renderer (enforce at codegen):**
- The calibration point's coordinates (`120 keV`, `1.09 × 10⁻¹⁰ barn`) appear **only** as the figure annotation — they must NOT also be printed in any table or sentence in the prompt (figure-first / chart-first rule; this is the `figure_extraction` content for Q4). The reaction identity, temperature and densities live in the prompt data block.
- **Strip the y-axis numeric tick labels** except for the single annotated calibration marker. The whole point of the spectrum is that the model must NOT be able to read a cross section at an arbitrary energy off the ordinate — only the one explicitly given calibration point is an input; every other σ value (and in particular σ at the Gamow peak) is a graded output and must be computed, not read.
- The Gamow window must **not** be drawn, shaded, or annotated on the plot. The measured band sits deliberately to the right of it; the model has to discover (by computing E₀) that the stellar burning energy lies *below* the leftmost measured point. Drawing the window would leak E₀.
- Do **not** print E₀, the barrier energy, the S-factor, or any reactivity/rate as text, marker, or axis tick anywhere on the figure.
- Give the measured data points and the highlighted calibration marker equal styling weight aside from the one larger marker; do not color-code by any computed quantity.

**Renderability check (matplotlib, concrete):** the renderer needs only `ax.set_xscale('log')`, `ax.set_yscale('log')`, `ax.errorbar(E_list, sigma_list, yerr=…, fmt='o')` for the context points, a second `ax.scatter([120],[σ_hi], s=large)` for the highlighted marker, `ax.annotate('σ = 1.09e-10 barn', …)` beside it, `ax.axvline(120, ymax=…)` (the dropped guide) with `ax.text(120, y_bottom, '120 keV')`, and `ax.yaxis.set_ticklabels([])` to strip the ordinate labels. All elements are standard matplotlib primitives — this is the finance line/scatter lane with the y-tick labels removed and one annotated marker added; no schematic-drawing library is required.

---

## Model-facing prompt (the case the student sees)

> Render this as `prompt.md`. It contains **DATA ONLY** — no formulas, no constant tables (no Sommerfeld/Gamow worksheet, no `1 amu = … keV` or fine-structure-constant cheat-sheet, no Maxwell–Boltzmann definition), no derivations, and **no ground-truth-output value, order-of-magnitude, or unit-equivalent** (R9). The calibration cross-section point lives only on the figure; every other input lives in the data block, so at most one source is named per question.

---

# Nuclear Astrophysics Qualifier — The CNO Bottleneck ¹⁴N(p,γ)¹⁵O

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any Python package, numerical solver, or calculator tool; or read any file from disk. You may read the appendix figure and table provided below. Supply every physical constant, conversion factor, and governing relation from your own training — none are given here. Write a single worked solution as a markdown response: show the governing equations and your method, carry full precision through intermediate steps (do not round an intermediate before substituting it onward), and give clearly labelled final numbers in the requested units, using scientific notation where the magnitude warrants it.

## Setup
Hydrogen burning in the core of a 1.5-solar-mass main-sequence star proceeds through the CNO cycle, whose slowest (rate-controlling) step is proton capture on nitrogen-14, ¹⁴N(p,γ)¹⁵O. An underground-accelerator group has measured the **bare-nucleus** fusion cross section of this reaction; their published spectrum is the appendix figure. You are to characterize the reaction from the classical Coulomb obstacle through to the volumetric burning rate in the stellar core.

**Declaration step (do this first, before any computation).** State at the top of your answer:
- the **reference frame / energy variable** you will use throughout — i.e. which energy variable is the physically relevant one for the fusion cross section and the reaction rate;
- the **regime** — the physical mechanism that lets the reaction proceed at stellar energies given the Coulomb obstacle you are about to quantify, and the assumptions it relies on (resonant vs non-resonant, screened vs bare-nucleus, degenerate vs non-degenerate, relativistic vs non-relativistic).

Each of these maps to a graded criterion, so make them explicit rather than implicit.

## Appendix A — measured cross-section spectrum

The bare-nucleus fusion cross section of ¹⁴N(p,γ)¹⁵O measured by the underground-accelerator campaign is shown below as a function of center-of-mass energy. One calibration point is highlighted and labelled with its coordinates. **Read the highlighted point's center-of-mass energy and its measured cross section off the figure** where the questions call for them.

![Measured 14N(p,gamma)15O cross-section spectrum](figures/hep.png)
*Filled markers with error bars: measured bare-nucleus cross section, log–log axes. The larger highlighted marker is annotated with its coordinates. Reaction: ¹H + ¹⁴N (Z = 1, A = 1 on ¹H; Z = 7, A = 14 on ¹⁴N), non-resonant region.*

## Appendix B — stellar core conditions

| Quantity | Value |
| --- | --- |
| Core temperature (as thermal energy, k·T) | 2.5 keV |
| Proton number density in the core | 5.0 × 10³¹ m⁻³ |
| Nitrogen-14 number density in the core | 3.0 × 10²⁷ m⁻³ |

## Questions (answer in order; each part uses your earlier results)

**Q1.** Treating both nuclei as touching uniformly charged spheres at contact, determine the **classical Coulomb barrier height** for ¹H + ¹⁴N, in MeV. Use the reaction identity given in the figure caption. Show your work.

**Q2.** Determine the **reduced mass** of the ¹H + ¹⁴N system, expressed in atomic mass units. Show your work. (You will reuse this in the following parts.)

**Q3.** For the core temperature in Appendix B and your reduced mass from Q2, determine **(a) the Gamow-peak energy** — the center-of-mass energy at which the thermonuclear reaction is most effective — and **(b) the Gamow-window width** about that peak, both in keV. Then state, in one sentence each, how the Gamow-peak energy compares with the Coulomb barrier from Q1 and with the thermal energy k·T from Appendix B, and what that comparison implies about the mechanism by which the reaction proceeds. Show your work.

**Q4.** Read the **center-of-mass energy and the measured cross section of the highlighted calibration point** off the appendix figure. From those two values (and the reduced mass from Q2), determine the **astrophysical S-factor** at that energy, in keV·barn. Show your work, and state explicitly why the S-factor — rather than the cross section itself — is the quantity one extrapolates toward stellar energies.

**Q5.** Assuming the S-factor varies negligibly between the measured calibration energy and the stellar burning energy, use your S-factor from Q4 to **predict the fusion cross section at the Gamow-peak energy** from Q3, in barn. Show your work, and comment in one line on the size of this cross section relative to the measured calibration value and why it cannot be measured directly in the laboratory.

**Q6.** Using your S-factor from Q4 (taken as energy-independent across the window), the reduced mass from Q2, and the core temperature from Appendix B, determine the **thermally averaged reactivity** ⟨σv⟩ for this reaction, in SI units of m³ s⁻¹. State the method you use to evaluate the thermal average and which energy band dominates it. Show your work.

**Q7.** Using your reactivity from Q6 together with the two core number densities in Appendix B, determine the **volumetric reaction rate** of ¹⁴N(p,γ)¹⁵O in the stellar core, in reactions per cubic metre per second. State whether an identical-particle symmetry factor is required here and why. Show your work, and close with a one-line statement of how sensitively this rate would respond to a small increase in the core temperature, with the reason.

**Report.** End your answer with a short labelled list of your final results for Q1 through Q7, each with its unit.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All center-of-mass / nuclear energies in keV or MeV as the corpus functions require; reactivity and rate in SI. The **engine** uses scipy CODATA constants (the model is NOT told these and must supply them from training): fine-structure constant `alpha_fs = scipy.constants.alpha`, elementary charge `e_charge = scipy.constants.e`, `epsilon_0`, `hbar`, atomic-mass constant `scipy.constants.physical_constants['atomic mass constant']`, and the corpus convention `1 amu·c² = 931.494 × 10³ keV`. Reaction identity from the figure: **Z₁ = 1, A₁ = 1 (¹H); Z₂ = 7, A₂ = 14 (¹⁴N)**. Core conditions from Appendix B: **kT = 2.5 keV**, **n_p = 5.0 × 10³¹ m⁻³**, **n_N = 3.0 × 10²⁷ m⁻³**. Figure-extracted calibration point: **E_meas = 120 keV (c.m.)**, **σ_meas = 1.09 × 10⁻¹⁰ barn**. Every GT value below was produced by a live call to the named corpus function and re-verified numerically before this prose was written (CLAUDE.md invariant 1: GT precedes copy).

> **Per-component tolerances** follow case1 conventions: **3 % relative** on the directly-computed closed-form scalar leaves (barrier, reduced mass, Gamow peak, width, S-factor, predicted σ); **5 %** on the integrated reactivity ⟨σv⟩ and the rate (the Gamow-window quadrature plus the steep exponential compound) — and the rate also inherits the figure-extraction read tolerance on σ_meas. Every step emits **one atomic rubric item per scalar leaf** (binary/value-with-rule per CLAUDE.md invariant 8). Two enum/boolean method leaves (the regime/frame declaration and the identical-particle-factor judgment) are graded exact.

**Step 1 — Coulomb barrier: `coulomb_barrier_height(Z1=1, Z2=7, A1=1, A2=14)`** (default `r0 = 1.25` fm)
`R_touch = 1.25·(1^{1/3} + 14^{1/3})·10⁻¹⁵ m`; `V_C = Z₁Z₂e²/(4πε₀R_touch)`, returned in MeV.
→ **V_C ≈ 2.3647 MeV**. Depends on: figure identity only. *(This is the classical obstacle; everything downstream is sub-barrier tunnelling.)*

**Step 2 — reduced mass in amu (author-formed; corpus `reduced_mass` is the SI cross-check)**
The Gamow functions take `mu_amu` directly, so the author forms it from the mass numbers in the atomic-mass-unit convention, `μ = A₁A₂/(A₁+A₂) = (1·14)/(1+14) amu`.
→ **μ ≈ 0.93333 amu**. Depends on: figure identity only.
*Corpus-grounding note:* the corpus `reduced_mass(m1, m2)` works in **SI** — it takes kg and returns kg (`μ = m1·m2/(m1+m2)`). Calling it with `m1 = 1·u`, `m2 = 14·u` (u = `atomic mass constant`, kg) and dividing the result by `u` returns **0.93333 amu** exactly, confirming the mass-number ratio used here. (Using exact nuclide masses instead of mass numbers shifts μ by < 0.1 %, inside the 3 % tolerance.) The model must form `mu_amu` itself; it is never stated.

**Step 3a — Gamow-peak energy: `gamow_peak_energy(Z1=1, Z2=7, T_keV=2.5, mu_amu=0.93333)`**
Engine forms `E_G = 2·μc²·(π·α·Z₁Z₂)²` with `μc² = 0.93333·931494 keV`, then `E₀ = (E_G·kT²/4)^{1/3}`, returned in keV.
→ **E₀ ≈ 41.21 keV**. Depends on: **Step 2** + data (`kT`).

**Step 3b — Gamow-window width: `gamow_window_width(E_0=41.21, T_keV=2.5)`**
`Δ = 4·√(E₀·kT/3)`, returned in keV.
→ **Δ ≈ 23.44 keV**. Depends on: **Step 3a** + data (`kT`).
*Comparison leaves (graded):* `E₀ (≈41 keV) ≪ V_C (≈2365 keV)` → **sub-barrier by a factor ≈ 57**; `E₀ (≈41 keV) ≫ kT (2.5 keV)` → **E₀/kT ≈ 16.5**. Mechanism the model must state: the reaction proceeds by **quantum tunnelling of the high-energy tail of the Maxwell–Boltzmann distribution through the Coulomb barrier**; the Gamow peak is the compromise between the falling Boltzmann factor `exp(−E/kT)` and the rising tunnelling probability `exp(−√(E_G/E))`.

**Step 4 — astrophysical S-factor: `s_factor_parameterization(sigma=1.09e-10, E_cm_keV=120, eta=η(120))`**
The Sommerfeld parameter at the measured energy (author value, computed exactly the way `fusion_cross_section_parameterized` does internally): `η = Z₁Z₂e²/(4πε₀ℏv)` with `v = √(2E/μ)`, `E = 120 keV`, `μ = 0.93333 amu` → **η ≈ 3.0744**, so `2πη ≈ 19.317`.
`S = σ·E·exp(2πη) = 1.09e-10 · 120 · e^{19.317}`, returned in keV·barn.
→ **S ≈ 3.20 keV·barn**. Depends on: **Step 2** (μ) + figure (`E_meas`, `σ_meas`).
*Method leaf (graded):* the model must (a) work in the **center-of-mass** energy (the figure abscissa is c.m., not lab), (b) compute η itself (never stated), and (c) explain that S(E) is extrapolated rather than σ(E) **because dividing out the steep Gamow penetrability `exp(−2πη)` and the 1/E geometric factor leaves a slowly varying nuclear quantity** that can be carried from 120 keV down to the ≈41 keV window.

**Step 5 — predicted cross section at the Gamow peak: `fusion_cross_section_parameterized(E_keV=41.21, S_factor_keV_barn=3.20, Z1=1, Z2=7, reduced_mass_amu=0.93333)`**
Engine: `σ(E₀) = (S/E₀)·exp(−2πη(E₀))`, with `η(E₀)` recomputed at `E₀ = 41.21 keV` (larger than `η(120)` because `η ∝ 1/√E`), returned in barn.
→ **σ(E₀) ≈ 3.75 × 10⁻¹⁶ barn**. Depends on: **Step 4** (S) + **Step 3a** (E₀) + **Step 2** (μ) + figure identity.
*(Comment leaf: σ(E₀) is smaller than the measured calibration point by **more than five orders of magnitude — a factor ≈ 3 × 10⁶** — which is why the cross section at stellar energies is unmeasurable directly and must be reconstructed from S(E); this is the whole motivation for the S-factor machinery and for underground accelerators.)*

**Step 6 — thermally averaged reactivity (HARD CALCULUS): `astrophysical_s_factor(S_E_callable=lambda E: 3.20, Z1=1, Z2=7, mu_amu=0.93333, T_keV=2.5, E_max_keV=10·E₀ ≈ 412)`**
Despite its name, this corpus function returns the **reactivity** ⟨σv⟩, not the S-factor. It evaluates `⟨σv⟩ = √(8/(πμ))·(kT)^{−3/2}·∫₀^{Emax} S(E)·exp(−E/kT − 2πη(E)) dE` by `scipy.integrate.quad`, feeding the Gamow-peak saddle `E₀` (and `0.5E₀`, `2E₀`) as integration breakpoints so the sharply peaked integrand is resolved, then converting keV·barn·keV → SI.
→ **⟨σv⟩ ≈ 2.92 × 10⁻⁴³ m³ s⁻¹**. Depends on: **Step 4** (S) + **Step 2** (μ) + data (`kT`). *(Verified stable to the choice of `E_max`: identical to 3 sig figs from `E_max = 6·E₀` up to `40·E₀`, so `E_max ≈ 10·E₀` is a safe cutoff.)*
*(Closed-form check, author only — the discriminating "hard calculus" step: the saddle-point/Gaussian approximation gives ⟨σv⟩ ∝ exp(−3E₀/kT) with `3E₀/kT ≈ 49.4`; a tool-less model reproduces the integral only approximately via this estimate, a strong model evaluates the quadrature. Method leaf graded: model states the thermal average is a Maxwell–Boltzmann fold dominated by the **Gamow window** about E₀, not the whole distribution.)*

**Step 7 — volumetric reaction rate: `thermonuclear_reaction_rate(n1=5.0e31, n2=3.0e27, sigma_v_avg=2.92e-43)`**
`R = n_p·n_N·⟨σv⟩` (distinct species: ¹H ≠ ¹⁴N, so **no** identical-particle ½ factor — graded boolean), returned in reactions m⁻³ s⁻¹.
→ **R ≈ 4.37 × 10¹⁶ reactions m⁻³ s⁻¹**. Depends on: **Step 6** + data (`n_p`, `n_N`).
*Temperature-sensitivity leaf (graded as a never-stated method item, not a number):* because the rate ∝ exp(−3E₀/kT) and `E₀ ∝ T^{2/3}`, the local power-law exponent is `ν = (3E₀/kT − 2)/3 ≈ 15.8`, i.e. **rate ∝ T¹⁶** near this temperature — the extreme temperature sensitivity that makes the CNO cycle dominate in hot, massive-star cores and switch on sharply with core temperature.

**Dependency graph (proves compound-sequential solvability):**
```
figure(Z,A) ─► Step1 (Coulomb barrier V_C)
figure(Z,A) ─► Step2 (reduced mass μ) ─┬─► Step3a (Gamow peak E0) ─► Step3b (window Δ)
                                       │            │
data(kT) ──────────────────────────────┤            └─────────────┐
figure(E_meas,σ_meas) ─► Step4 (S-factor) ◄── μ (Step2)            │
                              │                                    ▼
                              ├──────────────► Step5 (σ at E0) ◄── E0 (Step3a), μ (Step2)
                              │
                              └──────────────► Step6 (⟨σv⟩, quad) ◄── μ (Step2), kT
                                                     │
data(n_p,n_N) ───────────────────────────────────────► Step7 (volumetric rate R)
```
Every FEEDS_INTO hop above is one graded sub-question. Step 3's barrier-vs-peak-vs-kT comparison is the regime/reconciliation node; Step 5 and Step 6 both consume the same S-factor (a SHARED_INPUT fan-out); Step 6 is the hard-calculus discriminator (numerical Gamow-window integral vs the exp(−3E₀/kT) saddle estimate). The true roots are the figure identity (Z, A), the figure-extracted calibration point (E_meas, σ_meas), and the Appendix-B givens (kT, n_p, n_N). Nothing downstream of the S-factor is computable without first reading the figure and forming the reduced mass — exactly as the prompt's "use your earlier results" wording requires.

**Atomic rubric preview (one row per scalar leaf + the method/boolean leaves; mirrors `case1/rubric.json`):**

| item_id | step / source | check_type | description | expected | tol_rel | visibility |
|---|---|---|---|---|---|---|
| gt_001 | Step 1 | formula | Coulomb barrier V_C, MeV | 2.3647 | 0.03 | stated |
| gt_002 | Step 2 | formula | Reduced mass μ, amu | 0.93333 | 0.03 | stated |
| gt_003 | Step 3a | formula | Gamow-peak energy E₀, keV | 41.21 | 0.03 | stated |
| gt_004 | Step 3b | formula | Gamow-window width Δ, keV | 23.44 | 0.03 | stated |
| gt_005 | Step 4 | formula | Astrophysical S-factor S, keV·barn | 3.20 | 0.03 | stated |
| gt_006 | Step 5 | formula | Predicted σ at E₀, barn | 3.75 × 10⁻¹⁶ | 0.03 | stated |
| gt_007 | Step 6 | formula | Reactivity ⟨σv⟩, m³ s⁻¹ | 2.92 × 10⁻⁴³ | 0.05 | stated |
| gt_008 | Step 7 | formula | Volumetric rate R, m⁻³ s⁻¹ | 4.37 × 10¹⁶ | 0.05 | stated |
| fx_009 | Figure (Q4) | figure_extraction | Read E_meas off the highlighted marker, keV | 120 | 0.03 | stated (on figure) |
| fx_010 | Figure (Q4) | figure_extraction | Read σ_meas off the highlighted marker, barn | 1.09 × 10⁻¹⁰ | read-tol | stated (on figure) |
| ic_011 | Declaration | llm_judge | Declared the **center-of-mass** energy (not lab) as the kinematic variable for σ and the rate | true | — | never_stated |
| ic_012 | Declaration / Step 3 | llm_judge | Identified the mechanism as **sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail** (non-resonant, bare-nucleus, non-degenerate), and that E₀ lies far below V_C and far above kT | true | — | never_stated |
| ic_013 | Step 4 | llm_judge | Explained S(E) is extrapolated rather than σ(E) because the steep Gamow penetrability and 1/E factor are divided out, leaving a slowly varying nuclear quantity | true | — | never_stated |
| ic_014 | Step 6 | llm_judge | Stated the thermal average is a Maxwell–Boltzmann fold dominated by the **Gamow window** about E₀ (not the whole distribution); evaluated/approximated the integral accordingly | true | — | never_stated |
| ic_015 | Step 7 | llm_judge | Correctly judged **no identical-particle ½ factor** (¹H ≠ ¹⁴N are distinct species) | true | — | never_stated |
| ic_016 | Step 7 | llm_judge | Noted the **extreme temperature sensitivity** (rate ∝ Tᵛ with large E₀-set ν) and why CNO dominates in hot, massive-star cores | true | — | never_stated |

8 formula leaves + 2 figure-extraction leaves + 6 never-stated method/boolean leaves = 16 atomic items, matching case1's count and split philosophy (≈85 % formula-verified, ≈15 % explicit-binary judge). None of the `expected` values appears anywhere in the model-facing prompt or figure.

**Stressors:** none in this exemplar (kept clean like case1, to isolate the figure-as-data + Gamow-window + hard-integral mechanics for the few-shot reader). A production case would layer **S6** (a unit trap: quote the temperature in MK or in 10⁹ K so the model must convert to kT in keV, or give the calibration point's energy as a **lab** energy so the model must convert to the center-of-mass frame before using it — the frame discipline this case already demands), **S2** (a distractor: a second, **resonant** cross-section bump from a different reaction plotted on the same axes, or a measured point from a neighbouring isotope), **S11** (a colleague's note asserting "just read the cross section at the burning energy straight off the curve" — wrong, because the burning energy lies orders of magnitude below the measured band and σ there must be reconstructed from S(E)), and **S4** (a formula trap stating the Gamow peak is "where the cross section is largest," conflating the bare tunnelling probability with the rate integrand that also carries the Boltzmann factor) on top of this skeleton. None of those change the GT numbers — only how hard the rubric is to satisfy in natural language (CLAUDE.md: stressors are applied at operational step 5, after the GT+rubric are frozen).

---

## R1–R10 / §9.5 compliance map (author checklist)

| Rule | Where satisfied |
|---|---|
| **R1** (one self-contained case) | Single qualifier item; all inputs in figure + Appendix A/B; no outside dependency. |
| **R2 / C1** (declare each GT output's TYPE; state no component/magnitude of any output) | All eight outputs are scalars; none — nor any order-of-magnitude or unit-equivalent — appears in the prompt or figure. Leakage audit run over all numeric leaves. |
| **R3** (compound-sequential, each answer consumed downstream) | Q1→…→Q7 with the dependency graph above; "answer in order; each part uses your earlier results." |
| **R4** (figure_extraction present) | Q4 reads both E_meas and σ_meas off the highlighted marker (two `figure_extraction` leaves). |
| **R5 / R6** (regime/frame/coordinate declaration up front) | Explicit "Declaration step": center-of-mass energy variable + sub-barrier-tunnelling regime, each mapped to a method rubric row. Coordinates: N/A — all outputs are frame-independent scalars in the c.m. energy variable, so no coordinate-transform leaf is forced (per plan2 §8, the coordinate flag is a no-op for scalar/invariant outputs). |
| **R7** (state WHAT to compute, never name a source as the answer key) | Questions name the quantity and unit only; the calibration point is read from the figure, not quoted in prose. |
| **R8** (per-step tolerances; binary/value rubric) | 3 % on closed-form leaves, 5 % on the integrated reactivity/rate; method leaves graded exact yes/no. |
| **R9** (DATA ONLY — no formulas, constant tables, derivations, or GT-output value in any unit) | Prompt carries only inputs + units-to-report; no Gamow/Sommerfeld/Maxwell–Boltzmann worksheet, no CODATA/PDG sheet, no `1 amu = … keV` line; the model supplies all physics from training. |
| **R10** (numeric FORMAT: scientific notation for very small/large magnitudes, sig-figs tied to tolerance, SI/stated units appended) | Demanded in the Restrictions block; the ≈10⁻¹⁶ barn, ≈10⁻⁴³ m³ s⁻¹, ≈10¹⁶ m⁻³ s⁻¹ answers require scientific notation, the order-tens-of-keV peak/width and few-MeV barrier are plain decimals. |
| **§9.5** (figure shows INPUTS only; figure_kind fits domain; renderable by stated renderer) | `DATA_PLOT` spectrum (canonical for nuclear-astrophysics cross sections) in matplotlib; y-tick labels stripped; Gamow window not drawn; only the one calibration point annotated; recursive leakage gate extended to figure labels. |

---

## Why this is a good example

This exemplar drills every discipline the physics factory must enforce at once, on a scenario any nuclear-astrophysicist would recognize as the canonical "from the cross section to the stellar rate" calculation, and it is **fully grounded in the corpus**: all eight named functions were confirmed to exist with the stated signatures and return units, and the entire GT chain was executed and re-verified numerically before this prose was written (V_C ≈ 2.3647 MeV, μ ≈ 0.93333 amu, E₀ ≈ 41.21 keV, Δ ≈ 23.44 keV, S ≈ 3.20 keV·barn, σ(E₀) ≈ 3.75 × 10⁻¹⁶ barn, ⟨σv⟩ ≈ 2.92 × 10⁻⁴³ m³ s⁻¹, R ≈ 4.37 × 10¹⁶ m⁻³ s⁻¹). One name-trap is handled explicitly so the engine is not misled: the corpus function `astrophysical_s_factor` **returns the Maxwellian reactivity ⟨σv⟩**, not the S-factor; the S-factor itself comes from `s_factor_parameterization`.

**Units discipline is unavoidable and graded:** the chain crosses keV (center-of-mass energies, the Gamow peak and width), MeV (the Coulomb barrier), amu (the reduced mass, which the model must form and feed in the corpus's atomic-mass-unit convention — and which the corpus `reduced_mass` confirms when worked in SI), barn (the measured and the extrapolated cross sections), keV·barn (the S-factor), m³ s⁻¹ (the reactivity), and m⁻³ s⁻¹ (the volumetric rate) — and it forces the center-of-mass-vs-lab frame distinction explicitly, none of it hinted. **Figure-as-data is enforced, not decorative:** the one calibration cross-section point exists only on the spectrum's annotated marker (figure_extraction for both its energy and its value), the y-axis tick labels are stripped so no other cross section — and in particular σ at the Gamow peak, a graded output — can be read off, and the Gamow window is deliberately left undrawn so the model must compute E₀ and discover that stellar burning happens off the left edge of the measured data; the figure shows strictly inputs, satisfying the recursive leakage gate down to barn- and order-of-magnitude-equivalents. **Regime and frame declaration is demanded up front** (center-of-mass energy is the physical variable; sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail is the mechanism; non-resonant, non-degenerate, bare-nucleus regime), each mapping one-to-one to a method rubric row, mirroring case1's never-stated physics items. **Compound dependency is real and the hard-calculus step is genuine:** the reduced mass fans out to the Gamow peak, the predicted cross section, and the reactivity; the S-factor feeds both the extrapolated σ(E₀) and the thermal fold; and the reactivity feeds the rate — "each answer unlocks the next," graded step by step. Crucially the reactivity is obtained by **numerically integrating the sharply peaked Gamow-window integrand** (`scipy.integrate.quad`, exactly as the corpus does), with the elementary exp(−3E₀/kT) saddle-point form kept only as an author cross-check — the physics analogue of case1's TOV integration, so a tool-less model is expected to approximate while a strong model reproduces. Finally it models **numeric-answer format**: scientific notation for the ~10⁻¹⁶ barn extrapolated cross section, the ~10⁻⁴³ m³ s⁻¹ reactivity and the ~10¹⁶ m⁻³ s⁻¹ rate, plain decimals for the order-tens-of-keV Gamow peak and width and the few-MeV barrier, an explicit frame/mechanism declaration, and a never-stated T¹⁶ sensitivity insight — each answer locked to a per-step tolerance, with the GT frozen from the exact corpus functions **before** any scenario prose: the integrity chain the whole system depends on.
