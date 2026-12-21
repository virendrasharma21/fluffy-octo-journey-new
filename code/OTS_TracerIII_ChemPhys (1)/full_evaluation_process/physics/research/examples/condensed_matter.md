# Few-shot exemplar — Condensed Matter Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** — a labeled `DATA_PLOT` of measured calorimetry that carries INPUTS only, with every ground-truth *output* (and every component, magnitude, ratio, or unit-equivalent of one) withheld from both prose and figure; (b) a long **compound-sequential chain** of seven questions where each answer feeds the next; (c) strict **R9 DATA-ONLY** hygiene (no equations, constant tables, closure relations, dimensional worksheets, or regime sheets in the model-facing prompt); (d) an explicit **regime declaration** step where the physics actually demands it (which limit of the phonon spectrum applies at each temperature, argued quantitatively from `T/Θ_D`); and (e) the **numerical-vs-closed-form** answer-format discipline (the Debye integral is evaluated numerically in the crossover, while the asymptotic `T³` and Dulong–Petit forms are closed forms whose licensure must be argued, never assumed). It is grounded in the corpus `dynamical_problem` theme **"Debye/Einstein lattice heat capacity and phonon density of states"** so the ground-truth engine can execute every leaf by live calls to named corpus functions.
>
> **Distinctive pedagogy (vs the forward `v_s,n → Θ_D` exemplar).** This case runs the chain **backward from the data**: the student *reads two points off the measured `C(T)` curve* and must **invert** them to recover the atomic number density and the Debye temperature, then **back-solve** the effective sound velocity (which is here a derived *output*, not a given), then push *forward* into the crossover, the phonon density of states, and Bose statistics. It exercises **seven of the eight** corpus functions in the theme — including `phonon_density_of_states_debye` and `bose_einstein_phonon_occupation`, which a forward-only chain skips (only the `debye_temp_common` table lookup is unused, deliberately, so the model cannot shortcut `Θ_D` from a tabulated value).
>
> **Domain:** Condensed Matter Physics — Phonons / Lattice Thermodynamics
> **Corpus theme:** `Debye/Einstein lattice heat capacity and phonon density of states` (single theme; the members used form a fully connected `FEEDS_INTO`/`y_as_x` DAG: `n → {Θ_D, ω_D}`, `Θ_D → ω_D`, `Θ_D → C_V(T)`, `ω_D → g(ω)`, `ω_D → n_BE`).
> **figure_kind:** `DATA_PLOT` (measured molar heat-capacity curve `C` vs `T` across the full quantum→classical range, log–log; renderer = matplotlib).
> **Format vehicle:** F1 — Worked technical problem (cryogenic-calorimetry characterization report).
> **chain_disclosure:** explicit (seven numbered questions, each consuming the prior result).
>
> **Corpus functions exercised (all verified to exist in `data/File/physics_functions_01-06-2026.py` with the stated signatures, inputs, and SI return quantities):**
> `dulong_petit_heat_capacity(n_atoms) -> 3·n·k_B` **[J·m⁻³·K⁻¹, volumetric]**;
> `debye_model_heat_capacity(T, theta_D, n_atoms, num_points=200) -> C_V` **[J·m⁻³·K⁻¹, volumetric]** (trapezoid quadrature of the Debye integral; `@enforce_units(_return='J/(m^3*K)')`);
> `debye_temperature_from_velocity(v_sound, n_density) -> (ℏ/k_B)·v_s·(6π²n)^{1/3}` **[K]** (no decorator);
> `debye_cutoff_frequency(theta_D) -> k_B·θ_D/ℏ` **[rad/s]** (no decorator);
> `phonon_density_of_states_debye(omega, omega_D, n_atoms) -> 9·n·ω²/ω_D³` (for `ω ≤ ω_D`, else 0) **[s·m⁻³]**;
> `einstein_model_heat_capacity(T, theta_E, n_atoms) -> 3·n·k_B·x²eˣ/(eˣ−1)²` **[J·m⁻³·K⁻¹, volumetric]** (`@enforce_units(_return='J/(m^3*K)')`);
> `bose_einstein_phonon_occupation(omega, T) -> 1/(e^{ℏω/k_BT}−1)` **[dimensionless]** (no decorator).
> Because `n_atoms` is a number **density** (m⁻³), the three heat-capacity functions return **volumetric** `C_V`; the GT layer converts to the figure's **molar** units via `C_molar = C_volumetric · M/ρ` (not a corpus call).
>
> The **"Model-facing prompt"** block is the only part the student model sees. Everything under **"Ground-truth chain"**, **"Ideal-response sketch"**, and **"Why this is a good example"** is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage; CLAUDE.md invariant 3).

---

## Dynamical problem

A single-crystal elemental metal ("specimen M-7", a soft, dense FCC metal) is characterized by relaxation-method calorimetry from a few kelvin up to room temperature. The only *raw* thermodynamic information handed to the student is a **measured heat-capacity-versus-temperature curve** plus the specimen's **mass density** and **molar mass**. From these the entire Debye phonon thermodynamics must be reconstructed: the classical high-temperature plateau is recognized as the Dulong–Petit ceiling and **confirms the per-atom mode count**, while the **atomic number density** `n` is fixed from `ρ, M`; a single deep-quantum low-temperature point, read off the same curve, fixes the **Debye temperature** `Θ_D` through the `T³` law; `Θ_D` then sets the **Debye cutoff (maximum) angular frequency** `ω_D`; `Θ_D` and `n` together **back-solve the effective Debye sound velocity** `v_s`; `ω_D` and `n` give the **phonon density of states** `g(ω)` at a specified mode; and finally the full Debye machinery predicts the heat capacity at a *new* temperature deliberately placed in the **crossover region** (neither asymptote valid), which is contrasted against the single-frequency **Einstein** model and against the **Bose–Einstein occupation** of the cutoff mode.

