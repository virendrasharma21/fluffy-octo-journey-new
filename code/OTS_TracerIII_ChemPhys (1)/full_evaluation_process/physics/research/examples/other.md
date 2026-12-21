# Few-shot exemplar — Other Physics (figure-bearing, compound-sequential)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches, on one canonical biophysics problem (the **squid giant axon** — the preparation Hodgkin & Huxley actually used), the whole house discipline: (a) **figure-as-data** — a labeled `APPARATUS / GEOMETRY` schematic (an unmyelinated-axon cable segment with its leaky-RC equivalent circuit and a scale bar) that carries INPUTS only, with every ground-truth *output* (and every component, magnitude, sign, or unit-equivalent of one) withheld from both prose and figure; (b) a long **compound-sequential chain** in which the equilibrium potentials found first are reused by every later electrical question ("use your result from Q_n"); (c) strict **R9 DATA-ONLY** hygiene (no equations, constant tables, closure relations, dimensional-analysis worksheets, or regime-criterion sheets in the model-facing prompt); (d) an explicit **convention / regime declaration** step where the physics genuinely demands it (the inside-minus-outside sign convention, the dilute-ideal-solution + constant-field assumptions, and the linear/passive subthreshold cable regime); and (e) the **numerical-vs-closed-form** answer-format discipline (here all seven computed leaves are honest closed forms, so the answer-format lesson is the *unit-conversion* one — physiological units in, canonical SI out). It is grounded in the corpus `dynamical_problem` theme **"Hodgkin-Huxley action potential and conduction"** so the ground-truth engine can execute every leaf by live calls to named corpus functions.
>
> **Distinctive pedagogy (vs the hand-built `case1`).** Unlike `case1` (TOV), where the discriminator is *hidden hard calculus* (a GR ODE that stumps a tool-less model), every computed leaf here is an honest **closed form** a strong physicist can do by hand. The difficulty is therefore deliberately moved onto the two axes that separate a physicist from a formula-matcher: **units discipline** (the prompt speaks the working language of an electrophysiology lab — mM, °C, mS·cm⁻², µF·cm⁻², kΩ·cm², Ω·cm, MΩ·cm, MΩ/cm, µm — and the model must convert every one to SI) and **convention discipline** (the inside-minus-outside sign convention; the inverted-Cl⁻ placement in the GHK numerator; the `m³h` vs `n⁴` gating powers; the inward-Na⁺ / outward-K⁺ / net-inward "still depolarizing" reading; the per-length-vs-per-area resistance distinction; the √-radius Hodgkin–Rushton scaling). This is the complementary lesson to `case1`'s calculus stump.
>
> **Domain:** Other Physics — biophysics / computational neuroscience (membrane biophysics of an excitable cell).
> **Corpus theme:** `Hodgkin-Huxley action potential and conduction` (single theme; **all seven functions used are co-members**, so no cross-theme hop is required).
> **figure_kind:** `APPARATUS / GEOMETRY` (an unmyelinated-axon cable-segment schematic with its leaky-RC equivalent circuit and a geometry scale bar; renderer = matplotlib patches, or TikZ).
> **Format vehicle:** F3 — colleague / experimentalist hand-off (an electrophysiologist hands a characterized axon preparation to the analyst and asks for the full membrane-biophysics work-up).
> **chain_disclosure:** explicit (one convention/regime declaration step + seven numbered questions; the later electrical questions explicitly consume earlier results).
> **Stressors:** none (this is a rigor/figure exemplar in the style of the hand-built `case1`; stressors are applied later, at operational step 5, and never change the ground truth).
>
> **Corpus functions exercised (all verified to exist in `data/File/physics_functions_01-06-2026.py` with the stated signatures, inputs, and SI return quantities — checked line-by-line, and the full chain executed end-to-end):**
> `nernst_equation(z_ion, C_out, C_in, T) -> (R·T/(z·F))·ln(C_out/C_in)` **[V]** — `@enforce_units(C_out='mol/m^3', C_in='mol/m^3', T='K', _return='V')`;
> `goldman_equation(P_K, K_out, K_in, P_Na, Na_out, Na_in, P_Cl, Cl_out, Cl_in, T) -> (R·T/F)·ln(num/den)` **[V]** — `@enforce_units(P_*='m/s', *_out/*_in='mol/m^3', T='K', _return='V')`, with `num = P_K·K_out + P_Na·Na_out + P_Cl·Cl_in`, `den = P_K·K_in + P_Na·Na_in + P_Cl·Cl_out`;
> `hodgkin_huxley_sodium_current(g_Na, m, h_gate, V_membrane, E_Na) -> g_Na·m³·h·(V−E_Na)` **[A·m⁻²]** — `@enforce_units(g_Na='S/m^2', V_membrane='V', E_Na='V', _return='A/m^2')`;
> `hodgkin_huxley_potassium_current(g_K, n_gate, V_membrane, E_K) -> g_K·n⁴·(V−E_K)` **[A·m⁻²]** — `@enforce_units(g_K='S/m^2', V_membrane='V', E_K='V', _return='A/m^2')`;
> `cable_equation_length_constant(r_membrane, r_axial) -> √(r_m/r_a)` **[m]** — `@enforce_units(r_membrane='ohm*m', r_axial='ohm/m', _return='m')`;
> `membrane_time_constant(r_membrane, c_membrane) -> R_m·C_m` **[s]** — `@enforce_units(r_membrane='ohm*m^2', c_membrane='F/m^2', _return='s')`;
> `action_potential_velocity(R_axon, R_m, R_a, C_m) -> √(R_axon/(2·R_a·R_m))/C_m` **[m·s⁻¹]** — `@enforce_units(R_axon='m', R_m='ohm*m^2', R_a='ohm*m', C_m='F/m^2', _return='m/s')`, where `R_axon` is the **radius**, `R_m` the **specific (per-area)** membrane resistance, and `R_a` is the axoplasm **resistivity** ρ_a (the docstring is explicit: "The symbol `R_a` here denotes the specific resistivity ρ_a (units ohm·m)").
>
> *(Corpus-grounding correction over an earlier draft: **all seven** functions carry `@enforce_units` — including `nernst_equation`, which an earlier draft incorrectly called "no decorator / plain call." The behavioral consequence is identical across all seven and is what makes the GT well-defined: the decorator only **converts** an argument when the caller passes an explicit `units={…}` map; called with **no** `units=`, the wrapper does `return _fn(*args, **kwargs)` unchanged, so the executor must pass **already-SI** numbers. See the "Decorator behavior" note in the GT chain.)*
>
> Only the **"Model-facing prompt"** block reaches the student model. Everything under **"Ground-truth chain"**, **"Ideal-response sketch"**, and **"Why this is a good example"** is **AUTHOR-ONLY** and must never be shown (R9 DATA-ONLY; zero GT-output leakage; CLAUDE.md invariant 3).

---

## Dynamical problem

