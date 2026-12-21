# Few-shot exemplar — Magnetohydrodynamics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the system prompt's example section. It teaches the generator (a) figure-as-data — a labeled FIELD_MAP / apparatus schematic of a curved coronal loop carrying INPUTS, never outputs; (b) a long compound-sequential chain where each answer feeds the next; (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / equation-of-state sheets / GT-output leakage in the model-facing prompt); (d) regime/frame/coordinate declaration where the physics demands it (ideal single-fluid MHD, low-vs-high beta, propagation angle relative to B, the rad/s-vs-Hz pitfall for the Alfven dispersion); and (e) the numerical-vs-closed-form answer-format discipline. It is grounded in the corpus `dynamical_problem` theme **"magnetic force balance: pressure, tension, J x B force and plasma beta"** with a single FEEDS_INTO hop into **"MHD wave modes and characteristic speeds (Alfven / fast / slow magnetosonic)"**, so the ground-truth engine can actually execute it.
>
> **Domain:** Magnetohydrodynamics — Solar MHD / coronal-loop force balance and wave transit
> **Corpus theme:** `magnetic force balance: pressure, tension, J x B force and plasma beta` (+ one FEEDS_INTO hop into `MHD wave modes and characteristic speeds (Alfven / fast / slow magnetosonic)`)
> **Corpus functions exercised (GT chain):** `magnetic_pressure`, `mhd_total_pressure_fn`, `mhd_beta_from_temperatures`, `magnetic_tension_force`, `jxb_force`, `alfven_velocity`, `fast_magnetosonic_speed`, `slow_magnetosonic_speed`, `alfven_wave_frequency`, `alfven_transit_time`
> **figure_kind:** `FIELD_MAP` / `APPARATUS` — a labeled schematic of a semicircular coronal magnetic-flux-loop slab with the field, current, and propagation-angle geometry (renderer = matplotlib patches: arc for the loop, arrows for B / J / k, an angle arc for theta; the geometry-bearing labels are the givens)
> **Format vehicle:** F2 — Case Study / Vignette
> **chain_disclosure:** explicit

---

## Dynamical problem

A coronal active-region magnetic-flux loop is idealised as a thin, semicircular tube of uniform plasma threaded by a uniform axial magnetic field. From the loop's measured field strength, plasma density, electron and ion temperatures, gas pressure, geometry (apex radius of curvature, footpoint-to-footpoint loop length) and the cross-field current it carries, the case first builds the **magnetostatic force budget** — magnetic pressure, total (gas + magnetic) pressure, plasma beta, the curvature-driven magnetic tension body force, and the magnitude of the J x B Lorentz body force — and then crosses one FEEDS_INTO hop into **MHD wave physics**: the Alfven speed set by that field and density, the fast and slow magnetosonic phase speeds for a wave launched at a stated angle to the loop axis, the angular frequency of a shear Alfven wave of given wavenumber, and finally the Alfven transit time along the loop (the fundamental dynamical clock that sets the observable kink-oscillation period). The compound chain exercises the ten corpus functions named above in a genuine feed-forward cascade: the field strength fans out into the magnetic pressure, the total pressure, the tension force and the Alfven speed; the Alfven speed feeds the two magnetosonic speeds, the Alfven dispersion frequency, and the transit time; the temperatures and density set the beta. The figure (a labeled loop schematic) supplies the loop geometry the student must read — the apex radius of curvature is printed only on the diagram and is required for the magnetic-tension step.

