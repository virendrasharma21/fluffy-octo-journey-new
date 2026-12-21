# Few-shot exemplar — Other Physics (figure-bearing, compound-sequential)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches, on one canonical biophysics problem (the squid giant axon — the preparation Hodgkin & Huxley actually used), the whole house discipline: (a) **figure-as-data** — a labeled `APPARATUS / GEOMETRY` schematic (an unmyelinated-axon cable segment with its equivalent circuit) that carries INPUTS only, with every ground-truth *output* (and every component, magnitude, sign, or unit-equivalent of one) withheld from both prose and figure; (b) a long **compound-sequential chain** in which the equilibrium potentials found first are reused by every later electrical question ("use your result from Q_n"); (c) strict **R9 DATA-ONLY** hygiene (no equations, constant tables, closure relations, dimensional-analysis worksheets, or regime-criterion sheets in the model-facing prompt); (d) an explicit **convention / regime declaration** step where the physics genuinely demands it (the inside-minus-outside sign convention, the dilute-ideal-solution + constant-field assumptions, and the linear/passive subthreshold cable regime); and (e) the **numerical-vs-closed-form** answer-format discipline (here all seven leaves are honest closed forms, so the answer-format lesson is the *unit-conversion* one — bio units in, canonical SI out). It is grounded in the corpus `dynamical_problem` theme **"Hodgkin-Huxley action potential and conduction"** so the ground-truth engine can execute every leaf.
>
> **Domain:** Other Physics — biophysics / computational neuroscience (membrane biophysics of an excitable cell).
> **Corpus theme:** `Hodgkin-Huxley action potential and conduction` (the chain is anchored on this single theme; all seven functions are co-members, so no cross-theme hop is required — only real FEEDS_INTO links are used).
> **Corpus functions exercised (GT chain):** `nernst_equation` → `goldman_equation`; `nernst_equation` → `hodgkin_huxley_sodium_current` / `hodgkin_huxley_potassium_current`; `cable_equation_length_constant`; `membrane_time_constant`; `action_potential_velocity`.
> **figure_kind:** `APPARATUS / GEOMETRY` (an unmyelinated-axon cable-segment schematic with its leaky-RC equivalent circuit and a geometry scale bar; renderer = matplotlib patches, or TikZ).
> **Format vehicle:** F3 — colleague / experimentalist hand-off (an electrophysiologist hands a characterized axon preparation to the analyst and asks for the full membrane-biophysics work-up).
> **chain_disclosure:** explicit (one convention/regime declaration step + seven numbered questions; the later electrical questions explicitly consume earlier results).
> **Stressors:** none (this is a rigor/figure exemplar in the style of the hand-built `case1`; stressors are applied later, at operational step 5, and never change the ground truth).
>
> Only the **"Model-facing prompt"** block reaches the student model. Everything under **"Ground-truth chain"** and **"Why this is a good example"** is **AUTHOR-ONLY** and must never be shown (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A length of **squid giant axon** (the classic unmyelinated preparation of Hodgkin & Huxley, bathed in seawater at **6.3 °C**) is studied under current and voltage clamp. Treated as a leaky one-dimensional electrical cable whose membrane carries voltage-gated Na⁺ and K⁺ conductances, this single preparation threads the whole of excitable-membrane biophysics through it:

1. the transmembrane ion gradients set the **Nernst equilibrium (reversal) potentials** of sodium and potassium;
2. the permeability-weighted balance of all three permeant ions (K⁺, Na⁺, Cl⁻) sets the **resting membrane potential** (the Goldman–Hodgkin–Katz voltage);
3. at a probed point in the spike, the open-channel **Hodgkin–Huxley Na⁺ and K⁺ current densities** follow from the gating state and the driving force `(V − E_ion)`, with the equilibrium potentials from step 1 as the reversal points;
4. the passive geometry of the cable sets the **electrotonic length constant** over which a subthreshold voltage decays;
5. the membrane's resistance–capacitance product sets the **membrane time constant**;
6. the fibre caliber (read off the figure) together with the membrane and axoplasm properties sets the **unmyelinated conduction velocity** (the Hodgkin–Rushton √-radius law).

It is a genuine feed-forward chain: the reversal potentials found in step 1 are reused by the resting-potential calculation (step 2) **and** by both Hodgkin–Huxley current densities (step 3); the passive cable parameters (steps 4–5) and the figure-read radius (step 6) close the conduction picture. A single wrong reversal potential in step 1 cascades into the resting potential and into both ionic currents.

The chain exercises the corpus functions `nernst_equation`, `goldman_equation`, `hodgkin_huxley_sodium_current`, `hodgkin_huxley_potassium_current`, `cable_equation_length_constant`, `membrane_time_constant`, and `action_potential_velocity` — all real members of the corpus theme *"Hodgkin-Huxley action potential and conduction."* Unlike the hand-built `case1` (TOV), every leaf here is an honest **closed form**, so the difficulty for an un-augmented model is **not** hidden hard calculus — it is **units discipline and convention discipline**: the prompt supplies concentrations in mM, temperature in °C, capacitance in µF cm⁻², and resistances in mixed physiological units (kΩ·cm², Ω·cm, MΩ·cm, MΩ/cm), and asks for answers in canonical SI-derived units (mV, A m⁻², mm, ms, m s⁻¹). The never-stated physics (the inside-minus-outside sign convention; that the GHK numerator carries cation-*outside* and anion-*inside* terms; that pressure of the wrong gating power `m³h` vs `n⁴` matters; that the open Na⁺ conductance drives a large *inward* current at the probed voltage; that conduction speed scales as √radius for an unmyelinated fibre) is the reasoning discriminator the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `APPARATUS / GEOMETRY` — an **unmyelinated-axon cable-segment schematic** with its leaky-RC **equivalent circuit** and a **geometry scale bar**, rendered as a clean, publication-quality diagram. **Renderer:** **matplotlib patches** (rectangles for the axon cylinder, a parallel resistor–capacitor ladder for the membrane, resistor symbols for the axial core; a labelled scale bar for the caliber), or equivalently **TikZ**. The output PNG is attached as a `figure` exhibit via the existing base64 image plumbing, so the multimodal subject model reads it directly — no new transport. This is the physics generalization of the finance chart lane: `figure_kind = APPARATUS/GEOMETRY`, `role = data_source`.

**What the schematic shows.** A horizontal cut-away of one segment of a cylindrical axon, with three labelled layers and a scale bar:

- **The axoplasmic core** drawn as a central channel with a chain of series resistor symbols labelled with the **axial (per-length) resistance** `r_a`; the bulk **axoplasm resistivity** `ρ_a` is annotated beside the core.
- **The membrane** drawn as the cylinder wall, repeated as a ladder of parallel **resistor + capacitor** rungs; the rungs are labelled with the **per-length membrane resistance** `r_m`, and the wall material is annotated with the **specific membrane resistance** `R_m` and **specific membrane capacitance** `C_m`.
- **A scale bar** beneath the cylinder spanning the full drawn diameter, labelled with a physical length so that the **axon diameter** (hence radius `a`) must be *read off the geometry* — this is the `figure_extraction` value. The diameter is given by the scale bar only (e.g. "scale bar = 480 µm spans the outer wall"), never written as a number-with-symbol like "a = …".
- A small inset legend tying each symbol to its layer; **no voltage, current, length-constant, time-constant, or velocity value appears anywhere** — only the input parameters above.
- Title: "Unmyelinated axon segment — passive cable parameters (squid giant axon, T = 6.3 °C)".

**LABELED GIVENS (every one is an INPUT the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure) | Value | Units | Role |
|---|---|---|---|
| Per-length membrane resistance `r_m` | `300` | MΩ·cm | numerator of `cable_equation_length_constant` |
| Per-length axial resistance `r_a` | `10` | MΩ/cm | denominator of `cable_equation_length_constant` |
| Specific membrane resistance `R_m` | `1.0` | kΩ·cm² | feeds `membrane_time_constant` and `action_potential_velocity` |
| Specific membrane capacitance `C_m` | `1.0` | µF·cm⁻² | feeds `membrane_time_constant` and `action_potential_velocity` |
| Axoplasm resistivity `ρ_a` | `50` | Ω·cm | feeds `action_potential_velocity` |
| Geometry scale bar (outer wall) | `480` | µm | sets the **axon diameter** → radius `a` (the **figure_extraction** value) |

> **figure-extraction design.** Q7 forces a genuine `figure_extraction`: the student must read the **axon diameter off the scale bar** (480 µm → radius `a = 240 µm = 2.40 × 10⁻⁴ m`) and use it as the caliber in the conduction-velocity scaling. The figure is the **only** place the caliber appears; the passive-circuit parameters (`r_m`, `r_a`, `R_m`, `C_m`, `ρ_a`) are labelled on the figure too — so the figure is the data source for the *entire* passive-cable block (Q5, Q6, Q7), while the ionic concentrations, temperature, conductances, gating variables, and probed voltage live in the prose. The exact figure-read radius is recorded only in the author notes and the `figure_extraction` rubric item — never printed as a number on the figure.

**Leakage audit (must pass).** The schematic must NOT display, in any label, caption, tick, annotation, inset, or symbol value: any reversal potential `E_Na`/`E_K`/`E_Cl`, the resting potential `V_rest`, either current density `I_Na`/`I_K`, the length constant `λ`, the time constant `τ_m`, the conduction velocity `v`, or **any unit-equivalent** of these (e.g. a voltage in any unit, a current in any unit, a length labelled "decay length", a time labelled "charging time", a speed). The figure plots **only inputs** — the passive circuit parameters and the geometric scale — so the scale-bar length (480 µm) is itself an *input*, and the radius the model extracts from it is an *input*. Each input is named in exactly one place: the caliber on the figure (via the scale bar), the passive parameters on the figure, and the ionic / gating / thermal data in the prose.

*(Renderer note for the codegen lane: draw the axon as two long horizontal rectangles [outer wall + inner core]; place ~4 parallel R‖C rungs along the wall [resistor zig-zag + capacitor plates], a series-resistor chain along the core, and a horizontal scale bar with end caps beneath the cylinder annotated "480 µm". Text-annotate `r_m = 300 MΩ·cm`, `r_a = 10 MΩ/cm`, `R_m = 1.0 kΩ·cm²`, `C_m = 1.0 µF·cm⁻²`, `ρ_a = 50 Ω·cm` beside the relevant element; add a 4-row legend. Do **not** annotate any voltage/current/λ/τ/v. `plt.axis('off'); plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches="tight"); plt.close()`. The renderer receives only the input parameter strings plus the scale-bar length — it has no access to any GT value, which makes output leakage structurally impossible.)*

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no equations, no constant tables, no derivations, and zero ground-truth output values. The figure is attached as an image exhibit.

---

# Squid Giant Axon — Membrane-Biophysics Work-Up

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response. State the governing physics and the method for each part, and give clearly labelled final numbers in the requested units. Where a result depends on a sign convention, a coordinate/measurement convention, or a physical regime/approximation, **state explicitly which convention and which regime you adopt — and justify the regime — before you compute.** Collect your final numbers, one per part with units, in a short list at the end.

## Setting
Hi — I run the electrophysiology rig, and I've just finished characterizing a length of **squid giant axon** in chilled seawater (bath and internal-perfusion temperature held at **6.3 °C**). I have the ionic, electrical, and geometric numbers; I need the membrane biophysics turned into the quantities we actually report. Please treat the axon as an isolated excitable cable with the standard passive (leaky-RC) cable structure and voltage-gated Na⁺/K⁺ membrane conductances, and ignore pumps and any series-resistance artefact unless a part clearly needs them.

**Ionic concentrations** (bath = outside, axoplasm = inside), measured for this preparation:

| Ion | Outside | Inside |
| --- | --- | --- |
| Na⁺ | 440 mM | 50 mM |
| K⁺ | 20 mM | 400 mM |
| Cl⁻ | 560 mM | 52 mM |

**At-rest relative membrane permeabilities** for this axon (same length units throughout): P(K⁺) : P(Na⁺) : P(Cl⁻) = **1 : 0.03 : 0.10**.

**Voltage-gated membrane (peak conductances and a probed gating state).** The maximal sodium conductance of the membrane is **120 mS cm⁻²** and the maximal potassium conductance is **36 mS cm⁻²**. At one instant during the rising phase of an action potential the rig holds the membrane at a transmembrane potential of **0 mV** (inside relative to outside), and the channel-model gating variables at that instant are: sodium activation **m = 0.50**, sodium inactivation **h = 0.50**, potassium activation **n = 0.40**.

**Passive cable and geometry.** The passive cable parameters and the fibre caliber are summarized in the attached schematic (**Figure 1**): the per-length membrane and axial resistances, the specific membrane resistance and capacitance, the axoplasm resistivity, and a **scale bar** that sets the axon diameter. We always quote the caliber from the scale bar on this figure.

See the attached axon-segment schematic below.

![Unmyelinated axon segment with equivalent circuit and scale bar](figure: apparatus_axon_cable_segment.png)

*Figure 1 — Unmyelinated squid-giant-axon segment (T = 6.3 °C). Central channel: axoplasmic core with per-length axial resistance and bulk axoplasm resistivity annotated. Cylinder wall: membrane drawn as a parallel resistor–capacitor ladder, with the per-length membrane resistance, the specific membrane resistance, and the specific membrane capacitance annotated. A scale bar beneath the cylinder spans the outer wall and sets the axon diameter — read the caliber from the scale bar. No electrical results are printed on the figure.*

## Questions

**Q0 — Conventions and regime (state this first).** Before any computation, state explicitly (i) the membrane-potential sign convention you use (inside relative to outside), (ii) the solution/field assumptions under which the equilibrium and resting-potential expressions you will use are valid, and (iii) the regime in which the passive-cable length and time constants apply. Everything below is to be worked under those conventions and in that regime.

**Q1 — Equilibrium potentials.** From the ionic-concentration table, determine the equilibrium (reversal) potentials of **sodium** and of **potassium** at the bath temperature. Report each in millivolts. **Show your work.**

**Q2 — Resting potential.** Using the same concentration table and the at-rest relative permeabilities given above, determine the resting transmembrane potential of the axon at the bath temperature. Report it in millivolts. **Show your work.**

**Q3 — Ionic currents at a probed point in the spike.** At the instant during the upstroke when the membrane sits at the probed potential given above, and using your reversal potentials from Q1 together with the stated maximal conductances and gating variables, determine the **sodium** current density and the **potassium** current density through the membrane at that instant. Report each as a current per unit membrane area in A m⁻², and state the direction (inward or outward) of each. **Show your work.**

**Q4 — Net membrane current and interpretation.** Using your two current densities from Q3, give the net ionic current density through the membrane at that instant (state its sign and direction), and state in one sentence what that sign implies for whether the membrane is depolarizing further at that moment. Report the net current density in A m⁻². **Show your work.**

**Q5 — Electrotonic length constant.** Using the passive cable parameters in Figure 1, determine the steady-state electrotonic length constant of this axon — the distance over which a maintained subthreshold voltage perturbation decays along the fibre. Report it in millimetres. **Show your work.**

**Q6 — Membrane time constant.** Using the membrane parameters in Figure 1, determine the passive membrane time constant of this axon. Report it in milliseconds. **Show your work.**

**Q7 — Conduction velocity.** Read the axon caliber from the scale bar in Figure 1, and using it together with the membrane and axoplasm properties in Figure 1, determine the passive-cable estimate of the action-potential conduction velocity for this unmyelinated fibre. State explicitly the caliber you read from the figure. Report the velocity in m s⁻¹, and state how this estimate would scale if the fibre radius were quadrupled. **Show your work.**

**Report:** the two equilibrium potentials and the resting potential in mV; the two ionic current densities and the net current density in A m⁻² (each with its direction); the length constant in mm; the time constant in ms; and the conduction velocity in m s⁻¹. Put a short list of your final numerical answers, one per part with units, at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` with the module's own constants (`scipy.constants`: gas constant `R = 8.314462618 J mol⁻¹ K⁻¹`, elementary charge `e`, Avogadro `N_A`; Faraday `F = e·N_A = 96485.33… C mol⁻¹`). **Constants channel:** the model-facing prompt supplies NO constants — the model must recall `R`, `F` (or `k_B`, `e`) from training; each step's tolerance is set wide enough to absorb reasonable rounding of those constants. The approximate "author check" values below are quoted only to prove solvability; the pipeline records the exact float + relative tolerance per leaf — do **not** treat the rounded figures as the rubric `expected`.

**Units (the load-bearing discipline of this case).** The prompt deliberately states data in **physiological units** that the model must convert to the corpus's SI:

- Temperature **6.3 °C → T = 279.45 K** (the model must add 273.15; everything scales linearly in T via `RT/F`, so a Celsius slip is a real error).
- Concentrations in **mM are numerically equal to mol m⁻³** (1 mM = 1 mol m⁻³), and only ratios enter, so the model may use mM directly *provided it recognizes the equivalence* — `nernst_equation`/`goldman_equation` take `mol/m^3`.
- Conductances: **120 mS cm⁻² → 1200 S m⁻²**, **36 mS cm⁻² → 360 S m⁻²** (×10, since 1 S cm⁻² = 10⁴ S m⁻² and 1 mS = 10⁻³ S). `hodgkin_huxley_*_current` take `g` in `S/m^2`.
- Probed voltage **0 mV → 0 V**; reversal potentials returned in **V**, reported in **mV**.
- Per-length resistances: **r_m = 300 MΩ·cm → 3.0 × 10⁴ Ω·m** (1 MΩ·cm = 10⁶ Ω × 10⁻² m = 10⁴ Ω·m); **r_a = 10 MΩ/cm → 1.0 × 10⁹ Ω/m** (1 MΩ/cm = 10⁶ Ω / 10⁻² m = 10⁸ Ω/m). `cable_equation_length_constant` takes `r_membrane` in `ohm*m` and `r_axial` in `ohm/m`.
- Specific membrane resistance **R_m = 1.0 kΩ·cm² → 0.1 Ω·m²** (1 kΩ·cm² = 10³ Ω × 10⁻⁴ m² = 0.1 Ω·m²); specific capacitance **C_m = 1.0 µF·cm⁻² → 0.01 F·m⁻²** (1 µF cm⁻² = 10⁻⁶ F / 10⁻⁴ m² = 10⁻² F m⁻²). `membrane_time_constant` takes `r_membrane` in `ohm*m^2`, `c_membrane` in `F/m^2`.
- Axoplasm resistivity **ρ_a = 50 Ω·cm → 0.5 Ω·m** (1 Ω·cm = 10⁻² Ω·m). `action_potential_velocity` takes `R_a` as the **resistivity** in `ohm*m` (the docstring is explicit that `R_a` here denotes ρ_a, units Ω·m).
- Caliber: **scale bar 480 µm → diameter 480 µm → radius a = 240 µm = 2.40 × 10⁻⁴ m** (figure_extraction). `action_potential_velocity` takes `R_axon` as the **radius** in `m`.

> **Decorator subtlety (must respect when wiring the executor).** Six of the seven functions carry `@enforce_units` — `goldman_equation`, `hodgkin_huxley_sodium_current`, `hodgkin_huxley_potassium_current`, `cable_equation_length_constant`, `membrane_time_constant`, `action_potential_velocity`. `nernst_equation` carries **no** decorator (plain call). The decorator only *converts* an argument when the caller passes an explicit `units={…}` map; with no `units=` it passes the number through unchanged, so the executor must pass **already-SI** numbers (the conversions above are the GT engine's responsibility, mirroring the conversions the model must do by hand). All concentrations passed as `mol/m^3` (= the mM numbers), temperature in `K`, conductances in `S/m^2`, voltages in `V`, resistances/capacitance/resistivity/radius in the SI units listed.

**Two distinct `r_membrane` symbols (do not conflate).** `cable_equation_length_constant(r_membrane='ohm*m', r_axial='ohm/m')` consumes **per-length** quantities (`r_m`, `r_a` from the figure), whereas `membrane_time_constant(r_membrane='ohm*m^2', …)` and `action_potential_velocity(R_m='ohm*m^2', …)` consume the **specific (per-area)** membrane resistance `R_m`. The figure supplies both — `r_m` (per length, for λ) and `R_m` (per area, for τ and v) — as physically independent labelled givens, exactly as a real cable characterization would. The executor must route the per-length pair to Q5 and the per-area `R_m`/`C_m` to Q6/Q7.

**Fabricated INPUTS (figure-borne + prose):**

| Symbol | Value (SI) | Source | Notes |
|---|---|---|---|
| `T` | `279.45 K` (= 6.3 °C) | prose | sets `RT/F` for Q1, Q2 |
| `[Na⁺]_o, [Na⁺]_i` | `440, 50 mol m⁻³` | prose | Na⁺ gradient (Q1, Q2, Q3) |
| `[K⁺]_o, [K⁺]_i` | `20, 400 mol m⁻³` | prose | K⁺ gradient (Q1, Q2, Q3) |
| `[Cl⁻]_o, [Cl⁻]_i` | `560, 52 mol m⁻³` | prose | Cl⁻ gradient (Q2 only) |
| `P_K : P_Na : P_Cl` | `1 : 0.03 : 0.10` (×10⁻⁹ m s⁻¹) | prose | GHK weights (Q2); only ratios matter |
| `g_Na, g_K` | `1200, 360 S m⁻²` | prose | maximal conductances (Q3) |
| `m, h, n` | `0.50, 0.50, 0.40` | prose | gating variables (Q3) |
| `V_m` (probed) | `0 V` | prose | probed spike voltage (Q3) |
| `r_m, r_a` | `3.0×10⁴ Ω·m, 1.0×10⁹ Ω/m` | **figure** | per-length cable parameters (Q5) |
| `R_m, C_m` | `0.1 Ω·m², 0.01 F·m⁻²` | **figure** | specific membrane parameters (Q6, Q7) |
| `ρ_a` | `0.5 Ω·m` | **figure** | axoplasm resistivity (Q7) |
| `a` | `2.40×10⁻⁴ m` | **figure_extraction** (scale bar 480 µm → diameter → radius) | fibre caliber (Q7) |

These inputs were chosen so that (a) the preparation is the *historically real* squid giant axon at Hodgkin & Huxley's 6.3 °C, so every output lands on its textbook value and the case is unimpeachably physical; (b) the **convention trap actually bites** — the GHK numerator pairs cation-*outside* with anion-*inside* concentrations (and the Cl⁻ terms invert relative to the cations), so a model that symmetrizes Cl⁻ the wrong way gets a visibly wrong `V_rest`; (c) at the probed `V_m = 0 mV` the Na⁺ driving force `(0 − E_Na)` is strongly negative → a large **inward** `I_Na`, while the K⁺ driving force `(0 − E_K)` is positive → a small **outward** `I_K`, so the **net inward** current is the never-stated "membrane is regeneratively depolarizing" signal (Q4); and (d) the passive parameters give clean, separable textbook numbers (`λ ≈ 5.48 mm`, `τ_m = 1.0 ms`, `v ≈ 4.9 m s⁻¹`) so a units slip produces an order-of-magnitude error that the grader catches.

| Step | Corpus function (signature) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **Q1a** | `nernst_equation(z_ion, C_out, C_in, T)` (no decorator; returns `(R·T/(z·F))·ln(C_out/C_in)`) | `z = +1`, `C_out = 440`, `C_in = 50`, `T = 279.45` → `E_Na` [V] | prose | `E_Na ≈ +5.2370×10⁻² V → +52.37 mV` |
| **Q1b** | `nernst_equation(z_ion, C_out, C_in, T)` | `z = +1`, `C_out = 20`, `C_in = 400`, `T = 279.45` → `E_K` [V] | prose | `E_K ≈ −7.2141×10⁻² V → −72.14 mV` |
| **Q2** | `goldman_equation(P_K,K_out,K_in, P_Na,Na_out,Na_in, P_Cl,Cl_out,Cl_in, T)` (`@enforce_units`) | `P_K=1e-9, P_Na=0.03e-9, P_Cl=0.10e-9`; concentrations as above (incl. Cl⁻ `560/52`); `T=279.45` → `V_rest` [V] | prose (Cl⁻ + ratios) | `V_rest ≈ −5.9666×10⁻² V → −59.67 mV` |
| **Q3a** | `hodgkin_huxley_sodium_current(g_Na, m, h_gate, V_membrane, E_Na)` (`@enforce_units`; returns `g_Na·m³·h·(V−E_Na)`) | `g_Na=1200`, `m=0.50`, `h=0.50`, `V=0.0`, `E_Na` (from Q1a) → `I_Na` [A m⁻²] | **Q1a** | `I_Na ≈ −3.9278 A m⁻²` (**inward**; negative by inside-minus-outside sign) |
| **Q3b** | `hodgkin_huxley_potassium_current(g_K, n_gate, V_membrane, E_K)` (`@enforce_units`; returns `g_K·n⁴·(V−E_K)`) | `g_K=360`, `n=0.40`, `V=0.0`, `E_K` (from Q1b) → `I_K` [A m⁻²] | **Q1b** | `I_K ≈ +0.66485 A m⁻²` (**outward**) |
| **Q4** | (derived) `I_net = I_Na + I_K` | `I_Na` (Q3a) + `I_K` (Q3b) → `I_net` [A m⁻²] | **Q3a, Q3b** | `I_net ≈ −3.2629 A m⁻²` (**net inward** → membrane still depolarizing) |
| **Q5** | `cable_equation_length_constant(r_membrane, r_axial)` (`@enforce_units`; returns `√(r_m/r_a)`) | `r_membrane = 3.0×10⁴ Ω·m`, `r_axial = 1.0×10⁹ Ω/m` → `λ` [m] | figure | `λ ≈ 5.4772×10⁻³ m → 5.477 mm` |
| **Q6** | `membrane_time_constant(r_membrane, c_membrane)` (`@enforce_units`; returns `R_m·C_m`) | `r_membrane = 0.1 Ω·m²`, `c_membrane = 0.01 F·m⁻²` → `τ_m` [s] | figure | `τ_m = 1.0×10⁻³ s = 1.000 ms` (exact) |
| **Q7** | `action_potential_velocity(R_axon, R_m, R_a, C_m)` (`@enforce_units`; returns `√(R_axon/(2·R_a·R_m))/C_m`) | `R_axon = a = 2.40×10⁻⁴ m` (figure read), `R_m = 0.1 Ω·m²`, `R_a = ρ_a = 0.5 Ω·m`, `C_m = 0.01 F·m⁻²` → `v` [m s⁻¹] | figure (+ figure_extraction `a`) | `v ≈ 4.8990 m s⁻¹`; `v ∝ √a`, so radius ×4 → `v` ×2 |

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted):**

| item | description | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|
| gt_001 | sodium equilibrium potential `E_Na` (Q1a) | mV | 0.03 | stated | formula |
| gt_002 | potassium equilibrium potential `E_K` (Q1b) | mV | 0.03 | stated | formula |
| gt_003 | resting membrane potential `V_rest` (Q2) | mV | 0.03 | stated | formula |
| gt_004 | sodium current density `I_Na` (Q3a) | A m⁻² | 0.03 | stated | formula |
| gt_005 | potassium current density `I_K` (Q3b) | A m⁻² | 0.03 | stated | formula |
| gt_006 | net ionic current density `I_net` (Q4) | A m⁻² | 0.04 | stated | formula |
| gt_007 | electrotonic length constant `λ` (Q5) | mm | 0.03 | stated | formula |
| gt_008 | membrane time constant `τ_m` (Q6) | ms | 0.02 | stated | formula |
| fx_009 | figure-read axon radius `a` from the scale bar, used as the caliber (Q7) | µm | 0.05 | stated | **figure_extraction** |
| gt_010 | conduction velocity `v` (Q7) | m s⁻¹ | 0.04 | stated | formula |
| ic_011 | **Declared** the inside-minus-outside membrane-potential sign convention, the dilute/ideal + constant-field assumptions behind the Nernst/GHK forms, and the linear passive subthreshold regime behind λ and τ_m (Q0) | — | — | **never_stated** | llm_judge |
| ic_012 | Recognized that mM is numerically equal to mol m⁻³ and that only concentration *ratios* enter the Nernst/GHK logs (no spurious unit factor), and converted temperature from °C to K | — | — | **never_stated** | llm_judge |
| ic_013 | Used the **GHK** form with the correct cation-outside / cation-inside placement **and inverted Cl⁻** (anion-inside in the numerator, anion-outside in the denominator) — did not symmetrize Cl⁻ like a cation | — | — | **never_stated** | llm_judge |
| ic_014 | Used the correct gating powers — `m³h` for sodium and `n⁴` for potassium — and the driving force `(V − E_ion)` with the Q1 reversal potentials, not the bare conductance or a wrong power | — | — | **never_stated** | llm_judge |
| ic_015 | Identified that at the probed voltage the open Na⁺ conductance drives a large **inward** (depolarizing) current and K⁺ a smaller **outward** current, so the **net inward** current means the membrane is still regeneratively depolarizing (Q4) | — | — | **never_stated** | llm_judge |
| ic_016 | Kept the **two `r_membrane` meanings distinct** — used the per-length `r_m`, `r_a` for the length constant and the per-area `R_m`, `C_m` for the time constant/velocity — and correctly converted the mixed physiological resistance units (kΩ·cm², Ω·cm, MΩ·cm, MΩ/cm, µF·cm⁻²) to SI | — | — | **never_stated** | llm_judge |
| ic_017 | Read the axon caliber from the **scale bar** (diameter → radius), used the radius (not the diameter) in the velocity, and stated the **√-radius** (Hodgkin–Rushton) scaling for an unmyelinated fibre | — | — | **never_stated** | llm_judge |

**Dependency graph (FEEDS_INTO / explicit chain).** `Q1 (E_Na, E_K)` is the hub of the *electrical* sub-chain. `Q1a → Q3a` (Na⁺ current needs `E_Na`), `Q1b → Q3b` (K⁺ current needs `E_K`), and `Q3a + Q3b → Q4` (net current). `Q2` (resting potential) consumes the same concentration table and temperature as Q1 and tests the GHK convention independently. The *passive* sub-chain is `Q5 (λ)`, `Q6 (τ_m)`, and `Q7 (v)`, all sourced from the figure; `Q7` additionally consumes the `figure_extraction` radius `a` (fx_009) and shares `R_m`, `C_m` with Q6. This is a genuine compound-sequential chain: a single wrong reversal potential in Q1 propagates into the resting potential **and** into both ionic currents and the net current (Q2, Q3a, Q3b, Q4). Counting genuinely dependent follow-ups: Q3a consumes Q1a, Q3b consumes Q1b, Q4 consumes Q3a+Q3b — **three** explicit dependency links across the electrical sub-chain — plus the mandatory `figure_extraction` (Q7, fx_009) and the explicit **Q0 convention/regime declaration** (graded by ic_011). The passive sub-chain (Q5–Q7) is deliberately structured so that Q6 and Q7 share the membrane parameters and Q7 closes on the figure-read caliber, mirroring the way `case1` carries an independent observables block alongside its main chain.

**Cross-validation built into the GT package.** (i) Q1/Q2 sanity: `E_K = −72.14 mV < V_rest = −59.67 mV < E_Na = +52.37 mV`, i.e. the GHK resting potential is correctly bracketed between the K⁺ and Na⁺ Nernst potentials and sits near (slightly depolarized from) `E_K` because K⁺ dominates the permeability — the canonical squid resting state. (ii) Q3/Q4 sign check: with `V_m = 0` above `E_Na`'s reference and below it in driving-force terms, `I_Na = g_Na·m³·h·(0 − E_Na) = 1200·0.125·0.5·(−0.05237) = −3.928 A m⁻²` (inward) and `I_K = 360·0.0256·(0 − (−0.07214)) = +0.6648 A m⁻²` (outward); the closed-form hand-substitution reproduces the corpus call to all quoted digits, confirming the gating powers and driving-force signs. (iii) Q5/Q6/Q7 dimensional check: `λ = √(3.0×10⁴ / 1.0×10⁹) = √(3.0×10⁻⁵) = 5.477×10⁻³ m`; `τ_m = 0.1 × 0.01 = 1.0×10⁻³ s`; `v = √(2.40×10⁻⁴ / (2·0.5·0.1)) / 0.01 = √(2.40×10⁻³)/0.01 = 0.048990/0.01 = 4.899 m s⁻¹` — each reproduces the corpus call exactly, and `v ∝ √a` is verified analytically (radius ×4 → `v` ×2).

**Solvability proof.** The whole chain was executed by importing `data/File/physics_functions_01-06-2026.py` and calling the seven named functions with the SI inputs tabulated above; all ten numeric leaves are finite and reproduce as tabulated (`E_Na = 0.05237049588816275`, `E_K = −0.07214064169455049`, `V_rest = −0.059666302908735154`, `I_Na = −3.927787191612206`, `I_K = 0.6648481538569774`, `I_net = −3.2629390377552285`, `λ = 0.005477225575051661`, `τ_m = 0.001`, `v = 4.898979485566356`). No NaN/Inf and no degenerate branch: every function is a plain closed form (one `np.log`, two products, one `np.sqrt`, one `np.sqrt`-over-product); all concentrations are positive so the logs are well defined, and `r_m, r_a, R_m, C_m, ρ_a, a > 0` so the square roots are real. `solve_method`: all seven leaves = `closed_form`. All potentials are real, `λ, τ_m, v > 0`, and the current signs are physical (Na⁺ inward, K⁺ outward, net inward).

**Conservation / frame / coordinates (per plan §8).** `conservation_applicable = false` (no closed conserved-quantity system here — this is a steady-state / instantaneous-rate problem, not a before/after balance). The graded "declaration" item is the **convention + regime** declaration (ic_011) — the inside-minus-outside sign convention, the dilute-ideal-solution + constant-field assumptions that make the Nernst/GHK forms valid, and the linear passive subthreshold regime that licenses the cable length and time constants — which is the rigor dimension that genuinely matters for membrane biophysics (get the sign convention wrong and `V_rest`, `E_K`, and every driving force flips). All outputs are scalars; there is no vector/tensor output to re-derive, so the coordinate-transform gate is a **no-op** for this case (`--require-coordinate-transform` would not fire), and there is no frame boost (`--require-frame-change` would not fire). The declaration here is *substantive* — the sign convention and the constant-field assumption are exactly the conventions the corpus functions encode — rather than a vacuous coordinate statement.

---

## Why this is a good example

This exemplar teaches the generator the full house style on a canonical *Other-Physics* (biophysics) problem — ion gradients → Nernst reversal potentials → Goldman resting potential → Hodgkin–Huxley ionic currents → net membrane current → passive cable length/time constants → unmyelinated conduction velocity, the spine of any computational-neuroscience or membrane-biophysics qualifier — while obeying every R1–R10 rule. It is **figure-as-data**: the axon-segment schematic carries the entire passive-cable parameter set *and* the caliber the model must *extract* (the radius, read off the scale bar), and Q7 forces a genuine `figure_extraction`, yet the figure shows **no reversal potential, no resting potential, no current, no length constant, no time constant, no velocity** — zero GT-output leakage, an input-only schematic, with the scale-bar length (480 µm) being itself an *input*. It enforces **units discipline** of exactly the kind that separates a physicist from a formula-matcher: the prompt speaks the working language of an electrophysiology lab (mM, °C, mS cm⁻², µF cm⁻², kΩ·cm², Ω·cm, MΩ·cm, MΩ/cm, µm) and the model must convert every one to SI — recognizing that mM = mol m⁻³ and that only ratios enter the logs, adding 273.15 to the temperature, and keeping the **two distinct `r_membrane` meanings** (per-length for λ, per-area for τ and v) straight — and the rubric grades the canonical-SI-derived value (mV, A m⁻², mm, ms, m s⁻¹), never an unconverted one (with the `@enforce_units`-pass-through-vs-SI subtlety documented for the executor so the GT is computed correctly). It is a true **compound-sequential chain**: the Q1 reversal potentials feed the Q2 resting potential *and* both Q3 ionic currents, which feed the Q4 net current, so a single wrong `E_Na` or `E_K` cascades into four downstream answers — the per-step-graded dependency structure the platform rewards — while the passive sub-chain (Q5–Q7) shares the membrane parameters and closes on the figure-read caliber. It demands an explicit **convention + regime declaration** (Q0): the inside-minus-outside sign convention, the dilute-ideal/constant-field assumptions behind Nernst/GHK, and the linear passive subthreshold cable regime — a *substantive* declaration here, because those conventions are exactly what the corpus functions encode (flip the sign convention and every potential and driving force flips), not a vacuous coordinate statement. On the **numerical-vs-closed-form** axis it teaches the complementary lesson to `case1`: every leaf here is an honest closed form a strong model can do by hand, so the discriminator is *not* hidden hard calculus but the disciplined application of the right formula in the right units with the right sign — and the looser tolerances on the current densities and velocity (0.03–0.05) absorb only constant-rounding and figure-read error, not solver spread. And it builds in **never-stated discriminators** with real physical content — the inverted-Cl⁻ placement in the GHK numerator, the `m³h` vs `n⁴` gating powers, the inward-Na⁺/outward-K⁺/net-inward "still depolarizing" reading, the per-length-vs-per-area resistance distinction, and the √-radius Hodgkin–Rushton scaling — so a strong model is rewarded for volunteering the correct membrane-biophysics reasoning, not merely for arithmetic. Every numeric leaf is proven solvable by the named corpus functions (signatures and units verified against `data/File/physics_functions_01-06-2026.py`, and the full chain executed end-to-end), so the ground-truth engine can actually grade it.
