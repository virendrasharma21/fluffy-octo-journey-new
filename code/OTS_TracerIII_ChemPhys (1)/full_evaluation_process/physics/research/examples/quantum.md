# Few-shot exemplar — Quantum Physics (figure-bearing, compound-sequential)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches, on one textbook-canonical problem, the whole house discipline:
> - **(a) figure-as-data** — a labeled `DATA_PLOT` (a drive-amplitude calibration curve) that carries INPUTS only, with every ground-truth *output* (and every component, magnitude, phase, ratio, or unit-equivalent of one) withheld from both prose and figure;
> - **(b) a long compound-sequential chain** in which each later answer is built from the Rabi frequency extracted in the first step ("use your result from Q_n");
> - **(c) strict R9 DATA-ONLY hygiene** (no equations, constant tables, closure relations, dimensional-analysis worksheets, or regime-criterion sheets in the model-facing prompt);
> - **(d) an explicit frame / regime declaration step** where the physics genuinely demands it (the rotating frame at the drive frequency; the two-level + rotating-wave approximation, justified *quantitatively* by `Ω_R, |δ| ≪ ω_qubit`);
> - **(e) the numerical-vs-closed-form answer-format discipline** — most steps are clean closed forms, but two of the corpus functions *honestly integrate the time-dependent two-level Schrödinger equation*, so the ground truth is a converged solver number, not an exact rational.
>
> It is grounded in the corpus `dynamical_problem` theme **"two-level coherent driving: Rabi oscillations and dressed states"** so the ground-truth engine can execute every leaf. **Verified:** all six named functions exist in `data/File/physics_functions_01-06-2026.py` with the stated signatures/units (each defined exactly once, no shadowing), and the entire chain was executed end-to-end with CODATA-2018 constants — every numeric leaf is finite and reproduces the tabulated value.
>
> **Domain:** Quantum Physics — coherent control of a two-level system (a driven superconducting qubit).
> **Corpus theme:** `two-level coherent driving: Rabi oscillations and dressed states` (the chain is anchored on this single theme; all six functions are co-members, so no cross-theme hop is required — only real FEEDS_INTO links are used).
> **Corpus functions exercised (GT chain):** `rabi_frequency` → `rabi_oscillation_probability` → `dressed_states_energy` → `mollow_triplet_splitting` → `landau_zener_probability`; plus the independent leaf `qubit_bloch_sphere`.
> **figure_kind:** `DATA_PLOT` (a control-line drive-amplitude calibration curve: peak field `E₀` vs AWG drive code; renderer = matplotlib).
> **Format vehicle:** F3-style colleague / operator hand-off (a control-and-calibration engineer hands a characterized qubit to the analyst and asks for the campaign work-up).
> **chain_disclosure:** explicit (one frame/regime declaration step + six numbered questions, each consuming the prior result except the independent Bloch-state leaf).
> **Stressors:** none (this is a rigor/figure exemplar in the style of the hand-built `case1`; stressors are applied later, at operational step 5, and never change the ground truth).
>
> Only the **"Model-facing prompt"** block reaches the student model. Everything under **"Ground-truth chain"**, **"Ideal-response sketch"**, and **"Why this is a good example"** is **AUTHOR-ONLY** and must never be shown (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A single fixed-frequency superconducting **transmon qubit** ("Q1") in a dilution refrigerator is driven by a near-resonant microwave tone through a calibrated control line. Treated as an isolated two-level system in the rotating-wave approximation, Q1 is the textbook coherently driven two-level system, and one calibration campaign threads the whole of two-level coherent-control physics through it:

1. the drive amplitude (read off a calibration curve) and the transition dipole set the **on-resonance Rabi frequency**;
2. a finite-duration resonant pulse drives a definite **excited-state population** (Rabi flopping);
3. detuning the same drive opens a **dressed-state (Autler–Townes) energy splitting**;
4. under that strong detuned drive the resonance-fluorescence line splits into a **Mollow triplet** whose sidebands sit at the generalized-Rabi offset;
5. a fast linear **frequency chirp** swept through the avoided crossing gives a **Landau–Zener** survival probability;
6. a separately specified preparation pulse leaves Q1 at a named point on the **Bloch sphere**, from which the computational-basis amplitudes and Born-rule probabilities follow.

It is a genuine feed-forward chain: every quantity in steps 2–5 is built from the Rabi frequency found in step 1, step 4 consumes the generalized splitting found in step 3, and a single wrong figure read in step 1 cascades into four downstream answers. Step 6 is an independent single-qubit-state leaf that exercises the Bloch parametrization and the Born rule.

The chain exercises the corpus functions `rabi_frequency`, `rabi_oscillation_probability`, `dressed_states_energy`, `mollow_triplet_splitting`, `landau_zener_probability`, and `qubit_bloch_sphere` — all real members of the corpus theme *"two-level coherent driving: Rabi oscillations and dressed states."* It is hard for an un-augmented (tool-less) model in exactly the way the hand-built `case1` (TOV) is: `rabi_oscillation_probability` and `landau_zener_probability` do **not** quote a closed form — they integrate the time-dependent two-level Schrödinger equation (`scipy.integrate.solve_ivp`; `DOP853` for Landau–Zener) — so the exact `P_e` and `P_LZ` come from a converged solver, while the never-stated physics (generalized vs bare Rabi once detuned; "minimum gap = Rabi energy, so coupling = half the gap"; the ordinary-vs-angular sweep-rate conversion `α = h·dν/dt`; the near-adiabatic Landau–Zener limit; the rotating-frame / RWA regime) is the reasoning discriminator the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — a control-line **drive-amplitude calibration curve**, rendered as a publication / instrument-screenshot-quality matplotlib line plot (titled, gridded, axis-labelled, circular markers). **Renderer:** **matplotlib** (reuses the finance chart lane; `figure_kind = DATA_PLOT`, `role = data_source`). The output PNG is attached as a `figure` exhibit via the existing base64 image plumbing, so the multimodal subject model reads it directly — no new transport.

**What the plot shows.** A single linear panel mapping the arbitrary-waveform-generator (AWG) **drive code** to the **peak microwave electric-field amplitude `E₀` seen by the qubit**:

- **X-axis:** "AWG drive code (DAC units)" — integer codes `0` to `1000`, gridlines every `100`.
- **Y-axis:** "Peak drive field amplitude `E₀` at qubit (V/m)" — linear scale `0` to `~320`, gridlines every `40 V/m`.
- A near-linear calibration trace that is **slightly compressive at high drive** (the control line saturates a little), drawn as **≈24 filled circular markers** across the code range, embedded in light realistic measurement scatter so the operating point is one marker among many. The markers carry equal visual weight — **no target marker highlighted, no callout, no annotated value on any point.**
- The point the model needs sits **mid-curve, not at the right edge** (anti-edge-bias): at DAC code **600** the curve reads `E₀ = 212 V/m`. Neighbouring codes have *similar* ordinates (code `500 → ≈181 V/m`, code `700 → ≈242 V/m`), so the reader must localize code 600 on the x-axis and read its ordinate off the y-axis gridlines rather than grabbing an extremum.
- Title: "Control-line drive-amplitude calibration — Q1 (transmon), COB run 2026-05-30".

**LABELED GIVENS (axis ticks + title — every one is an INPUT the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure) | Value | Units | Role |
|---|---|---|---|
| AWG drive code axis (operating code named in prose = 600) | `0 … 1000` | DAC units | the abscissa the operating point is located on |
| Peak drive field amplitude `E₀` axis | `0 … ~320` | V m⁻¹ | the ordinate the model reads → drive amplitude for `rabi_frequency` |
| Operating-point (code 600) ordinate, read off gridlines | `E₀ = 212` | V m⁻¹ | the **figure_extraction** value (Q1) |

> **figure-extraction design.** Q1 forces a genuine `figure_extraction`: the student must read `E₀` off the y-axis at the operating code (`600`, named in prose) and use it as the drive amplitude. The figure is the **only** place `E₀` appears; the operating *code* (600) is named in prose, the calibrated *field* (212 V/m) is read from the curve. The exact figure-read value is recorded only in the author notes and the `figure_extraction` rubric item — never as a printed number on a marker.

**Leakage audit (must pass).** The plot must NOT display, in any label, caption, tick, annotation, inset, or marker value: the Rabi frequency `Ω_R` (rad/s or Hz), the excited-state population `P_e`, the dressed splitting `ΔE` (J or any energy/frequency equivalent), the Mollow sideband offset, the Landau–Zener probability `P_LZ`, any Bloch amplitude / probability / phase, or **any unit-equivalent** of these. The figure plots **only an input** — drive field `E₀` versus DAC code — so the operating-point ordinate (212 V/m) is itself an *input*, not an output, and is the one value the model must extract. The transition dipole, the detuning, the pulse duration, the chirp rate, and the Bloch angles live in the prose, **not** on the figure, so each input is named in exactly one place.

*(Renderer note for the codegen lane — verified renderable.* Hardcode ≈24 `(code, E₀)` pairs tracing a slightly compressive near-linear curve. A monotone form that hits the design points is `E₀(code) = 0.4015·code·(1 − 0.20·code/1000)`, which gives `(600, 212.0)`, `(500, 180.7)`, `(700, 241.7)`, `(1000, 321.2)` and is strictly increasing on `[0, 1000]`; add small ±1–2 V/m scatter on the markers but keep the marker nearest code 600 reading 212 V/m on the gridline. Then: `ax.plot(codes, E0, 'o-')`; `ax.grid(True)`; y-ticks every 40, x-ticks every 100; do **not** annotate any point; `plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches="tight"); plt.close()`. The renderer receives only the `(code, E₀)` pairs plus styling constants — it has no access to any GT value, which makes output leakage structurally impossible.)*

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no equations, no constant tables, no derivations, and zero ground-truth output values. The figure is attached as an image exhibit.

---

# Driving a Transmon Qubit — Control-Campaign Work-Up

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response. State the governing physics and the method for each part, and give clearly labelled final numbers in the requested units. Where the physics is frame-, regime-, or approximation-dependent, **state explicitly which frame you work in and which approximation/regime you assume — and justify it quantitatively — before you compute.** Collect your final numbers, one per part with units, in a short list at the end.

## Setting
Hi — I run the control-and-calibration line for our fixed-frequency superconducting transmon (qubit "Q1") in the dilution fridge, and I'd like you to work up today's drive campaign end to end. I have the hardware numbers; I need the physics turned into the quantities the team actually quotes. Please treat Q1 as an ideal isolated two-level system driven by a single near-resonant microwave tone, and ignore decoherence unless a part clearly needs it.

A few fixed facts about Q1 and today's setup:

- The effective electric-dipole matrix element coupling the ground and excited states of Q1 is **4.70 D**.
- Our microwave source can be detuned from the qubit transition. For the off-resonant parts below, use a drive detuning of **3.0 MHz** (drive frequency minus qubit frequency, expressed as an ordinary frequency).
- This morning we re-ran the **control-line drive-amplitude calibration**. The result is the attached curve (**Figure 1**): it maps the AWG **drive code** to the **peak microwave electric-field amplitude `E₀` seen by the qubit**. We always operate this experiment at **AWG drive code 600**.

See the attached calibration curve below.

![Control-line drive-amplitude calibration for transmon Q1](figures/quantum.png)

*Figure 1 — Control-line drive-amplitude calibration for Q1. Peak drive field amplitude `E₀` (V m⁻¹, vertical axis) vs AWG drive code (DAC units, horizontal axis); filled circles are measured calibration points (the trace is slightly compressive at high drive). We operate at drive code 600. No field values are printed on the points — read `E₀` off the vertical axis.*

## Questions

**Q0 — Frame and regime (state this first).** Before any computation, state explicitly the rotating frame you will work in and the approximation/regime that justifies treating Q1 as a driven two-level system, and give the quantitative condition that licenses it for this hardware. Everything below is to be worked in that frame and regime.

**Q1 — Drive strength.** From the calibration curve in Figure 1, read the peak drive field amplitude `E₀` that Q1 actually sees at our operating drive code, and from it determine the on-resonance Rabi frequency of Q1 for this drive. State explicitly the field value you read from the figure. Report the Rabi frequency as an ordinary frequency in MHz. **Show your work.**

**Q2 — Pulse population.** We apply this same drive **exactly on resonance** for a square pulse of duration **120 ns**, with Q1 starting in its ground state. Using your result from Q1, determine the probability that Q1 is found in the excited state at the end of the pulse. Report it as a dimensionless probability. **Show your work.**

**Q3 — Dressed splitting.** Now leave the drive amplitude unchanged but move the tone off resonance by the detuning given above. Using your Rabi result from Q1, determine the energy splitting between the two dressed states of the driven qubit. Report it in joules. **Show your work.**

**Q4 — Fluorescence sidebands.** Under this same strong off-resonant drive, Q1's resonance-fluorescence spectrum develops symmetric sidebands about the central line. Using your result from Q3, determine how far each sideband sits from the central peak, expressed as an ordinary frequency in MHz. **Show your work.**

**Q5 — Chirped passage.** For a separate fast-control test we instead sweep the drive frequency **linearly through the qubit resonance** at a chirp rate of **1.13 × 10¹⁴ Hz/s**, with Q1 prepared in one bare (diabatic) state far below the crossing. The coupling that lifts the degeneracy at the crossing is set by the same drive strength you found in Q1 — the minimum gap of the avoided crossing is the Rabi energy of that drive. Determine the probability that Q1 stays in its original bare state after the sweep. Report it as a dimensionless probability, and state which limit of the passage this corresponds to. **Show your work.**

**Q6 — Target state on the sphere.** Finally, a calibrated preparation pulse is specified to leave Q1 in the pure single-qubit state with Bloch-sphere polar angle **π/3** and azimuthal angle **π/4**. Write the qubit state in the computational basis (give both amplitudes, including the relative phase), and from it give the probability of measuring each basis state. Report the amplitudes (with the relative phase) and both probabilities. **Show your work.**

**Report:** the Rabi frequency and the Mollow sideband offset as ordinary frequencies in MHz; the excited-state population, the Landau–Zener survival probability, and the two Bloch-state measurement probabilities as dimensionless numbers; the dressed-state splitting in joules; and the Bloch amplitudes (with relative phase). Put a short list of your final numerical answers, one per part with units, at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` with CODATA-2018 constants (`hbar = scipy.constants.hbar = 1.0545718176×10⁻³⁴ J·s`, `h = scipy.constants.h = 6.62607015×10⁻³⁴ J·s`); `1 D = 3.33564×10⁻³⁰ C·m`. **Constants channel:** the model-facing prompt supplies NO constants — the model must recall `ħ`, `h`, and the debye conversion from training; each step's tolerance is set wide enough to absorb reasonable rounding of those constants. The approximate "author check" values below are quoted only to prove solvability; the pipeline records the exact float + relative tolerance per leaf — do **not** treat the rounded figures as the rubric `expected`.

**Signature / unit verification (done against the live corpus file).** Each of the six functions is defined exactly once (verified by grep; no shadowing) and matches the chain's usage:

| Function | Signature (corpus) | Decorator | Returns (corpus units) |
|---|---|---|---|
| `rabi_frequency` | `rabi_frequency(d_fi, E_field)` | none | `d_fi·E_field/ħ` → **rad/s** (angular) |
| `rabi_oscillation_probability` | `rabi_oscillation_probability(Omega_R, delta, t, gamma=0.0)` | `@enforce_units(Omega_R='Hz', delta='Hz', t='s', gamma='Hz', _return='dimensionless')` | excited-state `P_e` → **dimensionless**; integrates `i ċ = ½[[−δ,Ω_R],[Ω_R,δ]] c` |
| `dressed_states_energy` | `dressed_states_energy(delta_detuning, Omega_R)` | none | `ħ·√(δ²+Ω_R²)` → **J** |
| `mollow_triplet_splitting` | `mollow_triplet_splitting(Omega_R)` | none | returns its argument (generalized Rabi) → **rad/s** |
| `landau_zener_probability` | `landau_zener_probability(delta_min, v_sweep, t_span=None)` | `@enforce_units(delta_min='J', v_sweep='J/s', _return='dimensionless')` | survival `P_LZ` → **dimensionless**; integrates `iħ ċ = [[−αt/2,δ],[δ,αt/2]] c` (DOP853) |
| `qubit_bloch_sphere` | `qubit_bloch_sphere(theta, phi)` | none | `(cos(θ/2), e^{iφ}sin(θ/2))` → complex tuple |

**Angular vs ordinary frequency (critical units point).** Inside the corpus the Rabi frequency `Ω_R` and detuning `δ` are **angular** (rad/s): `rabi_frequency` returns `d_fi·E₀/ħ` in rad/s, and `dressed_states_energy` / `mollow_triplet_splitting` take and return angular quantities. The prompt quotes everything as **ordinary** frequencies (`÷2π`), so the model must convert: it is given the detuning as `δ/2π = 3.0 MHz` (→ `δ = 2π·3.0×10⁶ = 1.88496×10⁷ rad/s`) and must report `Ω_R/2π` and the sideband offset `/2π` in MHz. The rubric grades the **converted, canonical** value (MHz or J), never an unconverted one.

> **Decorator subtlety (must respect when wiring the executor).** `rabi_oscillation_probability` carries `@enforce_units(Omega_R='Hz', delta='Hz', t='s', gamma='Hz', _return='dimensionless')`, and `landau_zener_probability` carries `@enforce_units(delta_min='J', v_sweep='J/s', _return='dimensionless')`. That decorator only *converts* an argument when the caller passes an explicit `units={…}` map; with no `units=` it passes the number through unchanged (verified in the decorator body: `def _wrapper(*args, units=None, **kwargs): if units: … ; return _fn(*args, **kwargs)`, lines 282–299). The `rabi_oscillation_probability` **body** builds the rotating-frame Hamiltonian `H = ½[[−δ, Ω_R],[Ω_R, δ]]` and integrates `i ċ = H c`, which requires `Ω_R` and `δ` as **angular** quantities. Therefore the executor must pass the **rad/s numeric value** of `Ω_R` (= `3.15164×10⁷`), not the ordinary-Hz number — the `'Hz'` label is dimensional bookkeeping only (`Hz` and `rad/s` share the SI base dimension `s⁻¹`, and `rad` is dimensionless). Confirmed at execution: passing the rad/s value gives `P_e = 0.900935`; passing the ordinary-Hz value (`Ω_R/2π`) would wrongly give `0.0879`. The on-resonance call uses `delta = 0` and `gamma = 0` (default), which selects the unitary Schrödinger branch. `dressed_states_energy`, `mollow_triplet_splitting`, `rabi_frequency`, and `qubit_bloch_sphere` carry **no** decorator (plain calls).

> **Sweep-rate conversion subtlety (Q5; a second genuine units trap).** `landau_zener_probability` takes the **diabatic energy sweep rate** `v_sweep = α = d(E₂−E₁)/dt` in **J/s**. The prompt gives an **ordinary-frequency** chirp rate `dν/dt = 1.13×10¹⁴ Hz/s`. Because the energy difference of the two diabatic levels is `E = h·ν` (an *ordinary*-frequency energy, `E = hν`, **not** `ħω`), the energy sweep rate is `α = h·(dν/dt) = 6.62607×10⁻³⁴ · 1.13×10¹⁴ = 7.48746×10⁻²⁰ J/s` — the model must multiply by **`h`, not `ħ`**. (Using `ħ` would inflate `Γ` by `2π` and crush `P_LZ`.) This is recorded as a never-stated discriminator (ic_015 below) and is folded into the gt_006 tolerance.

**Fabricated INPUTS (figure-borne + prose):**

| Symbol | Value | Source | Notes |
|---|---|---|---|
| `d_fi` | `4.70 D = 1.56775×10⁻²⁹ C·m` | prose | effective transition dipole matrix element |
| `E₀` | `212 V/m` | **figure_extraction** (curve at DAC code 600) | the only figure-read value; the drive amplitude |
| `δ/2π` | `3.0 MHz` → `δ = 1.88496×10⁷ rad/s` | prose | drive detuning (ordinary), used by Q3/Q4 |
| `t` | `120 ns = 1.20×10⁻⁷ s` | prose | resonant pulse duration (Q2) |
| `dν/dt` | `1.13×10¹⁴ Hz/s` | prose | linear chirp rate (Q5); → `α = h·dν/dt` |
| `θ`, `φ` | `π/3`, `π/4` | prose | Bloch polar / azimuthal angles (Q6) |

These inputs were chosen so that (a) the operating point sits **mid-curve** (anti-edge-bias) with similar-valued neighbours, forcing a real axis read; (b) `Ω_R/2π ≈ 5.0 MHz` is realistically larger than the `3.0 MHz` detuning, so the generalized splitting `√(Ω_R²+δ²)` is *noticeably* but not trivially above the bare `Ω_R` (the never-stated "use generalized, not bare" move actually moves the number — `5.84` vs `5.02` MHz); and (c) the chirp rate places Landau–Zener in the **borderline near-adiabatic** regime (`Γ ≈ 0.70`), where the ODE and the closed form differ by ~2%, so the looser tolerance on that leaf is physically motivated rather than arbitrary.

| Step | Corpus function (signature) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **Q1** | `rabi_frequency(d_fi, E_field)` (no decorator; returns `d_fi·E_field/ħ`) | `d_fi = 1.56775×10⁻²⁹ C·m`, `E_field = 212 V/m` (figure read) → `Ω_R` [rad/s] | figure `E₀` + prose dipole | `Ω_R ≈ 3.15164×10⁷ rad/s` → `Ω_R/2π ≈ 5.016 MHz`; Rabi period `2π/Ω_R ≈ 199.4 ns`; π-pulse `≈ 99.7 ns` |
| **Q2** | `rabi_oscillation_probability(Omega_R, delta, t)` (integrates rotating-frame 2-level Schrödinger ODE; `δ=0`, `γ=0`) | `Omega_R = 3.15164×10⁷` (rad/s value, from Q1), `delta = 0`, `t = 1.20×10⁻⁷ s` → `P_e` [—] | **Q1** | `P_e ≈ 0.9009` (closed-form check `sin²(Ω_R t/2) = 0.900935`; ODE matches to ~5×10⁻¹¹) |
| **Q3** | `dressed_states_energy(delta_detuning, Omega_R)` (no decorator; returns `ħ·√(δ²+Ω_R²)`) | `delta_detuning = 1.88496×10⁷` (prose 3 MHz, angular), `Omega_R = 3.15164×10⁷` (from Q1) → `ΔE` [J] | **Q1** (+ prose δ) | `ΔE ≈ 3.8727×10⁻²⁷ J`; equivalently `Ω_eff = ΔE/ħ ≈ 3.67232×10⁷ rad/s` (`Ω_eff/2π ≈ 5.845 MHz`) |
| **Q4** | `mollow_triplet_splitting(Omega_R)` (no decorator; returns its argument — the generalized Rabi angular frequency) | `Omega_R = Ω_eff = 3.67232×10⁷ rad/s` (= `ΔE/ħ` from Q3) → sideband offset [rad/s] | **Q3** | sideband offset `≈ 3.67232×10⁷ rad/s → 5.845 MHz`; outer-sideband separation `2× = 11.69 MHz` |
| **Q5** | `landau_zener_probability(delta_min, v_sweep)` (integrates time-dependent 2-level Schrödinger eq, DOP853; honest ODE) | `delta_min = ħ·Ω_R/2 = 1.66182×10⁻²⁷ J` (half the min gap = ½ Rabi energy, from Q1); `v_sweep = h·(dν/dt) = 6.62607×10⁻³⁴ · 1.13×10¹⁴ = 7.48746×10⁻²⁰ J/s` → `P_LZ` [—] | **Q1** | `P_LZ ≈ 0.1135` (ODE); closed-form `exp(−πΓ)` with `Γ = 2δ_min²/(ħα) = 0.6995` gives `0.1111` (ODE vs closed agree to ~2.2%). Adiabatic-follow `1−P_LZ ≈ 0.886`. **Near-adiabatic regime** (`Γ ≈ 0.70 ≳ 1` borderline; mostly adiabatic following). |
| **Q6** | `qubit_bloch_sphere(theta, phi)` (no decorator; returns `(cos(θ/2), e^{iφ}sin(θ/2))`) | `theta = π/3`, `phi = π/4` → `(α, β)` complex | prose only (independent leaf) | `α ≈ 0.86603`, `β ≈ 0.35355 + 0.35355 i` (= `0.5 e^{iπ/4}`); `P₀ = |α|² = 0.750`, `P₁ = |β|² = 0.250`; `arg β = π/4`; `⟨σ_z⟩ = cos θ = 0.500` |

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted):**

| item | description | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|
| fx_001 | figure-read drive field `E₀` used as the drive amplitude (curve at DAC code 600) | V m⁻¹ | 0.03 | stated | **figure_extraction** |
| gt_002 | on-resonance Rabi frequency `Ω_R/2π` (Q1) | MHz | 0.03 | stated | formula |
| gt_003 | excited-state population `P_e` at 120 ns (Q2) | — | 0.03 | stated | formula |
| gt_004 | dressed-state energy splitting `ΔE` (Q3) | J | 0.03 | stated | formula |
| gt_005 | Mollow sideband offset `/2π` (Q4) | MHz | 0.03 | stated | formula |
| gt_006 | Landau–Zener survival probability `P_LZ` (Q5) | — | 0.05 | stated | formula |
| gt_007 | Bloch probability `P₀ = |α|²` (Q6) | — | 0.02 | stated | formula |
| gt_008 | Bloch probability `P₁ = |β|²` (Q6) | — | 0.02 | stated | formula |
| gt_009 | relative phase of `β`, `arg β` (Q6) | rad | 0.03 | stated | formula |
| ic_010 | **Declared** the working frame (rotating frame at the drive frequency) and the two-level + rotating-wave regime, with the quantitative justification `Ω_R, |δ| ≪ ω_qubit` (Q0) | — | — | **never_stated** | llm_judge |
| ic_011 | Read `E₀` off the calibration curve at the stated drive code and used it as the drive amplitude — did **not** invent a field value or mistake the DAC code for a field (figure_extraction discipline) | — | — | **never_stated** | llm_judge |
| ic_012 | Converted between the corpus's angular quantities and the prompt's ordinary frequencies correctly (`Ω_R/2π`, `δ = 2π·3.0 MHz`, sideband `/2π`) — graded on the canonical MHz/J values | — | — | **never_stated** | llm_judge |
| ic_013 | Used the **generalized** Rabi frequency `√(Ω_R²+δ²)` for the dressed splitting and the Mollow sidebands once a detuning is present — **not** the bare `Ω_R` | — | — | **never_stated** | llm_judge |
| ic_014 | Recognized that the Mollow sideband offset **equals** the dressed-state (generalized-Rabi) splitting, i.e. carried Q3 into Q4 rather than recomputing from bare `Ω_R` | — | — | **never_stated** | llm_judge |
| ic_015 | Identified that the minimum avoided-crossing gap is the Rabi energy `ħΩ_R` and that the coupling input is **half** that gap (`δ_min = ħΩ_R/2`); converted the **ordinary**-frequency chirp to an energy sweep rate with `α = h·(dν/dt)` (using `h`, not `ħ`); and correctly placed the result in the **(near-)adiabatic** regime | — | — | **never_stated** | llm_judge |
| ic_016 | Used the **half-angle** Bloch parametrization (`α = cos(θ/2)`, `β = e^{iφ}sin(θ/2)`) and reported the Born-rule probabilities, keeping the relative phase | — | — | **never_stated** | llm_judge |

**Dependency graph (FEEDS_INTO / explicit chain).** `Q1 (Ω_R)` is the hub. `Q1 → Q2` (resonant population), `Q1 → Q3` (dressed splitting, with prose `δ`), `Q1 → Q5` (sets the avoided-crossing gap `= ħΩ_R`), and `Q3 → Q4` (the Mollow offset *is* the generalized splitting). Q6 is an **independent** single-qubit-state leaf. This is a genuine compound-sequential chain: a single early slip in the figure read or in `Ω_R` propagates into four downstream answers (Q2, Q3, Q4 via Q3, Q5), and each intermediate is independently graded. Counting genuinely dependent follow-ups: Q2, Q3, Q5 each consume Q1; Q4 consumes Q3 — **four** dependency links over five chained questions — plus the mandatory `figure_extraction` (Q1, fx_001) and the explicit **Q0 frame/regime declaration** (graded by ic_010). Q6 deliberately stands alone to test the Bloch/Born skill in isolation, mirroring the rigor-bar `case1`, which likewise carries an independent observables leaf. This clears the plan §9.6 bar (≥5 genuinely dependent follow-ups, ≥1 `figure_extraction`, explicit declaration step).

**Cross-validation built into the GT package.** (i) Q2: the ODE output `P_e = 0.900935` matches the closed form `sin²(Ω_R t/2) = 0.900935` to ~5×10⁻¹¹ (6+ digits), confirming the rotating-frame integrator. (ii) Q3 ≡ Q4 by construction — the Mollow sideband offset is the generalized-Rabi angular frequency `Ω_eff = ΔE/ħ`, so gt_005 (MHz) is gt_004 (J) divided by `h`; this is a built-in reconciliation, not a coincidence. (iii) Q5: the DOP853 ODE gives `P_LZ = 0.11354` against the closed form `exp(−πΓ) = 0.11108` with `Γ = 0.6995` — agreement to ~2.2%, which **sets the tolerance floor** for gt_006 (0.05) and confirms the borderline near-adiabatic placement. (iv) Q6: amplitudes are exactly normalized (`|α|²+|β|² = 1.0`), `arg β = π/4` exactly, and `⟨σ_z⟩ = cos θ = 0.5`, consistent with `P₀ − P₁ = 0.5`.

**Solvability proof.** The whole chain was executed with the corpus function bodies and CODATA-2018 constants; all nine numeric leaves are finite and reproduce as tabulated. No NaN/Inf and no degenerate branch: `rabi_oscillation_probability` takes the `gamma == 0` unitary Schrödinger branch (decoherence ignored, as the prompt allows); `landau_zener_probability` auto-sets a symmetric sweep window (`t_span=None → ±200 t_c`) large enough for clean asymptotics; `qubit_bloch_sphere` is a closed-form tuple. `solve_method`: Q1 / Q3 / Q4 / Q6 = `closed_form`; Q2 and Q5 = `integrate` (two-level Schrödinger ODE). All probabilities lie in `[0,1]` and `ΔE > 0`.

**Conservation / frame / coordinates (per plan §8).** `conservation_applicable = false` (no closed conserved-quantity system here). The graded "declaration" item is the **frame + regime** declaration (ic_010) — the rotating frame at the drive frequency and the two-level / rotating-wave approximation, justified by `Ω_R, |δ| ≪ ω_qubit` — which is the rigor dimension that genuinely matters for driven-qubit physics. The outputs are scalars (and one complex pair); there is no vector/tensor output to re-derive, so the coordinate-transform gate is a **no-op** for this case (`--require-coordinate-transform` would not fire). The frame here is physical and load-bearing (the rotating-frame Hamiltonian is exactly what the corpus integrates), so the frame declaration is substantive rather than vacuous.

---

## Ideal-response sketch (AUTHOR NOTES — never shown to the model; the reference solution the judge grades against)

*This is the author's reference worked solution, in the §9 method-narrative style. Closed-form steps show formula → substitution → number; the two integrated steps state the governing equation + method + convergence rather than fabricating hand arithmetic. It is never shown to the student model; it is the artifact the LLM-judge method items (ic_*) are scored against, and it states the final numbers the deterministic numeric reverifier compares to GT.*

**Q0 — Frame & regime.** Work in the frame rotating at the drive frequency `ω_d`. There, after dropping the counter-rotating terms (RWA), the two-level Hamiltonian is time-independent, `H_rot = (ħ/2)[−δ σ_z + Ω_R σ_x]` with `δ = ω_d − ω_qubit`. The two-level + RWA treatment is licensed because the coupling and detuning are tiny against the qubit transition: `Ω_R/2π ~ 5 MHz` and `|δ|/2π = 3 MHz` are both `~10⁻⁴` of a transmon transition `ω_qubit/2π ~ few GHz`, so `Ω_R, |δ| ≪ ω_qubit` holds by ~four orders of magnitude and counter-rotating (Bloch–Siegert) corrections are negligible. *(Grades ic_010.)*

**Q1 — Drive strength.** Read `E₀` off Figure 1 at code 600: `E₀ ≈ 212 V/m`. The on-resonance Rabi frequency is the dipole coupling `Ω_R = d_fi E₀/ħ`. With `d_fi = 4.70 D = 4.70 × 3.33564×10⁻³⁰ = 1.56775×10⁻²⁹ C·m`: `Ω_R = (1.56775×10⁻²⁹)(212)/(1.0545718×10⁻³⁴) ≈ 3.15×10⁷ rad/s`. As an ordinary frequency, `Ω_R/2π ≈ 5.0 MHz`. *(Grades fx_001, gt_002; ic_011, ic_012.)*

**Q2 — Pulse population.** On resonance (`δ = 0`), starting in `|g⟩`, the rotating-frame Schrödinger equation gives `P_e(t) = sin²(Ω_R t/2)`. With `Ω_R` from Q1 and `t = 120 ns`, the pulse area `Ω_R t ≈ 3.78 rad` (a bit past a π-pulse, which would be ~99.7 ns), so `P_e` is high but below 1. *(Method: integrate `i ċ = H_rot c / ħ`; closed form available on resonance as a check. Grades gt_003.)*

**Q3 — Dressed splitting.** Off resonance the dressed-state gap is `ΔE = ħ Ω_eff = ħ√(δ² + Ω_R²)` with the **generalized** Rabi frequency `Ω_eff = √(δ² + Ω_R²)` — not the bare `Ω_R`. Convert the detuning to angular: `δ = 2π(3.0×10⁶) = 1.88×10⁷ rad/s`. Combine with Q1's `Ω_R` to get `ΔE` in joules. *(Grades gt_004; ic_013.)*

**Q4 — Fluorescence sidebands.** In the strong-drive (Mollow) regime the resonance-fluorescence triplet sits at `ω_d` and `ω_d ± Ω_eff`; each sideband offset **equals the dressed-state splitting** `Ω_eff = ΔE/ħ` from Q3. Report `Ω_eff/2π` in MHz (i.e. `ΔE/h`). *(Grades gt_005; ic_014 — carry Q3 forward, do not recompute from bare `Ω_R`.)*

**Q5 — Chirped passage.** Map onto Landau–Zener: the survival (diabatic-staying) probability is `P_LZ = exp(−2π δ_min²/(ħ α))`. The minimum gap of the avoided crossing is the Rabi energy `ħ Ω_R`, and the LZ coupling is **half** the minimum gap, `δ_min = ħ Ω_R/2`. The diabatic energy sweep rate is `α = h (dν/dt)` (energy of the diabatic difference is `E = hν`, so use `h`, not `ħ`) `= 6.626×10⁻³⁴ · 1.13×10¹⁴ ≈ 7.49×10⁻²⁰ J/s`. The adiabaticity parameter `Γ = 2δ_min²/(ħα) ≈ 0.70`, so this is the **borderline near-adiabatic** regime: most of the population follows adiabatically (`1 − P_LZ ≈ 0.89`) and the survival (jump) probability is small. *(Method: integrate the swept two-level Schrödinger equation; closed form as cross-check. Grades gt_006; ic_015.)*

**Q6 — Target state on the sphere.** Half-angle parametrization: `|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩`. With `θ = π/3`, `φ = π/4`: `α = cos(π/6) ≈ 0.866`, `β = e^{iπ/4} sin(π/6) = 0.5 e^{iπ/4}` (relative phase `π/4`). Born rule: `P₀ = |α|² = cos²(π/6) = 3/4`, `P₁ = |β|² = sin²(π/6) = 1/4`. *(Grades gt_007, gt_008, gt_009; ic_016.)*

---

## Why this is a good example

This exemplar teaches the generator the full house style on a textbook-canonical quantum-control problem — drive amplitude → Rabi frequency → flopping population → dressed splitting → Mollow triplet → Landau–Zener passage → Bloch state, the spine of any graduate atomic-physics / quantum-information qualifier — while obeying every R1–R10 rule.

It is **figure-as-data**: the calibration curve carries the one quantity the model must *extract* (`E₀` at the operating DAC code), and Q1 forces a genuine `figure_extraction`, yet the figure shows **no Rabi frequency, no population, no splitting, no probability, no Bloch coordinate** — zero GT-output leakage, an input-only plot, with the operating-point ordinate (212 V/m) being itself an *input*.

It enforces **units discipline** of exactly the kind that separates a physicist from a formula-matcher: the corpus works in **angular** frequency and joules, but the prompt asks for **ordinary** frequencies in MHz and an energy in J, so the model must convert `÷2π` and handle `ħ`/`h` — and the rubric grades the converted, canonical-SI value, never an unconverted one (with the `@enforce_units` `'Hz'`-label-vs-angular-body subtlety documented for the executor so the GT is computed correctly). There are **two distinct units traps**: the `÷2π` angular↔ordinary conversion that pervades Q1/Q3/Q4, and the `α = h·(dν/dt)` (not `ħ`) energy-sweep-rate conversion in Q5 — both are real discriminators with corpus-true correct answers.

It is a true **compound-sequential chain**: Q2–Q5 all consume the Q1 Rabi frequency, Q4 consumes Q3's generalized splitting, and a wrong figure read in Q1 cascades through four later answers — the per-step-graded dependency structure the platform rewards — with Q6 deliberately isolated to test the Bloch/Born skill on its own (mirroring `case1`'s independent observables leaf).

It demands an explicit **frame + regime declaration** (Q0): the rotating frame at the drive frequency and the two-level / rotating-wave approximation, justified quantitatively by `Ω_R, |δ| ≪ ω_qubit` — a *substantive* declaration here, because the rotating-frame Hamiltonian is exactly what the corpus integrates, not a vacuous coordinate statement.

It separates **numerical vs closed-form answer formats**: most steps are clean closed forms the model can do by hand (Q1, Q3, Q4, Q6), but Q2 and Q5 are honestly *integrations of the two-level Schrödinger equation* in the corpus — the GT comes from an ODE solver — and the looser tolerance on the Landau–Zener leaf reflects the real ~2% ODE-vs-closed-form spread at its borderline near-adiabatic `Γ ≈ 0.70`, stumping a tool-less model on the exact converged numbers the way `case1`'s TOV turnover does.

And it builds in **never-stated discriminators** with real physical content — generalized vs bare Rabi once detuned, the Mollow-offset-equals-dressed-splitting identity, "minimum gap = Rabi energy so coupling = half-gap," the `h`-vs-`ħ` chirp conversion, the near-adiabatic Landau–Zener placement, and the half-angle Bloch parametrization — so a strong model is rewarded for volunteering the correct quantum-optics reasoning, not merely for arithmetic. Every numeric leaf is proven solvable by the named corpus functions (signatures and units verified against `data/File/physics_functions_01-06-2026.py`, and the full chain executed end-to-end), so the ground-truth engine can actually grade it.
