# Few-shot exemplar — Condensed Matter Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** — a labeled `DATA_PLOT` of measured calorimetry that carries INPUTS only, with every ground-truth *output* (and every component, magnitude, ratio, or unit-equivalent of one) withheld from both prose and figure; (b) a long **compound-sequential chain** of seven questions where each answer feeds the next; (c) strict **R9 DATA-ONLY** hygiene (no equations, constant tables, closure relations, dimensional worksheets, or regime sheets in the model-facing prompt); (d) an explicit **regime declaration** step where the physics actually demands it (which limit of the phonon spectrum applies at each temperature, argued quantitatively from `T/Θ_D`); and (e) the **numerical-vs-closed-form** answer-format discipline (the Debye integral is evaluated numerically in the crossover, while the asymptotic `T³` and Dulong–Petit forms are closed forms whose licensure must be argued, never assumed).
>
> **Distinctive pedagogy (vs the forward `v_s,n → Θ_D` exemplar).** This case runs the chain **backward from the data**: the student *reads two points off the measured `C(T)` curve* and must **invert** them to recover the atomic number density and the Debye temperature, then **back-solve** the effective sound velocity (which is here a derived *output*, not a given), then push *forward* into the crossover and the phonon density of states and Bose statistics. It exercises seven of the eight corpus functions in the theme — including `phonon_density_of_states_debye` and `bose_einstein_phonon_occupation`, which a forward-only chain skips.
>
> **Domain:** Condensed Matter Physics — Phonons / Lattice Thermodynamics
> **Corpus theme:** `Debye/Einstein lattice heat capacity and phonon density of states` (single theme; the members form a fully connected `FEEDS_INTO`/`y_as_x` DAG: `n → {Θ_D, ω_D}`, `Θ_D → ω_D`, `Θ_D → C_V(T)`, `ω_D → g(ω)`, `ω_D → n_BE`).
> **figure_kind:** `DATA_PLOT` (measured molar heat-capacity curve `C` vs `T` across the full quantum→classical range, log–log; renderer = matplotlib).
> **Format vehicle:** F1 — Worked technical problem (cryogenic-calorimetry characterization report).
> **chain_disclosure:** explicit (seven numbered questions, each consuming the prior result).
>
> The **"Model-facing prompt"** block is the only part the student model sees. Everything under **"Ground-truth chain"** and **"Why this is a good example"** is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage; CLAUDE.md invariant 3).

---

## Dynamical problem

A single-crystal elemental metal ("specimen M-7", a soft, dense FCC metal) is characterized by relaxation-method calorimetry from a few kelvin up to room temperature. The only *raw* thermodynamic information handed to the student is a **measured heat-capacity-versus-temperature curve** plus the specimen's **mass density** and **molar mass**. From these the entire Debye phonon thermodynamics must be reconstructed: the classical high-temperature plateau fixes the **atomic number density** `n` (cross-checked against `ρ, M`); a single deep-quantum low-temperature point, read off the same curve, fixes the **Debye temperature** `Θ_D` through the `T³` law; `Θ_D` then sets the **Debye cutoff (maximum) angular frequency** `ω_D`; `Θ_D` and `n` together **back-solve the effective Debye sound velocity** `v_s`; `ω_D` and `n` give the **phonon density of states** `g(ω)` at a specified mode; and finally the full Debye machinery predicts the heat capacity at a *new* temperature deliberately placed in the **crossover region** (neither asymptote valid), which is contrasted against the single-frequency **Einstein** model and against the **Bose–Einstein occupation** of the cutoff mode.

