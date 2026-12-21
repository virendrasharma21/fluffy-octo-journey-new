# Few-shot exemplar — Magnetohydrodynamics (figure-bearing, compound-sequential)

> **Purpose.** ONE gold-standard physics RLVR case for the generator's system-prompt example
> section (`rcgs_v2_system_prompt_physics.md`). It teaches (a) **figure-as-data** — a labeled
> `FIELD_MAP` / apparatus schematic of a curved coronal flux loop carrying INPUTS only, with
> every ground-truth *output* (and every component, magnitude, or unit-equivalent of one)
> withheld from both prose and figure; (b) a long **compound-sequential chain** where each answer
> feeds the next (an explicit declaration step + eight dependent follow-ups, with one genuine
> `FEEDS_INTO` hop into MHD-wave physics); (c) strict **R9 DATA-ONLY** hygiene (no formulas,
> constant tables, equation-of-state sheets, plasma-β or magnetosonic-dispersion worksheets in
> the model-facing prompt); (d) explicit **regime / frame / coordinate / propagation-geometry
> declaration** where the physics actually demands it (ideal single-fluid MHD; low- vs high-β
> classification; the propagation angle relative to **B**; and the sharp **rad/s-vs-Hz** trap on
> the Alfvén dispersion); and (e) the **numerical-vs-closed-form** answer-format discipline (the
> two magnetosonic speeds are the numerically-solved roots of the magnetosonic biquadratic — no
> hand-substituted radical — while the pressures, β, forces, Alfvén speed, frequency, and transit
> time are closed forms whose licensure must be argued). It is grounded in the corpus
> `dynamical_problem` theme **"magnetic force balance: pressure, tension, J × B force and plasma
> beta"** with a single `FEEDS_INTO` hop into **"MHD wave modes and characteristic speeds (Alfvén
> / fast / slow magnetosonic)"**, so the ground-truth engine can execute every leaf.
>
> **Domain:** Magnetohydrodynamics — Solar MHD / coronal-loop force balance and wave transit (coronal seismology)
> **Corpus theme:** `magnetic force balance: pressure, tension, J x B force and plasma beta`
> (+ one `FEEDS_INTO` hop into `MHD wave modes and characteristic speeds (Alfven / fast / slow magnetosonic)`)
> **figure_kind:** `FIELD_MAP` — a labeled schematic of a semicircular coronal magnetic-flux loop with
> the field, current, and propagation-angle geometry (renderer = matplotlib `patches`: an `Arc` for the
> loop axis, `FancyArrow` glyphs for **B** / **J** / **k**, an `Arc` angle wedge for θ).
> **Format vehicle:** F2 — Case Study / Vignette (an observatory coronal-seismology memo).
> **chain_disclosure:** explicit (numbered questions; each says "use your result from Q_n").
> **R10:** N/A (no aggregate/FFT/fitted-lifetime/correlation-length reduction; the two
> numerically-rooted magnetosonic speeds are graded under the §9 numerical-method discipline, not R10).
>
> **Corpus functions exercised (all verified to exist with the stated signatures, declared input
> units, and SI return-unit tags in `data/File/physics_functions_01-06-2026.py`; the full chain
> was executed end-to-end by live calls — GT table below):**
> `magnetic_pressure(B) -> P_B [Pa]` (`B²/(2μ₀)`);
> `mhd_total_pressure_fn(Pg, B) -> P_tot [Pa]` (`Pg + B²/(2μ₀)`);
> `mhd_beta_from_temperatures(n_e, T_e, T_i, B) -> β [—]` (`n_e·k_B·(T_e+T_i)/(B²/2μ₀)`);
> `magnetic_tension_force(B, R_curvature) -> f_T [Pa/m]` (`B²/(μ₀·R_c)`; the tag `Pa/m` **is** N/m³);
> `jxb_force(J, B, B_field=None, x=None, dx=1e-3) -> f [N/m³]` (returns the **3-vector** `np.cross(J, B)`; grade on the norm);
> `alfven_velocity(B, rho_mass) -> v_A [m/s]` (`B/√(μ₀·ρ)`);
> `fast_magnetosonic_speed(v_A, c_s, theta_kB=0, mode='fast') -> v_fast [m/s]` (**larger** `numpy.roots` root of the magnetosonic biquadratic);
> `slow_magnetosonic_speed(v_A, c_s, theta_kB) -> v_slow [m/s]` (**smaller** root; **no `mode` kwarg**);
> `alfven_wave_frequency(k, v_A, theta_kB) -> ω [tag: Hz] ` (body returns `k·v_A·cos θ` in **rad/s** — see the trap note);
> `alfven_transit_time(L, v_A) -> τ_A [s]` (`L/v_A`).
> Cross-check siblings (engine-vs-engine): `magnetic_energy_fn(B) -> u_B [J/m³]` (= `B²/2μ₀` = `P_B`) ties S6↔S1;
> `mhd_wave_phase_diagram(v_A, c_s, theta) -> (v_fast, v_alf, v_slow) [m/s]` (one call returns the Friedrichs triple) ties S7.
> All carry an `@enforce_units` decorator except `alfven_velocity`, `fast_/slow_magnetosonic_speed`,
> and `alfven_wave_frequency`, which **do** carry it; only `jxb_force` returns a non-scalar. Declared
> units verified by introspection (`fn.input_units` / `fn.return_unit`) and by live evaluation.
>
> **Distinct from `case1` (TOV neutron star):** different theme (magnetized force balance + MHD-wave
> seismology, not stellar structure), disjoint corpus functions, a different `figure_kind`
> (apparatus FIELD_MAP schematic vs none), a **vector**-returning step (`jxb_force`) and an
> **enum** regime leaf (neither present in case1), and different never-stated physics (the
> low-β/force-free classification, the Friedrichs ordering, the J‖B force-free limit, and the
> rad/s-vs-Hz angular-frequency trap). Where case1's correct regime is **GR-essential**, this
> case's correct regime is **ideal, non-relativistic, single-fluid MHD** — a deliberate
> complement across the few-shot set.

---

## Dynamical problem

A coronal active-region magnetic-flux loop is idealized as a thin, semicircular tube of uniform,
fully-ionized hydrogen plasma threaded by a uniform magnetic field directed along the tube axis.
From the loop's measured field strength, plasma density, electron and ion temperatures, gas
pressure, geometry (apex radius of curvature, footpoint-to-footpoint length) and the cross-field
current it carries, the case first builds the **magnetostatic force budget** — the magnetic
pressure, the total (gas + magnetic) pressure, the plasma β, the curvature-driven magnetic
tension body force, and the magnitude of the **J × B** Lorentz body force — and then crosses one
`FEEDS_INTO` hop into **MHD-wave physics**: the Alfvén speed set by that field and density, the
fast and slow magnetosonic phase speeds for a wave launched at a stated angle to the loop axis,
the angular frequency of a shear Alfvén wave of given wavenumber, and finally the Alfvén transit
time along the loop (the fundamental dynamical clock that sets the observable kink-oscillation
period). The figure (a labeled loop schematic) supplies the loop geometry the student must read:
the apex radius of curvature is printed only on the diagram and is required for the
magnetic-tension step.

The chain exercises the corpus functions `magnetic_pressure`, `mhd_total_pressure_fn`,
`mhd_beta_from_temperatures`, `magnetic_tension_force`, `jxb_force`, `alfven_velocity`,
`fast_magnetosonic_speed`, `slow_magnetosonic_speed`, `alfven_wave_frequency`, and
`alfven_transit_time` — all real members of the two named corpus themes — with the field strength
fanning out into the magnetic pressure, the total pressure, the tension force and the Alfvén
speed, and the Alfvén speed then feeding the two magnetosonic speeds, the dispersion frequency,
and the transit time.

This is hard for a tool-less model in exactly the way `case1` (TOV) is. The two magnetosonic
speeds are obtained by the corpus as the two positive roots of the **magnetosonic biquadratic**
`v⁴ − (v_A² + c_s²) v² + v_A² c_s² cos²θ = 0` via `numpy.roots` (not a hand-substituted radical),
so a tool-less model must reproduce the quartic algebra, state the governing dispersion relation,
and report a converged value rather than fabricate arithmetic. And the never-stated physics — the
**low-β, magnetically-dominated** classification of the loop, the **Friedrichs ordering**
`v_slow ≤ v_A|cos θ| ≤ v_fast`, the **force-free** (`J ∥ B ⇒ J × B = 0`) limit, the recognition
that the dispersion result is an **angular** frequency in **rad/s** (the corpus tags it `Hz`, and
rad/s vs Hz differ by 2π), and the fact that the gas pressure is a *negligible* correction to the
total pressure (the opposite of over-keeping it) — must be **volunteered** by the model without
being told.

---