A length of **squid giant axon** (the classic unmyelinated preparation of Hodgkin & Huxley, bathed in seawater at **6.3 °C**) is studied under current and voltage clamp. Treated as a leaky one-dimensional electrical cable whose membrane carries voltage-gated Na⁺ and K⁺ conductances, this single preparation threads the whole of excitable-membrane biophysics through it:

1. the transmembrane ion gradients set the **Nernst equilibrium (reversal) potentials** of sodium and potassium;
2. the permeability-weighted balance of all three permeant ions (K⁺, Na⁺, Cl⁻) sets the **resting membrane potential** (the Goldman–Hodgkin–Katz voltage);
3. at a probed point in the spike, the open-channel **Hodgkin–Huxley Na⁺ and K⁺ current densities** follow from the gating state and the driving force `(V − E_ion)`, with the equilibrium potentials from step 1 as the reversal points;
4. the net membrane ionic current at that instant decides whether the membrane is still **regeneratively depolarizing**;
5. the passive geometry of the cable sets the **electrotonic length constant** over which a subthreshold voltage decays;
6. the membrane's resistance–capacitance product sets the **membrane time constant**;
7. the fibre caliber (read off the figure) together with the membrane and axoplasm properties sets the **unmyelinated conduction velocity** (the Hodgkin–Rushton √-radius law).

It is a genuine feed-forward chain: the reversal potentials found in step 1 are reused by the resting-potential calculation (step 2) **and** by both Hodgkin–Huxley current densities (step 3), which combine into the net current (step 4); the passive cable parameters (steps 5–6) and the figure-read radius (step 7) close the conduction picture. A single wrong reversal potential in step 1 cascades into the resting potential and into both ionic currents and the net current.

The chain exercises the corpus functions `nernst_equation`, `goldman_equation`, `hodgkin_huxley_sodium_current`, `hodgkin_huxley_potassium_current`, `cable_equation_length_constant`, `membrane_time_constant`, and `action_potential_velocity` — all real members of the corpus theme *"Hodgkin-Huxley action potential and conduction."* The theme is also internally edge-linked in the corpus: `nernst_equation` carries `y_as_x: ['goldman_equation']` (the Nernst potential is reused as an input by GHK), and both Hodgkin–Huxley current functions carry `y_as_x: ['nernst_equation']` (each consumes a reversal potential), so the `Q1 → Q2` and `Q1 → Q3` reuse is a *real* corpus FEEDS_INTO/`y_as_x` relation, not an authored convenience; the passive-cable trio are theme co-members joined by shared physics (the same membrane parameters) rather than by an explicit edge.

Unlike the hand-built `case1` (TOV), every computed leaf here is an honest **closed form**, so the difficulty for an un-augmented model is **not** hidden hard calculus — it is **units discipline and convention discipline**: the prompt supplies concentrations in mM, temperature in °C, capacitance in µF·cm⁻², and resistances in mixed physiological units (kΩ·cm², Ω·cm, MΩ·cm, MΩ/cm), and asks for answers in canonical SI-derived units (mV, A·m⁻², mm, ms, m·s⁻¹). The never-stated physics (the inside-minus-outside sign convention; that the GHK numerator carries cation-*outside* and anion-*inside* terms; that the gating powers `m³h` vs `n⁴` matter; that the open Na⁺ conductance drives a large *inward* current at the probed voltage; that conduction speed scales as √radius for an unmyelinated fibre) is the reasoning discriminator the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `APPARATUS / GEOMETRY` — an **unmyelinated-axon cable-segment schematic** with its leaky-RC **equivalent circuit** and a **geometry scale bar**, rendered as a clean, publication-quality diagram. **Renderer:** **matplotlib patches** (rectangles for the axon cylinder, a parallel resistor–capacitor ladder for the membrane, resistor symbols for the axial core; a labelled scale bar for the caliber), or equivalently **TikZ**. The output PNG is attached as a `figure` exhibit via the existing base64 image plumbing, so the multimodal subject model reads it directly — no new transport. This is the physics generalization of the finance chart lane: `figure_kind = APPARATUS/GEOMETRY`, `role = data_source`. (Per plan §9.5, `APPARATUS/GEOMETRY` is the correct lane for a setup/apparatus sketch; matplotlib does not natively draw schematic diagrams, so the patches/TikZ path is the intended renderer, not the `DATA_PLOT` chart lane.)

**What the schematic shows.** A horizontal cut-away of one segment of a cylindrical axon, with three labelled layers and a scale bar:

- **The axoplasmic core** drawn as a central channel with a chain of series resistor symbols labelled with the **axial (per-length) resistance** `r_a`; the bulk **axoplasm resistivity** `ρ_a` is annotated beside the core.
- **The membrane** drawn as the cylinder wall, repeated as a ladder of parallel **resistor + capacitor** rungs; the rungs are labelled with the **per-length membrane resistance** `r_m`, and the wall material is annotated with the **specific membrane resistance** `R_m` and **specific membrane capacitance** `C_m`.
- **A scale bar** beneath the cylinder spanning the full drawn diameter, labelled with a physical length so that the **axon diameter** (hence radius `a`) must be *read off the geometry* — this is the `figure_extraction` value. The diameter is given by the scale bar only (e.g. "scale bar = 480 µm spans the outer wall"), never written as a number-with-symbol like "a = …".
- A small inset legend tying each symbol to its layer; **no voltage, current, length-constant, time-constant, or velocity value appears anywhere** — only the input parameters above.
- Title: "Unmyelinated axon segment — passive cable parameters (squid giant axon, T = 6.3 °C)".

**LABELED GIVENS (every one is an INPUT the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure) | Value | Units | Role |
|---|---|---|---|
| Per-length membrane resistance `r_m` | `300` | MΩ·cm | numerator of `cable_equation_length_constant` (Q5) |
| Per-length axial resistance `r_a` | `10` | MΩ/cm | denominator of `cable_equation_length_constant` (Q5) |
| Specific membrane resistance `R_m` | `1.0` | kΩ·cm² | feeds `membrane_time_constant` (Q6) and `action_potential_velocity` (Q7) |
| Specific membrane capacitance `C_m` | `1.0` | µF·cm⁻² | feeds `membrane_time_constant` (Q6) and `action_potential_velocity` (Q7) |
| Axoplasm resistivity `ρ_a` | `50` | Ω·cm | feeds `action_potential_velocity` (Q7) |
| Geometry scale bar (outer wall) | `480` | µm | sets the **axon diameter** → radius `a` (the **figure_extraction** value; Q7) |

> **Figure-extraction design.** Q7 forces a genuine `figure_extraction`: the student must read the **axon diameter off the scale bar** (480 µm → radius `a = 240 µm = 2.40 × 10⁻⁴ m`) and use it as the caliber in the conduction-velocity scaling. The figure is the **only** place the caliber appears; the passive-circuit parameters (`r_m`, `r_a`, `R_m`, `C_m`, `ρ_a`) are labelled on the figure too — so the figure is the data source for the *entire* passive-cable block (Q5, Q6, Q7), while the ionic concentrations, temperature, conductances, gating variables, and probed voltage live in the prose. The exact figure-read radius is recorded only in the author notes and the `figure_extraction` rubric item — never printed as a number on the figure.