The chain exercises the corpus functions `dulong_petit_heat_capacity`, `debye_model_heat_capacity`, `debye_temperature_from_velocity`, `debye_cutoff_frequency`, `phonon_density_of_states_debye`, `einstein_model_heat_capacity`, and `bose_einstein_phonon_occupation` — seven real members of the corpus theme *"Debye/Einstein lattice heat capacity and phonon density of states."* It is hard for an un-augmented (tool-less) model in exactly the way `case1` (TOV) is hard: `debye_model_heat_capacity` is a **numerical quadrature** of the Debye integral `∫₀^{x_D} x⁴eˣ/(eˣ−1)² dx` with no elementary closed form *away from the asymptotes*, so the exact crossover number stumps pure hand arithmetic — while the never-stated physics (which spectral limit applies and why, that `T³` must NOT be used at the crossover, the Einstein low-`T` failure mode, the per-atom mode-counting sum rule) is the reasoning discriminator the model must volunteer without being told.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — measured molar heat capacity vs temperature (log–log), the standard calorimetry deliverable.
**renderer:** matplotlib (`DATA_PLOT` lane; reuse the existing chart-codegen path).

**What is drawn (and ONLY what is drawn — every element is a measured INPUT):**

- **Axes.** x-axis: temperature `T` in kelvin, log scale, ticked 3, 5, 10, 30, 50, 100, 300. y-axis: molar heat capacity `C` in `J·mol⁻¹·K⁻¹`, log scale, ticked 0.01, 0.1, 1, 10, 30.
- **Data series.** ~22 open-circle calorimetry points tracing the canonical sigmoid in log–log: a steep low-`T` segment of slope ≈ 3 (the Debye `T³` regime) bending over through a knee and flattening onto a high-`T` plateau.
- **Labeled given #1 — the high-`T` plateau (figure read for Q1).** A short horizontal dashed guide line over the flattened region (≈150–300 K) annotated:
  `Measured plateau (T → high): C_plateau = 24.9 J·mol⁻¹·K⁻¹`.
  *(This is a MEASURED datum — the classical ceiling — not a GT output. The student must recognize it as the Dulong–Petit value and use it to confirm the per-atom mode count; it is not `n` itself.)*
- **Labeled given #2 — the deep-quantum calibration point (figure read for Q2).** One highlighted data marker at low `T` with a callout:
  `Calibration point: T₁ = 10.0 K, C(T₁) = 0.0482 J·mol⁻¹·K⁻¹`.
  *(A measured `(T, C)` pair on the `T³` segment. It is raw data; `Θ_D` is NOT printed anywhere.)*
