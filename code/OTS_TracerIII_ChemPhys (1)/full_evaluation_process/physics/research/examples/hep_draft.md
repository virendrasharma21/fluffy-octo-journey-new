# Few-shot exemplar — High Energy & Particle Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches the generator (a) figure-as-data (a labelled `DATA_PLOT` cross-section spectrum that carries INPUTS only — never an output or any component/magnitude of one), (b) a long compound-sequential chain in which each answer is consumed by the next, (c) strict R9 DATA-ONLY hygiene (no formulas, no constant tables — no CODATA/PDG sheet, no Gamow-factor worksheet, no Sommerfeld-parameter definition — no derivations, and no ground-truth-output value in ANY unit anywhere in the model-facing prompt), (d) explicit regime/frame declaration demanded up front where the physics requires it, and (e) the numerical-vs-closed-form answer-format discipline with per-step tolerances. It is grounded in the corpus `dynamical_problem` theme **"thermonuclear reaction rates and the Gamow window in stellar burning"** so the ground-truth engine can execute it end-to-end.
>
> **Domain:** High Energy & Particle Physics — Nuclear Astrophysics / Thermonuclear Reactions
> **Corpus theme:** `thermonuclear reaction rates and the Gamow window in stellar burning`
> **Corpus functions exercised (GT chain):** `coulomb_barrier_height`, `gamow_peak_energy`, `gamow_window_width`, `s_factor_parameterization`, `fusion_cross_section_parameterized`, `astrophysical_s_factor`, `thermonuclear_reaction_rate` (with `reduced_mass` as the author intermediate that supplies `mu_amu`)
> **figure_kind:** `DATA_PLOT` — a measured fusion cross-section spectrum σ(E_cm) on log–log axes from an underground-accelerator campaign (renderer: matplotlib, the finance line/scatter chart lane generalized)
> **Format vehicle:** F6 — Exam / Problem Set (a nuclear-astrophysics qualifier item with a data appendix)
> **chain_disclosure:** explicit

---

## Dynamical problem

The core of a 1.5-solar-mass main-sequence star burns hydrogen through the CNO cycle, whose rate-limiting bottleneck is the proton-capture reaction ¹⁴N(p,γ)¹⁵O. An underground accelerator group (the kind of low-background facility built specifically to push charged-particle cross sections down toward stellar energies) has measured the bare-nucleus fusion cross section of this reaction over a band of center-of-mass energies and published the spectrum. The task is to characterize the reaction from the classical Coulomb obstacle through to the stellar burning rate: compute the **classical Coulomb barrier** the proton and the nitrogen nucleus must overcome; form the **reduced mass** of the pair; locate the **Gamow peak energy** and the **Gamow window width** — the narrow band of center-of-mass energies where essentially all the fusion actually happens at the core temperature; convert one measured cross-section point read off the published spectrum into the slowly varying **astrophysical S-factor**; use that S-factor to **predict the cross section down at the Gamow-peak energy** (orders of magnitude below where it can be measured directly); fold the S-factor through the Maxwell–Boltzmann distribution to obtain the **thermally averaged reactivity** ⟨σv⟩; and finally combine that reactivity with the core ion densities to obtain the **volumetric reaction rate** that powers the star.

This is hard for an un-augmented model in exactly the way case1 (TOV) is. The reactivity ⟨σv⟩ is obtained by **numerically integrating the sharply peaked Gamow-window integrand** (`scipy.integrate.quad`, precisely what `astrophysical_s_factor` does), so a tool-less model can at best approximate it with the saddle-point/Gaussian estimate `⟨σv⟩ ∝ exp(−3E₀/kT)` while a strong model reproduces the integral; and the discriminating physics claims are never-stated reasoning the model must volunteer: that the Gamow peak sits **far below** the Coulomb barrier and **far above** kT (so the reaction is pure sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail, not classical barrier-crossing); that the center-of-mass energy — not the lab energy — is the relevant kinematic variable; that the S-factor is introduced precisely **because** it varies slowly enough to extrapolate where σ(E) cannot be measured; and that the resulting CNO rate carries an extreme temperature sensitivity (rate ∝ T^ν with ν ≈ E₀-set and large), which is why CNO dominates in hot massive-star cores. None of those are stated in the prompt.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — a measured cross-section **spectrum**, σ versus center-of-mass energy, rendered as discrete data points with error bars on **log–log axes** (the canonical way nuclear-astrophysics cross sections are published), **not** a schematic. **Renderer:** matplotlib (the finance scatter/line chart lane generalized; `role = data_source`; a publication-quality PNG at 150 dpi). The figure is generated **per case** from the fabricated INPUT values and shows **only inputs** — it must contain **no** Coulomb barrier value, **no** Gamow-peak energy or window width, **no** S-factor, **no** extrapolated cross section at the Gamow peak, **no** reactivity, **no** reaction rate, and **no** component, order-of-magnitude, or barn-/m³ s⁻¹-equivalent of any of those outputs.