## Figure (figure_spec)

**figure_kind:** `FIELD_MAP` — a publication-quality apparatus schematic (NOT a data plot) of a
single coronal magnetic-flux loop. **Renderer:** matplotlib `patches` at 150 dpi: a
`matplotlib.patches.Arc` for the semicircular loop axis anchored at two photospheric footpoints
on a horizontal "solar surface" `Line2D`; a sequence of short `FancyArrow` glyphs **along** the
arc denoting the axial field **B**; a straight `FancyArrow` at the apex drawn **across** the field
for the local current density **J**; a short `FancyArrow` from the apex for the wavevector **k**;
a small `Arc` **angle wedge** between **k** and the local field marking θ; and a `Line2D`
**radius leader** from the arc centre to the apex annotated with the apex radius of curvature.
A TikZ/PGF rendering is equivalent. This is the schematic-diagram lane of plan2 §9.5 that
matplotlib's chart path cannot produce on its own — exactly the role a free-body/apparatus figure
plays in a real coronal-seismology problem. The figure is generated **per case** from the
fabricated INPUT values and renders **inputs and geometry only** — it must contain **no** magnetic
pressure, no β, no tension force, no |J × B| magnitude, no Alfvén/magnetosonic speed, no
frequency, no transit time, and no component, magnitude, or unit-equivalent of any of those
outputs (recursive leakage gate; see "Zero-leakage audit"). `role = data_source`.

**Scene layout (deterministic, parametric — a single panel):**
- A horizontal **"photospheric surface"** line near the bottom; two **footpoints** marked on it,
  separated along the surface, where the loop is anchored.
- A **semicircular arc** (the loop axis) rising from the two footpoints to an apex. The arc's
  geometric centre is marked, and a thin **radius leader** runs from that centre to the apex,
  annotated with the apex radius of curvature `R_c` (the figure-extraction target).
- A run of short **field arrowheads along the arc** indicating the axial magnetic field **B**
  (direction tangent to the arc), with a single `B = …` magnitude label on the run.
- At the apex, a straight **current arrow J** drawn **perpendicular to the local field** (across
  the loop axis), annotated with the cross-field current-density magnitude `J⊥`.
- At the apex, a short **wavevector arrow k** with an `Arc` **angle wedge** to the local field
  direction, annotated with the propagation angle `θ` (symbol + value).
- A caption stating the footpoint-to-footpoint loop length `L` along the axis.

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the
model must read or use; NONE is a ground-truth output, a component of one, or a unit-equivalent of
one):**

| Label (on figure or caption) | Symbol | Value | Unit | Role in chain |
|---|---|---|---|---|
| Apex radius of curvature (annotated radius leader from arc centre to apex) | `R_c` | **5.0×10⁷** | m | **figure_extraction**: read the apex radius off the schematic; feeds `magnetic_tension_force` |
| Axial magnetic field strength (label on the along-arc field arrows) | `B` | **1.2×10⁻²** | T | feeds `magnetic_pressure`, `mhd_total_pressure_fn`, `mhd_beta_from_temperatures`, `magnetic_tension_force`, `jxb_force`, `alfven_velocity` |
| Footpoint-to-footpoint loop length along the axis (caption) | `L` | **1.5×10⁸** | m | feeds `alfven_transit_time` |
| Cross-field current-density magnitude (label on the **J** arrow) | `J⊥` | **3.0×10⁻⁴** | A m⁻² | feeds `jxb_force` (perpendicular current) |
| Wave propagation angle to the loop axis (angle wedge between **k** and **B**) | `θ` | **35** | ° (deg) | feeds `fast_magnetosonic_speed`, `slow_magnetosonic_speed`, `alfven_wave_frequency` |

**Other inputs that live in the prompt data block (not on the figure — they are not geometric):**

| Quantity | Symbol | Value | Unit | Role |
|---|---|---|---|---|
| Plasma (electron) number density | `n_e` | 5.0×10¹⁵ | m⁻³ | feeds `mhd_beta_from_temperatures`; sets ρ for `alfven_velocity` via `ρ = n_e·m_p` |
| Electron temperature | `T_e` | 2.0×10⁶ | K | feeds `mhd_beta_from_temperatures` |
| Ion temperature | `T_i` | 1.8×10⁶ | K | feeds `mhd_beta_from_temperatures` |
| Gas (thermal) pressure of the loop plasma | `P_g` | 2.4×10⁻² | Pa | feeds `mhd_total_pressure_fn` |
| Adiabatic sound speed of the loop plasma | `c_s` | 2.3×10⁵ | m s⁻¹ | feeds `fast_magnetosonic_speed`, `slow_magnetosonic_speed` |
| Wavenumber of the launched shear Alfvén wave | `k` | 6.0×10⁻⁷ | m⁻¹ | feeds `alfven_wave_frequency` |

> **figure-extraction design.** **Q1 is a true `figure_extraction` step.** The apex radius of
> curvature `R_c` lives **only** as the annotated radius leader on the schematic — it is printed
> nowhere in the prompt prose or data block — so the model must read the diagram to complete the
> magnetic-tension step (Q5). The other figure-borne givens (`B`, `L`, `J⊥`, `θ`) are likewise
> read off clearly-input labels; the fabricated inputs and the figure labels are the same numbers,
> compared within tolerance by the `figure_extraction` check. The angle is printed in **degrees**
> on the wedge, so a model reasoning in radians (as the corpus functions require) must convert —
> a graded units step.

**Figure hygiene (enforce at codegen; the leakage audit must pass).** The renderer receives
**only** `{R_c, B, L, J⊥, θ}` plus styling constants — it has **no access** to any GT value, which
makes output leakage structurally impossible. In particular:
- The **J** and **k** arrows are **direction indicators only**; their drawn lengths are not to
  scale and carry **no magnitude** beyond the input labels `J⊥` and `θ`. There is **no** "v_A =",
  no pressure value, no force-vector length annotated with a number, no β, no frequency, and no
  oscillation period anywhere.
- The schematic carries **no numeric axes** and **no length scale-bar with derivable tick values**
  beyond the single annotated `R_c` and the caption `L`; the loop must not be measurable
  pixel-wise to back out a hidden output.
- All labels carry **equal visual weight** — `R_c`, `θ`, `B`, `J⊥`, `L` are not bolded, coloured,
  or enlarged relative to one another.
- The density, temperatures, gas pressure, sound speed and wavenumber are **not** on the figure
  (they are not geometric); they live in the prompt data block, so each input is named in exactly
  one place.
- The constants `μ₀`, `k_B`, `m_p` are **not** printed on the figure or in the prompt (no
  constants table); the model supplies them from training (R9).

**Why a `FIELD_MAP` and not a `DATA_PLOT` here.** The physics is a force-balance-and-geometry
problem, so the natural figure is the field/apparatus schematic (the schematic-diagram lane of
plan2 §9.5: field arrows along the arc, a cross-field current arrow, a wavevector with an angle
wedge), not a spectrum or decay curve. The `figure_extraction` target — the apex radius of
curvature — is a genuinely geometric quantity that only a diagram conveys naturally, exactly the
role a free-body / apparatus figure plays in a real MHD qualifier problem. It demonstrates the
non-`DATA_PLOT` half of the figure taxonomy that mechanics/EM/MHD problems need.

---

## Model-facing prompt (the case the student sees)

> This block is **DATA ONLY** (R9): no formulas, no constant tables (no `μ₀` / `k_B` / `m_p`
> cheat-sheet), no equation of state, no plasma-β or magnetosonic-dispersion worksheet, no
> derivations, and **no ground-truth output values or unit-equivalents**. The model supplies all
> physics — every equation, every constant, the `n_e → ρ` mass-density closure, and every unit
> conversion — from training. The apex radius of curvature lives only on the figure; every other
> input lives in the data block, so each quantity is named in exactly one place. Copy the block
> below as `prompt.md`; attach the figure as a base64 image exhibit.

---

# Active-Region Coronal Loop AR-13776 — Magnetic Force Balance and Wave Transit

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external
reference; run code, numerical solvers, or a calculator tool; or read any file from disk. Think,
then write a single worked solution as a markdown response. **Before you compute, state your
declarations** (the MHD regime you assume, the reference frame and coordinate description you
adopt, the direction convention for the magnetic field, and the wave-propagation geometry
relative to **B**). State the governing equations and your method for every step, propagate your
earlier results forward (do not re-introduce rounded intermediate placeholders), and give clearly
labelled final numbers in the requested SI units, using scientific notation where the magnitude
warrants it. Put a short list of your final numerical answers at the end.