This is hard for an un-augmented model in the way case1 (TOV) and the other exemplars are: the two magnetosonic speeds are obtained by the corpus from the **numerically-solved magnetosonic biquadratic** `v^4 - (v_A^2 + c_s^2) v^2 + v_A^2 c_s^2 cos^2(theta) = 0` (via `numpy.roots`, not a hand-substituted radical), so a tool-less model must reproduce the quartic algebra; and the regime claims (low-beta magnetically dominated loop, the Friedrichs ordering `v_slow <= v_A|cos theta| <= v_fast`, the rad/s-not-Hz nature of the Alfven angular frequency, the force-free limit in which J x B would vanish) are never-stated physics the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `FIELD_MAP` / `APPARATUS` — a publication-quality schematic (NOT a data plot) of a single coronal magnetic-flux loop, rendered with matplotlib patches: a semicircular arc for the loop axis anchored at two photospheric footpoints on a horizontal "solar surface" line, a sequence of short arrowheads **along** the arc denoting the axial magnetic field B, a separate straight arrow at the apex denoting the local current-density direction J drawn **across** the field, a short straight arrow denoting the wavevector k launched from the apex, and a small angle arc between k and the local field direction marking theta. **Renderer:** matplotlib (`matplotlib.patches.Arc`, `FancyArrow`, `annotate`; `role = data_source`). It is generated **per case** from the fabricated INPUT values and renders **inputs and geometry only** — it must contain no magnetic pressure, no beta, no tension force, no J x B magnitude, no Alfven/magnetosonic speed, no frequency, no transit time, and no component, magnitude, or unit-equivalent of any of those outputs.

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure or caption) | Symbol | Value | Units | Role in chain |
|---|---|---|---|---|
| Apex radius of curvature of the loop axis (drawn as a radius line from the arc centre to the apex, annotated) | `R_c` | **5.0e7** | m | **figure_extraction**: read the apex radius off the schematic; feeds `magnetic_tension_force` |
| Axial magnetic field strength (label on the along-arc field arrows) | `B` | 1.2e-2 | T | feeds `magnetic_pressure`, `mhd_total_pressure_fn`, `mhd_beta_from_temperatures`, `magnetic_tension_force`, `jxb_force`, `alfven_velocity` |
| Loop length, footpoint to footpoint along the axis (caption) | `L` | 1.5e8 | m | feeds `alfven_transit_time` |
| Cross-field current-density magnitude (label on the J arrow) | `J_perp` | 3.0e-4 | A m⁻² | feeds `jxb_force` (the perpendicular current) |
| Wave propagation angle to the loop axis (the angle arc between k and B) | `theta` | 35 | degrees | feeds `fast_magnetosonic_speed`, `slow_magnetosonic_speed`, `alfven_wave_frequency` |

**Other inputs that live in the prompt data block (not on the figure):**

| Quantity | Symbol | Value | Units | Role |
|---|---|---|---|---|
| Plasma (electron) number density | `n_e` | 5.0e15 | m⁻³ | feeds `mhd_beta_from_temperatures`; sets mass density for `alfven_velocity` |
| Electron temperature | `T_e` | 2.0e6 | K | feeds `mhd_beta_from_temperatures` |
| Ion temperature | `T_i` | 1.8e6 | K | feeds `mhd_beta_from_temperatures` |
| Gas (thermal) pressure of the loop plasma | `P_g` | 2.4e-2 | Pa | feeds `mhd_total_pressure_fn` |
| Adiabatic sound speed of the loop plasma | `c_s` | 2.3e5 | m s⁻¹ | feeds `fast_magnetosonic_speed`, `slow_magnetosonic_speed` |
| Wavenumber of the launched shear Alfven wave | `k` | 6.0e-7 | m⁻¹ | feeds `alfven_wave_frequency` |

**Figure hygiene notes for the renderer (enforce at codegen):**
- The apex radius of curvature `R_c` appears **only** as the annotated radius line on the schematic — it must NOT also be printed in any table or sentence in the prompt (figure-first / chart-first rule). Every other input lives in the data block or on a clearly-input label (B, L, J_perp, theta), so the magnetic-tension step cannot be completed without reading the diagram.
- The schematic carries **no numeric axes** and **no length scale bar with derivable tick values** beyond the single annotated `R_c` and `L` labels; do not let the loop be measured pixel-wise to back out a hidden output.
- Equal visual weight on all labels; do not bold, colour, or enlarge `R_c`, `theta`, or any single given. The angle arc shows the symbol `theta` with its value; the field arrows show `B`; the current arrow shows `J_perp`; none is highlighted relative to the others.
- Do **not** draw any quantity that is an output: no "v_A =", no pressure value, no force vector length annotated with a number, no oscillation period. The J and k arrows are direction indicators only — their drawn lengths are not to scale and carry no magnitude.
- The density, temperatures, gas pressure, sound speed and wavenumber are NOT on the figure (they are not geometric); they live in the prompt data block.

**Why a FIELD_MAP and not a DATA_PLOT here.** The physics is a force-balance-and-geometry problem, so the natural figure is the apparatus/field schematic (the `Doc1` model in plan2.md §9.5: a labeled setup sketch with force/field arrows and an angle arc), not a spectrum or decay curve. The figure_extraction target — the apex radius of curvature — is a genuinely geometric quantity that only a diagram conveys naturally, exactly the role a free-body / apparatus figure plays in a real MHD qualifier problem.