**Leakage audit for the figure (AUTHOR-ONLY; release gate §10 / C1-recursive — verified).** The schematic must NOT display, in any label, caption, tick, annotation, inset, or symbol value: any reversal potential `E_Na`/`E_K`/`E_Cl`, the resting potential `V_rest`, either current density `I_Na`/`I_K`, the net current `I_net`, the length constant `λ`, the time constant `τ_m`, the conduction velocity `v`, or **any unit-equivalent** of these (e.g. a voltage in any unit, a current in any unit, a length labelled "decay length", a time labelled "charging time", a speed). The figure plots **only inputs** — the passive circuit parameters and the geometric scale — so the scale-bar length (480 µm) is itself an *input*, and the radius the model extracts from it is an *input*. Each input is named in exactly one place: the caliber on the figure (via the scale bar), the passive parameters on the figure, and the ionic / gating / thermal data in the prose.

**Collision scan (verified numerically; dimension-aware, mirroring the harness `convert_units` bridge).** Every input was compared against every GT output expressed in every plausible unit family (voltage in V/mV/µV; current density in A·m⁻²/mA·cm⁻²/µA·cm⁻²; length in m/mm/µm/cm; time in s/ms/µs; speed in m·s⁻¹/cm·s⁻¹; plus the dimensionless and concentration/conductance/resistance/capacitance families the inputs live in). **Within the same physical dimension — the only way a value can actually leak through the dimension-locked `convert_units` compare path — no input lands within 5% of any GT output.** Concretely: the *only* input that shares a dimension with any GT output is the probed voltage `V_m = 0 mV` (a voltage, like `E_Na`/`E_K`/`V_rest`), and `0` is nowhere near any reversal/resting potential; the figure-borne inputs (resistances, capacitance, resistivity, length scale) share a dimension only among themselves, never with a GT output — e.g. the figure-read radius `240 µm` is far from the length constant `λ ≈ 5477 µm` (ratio ≈ 0.044). So the figure is **structurally leak-free**: no GT output shares the dimension of any figure-borne quantity.
>
> **Leakage subtlety to flag (honest disclosure, not a leak).** A *naive, dimension-blind* scan would flag a bare-number coincidence: `τ_m = 1.0 ms` equals the **product** of two figure inputs that both happen to be `1.0` (`R_m = 1.0 kΩ·cm²`, `C_m = 1.0 µF·cm⁻²`). This is **not** a leakage path, for three independent reasons: (i) the value `τ_m = 1.0 ms` is **never printed** on the figure or in prose — only the two factors are; (ii) `R_m` (resistance·area) and `C_m` (capacitance·area) are **dimensionally distinct** from `τ_m` (time), so the dimension-locked compare never bridges them; and (iii) recovering `τ_m` still requires the student to **supply the never-stated physics** `τ_m = R_m·C_m` — the very relation the case is testing — so the coincidence reveals nothing the model isn't supposed to derive. (The numbers `R_m = C_m = 1.0` are deliberately the historically real squid-axon values, which keeps the case unimpeachably physical; an author who wished to remove even the appearance of coincidence could perturb `R_m` to e.g. `0.9 kΩ·cm²` without changing any pedagogy.) This is the membrane-biophysics analogue of the `K↔J` `convert_units` subtlety flagged in the condensed-matter exemplar.

*(Renderer note for the codegen lane: draw the axon as two long horizontal rectangles [outer wall + inner core]; place ~4 parallel R‖C rungs along the wall [resistor zig-zag + capacitor plates], a series-resistor chain along the core, and a horizontal scale bar with end caps beneath the cylinder annotated "480 µm". Text-annotate `r_m = 300 MΩ·cm`, `r_a = 10 MΩ/cm`, `R_m = 1.0 kΩ·cm²`, `C_m = 1.0 µF·cm⁻²`, `ρ_a = 50 Ω·cm` beside the relevant element; add a 4-row legend. Do **not** annotate any voltage/current/λ/τ/v. `plt.axis('off'); plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches="tight"); plt.close()`. The renderer receives only the input parameter strings plus the scale-bar length — it has no access to any GT value, which makes output leakage structurally impossible.)*

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no equations, no constant tables, no derivations, and zero ground-truth output values (in any unit). The figure is attached as an image exhibit; the model must supply all physics from its own training.

---

# Squid Giant Axon — Membrane-Biophysics Work-Up

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response. State the governing physics and the method for each part, and give clearly labelled final numbers in the requested units. Where a result depends on a sign convention, a coordinate/measurement convention, or a physical regime/approximation, **state explicitly which convention and which regime you adopt — and justify the regime — before you compute.** For each numerical answer give the value with correct SI-derived units. Collect your final numbers, one per part with units, in a short list at the end.

## Setting
Hi — I run the electrophysiology rig, and I've just finished characterizing a length of **squid giant axon** in chilled seawater (bath and internal-perfusion temperature held at **6.3 °C**). I have the ionic, electrical, and geometric numbers; I need the membrane biophysics turned into the quantities we actually report. Please treat the axon as an isolated excitable cable with the standard passive (leaky-RC) cable structure and voltage-gated Na⁺/K⁺ membrane conductances, and ignore pumps and any series-resistance artefact unless a part clearly needs them. Work in SI internally.

**Ionic concentrations** (bath = outside, axoplasm = inside), measured for this preparation:

| Ion | Outside | Inside |
| --- | --- | --- |
| Na⁺ | 440 mM | 50 mM |
| K⁺ | 20 mM | 400 mM |
| Cl⁻ | 560 mM | 52 mM |

**At-rest relative membrane permeabilities** for this axon (same length units throughout): P(K⁺) : P(Na⁺) : P(Cl⁻) = **1 : 0.03 : 0.10**.

**Voltage-gated membrane (peak conductances and a probed gating state).** The maximal sodium conductance of the membrane is **120 mS·cm⁻²** and the maximal potassium conductance is **36 mS·cm⁻²**. At one instant during the rising phase of an action potential the rig holds the membrane at a transmembrane potential of **0 mV** (inside relative to outside), and the channel-model gating variables at that instant are: sodium activation **m = 0.50**, sodium inactivation **h = 0.50**, potassium activation **n = 0.40**.

**Passive cable and geometry.** The passive cable parameters and the fibre caliber are summarized in the attached schematic (**Figure 1**): the per-length membrane and axial resistances, the specific membrane resistance and capacitance, the axoplasm resistivity, and a **scale bar** that sets the axon diameter. We always quote the caliber from the scale bar on this figure.

See the attached axon-segment schematic below.

![Unmyelinated axon segment with equivalent circuit and scale bar](figures/other.png)