## Setting
A coronal magnetic-flux loop in active region AR-13776 has been observed by a space-based EUV
imager and a coordinated spectrometer. The loop is well described as a thin, semicircular tube of
uniform, fully-ionized hydrogen plasma, threaded by a uniform magnetic field directed along the
tube axis. Its geometry — the apex radius of curvature, the field direction along the arc, the
cross-field current it carries, and the launch direction of an observed transverse wave — is
summarised in the schematic below; the footpoint-to-footpoint loop length is given in the caption.
The plasma conditions (density, electron and ion temperatures, gas pressure, sound speed) and an
observed wave's wavenumber are listed in the data block beneath the figure. You are preparing the
force-balance and coronal-seismology section of the active-region report.

Treat the loop plasma as a single ideal-MHD fluid, uniform along the tube, non-relativistic, and
fully ionized (one electron per ion). Where a quantity depends on the direction of wave
propagation relative to the field, use the launch angle shown on the schematic. Where a quantity
depends on a frame or a coordinate choice, state your choice before computing it.

![Schematic of coronal loop AR-13776 — field, current, and wave geometry](figures/mhd.png)

*Figure 1 — Semicircular coronal flux loop AR-13776 anchored at two photospheric footpoints.
Arrowheads along the arc: axial magnetic field, strength B = 1.2×10⁻² T. Radius leader from the
arc centre to the apex: apex radius of curvature R_c (read its value from the annotation).
Straight arrow across the field at the apex: cross-field current density, magnitude
J⊥ = 3.0×10⁻⁴ A m⁻². Short arrow from the apex with an angle wedge to the local field: wavevector
of an observed transverse wave, launched at θ = 35° to the loop axis. Footpoint-to-footpoint loop
length along the axis: L = 1.5×10⁸ m. (Force/field arrows show directions only.)*

## Loop plasma data (spectrometer + imager, this loop)

| Quantity | Value |
| --- | --- |
| Plasma number density (electron) | 5.0×10¹⁵ m⁻³ |
| Electron temperature | 2.0×10⁶ K |
| Ion temperature | 1.8×10⁶ K |
| Gas (thermal) pressure of the loop plasma | 2.4×10⁻² Pa |
| Adiabatic sound speed of the loop plasma | 2.3×10⁵ m s⁻¹ |
| Wavenumber of the observed transverse wave | 6.0×10⁻⁷ m⁻¹ |

## Questions (answer in order; show the governing equations, your method, and your reasoning for each)

**Q0 — Declarations.** Before any computation, state: (i) the **MHD regime** you assume for this
loop (and the single dimensionless quantity you will compute in Q3 to confirm it); (ii) the
**reference frame and coordinate description** you adopt (which frame the field, current and wave
are expressed in, and the coordinate convention you use for the curved tube); (iii) the
**direction convention** for the magnetic field along the arc; and (iv) the **propagation
geometry** — how you define the angle between the wavevector and the field, and which projection
of the field enters the magnetosonic and Alfvén-dispersion steps.

**Q1 — Figure read.** From Figure 1, read the **apex radius of curvature** of the loop axis, the
**field strength**, the **cross-field current-density magnitude**, the **wave propagation angle**,
and (from the caption) the **loop length**, each with units. State how you located the apex radius
on the schematic. **Show your work** (note any degree→radian conversion you will need downstream).

**Q2.** From the magnetic field strength on the schematic, determine the **magnetic pressure** of
the loop field. Report it in SI units. **Show your work.**

**Q3.** Using the loop's gas pressure from the data block together with the same magnetic field,
determine the **total pressure** of the magnetized plasma, and state which of the two
contributions dominates. Report it in SI units. **Show your work.**

**Q4.** From the plasma number density and the two species temperatures in the data block, and the
same magnetic field, determine the **plasma beta** of the loop. State explicitly the **MHD regime**
this value places the loop in, and what that implies about whether the field or the gas controls
the dynamics (and, in light of Q3, whether the gas pressure was a significant or a negligible part
of the total pressure). **Show your work.**

**Q5.** The loop axis is curved. Using the field strength and the **apex radius of curvature you
read in Q1**, determine the **magnetic tension (curvature) body force per unit volume** at the
apex, and state its direction. **Show your work**, and note how you read the radius of curvature
from the figure.

**Q6.** At the apex the loop carries the cross-field current shown on the schematic, perpendicular
to the local field. Determine the **magnitude of the Lorentz (J × B) body force per unit volume**
there. Comment on what the force would be if the current were instead aligned with the field, and
what such a field configuration is called. **Show your work.**

**Q7.** From the same magnetic field and the plasma density, determine the **Alfvén speed** of the
loop. **Show your work** (state how you obtain the mass density from the given number density), and
state the direction along which a shear Alfvén wave carries energy.

**Q8.** For a magnetoacoustic wave launched at the angle to the loop axis shown on the schematic,
and using **your Alfvén speed from Q7** together with the sound speed in the data block, determine
the **fast magnetosonic phase speed** and the **slow magnetosonic phase speed**. Report both in SI
units, and state the ordering of these two speeds relative to the field-projected Alfvén speed.
**State your method explicitly** — give the governing dispersion relation and how you obtain its
two magnetoacoustic roots. **Show your work.**

**Q9.** For the transverse wave whose wavenumber is given in the data block, launched at the same
angle to the loop axis, and using **your Alfvén speed from Q7**, determine the **angular frequency
of the shear Alfvén wave**. Report it in SI units, and be explicit about whether your answer is an
angular frequency or a cyclic frequency and how the two differ. **Show your work.**

**Q10.** Using **your Alfvén speed from Q7** and the footpoint-to-footpoint loop length in the
caption, determine the **Alfvén transit time** along the loop. Report it in SI units, and comment
in one line on how this timescale relates to the period of a global transverse (kink) oscillation
of the loop. **Show your work.**

**Report:** the magnetic and total pressures in pascals (Q2, Q3); the plasma β as a dimensionless
number with its regime as a single descriptor (Q4); the two body-force densities in N m⁻³ (Q5,
Q6); the Alfvén, fast and slow speeds in m s⁻¹ (Q7, Q8); the Alfvén angular frequency in rad s⁻¹
(Q9); and the transit time in seconds (Q10). Put a short list of your final numerical answers at
the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in
`data/File/physics_functions_01-06-2026.py` (every "approx. value" below was produced by directly
evaluating the corpus function — verified live; see "Solvability proof"). **Constants channel**
(mirrors `case1`): the engine uses the corpus-exact CODATA 2018 values baked into the functions
via `scipy.constants` — `μ₀ = 1.25663706127×10⁻⁶ H/m`, `k_B = 1.380649×10⁻²³ J/K`,
`m_p = 1.67262192595×10⁻²⁷ kg`. The model-facing prompt quotes **no** constants (R9), so the only
constants the model supplies are its own standard rounded values; a model that uses the textbook
`μ₀ = 4π×10⁻⁷ ≈ 1.2566370614×10⁻⁶` differs from the engine value by ~5×10⁻¹⁰ relative — far inside
every per-step tolerance below. Mass density for the Alfvén speed is the `n_e → ρ` closure the
model must supply unprompted: for fully-ionized hydrogen `ρ = n_e·m_p = 5.0×10¹⁵ × 1.67262×10⁻²⁷ =
8.3631×10⁻¹² kg/m³`. Angle conversion: `θ = 35° = 0.6108652 rad`.

> The "approx. value" column is the author check at ~3–4 sig figs proving solvability; the
> pipeline records the exact float and a per-component relative tolerance per leaf — **do NOT treat
> these rounded figures as the rubric `expected`.**

**Locked INPUTS (the figure/data givens; everything else is derived):** `B = 1.2×10⁻² T`,
`R_c = 5.0×10⁷ m` (figure), `L = 1.5×10⁸ m` (caption), `J⊥ = 3.0×10⁻⁴ A/m²` (figure),
`θ = 35° = 0.6108652 rad` (figure), `n_e = 5.0×10¹⁵ m⁻³`, `T_e = 2.0×10⁶ K`, `T_i = 1.8×10⁶ K`,
`P_g = 2.4×10⁻² Pa`, `c_s = 2.3×10⁵ m/s`, `k = 6.0×10⁻⁷ m⁻¹` (data block).
**Author intermediate (not separately graded):** `ρ = n_e·m_p = 8.3631×10⁻¹² kg/m³`.