---

## Model-facing prompt (the case the student sees)

> Render this as `prompt.md`. It contains **DATA ONLY** — no formulas, no constant tables (no mu_0 / k_B cheat-sheet, no plasma-beta or magnetosonic-dispersion worksheet, no equation of state), no derivations, and **no ground-truth output values or unit-equivalents** (R9). The apex radius of curvature lives only on the figure; every other input lives in the data block, so at most one source is named per question.

---

# Active-Region Coronal Loop AR-13776 — Magnetic Force Balance and Wave Transit

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. Think, then write a single worked solution as a markdown response. State the governing equations and your method, declare any frame / coordinate-system / regime choices the physics requires (in particular the MHD regime you are assuming, the direction convention for the magnetic field, and the propagation geometry), and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
A coronal magnetic-flux loop in active region AR-13776 has been observed by a space-based EUV imager and a coordinated spectrometer. The loop is well described as a thin, semicircular tube of uniform, fully ionized hydrogen plasma, threaded by a uniform magnetic field directed along the tube axis. Its geometry — the apex radius of curvature, the field direction along the arc, the cross-field current it carries, and the launch direction of an observed transverse wave — is summarised in the schematic below; the footpoint-to-footpoint loop length is given in the caption. The plasma conditions (density, electron and ion temperatures, gas pressure, sound speed) and an observed wave's wavenumber are listed in the data block beneath the figure.

Treat the loop plasma as a single ideal-MHD fluid, uniform along the tube, non-relativistic, and fully ionized (one electron per ion). Where a quantity depends on the direction of wave propagation relative to the field, use the launch angle shown on the schematic. Where a quantity depends on a frame or a coordinate choice, state your choice before computing it.

![Schematic of coronal loop AR-13776 — field, current, and wave geometry](figures/mhd_coronal_loop_schematic.png)

*Figure 1 — Semicircular coronal flux loop AR-13776 anchored at two photospheric footpoints. Arrowheads along the arc: axial magnetic field, strength B = 1.2×10⁻² T. Radius line from the arc centre to the apex: apex radius of curvature R_c (read its value from the annotation). Straight arrow across the field at the apex: cross-field current density, magnitude J⊥ = 3.0×10⁻⁴ A m⁻². Short arrow from the apex with an angle arc to the local field: wavevector of an observed transverse wave, launched at θ = 35° to the loop axis. Footpoint-to-footpoint loop length along the axis: L = 1.5×10⁸ m.*

## Loop plasma data (spectrometer + imager, this loop)

| Quantity | Value |
| --- | --- |
| Plasma number density (electron) | 5.0×10¹⁵ m⁻³ |
| Electron temperature | 2.0×10⁶ K |
| Ion temperature | 1.8×10⁶ K |
| Gas (thermal) pressure of the loop plasma | 2.4×10⁻² Pa |
| Adiabatic sound speed of the loop plasma | 2.3×10⁵ m s⁻¹ |
| Wavenumber of the observed transverse wave | 6.0×10⁻⁷ m⁻¹ |

## Deliverables

Answer the following in order. Each part builds on your earlier results; use your own results and do not re-introduce rounded intermediate placeholders. Show your full working for every part, and report each numerical answer in clearly labelled SI units, using scientific notation where the magnitude warrants it.

**Q1.** From the magnetic field strength on the schematic, determine the **magnetic pressure** of the loop field. Report it in SI units. Show your work.

**Q2.** Using the loop's gas pressure from the data block together with the same magnetic field, determine the **total pressure** of the magnetized plasma. Report it in SI units, and state which of the two contributions dominates. Show your work.

**Q3.** From the plasma number density and the two species temperatures in the data block, and the same magnetic field, determine the **plasma beta** of the loop. State explicitly the MHD regime this value places the loop in, and what that implies about whether the field or the gas controls the dynamics. Show your work.

**Q4.** The loop axis is curved. Using the field strength and the apex radius of curvature shown on the schematic, determine the **magnetic tension (curvature) body force per unit volume** at the apex, and state its direction. Show your work, and note how you read the radius of curvature from the figure.

**Q5.** At the apex the loop carries the cross-field current shown on the schematic, perpendicular to the local field. Determine the **magnitude of the Lorentz (J × B) body force per unit volume** there. Comment on what the force would be if the current were instead aligned with the field, and what such a configuration is called. Show your work.

