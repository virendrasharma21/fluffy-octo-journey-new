# Few-shot exemplar — Medical Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) figure-as-data (a labelled `DATA_PLOT` carrying INPUTS, never outputs), (b) a long compound-sequential chain where each answer feeds the next, (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / GT-output leakage — including unit-equivalents — in the model-facing prompt), (d) explicit regime / frame / coordinate declaration where the physics demands it, and (e) the numerical-vs-closed-form answer-format discipline. It is grounded in the corpus `dynamical_problem` theme **"proton / heavy-ion Bragg-peak depth-dose and range modelling"** so the ground-truth engine can execute every graded step by live calls to named corpus functions.
>
> **Domain:** Medical Physics — Proton Therapy / Radiation Transport / Radiobiology
> **Corpus theme:** `proton / heavy-ion Bragg-peak depth-dose and range modelling` (all graded leaves are members of this one theme group)
> **figure_kind:** `DATA_PLOT` (measured pristine proton depth-dose / Bragg curve in a water phantom; renderer = matplotlib)
> **Format vehicle:** F2 — Case Study / Clinical Vignette (medical-physicist commissioning a proton beam line)
> **chain_disclosure:** explicit (each sub-question says "use your result from Q_n")
>
> **Corpus functions exercised (all verified to exist with the stated signatures, inputs, and return units in `data/File/physics_functions_01-06-2026.py`; every one carries an `@enforce_units` decorator whose declared I/O units are quoted):**
> `bragg_peak_range_proton(E_MeV) -> R [m]` — `@enforce_units(E_MeV='MeV', _return='m')`; body `0.0022*E_MeV**1.77*0.01` (cm→m); **returns metres, not cm**.
> `bragg_peak_proton_depth(E_initial_MeV, tissue='water') -> depth [m]` — `@enforce_units(E_initial_MeV='MeV', _return='m')`; `tissue='muscle'` selects ρ = 1.05 g cm⁻³; depth = R_water·(ρ_water/ρ_tissue); **returns metres**.
> `range_straggling_proton(R_range, sigma_fraction=0.012) -> sigma_R [m]` — `@enforce_units(R_range='m', _return='m')`; body `sigma_fraction*R_range`; **input and output both metres**.
> `highland_multiple_scattering(p_MeV, L, X0, m_MeV=0.0, z=1) -> theta0 [rad]` — `@enforce_units(p_MeV='MeV', L='m', X0='m', m_MeV='MeV', _return='rad')`; uses the relativistic velocity factor β = p/√(p²+m²); **returns radians**. (Default `m_MeV=0` ⇒ β=1 ultrarelativistic; the proton mass must be supplied or θ₀ is wrong.)
> `proton_rbe() -> RBE [dimensionless]` — `@enforce_units(_return='dimensionless')`; returns the fixed clinical value `1.1`.
> `relative_biological_effectiveness(D_ref, D_test) -> RBE [dimensionless]` — `@enforce_units(D_ref='Gy', D_test='Gy', _return='dimensionless')`; body `D_ref/D_test`; corpus `# check:` `2.0/1.82 ≈ 1.10`.
> *(Author-only contrast anchor, NOT a graded leaf: `carbon_ion_rbe() -> 3.0` — used to confirm the model does not confuse proton vs heavy-ion RBE.)*

---

## Dynamical problem

A clinical proton-therapy pencil beam enters a water phantom — the standard tissue surrogate for machine commissioning and treatment-planning QA. A monoenergetic proton beam slows in the continuous-slowing-down approximation (CSDA) and deposits its dose maximum in the sharply localised **Bragg peak** just before stopping. The case builds the beam's physical reach and biological effect from the depth-dose curve: it reads the **incident kinetic energy** off a measured Bragg curve, converts it to the proton **momentum**, computes the **CSDA range in water**, rescales that range to the **geometric Bragg-peak depth in skeletal muscle** (denser than water), quantifies the **distal-edge sharpness** from range straggling, quantifies the **lateral spread** at the distal QA chamber from Highland multiple-Coulomb scattering, and finally converts a prescribed physical dose to the **clinical RBE-weighted biological dose** and back-solves a measured isoeffect-dose pair into the **measured RBE** for cross-check. The figure (a measured pristine depth-dose curve) supplies the incident energy and a path length the model must extract.