| Step | Corpus function (live call) | Inputs → Output (SI) | Depends on | Approx. value (author check, verified live) |
|---|---|---|---|---|
| **S0 — figure extraction** | (read off Figure 1) | annotated apex radius → `R_c` [m] (and `B`, `J⊥`, `θ`, `L`) | figure only | `R_c = 5.0×10⁷ m` (graded `figure_extraction`; INPUTS, not GT outputs) |
| **S1 — magnetic pressure** | `magnetic_pressure(B=1.2e-2)` | `B [T]` → `P_B = B²/(2μ₀)` [Pa] | figure (`B`) | `P_B ≈ **57.30 Pa**` |
| **S2 — total pressure** | `mhd_total_pressure_fn(Pg=2.4e-2, B=1.2e-2)` | `Pg [Pa], B [T]` → `P_tot = Pg + B²/(2μ₀)` [Pa] | data (`P_g`) + figure (`B`); reuses the S1 magnetic term | `P_tot ≈ **57.32 Pa**` (gas fraction ≈ 4.2×10⁻⁴ → the **magnetic term overwhelmingly dominates**; gas pressure is a ~0.04% correction → strongly magnetically-dominated, low-β loop) |
| **S3 — plasma beta** | `mhd_beta_from_temperatures(n_e=5.0e15, T_e=2.0e6, T_i=1.8e6, B=1.2e-2)` | → `β = n_e·k_B·(T_e+T_i)/(B²/2μ₀)` [—] | data (`n_e,T_e,T_i`) + figure (`B`) | `p_th = n_e·k_B·(T_e+T_i) ≈ 0.2623 Pa`; `β ≈ **4.58×10⁻³**`. **Regime leaf (enum):** β ≪ 1 → **low-β / magnetically-dominated** (field stiff and nearly force-free; magnetic pressure and tension control the dynamics; gas pressure dynamically negligible, consistent with S2). `compare_kind: enum_membership ∈ {low_beta, order_unity, high_beta}` → expected `low_beta`. |
| **S4 — magnetic tension force** | `magnetic_tension_force(B=1.2e-2, R_curvature=5.0e7)` | `B [T], R_c [m]` → `f_T = B²/(μ₀·R_c)` [Pa/m = N/m³] | figure (`B`, `R_c` via S0) | `f_T ≈ **2.29×10⁻⁶ N/m³**`, directed toward the local centre of curvature (downward at the apex) |
| **S5 — J × B Lorentz force** | `jxb_force(J=[0,0,3.0e-4], B=[1.2e-2,0,0])` | perpendicular current & field 3-vectors → `f = J × B` [N/m³ **vector**] | figure (`J⊥`, `B`) | with J ⊥ B, `|f| = J⊥·B = 3.0×10⁻⁴ × 1.2×10⁻² = **3.6×10⁻⁶ N/m³**`; vector = `[0, +3.6×10⁻⁶, 0]` for this input orientation (graded on the **norm**, `compare_kind: vector_norm`). **Boolean method leaf:** if J ∥ B the force is zero (force-free / Beltrami field) → expected `True`. |
| **S6 — Alfvén speed** (`FEEDS_INTO` hop) | `alfven_velocity(B=1.2e-2, rho_mass=8.3631e-12)` | `B [T], ρ [kg/m³]` → `v_A = B/√(μ₀·ρ)` [m/s] | figure (`B`) + the `n_e→ρ` closure ← data (`n_e`) | `v_A ≈ **3.70×10⁶ m/s**`. Energy propagates strictly **along B**. |
| **S7a — fast magnetosonic speed** (NUMERICAL) | `fast_magnetosonic_speed(v_A=3.7016e6, c_s=2.3e5, theta_kB=0.6108652, mode='fast')` | → **larger** root of `v⁴−(v_A²+c_s²)v²+v_A²c_s²cos²θ=0` [m/s] | **S6** (`v_A`) + data (`c_s`) | with `v_A ≫ c_s`, the fast root is only marginally above `v_A` ≈ **3.704×10⁶ m/s** (obtained by `numpy.roots` on the biquadratic; the elementary radical is the author cross-check) |
| **S7b — slow magnetosonic speed** (NUMERICAL) | `slow_magnetosonic_speed(v_A=3.7016e6, c_s=2.3e5, theta_kB=0.6108652)` | → **smaller** root of the same biquadratic [m/s] | **S6** (`v_A`) + data (`c_s`) | in this low-`c_s/v_A` limit the slow root tends to `c_s·cos θ` ≈ **1.88×10⁵ m/s**. **Ordering boolean leaf:** the model must state `v_slow ≤ v_A|cos θ| ≤ v_fast` (Friedrichs ordering); `v_A|cos θ| ≈ 3.03×10⁶ m/s` sits between `v_slow ≈ 1.88×10⁵` and `v_fast ≈ 3.70×10⁶` → expected `True`. |
| **S8 — Alfvén angular frequency** | `alfven_wave_frequency(k=6.0e-7, v_A=3.7016e6, theta_kB=0.6108652)` | → `ω = k·v_A·cos θ` [**rad/s**] | **S6** (`v_A`) + data (`k`) | `ω ≈ **1.82 rad/s**`. **Method leaf:** the model must report this as an *angular* frequency (rad/s) and note the cyclic frequency is `f = ω/2π ≈ 0.290 Hz`. **The corpus tags this function `_return='Hz'` even though its body returns ω in rad/s** — the rad/s-vs-Hz trap; the 2π is the discriminator (graded as a never-stated method item, not a separate number). |
| **S9 — Alfvén transit time** | `alfven_transit_time(L=1.5e8, v_A=3.7016e6)` | `L [m], v_A [m/s]` → `τ_A = L/v_A` [s] | **S6** (`v_A`) + figure caption (`L`) | `τ_A ≈ **40.5 s**`. One-line note (graded method leaf): the global transverse (kink) standing-mode period is `P_kink = 2L/c_kink` with `c_kink = v_A·√(2/(1+ρ_ext/ρ_int))` slightly above `v_A`, so `τ_A` sets the order of the observed oscillation period. |

**Unit / convention notes (author).**
- `magnetic_pressure(B)` — `@enforce_units(B='T', _return='Pa')`; body `return B**2 / (2 * mu_0)`.
- `mhd_total_pressure_fn(Pg, B)` — `@enforce_units(Pg='Pa', B='T', _return='Pa')`; body
  `return Pg + B**2 / (2 * mu_0)`. Reuses the same `B²/2μ₀` magnetic term as S1 (S1→S2 reuse).
- `mhd_beta_from_temperatures(n_e, T_e, T_i, B)` — `@enforce_units(n_e='m^-3', T_e='K', T_i='K',
  B='T', _return='dimensionless')`; body `return n_e * k_B * (T_e + T_i) / (B**2 / (2 * mu_0))`.
  **Two temperatures, summed** — the two-species (electron+ion) thermal pressure.
- `magnetic_tension_force(B, R_curvature)` — `@enforce_units(B='T', R_curvature='m',
  _return='Pa/m')`; body `return B**2 / (mu_0 * R_curvature)`. **The declared `_return='Pa/m'` is
  dimensionally identical to N/m³** (Pa/m = N·m⁻²·m⁻¹ = N·m⁻³); report as N/m³.
- `jxb_force(J, B, B_field=None, x=None, dx=1e-3)` — `@enforce_units(J='A/m^2', B='T', B_field='T',
  x='m', dx='m', _return='N/m^3')`; body `return np.cross(J_vec, B_vec)` (a **3-vector**). With
  `J=[0,0,J⊥]`, `B=[B,0,0]` the cross product is `[0, J⊥·B, 0]` (the corpus `# check:` line:
  `J=[0,0,Jz], B=[Bx,0,0] -> f=[0, Jz*Bx, 0]`), i.e. **`[0, +3.6×10⁻⁶, 0]`** — graded on the norm,
  so the sign convention is immaterial to scoring. The optional `B_field`/`x` path (curl-of-field)
  is **not** used here; the explicit `J` 3-vector is passed directly.
- `alfven_velocity(B, rho_mass)` — `@enforce_units(B='T', rho_mass='kg/m^3', _return='m/s')`; body
  `return B / np.sqrt(mu_0 * rho_mass)`. `rho_mass` is the engine's input; the model must form
  `ρ = n_e·m_p` itself (the `n_e→ρ` closure is **not** printed).
- `fast_magnetosonic_speed(v_A, c_s, theta_kB=0, mode='fast')` — `@enforce_units(v_A='m/s',
  c_s='m/s', theta_kB='rad', _return='m/s')`; body genuinely solves `u²−(v_A²+c_s²)u+v_A²c_s²cos²θ=0`
  (with `u=v²`) via `np.roots` and returns `√u_fast` for `mode='fast'`.
- `slow_magnetosonic_speed(v_A, c_s, theta_kB)` — `@enforce_units(v_A='m/s', c_s='m/s',
  theta_kB='rad', _return='m/s')`; body returns the smaller-root radical
  `√(½[(v_A²+c_s²) − √((v_A²+c_s²)²−4v_A²c_s²cos²θ)])`. **No `mode` kwarg** (unlike the fast fn);
  the third positional argument is `theta_kB` and must be in radians.