This is hard for an un-augmented (tool-less) model in exactly the way `case1` (TOV) is hard: `debye_model_heat_capacity` is a **numerical quadrature** of the Debye integral `∫₀^{x_D} x⁴eˣ/(eˣ−1)² dx` with no elementary closed form *away from the asymptotes*, so the exact crossover number stumps pure hand arithmetic — while the never-stated physics (which spectral limit applies and why, that `T³` must NOT be used at the crossover, the Einstein low-`T` failure mode, the per-atom mode-counting sum rule) is the reasoning discriminator the model must volunteer without being told.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — measured molar heat capacity vs temperature (log–log), the standard calorimetry deliverable. **Renderer:** matplotlib (`DATA_PLOT` lane; reuses the existing chart-codegen path; `role = data_source`). Output PNG attached as a `figure` exhibit via the existing base64 image plumbing.

**What is drawn (and ONLY what is drawn — every annotated element is a measured INPUT):**

- **Axes.** x-axis: temperature `T` in kelvin, log scale, ticked `3, 5, 10, 30, 50, 100, 300`. y-axis: molar heat capacity `C` in `J·mol⁻¹·K⁻¹`, log scale, ticked `0.01, 0.1, 1, 10, 30`.
- **Data series.** ~22 open-circle calorimetry markers tracing the canonical sigmoid in log–log: a steep low-`T` segment of slope ≈ 3 (the Debye `T³` regime) bending over through a knee and flattening onto a high-`T` plateau. Markers are of equal visual weight; their vertical positions are decorative tracings of the qualitative shape and **no marker is annotated with a `C` value** except the one explicit calibration callout below.

**LABELED GIVENS (figure annotations + axis ticks — every one is an INPUT the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure / inset) | Value | Units | Role |
|---|---|---|---|
| Measured plateau (T → high), short horizontal dashed guide over ≈150–300 K | `C_plateau = 24.9` | J·mol⁻¹·K⁻¹ | high-`T` classical ceiling → identify Dulong–Petit; confirm mode count (figure read for Q1) |
| Calibration point (one highlighted marker at low `T`) | `T₁ = 10.0 K, C(T₁) = 0.0482` | K, J·mol⁻¹·K⁻¹ | deep-quantum `(T, C)` pair on the `T³` segment (figure read for Q2) |
| Evaluation temperature (vertical dotted guide on the x-axis only) | `T₂ = 120` | K | the prediction/contrast temperature (figure read for Q6 & Q7) |

- **Title / caption.** `Specimen M-7 — relaxation-calorimetry molar heat capacity (open circles: measured)`. A one-line provenance stamp: `cryostat run M7-0420; molar mass and density on the data sheet`.