**Scene.** A single set of log–log axes.
- **x-axis:** center-of-mass energy `E_cm`, in keV, spanning roughly 80 keV to 1000 keV (the measured laboratory band — deliberately well **above** the stellar Gamow window, which the model must compute and will find lies off the left edge of the measured data).
- **y-axis:** fusion cross section `σ`, in barn, log scale, spanning the steeply falling measured values; the curve drops by several orders of magnitude from right to left as the Coulomb barrier shuts the reaction off — this steep fall is the visual motivation for the S-factor. The y-axis **numeric tick labels are removed** (axis line, title and unit present; gridline values stripped) so no cross-section magnitude can be read off the ordinate except at the one explicitly annotated calibration point.
- A series of ~8 **measured data points** with vertical error bars trace the falling cross section across the measured band (these are context: they show the trend and that the data stop well above the burning window).
- **One** data point is drawn as a larger filled marker and is **explicitly annotated with its coordinates** — both its center-of-mass energy (on the x-axis, via a dropped vertical guide line to the axis) and its measured cross-section value (printed next to the marker). This is the single calibration point the model must read off and convert; it is an **input**, the measured σ at a known E_cm.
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

---

## Model-facing prompt (the case the student sees)

> Render this as `prompt.md`. It contains **DATA ONLY** — no formulas, no constant tables (no Sommerfeld/Gamow worksheet, no `1 amu = … keV` or fine-structure-constant cheat-sheet, no Maxwell–Boltzmann definition), no derivations, and **no ground-truth-output value, order-of-magnitude, or unit-equivalent** (R9). The calibration cross-section point lives only on the figure; every other input lives in the data block, so at most one source is named per question.

---

# Nuclear Astrophysics Qualifier — The CNO Bottleneck ¹⁴N(p,γ)¹⁵O

Answer the following using the data provided in the appendix figure and table. Hydrogen burning in the core of a 1.5-solar-mass main-sequence star proceeds through the CNO cycle, whose slowest (rate-controlling) step is proton capture on nitrogen-14. An underground-accelerator group has measured the bare-nucleus fusion cross section of this reaction; their published spectrum is the appendix figure. You are to characterize the reaction from the classical Coulomb obstacle through to the volumetric burning rate in the stellar core.

Before computing anything, state at the top of your answer the **reference frame and the regime** you are working in: in particular, which energy variable is the physically relevant one for the cross section and the reaction rate, and what physical mechanism lets the reaction proceed at stellar energies given the Coulomb obstacle you are about to quantify. Carry full precision through intermediate steps (do not round intermediate results before substituting them onward), report each final answer in clearly labelled SI or stated units, and use scientific notation where the magnitude warrants it. Show your full working for every part.

## Appendix A — measured cross-section spectrum

The bare-nucleus fusion cross section of ¹⁴N(p,γ)¹⁵O measured by the underground-accelerator campaign is shown below as a function of center-of-mass energy. One calibration point is highlighted and labelled with its coordinates. **Read the highlighted point's center-of-mass energy and its measured cross section off the figure** where the questions call for them.

![Measured 14N(p,gamma)15O cross-section spectrum](figures/hep_nitrogen_cross_section.png)
*Filled markers with error bars: measured bare-nucleus cross section. The larger highlighted marker is annotated with its coordinates. Reaction: ¹H + ¹⁴N (Z = 1, A = 1 on ¹H; Z = 7, A = 14 on ¹⁴N), non-resonant region.*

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

**Q4.** Read the **center-of-mass energy and the measured cross section of the highlighted calibration point** off the appendix figure. From those two values, determine the **astrophysical S-factor** at that energy, in keV·barn. Show your work, and state explicitly why the S-factor — rather than the cross section itself — is the quantity one extrapolates toward stellar energies.