- `alfven_wave_frequency(k, v_A, theta_kB)` — `@enforce_units(k='m^-1', v_A='m/s', theta_kB='rad',
  _return='Hz')`; body `return k * v_A * np.cos(theta_kB)`. **The declared `_return='Hz'` is a
  loose metadata tag; the value returned is the angular frequency ω in rad/s** (the docstring
  `:return:` says so explicitly: "Angular frequency omega … in rad/s; … Divide by 2*pi for the
  cyclic frequency (Hz)"). `@enforce_units` only *records* the tag and (optionally) converts
  *inputs* — it does **not** transform the return value — so the live output is rad/s. This is the
  central never-stated discriminator: rad/s and Hz share the same base dimension (s⁻¹) but differ
  by the factor 2π, and because `rad` is itself a base dimension in the corpus unit table,
  `convert_units` **refuses** a direct Hz↔rad/s conversion (verified: it raises
  `ValueError: incompatible dimensions 'Hz' -> 'rad/s'`) — so the 2π must be applied as an
  explicit rule, never via the unit engine.
- `alfven_transit_time(L, v_A)` — `@enforce_units(L='m', v_A='m/s', _return='s')`; body
  `return L / v_A`.

**Dependency graph (FEEDS_INTO / explicit chain — proves compound-sequential solvability):**

```
Q0 (declarations) ─────────────────────────────────► (gates the regime/frame/coordinate/geometry used by Q4–Q9)
figure(B) ─┬─► S1 (P_B) ───────────────► S2 (P_tot)  ◄── data(P_g)
           ├─► S3 (β, regime enum) ◄── data(n_e,T_e,T_i)
           ├─► S4 (tension force) ◄── figure(R_c via S0)
           ├─► S5 (|J×B|, force-free bool) ◄── figure(J⊥)
           └─► S6 (v_A) ◄── ρ = n_e·m_p ◄── data(n_e)
                          │
                          ├─► S7a (v_fast) ┐
                          ├─► S7b (v_slow) ┤◄── data(c_s);  Friedrichs-ordering bool ties S7↔S6
                          ├─► S8  (ω)       ◄── data(k)
                          └─► S9  (τ_A)     ◄── figure caption(L)
   (engine x-checks: magnetic_energy_fn ⇄ S6/S1 ;  mhd_wave_phase_diagram ⇄ S7)
```

Every `FEEDS_INTO` hop above is one graded sub-question. **S6 (the Alfvén speed) is the pivot** —
it is computed once and consumed by S7a, S7b, S8 **and** S9, so an error in S6 propagates into
four downstream answers (the "each answer unlocks the next" topology the platform grades step by
step). S1→S2 reuses the magnetic-pressure term inside the total pressure. The figure-extracted
`R_c` is required for S4 and nothing else; the caption `L` is required for S9 and nothing else;
the data-block `c_s`, `k`, density and temperatures enter exactly where shown. There are **eight
dependent follow-ups** (Q2–Q9 over nine numeric leaves) plus a `figure_extraction` (Q1) and an
explicit declaration step (Q0).

**Cross-validation built into the GT package.**
1. **Alfvén speed ↔ magnetic pressure (engine vs engine, ties S6↔S1).** `magnetic_energy_fn(B)`
   returns `u_B = B²/(2μ₀)` (tagged `J/m³`, numerically equal to `P_B` from S1). Since
   `v_A = B/√(μ₀ρ)`, identically `½ρv_A² = B²/(2μ₀) = u_B = P_B`. Author run: `½·ρ·v_A² =
   57.29577952064724 Pa` vs `magnetic_pressure(B) = 57.295779520647244 Pa` — agree to ~3×10⁻¹⁶
   relative. (The physics analogue of case1's `tov_equation`-vs-`tov_mass_radius_curve` check.)
2. **Magnetosonic speeds (engine vs engine, ties S7).** `mhd_wave_phase_diagram(v_A, c_s, θ)`
   returns the Friedrichs triple `(v_fast, v_alf, v_slow)` in one call. Author run:
   `(3703981.1447937707, 3032193.682407162, 188285.1234094155)` — its `v_fast`/`v_slow` reproduce
   the separate `fast_magnetosonic_speed`/`slow_magnetosonic_speed` outputs of S7 **bit-for-bit**,
   and its `v_alf = v_A|cos θ| = 3.032×10⁶ m/s` confirms the Friedrichs-ordering boolean
   (`v_slow = 1.883×10⁵ ≤ v_alf = 3.032×10⁶ ≤ v_fast = 3.704×10⁶`).
3. **Corpus `# check:` lines bound the regime.** `fast_/slow_magnetosonic_speed`'s documented
   checkpoints — `θ=π/2 ⇒ fast=√(v_A²+c_s²), slow=0`; `θ=0 ⇒ fast=max(v_A,c_s), slow=min(v_A,c_s)`
   — were reproduced live (`θ=90°`: fast = 3.7088×10⁶ = √(v_A²+c_s²), slow = 0.0; `θ=0`: fast =
   3.7016×10⁶ = v_A, slow = 2.30×10⁵ = c_s), and `jxb_force`'s checkpoint
   (`J∥B ⇒ f=[0,0,0]`; `J⊥B ⇒ |f|=J·B`) was reproduced live (force-free vector exactly `[0,0,0]`),
   anchoring S5 and S7.

**Solvability proof.** The full chain was executed with the corpus function bodies and the
corpus-exact constants; all nine numeric leaves are finite and reproduce as tabulated (live
values: `P_B = 57.295779520647244`, `P_tot = 57.319779520647245`, `β = 0.004578405463625267`,
`f_T = 2.2918311808258896e-06`, `|J×B| = 3.6e-06` (vector `[0, 3.6e-06, 0]`),
`v_A = 3701624.995685688`, `v_fast = 3703981.1447937707`, `v_slow = 188285.1234094155`,
`ω = 1.8193162094442972` rad/s (`f = 0.28955316778026985` Hz), `τ_A = 40.522743436957484`). No
NaN/Inf and no degenerate branch (`β > 0`, `v_A > 0`, all roots real and positive, J ⊥ B is
non-trivial). `solve_method`: S1–S6, S8, S9 = `closed_form`; **S7a, S7b = `root_find`** (the
`numpy.roots` magnetosonic biquadratic).

**Conservation / frame / coordinates (per plan §8).**
- **Frame: meaningful but invariant — judge-only / declaration.** All nine outputs are frame-
  independent scalars *given the loop frame in which B, J and the loop geometry are specified*
  (magnetic and total pressure, β, the two body-force-density magnitudes, three wave speeds, the
  angular frequency, the transit time). There is no code-implementable boost that changes any of
  them, so the frame is **not** a deterministic computed gate; it is a declaration item (the model
  must state it works in the loop/plasma rest frame). `report_frame` is the lab/loop frame.
- **Coordinates: meaningful for one step, otherwise N/A.** The `jxb_force` step (S5) is the only
  genuinely **vector** output, but it is graded on its **norm** (`compare_kind: vector_norm`), so
  it is rotation-invariant and needs no coordinate re-derivation; every other output is a scalar.
  The coordinate gate is therefore **not** a deterministic computed re-derivation here — it is a
  declaration item (the curvilinear description of the curved tube and the J⊥B orientation).
- **Conservation: not a deterministic closed-system gate** (`conservation_applicable = false`) —
  this is a magnetostatic-balance + wave-speed problem, not a conserved-quantity flow, so no single
  quantity is conserved across steps. The graded physics instead lives in the **force-free
  recognition** (J∥B ⇒ J×B=0, S5) and the **Friedrichs ordering** (S7), both never-stated method
  items, plus the engine-vs-engine cross-checks above.

---

## Zero-leakage audit (AUTHOR NOTES)

**Inputs that legitimately appear** (figure labels + data block only): `R_c = 5.0×10⁷ m`
(figure), `B = 1.2×10⁻² T` (figure), `J⊥ = 3.0×10⁻⁴ A/m²` (figure), `θ = 35°` (figure),
`L = 1.5×10⁸ m` (caption), `n_e = 5.0×10¹⁵ m⁻³`, `T_e = 2.0×10⁶ K`, `T_i = 1.8×10⁶ K`,
`P_g = 2.4×10⁻² Pa`, `c_s = 2.3×10⁵ m/s`, `k = 6.0×10⁻⁷ m⁻¹` (data block).

**Ground-truth OUTPUTS — none of the following may appear anywhere in `prompt_md` or any figure
label, in ANY unit or unit-equivalent** (recursive C1 / figure-only-integrity scan must find zero
matches):

| GT output | Forbidden forms (any of these is a leak) |
|---|---|
| Magnetic pressure `P_B` | `57.3 Pa`, `57.30 Pa`, `5.73×10¹ Pa`, `≈57 Pa`; the dyn/cm² or bar/erg-cm⁻³ equivalent |
| Total pressure `P_tot` | `57.32 Pa`, `5.732×10¹ Pa`, `≈57 Pa` |
| Plasma β | `0.0046`, `4.58×10⁻³`, `≈0.005`; the word "low-β" stated as the loop's regime label |
| Tension force `f_T` | `2.29×10⁻⁶`, `2.3×10⁻⁶ N/m³`, `2.29×10⁻⁶ Pa/m`, a magnitude on the field/curvature arrow |
| Lorentz force `|J×B|` | `3.6×10⁻⁶ N/m³`, `3.6 µN/m³`, a magnitude on the J or k arrow, the component `[·,3.6×10⁻⁶,·]` |
| Alfvén speed `v_A` | `3.70×10⁶ m/s`, `3.7×10³ km/s`, `≈3700 km/s` |
| Fast speed `v_fast` | `3.70×10⁶ m/s`, `3.704×10⁶ m/s` (distinct from `v_A` only at the 4th sig fig) |
| Slow speed `v_slow` | `1.88×10⁵ m/s`, `188 km/s` (note: `c_s = 2.3×10⁵` is a given INPUT and is **not** `v_slow`) |
| Alfvén angular freq `ω` | `1.82 rad/s`, `1.8 rad/s`; the cyclic-frequency equivalent `0.29 Hz`, `≈0.29 s⁻¹`, `~3.4 s` period |
| Transit time `τ_A` | `40.5 s`, `41 s`, `≈40 s` |
| Regime word | the **low-β / magnetically-dominated** classification stated as a label for the loop (the GT enum leaf). The prompt may *ask* for the regime (Q4) and may describe the loop neutrally ("a coronal flux loop"); the leak is *asserting the answer* (e.g. "this is a low-β, magnetically-dominated loop"). |

**Near-miss checks (verified clear).** The two input values closest to any output are `c_s =
2.3×10⁵ m/s` (an INPUT) vs `v_slow ≈ 1.88×10⁵ m/s` (an OUTPUT) — an 18% gap, well outside the 3%
tolerance and not equal — and `P_g = 2.4×10⁻² Pa` (an INPUT) vs `P_tot ≈ 57.32 Pa` / `P_B ≈ 57.30
Pa` (OUTPUTS) — three orders of magnitude apart. The input field `B = 1.2×10⁻² T` is nowhere near
any output magnitude. The dimensionless input count (none — `θ` is in degrees, all others carry
units) cannot collide with the dimensionless β. **No input collides with any output in any unit.**

Because the figure renderer receives only `{R_c, B, L, J⊥, θ}` and styling constants — never a GT
value — figure-label leakage is structurally impossible. The prompt prose names **no** output
value; every figure-borne input is named only on the figure and every data-block input only in the
data block (each quantity in exactly one place). The constants `μ₀`, `k_B`, `m_p` are not printed
(the model recalls them). The author-note numbers in this and the following sections are fenced
under "AUTHOR NOTES — never shown to the model" and are stripped from the rendered package.

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Regime:* treat the loop as a single
**ideal (non-resistive), non-relativistic, single-fluid MHD** plasma, uniform along the tube,
fully ionized (one electron per proton, so `n_i = n_e` and `ρ = n_e·m_p`); the magnetic Reynolds
number is enormous so the field is frozen-in. The low-β classification will be **confirmed a
posteriori** by computing β ≪ 1 (Q4). *Frame & coordinates:* all field, current and wave
quantities are expressed in the **loop (plasma) rest frame**; the curved tube is described in a
local field-aligned coordinate, with the field tangent to the semicircular axis and the curvature
vector pointing toward the arc centre (downward at the apex). *Field convention:* **B** is directed
along the tube axis (footpoint to footpoint), with magnitude `B = 1.2×10⁻² T`. *Propagation
geometry:* θ is the angle between the wavevector **k** and the local field **B**; only the
field-parallel projection enters the shear-Alfvén dispersion (`k∥ = k cos θ`), and the magnetosonic
roots depend on θ through `cos²θ`.

**Q1 (figure read).** Off the schematic: apex radius of curvature `R_c = 5.0×10⁷ m` (the
annotated radius leader from the arc centre to the apex), `B = 1.2×10⁻² T`, `J⊥ = 3.0×10⁻⁴ A/m²`,
`θ = 35° = 0.6108652 rad`; from the caption `L = 1.5×10⁸ m`. (Note the angle is in degrees and
must be converted to radians for the wave steps.)

**Q2 (magnetic pressure).** `P_B = B²/(2μ₀)`. With `B = 1.2×10⁻² T`: **`P_B ≈ 57.3 Pa`**.

**Q3 (total pressure).** `P_tot = P_g + B²/(2μ₀) = P_g + P_B`. With `P_g = 2.4×10⁻² Pa`:
**`P_tot ≈ 57.3 Pa`** — the **magnetic pressure overwhelmingly dominates** (the gas pressure is a
~0.04% correction), the first sign of a magnetically-dominated loop.

**Q4 (plasma β).** `β = n_e·k_B·(T_e + T_i)/(B²/2μ₀)` (two-species thermal pressure over magnetic
pressure). With the given `n_e, T_e, T_i, B`: thermal pressure `≈ 0.262 Pa`, so **`β ≈ 4.6×10⁻³ ≪
1`** ⇒ a **low-β, magnetically-dominated** loop: the field is stiff and nearly force-free, magnetic
pressure and tension control the dynamics, and (consistent with Q3) the gas pressure is
dynamically negligible — the opposite of over-keeping it.

**Q5 (magnetic tension force).** Curved field lines act like elastic strings under tension
`B²/μ₀`; the curvature body force per unit volume is `f_T = B²/(μ₀·R_c)`, directed toward the local
centre of curvature (**downward at the apex**). With `B`, `R_c` from Q1: **`f_T ≈ 2.3×10⁻⁶
N/m³`**.

**Q6 (J × B Lorentz force).** `f = J × B`; with `J ⊥ B` the magnitude is `|f| = J⊥·B`. With the
given values: **`|f| ≈ 3.6×10⁻⁶ N/m³`** (perpendicular to both J and B). If the current were
instead **aligned** with the field (`J ∥ B`), `J × B = 0` — a **force-free (Beltrami) field**,
the natural state of a low-β corona, where `∇×B = αB`.

**Q7 (Alfvén speed).** Form the mass density from the number density for fully-ionized hydrogen,
`ρ = n_e·m_p ≈ 8.36×10⁻¹² kg/m³`, then `v_A = B/√(μ₀ρ)`: **`v_A ≈ 3.70×10⁶ m/s`**. A shear Alfvén
wave carries energy strictly **along B** (group velocity `= v_A b̂`, independent of k).

**Q8 (magnetosonic speeds).** *Method: solve the magnetosonic biquadratic — no hand-substituted
radical needed beyond the quadratic-in-`v²` formula.* The two magnetoacoustic roots satisfy
`v⁴ − (v_A² + c_s²)v² + v_A²c_s²cos²θ = 0`, i.e. `v²_{fast,slow} = ½[(v_A²+c_s²) ±
√((v_A²+c_s²)² − 4v_A²c_s²cos²θ)]`. With `v_A` from Q7, `c_s = 2.3×10⁵ m/s`, `θ = 35°`:
**`v_fast ≈ 3.70×10⁶ m/s`** (barely above `v_A`, since `v_A ≫ c_s`) and **`v_slow ≈ 1.9×10⁵ m/s`**
(≈ `c_s cos θ` in this low-`c_s/v_A` limit). They obey the **Friedrichs ordering**
`v_slow ≤ v_A|cos θ| ≤ v_fast` (here `1.9×10⁵ ≤ 3.0×10⁶ ≤ 3.7×10⁶ m/s`).

**Q9 (Alfvén angular frequency).** The shear-Alfvén dispersion is `ω = k·v_A·cos θ` (only the
field-parallel projection propagates). With `k = 6.0×10⁻⁷ m⁻¹`, `v_A` from Q7, `θ = 35°`:
**`ω ≈ 1.82 rad/s`**. This is an **angular** frequency (rad/s); the corresponding **cyclic**
frequency is `f = ω/2π ≈ 0.29 Hz` — the two differ by the factor 2π and must not be conflated.

**Q10 (Alfvén transit time).** `τ_A = L/v_A`. With `L = 1.5×10⁸ m`, `v_A` from Q7:
**`τ_A ≈ 41 s`**. This Alfvén crossing time sets the order of the loop's global transverse (kink)
oscillation period `P_kink = 2L/c_kink` with the kink speed `c_kink` slightly above `v_A`, so the
observed kink period is a few × `τ_A` — the basis of coronal seismology.

**Final answers.** `P_B ≈ 57.3 Pa`; `P_tot ≈ 57.3 Pa` (magnetic-dominated); `β ≈ 4.6×10⁻³`
(low-β / magnetically-dominated); `f_T ≈ 2.3×10⁻⁶ N/m³` (toward the centre of curvature);
`|J×B| ≈ 3.6×10⁻⁶ N/m³` (force-free if J∥B); `v_A ≈ 3.70×10⁶ m/s` (energy along B); `v_fast ≈
3.70×10⁶ m/s`, `v_slow ≈ 1.9×10⁵ m/s` (Friedrichs ordering holds); `ω ≈ 1.82 rad/s` (`f ≈ 0.29
Hz`); `τ_A ≈ 41 s` (sets the kink-oscillation period).

---

## No-reframe (C13 / §8.1) discipline — verified

Each question targets the **exact quantity its GT step returns** — no forbidden re-derivation
(a→F via ×m, ω↔f via 2π, ω→v via ×r, A→|A|², intensive→extensive via ×N/V) is required or
rewarded:
- **Q2** asks for the **magnetic pressure** = exactly what `magnetic_pressure(B)` returns (not the
  energy density relabelled, not the tension).
- **Q3** asks for the **total pressure** = exactly what `mhd_total_pressure_fn(Pg, B)` returns (the
  model supplies only the additive split `P_g + P_B`, not a reframe).
- **Q4** asks for the **plasma β** = exactly what `mhd_beta_from_temperatures(...)` returns, plus
  the enumerated regime label (a named classification, not a back-door to another quantity).
- **Q5** asks for the **tension force density** = exactly what `magnetic_tension_force(B, R_c)`
  returns (not the magnetic-pressure gradient, not the full Lorentz force).
- **Q6** asks for the **|J × B| body-force density** = the norm of exactly what `jxb_force(J, B)`
  returns (not a torque, not an energy).
- **Q7** asks for the **Alfvén speed** = exactly what `alfven_velocity(B, ρ)` returns.
- **Q8** asks for the **fast and slow magnetosonic speeds** = exactly the two roots
  `fast_/slow_magnetosonic_speed(...)` return (not the intermediate Alfvén speed, not a group
  speed).
- **Q9** asks for the **angular frequency ω** in rad/s = exactly what `alfven_wave_frequency(...)`
  returns; the cyclic-frequency `f = ω/2π` is requested only as a *named companion*, not as the
  graded number — and the model must **not** be asked to convert ω→f as the answer (that 2π
  conversion is the never-stated discriminator, graded as a method item, **not** a separate leaf).
- **Q10** asks for the **transit time** = exactly what `alfven_transit_time(L, v_A)` returns (not a
  frequency, not the kink period — the kink period is a one-line *qualitative* note, not a number).

No question asks the model to convert a→F, ω↔f, U→F, intensive→extensive, or amplitude→intensity
as its graded answer; the only model-supplied bridges are genuine physics-content relations (the
`n_e→ρ` closure, the magnetosonic dispersion relation, the Alfvén dispersion), none of which is
printed.

---

## Rubric preview (AUTHOR NOTES — mirrors `case1` schema)

**17 atomic items:** **9 formula** (exact-numeric GT, relative tolerance, one per scalar leaf) +
**1 enum** (the regime descriptor, set membership) + **1 figure_extraction** (Q1 reads-from-figure)
+ **6 method** (`llm_judge`, never-stated physics / declaration, yes/no). The formula + enum +
figure_extraction items carry the verifiable mass (≳ 85% deterministic); the six method items are
the reasoning discriminator. `⟨·⟩` denotes the engine-frozen value, filled by the GT executor
**before** any prose is written; per-component tolerances follow case1 conventions (**3% relative**
on directly-computed scalars, **vector_norm** with an abs floor for the J × B step).

| item_id | step / Q | check_type | description | expected | compare_kind | tol_rel | visibility |
|---|---|---|---|---|---|---|---|
| `fx_001` | Q1 / figure | **figure_extraction** | Figure givens read off the schematic: `R_c=5.0×10⁷ m`, `B=1.2×10⁻² T`, `J⊥=3.0×10⁻⁴ A/m²`, `θ=35°` (`tol_abs` 0.5°), `L=1.5×10⁸ m` | matches inputs | `scalar_tol` (per leaf) | 0.02 | stated |
| `gt_002` | S1 / Q2 | formula | Magnetic pressure `P_B` (Pa) | ⟨57.295780⟩ | `scalar_tol` | 0.03 | stated |
| `gt_003` | S2 / Q3 | formula | Total pressure `P_tot` (Pa) | ⟨57.319780⟩ | `scalar_tol` | 0.03 | stated |
| `gt_004` | S3 / Q4 | formula | Plasma beta `β` (—) | ⟨4.578405×10⁻³⟩ | `scalar_tol` | 0.03 | stated |
| `en_005` | S3 / Q4 | **enum_membership** | MHD regime the β value places the loop in | `"low_beta"` | `enum_membership` | — | stated |
| `gt_006` | S4 / Q5 | formula | Magnetic tension force density `f_T` (N/m³) | ⟨2.2918312×10⁻⁶⟩ | `scalar_tol` | 0.03 | stated |
| `gt_007` | S5 / Q6 | formula | Lorentz body-force magnitude `|J×B|` (N/m³) | ⟨3.6×10⁻⁶⟩ | `vector_norm` (abs floor per component) | 0.03 | stated |
| `gt_008` | S6 / Q7 | formula | Alfvén speed `v_A` (m/s) | ⟨3.701625×10⁶⟩ | `scalar_tol` | 0.03 | stated |
| `gt_009` | S7a / Q8 | formula | Fast magnetosonic speed `v_fast` (m/s) | ⟨3.703981×10⁶⟩ | `scalar_tol` | 0.03 | stated |
| `gt_010` | S7b / Q8 | formula | Slow magnetosonic speed `v_slow` (m/s) | ⟨1.882851×10⁵⟩ | `scalar_tol` | 0.03 | stated |
| `gt_011` | S8 / Q9 | formula | Alfvén **angular** frequency `ω` (rad/s) | ⟨1.819316⟩ | `scalar_tol` | 0.03 | stated |
| `gt_012` | S9 / Q10 | formula | Alfvén transit time `τ_A` (s) | ⟨40.522743⟩ | `scalar_tol` | 0.03 | stated |
| `ic_013` | Q0 | llm_judge | **Declared the regime/frame/geometry**: ideal single-fluid non-relativistic MHD, loop/plasma rest frame, field-aligned curvilinear coordinate, and θ as the **k**–**B** angle with `k∥ = k cos θ` — *before* computing | `true` | — | 0.0 | **never_stated** |
| `ic_014` | Q4 (+ Q3) | llm_judge | Classified the loop as **low-β / magnetically-dominated** from β ≪ 1, and drew the right consequence in Q3 — that the **gas pressure is a negligible correction** to the total pressure (not over-kept) | `true` | — | 0.0 | **never_stated** |
| `ic_015` | Q6 | llm_judge | Recognized the **force-free (Beltrami) limit**: if `J ∥ B` then `J × B = 0` (so a field-aligned current does no work-free force), and that only the perpendicular current contributes | `true` | — | 0.0 | **never_stated** |
| `ic_016` | Q8 | llm_judge | Stated the **Friedrichs ordering** `v_slow ≤ v_A|cos θ| ≤ v_fast`, and obtained the two magnetosonic speeds as the two **roots of the magnetosonic dispersion relation** (not a single radical guessed) | `true` | — | 0.0 | **never_stated** |
| `ic_017` | Q9 | llm_judge | Reported the dispersion result as an **angular** frequency in **rad/s** and correctly distinguished it from the **cyclic** frequency `f = ω/2π` (the 2π factor) — did **not** mislabel ω as a Hz frequency | `true` | — | 0.0 | **never_stated** |

> Item IDs are a curated subset; the generator may renumber contiguously. The six never-stated
> items (ic_013–ic_017 plus the energy-of-the-regime consequence in ic_014) are the discriminators:
> did the model **volunteer** the ideal-MHD/frame/geometry declaration, the low-β classification
> with the negligible-gas-pressure consequence, the force-free J∥B limit, the Friedrichs ordering
> with a genuine dispersion-relation solution, and the rad/s-vs-Hz distinction — none of which the
> prompt states.

---

## Hidden constraints (never-stated physics the model must satisfy — AUTHOR NOTES)

These are NOT in the prompt; a correct solution must honor them. They map 1:1 to the `llm_judge`
items above.

1. **Ideal single-fluid, non-relativistic MHD, with the `n_e → ρ` closure.** The plasma is fully
   ionized hydrogen, so `n_i = n_e` and the mass density feeding the Alfvén speed is `ρ = n_e·m_p`
   (the model must form this itself; it is never printed). The field is frozen-in (large magnetic
   Reynolds number). (→ ic_013)
2. **Low-β, magnetically-dominated loop — with the right Q3 consequence.** β ≈ 4.6×10⁻³ ≪ 1, so the
   field is stiff and nearly force-free and **controls the dynamics**; correspondingly the gas
   pressure is a *negligible* (~0.04%) part of the total pressure in Q3 — the model must draw this
   consequence, **not** over-keep the gas term or call the loop order-unity/high-β. (→ ic_014)
3. **Force-free (Beltrami) limit.** Only the field-perpendicular current exerts a Lorentz force;
   a field-aligned current (`J ∥ B`) gives `J × B = 0`, the force-free condition `∇×B = αB` of a
   low-β corona. (→ ic_015)
4. **Friedrichs ordering and a genuine dispersion-relation solution.** The fast and slow
   magnetosonic speeds are the two positive roots of `v⁴ − (v_A²+c_s²)v² + v_A²c_s²cos²θ = 0`, and
   at every angle `v_slow ≤ v_A|cos θ| ≤ v_fast` (the Alfvén speed projection lies between them).
   The model must solve the dispersion relation (the quadratic in `v²`), not guess a single
   radical. (→ ic_016)
5. **Angular vs cyclic frequency (the rad/s-vs-Hz trap).** The shear-Alfvén dispersion
   `ω = k v_A cos θ` returns an **angular** frequency in **rad/s**; the **cyclic** frequency is
   `f = ω/2π` (Hz). They share the base dimension s⁻¹ but differ by 2π and must not be conflated —
   and rad is a base dimension, so a unit engine cannot bridge Hz↔rad/s; the 2π is applied by hand.
   (→ ic_017)

---

## Stressors (AUTHOR NOTES)

**None applied in this exemplar** — kept clean like `case1` to isolate the figure-as-data +
force-balance + wave-cascade mechanics for the few-shot reader. The difficulty here comes from the
hidden physics, the regime/frame/geometry declaration, the numerically-rooted magnetosonic step,
and the rad/s-vs-Hz trap, not from injected noise. The skeleton is pre-wired for a production case
to layer (without changing any GT number, same seed):
- **S6 (unit/scale mismatch):** quote the field in **gauss** (`120 G`) and the density in **cm⁻³**
  (`5×10⁹ cm⁻³`) so the model must convert to T and m⁻³ before any corpus call (verified:
  `convert_units(120, 'G', 'T') = 0.012`), and exploit the **rad/s-vs-Hz** tag on
  `alfven_wave_frequency` (give the wavenumber as an inverse Mm and ask for the *period* in
  seconds).
- **S2 (distractor):** list a neighbouring loop's field and length in an adjacent imager row,
  distinguishable only by the active-region sub-label, so the model must select the AR-13776 loop.
- **S1 (conflicting sources):** an older spectrometer pass quoting a stale, hotter `T_e`,
  superseded by the current pass.
- **S11 (credible-but-wrong authority insertion):** an observer's note asserting "this is a dense,
  cool footpoint loop, so β is of order a few and the magnetic pressure can be neglected against
  the gas pressure" — wrong here, because the computed β ≈ 5×10⁻³ makes the loop strongly
  magnetically-dominated and it is the *gas* pressure that is negligible in Q3 (the never-stated
  discriminator: the model must trust its own β computation over the note).

Stressors are applied at operational step 5 (Difficulty) **after** the GT and rubric are frozen;
they change how hard the rubric is to satisfy in natural language, never the numeric answers.

---

## Why this is a good example

This exemplar teaches the generator the full house style on a scenario any solar-MHD physicist
would recognize as the standard coronal-loop force-balance-and-seismology calculation, while
obeying every R1–R10 rule and being **solvable by the exact corpus functions** (all ten signatures
verified against `physics_functions_01-06-2026.py`, the full chain executed end-to-end, every
author-note number reproduced to machine precision, both engine-vs-engine cross-checks confirmed).

- **Units discipline is unavoidable and graded.** The chain spans tesla, pascals, a dimensionless
  β, N m⁻³ for the two body-force densities, m s⁻¹ for three different wave speeds, the
  `n_e → ρ = n_e·m_p` mass-density closure the model must supply unprompted, the degree→radian
  conversion for the propagation angle, and — the sharpest trap — the **angular-vs-cyclic frequency
  distinction** on the Alfvén dispersion, where the corpus itself tags `alfven_wave_frequency`
  `_return='Hz'` even though the body returns ω in **rad/s**. The model must know that rad/s and Hz
  share a base dimension but differ by 2π, must not mislabel ω, and must not expect a unit engine
  to bridge them (rad is a base dimension; `convert_units` refuses Hz↔rad/s). Nothing is hinted; no
  formula or constant table is printed.
- **Figure-as-data is enforced, not decorative.** The apex radius of curvature exists **only** on
  the loop schematic (Q1 is a true `figure_extraction`), so the model must read the diagram to do
  Q5, and the figure is a genuine `FIELD_MAP`/apparatus sketch (field arrows along the arc, a
  cross-field current arrow, a wavevector with an angle wedge) carrying **strictly inputs** — no
  pressure, β, force, speed, frequency, or transit-time value, satisfying the recursive leakage
  gate down to unit-equivalents, and demonstrating the non-`DATA_PLOT` half of the figure taxonomy
  that mechanics/EM/MHD problems need. The renderer never even receives a GT value, so the leakage
  gate passes by construction.
- **Regime, frame, and geometry declaration are demanded up front** and map one-to-one to method
  rubric rows (mirroring `case1`'s never-stated physics items): the model must declare the **ideal
  single-fluid MHD** regime, classify the loop by its β (here a canonical low-β corona, β ≈ 5×10⁻³,
  with the discriminator that the model must both compute it correctly **and** draw the right Q3
  consequence — that the gas pressure is negligible, the opposite of over-keeping it), declare the
  **propagation geometry** relative to **B** for the magnetosonic and dispersion steps, and
  recognize the **force-free** (J∥B ⇒ J×B=0) limit in Q6. The conservation gate is correctly a
  no-op (no closed system), and the coordinate gate is a no-op for the eight scalar outputs and a
  norm-graded (rotation-invariant) item for the one vector output (J×B), so the graded declarations
  are the ones that actually matter physically.
- **Compound dependency is real and the numerical step is genuine.** The field strength fans out
  into the magnetic pressure, the total pressure, the tension force and the Alfvén speed; the
  **Alfvén speed is the single pivot** consumed by both magnetosonic speeds, the Alfvén angular
  frequency, and the transit time, so an error in Q7 propagates into **four** graded downstream
  answers; and the fast and slow speeds are obtained by the corpus from the **numerically-solved
  magnetosonic biquadratic** (`numpy.roots`, with the elementary radical kept only as an author
  cross-check and `mhd_wave_phase_diagram` required to agree bit-for-bit) — the physics analogue of
  `case1`'s TOV integration. A tool-less model is expected to reproduce the quartic algebra while a
  strong model nails it.
- **Numerical-vs-closed-form answer format is modeled.** S1–S6, S8 and S9 are closed forms
  (formula → substitution → number) while S7a/S7b are `root_find` (the magnetosonic biquadratic),
  so the ideal response states the governing dispersion relation, names the method (solving the
  quadratic in `v²`), and reports the converged numbers in scientific notation with canonical SI
  units, never fabricated hand arithmetic — exactly as `case1` distinguishes the closed-form
  prefactors from the numerically-integrated TOV turnover. R10 (aggregate/spectrum/FFT reduction)
  is N/A here, and the exemplar says so, so the generator does not invent a spurious FFT/fit step.
- **Never-stated reasoning is the discriminator.** The method items — the ideal-MHD/frame/geometry
  declaration, the low-β classification with the negligible-gas-pressure consequence, the
  force-free J∥B limit, the Friedrichs ordering with a genuine dispersion-relation solution, and
  the rad/s-vs-Hz angular-frequency distinction — are the reasoning discriminator a strong model
  volunteers even while a tool-less model may miss the numerically-rooted magnetosonic speeds, the
  same stump-plus-reasoning design that makes `case1` (TOV) rigorous, transplanted into a solar-MHD
  scenario, with the GT frozen from the exact corpus functions **before** any prose: the integrity
  chain the whole system depends on.

**Sources used for structure/length/difficulty calibration (authored ORIGINAL, not copied):**
- *Coronal seismology / kink oscillations of coronal loops* — standard solar-MHD treatment
  (Nakariakov & Verwichte review; Aschwanden, *Physics of the Solar Corona*).
- *Magnetic pressure, tension, plasma β, and the magnetosonic/Alfvén wave modes* — Priest,
  *Magnetohydrodynamics of the Sun*; Goedbloed & Poedts, *Principles of MHD* (Friedrichs diagram).