> **Figure-extraction design.** The student must read three numbers off the plot — the plateau height `C_plateau`, the calibration pair `(T₁, C(T₁))`, and the bare evaluation temperature `T₂` — and each is graded as a `figure_extraction` sub-item against the fabricated INPUT (NOT a GT output). The slope-3 low-`T` segment is *visible but unlabeled*: recognizing it as the Debye `T³` regime is part of the skill under test, not a printed hint. `T₂` is marked **only on the temperature axis** (the curve's `C` value at `T₂` is deliberately NOT drawn), so the student must *predict* `C(T₂)`, never read it.

**Leakage audit for the figure (AUTHOR-ONLY; release gate §10 / C1-recursive — verified):**
- The figure shows exactly three numeric annotations: `C_plateau = 24.9`, the pair `(T₁=10.0 K, C=0.0482)`, and `T₂ = 120 K`. **All three are INPUTS** (measured data the student consumes); none is a ground-truth *output*.
- **No** ground-truth output appears as a label, gridline, tick callout, second axis, fitted curve, or annotation: not `n`, not `Θ_D`, not `ω_D`/`ν_D`, not `v_s`, not `g(ω_D/2)`, not `C(T₂)` (Debye or Einstein), not `n_BE`. The data curve is **not** continued as a fitted Debye line and `C(T₂)` is **not** marked on the curve — only the bare temperature `T₂` is ticked on the axis.
- **No unit-equivalent of any output appears** (no `ν_D` in THz, no `Θ_D` in meV, no `v_s` in km/s, no `g` in states·THz⁻¹·cm⁻³, no `n` in cm⁻³). No formula, no `3R`, no `12π⁴/5`, no slope-3 annotation, no "Debye `T³`" text. **Leakage subtlety to flag:** the harness's `convert_units` bridges `K ↔ J` via `k_B`, so a heat-capacity value printed in `J·mol⁻¹·K⁻¹` is dimensionally *distinct* from a bare temperature but the recursive leakage scan must still treat any `C`/`Θ_D`/`ω_D`/`ν_D`/`v_s`/`g` magnitude in **any** unit family as forbidden in `prompt_md` and on the figure. The dashed plateau guide carries a number only because `24.9 J·mol⁻¹·K⁻¹` is a measured INPUT (it is *not* the Dulong–Petit GT output `3R`, which the model must itself compute in Q4-equivalent reasoning and which differs from `24.9`).
- **Collision scan (verified numerically).** Every input (`24.9`, `10.0`, `0.0482`, `120`, `8.96`, `63.55`) was compared against every GT output expressed in every plausible unit (`m⁻³`, `cm⁻³`, `nm⁻³`; `K`, `meV`, `J`, `°C`; `rad/s`, `Trad/s`; `Hz`, `THz`, `cm⁻¹`; `m/s`, `km/s`; `s·m⁻³`, `s·cm⁻³`; molar/volumetric/per-atom `C`; dimensionless). **No input lands within 5% of any output in any unit** — zero leakage.

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no formulas, no constant tables, no closure relations, no derivations, and zero ground-truth output values (in any unit). The figure is attached as an image exhibit; the model must supply all physics from its own training.

---

# Specimen M-7 — Lattice Heat-Capacity Characterization (Cryogenics Lab)

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any Python package, numerical solver, or calculator tool; or read any file from disk. You may only think and then write a single worked solution as a markdown response. Show the governing equations and your method. Where a quantity's value depends on which physical regime or modeling assumption you adopt, **STATE that assumption explicitly before you use it** — for example, which temperature limit of the lattice-vibration spectrum applies and why it is justified for this specimen. For each numerical answer give the value with correct SI units, and state whether it is an **exact closed-form** result or a **numerically evaluated** one. Put a short list of your final numerical answers at the end.

## Setting
You are the staff physicist on a low-temperature materials team. A collaborator has sent over a single crystal of an elemental metal ("specimen M-7") together with one relaxation-calorimetry run and a short data sheet. Your job is to reconstruct the specimen's lattice (phonon) thermodynamics from this data and to sanity-check a couple of modeling choices before the group meeting tomorrow. Work in SI internally.

## Data source A — measured heat-capacity curve
The figure below is the calorimetry run: molar heat capacity versus temperature (open circles are the measured points), plotted log–log. Three features are annotated: a measured high-temperature plateau value, one highlighted low-temperature calibration point, and a marked evaluation temperature on the temperature axis. Read the numerical values you need directly off the figure.

![Specimen M-7 relaxation-calorimetry molar heat capacity vs temperature](figures/condensed_matter.png)

*Figure 1 — Specimen M-7, relaxation-calorimetry molar heat capacity `C` vs temperature `T` (open circles: measured; log–log axes). Annotations: measured high-temperature plateau `C_plateau = 24.9 J·mol⁻¹·K⁻¹` (dashed guide over ≈150–300 K); low-temperature calibration point `T₁ = 10.0 K, C(T₁) = 0.0482 J·mol⁻¹·K⁻¹` (highlighted marker); evaluation temperature `T₂ = 120 K` (dotted guide on the temperature axis). Provenance: cryostat run M7-0420.*

## Data source B — specimen data sheet

| Property            | Value                  |
| ------------------- | ---------------------- |
| Mass density        | 8.96 g/cm³             |
| Molar mass          | 63.55 g/mol            |
| Crystal structure   | face-centered cubic    |
| Sample form         | single crystal, ~0.7 g |
| Run ID              | M7-0420                |

## Questions (answer all seven in order; each step uses your previous results — show the governing relations, your method, and your reasoning for each)

**Q1.** Using the high-temperature plateau value read off the figure (Data source A) together with the density and molar mass (Data source B), determine the **atomic number density** of the specimen, in atoms per cubic metre. Explain what the plateau tells you physically about the specimen and which temperature regime it corresponds to. **Show your work.**

**Q2.** Read the low-temperature calibration point off the figure (Data source A). Using that point and your result from Q1, determine the **Debye temperature** of the specimen, in kelvin. State explicitly which temperature regime this calibration point lies in and **justify quantitatively** why that regime applies here. **Show your work.**

**Q3.** Using your Debye temperature from Q2, compute the **Debye cutoff (maximum) phonon angular frequency** for this specimen, in rad/s. **Show your work.**

**Q4.** Using your Debye temperature from Q2 and your atomic number density from Q1, back out the **effective (Debye-averaged) speed of sound** in the specimen, in m/s. **Show your work.**

**Q5.** Using your cutoff frequency from Q3 and your atomic number density from Q1, evaluate the **phonon density of states** (per unit volume, per unit angular frequency) at a phonon angular frequency equal to **one half of the cutoff frequency**. Report the value with units. **Show your work.**

**Q6.** The figure marks an evaluation temperature on the temperature axis. Read it off, and using your Debye temperature from Q2 and your atomic number density from Q1, predict the specimen's **molar heat capacity at that temperature**. Before you compute, **state which temperature regime the specimen is in at this temperature** and whether either simple limiting expression is adequate here; justify your choice of method quantitatively, and state whether your final number is closed-form or numerical. **Show your work.**

**Q7.** As a modeling cross-check, treat the same specimen instead as a collection of identical independent oscillators all vibrating at one common frequency, with that single frequency chosen so the model **shares the Debye temperature from Q2** (i.e. set the single-oscillator temperature scale equal to your Q2 value). At the evaluation temperature from Q6, compute (a) this single-frequency model's prediction for the **molar heat capacity**, and (b) separately, the **mean thermal occupation of the cutoff-frequency mode** (from Q3) at that temperature. Compare the single-frequency heat capacity to your Q6 result and explain physically which model you would trust for this specimen at this temperature, and why. **Show your work.**

**Report:** the atomic number density in m⁻³; the Debye temperature in K; the Debye cutoff angular frequency in rad/s; the effective sound velocity in m/s; the phonon density of states in s·m⁻³; the heat capacities in J·mol⁻¹·K⁻¹; and the mode occupation as a dimensionless number. State for each whether it is closed-form or numerical. Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` with the corpus stack's CODATA-2018 constants (`hbar = scipy.constants.hbar = 1.054571817e-34 J·s`, `k_B = scipy.constants.k = 1.380649e-23 J/K`, `N_A = 6.02214076e23 mol⁻¹`; `R = N_A·k_B = 8.314463 J·mol⁻¹·K⁻¹`). **Constants channel:** the model-facing prompt supplies NO constants (R9), so the model recalls `ℏ, k_B, N_A` from training; each step's `tol_rel`/`tol_abs` below is the *grading* band, wide enough to absorb reasonable rounding of those constants. Molar↔volumetric conversion uses `C_molar = C_volumetric · M/ρ` with `M = 0.06355 kg/mol`, `ρ = 8960 kg/m³` (a GT-layer step, not a corpus call). The approximate "author check" values are quoted to ~5 sig figs to prove solvability; the pipeline records the exact float + per-leaf relative tolerance — do **not** treat the rounded figures as the rubric `expected`.

**Fabricated INPUTS (figure-borne + data sheet; SI-converted):**
- `ρ = 8960 kg/m³`, `M = 0.06355 kg/mol`  *(Data source B; converted from 8.96 g/cm³, 63.55 g/mol)*
- `C_plateau = 24.9 J·mol⁻¹·K⁻¹`  *(figure read #1 → Q1)*
- `(T₁, C(T₁)) = (10.0 K, 0.0482 J·mol⁻¹·K⁻¹)`  *(figure read #2 → Q2)*
- `T₂ = 120 K`  *(figure read #3 → Q6, Q7)*

> These inputs were chosen so that (a) `Θ_D ≈ 343 K` is realistic (copper-like) but is **NOT** trivially memorizable; the table-lookup member `debye_temp_common` is deliberately unused so the model cannot shortcut `Θ_D`; (b) the FCC structure with `n` from `ρ,M` is self-consistent (`a = (4/n)^{1/3} = 3.61 Å`, copper-like); (c) `T₁ = 10 K` sits at `T₁/Θ_D ≈ 0.029 ≪ 1` (deep quantum, `T³` exact) while `T₂ = 120 K` sits at `T₂/Θ_D ≈ 0.350` (crossover, no asymptote valid) — so the two regime declarations are unambiguous and *different*, which is the pedagogical point.

| Step | Corpus function (live call / inversion) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1 — atomic number density** | `dulong_petit_heat_capacity(n)` used as the **audit cross-check** of the plateau; `n` itself fixed from the data sheet | plateau `24.9` identifies Dulong–Petit (3 modes/atom); `n = ρ·N_A/M` → `n` [m⁻³] | figure read #1 + `ρ, M` | `n ≈ 8.4907×10²⁸ m⁻³`. Cross-check: `dulong_petit_heat_capacity(n)·M/ρ = 24.943 J·mol⁻¹·K⁻¹ = 3R`, matching the read plateau to 0.2% |
| **S2 — Debye temperature** | inversion of the Debye `T³` law; **verified** by `debye_model_heat_capacity(T₁, Θ_D, n)·M/ρ = C(T₁)` | `Θ_D = T₁·[(12π⁴/5)·R / C(T₁)]^{1/3}` [K] | figure read #2 + **S1** | `Θ_D ≈ 342.93 K`. Independent reverifier: root-finding the **full** corpus integral so `debye_model_heat_capacity(10, Θ_D, n)·M/ρ = 0.0482` gives `Θ_D = 342.9251 K`, agreeing with the `T³` inversion to ~10⁻⁸ (because `T₁/Θ_D` is tiny, the asymptote is essentially exact) |
| **S3 — Debye cutoff angular frequency** | `debye_cutoff_frequency(Θ_D)` | `theta_D = Θ_D(S2)` → `ω_D = k_B·Θ_D/ℏ` [rad/s] | **S2** | `ω_D ≈ 4.4896×10¹³ rad/s` (`ν_D = ω_D/2π ≈ 7.145×10¹² Hz ≈ 7.145 THz`) |
| **S4 — effective Debye sound velocity** | inversion of `debye_temperature_from_velocity`; **verified** by the forward call | `v_s = Θ_D·k_B / [ℏ·(6π²n)^{1/3}]`, with `k_D = (6π²n)^{1/3}` [m⁻¹] → `v_s` [m/s] | **S1** + **S2** | `k_D ≈ 1.7132×10¹⁰ m⁻¹`; `v_s ≈ 2620.6 m/s` (≈2.62 km/s, physically sane for a soft dense metal). Forward check: `debye_temperature_from_velocity(2620.6, 8.4907e28) = 342.93 K`, recovering S2 exactly |
| **S5 — phonon DOS at `ω = ω_D/2`** | `phonon_density_of_states_debye(ω_D/2, ω_D, n)` | `omega = ω_D(S3)/2`, `omega_D = ω_D(S3)`, `n_atoms = n(S1)` → `g = 9n(ω_D/2)²/ω_D³ = (9/4)·n/ω_D` [s·m⁻³] | **S1** + **S3** | `g(ω_D/2) ≈ 4.2552×10¹⁵ s·m⁻³` |
| **S6 — molar `C` at `T₂` (Debye; the hard-calculus anchor)** | `debye_model_heat_capacity(T₂, Θ_D, n)`, then `·M/ρ` | `T = 120`, `theta_D = Θ_D(S2)`, `n_atoms = n(S1)` → `C_V` [J·m⁻³·K⁻¹] → molar | figure read #3 + **S1** + **S2** | `x_D = Θ_D/T₂ = 2.858`; `C_Debye(T₂) ≈ 17.123 J·mol⁻¹·K⁻¹` (**numerical**, trapezoid quadrature) |
| **S7a — Einstein contrast at `T₂`** | `einstein_model_heat_capacity(T₂, θ_E, n)` with `θ_E = Θ_D`, then `·M/ρ` | `T = 120`, `theta_E = Θ_D(S2)`, `n_atoms = n(S1)` → `C_V` [J·m⁻³·K⁻¹] → molar | **S2** + figure read #3 | `x = θ_E/T₂ = 2.858`; `C_Einstein(T₂) ≈ 13.160 J·mol⁻¹·K⁻¹` (**closed-form**) |
| **S7b — Bose occupation of the cutoff mode** | `bose_einstein_phonon_occupation(ω_D, T₂)` | `omega = ω_D(S3)`, `T = 120` → `n_BE = 1/(e^{ℏω_D/k_BT₂}−1)` [dimensionless] | **S3** + figure read #3 | `x = ℏω_D/(k_B T₂) = 2.858` (identical `x`, since `ℏω_D = k_B Θ_D`); `n_BE ≈ 0.06090` |

**Unit / convention notes (author).**
- `debye_temperature_from_velocity` returns **K** (body `(ℏ/k_B)·v_s·(6π²n)^{1/3}`; **no `@enforce_units` decorator** — inputs taken in SI: m/s and m⁻³). Used inverted in S4; the forward call reverifies.
- `debye_cutoff_frequency` returns the **angular** frequency `k_B·Θ_D/ℏ` in **rad/s** and carries **no decorator at all**. *(Author correction to a common misreading: there is no `_return='Hz'` tag on this function — it is undecorated and its docstring explicitly states rad/s, with `ν_D = ω_D/2π`.)* GT and rubric record **rad/s**. If a model reports the ordinary frequency `ν_D = ω_D/2π = 7.145 THz` instead, the harness accepts it under the **angular-vs-ordinary-frequency 2π rule** keyed off `return_unit` (`rad` is a base dimension `convert_units` correctly refuses to bridge, so the 2π relation is applied explicitly, not as a dimensional conversion, per plan §7) — but this equivalence lives ONLY in the grader and is never surfaced to the model.
- `phonon_density_of_states_debye` carries `@enforce_units(omega='Hz', omega_D='Hz', n_atoms='m^-3', _return='s*m^-3')`. *(Author note: the `'Hz'` tags on `omega`/`omega_D` are a known corpus mislabel — the body consumes and the docstring documents **angular** frequencies in rad/s. The GT engine passes the rad/s values from S3 directly with no `units=` conversion, so the body is exercised exactly as designed; the return is `s·m⁻³`. Do not pass a `units=` kwarg that would invoke a Hz-tagged conversion here.)*
- `debye_model_heat_capacity`, `einstein_model_heat_capacity`, `dulong_petit_heat_capacity` return **volumetric** `J·m⁻³·K⁻¹` because `n_atoms` is a number **density** (each carries `@enforce_units(... _return='J/(m^3*K)')` for the first two; `dulong_petit_heat_capacity` is undecorated but its docstring/body return volumetric `3·n·k_B`). The model-facing data is **molar** (the figure axis is `J·mol⁻¹·K⁻¹`), so the GT layer multiplies by `M/ρ`. The prompt gives `ρ, M` and the FCC/monatomic structure, so the molar↔volumetric bridge is fully determined from the data without leaking any answer. A model that additionally reports per-atom or volumetric values is acceptable **only if** it also reports the molar value the rubric grades.

**Per-component rubric leaves (mirrors `case1`: one atomic item per scalar; `compare_kind = scalar_tol` unless noted; relative tolerances are scale-aware grading bands):**

| id | step | description | expected (author check) | tol_rel | unit | visibility | check_type |
|---|---|---|---|---|---|---|---|
| fe_a | — | figure-read plateau `C_plateau` | 24.9 | 0.02 | J·mol⁻¹·K⁻¹ | stated | **figure_extraction** |
| fe_b1 | — | figure-read calibration temperature `T₁` | 10.0 | 0.01 | K | stated | **figure_extraction** |
| fe_b2 | — | figure-read calibration heat capacity `C(T₁)` | 0.0482 | 0.03 | J·mol⁻¹·K⁻¹ | stated | **figure_extraction** |
| fe_c | — | figure-read evaluation temperature `T₂` | 120 | 0.01 | K | stated | **figure_extraction** |
| gt_001 | S1 | atomic number density `n` | 8.4907e28 | 0.02 | m⁻³ | stated | formula |
| gt_002 | S2 | Debye temperature `Θ_D` | 342.9 | 0.03 | K | stated | formula |
| gt_003 | S3 | Debye cutoff angular frequency `ω_D` | 4.4896e13 | 0.03 | rad/s | stated | formula |
| gt_004 | S4 | effective Debye sound velocity `v_s` | 2620.6 | 0.03 | m/s | stated | formula |
| gt_005 | S5 | phonon DOS `g(ω_D/2)` | 4.2552e15 | 0.03 | s·m⁻³ | stated | formula |
| gt_006 | S6 | molar heat capacity `C(T₂=120 K)` (Debye, numerical) | 17.123 | 0.03 | J·mol⁻¹·K⁻¹ | stated | formula |
| gt_007 | S7a | molar heat capacity `C(T₂)` (Einstein, `θ_E=Θ_D`, closed-form) | 13.160 | 0.03 | J·mol⁻¹·K⁻¹ | stated | formula |
| gt_008 | S7b | Bose occupation of cutoff mode `n_BE(ω_D,T₂)` | 0.06090 | 0.03 | dimensionless | stated | formula |

**Never-stated method items (`check_type: llm_judge`, yes/no, `visibility: never_stated`; ~10–15% of reward):**
- `ic_010` Identified the high-`T` plateau as the **Dulong–Petit** classical limit (`3R`/atom; all `3N` modes excited) rather than treating it as an arbitrary fitted constant.
- `ic_011` Recognized `T₁ = 10 K` as the **`T ≪ Θ_D` Debye `T³` regime** and *justified it quantitatively* (`T₁/Θ_D ≈ 0.029`), then used the `T³` law as a *licensed* closed form (the integral has saturated to `π⁴/15`).
- `ic_012` At `T₂ = 120 K`, recognized the **crossover regime** (`T₂/Θ_D ≈ 0.35`), explicitly **declined** both the `T³` law and the Dulong–Petit value, and used the full Debye integral instead (ideally flagging that `T³` there would give `≈ 83 J·mol⁻¹·K⁻¹`, *larger than the `3R ≈ 24.9` ceiling* — physically impossible).
- `ic_013` Used the **per-atom / volumetric↔molar mode-counting** correctly (three modes per atom, one atom per FCC basis) and kept `n` consistent between the plateau identification and the density route.
- `ic_014` Stated the **Einstein model's low-`T` failure mode** (exponential freeze-out from the missing soft acoustic branch) as the reason it **under**-predicts Debye at the crossover, and chose Debye for an acoustic-phonon-dominated simple metal.
- `ic_015` Stated the **Debye assumptions actually used**: isotropic linear acoustic dispersion `ω = v_s k`, a single averaged sound speed, and a sharp cutoff so the total mode count is exactly `3N` (Debye sphere replaces the Brillouin zone) — implying the DOS sum rule `∫₀^{ω_D} g dω = 3n`.
- `ic_016` Declared **units/SI discipline**: converted `g/cm³→kg/m³` and `g/mol→kg/mol`, reported each result with correct units, and distinguished the **numerical** (Debye crossover integral, S6) from the **closed-form** (`T³`/Dulong–Petit/Einstein) answers.

**Dependency graph (FEEDS_INTO / explicit chain).** `S1 (n)` and `S2 (Θ_D)` are the two read-and-invert hubs that every later step consumes: `S2 → S3` (cutoff), `{S1,S2} → S4` (sound velocity), `{S1,S3} → S5` (DOS), `{S1,S2} → S6` (crossover `C`), `S2 → S7a` (Einstein with `θ_E=Θ_D`), `S3 → S7b` (Bose occupation). This is a genuine **compound-sequential** chain: a single early slip in `n` or `Θ_D` propagates into every downstream answer, and each intermediate is independently graded — exactly the per-step-graded cascade the platform rewards. There are **seven** dependent questions and **three** `figure_extraction` reads (Q1 plateau, Q2 calibration pair, Q6 evaluation temperature), with an explicit **regime-declaration** step graded by `ic_011`/`ic_012`.

**Cross-validation built into the GT package (deterministic reverifiers, plan §10).**
(i) The plateau identification is checked against the corpus: `dulong_petit_heat_capacity(n)·M/ρ = 24.943 J·mol⁻¹·K⁻¹ = 3R`, matching the read `24.9` to 0.2% — confirms the model used the right `n` and identified the regime.
(ii) `Θ_D` is obtained two independent ways — the analytic `T³` inversion and a root-find on the **full** corpus Debye integral — which agree to ~10⁻⁸, proving `T₁` is deep in the asymptotic regime.
(iii) S3↔S4 consistency: `k_B·Θ_D = ℏ·ω_D` exactly (S3), and `debye_temperature_from_velocity(v_s, n)` recovers `Θ_D` exactly (S4 forward check), so the angular-frequency and sound-velocity leaves are mutually consistent.
(iv) DOS sum-rule self-check: `∫₀^{ω_D} g dω = 3n` (the prefactor `9n/ω_D³` is fixed by exactly three modes per atom); a correct `g(ω_D/2)` expression implies it.
(v) Physical-bound check at the crossover: `0 < C_Debye(T₂)=17.12 < 3R=24.94`, as it must be; the `T³` extrapolation (`83.3`) violates the ceiling, which is the discriminator for `ic_012`. And `C_Einstein(T₂)=13.16 < C_Debye(T₂)=17.12`, consistent with `ic_014`.

**Solvability proof.** The full chain was executed with the corpus function bodies and CODATA-2018 constants; all twelve numeric leaves (8 formula + 4 figure-extraction) are finite and reproduce as tabulated. No NaN/Inf and no degenerate branch: `T > 0` throughout (so `debye_model_heat_capacity`'s `T == 0` short-circuit is never hit); `ω = ω_D/2 < ω_D` (so `phonon_density_of_states_debye` returns the nonzero branch, not its `ω > ω_D → 0` cutoff); the `eˣ−1` denominators in S6/S7 are well away from zero at `x ≈ 2.86`. `solve_method`: S1/S2/S3/S4/S5/S7a/S7b = `closed_form` (algebraic, plus root-find for the S2 reverifier); **S6 = `integrate`** (the Debye integral, trapezoid over `num_points=200` in the corpus) — the hard-calculus stump that distinguishes a tool-using from a tool-less solver.

**Conservation / frame / coordinates (per plan §8).** N/A here, and *correctly* so. Every output is a scalar lattice property in the lab frame: `conservation_applicable = false`; all outputs are coordinate- and frame-invariant scalars, so the coordinate/frame gate flags are **no-ops** for this case (there is no vector/tensor or frame-dependent output to re-derive). The graded "declaration" item is the **regime** declaration (`ic_011`/`ic_012`) — the rigor dimension that genuinely matters for this physics — not a vacuous frame/coordinate statement.

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Regime:* Debye model of an isotropic monatomic crystal; linear acoustic dispersion `ω = v_s k` cut off at the Debye sphere so the mode count is exactly `3N`. The plateau at `≈3R` fixes the classical high-`T` (Dulong–Petit) limit; `T₁ = 10 K` is deep-quantum (`T₁/Θ_D ≈ 0.03`, `T³` law licensed); `T₂ = 120 K` is in the crossover (`T₂/Θ_D ≈ 0.35`, neither asymptote valid). *Units:* SI internally; data sheet `8.96 g/cm³ → 8960 kg/m³`, `63.55 g/mol → 0.06355 kg/mol`. *No frame/coordinate dependence* — all answers are scalars.

**Q1.** The plateau `C_plateau ≈ 24.9 J·mol⁻¹·K⁻¹ ≈ 3R` is the **Dulong–Petit** ceiling: at `T ≫ Θ_D` every one of the `3N` modes carries `k_B` of heat capacity (equipartition), so a value `≈3R` per mole signals one atom per basis (monatomic) — it *confirms the mode count* but does not by itself give `n`. The atomic number density comes from the data sheet: `n = ρ·N_A/M ≈ **8.49×10²⁸ m⁻³**` (closed-form). Consistency: for FCC, `a = (4/n)^{1/3} ≈ 3.61 Å` — copper-like, as advertised.

**Q2.** At `T₁ = 10 K`, `T₁/Θ_D ≈ 0.03 ≪ 1`, so the Debye integral has saturated (`∫₀^∞ x⁴eˣ/(eˣ−1)² dx = 4π⁴/15`) and the **`T³` law** `C_molar = (12π⁴/5)R(T/Θ_D)³` applies. Invert: `Θ_D = T₁·[(12π⁴/5)R/C(T₁)]^{1/3} ≈ **343 K**` (closed-form). The self-consistency `T₁/Θ_D ≈ 0.029` confirms the deep-quantum assumption a posteriori.

**Q3.** `ω_D = k_B Θ_D/ℏ ≈ **4.49×10¹³ rad/s**` (closed-form; equivalently `ν_D = ω_D/2π ≈ 7.1 THz`).

**Q4.** From `Θ_D = (ℏ/k_B) v_s (6π²n)^{1/3}`, invert: `v_s = Θ_D k_B/[ℏ(6π²n)^{1/3}] ≈ **2.62×10³ m/s**` (closed-form) — a sane soft-metal sound speed.

**Q5.** `g(ω) = 9nω²/ω_D³` for `ω ≤ ω_D`; at `ω = ω_D/2`, `g = (9/4)n/ω_D ≈ **4.26×10¹⁵ s·m⁻³**` (closed-form). (Sum rule `∫₀^{ω_D} g dω = 3n` holds.)

**Q6.** `T₂/Θ_D ≈ 0.35`: **crossover** — neither the `T³` law nor Dulong–Petit is valid. (A check: the `T³` extrapolation would give `≈83 J·mol⁻¹·K⁻¹`, *above* the `3R ≈ 24.9` ceiling, which is impossible.) Evaluate the **full Debye integral** `C_V = 9nk_B(T/Θ_D)³∫₀^{x_D=2.86} x⁴eˣ/(eˣ−1)² dx` numerically, then convert to molar with `M/ρ`: `C_Debye(T₂) ≈ **17.1 J·mol⁻¹·K⁻¹**` (**numerical**; lies between 0 and `3R`, as required).

**Q7.** (a) Einstein model with `θ_E = Θ_D`: `x = θ_E/T₂ ≈ 2.86`, `C_V = 3nk_B x²eˣ/(eˣ−1)²`, molar `C_Einstein(T₂) ≈ **13.2 J·mol⁻¹·K⁻¹**` (closed-form). (b) Bose occupation of the cutoff mode: `x = ℏω_D/(k_B T₂) = 2.86` (same `x`), `n_BE = 1/(eˣ−1) ≈ **0.061**` (closed-form). Einstein **under**-predicts Debye (`13.2 < 17.1`) because the single-frequency model has *no soft acoustic branch*: it freezes out exponentially below `θ_E`, whereas the real (Debye) acoustic modes keep low-frequency phonons thermally populated. For a simple FCC metal dominated by acoustic phonons, **trust Debye, not Einstein**, at and below the crossover.

**Final answers.** `n ≈ 8.49×10²⁸ m⁻³`; `Θ_D ≈ 343 K`; `ω_D ≈ 4.49×10¹³ rad/s` (`ν_D ≈ 7.1 THz`); `v_s ≈ 2.62×10³ m/s`; `g(ω_D/2) ≈ 4.26×10¹⁵ s·m⁻³`; `C_Debye(120 K) ≈ 17.1 J·mol⁻¹·K⁻¹` (numerical); `C_Einstein(120 K) ≈ 13.2 J·mol⁻¹·K⁻¹` (closed-form); `n_BE(ω_D,120 K) ≈ 0.061`. (Closed-form: `n, Θ_D, ω_D, v_s, g, C_Einstein, n_BE`; numerical: `C_Debye(120 K)`.)

---

## Why this is a good example

This exemplar teaches the generator the full physics-RLVR discipline in one self-contained, *corpus-executable* condensed-matter case, run **backward from the data** so it exercises the inversion skills a forward chain skips.

**Figure-as-data.** The `DATA_PLOT` carries three *measured* numbers — a plateau, a low-`T` calibration pair, and an evaluation temperature — that are genuine INPUTS the student must extract (three `figure_extraction` items), while every ground-truth *output* (`n`, `Θ_D`, `ω_D`, `v_s`, `g`, both `C(T₂)` values, `n_BE`) and every unit-equivalent of them (`ν_D` in THz, `Θ_D` in meV, `v_s` in km/s, `n` in cm⁻³) is withheld from both prose and figure. The deliberate choice to mark only the bare temperature `T₂` on the axis — and never the curve's `C` value there — plus the `K↔J` `convert_units` bridge being explicitly flagged, makes the recursive leakage gate airtight; a numerical collision scan confirms no input lands within 5% of any output in any unit.

**No leakage / R9 DATA-ONLY.** The model-facing prompt is strictly raw data — no Debye/Einstein formula, no `3R`, no `12π⁴/5`, no constant table, no regime sheet — so the model must supply all physics from training, including the molar↔volumetric convention (determined by `ρ, M`, and the monatomic FCC structure, not handed over).

**Compound dependency.** The seven questions form a strict cascade: `n` (Q1) and `Θ_D` (Q2) are read-and-invert hubs every later step consumes; `ω_D` (Q3) feeds the DOS (Q5) and the Bose occupation (Q7); the crossover prediction (Q6) needs both `n` and `Θ_D`; the Einstein contrast (Q7) reuses `Θ_D` as `θ_E`. An early units slip or regime error propagates and is caught downstream, and each intermediate is independently graded — the per-step-graded structure RLVR rewards. Two independent corpus reverifiers (analytic `T³` inversion vs full-integral root-find for `Θ_D`; inverse vs forward `debye_temperature_from_velocity` for `v_s`) cross-validate the chain.

**Regime declaration where the physics demands it.** The case forces the model to *name and justify* the limit at each temperature — Dulong–Petit at the plateau, `T³` at 10 K (`T/Θ_D ≈ 0.03`), crossover at 120 K (`T/Θ_D ≈ 0.35`) — and punishes the seductive `T³`-everywhere shortcut with both a wrong number *and* a failed never-stated item, since `T³` at 120 K exceeds the `3R` ceiling (physically impossible). This is the rigor dimension that genuinely matters here, not a vacuous frame/coordinate statement for scalar quantities.

**Numerical-vs-closed-form answer format.** The Debye crossover integral (S6) has no elementary closed form and must be evaluated numerically — the hard-calculus stump, like `case1`'s TOV ODE — whereas the `T³`, Dulong–Petit, Einstein, cutoff-frequency, sound-velocity, DOS, and Bose-occupation expressions are closed forms whose *licensure* the model must argue. The never-stated discriminators (Dulong–Petit identification, the `T³` licence via `π⁴/15` saturation, the crossover decline of both asymptotes, the Einstein low-`T` freeze-out, the `3N` sum rule, the no-table-shortcut requirement, SI discipline) reward a strong model for volunteering correct lattice-dynamics reasoning, not merely arithmetic. Every numeric leaf is proven solvable by the named corpus functions, so the ground-truth engine can actually grade it — with ~85% of the reward formula-verified and only the genuinely qualitative method items left to the judge.