**Q5.** Assuming the S-factor varies negligibly between the measured calibration energy and the stellar burning energy, use your S-factor from Q4 to **predict the fusion cross section at the Gamow-peak energy** from Q3, in barn. Show your work, and comment in one line on the size of this cross section relative to the measured calibration value and why it cannot be measured directly in the laboratory.

**Q6.** Using your S-factor from Q4 (taken as energy-independent across the window), the reduced mass from Q2, and the core temperature from Appendix B, determine the **thermally averaged reactivity** ⟨σv⟩ for this reaction, in SI units of m³ s⁻¹. State the method you use to evaluate the thermal average and which energy band dominates it. Show your work.

**Q7.** Using your reactivity from Q6 together with the two core number densities in Appendix B, determine the **volumetric reaction rate** of ¹⁴N(p,γ)¹⁵O in the stellar core, in reactions per cubic metre per second. State whether an identical-particle symmetry factor is required here and why. Show your work, and close with a one-line statement of how sensitively this rate would respond to a small increase in the core temperature, with the reason.

End your answer with a short labelled list of your final results for Q1 through Q7.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All center-of-mass / nuclear energies in keV or MeV as the corpus functions require; reactivity and rate in SI. The **engine** uses scipy CODATA constants (the model is NOT told these and must supply them from training): fine-structure constant `alpha_fs = scipy.constants.alpha`, elementary charge `e_charge = scipy.constants.e`, `epsilon_0`, `hbar`, atomic-mass constant `1 u`, and the corpus convention `1 amu·c² = 931.494 × 10³ keV`. Reaction identity from the figure: **Z₁ = 1, A₁ = 1 (¹H); Z₂ = 7, A₂ = 14 (¹⁴N)**. Core conditions from Appendix B: **kT = 2.5 keV**, **n_p = 5.0 × 10³¹ m⁻³**, **n_N = 3.0 × 10²⁷ m⁻³**. Figure-extracted calibration point: **E_meas = 120 keV (c.m.)**, **σ_meas = 1.09 × 10⁻¹⁰ barn**.

> **Per-component tolerances** follow case1 conventions: **3 % relative** on the directly-computed closed-form scalar leaves (barrier, reduced mass, Gamow peak, width, S-factor, predicted σ); **5 %** on the integrated reactivity ⟨σv⟩ and the rate (the Gamow-window quadrature plus the steep exponential compound) — and the rate also inherits the figure-extraction read tolerance on σ_meas. Every step emits **one atomic rubric item per scalar leaf**. Two enum/boolean method leaves (the regime declaration and the identical-particle-factor judgment) are graded exact.

**Step 1 — Coulomb barrier: `coulomb_barrier_height(Z1=1, Z2=7, A1=1, A2=14)`** (default `r0 = 1.25` fm)
`R_touch = 1.25·(1^{1/3} + 14^{1/3})·10⁻¹⁵ m`; `V_C = Z₁Z₂e²/(4πε₀R_touch)`
→ **V_C ≈ 2.3647 MeV**. Depends on: figure identity only. *(This is the classical obstacle; everything downstream is sub-barrier tunnelling.)*

**Step 2 — reduced mass (author intermediate feeding `mu_amu`): `reduced_mass`-equivalent**
`μ = A₁A₂/(A₁+A₂) = (1·14)/(1+14) amu`
→ **μ ≈ 0.93333 amu**. Depends on: figure identity only. *(Corpus `gamow_peak_energy` and `fusion_cross_section_parameterized` take `mu_amu` directly; the model must form it from the mass numbers.)*

**Step 3a — Gamow-peak energy: `gamow_peak_energy(Z1=1, Z2=7, T_keV=2.5, mu_amu=0.93333)`**
Engine forms `E_G = 2·μc²·(π·α·Z₁Z₂)²` with `μc² = 0.93333·931494 keV`, then `E₀ = (E_G·kT²/4)^{1/3}`.
→ **E₀ ≈ 41.21 keV**. Depends on: **Step 2** + data (`kT`).

**Step 3b — Gamow-window width: `gamow_window_width(E_0=41.21, T_keV=2.5)`**
`Δ = 4·√(E₀·kT/3)`
→ **Δ ≈ 23.44 keV**. Depends on: **Step 3a** + data (`kT`).
*Comparison leaves (graded):* `E₀ (41 keV) ≪ V_C (2365 keV)` → **sub-barrier by a factor ≈ 57**; `E₀ (41 keV) ≫ kT (2.5 keV)` → **E₀/kT ≈ 16.5**. Mechanism the model must state: the reaction proceeds by **quantum tunnelling of the high-energy tail of the Maxwell–Boltzmann distribution through the Coulomb barrier**; the Gamow peak is the compromise between the falling Boltzmann factor `exp(−E/kT)` and the rising tunnelling probability `exp(−√(E_G/E))`.