**Q6.** From the same magnetic field and the plasma density, determine the **Alfven speed** of the loop. Show your work, and state the direction along which a shear Alfven wave carries energy.

**Q7.** For a magnetoacoustic wave launched at the angle to the loop axis shown on the schematic, and using your Alfven speed from Q6 together with the sound speed in the data block, determine the **fast magnetosonic phase speed** and the **slow magnetosonic phase speed**. Report both in SI units, and state the ordering of these two speeds relative to the field-projected Alfven speed. Show your method explicitly — state the governing dispersion relation and how you obtain its two magnetoacoustic roots. Show your work.

**Q8.** For the transverse wave whose wavenumber is given in the data block, launched at the same angle to the loop axis, and using your Alfven speed from Q6, determine the **angular frequency of the shear Alfven wave**. Report it in SI units, and be explicit about whether your answer is an angular frequency or a cyclic frequency and how the two differ. Show your work.

**Q9.** Using your Alfven speed from Q6 and the footpoint-to-footpoint loop length in the caption, determine the **Alfven transit time** along the loop. Report it in SI units, and comment in one line on how this timescale relates to the period of a global transverse (kink) oscillation of the loop. Show your work.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. Constants the **engine** uses (the model is NOT told these; it supplies them from training): vacuum permeability `mu_0 = 4*pi*1e-7 = 1.2566370614e-6 H/m` (the corpus module constant `mu_0`), Boltzmann constant `k_B = 1.380649e-23 J/K` (the corpus `k_B`). Mass density for the Alfven speed is formed from the given number density assuming fully-ionized hydrogen: `rho = n_e * m_p`, with the corpus proton mass `m_p = 1.67262192e-27 kg`, so `rho = 5.0e15 * 1.67262192e-27 = 8.3631e-12 kg/m^3` (author intermediate; the model is expected to make the same n_e -> rho closure). Angle conversion: `theta = 35 deg = 0.6108652 rad`. (The approximate values below are author checks at ~3-4 sig figs to prove solvability; the pipeline records the exact float and a per-component relative tolerance per the rubric — do NOT treat these as the rubric `expected`.)

> **Per-component tolerances** follow case1 conventions: **3 % relative** on directly-computed scalar outputs (magnetic pressure, total pressure, beta, tension force, |J x B|, Alfven speed, the two magnetosonic speeds, the Alfven angular frequency, the transit time); the J x B step is graded on the **vector magnitude** (`compare_kind: vector_norm`, abs floor on each component) since `jxb_force` returns a 3-vector; the regime label in Q3 is an enumerated method item (`enum_membership`), and the force-free recognition in Q5 and the Friedrichs-ordering statement in Q7 are boolean method items (`bool_exact`). Every step emits **one atomic rubric item per scalar leaf**.