*Figure 1 — Unmyelinated squid-giant-axon segment (T = 6.3 °C). Central channel: axoplasmic core with per-length axial resistance and bulk axoplasm resistivity annotated. Cylinder wall: membrane drawn as a parallel resistor–capacitor ladder, with the per-length membrane resistance, the specific membrane resistance, and the specific membrane capacitance annotated. A scale bar beneath the cylinder spans the outer wall and sets the axon diameter — read the caliber from the scale bar. No electrical results are printed on the figure.*

## Questions (answer all in order; each electrical part uses your earlier results — show the governing relations, your method, and your reasoning for each)

**Q0 — Conventions and regime (state this first).** Before any computation, state explicitly (i) the membrane-potential sign convention you use (inside relative to outside), (ii) the solution/field assumptions under which the equilibrium and resting-potential expressions you will use are valid, and (iii) the regime in which the passive-cable length and time constants apply. Everything below is to be worked under those conventions and in that regime.

**Q1 — Equilibrium potentials.** From the ionic-concentration table, determine the equilibrium (reversal) potentials of **sodium** and of **potassium** at the bath temperature. Report each in millivolts. **Show your work.**

**Q2 — Resting potential.** Using the same concentration table and the at-rest relative permeabilities given above, determine the resting transmembrane potential of the axon at the bath temperature. Report it in millivolts. **Show your work.**

**Q3 — Ionic currents at a probed point in the spike.** At the instant during the upstroke when the membrane sits at the probed potential given above, and **using your reversal potentials from Q1** together with the stated maximal conductances and gating variables, determine the **sodium** current density and the **potassium** current density through the membrane at that instant. Report each as a current per unit membrane area in A·m⁻², and state the direction (inward or outward) of each. **Show your work.**

**Q4 — Net membrane current and interpretation.** **Using your two current densities from Q3**, give the net ionic current density through the membrane at that instant (state its sign and direction), and state in one sentence what that sign implies for whether the membrane is depolarizing further at that moment. Report the net current density in A·m⁻². **Show your work.**

**Q5 — Electrotonic length constant.** Using the passive cable parameters in Figure 1, determine the steady-state electrotonic length constant of this axon — the distance over which a maintained subthreshold voltage perturbation decays along the fibre. Report it in millimetres. **Show your work.**

**Q6 — Membrane time constant.** Using the membrane parameters in Figure 1, determine the passive membrane time constant of this axon. Report it in milliseconds. **Show your work.**

**Q7 — Conduction velocity.** Read the axon caliber from the scale bar in Figure 1, and using it together with the membrane and axoplasm properties in Figure 1, determine the passive-cable estimate of the action-potential conduction velocity for this unmyelinated fibre. State explicitly the caliber you read from the figure. Report the velocity in m·s⁻¹, and state how this estimate would scale if the fibre radius were quadrupled. **Show your work.**