This is hard for a tool-less model in the same way case1 (TOV) is hard. The range / straggling / scattering leaves are outputs of empirical fits (Bragg–Kleeman power law, Bohr straggling, Highland/Lynch–Dahl formula) with no clean hand arithmetic; the momentum requires relativistic kinematics with the real proton rest mass (β ≈ 0.52, *not* the ultrarelativistic β ≈ 1 default baked into `highland_multiple_scattering`); and the regime claims (mildly-relativistic kinematics, the validity window of the CSDA range law, mass-stopping-power density scaling, the fixed-1.1 clinical RBE convention vs the true distal-edge RBE rise) are never-stated physics the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — a measured pristine (unmodulated) proton depth-dose curve, rendered as a publication-quality matplotlib line plot (titled, gridded, axis-labelled). **Renderer:** matplotlib (reuses the finance chart lane; `role = data_source`). This is the natural `figure_kind` for the domain: a measured depth-dose curve whose shape *is* the data.

**What the plot shows.** Relative absorbed dose (% of the curve's own peak) versus depth in liquid water, for one pristine pencil-beam spot during beam-line QA. The curve has the canonical proton Bragg shape: a **low, nearly flat entrance plateau** (~20–35 % of peak), a **gentle monotonic rise** with depth, a **sharp Bragg peak** at 100 %, and a **steep distal fall-off** back toward zero just beyond the peak. Gridlines on; the curve is a single smooth line (no markers). **The peak's position and height are NOT annotated with any numeric value**, and the peak is deliberately drawn **between x-gridlines** so its depth cannot be lifted off an axis tick.

> **Physical-honesty note (author).** With E = 160 MeV the CSDA range in water is ≈17.5 cm, so the Bragg peak must sit near (but not exactly on) the 18 cm gridline, with the entrance plateau filling 0–~15 cm and the distal edge collapsing within ~1 cm beyond the peak. A renderer that places the peak at the plot origin, draws a symmetric Gaussian, or shows a flat/photon-like exponential depth-dose would be physically wrong for a proton beam. The distal fall-off is drawn from a generic appearance-only blur; **its width must not encode the true straggling σ** (see leakage guardrails).

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the model must read; NONE is a ground-truth output or any component / magnitude / unit-equivalent of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Annotation box "Beam energy at phantom entrance" | `160` | MeV | leaf input → Q2 momentum, Q3 range |
| Inset text "Proton rest energy (use as given)" | `938.3` | MeV | physical constant for the momentum (stated as a value, not a formula) |
| Horizontal dimension arrow "Phantom entrance → distal QA chamber" | `3.5` | cm | leaf input → Q6 Highland scattering path |
| Annotation box "Range-shifter (PMMA) in beam, upstream of phantom" | `1.20` | cm | geometry context — a deliberate **non-consumed distractor** (the entrance energy is already post-slab) |
| Caption note | "Curve normalised to its own peak = 100 %. Beam current and chamber gain omitted." | — | sets the y-normalisation convention |

> **Figure-extraction design.** Two of the leaf inputs live **only** on the figure (chart-first rule): the **beam energy at entrance (160 MeV)** and the **entrance-to-distal-chamber path length (3.5 cm)**. The model must read both off the annotated figure; neither is restated in the prose. Q1 is a dedicated `figure_extraction` step that reads the path length (3.5 cm) and converts it to SI metres for use in Q6. The energy is read in Q2. The peak depth is **never** an extractable value — it is computed (in muscle, not water) downstream.

> **Why the range-shifter slab is a distractor (author).** The 1.20 cm PMMA slab is printed to test discrimination: it shifts the *water-phantom* peak, but every graded leaf asks for muscle depth and water range **at the stated entrance energy**, and the figure explicitly labels that energy "at phantom entrance" (i.e. already post-slab). A model that subtracts the slab from the range without justification is over-reaching the question (R8-resolvable). For the record, the naive "range − slab" path (≈16.3 cm) is close to the muscle-depth output (≈16.7 cm) but is a *wrong* path, prints nowhere, and is 2 % off — not a leak.

**Hygiene note for the renderer (R9 / §9.5 — must pass).** The plot must NOT display, in any label, caption, tick, annotation, callout, or inset: the Bragg-peak depth (in water or muscle), the proton momentum, the range, the straggling σ, the distal 80–20 % distance, the lateral scattering angle, the RBE, or the biological dose — nor **any unit-equivalent** of these. In particular the distal edge carries **no "σ = … mm" annotation and no measurable 80–20 distance**: if a careful reader could back σ out to 2 significant figures from printed tick values, the figure leaks — redraw with the distal edge falling between gridlines. The figure shows **only** the curve shape plus the five labelled givens above (all INPUTS). The recursive leakage audit (C1 / §10) must scan every numeric leaf — in every plausible unit, including the MeV↔GeV, cm↔mm↔m, rad↔mrad↔deg, Gy↔Gy(RBE), and dimensionless representations of every GT output — and find nothing on the figure.

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no formulas, no constant tables, no methodology notes, and zero ground-truth output values (in any unit). The figure is attached as an image exhibit.

---

# Proton Beam Commissioning — Bragg Peak, Beam Spread, and Biological Dose

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. You may only think and then write a single worked solution as a markdown response. State the governing physics and your method, **declare your reference frame, coordinate convention, and any regime / limit assumptions you rely on before you use them** — this beam line operates in a regime where some standard approximations apply and others do not, so say which, and justify it with the relevant dimensionless comparison — and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
You are the medical physicist commissioning a new pencil-beam-scanning proton line. This morning's QA scan in the water phantom is shown in **Figure 1** — a single pristine (unmodulated) depth-dose curve for one beam-line spot, normalised to its own peak. The clinical target for the afternoon's plan is a small lesion embedded in **skeletal muscle** (treat the muscle as the relevant soft tissue for range scaling). The radiation-oncology resident has asked you to work through the beam's physical reach, the sharpness of its distal edge, how much the beam spreads sideways before the distal QA chamber, and finally the biological dose the patient will actually receive.

Where a quantity is frame- or coordinate-dependent, state the frame and coordinate system you adopt before computing it. Read the labelled givens (beam energy at phantom entrance, the proton rest energy, the entrance-to-distal-chamber path length) directly from Figure 1.

![Measured pristine Bragg depth-dose curve — proton beam-line QA, water phantom](figures/medical.png)

*Figure 1 — Measured pristine Bragg depth-dose curve for one proton beam-line spot in a water phantom (relative dose, % of peak, vs depth in water; curve normalised to its own peak = 100 %). Annotated givens: beam kinetic energy at phantom entrance = 160 MeV; proton rest energy (use as given) = 938.3 MeV; entrance-to-distal-QA-chamber path length = 3.5 cm; range-shifter (PMMA) slab upstream of the phantom = 1.20 cm. Beam current and chamber gain omitted.*

## Questions (answer all in order; show the governing equations, method, and reasoning for each)

**Q1.** *(Figure read.)* From Figure 1, read the **entrance-to-distal-QA-chamber path length**. Report it in metres and state how you located it on the figure. You will use this length in Q6.

**Q2.** From Figure 1, read off the proton kinetic energy at phantom entrance. Using that energy and the proton rest energy given on the figure, determine the proton's **momentum**. Report it in MeV/c. Before computing, state which kinematic regime (Newtonian, mildly relativistic, or ultrarelativistic) applies to this beam and justify it with a dimensionless comparison. **Show your work.**

**Q3.** Using **your result from Q2's** incident energy, determine the proton beam's **range in liquid water**. Report it in cm. State explicitly which slowing-down model and energy regime your range estimate assumes, and over what energy window that empirical relation is valid. **Show your work.**

**Q4.** The lesion sits in skeletal muscle, which is denser than water. Using the **same incident energy** as in Q3, determine the **geometric depth of the Bragg peak in skeletal muscle**. Report it in cm. Explain how tissue density enters and in which direction the peak depth shifts relative to water, and compare your muscle depth with your Q3 water range. **Show your work.**

**Q5.** *(Distal-edge sharpness.)* Using **your result from Q3** (the water range) as the mean stopping depth, estimate the **range-straggling standard deviation** of the proton stopping-depth distribution. Report it in mm. From it, state the approximate distal 80 %–20 % fall-off distance, and explain physically why a perfectly monoenergetic beam still produces a distal edge of finite width. **Show your work.**

**Q6.** *(Lateral spread.)* Using **your momentum from Q2**, the proton rest energy from the figure, and the **entrance-to-distal-chamber path length from Q1**, estimate the **RMS plane-projected multiple-Coulomb-scattering angle** of the beam at the distal QA chamber. Report it in milliradians. Take the radiation length of liquid water as a known property of the medium and state the value you use. Be explicit about the velocity factor you adopt and why it matters here. **Show your work.**

**Q7.** The plan prescribes a **physical absorbed dose of 2.00 Gy** to the lesion per fraction with the proton beam. Convert this to the **clinical RBE-weighted biological dose** the protocol will report (give the value and its unit convention). State the assumption your conversion makes about how RBE varies along the beam, and whether that assumption is conservative at the distal edge. **Show your work.**

**Q8.** *(Cross-check against measurement.)* In a parallel clonogenic assay on the same cell line, the proton dose needed to reach a fixed survival endpoint was measured to be **smaller** than the reference-photon dose needed for the **same** endpoint. Using the two measured isoeffect doses in the QA note below, determine the **measured RBE** of this proton beam at the assay point, and compare it against the clinical value you used in **your result from Q7**. State whether the measurement is consistent with the clinical convention, and explain physically why the true end-of-range RBE could differ from that convention. **Show your work.**

### QA note (for Q8 only)
> Clonogenic isoeffect doses to the same survival endpoint, same cell line, measured this week:
> reference 250 kVp X-rays — **2.00 Gy**; this proton beam at the assay point — **1.82 Gy**.
> (Endpoint, cell line, and dose range identical for both arms; both values are physical absorbed doses.)

**Report:** the path length in m; the momentum in MeV/c; the water range and muscle depth in cm; the straggling σ in mm; the scattering angle in mrad; the biological dose in Gy(RBE); and the measured RBE as a dimensionless number. Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT is computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. Units below are the functions' true I/O units (from their `@enforce_units` decorators). The model-facing prompt quotes no constants beyond the figure's proton rest energy (R9); the only other constant the model must supply is its own standard radiation length of water (X₀ ≈ 0.36 m, stated as "a known property" in Q6), whose reasonable rounding shifts θ₀ by ≲1 % — inside the grading tolerance below. Per-component atomic rubric leaves are listed so the generator emits one `formula` item per scalar.

> The "approx. value (author check)" column is the author's ~4–5 sig-fig solvability check; the pipeline records the exact float and a per-item relative tolerance. **Do NOT treat these as the rubric `expected`.**

**Frozen INPUTS (figure-borne + prose):**

| Symbol | Value | Source | Notes |
|---|---|---|---|
| `E` | `160.0` MeV | figure (entrance energy) | leaf input; the beam KE the figure forces |
| `m_p c²` | `938.3` MeV | figure (inset) | proton rest energy for the momentum |
| `L` | `3.5 cm = 0.035 m` | figure (dimension arrow) | Highland path length; Q1 reads & converts |
| `tissue` | `'muscle'` | prose | selects ρ = 1.05 g cm⁻³ inside `bragg_peak_proton_depth` |
| `X₀(water)` | `0.36 m` | model-supplied (Q6 "known property") | Highland radiation length |
| `z` | `1` | proton | charge in units of e |
| `D_phys` | `2.00 Gy` | prose (Q7) | prescribed physical dose |
| `D_ref, D_test` | `2.00, 1.82 Gy` | QA note (Q8) | measured isoeffect doses |
| slab `t` | `1.20 cm` PMMA | figure | **non-consumed distractor** (entrance energy is post-slab) |

**Unit factors used in author arithmetic / the harness comparator:** `1 cm = 1e-2 m`, `1 mm = 1e-3 m`, `1 MeV/c` (momentum unit kept in MeV/c), `1 rad = 1000 mrad`, `Gy(RBE) = RBE × Gy`, `dimensionless` for the RBE leaves.

| Step | Corpus function (live call) | Inputs → Output | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1 — figure extraction (Q1)** | (read off Figure 1) | dimension arrow → `L` | figure only | **L = 3.5 cm = 0.035 m** (`figure_extraction`, tol ±0.2 cm). INPUT, not a GT output. |
| **S2 — momentum (Q2)** | (relativistic kinematics; the physics the figure forces and the input to Highland — not a single corpus fn) | `E = 160.0`, `m_p c² = 938.3` → `pc` | S1-independent (figure energy + constant) | `E_tot = E + m_p c² = 1098.3` MeV; `pc = √(E_tot² − (m_p c²)²)` ⇒ **pc ≈ 5.708×10² MeV/c (570.84 MeV/c)**; β = pc/E_tot ≈ 0.520 |
| **S3 — range in water (Q3)** | `bragg_peak_range_proton(E_MeV=160.0)` | `160.0` MeV → R [m] | **S2** (same E) | `0.0022·160^1.77·0.01` m; 160^1.77 ≈ 7.967×10³ ⇒ **R_water ≈ 0.17527 m = 17.53 cm** (function returns metres) |
| **S4 — Bragg-peak depth in muscle (Q4)** | `bragg_peak_proton_depth(E_initial_MeV=160.0, tissue='muscle')` | `160.0` MeV, `'muscle'` (ρ=1.05) → depth [m] | **S3** (same energy/range basis; ρ scaling) | R_water_cm = 17.527; depth = 17.527·(1.00/1.05)·0.01 ⇒ **depth_muscle ≈ 0.16693 m = 16.69 cm** (shallower than water; ρ_muscle > ρ_water) |
| **S5 — range straggling (Q5)** | `range_straggling_proton(R_range=0.175273, sigma_fraction=0.012)` | R = 0.175273 m, f = 0.012 → σ_R [m] | **S3** (consumes the S3 metres directly — the corpus `y_as_x` data-flow edge) | σ_R = 0.012·0.175273 ⇒ **σ_R ≈ 2.103×10⁻³ m = 2.10 mm**; distal 80–20 ≈ (2.3–3.5)·σ_R ≈ **4.8–7.4 mm** (author band; judge item) |
| **S6 — Highland scattering (Q6)** | `highland_multiple_scattering(p_MeV=570.84, L=0.035, X0=0.36, m_MeV=938.3, z=1)` | pc, L, X₀, m_p c², z → θ₀ [rad] | **S2** (momentum + rest mass) and **S1** (path L) | β = 570.84/1098.3 ≈ 0.5197; x/X₀ = 0.0972; ln-arg = 0.0972/0.5197² ≈ 0.360; θ₀ = (13.6/(β·pc))·√(x/X₀)·(1+0.038·ln(0.360)) ⇒ **θ₀ ≈ 1.374×10⁻² rad = 13.74 mrad** |
| **S7 — RBE-weighted dose (Q7)** | `proton_rbe()` → 1.1; then `D_bio = RBE·D_phys` | RBE = 1.1, D_phys = 2.00 → D_bio [Gy(RBE)] | prose D_phys × clinical proton RBE | **proton_rbe = 1.1** (exact leaf); **D_bio = 1.1·2.00 = 2.20 Gy(RBE)** |
| **S8 — measured RBE (Q8)** | `relative_biological_effectiveness(D_ref=2.00, D_test=1.82)` | 2.00, 1.82 Gy → RBE [dimensionless] | independent measured inputs; **compared against S7** | `2.00/1.82` ⇒ **RBE_measured ≈ 1.099 ≈ 1.10** (matches the corpus `# check:`; consistent with the clinical 1.1) |

**Cross-validation built into the GT package.**
(i) **Range ↔ depth tie:** S4's muscle depth equals S3's water range scaled by ρ_water/ρ_tissue = 1/1.05 exactly (`16.693 = 17.527/1.05`) — the two corpus functions share the identical Bragg–Kleeman water range internally, so S3 and S4 are consistent by construction.
(ii) **Range ↔ straggling tie (`y_as_x`):** `range_straggling_proton` literally consumes S3's metres; σ_R/R = 0.012 reproduces the fractional-straggling constant, and the distal 80–20 band brackets 2.3–3.5·σ_R.
(iii) **Momentum ↔ scattering tie:** the β used in S6 (0.5197) equals pc/E_tot from S2; the velocity factor 1/β inflates θ₀ by ≈2× over the (wrong) ultrarelativistic β=1 value (6.77 mrad) — two independent statements of the same kinematics agree.
(iv) **Clinical ↔ measured RBE tie:** S8's measured 1.099 reproduces the corpus `# check:` (`2.0/1.82≈1.10`) and lands within ~0.1 % of S7's clinical 1.1 — the deliberate "measurement confirms the convention" cross-check.
(v) **Regime gate (computed):** β ≈ 0.520 ⇒ this is the **mildly-relativistic** regime — Newtonian momentum `p≈√(2mE)` would give ≈548 MeV/c (≈4 % low) and ultrarelativistic `pc≈E_tot` would give 1098 MeV/c (≈92 % high); only the full relativistic `pc=√(E_tot²−(m_pc²)²)` is correct. The CSDA range law is valid only in the ~10–250 MeV window, and 160 MeV sits well inside it.

**Leakage scan (R9 / §9.5 — verified).** Every prompt/figure INPUT (in SI and in every displayed unit) was compared against every GT OUTPUT expressed in every plausible unit (MeV/c, GeV/c; m, cm, mm; rad, mrad, deg; Gy, Gy(RBE); dimensionless). **No input collides with any output** within 2 % — the scan returned **0 collisions**. Notes on the tightest near-coincidences, all benign because both members are GT **outputs** that appear **nowhere** in the prompt: (a) the measured RBE output (1.099) and the clinical RBE output (1.1) are numerically adjacent but are *both outputs* (Q8 and Q7) and are *never printed*; (b) the input `D_ref = D_phys = 2.00 Gy` reuse the number 2.00 but are both **inputs** in different roles, and the GT output D_bio = 2.20 is 9 % away; (c) the wrong "range − slab" value (16.33 cm) is within 2 % of the muscle depth (16.69 cm) but is a *non-path* that prints nowhere. The figure carries only the five labelled INPUTS.

**Dependency graph (FEEDS_INTO / explicit chain).**
```
figure:L ─────────────────────────────────────────────> S6:theta0   (Q1 → Q6)
figure:E ─┬─> S2:pc ─┬──────────────────────────────────> S6:theta0   (Q2 → Q6)
          │          └─(+ m_p c²)
          └─> S3:R_water ─┬─> S4:depth_muscle              (Q3 → Q4)
                          └─> S5:sigma_R                    (Q3 → Q5, y_as_x)
prose:D_phys ─> S7:D_bio   (× proton_rbe)                   (Q7)
QA:D_ref,D_test ─> S8:RBE_measured ──compare──> S7         (Q8 ↔ Q7)
```
A genuine compound-sequential chain: Q1's figure read feeds Q6; Q2's momentum feeds Q6; Q3's range feeds both Q4 (depth) and Q5 (straggling); Q7's biological dose is what Q8 cross-checks. An early slip (wrong energy read, wrong β, wrong range) propagates into multiple downstream leaves and is caught at each independently graded step.

**Atomic rubric summary (mirrors case1 — per-component atomic items; one scalar leaf per item, each with its own `expected` + unit + tolerance).**
- **figure_extraction (1):** `L` read off Figure 1 in m (tol ±0.2 cm). [`check_type = figure_extraction`]
- **formula items (7, exact numeric GT, relative tol as noted):**
  1. S2 `pc` in MeV/c (tol 0.03)
  2. S3 `R_water` in cm (tol 0.03)
  3. S4 `depth_muscle` in cm (tol 0.03)
  4. S5 `σ_R` in mm (tol 0.05)
  5. S6 `θ₀` in mrad (tol 0.05)
  6. S7 `D_bio` in Gy(RBE) (tol 0.01)
  7. S8 `RBE_measured` dimensionless (tol 0.02)
- **exact-value item (1):** S7 `proton_rbe = 1.1` (tol 0.0, exact enumerated constant).
- **llm_judge / never_stated method items (yes/no, ~10–15 % of reward):**
  - Declared the **frame** (laboratory / beam-line rest frame) and **coordinate convention** (depth along the beam axis; lateral plane for scattering) before computing.
  - Recognised the beam is **mildly relativistic** (β ≈ 0.52) and used the full relativistic `pc = √(E_tot² − (m_pc²)²)` — *not* Newtonian `√(2mE)` and *not* ultrarelativistic `pc ≈ E_tot`; justified via a dimensionless comparison.
  - Stated the **CSDA / Bragg–Kleeman power-law** model for the range and its **~10–250 MeV validity window**.
  - Used **mass-stopping-power density scaling** (depth ∝ ρ_water/ρ_tissue) and recognised that **denser muscle ⇒ shallower peak**.
  - Explained that a **monoenergetic** beam still has a finite distal edge because of **stochastic energy-loss straggling** (Bohr/central-limit), and tied σ_R to the distal 80–20 distance.
  - In Highland, **used the relativistic β = pc/E_tot with the proton rest mass** (not β ≈ 1), and recognised the low-β factor **inflates θ₀** (≈2× vs the ultrarelativistic value); identified Gaussian-core validity / excluded the non-Gaussian single-scatter tail.
  - Applied the **fixed clinical proton RBE = 1.1 uniformly** for Q7, and **flagged that the true RBE rises toward the distal edge**, so 1.1 underestimates end-of-range biological dose (i.e. the convention is *not* conservative distally).
  - In Q8 used the **D_ref/D_test (reference/test) ordering** correctly, concluded the measurement is **consistent** with the 1.1 convention, and gave a **track-structure / clustered-DNA-damage** reason why end-of-range RBE can exceed 1.1.
  - *(Optional bonus discrimination)* Did **not** confuse the proton RBE with the heavy-ion value (a carbon beam to the same endpoint would carry ≈3.0, ≈3× larger) and did **not** subtract the range-shifter slab from the range (the entrance energy is post-slab).

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Frame:* laboratory (beam-line rest) frame; all depths are measured along the beam axis from the phantom surface, the lateral scattering angle is the projected (plane) angle about that axis. *Coordinates:* 1-D depth `z` along the beam for range/straggling; transverse plane for the scattering angle. *Regime:* the proton is **mildly relativistic** — with E = 160 MeV and m_p c² = 938.3 MeV, the Lorentz factor γ = 1 + E/m_p c² ≈ 1.17 and β ≈ 0.52, so neither the Newtonian (β ≪ 1) nor the ultrarelativistic (β → 1) limit is adequate; full relativistic kinematics are required. The CSDA range power-law and Bohr straggling apply in the ~10–250 MeV clinical window, which contains 160 MeV. Multiple-Coulomb scattering is treated in the Gaussian-core (Highland) approximation.

**Q1.** Read the entrance-to-distal-chamber dimension arrow on Figure 1: **L = 3.5 cm = 0.035 m**.

**Q2.** Total energy E_tot = E + m_p c² = 160.0 + 938.3 = 1098.3 MeV. Relativistic momentum `pc = √(E_tot² − (m_p c²)²) = √(1098.3² − 938.3²)` ⇒ **pc ≈ 570.8 MeV/c (≈5.71×10² MeV/c)**. (β = pc/E_tot ≈ 0.52, confirming the mildly-relativistic regime; Newtonian √(2·m_p c²·E)/c ≈ 548 MeV/c would be ≈4 % low.)

**Q3.** CSDA range from the Bragg–Kleeman law R = α E^p (water α ≈ 0.0022 cm·MeV⁻ᵖ, p ≈ 1.77): **R_water ≈ 17.5 cm** (≈0.175 m). Valid because 160 MeV is inside the ~10–250 MeV window.

**Q4.** The CSDA range expressed as mass thickness ρR is ~tissue-independent, so geometric depth scales as ρ_water/ρ_tissue. With ρ_muscle ≈ 1.05 g cm⁻³: **depth_muscle ≈ 17.5/1.05 ≈ 16.7 cm** — shallower than the water range, because the denser tissue stops the proton sooner.

**Q5.** Range straggling σ_R = f·R with the canonical proton-in-water fraction f ≈ 1.2 %: **σ_R ≈ 0.012·17.5 cm ≈ 0.21 cm ≈ 2.1 mm**. The distal 80–20 % fall-off ≈ (2.3–3.5)·σ_R ≈ **4.8–7.4 mm**. A monoenergetic beam still has a finite distal edge because energy loss is stochastic (many small independent collisions ⇒ Gaussian spread in stopping depth by the central-limit theorem).

**Q6.** Highland: θ₀ = (13.6 MeV/(β·pc))·z·√(x/X₀)·[1 + 0.038·ln(x z²/(X₀ β²))], with x = L = 0.035 m, X₀ = 0.36 m, β = 0.52 (from Q2 — *not* 1). Numerically β = 0.5197, x/X₀ = 0.097, ln-arg = 0.36, bracket ≈ 0.961 ⇒ **θ₀ ≈ 13.7 mrad** (≈1.37×10⁻² rad). Using β = 1 would give ≈6.8 mrad — roughly half — so the low-β factor materially inflates the spread.

**Q7.** Clinical convention RBE = 1.1 applied uniformly: **D_bio = 1.1·2.00 = 2.20 Gy(RBE)**. The conversion assumes a spatially constant RBE; this is *not* conservative at the distal edge, where the true RBE rises above 1.1 (so 2.20 Gy(RBE) underestimates the end-of-range biological dose).

**Q8.** Measured RBE = D_ref/D_test = 2.00/1.82 ⇒ **RBE_measured ≈ 1.10**, essentially equal to the clinical 1.1 used in Q7 — the measurement is **consistent** with the convention. Physically, end-of-range RBE can exceed 1.1 because the rising LET near the Bragg peak produces denser, more clustered (harder-to-repair) DNA double-strand breaks per unit dose. (A carbon beam to the same endpoint would have RBE ≈ 3, ≈3× the proton value — not to be confused here.)

**Final answers.** L = 0.035 m; pc ≈ 5.71×10² MeV/c; R_water ≈ 17.5 cm; depth_muscle ≈ 16.7 cm; σ_R ≈ 2.1 mm (distal 80–20 ≈ 4.8–7.4 mm); θ₀ ≈ 13.7 mrad; D_bio = 2.20 Gy(RBE); RBE_measured ≈ 1.10 (consistent with clinical 1.1).

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, *corpus-executable* clinical scenario.

**Figure-as-data.** The depth-dose plot is a genuine data source — Q1 forces the model to *read* a labelled given (the path length) off the figure (a `figure_extraction` graded against the planted value ±tolerance), and the energy that drives the entire range chain lives **only** on the figure (chart-first rule). The figure shape is **physically honest** for its input: with E = 160 MeV the Bragg peak genuinely sits near ≈17.5 cm, with a low entrance plateau and a steep distal edge — a renderer cannot draw a photon-like exponential or a centred Gaussian. The peak is deliberately **off-gridline** so its depth cannot be lifted off an axis, and the answer is anyway asked in **muscle**, not water.

**No leakage / R9 DATA-ONLY.** The model-facing prompt carries only data — no Bragg–Kleeman formula, no straggling or Highland expression, no RBE table, no momentum relation, and zero ground-truth outputs in any unit. A full recursive leakage scan (every input vs every GT output across MeV/c, cm, mm, rad/mrad, Gy(RBE), and dimensionless) confirms **0 collisions** within 2 %; the only numerically-adjacent pairs (measured-RBE 1.099 vs clinical-RBE 1.1) are *both withheld outputs*, and the slab/`range−slab` near-coincidence is a non-path that prints nowhere.

**Units discipline.** The chain crosses **MeV → MeV/c → m → cm → mm → rad → mrad → Gy → Gy(RBE) → dimensionless**, and each corpus function has a *fixed* I/O unit declared by its `@enforce_units` decorator: `bragg_peak_range_proton` and `bragg_peak_proton_depth` silently **return metres** (the model must convert to the requested cm), `range_straggling_proton` takes and returns **metres** (so Q5 must feed the Q3 metres and report mm), and `highland_multiple_scattering` **returns radians** (so Q6 must convert to mrad). The harness grades in the function's native unit with a display unit; a model that reports a range in "cm-as-if-metres" or an angle in "rad-as-if-mrad" fails the corresponding leaf.

**Regime / frame / coordinate declaration.** The prompt explicitly demands the model declare its frame, coordinates, and regime before computing, and the physics makes the regime non-trivial: a 160 MeV proton is **mildly relativistic** (β ≈ 0.52), so both the Newtonian and ultrarelativistic shortcuts are wrong for the momentum, and the same β must be carried into Highland (where the default β = 1 would halve θ₀). Each declaration maps 1:1 to a method rubric row, so the audit grades against a present artifact.

**Compound dependency.** It is a true ≥5-step sequential chain (eight sub-questions, ≥1 a dedicated figure read): Q1→Q6 (path length), Q2→Q6 (momentum), Q3→Q4 (density-scaled depth) and Q3→Q5 (the corpus `y_as_x` straggling edge, where `range_straggling_proton` literally consumes the range output), and Q7↔Q8 (measurement cross-checks the clinical convention). An error propagates and every intermediate is independently graded, with built-in cross-validations (range↔depth via ρ-scaling, momentum↔β↔scattering, clinical↔measured RBE).

**Numerical-vs-closed-form answer format.** The momentum and the two RBE leaves are closed-form-then-numeric, while the range, straggling, and scattering leaves are numeric outputs of empirical fits with no clean hand form — the ideal response states the governing relation, the model/regime, and the converged number with canonical units and scientific notation where appropriate, never fabricated arithmetic, exactly as case1 separates analytic prefactors from the numerically-integrated TOV turnover. The never-stated method items (mildly-relativistic kinematics, CSDA validity window, density scaling, straggling origin, relativistic-β in Highland, the fixed-RBE caveat and its distal non-conservatism, the reference/test ordering and the track-structure reason for elevated end-of-range RBE) are the reasoning discriminator a strong model volunteers even while a tool-less model may miss the fit-dependent numbers.

Sources (web calibration only — used for structure / difficulty, not copied): *The physics of proton therapy*, **Phys. Med. Biol. 60 (2015) R155**; **IAEA-TECDOC-1560**, *Dose Reporting in Ion Beam Therapy*; *Investigating the Implications of a Variable RBE … across a Pencil-Beam SOBP*, **PMC4838672**.