| Step | Corpus function | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S0a — figure extraction** | (read off Figure 1) | annotated apex radius → `R_c` [m] | figure only | `R_c = 5.0e7 m` (rubric `figure_extraction`; graded value, tol 3 %) |
| **S0b — n_e → rho closure** | (author/model closure, not a standalone corpus call) | `rho = n_e * m_p = 5.0e15 * 1.67262192e-27` | data (`n_e`) | `rho ≈ 8.363e-12 kg/m^3` (intermediate feeding S6; not separately graded) |
| **S1 — magnetic pressure** | `magnetic_pressure(B=1.2e-2)` | `B=1.2e-2 T` → `P_B = B^2/(2 mu_0)` [Pa] | figure (`B`) | `P_B = (1.2e-2)^2 / (2·1.2566e-6) = 1.44e-4 / 2.5133e-6 ≈ **5.730e1 Pa**` (≈ 57.3 Pa) |
| **S2 — total pressure** | `mhd_total_pressure_fn(Pg=2.4e-2, B=1.2e-2)` | `Pg=2.4e-2 Pa, B=1.2e-2 T` → `P_tot = Pg + B^2/(2 mu_0)` [Pa] | data (`P_g`) + figure (`B`); reuses S1 magnetic term | `P_tot ≈ 2.4e-2 + 57.30 ≈ **5.732e1 Pa**` (the magnetic term overwhelmingly dominates; the gas pressure is a ~0.04 % correction → strongly magnetically dominated, low-beta loop). |
| **S3 — plasma beta** | `mhd_beta_from_temperatures(n_e=5.0e15, T_e=2.0e6, T_i=1.8e6, B=1.2e-2)` | → `beta = n_e k_B (T_e+T_i) / (B^2/(2 mu_0))` [dimensionless] | data (`n_e,T_e,T_i`) + figure (`B`) | `p_th = 5.0e15·1.380649e-23·3.8e6 ≈ 2.623e-1 Pa`; `beta = 0.2623 / 57.30 ≈ **4.58e-3**` (≈ 0.0046). **Regime leaf (enum):** beta ≪ 1 → the loop is **magnetically dominated / low-beta** (the field is stiff and nearly force-free; magnetic pressure and tension control the dynamics and the gas pressure is dynamically negligible, consistent with S2). `compare_kind: enum_membership ∈ {low_beta, order_unity, high_beta}` → expected `low_beta` (beta ≪ 1). *(Author note: this is the canonical low-beta corona; the discriminator in Q3 is that the model must state beta ≪ 1 and NOT confuse the loop with an order-unity or high-beta plasma, and must recognise the gas pressure is negligible in S2 — the opposite mistake to over-keeping it.)* |
| **S4 — magnetic tension force** | `magnetic_tension_force(B=1.2e-2, R_curvature=5.0e7)` | `B=1.2e-2 T, R_c=5.0e7 m` → `f_T = B^2/(mu_0 R_c)` [N/m^3] | figure (`B`, `R_c` via S0a) | `f_T = 1.44e-4 / (1.2566e-6·5.0e7) ≈ 1.44e-4 / 62.83 ≈ **2.29e-6 N/m^3**`, directed toward the local centre of curvature (downward at the apex). |
| **S5 — J x B Lorentz force** | `jxb_force(J=[0,0,3.0e-4], B=[1.2e-2,0,0])` | perpendicular current and field 3-vectors → `f = J x B` [N/m^3 vector] | figure (`J_perp`, `B`) | with J ⊥ B, `|f| = J_perp·B = 3.0e-4·1.2e-2 = **3.6e-6 N/m^3**` (vector `[0, -3.6e-6, 0]` for that input orientation; graded on the norm). **Boolean method leaf:** if J ∥ B the force is zero (force-free / Beltrami field) → expected `True`. |
| **S6 — Alfven speed** (FEEDS_INTO hop) | `alfven_velocity(B=1.2e-2, rho_mass=8.363e-12)` | `B=1.2e-2 T, rho=8.363e-12 kg/m^3` → `v_A = B/sqrt(mu_0 rho)` [m/s] | figure (`B`) + S0b (`rho` from `n_e`) | `v_A = 1.2e-2 / sqrt(1.2566e-6·8.363e-12) = 1.2e-2 / sqrt(1.0509e-17) = 1.2e-2 / 3.242e-9 ≈ **3.70e6 m/s**`. Energy propagates strictly along B. |
| **S7a — fast magnetosonic speed** (HARD CALCULUS) | `fast_magnetosonic_speed(v_A=3.7016e6, c_s=2.3e5, theta_kB=0.6108652, mode='fast')` | → larger root of `v^4-(v_A^2+c_s^2)v^2+v_A^2 c_s^2 cos^2 θ=0` [m/s] | **S6** (`v_A`) + data (`c_s`) | with `v_A≫c_s`, the fast root is only marginally above v_A ≈ **3.704e6 m/s** (obtained by `numpy.roots` on the biquadratic; the elementary radical is the author cross-check). |
| **S7b — slow magnetosonic speed** (HARD CALCULUS) | `slow_magnetosonic_speed(v_A=3.7016e6, c_s=2.3e5, theta_kB=0.6108652)` | → smaller root of the same biquadratic [m/s] | **S6** (`v_A`) + data (`c_s`) | in this low-`c_s/v_A` limit the slow root tends to `c_s·cos θ` ≈ **1.883e5 m/s** (= the `-` root). **Ordering boolean leaf:** the model must state `v_slow ≤ v_A|cos θ| ≤ v_fast` (Friedrichs ordering); `v_A|cos θ| ≈ 3.7016e6·0.8192 ≈ 3.032e6 m/s` sits between `v_slow≈1.88e5` and `v_fast≈3.70e6` → expected `True`. |
| **S8 — Alfven angular frequency** | `alfven_wave_frequency(k=6.0e-7, v_A=3.70e6, theta_kB=0.6108652)` | → `omega = k v_A cos θ` [rad/s] (corpus tags the return `Hz`) | **S6** (`v_A`) + data (`k`) | `omega = 6.0e-7·3.70e6·cos35° = 6.0e-7·3.70e6·0.8192 ≈ **1.82 rad/s**`. **Method leaf:** the model must report this as an *angular* frequency (rad/s), and note the cyclic frequency is `omega/2π ≈ 0.29 Hz` — the corpus `_return='Hz'` tag is the rad/s-vs-Hz pitfall; rad and the 2π are the discriminator (graded as a never-stated method item, not a separate number). |
| **S9 — Alfven transit time** | `alfven_transit_time(L=1.5e8, v_A=3.70e6)` | `L=1.5e8 m, v_A=3.70e6 m/s` → `tau_A = L/v_A` [s] | **S6** (`v_A`) + figure caption (`L`) | `tau_A = 1.5e8 / 3.70e6 ≈ **40.6 s**`. One-line note (graded method leaf): the global transverse (kink) standing-mode period is `P_kink = 2L/c_kink` with the kink speed `c_kink = v_A·sqrt(2/(1+rho_ext/rho_int))` slightly above `v_A`, so `tau_A` sets the order of the observed oscillation period. |