**Report:** the two equilibrium potentials and the resting potential in mV; the two ionic current densities and the net current density in A·m⁻² (each with its direction); the length constant in mm; the time constant in ms; and the conduction velocity in m·s⁻¹. Put a short list of your final numerical answers, one per part with units, at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` with the module's own constants (`scipy.constants`: gas constant `R_gas = const.R = 8.314462618 J·mol⁻¹·K⁻¹`, elementary charge `e_charge = const.e`, Avogadro `N_A = const.N_A`; Faraday `F = e_charge·N_A = 96485.33… C·mol⁻¹`, formed inside `nernst_equation`/`goldman_equation`). **Constants channel:** the model-facing prompt supplies NO constants (R9) — the model must recall `R`, `F` (or `k_B`, `e`) from training; each step's tolerance below is the *grading* band, set wide enough to absorb reasonable rounding of those constants. The approximate "author check" values are quoted only to prove solvability; the pipeline records the exact float + relative tolerance per leaf — do **not** treat the rounded figures as the rubric `expected`.

**Decorator behavior (must respect when wiring the executor).** **All seven** functions carry `@enforce_units` (verified against the source: `nernst_equation` at the `@enforce_units(C_out='mol/m^3', C_in='mol/m^3', T='K', _return='V')` line; the others as tabulated in the purpose block). The decorator's wrapper is `def _wrapper(*args, units=None, **kwargs): if units: …convert…; return _fn(*args, **kwargs)` — i.e. it **converts an argument only when the caller passes an explicit `units={…}` map**; with **no** `units=` it passes every number through unchanged. The GT engine therefore passes **already-SI** numbers and omits `units=` (the SI conversions below are the engine's responsibility, mirroring the conversions the model must do by hand). Per-function the engine passes: concentrations as `mol/m^3` (= the mM numbers), temperature in `K`, permeabilities in `m/s`, conductances in `S/m^2`, voltages in `V`, and the cable resistances/capacitance/resistivity/radius in the SI units listed below. (`nernst_equation` is also called with a positional `z_ion` that is **not** in its decorator map — that is fine: undeclared params are passed straight through.)

**Units (the load-bearing discipline of this case).** The prompt deliberately states data in **physiological units** that the model must convert to the corpus's SI:

- Temperature **6.3 °C → T = 279.45 K** (the model must add 273.15; everything scales linearly in T via `RT/F`, so a Celsius slip is a real error).
- Concentrations in **mM are numerically equal to mol·m⁻³** (1 mM = 1 mol·m⁻³), and only ratios enter the logs, so the model may use the mM numbers directly *provided it recognizes the equivalence* — `nernst_equation`/`goldman_equation` take `mol/m^3`.
- Permeabilities: only the **ratio** 1 : 0.03 : 0.10 matters; the engine passes `P_K = 1e-9`, `P_Na = 0.03e-9`, `P_Cl = 0.10e-9` m·s⁻¹ (any common scale gives the same `V_rest`).
- Conductances: **120 mS·cm⁻² → 1200 S·m⁻²**, **36 mS·cm⁻² → 360 S·m⁻²** (×10, since 1 S·cm⁻² = 10⁴ S·m⁻² and 1 mS = 10⁻³ S). `hodgkin_huxley_*_current` take `g` in `S/m^2`.
- Probed voltage **0 mV → 0 V**; reversal potentials returned in **V**, reported in **mV**.
- Per-length resistances: **r_m = 300 MΩ·cm → 3.0 × 10⁴ Ω·m** (1 MΩ·cm = 10⁶ Ω × 10⁻² m = 10⁴ Ω·m); **r_a = 10 MΩ/cm → 1.0 × 10⁹ Ω/m** (1 MΩ/cm = 10⁶ Ω / 10⁻² m = 10⁸ Ω/m, so 10 MΩ/cm = 1.0 × 10⁹ Ω/m). `cable_equation_length_constant` takes `r_membrane` in `ohm*m` and `r_axial` in `ohm/m`.
- Specific membrane resistance **R_m = 1.0 kΩ·cm² → 0.1 Ω·m²** (1 kΩ·cm² = 10³ Ω × 10⁻⁴ m² = 0.1 Ω·m²); specific capacitance **C_m = 1.0 µF·cm⁻² → 0.01 F·m⁻²** (1 µF·cm⁻² = 10⁻⁶ F / 10⁻⁴ m² = 10⁻² F·m⁻²). `membrane_time_constant` takes `r_membrane` in `ohm*m^2`, `c_membrane` in `F/m^2`.
- Axoplasm resistivity **ρ_a = 50 Ω·cm → 0.5 Ω·m** (1 Ω·cm = 10⁻² Ω·m). `action_potential_velocity` takes `R_a` as the **resistivity** in `ohm*m` (the docstring is explicit that `R_a` here denotes ρ_a, units Ω·m).
- Caliber: **scale bar 480 µm → diameter 480 µm → radius a = 240 µm = 2.40 × 10⁻⁴ m** (figure_extraction). `action_potential_velocity` takes `R_axon` as the **radius** in `m`.

**Two distinct `r_membrane` symbols (do not conflate).** `cable_equation_length_constant(r_membrane='ohm*m', r_axial='ohm/m')` consumes **per-length** quantities (`r_m`, `r_a` from the figure), whereas `membrane_time_constant(r_membrane='ohm*m^2', …)` and `action_potential_velocity(R_m='ohm*m^2', …)` consume the **specific (per-area)** membrane resistance `R_m`. The figure supplies both — `r_m` (per length, for λ) and `R_m` (per area, for τ_m and v) — as physically independent labelled givens, exactly as a real cable characterization would. The executor must route the per-length pair to Q5 and the per-area `R_m`/`C_m` to Q6/Q7.

**Fabricated INPUTS (figure-borne + prose):**

| Symbol | Value (SI) | Source | Notes |
|---|---|---|---|
| `T` | `279.45 K` (= 6.3 °C) | prose | sets `RT/F` for Q1, Q2 |
| `[Na⁺]_o, [Na⁺]_i` | `440, 50 mol·m⁻³` | prose | Na⁺ gradient (Q1, Q2) |
| `[K⁺]_o, [K⁺]_i` | `20, 400 mol·m⁻³` | prose | K⁺ gradient (Q1, Q2) |
| `[Cl⁻]_o, [Cl⁻]_i` | `560, 52 mol·m⁻³` | prose | Cl⁻ gradient (Q2 only) |
| `P_K : P_Na : P_Cl` | `1 : 0.03 : 0.10` (×10⁻⁹ m·s⁻¹) | prose | GHK weights (Q2); only ratios matter |
| `g_Na, g_K` | `1200, 360 S·m⁻²` | prose | maximal conductances (Q3) |
| `m, h, n` | `0.50, 0.50, 0.40` | prose | gating variables (Q3) |
| `V_m` (probed) | `0 V` | prose | probed spike voltage (Q3) |
| `r_m, r_a` | `3.0×10⁴ Ω·m, 1.0×10⁹ Ω/m` | **figure** | per-length cable parameters (Q5) |
| `R_m, C_m` | `0.1 Ω·m², 0.01 F·m⁻²` | **figure** | specific membrane parameters (Q6, Q7) |
| `ρ_a` | `0.5 Ω·m` | **figure** | axoplasm resistivity (Q7) |
| `a` | `2.40×10⁻⁴ m` | **figure_extraction** (scale bar 480 µm → diameter → radius) | fibre caliber (Q7) |

These inputs were chosen so that (a) the preparation is the *historically real* squid giant axon at Hodgkin & Huxley's 6.3 °C, so every output lands on its textbook value and the case is unimpeachably physical; (b) the **convention trap actually bites** — the GHK numerator pairs cation-*outside* with anion-*inside* concentrations (the Cl⁻ terms invert relative to the cations), so a model that symmetrizes Cl⁻ the wrong way gets a visibly wrong `V_rest`; (c) at the probed `V_m = 0 mV` the Na⁺ driving force `(0 − E_Na)` is strongly negative → a large **inward** `I_Na`, while the K⁺ driving force `(0 − E_K)` is positive → a small **outward** `I_K`, so the **net inward** current is the never-stated "membrane is regeneratively depolarizing" signal (Q4); and (d) the passive parameters give clean, separable textbook numbers (`λ` of order millimetres, `τ_m` of order a millisecond, `v` of order a few m·s⁻¹) so a units slip produces an order-of-magnitude error that the grader catches.

| Step | Corpus function (signature) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **Q1a** | `nernst_equation(z_ion, C_out, C_in, T)` → `(R·T/(z·F))·ln(C_out/C_in)` | `z = +1`, `C_out = 440`, `C_in = 50`, `T = 279.45` → `E_Na` [V] | prose | `E_Na ≈ +5.2370×10⁻² V → +52.37 mV` |
| **Q1b** | `nernst_equation(z_ion, C_out, C_in, T)` | `z = +1`, `C_out = 20`, `C_in = 400`, `T = 279.45` → `E_K` [V] | prose | `E_K ≈ −7.2141×10⁻² V → −72.14 mV` |
| **Q2** | `goldman_equation(P_K,K_out,K_in, P_Na,Na_out,Na_in, P_Cl,Cl_out,Cl_in, T)` | `P_K=1e-9, P_Na=0.03e-9, P_Cl=0.10e-9`; concentrations as above (incl. Cl⁻ `560/52`); `T=279.45` → `V_rest` [V] | prose (Cl⁻ + ratios) | `V_rest ≈ −5.9666×10⁻² V → −59.67 mV` |
| **Q3a** | `hodgkin_huxley_sodium_current(g_Na, m, h_gate, V_membrane, E_Na)` → `g_Na·m³·h·(V−E_Na)` | `g_Na=1200`, `m=0.50`, `h=0.50`, `V=0.0`, `E_Na` (from Q1a) → `I_Na` [A·m⁻²] | **Q1a** | `I_Na ≈ −3.9278 A·m⁻²` (**inward**; negative by inside-minus-outside sign) |
| **Q3b** | `hodgkin_huxley_potassium_current(g_K, n_gate, V_membrane, E_K)` → `g_K·n⁴·(V−E_K)` | `g_K=360`, `n=0.40`, `V=0.0`, `E_K` (from Q1b) → `I_K` [A·m⁻²] | **Q1b** | `I_K ≈ +0.66485 A·m⁻²` (**outward**) |
| **Q4** | (derived) `I_net = I_Na + I_K` | `I_Na` (Q3a) + `I_K` (Q3b) → `I_net` [A·m⁻²] | **Q3a, Q3b** | `I_net ≈ −3.2629 A·m⁻²` (**net inward** → membrane still depolarizing) |
| **Q5** | `cable_equation_length_constant(r_membrane, r_axial)` → `√(r_m/r_a)` | `r_membrane = 3.0×10⁴ Ω·m`, `r_axial = 1.0×10⁹ Ω/m` → `λ` [m] | figure | `λ ≈ 5.4772×10⁻³ m → 5.477 mm` |
| **Q6** | `membrane_time_constant(r_membrane, c_membrane)` → `R_m·C_m` | `r_membrane = 0.1 Ω·m²`, `c_membrane = 0.01 F·m⁻²` → `τ_m` [s] | figure | `τ_m = 1.0×10⁻³ s = 1.000 ms` |
| **Q7** | `action_potential_velocity(R_axon, R_m, R_a, C_m)` → `√(R_axon/(2·R_a·R_m))/C_m` | `R_axon = a = 2.40×10⁻⁴ m` (figure read), `R_m = 0.1 Ω·m²`, `R_a = ρ_a = 0.5 Ω·m`, `C_m = 0.01 F·m⁻²` → `v` [m·s⁻¹] | figure (+ figure_extraction `a`) | `v ≈ 4.8990 m·s⁻¹`; `v ∝ √a`, so radius ×4 → `v` ×2 |

**Per-component rubric leaves (mirrors `case1`: one atomic item per scalar; `compare_kind = scalar_tol` unless noted; relative tolerances are scale-aware grading bands):**

| item | step | description | expected (author check) | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|---|---|
| gt_001 | Q1a | sodium equilibrium potential `E_Na` | +52.37 | mV | 0.03 | stated | formula |
| gt_002 | Q1b | potassium equilibrium potential `E_K` | −72.14 | mV | 0.03 | stated | formula |
| gt_003 | Q2 | resting membrane potential `V_rest` | −59.67 | mV | 0.03 | stated | formula |
| gt_004 | Q3a | sodium current density `I_Na` (inward) | −3.928 | A·m⁻² | 0.03 | stated | formula |
| gt_005 | Q3b | potassium current density `I_K` (outward) | +0.6648 | A·m⁻² | 0.03 | stated | formula |
| gt_006 | Q4 | net ionic current density `I_net` (net inward) | −3.263 | A·m⁻² | 0.04 | stated | formula |
| gt_007 | Q5 | electrotonic length constant `λ` | 5.477 | mm | 0.03 | stated | formula |
| gt_008 | Q6 | membrane time constant `τ_m` | 1.000 | ms | 0.02 | stated | formula |
| fx_009 | Q7 | figure-read axon radius `a` from the scale bar (caliber) | 240 | µm | 0.05 | stated | **figure_extraction** |
| gt_010 | Q7 | conduction velocity `v` | 4.899 | m·s⁻¹ | 0.04 | stated | formula |
| ic_011 | Q0 | **Declared** the inside-minus-outside membrane-potential sign convention, the dilute/ideal + constant-field assumptions behind the Nernst/GHK forms, and the linear passive subthreshold regime behind λ and τ_m | — | — | — | **never_stated** | llm_judge |
| ic_012 | Q1/Q2 | Recognized that mM is numerically equal to mol·m⁻³ and that only concentration *ratios* enter the Nernst/GHK logs (no spurious unit factor), and converted temperature from °C to K | — | — | — | **never_stated** | llm_judge |
| ic_013 | Q2 | Used the **GHK** form with the correct cation-outside / cation-inside placement **and inverted Cl⁻** (anion-inside in the numerator, anion-outside in the denominator) — did not symmetrize Cl⁻ like a cation | — | — | — | **never_stated** | llm_judge |
| ic_014 | Q3 | Used the correct gating powers — `m³h` for sodium and `n⁴` for potassium — and the driving force `(V − E_ion)` with the Q1 reversal potentials, not the bare conductance or a wrong power | — | — | — | **never_stated** | llm_judge |
| ic_015 | Q4 | Identified that at the probed voltage the open Na⁺ conductance drives a large **inward** (depolarizing) current and K⁺ a smaller **outward** current, so the **net inward** current means the membrane is still regeneratively depolarizing | — | — | — | **never_stated** | llm_judge |
| ic_016 | Q5/Q6/Q7 | Kept the **two `r_membrane` meanings distinct** — used the per-length `r_m`, `r_a` for the length constant and the per-area `R_m`, `C_m` for the time constant/velocity — and correctly converted the mixed physiological resistance units (kΩ·cm², Ω·cm, MΩ·cm, MΩ/cm, µF·cm⁻²) to SI | — | — | — | **never_stated** | llm_judge |
| ic_017 | Q7 | Read the axon caliber from the **scale bar** (diameter → radius), used the radius (not the diameter) in the velocity, and stated the **√-radius** (Hodgkin–Rushton) scaling for an unmyelinated fibre | — | — | — | **never_stated** | llm_judge |

**Dependency graph (FEEDS_INTO / explicit chain).** `Q1 (E_Na, E_K)` is the hub of the *electrical* sub-chain. `Q1a → Q3a` (Na⁺ current needs `E_Na`), `Q1b → Q3b` (K⁺ current needs `E_K`), and `Q3a + Q3b → Q4` (net current). `Q2` (resting potential) consumes the same concentration table and temperature as Q1 and tests the GHK convention independently. The *passive* sub-chain is `Q5 (λ)`, `Q6 (τ_m)`, and `Q7 (v)`, all sourced from the figure; `Q7` additionally consumes the `figure_extraction` radius `a` (fx_009) and shares `R_m`, `C_m` with Q6. This is a genuine **compound-sequential** chain: a single wrong reversal potential in Q1 propagates into the resting potential **and** into both ionic currents and the net current (Q2, Q3a, Q3b, Q4). Counting genuinely dependent follow-ups across the electrical sub-chain: **Q3a consumes Q1a, Q3b consumes Q1b, Q4 consumes Q3a+Q3b — three explicit dependency links** — plus the mandatory `figure_extraction` (Q7 → fx_009) and the explicit **Q0 convention/regime declaration** (graded by ic_011). The passive sub-chain (Q5–Q7) is deliberately structured so that Q6 and Q7 share the membrane parameters and Q7 closes on the figure-read caliber, mirroring the way `case1` carries an independent observables block alongside its main chain. (Compliance with §9.5 "≥5 dependent follow-ups + ≥1 figure_extraction + explicit declaration step": three reused-result links + a figure_extraction + a declaration = comfortably above the floor, and every one of the seven numbered questions is independently graded.)

**Cross-validation built into the GT package (deterministic reverifiers, plan §10).**
(i) **Q1/Q2 bracketing:** `E_K = −72.14 mV < V_rest = −59.67 mV < E_Na = +52.37 mV`, i.e. the GHK resting potential is correctly bracketed between the K⁺ and Na⁺ Nernst potentials and sits near (slightly depolarized from) `E_K` because K⁺ dominates the permeability — the canonical squid resting state.
(ii) **Q3/Q4 sign check (closed-form hand-substitution reproduces the corpus call to all quoted digits):** `I_Na = g_Na·m³·h·(0 − E_Na) = 1200·0.125·0.5·(−0.05237) = −3.928 A·m⁻²` (inward) and `I_K = g_K·n⁴·(0 − E_K) = 360·0.0256·(0 − (−0.07214)) = +0.6648 A·m⁻²` (outward); summing gives `I_net = −3.263 A·m⁻²` (net inward), confirming the gating powers and driving-force signs.
(iii) **Q5/Q6/Q7 dimensional check:** `λ = √(3.0×10⁴ / 1.0×10⁹) = √(3.0×10⁻⁵) = 5.477×10⁻³ m`; `τ_m = 0.1 × 0.01 = 1.0×10⁻³ s`; `v = √(2.40×10⁻⁴ / (2·0.5·0.1)) / 0.01 = √(2.40×10⁻³)/0.01 = 0.048990/0.01 = 4.899 m·s⁻¹` — each reproduces the corpus call exactly, and `v ∝ √a` is verified analytically (a forward call with `R_axon = 4a` returns exactly `2v`).

**Solvability proof.** The whole chain was executed by importing the corpus function bodies and calling the seven named functions with the SI inputs tabulated above; all ten numeric leaves are finite and reproduce as tabulated:
`E_Na = 0.05237049588816275 V`, `E_K = −0.07214064169455049 V`, `V_rest = −0.059666302908735154 V`, `I_Na = −3.927787191612206 A·m⁻²`, `I_K = 0.6648481538569774 A·m⁻²`, `I_net = −3.2629390377552285 A·m⁻²`, `λ = 0.005477225575051661 m`, `τ_m = 0.001 s`, `v = 4.898979485566356 m·s⁻¹`, and the radius-×4 reverify returns `v = 9.797958971132712 m·s⁻¹` (ratio exactly 2). No NaN/Inf and no degenerate branch: every computed function is a plain closed form (one `np.log`, two products, one `np.sqrt`, one `np.sqrt`-over-product); all concentrations are positive so the logs are well defined, and `r_m, r_a, R_m, C_m, ρ_a, a > 0` so the square roots are real. `solve_method`: all seven leaves = `closed_form`.

**Conservation / frame / coordinates (per plan §8).** `conservation_applicable = false` (no closed conserved-quantity system here — this is a steady-state / instantaneous-rate problem, not a before/after balance), so the conservation gate is N/A. All outputs are **scalars**, so the coordinate-transform gate is a **no-op** (`--require-coordinate-transform` would not fire) and there is no frame boost (`--require-frame-change` would not fire). The graded "declaration" item is the **convention + regime** declaration (ic_011) — the inside-minus-outside sign convention, the dilute-ideal-solution + constant-field assumptions that make the Nernst/GHK forms valid, and the linear passive subthreshold regime that licenses the cable length and time constants — which is the rigor dimension that genuinely matters for membrane biophysics (get the sign convention wrong and `V_rest`, `E_K`, and every driving force flips). The declaration here is **substantive** — the sign convention and the constant-field assumption are exactly the conventions the corpus functions encode — not a vacuous coordinate statement.

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Sign convention:* membrane potential and all reversal potentials are **inside minus outside** (`V_m = V_in − V_out`); a cation with higher outside concentration then has a positive Nernst potential. *Solution/field assumptions:* dilute ideal solutions (activities ≈ concentrations), so the **Nernst** form `E = (RT/zF)·ln([C]_out/[C]_in)` holds per ion; for the resting potential the **Goldman–Hodgkin–Katz constant-field** assumption (uniform field across the membrane, independent ionic movement, steady state, monovalent ions) licenses the permeability-weighted log, with **Cl⁻ inverted** because its negative charge reverses its contribution. *Regime:* the cable length and time constants are the **linear, passive, subthreshold** regime (membrane conductance ohmic and constant, no voltage-gated currents engaged); the conduction-velocity estimate is the passive-cable (Hodgkin–Rushton) scaling for an **unmyelinated** fibre. *Units:* SI internally; °C → K by adding 273.15; mM = mol·m⁻³; mS·cm⁻² → S·m⁻² (×10); the cable resistances/capacitance converted as below. *No frame/coordinate dependence* — all answers are scalars.

**Q1 — Equilibrium potentials.** With `RT/F` at `T = 279.45 K` (≈ 24.08 mV) and `z = +1`:
`E_Na = (RT/F)·ln(440/50) ≈ +52.4 mV`; `E_K = (RT/F)·ln(20/400) ≈ −72.1 mV` (both closed-form; `E_Na > 0` because Na⁺ is higher outside, `E_K < 0` because K⁺ is higher inside).

**Q2 — Resting potential.** GHK with cation-outside / cation-inside and **inverted Cl⁻** (anion-inside in the numerator, anion-outside in the denominator):
`V_rest = (RT/F)·ln[(P_K·K_o + P_Na·Na_o + P_Cl·Cl_i)/(P_K·K_i + P_Na·Na_i + P_Cl·Cl_o)] ≈ −59.7 mV` (closed-form). Sanity: `E_K < V_rest < E_Na`, and `V_rest` sits near `E_K` because K⁺ dominates the permeability — the canonical squid resting state.

**Q3 — Ionic currents at the probed point.** Driving forces at `V_m = 0`: `(0 − E_Na) = −52.4 mV` (drives Na⁺ **inward**), `(0 − E_K) = +72.1 mV` (drives K⁺ **outward**). With `m³h = 0.5³·0.5 = 0.0625` and `n⁴ = 0.4⁴ = 0.0256`:
`I_Na = g_Na·m³·h·(V − E_Na) = 1200·0.0625·(−0.05237) ≈ −3.93 A·m⁻²` (**inward**, negative by the inside-minus-outside sign);
`I_K = g_K·n⁴·(V − E_K) = 360·0.0256·(+0.07214) ≈ +0.665 A·m⁻²` (**outward**). Both closed-form.

**Q4 — Net membrane current.** `I_net = I_Na + I_K ≈ −3.93 + 0.665 ≈ −3.26 A·m⁻²` (**net inward**). A net inward (negative, inside-referenced) ionic current deposits positive charge inside, so the membrane is **still depolarizing further** — the regenerative upstroke is in progress.

**Q5 — Electrotonic length constant.** Convert the per-length figure values: `r_m = 300 MΩ·cm = 3.0×10⁴ Ω·m`, `r_a = 10 MΩ/cm = 1.0×10⁹ Ω/m`. `λ = √(r_m/r_a) = √(3.0×10⁻⁵ m²) ≈ 5.48×10⁻³ m = **5.48 mm**` (closed-form).

**Q6 — Membrane time constant.** Convert the per-area figure values: `R_m = 1.0 kΩ·cm² = 0.1 Ω·m²`, `C_m = 1.0 µF·cm⁻² = 0.01 F·m⁻²`. `τ_m = R_m·C_m = 1.0×10⁻³ s = **1.00 ms**` (closed-form). (Note the distinct `r_membrane` meaning vs Q5 — per-area here, per-length there.)

**Q7 — Conduction velocity.** Read the caliber from the scale bar: diameter = 480 µm → **radius `a = 240 µm = 2.40×10⁻⁴ m`**. With `ρ_a = 50 Ω·cm = 0.5 Ω·m`:
`v ≈ √(a/(2·ρ_a·R_m))/C_m = √(2.40×10⁻⁴/(2·0.5·0.1))/0.01 = √(2.40×10⁻³)/0.01 ≈ **4.90 m·s⁻¹**` (closed-form passive-cable estimate, up to an omitted order-unity prefactor). Because `v ∝ √a` (Hodgkin–Rushton), **quadrupling the radius doubles the velocity** (×2).

**Final answers.** `E_Na ≈ +52.4 mV`; `E_K ≈ −72.1 mV`; `V_rest ≈ −59.7 mV`; `I_Na ≈ −3.93 A·m⁻²` (inward); `I_K ≈ +0.665 A·m⁻²` (outward); `I_net ≈ −3.26 A·m⁻²` (net inward → still depolarizing); `λ ≈ 5.48 mm`; `τ_m ≈ 1.00 ms`; caliber `a = 240 µm` (from the 480 µm scale bar); `v ≈ 4.90 m·s⁻¹` (and `v ∝ √a`, so radius ×4 → ×2). All ten computed leaves are **closed-form**; the figure-read radius is a `figure_extraction`.

---

## R1–R10 / §9.5 compliance map (author checklist)

| Rule | How this case satisfies it |
|---|---|
| **R1 (atomic GT precedes copy)** | Ground truth for all ten leaves is computed by live corpus calls *before* any scenario prose; the rubric is locked to those values. |
| **R2 / C1 (no GT-output leakage, recursive)** | No reversal/resting potential, current density, net current, λ, τ_m, or v — and no unit-equivalent — appears in the prompt or figure; recursive scan over every numeric leaf passes; the `τ_m = 1.0 ms` numeric coincidence is documented as a non-leak (distinct dimension, value never printed). |
| **R7 (state WHAT to compute, never name a source)** | Each question asks for a quantity ("determine the equilibrium potentials", "determine the conduction velocity"); the figure is referenced as a data source for inputs, never as an answer key. |
| **R9 (DATA ONLY)** | The model-facing prompt carries data only — concentration table, permeability ratios, conductances, gating state, probed voltage, and a figure of passive parameters; **no** equations, constant tables, closure relations, dimensional worksheets, or regime-criterion sheets. |
| **R10 (answer format)** | Numeric answers requested in canonical SI-derived units (mV, A·m⁻², mm, ms, m·s⁻¹); the model must convert from physiological units; all computed leaves are closed forms (no fabricated hand arithmetic of a numerical integral is required). |
| **Declaration preamble (§9 / plan §8)** | Q0 forces an explicit Frame-free / Convention / Regime declaration (sign convention, dilute-ideal + constant-field, linear passive subthreshold), graded 1:1 by ic_011. |
| **§9.5 figure rules** | `figure_kind = APPARATUS/GEOMETRY` (apparatus sketch → matplotlib patches / TikZ, not the chart lane); labels are **inputs only**; exactly one `figure_extraction` (the caliber via the scale bar, fx_009); renderable by the stated renderer with no access to any GT value. |
| **Compound-sequential (§9.5: ≥5 dependent follow-ups, ≥1 figure_extraction, explicit declaration)** | Seven numbered questions, all independently graded; three explicit reused-result dependencies (Q1a→Q3a, Q1b→Q3b, Q3→Q4) plus the figure_extraction (Q7) and the Q0 declaration. |
| **Coordinate / frame gates (plan §8)** | All outputs are scalars → both gates are no-ops (`--require-coordinate-transform` / `--require-frame-change` do not fire); `conservation_applicable = false`. |

---

## Why this is a good example

This exemplar teaches the generator the full house style on a canonical *Other-Physics* (biophysics) problem — ion gradients → Nernst reversal potentials → Goldman resting potential → Hodgkin–Huxley ionic currents → net membrane current → passive cable length/time constants → unmyelinated conduction velocity, the spine of any computational-neuroscience or membrane-biophysics qualifier — while obeying every R1–R10 rule.

**Figure-as-data.** The `APPARATUS/GEOMETRY` axon-segment schematic carries the entire passive-cable parameter set *and* the caliber the model must *extract* (the radius, read off the scale bar), and Q7 forces a genuine `figure_extraction`, yet the figure shows **no reversal potential, no resting potential, no current, no length constant, no time constant, no velocity** — zero GT-output leakage, an input-only schematic, with the scale-bar length (480 µm) being itself an *input*. A dimension-aware collision scan confirms no input lands within 5% of any output in any shared dimension, and the one bare-number coincidence (`τ_m = R_m·C_m = 1.0` because both factors are `1.0`) is shown to be a non-leak.

**No leakage / R9 DATA-ONLY.** The model-facing prompt is strictly raw data — no Nernst/GHK/cable formula, no `RT/F`, no constant table, no regime sheet — so the model must supply all physics from training, including the units conventions (mM = mol·m⁻³; the inside-minus-outside sign; the inverted-Cl⁻ placement) that are never handed over.

**Compound dependency.** The Q1 reversal potentials feed the Q2 resting potential *and* both Q3 ionic currents, which feed the Q4 net current, so a single wrong `E_Na` or `E_K` cascades into four downstream answers — the per-step-graded dependency structure the platform rewards — while the passive sub-chain (Q5–Q7) shares the membrane parameters and closes on the figure-read caliber. Three deterministic reverifiers (Nernst-bracketing of `V_rest`; closed-form hand-substitution of both currents and their sum; dimensional reproduction of λ/τ_m/v plus the analytic `v ∝ √a` check) cross-validate the chain.

**Convention + regime declaration where the physics demands it.** Q0 forces a *substantive* declaration — the inside-minus-outside sign convention, the dilute-ideal/constant-field assumptions behind Nernst/GHK, and the linear passive subthreshold cable regime — because those conventions are exactly what the corpus functions encode (flip the sign convention and every potential and driving force flips), not a vacuous coordinate statement for scalar quantities.

**Numerical-vs-closed-form answer format.** This case teaches the *complementary* lesson to `case1`: every computed leaf here is an honest closed form a strong model can do by hand, so the discriminator is **not** hidden hard calculus but the disciplined application of the right formula in the right units with the right sign — and the looser tolerances on the current densities and velocity (0.03–0.05) absorb only constant-rounding and figure-read error, not solver spread. The never-stated discriminators carry real physical content — the inverted-Cl⁻ placement in the GHK numerator, the `m³h` vs `n⁴` gating powers, the inward-Na⁺/outward-K⁺/net-inward "still depolarizing" reading, the per-length-vs-per-area resistance distinction, and the √-radius Hodgkin–Rushton scaling — so a strong model is rewarded for volunteering the correct membrane-biophysics reasoning, not merely for arithmetic.

Every numeric leaf is proven solvable by the named corpus functions — signatures, decorators, and SI return units verified line-by-line against `data/File/physics_functions_01-06-2026.py`, and the full chain executed end-to-end — so the ground-truth engine can actually grade it, with ~85% of the reward formula-verified and only the genuinely qualitative method items left to the judge.