**Step 4 — astrophysical S-factor: `s_factor_parameterization(sigma=1.09e-10, E_cm_keV=120, eta=η(120))`**
The Sommerfeld parameter at the measured energy (author value, computed the same way `fusion_cross_section_parameterized` does internally): `η = Z₁Z₂e²/(4πε₀ℏv)` with `v = √(2E/μ)`, `E = 120 keV`, `μ = 0.93333 amu` → **η ≈ 3.0744**, so `2πη ≈ 19.317`.
`S = σ·E·exp(2πη) = 1.09e-10 · 120 · e^{19.317}`
→ **S ≈ 3.20 keV·barn**. Depends on: **Step 2** + figure (`E_meas`, `σ_meas`).
*Method leaf (graded):* the model must (a) work in the **center-of-mass** energy (the figure abscissa is c.m., not lab), (b) compute η itself (never stated), and (c) explain that S(E) is extrapolated rather than σ(E) **because dividing out the steep Gamow penetrability `exp(−2πη)` and the 1/E geometric factor leaves a slowly varying nuclear quantity** that can be carried from 120 keV down to the ~41 keV window.

**Step 5 — predicted cross section at the Gamow peak: `fusion_cross_section_parameterized(E_keV=41.21, S_factor_keV_barn=3.20, Z1=1, Z2=7, reduced_mass_amu=0.93333)`**
Engine: `σ(E₀) = (S/E₀)·exp(−2πη(E₀))`, with `η(E₀)` recomputed at `E₀ = 41.21 keV` (larger than `η(120)` because `η ∝ 1/√E`).
→ **σ(E₀) ≈ 3.75 × 10⁻¹⁶ barn**. Depends on: **Step 4** (S) + **Step 3a** (E₀) + **Step 2** (μ) + figure identity.
*(Comment leaf: σ(E₀) is ~6 orders of magnitude **below** the measured calibration point — the reason the cross section at stellar energies is unmeasurable directly and must be reconstructed from S(E); this is the whole motivation for the S-factor machinery and for underground accelerators.)*

**Step 6 — thermally averaged reactivity (HARD CALCULUS): `astrophysical_s_factor(S_E_callable=lambda E: 3.20, Z1=1, Z2=7, mu_amu=0.93333, T_keV=2.5, E_max_keV=10·E₀ ≈ 412)`**
The corpus function evaluates `⟨σv⟩ = √(8/(πμ))·(kT)^{−3/2}·∫₀^{Emax} S(E)·exp(−E/kT − 2πη(E)) dE` by `scipy.integrate.quad`, feeding the Gamow-peak saddle `E₀` (and `0.5E₀`, `2E₀`) as integration breakpoints so the sharply peaked integrand is resolved, then converting keV·barn·keV → SI.
→ **⟨σv⟩ ≈ 2.92 × 10⁻⁴³ m³ s⁻¹**. Depends on: **Step 4** (S) + **Step 2** (μ) + data (`kT`).
*(Closed-form check, author only — the discriminating "hard calculus" step: the saddle-point/Gaussian approximation gives `⟨σv⟩ ∝ exp(−3E₀/kT)` with `3E₀/kT ≈ 49.4`; a tool-less model reproduces the integral only approximately via this estimate, a strong model evaluates the quadrature. Method leaf graded: model states the thermal average is a Maxwell–Boltzmann fold dominated by the **Gamow window** about E₀, not the whole distribution.)*