**Cross-validation built into the GT package.** (i) The Alfven speed S6 must satisfy `v_A = sqrt(2·u_B/rho)` where `u_B = magnetic_energy_fn(B)` is the magnetic energy density — an independent corpus path (`magnetic_energy_fn` returns `B^2/(2 mu_0) = P_B` from S1), so `v_A^2·rho/2` must equal `magnetic_pressure(B)` to <0.1 % (ties S6 ↔ S1). (ii) `mhd_wave_phase_diagram(v_A, c_s, theta)` returns the triple `(v_fast, v_alf, v_slow)` in one call; its `v_fast` and `v_slow` must equal the separate `fast_magnetosonic_speed` / `slow_magnetosonic_speed` outputs of S7 to integrator tolerance, and its `v_alf = v_A|cos θ|` cross-checks the Friedrichs-ordering boolean (engine-vs-engine agreement, the physics analogue of case1's `tov_equation`-vs-`tov_mass_radius_curve` check). (iii) The two functions' own `# check:` lines bound the regime: `fast_magnetosonic_speed`'s checkpoint (θ=π/2 ⇒ fast=sqrt(v_A^2+c_s^2), slow=0; θ=0 ⇒ fast=max(v_A,c_s), slow=min) and `jxb_force`'s checkpoint (J∥B ⇒ f=0; J⊥B ⇒ |f|=J·B) anchor S5 and S7.

**Dependency graph (proves compound-sequential solvability):**
```
figure(B) ─┬─► S1 (P_B) ───────────────► S2 (P_tot)  ◄── data(P_g)
           ├─► S3 (beta, regime) ◄── data(n_e,T_e,T_i)
           ├─► S4 (tension force) ◄── figure(R_c via S0a)
           ├─► S5 (|J x B|, force-free bool) ◄── figure(J_perp)
           └─► S6 (v_A) ◄── S0b: rho = n_e·m_p ◄── data(n_e)
                          │
                          ├─► S7a (v_fast) ┐
                          ├─► S7b (v_slow) ┤◄── data(c_s);  Friedrichs-ordering bool ties S7↔S6
                          ├─► S8  (omega)  ◄── data(k)
                          └─► S9  (tau_A)  ◄── figure caption(L)
   (engine x-checks: magnetic_energy_fn ⇄ S6/S1 ;  mhd_wave_phase_diagram ⇄ S7)
```
Every FEEDS_INTO hop above is one graded sub-question. S1→S2 reuses the magnetic-pressure term inside the total pressure; **S6 is the pivot** — the Alfven speed is computed once and consumed by S7a, S7b, S8 and S9, so an error in S6 propagates into four downstream answers (the "each answer unlocks the next" topology the platform grades step by step). The figure-extracted `R_c` is required for S4 and nothing else; the caption `L` is required for S9 and nothing else; the data-block `c_s`, `k`, density and temperatures enter exactly where shown. The two true roots are the figure/data givens (B, R_c, n_e, T_e, T_i, P_g, c_s, k, L, J_perp, theta); everything else is derived.

**Stressors:** none in this exemplar (kept clean like case1 and the other drafts, to isolate the figure-as-data + force-balance + wave-cascade mechanics for the few-shot reader). A production case would layer **S6 (unit/scale mismatch):** quote the field in gauss (120 G) and the density in cm⁻³ (5×10⁹ cm⁻³) so the model must convert to T and m⁻³ before any corpus call, and exploit the **rad/s-vs-Hz** tag on `alfven_wave_frequency` (give the wavenumber as an inverse Mm and ask for the period in seconds); **S2 (distractor):** list a neighbouring loop's field and length in an adjacent imager row, distinguishable only by the active-region sub-label; **S1 (conflicting sources):** an older spectrometer pass quoting a stale, hotter `T_e` superseded by the current pass; and **S11 (credible-but-wrong):** an observer's note asserting "this is a dense, cool footpoint loop, so beta is of order a few and the magnetic pressure can be neglected against the gas pressure" — wrong here because the computed beta is ≈ 5×10⁻³, so the loop is strongly magnetically dominated and it is the *gas* pressure that is negligible in S2 (the never-stated discriminator: the model must trust its own beta computation over the note). These would sit on top of this skeleton without changing any GT number (same seed).

---

## Why this is a good example

This exemplar teaches every discipline the physics factory must enforce at once, on a scenario any solar-MHD physicist would recognise as the standard coronal-loop force-balance-and-seismology calculation. **Units discipline is unavoidable and graded:** the chain spans tesla, pascals, a dimensionless beta, N m⁻³ for the two body-force densities, m s⁻¹ for three different wave speeds, the n_e → ρ = n_e·m_p mass-density closure the model must supply unprompted, the degrees → radians conversion for the propagation angle, and — the sharpest trap — the angular-frequency-versus-cyclic-frequency distinction on the Alfven dispersion, where the corpus itself tags `alfven_wave_frequency` with `_return='Hz'` even though it returns ω in rad/s, so the model must know that rad/s and Hz are the same base dimension and differ by 2π and must not mislabel ω as a frequency. **Figure-as-data is enforced, not decorative:** the apex radius of curvature exists only on the loop schematic (a `figure_extraction`), so the model must read the diagram to do Q4, and the figure is a true FIELD_MAP/apparatus sketch (field arrows along the arc, a cross-field current arrow, a wavevector with an angle arc) carrying strictly inputs — no pressure, beta, force, speed, frequency, or transit-time value, satisfying the recursive leakage gate down to unit-equivalents, and demonstrating the non-`DATA_PLOT` half of the figure taxonomy that mechanics/EM problems need. **Regime, frame, and geometry declaration are demanded up front and mapped to method rows:** the model must declare the ideal single-fluid MHD regime, classify the loop by its plasma beta (here a canonical low-beta, magnetically-dominated corona, beta ≈ 5×10⁻³ — and the discriminator is that the model must both compute it correctly and draw the right consequence in Q2, namely that the gas pressure is a negligible correction to the total pressure, the opposite of over-keeping it), declare the propagation geometry relative to B for the magnetosonic and dispersion steps, and recognise the force-free (J ∥ B ⇒ J × B = 0) limit in Q5 — each mapping one-to-one to a never-stated method rubric item exactly as case1's relativistic-TOV and stability items do. **Compound dependency is real and the hard-calculus step is genuine:** the field strength fans out into magnetic pressure, total pressure, tension force and Alfven speed; the Alfven speed is the single pivot consumed by both magnetosonic speeds, the Alfven angular frequency, and the transit time, so an error in Q6 propagates into four graded downstream answers; and the fast and slow speeds are obtained by the corpus from the **numerically-solved magnetosonic biquadratic** (`numpy.roots`, with the elementary radical kept only as an author cross-check and `mhd_wave_phase_diagram` required to agree), the physics analogue of case1's TOV integration, so a tool-less model is expected to reproduce the quartic algebra while a strong model nails it. Finally it models **numeric-answer format**: scientific notation for the ~10⁻²–10⁻⁶ pressures and force densities and the ~10⁶ m s⁻¹ speeds, a plain decimal for the order-unity beta and the ~40 s transit time, an enumerated regime label, the Friedrichs-ordering and force-free booleans, and the ω-in-rad/s answer with its Hz companion — each answer locked to a per-step tolerance, with the GT frozen from the exact corpus functions **before** any prose: the integrity chain the whole system depends on.