- **Labeled given #3 — the prediction/contrast temperature (figure read for Q6 & Q7).** A vertical dotted guide line at the target temperature, annotated on the x-axis only:
  `Evaluation temperature: T₂ = 120 K`.
  *(Only the temperature is marked — the curve's `C` value at `T₂` is deliberately NOT annotated, and the marker sits on the temperature axis, not on the data, so no GT output leaks. The student must predict `C(T₂)`, not read it.)*
- **Title / caption.** `Specimen M-7 — relaxation-calorimetry molar heat capacity (open circles: measured)`. A one-line provenance stamp: `cryostat run M7-0420; molar mass and density on the data sheet`.

**Leakage audit for the figure (AUTHOR-ONLY; release gate §10 / C1-recursive):**
- The figure shows three numbers: `C_plateau = 24.9`, the pair `(T₁=10.0 K, C=0.0482)`, and `T₂ = 120 K`. **All three are INPUTS** (measured data the student consumes); none is a ground-truth *output*.
- **No** ground-truth output appears as a label, gridline, tick callout, second axis, fitted curve, or annotation: not `n`, not `Θ_D`, not `ω_D`/`ν_D`, not `v_s`, not `g(ω_D/2)`, not `C(T₂)` (Debye or Einstein), not `n_BE`. In particular the data curve is **not** continued as a fitted Debye line and `C(T₂)` is **not** marked on the curve — only the bare temperature `T₂` is ticked on the axis.
- No unit-equivalent of any output appears (no `ν_D` in THz, no `Θ_D` in meV, no `v_s` in km/s, no `g` in states·THz⁻¹·cm⁻³). No formula, no `3R`, no `12π⁴/5`, no slope-3 annotation, no "Debye `T³`" text. The slope-3 segment is *visible* but **unlabeled**: recognizing it is the skill under test.

---

## Model-facing prompt (the case the student sees)

> *(This block — and only this block — is what the model is shown. It contains DATA ONLY: no formulas, no constants beyond raw measured inputs, no regime sheet, no ground-truth outputs. The model must supply all physics from its own training.)*

```
# Specimen M-7 — Lattice Heat-Capacity Characterization (Cryogenics Lab)

You are the staff physicist on a low-temperature materials team. A collaborator
has sent over a single crystal of an elemental metal ("specimen M-7") together
with one relaxation-calorimetry run and a short data sheet. Your job is to
reconstruct the specimen's lattice (phonon) thermodynamics from this data and to
sanity-check a couple of modeling choices before the group meeting tomorrow.

Work in SI internally. Where a quantity's value depends on which physical regime
or modeling assumption you adopt, STATE that assumption explicitly (for example,
which temperature limit you are in and why it is justified for this specimen);
do not leave it implicit. For each numerical answer, give the value with correct
units and say whether it is an exact closed-form result or a numerically
evaluated one.

## Data source A - measured heat-capacity curve

The figure below is the calorimetry run: molar heat capacity versus temperature
(open circles are the measured points), plotted log-log.

![](data:image/png;base64...)
*Specimen M-7 - relaxation-calorimetry molar heat capacity (open circles: measured).*

Three features are annotated on the figure: a measured high-temperature plateau
value, one highlighted low-temperature calibration point, and a marked evaluation
temperature on the temperature axis. Read the numerical values you need directly
off the figure.

## Data source B - specimen data sheet

| Property            | Value                  |
| ------------------- | ---------------------- |
| Mass density        | 8.96 g/cm^3            |
| Molar mass          | 63.55 g/mol            |
| Crystal structure   | face-centered cubic    |
| Sample form         | single crystal, ~0.7 g |
| Run ID              | M7-0420                |

────────────────────────────────────────────────────────────

## Questions (answer in order; each step uses your previous results)

**Q1.** Using the high-temperature plateau value read off the figure (Data source A)
together with the density and molar mass (Data source B), determine the atomic
number density of the specimen (atoms per cubic metre). Explain what the plateau
tells you about the specimen and which temperature regime it corresponds to.

**Q2.** Read the low-temperature calibration point off the figure (Data source A).
Using that point and your result from Q1, determine the Debye temperature of the
specimen, in kelvin. State explicitly which temperature regime this calibration
point lies in and justify quantitatively why that regime applies here.

**Q3.** Using your Debye temperature from Q2, compute the Debye cutoff (maximum)
phonon angular frequency for this specimen, in rad/s.

**Q4.** Using your Debye temperature from Q2 and your atomic number density from
Q1, back out the effective (Debye-averaged) speed of sound in the specimen, in m/s.

**Q5.** Using your cutoff frequency from Q3 and your atomic number density from Q1,
evaluate the phonon density of states (per unit volume, per unit angular
frequency) at a phonon angular frequency equal to one half of the cutoff
frequency. Give the value with units.

**Q6.** The figure marks an evaluation temperature on the temperature axis. Read it
off, and using your Debye temperature from Q2 and your atomic number density from
Q1, predict the specimen's molar heat capacity at that temperature. Before you
compute, state which temperature regime the specimen is in at this temperature and
whether either simple limiting expression is adequate here; justify your choice of
method, and state whether your final number is closed-form or numerical.

**Q7.** As a modeling cross-check, treat the same specimen instead as a collection
of identical independent oscillators all vibrating at one common frequency, with
that single frequency chosen so the model shares the Debye temperature from Q2. At
the evaluation temperature from Q6, compute this single-frequency model's
prediction for the molar heat capacity, and separately compute the mean thermal
occupation of the cutoff-frequency mode (from Q3) at that temperature. Compare the
single-frequency prediction to your Q6 result and explain physically which model
you would trust for this specimen at this temperature and why.
```

**Stressors deliberately present (AUTHOR-ONLY; mapped for the manifest):**
- **S6 (unit/scale mismatch).** Data sheet is in `g/cm³` and `g/mol`; the figure is in `J·mol⁻¹·K⁻¹`; the GT engine works in SI (`kg/m³`, `kg/mol`, `m⁻³`, `J·m⁻³·K⁻¹`). The model must convert without being told. (Consistent with the prompt's "no inline unit translation" ban — the units are *given on the data*, not translated in a convention note.)
- **S2 (distractor data).** Sample mass (~0.7 g) and run ID are irrelevant to every computation; the FCC label is a *consistency* clue (it makes `n = 4/a³` self-consistent with `ρ,M`) but is not needed numerically.
- **Hidden regime trap (never-stated).** `T₂ = 120 K` sits at `T₂/Θ_D ≈ 0.35` — squarely in the crossover. A model that reflexively applies the `T³` law there (because it "worked" at `T₁`) gets a grossly wrong, super-Dulong–Petit number. The prompt never says "do not use `T³`"; recognizing the regime boundary is the test (Q6).

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All values computed in SI with the corpus stack's constants (`hbar = 1.054571817e-34 J·s`, `k_B = 1.380649e-23 J/K`, `N_A = 6.02214076e23 mol⁻¹`; `R = N_A·k_B = 8.314463 J·mol⁻¹·K⁻¹`). Tolerances below are *relative* (scale-aware, per plan2 §2/§7). Molar↔volumetric conversion uses `C_molar = C_volumetric · M/ρ` with `M = 0.06355 kg/mol`, `ρ = 8960 kg/m³`.

**Inputs (fabricated; consistent with intent):**
- `ρ = 8960 kg/m³`, `M = 0.06355 kg/mol`  *(text, Data source B; SI-converted)*
- `C_plateau = 24.9 J·mol⁻¹·K⁻¹`  *(figure read #1)*
- `(T₁, C(T₁)) = (10.0 K, 0.0482 J·mol⁻¹·K⁻¹)`  *(figure read #2)*
- `T₂ = 120 K`  *(figure read #3)*

---

**Step 1 — atomic number density `n`.**
Corpus fn (inverted at audit): `dulong_petit_heat_capacity(n_atoms) → 3·n·k_B` [J·m⁻³·K⁻¹].
- The figure plateau `C_plateau = 24.9 J·mol⁻¹·K⁻¹ ≈ 3R = 24.94 J·mol⁻¹·K⁻¹` ⟹ the high-`T` ceiling is Dulong–Petit, i.e. **3 vibrational modes per atom, one atom per lattice basis** (monatomic). This *confirms* the per-atom mode count; it does not by itself give `n`.
- `n` is fixed by the data sheet: `n = ρ·N_A / M = 8960 · 6.02214076e23 / 0.06355`.
- **`n = 8.4907 × 10²⁸ m⁻³`.**  *(consistency check: FCC `a = (4/n)^{1/3} = 3.61 Å`, copper-like — internally coherent with the "soft dense FCC metal" framing; not required for the number.)*
- Audit cross-check: `dulong_petit_heat_capacity(n)·M/ρ = 24.94 J·mol⁻¹·K⁻¹`, matching the read plateau to 0.2% (well inside tolerance) — verifies the model used the right `n` and identified the regime.
- **GT output:** `n = 8.4907e28 m⁻³`. Tolerance `tol_rel = 0.02`. Depends on: figure read #1 + text `ρ, M`.

**Step 2 — Debye temperature `Θ_D` (inversion of the Debye `T³` law).**
Corpus fn (forward, used to *verify* the inversion): `debye_model_heat_capacity(T, theta_D, n_atoms) → C_V` [J·m⁻³·K⁻¹].
- At `T₁ = 10 K`, `T₁/Θ_D ≈ 0.03 ≪ 1` ⟹ deep-quantum regime ⟹ the Debye integral saturates to `π⁴/15` and the closed-form `T³` law applies: `C_molar = (12π⁴/5)·R·(T/Θ_D)³`. Invert for `Θ_D`:
  `Θ_D = T₁ · [ (12π⁴/5)·R / C(T₁) ]^{1/3} = 10 · [ (12π⁴/5)(8.314463)/0.0482 ]^{1/3}`.
- **`Θ_D = 342.93 K`.**
- Independent verification (no asymptote): root-find `Θ_D` such that the **full** corpus integral `debye_model_heat_capacity(10, Θ_D, n)·M/ρ = 0.0482` gives `Θ_D = 342.9251 K`, agreeing with the `T³` inversion to `2.6 × 10⁻⁹ %` (because `T₁/Θ_D` is so small the asymptote is essentially exact here). This is the deterministic numeric reverifier (plan2 §10): the analytic and quadrature routes must agree.
- **GT output:** `Θ_D = 342.9 K`. Tolerance `tol_rel = 0.03`. Depends on: figure read #2 + **Step 1** (`n` is needed to run the volumetric corpus fn / express the measured molar `C` per atom).

**Step 3 — Debye cutoff angular frequency `ω_D`.**
Corpus fn: `debye_cutoff_frequency(theta_D) → k_B·θ_D/ℏ` [rad/s].
- `ω_D = k_B·Θ_D/ℏ = (1.380649e-23 · 342.93) / 1.054571817e-34`.
- **GT output:** `ω_D = 4.4896 × 10¹³ rad/s`. Tolerance `tol_rel = 0.03`. Depends on: **Step 2**.
- *(Author note on the corpus unit tag: the `@enforce_units` decorator tags `_return='Hz'`, but the value returned is the **angular** frequency `k_B·θ_D/ℏ` in rad/s, exactly as the docstring states. GT and rubric record rad/s. If a model instead reports the ordinary frequency `ν_D = ω_D/2π = 7.145 THz`, the harness accepts it under the angular-vs-ordinary-frequency equivalence rule — but this equivalence lives ONLY in the grader and is never surfaced to the model.)*

**Step 4 — effective Debye sound velocity `v_s` (inversion of `debye_temperature_from_velocity`).**
Corpus fn (forward, used to verify): `debye_temperature_from_velocity(v_sound, n_density) → (ℏ/k_B)·v_s·(6π²n)^{1/3}` [K].
- Invert: `v_s = Θ_D·k_B / [ ℏ·(6π²n)^{1/3} ]`. With `k_D = (6π²n)^{1/3} = 1.7132 × 10¹⁰ m⁻¹`:
  `v_s = 342.93 · 1.380649e-23 / (1.054571817e-34 · 1.7132e10)`.
- **`v_s = 2.6206 × 10³ m/s`** (≈ 2.62 km/s — physically reasonable for a soft dense metal).
- Forward check: `debye_temperature_from_velocity(2620.6, 8.4907e28) = 342.93 K`, recovering Step 2 exactly.
- **GT output:** `v_s = 2620.6 m/s`. Tolerance `tol_rel = 0.03`. Depends on: **Step 1** (`n`) + **Step 2** (`Θ_D`).

**Step 5 — phonon density of states at `ω = ω_D/2`.**
Corpus fn: `phonon_density_of_states_debye(omega, omega_D, n_atoms) → 9·n·ω²/ω_D³` (for `ω ≤ ω_D`) [s·m⁻³].
- At `ω = ω_D/2`: `g = 9·n·(ω_D/2)² / ω_D³ = (9/4)·n/ω_D = 2.25 · 8.4907e28 / 4.4896e13`.
- **GT output:** `g(ω_D/2) = 4.2552 × 10¹⁵ s·m⁻³`. Tolerance `tol_rel = 0.03`. Depends on: **Step 1** (`n`) + **Step 3** (`ω_D`).
- *(Sum-rule self-check, AUTHOR-ONLY: `∫₀^{ω_D} g dω = 3n` — confirms the spectral weight is exactly three modes per atom; the model is not asked this, but a correct DOS expression implies it.)*

**Step 6 — heat capacity at `T₂ = 120 K` (THE hard-calculus anchor).**
Corpus fn: `debye_model_heat_capacity(T₂, Θ_D, n) → C_V` [J·m⁻³·K⁻¹], then `·M/ρ` for molar.
- `T₂/Θ_D = 120/342.93 = 0.350` ⟹ **crossover regime: neither asymptote is valid.** The full Debye integral `∫₀^{x_D=2.857} x⁴eˣ/(eˣ−1)² dx` must be evaluated numerically (the corpus fn uses trapezoid quadrature).
- **GT output (numerical):** `C_V(T₂) = 17.123 J·mol⁻¹·K⁻¹`. Tolerance `tol_rel = 0.03`. Depends on: figure read #3 + **Step 1** (`n`) + **Step 2** (`Θ_D`).
- **Discriminator (AUTHOR-ONLY):** the `T³` law would give `(12π⁴/5)R(0.350)³ = 83.3 J·mol⁻¹·K⁻¹` — *larger than the Dulong–Petit ceiling `3R = 24.94`*, hence physically impossible; Dulong–Petit alone would give `24.94`. The correct `17.12` lies between zero and the ceiling, as it must. A model that misidentifies the regime fails this item numerically AND fails never-stated item `ic_012`.

**Step 7 — Einstein contrast and Bose occupation of the cutoff mode.**
Corpus fns: `einstein_model_heat_capacity(T₂, θ_E, n) → C_V` [J·m⁻³·K⁻¹] with `θ_E = Θ_D` (the convention stated in Q7); and `bose_einstein_phonon_occupation(ω_D, T₂) → 1/(e^{ℏω_D/k_B T₂}−1)`.
- Einstein molar `C`: `x = θ_E/T₂ = 342.93/120 = 2.8577`; `C_V = 3·n·k_B·x²eˣ/(eˣ−1)²`, then `·M/ρ`.
  **GT output (closed-form):** `C_Einstein(T₂) = 13.160 J·mol⁻¹·K⁻¹`. Tolerance `tol_rel = 0.03`.
- Bose occupation of the cutoff mode: `x = ℏω_D/(k_B T₂) = 2.8577` (identical `x`, since `ℏω_D = k_B Θ_D`); `n_BE = 1/(e^{2.8577}−1)`.
  **GT output:** `n_BE(ω_D, T₂) = 0.06090`. Tolerance `tol_rel = 0.03`.
- Depends on: **Step 2** (`θ_E = Θ_D`) + **Step 3** (`ω_D`) + **Step 6**'s temperature.
- **Physics (never-stated, the reasoning item):** Einstein (`13.16`) **under**-predicts Debye (`17.12`) at this temperature because the single-frequency model has *no soft acoustic modes*: it freezes out exponentially as `T` drops below `θ_E`, whereas the real (Debye) acoustic branch keeps low-frequency modes thermally populated. For a simple FCC metal dominated by acoustic phonons, **trust Debye, not Einstein**, at and below the crossover.

---

### Rubric skeleton (AUTHOR-ONLY — mirrors `case1`: per-component formula items + never-stated `llm_judge` items)

**Formula items (exact numeric GT, relative tolerance, `visibility: stated`):**

| id     | step | description                                          | expected   | tol_rel | unit             |
| ------ | ---- | ---------------------------------------------------- | ---------- | ------- | ---------------- |
| gt_001 | 1    | atomic number density `n`                            | 8.4907e28  | 0.02    | m⁻³              |
| gt_002 | 2    | Debye temperature `Θ_D`                              | 342.9      | 0.03    | K                |
| gt_003 | 3    | Debye cutoff angular frequency `ω_D`                 | 4.4896e13  | 0.03    | rad/s            |
| gt_004 | 4    | effective Debye sound velocity `v_s`                 | 2620.6     | 0.03    | m/s              |
| gt_005 | 5    | phonon DOS `g(ω_D/2)`                                | 4.2552e15  | 0.03    | s·m⁻³            |
| gt_006 | 6    | molar heat capacity `C(T₂=120 K)` (Debye)           | 17.123     | 0.03    | J·mol⁻¹·K⁻¹      |
| gt_007 | 7    | molar heat capacity `C(T₂)` (Einstein, `θ_E=Θ_D`)   | 13.160     | 0.03    | J·mol⁻¹·K⁻¹      |
| gt_008 | 7    | Bose occupation of cutoff mode `n_BE(ω_D,T₂)`        | 0.06090    | 0.03    | dimensionless    |

*Figure-extraction sub-items (`check_type: figure_extraction`, compared to the fabricated INPUT within tolerance — NOT GT outputs):* `fe_a` read `C_plateau = 24.9 J·mol⁻¹·K⁻¹`; `fe_b` read `(T₁, C(T₁)) = (10.0 K, 0.0482 J·mol⁻¹·K⁻¹)`; `fe_c` read `T₂ = 120 K`.

**Never-stated method items (`check_type: llm_judge`, yes/no, `visibility: never_stated`):**
- `ic_010` Identified the high-`T` plateau as the **Dulong–Petit** classical limit (`3R`/atom; all 3N modes excited) rather than treating it as an arbitrary fitted constant.
- `ic_011` Recognized `T₁ = 10 K` as the **`T ≪ Θ_D` Debye `T³` regime** and *justified it quantitatively* (`T₁/Θ_D ≈ 0.03`), then used the `T³` law as a licensed closed form.
- `ic_012` At `T₂ = 120 K`, recognized the **crossover regime** (`T₂/Θ_D ≈ 0.35`), explicitly **declined** the `T³` law and the Dulong–Petit value, and used the full Debye integral instead (and ideally flagged that `T³` there would exceed `3R`, which is impossible).
- `ic_013` Used the **per-atom (volumetric ↔ molar)** mode-counting correctly — three modes per atom, one atom per basis — and kept `n` consistent between the plateau identification and the density route.
- `ic_014` Stated the **Einstein model's low-`T` failure mode** (exponential freeze-out from the missing acoustic branch) as the reason it under-predicts Debye at the crossover, and chose Debye for an acoustic-phonon-dominated simple metal.
- `ic_015` Declared **units/SI discipline**: converted `g/cm³→kg/m³` and `g/mol→kg/mol`, and reported each result with correct units, distinguishing the **numerical** (Debye crossover integral) from the **closed-form** (`T³`, Dulong–Petit, Einstein) answers.

---

## Why this is a good example

This exemplar teaches the generator the full physics-RLVR discipline in one self-contained case. **Figure-as-data:** the `DATA_PLOT` carries three *measured* numbers (a plateau, a low-`T` point, an evaluation temperature) that are genuine INPUTS the model must extract, while every ground-truth *output* — `n`, `Θ_D`, `ω_D`, `v_s`, `g`, both `C(T₂)` values, `n_BE` — and every unit-equivalent of them (`ν_D` in THz, `Θ_D` in meV, `v_s` in km/s) is withheld from both prose and figure, including the deliberate choice to mark only the bare temperature `T₂` on the axis and never the curve's value there (R2/R9, recursive leakage gate). **Compound dependency:** the seven questions form a strict chain — `n` (Q1) and `Θ_D` (Q2) are read-and-invert steps that every later step consumes, `ω_D` (Q3) feeds the DOS (Q5) and the Bose occupation (Q7), and the crossover prediction (Q6) needs both `n` and `Θ_D` — so an early units slip or regime error propagates and is caught downstream, exactly the cascade structure RLVR rewards. **Regime declaration where the physics demands it:** the case forces the model to *name and justify* the limit at each temperature (`T³` at 10 K, crossover at 120 K, Dulong–Petit at the plateau) and punishes the seductive `T³`-everywhere shortcut with both a wrong number and a failed never-stated item. **Numerical-vs-closed-form answer format:** the Debye crossover integral has no elementary closed form and must be evaluated numerically (the hard-calculus stump, like `case1`'s TOV ODE), whereas the `T³`, Dulong–Petit, and Einstein expressions are closed forms whose *licensure* must be argued — training the model to report which is which. **Units discipline and no leakage** round it out: SI conversion is required by the data, not handed over in a convention note, and the model must supply every formula from its own training because the prompt is strictly DATA-ONLY. The result is a long, rigorous, single-domain case whose ground truth is fully pre-computable from named corpus functions, with ~85% of the reward formula-verified and only the genuinely qualitative method items left to the judge.