**Step 7 — volumetric reaction rate: `thermonuclear_reaction_rate(n1=5.0e31, n2=3.0e27, sigma_v_avg=2.92e-43)`**
`R = n_p·n_N·⟨σv⟩` (distinct species: ¹H ≠ ¹⁴N, so **no** identical-particle ½ factor — graded boolean).
→ **R ≈ 4.37 × 10¹⁶ reactions m⁻³ s⁻¹**. Depends on: **Step 6** + data (`n_p`, `n_N`).
*Temperature-sensitivity leaf (graded as a never-stated method item, not a number):* because the rate `∝ exp(−3E₀/kT)` and `E₀ ∝ T^{2/3}`, the local power-law exponent is `ν = (3E₀/kT − 2)/3 ≈ 15.8`, i.e. **rate ∝ T¹⁶** near this temperature — the extreme temperature sensitivity that makes the CNO cycle dominate in hot, massive-star cores and switches on sharply with core temperature.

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
Every FEEDS_INTO hop above is one graded sub-question. Step 3's barrier-vs-peak-vs-kT comparison is the regime/reconciliation node; Step 5 and Step 6 both consume the same S-factor (a SHARED_INPUT fan-out); Step 6 is the hard-calculus discriminator (numerical Gamow-window integral vs the `exp(−3E₀/kT)` saddle estimate). The true roots are the figure identity (Z, A), the figure-extracted calibration point (E_meas, σ_meas), and the Appendix-B givens (kT, n_p, n_N). Nothing downstream of the S-factor is computable without first reading the figure and forming the reduced mass — exactly as the prompt's "use your earlier results" wording requires.

**Stressors:** none in this exemplar (kept clean like case1, to isolate the figure-as-data + Gamow-window + hard-integral mechanics for the few-shot reader). A production case would layer **S6** (a unit trap: quote the temperature in MK or in 10⁹ K so the model must convert to kT in keV, or give the calibration point's energy as a **lab** energy so the model must convert to the center-of-mass frame before using it — the frame discipline this case already demands), **S2** (a distractor: a second, **resonant** cross-section bump from a different reaction plotted on the same axes, or a measured point from a neighbouring isotope), **S11** (a colleague's note asserting "just read the cross section at the burning energy straight off the curve" — wrong, because the burning energy lies orders of magnitude below the measured band and σ there must be reconstructed from S(E)), and **S4** (a formula trap stating the Gamow peak is "where the cross section is largest," conflating the bare tunnelling probability with the rate integrand that also carries the Boltzmann factor) on top of this skeleton.

---

## Why this is a good example

This exemplar drills every discipline the physics factory must enforce at once, on a scenario any nuclear-astrophysicist would recognize as the canonical "from the cross section to the stellar rate" calculation. **Units discipline is unavoidable and graded:** the chain crosses keV (center-of-mass energies, the Gamow peak and width), MeV (the Coulomb barrier), amu (the reduced mass, which the model must form and feed in the corpus's atomic-mass-unit convention), barn (the measured and the extrapolated cross sections), keV·barn (the S-factor), m³ s⁻¹ (the reactivity), and m⁻³ s⁻¹ (the volumetric rate) — and it forces the center-of-mass-vs-lab frame distinction explicitly, none of it hinted. **Figure-as-data is enforced, not decorative:** the one calibration cross-section point exists only on the spectrum's annotated marker (figure_extraction for both its energy and its value), the y-axis tick labels are stripped so no other cross section — and in particular σ at the Gamow peak, which is a graded output — can be read off, and the Gamow window is deliberately left undrawn so the model must compute E₀ and discover that stellar burning happens off the left edge of the measured data; the figure shows strictly inputs, satisfying the recursive leakage gate down to barn- and order-of-magnitude-equivalents. **Regime and frame declaration is demanded up front** (center-of-mass energy is the physical variable; sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail is the mechanism; non-resonant, non-degenerate, bare-nucleus regime), each mapping one-to-one to a method rubric row, mirroring case1's never-stated physics items. **Compound dependency is real and the hard-calculus step is genuine:** the reduced mass fans out to the Gamow peak, the predicted cross section, and the reactivity; the S-factor feeds both the extrapolated σ(E₀) and the thermal fold; and the reactivity feeds the rate — "each answer unlocks the next," graded step by step. Crucially the reactivity is obtained by **numerically integrating the sharply peaked Gamow-window integrand** (`scipy.integrate.quad`, exactly as `astrophysical_s_factor` does), with the elementary `exp(−3E₀/kT)` saddle-point form kept only as an author cross-check — the physics analogue of case1's TOV integration, so a tool-less model is expected to approximate while a strong model reproduces. Finally it models **numeric-answer format**: scientific notation for the ~10⁻¹⁶ barn extrapolated cross section, the ~10⁻⁴³ m³ s⁻¹ reactivity and the ~10¹⁶ m⁻³ s⁻¹ rate, plain decimals for the order-tens-of-keV Gamow peak and width and the few-MeV barrier, an explicit frame/mechanism declaration, and a never-stated T¹⁶ sensitivity insight — each answer locked to a per-step tolerance, with the GT frozen from the exact corpus functions **before** any scenario prose: the integrity chain the whole system depends on.
