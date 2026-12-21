# Few-shot exemplar — Fluid Dynamics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the system prompt's example section. It teaches the generator (a) figure-as-data using a **schematic APPARATUS diagram** (a labeled Pitot-static + U-tube manometer sketch carrying INPUTS, never outputs) — the figure kind matplotlib cannot draw natively, so it exercises the patches/TikZ renderer lane of plan2 §9.5; (b) a long compound-sequential chain where each answer feeds the next; (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / GT-output leakage in the model-facing prompt); (d) regime/frame declaration where the physics demands it (incompressible low-Mach validity; probe-relative frame); and (e) the numerical-vs-closed-form answer-format discipline. It is grounded in the corpus `dynamical_problem` theme **"Pitot-static airspeed determination"** so the ground-truth engine can actually execute it.
>
> **Domain:** Fluid Dynamics — Aerodynamic Measurement / Incompressible Bernoulli flow
> **Corpus theme:** `Pitot-static airspeed determination` (+ one FEEDS_INTO hop into `Turbulent pipe-flow friction and head loss` via the shared `reynolds_number`, and into `Pipe network and continuity` via `flow_rate_from_velocity`)
> **figure_kind:** `GEOMETRY / APPARATUS` (Pitot-static probe with U-tube water manometer in a wind-tunnel test section; renderer = matplotlib patches or TikZ — NOT a data plot)
> **Format vehicle:** F2 — Case Study / Vignette
> **chain_disclosure:** explicit

---

## Dynamical problem

A Prandtl (Pitot-static) probe is mounted in the test section of a low-speed wind tunnel. Its nose port senses the stagnation (total) pressure and its ring of side ports senses the free-stream static pressure; the two are piped to the legs of a U-tube water manometer whose column deflection is the only directly-read measurement. From that single deflection the case builds the entire incompressible-flow measurement chain: the dynamic pressure, the stagnation pressure, the test-section airspeed, the model-chord Reynolds number (which selects the boundary-layer regime), a self-consistency check that the flow is genuinely incompressible (Mach number from the air state), the pressure coefficient at a surface tap on the test model, and finally the volumetric flow rate through the test section. The compound chain exercises the corpus functions `dynamic_pressure`, `stagnation_pressure` / `stagnation_pressure_fn`, `pitot_tube_velocity_incompressible`, `bernoulli_equation_no_gravity`, `reynolds_number`, `pressure_coefficient`, `pressure_coefficient_stagnation`, and `flow_rate_from_velocity`. The figure (the apparatus sketch) supplies the manometer deflection the student must extract off a labeled scale.

This is hard for an un-augmented model in the way case1 (TOV) is hard *for reasoning discipline*, not for arithmetic: the numbers are closed-form, but the case rewards the physics a strong model **volunteers without being told** — that the manometer relation `P0 − P = ρ_water·g·h` is what converts the read deflection into a dynamic pressure (and that the **air** density, not the manometer-liquid density, appears in the airspeed inversion); that the incompressible Pitot formula is only valid once the Mach number is checked to be ≪ 0.3; that the pressure coefficient is normalised by the free-stream **dynamic** pressure and is bounded above by the stagnation value of exactly 1; and the frame in which "airspeed" is defined. The deliberate confusers (a stale density from a prior run, a colleague's mercury-manometer mistake, and an SI-vs-mm / Pa-vs-kPa unit mismatch) are the discriminators.

---

## Figure (figure_spec)

**figure_kind:** `GEOMETRY / APPARATUS` — a schematic cross-section of the wind-tunnel test section showing the Pitot-static probe and its U-tube manometer, rendered as a clean publication-quality line schematic (engineering-drawing styling: solid duct walls, the probe body with a labeled nose total-port and side static-ports, two tubing runs to a U-tube, and a graduated scale beside the manometer). **Renderer:** matplotlib `patches` (rectangles for the duct/probe, `FancyArrow` for the flow-direction arrow, `Line2D` for tubing, a ticked vertical axis for the manometer scale) **or** TikZ. This is explicitly **not** a `DATA_PLOT` — it is the schematic-diagram lane of plan2 §9.5 that matplotlib's chart path cannot produce, so the exemplar shows the generator how an apparatus figure carries inputs. `role = data_source`.

**What the diagram shows.** Flow enters from the left (a single bold arrow labeled "flow"); the rectangular test-section duct is drawn in cross-section. A Prandtl probe protrudes into the flow with: a **nose port** annotated "total port → P₀" and a ring of **side ports** annotated "static ports → P". Two thin tubes run from the probe down to a **U-tube manometer** partly filled with water; the left and right liquid columns sit at different heights and a **graduated scale** (marked in millimetres, major ticks every 10 mm, minor every 2 mm, 0 at the lower meniscus) lets the reader measure the **height difference Δh between the two menisci**. The test model (a small airfoil section) sits downstream of the probe with one **surface pressure tap** annotated "tap A → P_A". The duct cross-section dimensions are dimensioned with extension/leader lines (width and height). The manometer's two columns are drawn to scale so the deflection is genuinely *read*, not printed; **no pressure value, no velocity, and no Δh number is printed on the figure** — only the scale against which Δh is measured.

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the model must read or use; NONE is a ground-truth output or any component/magnitude of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Manometer working liquid | water | — | sets ρ_man for the manometer relation |
| Manometer column deflection, Δh | **read off the mm scale** | mm | **figure-extraction target** (planted height ≈ 62.6 mm) |
| Test-section static (absolute) pressure, P | `91.80` | kPa | air-state input (absolute static pressure at the static ports) |
| Test-section air density, ρ_air | `1.112` | kg m⁻³ | air-state input |
| Air dynamic viscosity, μ | `1.81×10⁻⁵` | Pa·s | viscous input (for Reynolds number) |
| Model chord length, c | `150` | mm | characteristic length for Re |
| Test-section width × height | `305 × 305` | mm | cross-section geometry (for volumetric flow) |
| Surface tap A static (absolute) pressure, P_A | `90.881` | kPa | local pressure at model surface (for C_p) |

> Figure-extraction design: the student must **measure** the U-tube deflection Δh against the mm scale — locate the two menisci, read their heights, take the difference. The drawn deflection corresponds to ≈ 62.6 mm (this is the planted INPUT; it is recorded only in author notes and the `figure_extraction` rubric item, never printed on the figure). The scale is in **mm** while every pressure in the caption is in **kPa** — the model must carry the unit conversions itself (deliberate S6 mismatch; no inline equivalences provided).

**Hygiene note for the renderer.** The schematic must NOT display: any pressure value at the ports, the computed dynamic/stagnation pressure, the airspeed, the Reynolds or Mach number, the pressure coefficient, the flow rate, or the numeric Δh. It shows only the apparatus, the labeled port/tap identities, the dimensioned geometry, and the mm scale against which Δh is read. The static pressures and density in the caption are INPUTS; the manometer liquid is named (water) but its density is **not** printed — the model supplies ρ_water ≈ 998 kg m⁻³ and g from its own knowledge. (A common-error magnet — a mercury manometer — appears only in a colleague's note in the prompt body, never on the figure.)

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no formulas, no constant tables, no methodology notes, and zero ground-truth output values.

---

# Tunnel B Test Section — Pitot-Static Airspeed and Model Loading Work-up

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. Think, then write a single worked solution as a markdown response. Show the governing equations and your method, declare any frame and any flow-regime assumptions the physics requires, and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
You are the test engineer on a low-speed wind-tunnel campaign. A Prandtl (Pitot-static) probe is mounted on the centreline of the Tunnel B test section, ahead of a small airfoil model; the probe's total and static lines are connected to a U-tube water manometer. The apparatus and the manometer scale are shown in the schematic below. The air-data system is down, so airspeed must be worked up by hand from the manometer reading. The test-section air state for this run, the model geometry, and the reading from one surface pressure tap on the model are given in the figure caption.

This run is steady and the flow is low speed. Adopt the frame of the probe (the test-section frame in which the probe is at rest and the air streams past it); where a quantity depends on the flow regime, state and justify the regime you assume before using it.

![Tunnel B Pitot-static probe and U-tube manometer schematic](figure: apparatus_pitot_static_tunnelB.png)

*Figure 1 — Tunnel B test section (cross-section). A Prandtl probe senses total pressure at its nose port (P₀) and free-stream static pressure at its side ports (P); both lines run to a U-tube **water** manometer whose column deflection Δh is read against the millimetre scale shown. Downstream, the airfoil model carries surface pressure tap A. Run conditions: test-section static pressure P = 91.80 kPa (absolute); test-section air density ρ_air = 1.112 kg m⁻³; air dynamic viscosity μ = 1.81×10⁻⁵ Pa·s. Model chord c = 150 mm. Test section 305 mm × 305 mm. Surface tap A reads P_A = 90.881 kPa (absolute).*

A note from a colleague who set up the rig earlier is pinned to the console:

> From: R. Calderón (rig setup, 06:40)
> "Manometer's reading clean. Heads up — last week's run on this same probe logged the test-section air density at 1.225 kg/m³, so feel free to reuse that if you're in a hurry. Also I usually just take the speed straight from the column height with the manometer-liquid density — works out about the same. — RC"

A second note, from the model shop:

> From: model shop
> "Tap A is the upper-surface tap at 0.30c. The lower-surface tap (call it tap B) read 91.63 kPa absolute on the bench checkout last month — included for your records."

## Questions (answer all; show the equations, method, and reasoning for each)

**Q1.** From Figure 1, read the U-tube manometer column deflection Δh. Report it in millimetres and state how you located the two menisci on the scale.

**Q2.** Using your result from Q1, determine the free-stream **dynamic pressure** in the test section for this run. Report it in pascals. Show your work, and state explicitly which fluid's density sets the manometer relation and which fluid's density (if any) does not enter here.

**Q3.** Using your result from Q2 and the test-section static pressure, determine the **stagnation (total) pressure** sensed at the probe nose. Report it in pascals (absolute). Show your work.

**Q4.** Using your results from the preceding parts, determine the **air speed** of the flow past the probe. Report it in metres per second. Show your work, and state the frame in which this speed is defined.

**Q5.** Using your result from Q4, determine the **Reynolds number** of the flow over the airfoil model based on its chord. Report it as a dimensionless number, and state what boundary-layer regime this value implies for a smooth model. Show your work.

**Q6.** Demonstrate, using the test-section air state and your result from Q4, that the incompressible treatment used in the preceding parts is self-consistent — i.e. determine the flow **Mach number** and state the validity condition it must satisfy. Report the Mach number as a dimensionless value. Show your work.

**Q7.** Using your result from Q2 and the surface-tap reading, determine the **pressure coefficient at tap A** on the model. Report it as a dimensionless value, state what the corresponding pressure coefficient would be at a stagnation point on the same model, and comment on what the sign of your tap-A result indicates about the local flow. Show your work.

**Q8.** Using your result from Q4 and the test-section geometry, determine the **volumetric flow rate** through the test section. Report it in cubic metres per second. Show your work.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. Engine constants: the manometer relation and the air-state arithmetic use `g = 9.81 m/s²`, `ρ_water = 998.0 kg/m³`, specific gas constant `R_air = 287.05 J/(kg·K)`, `γ = 1.4`; model-facing constants are the standard textbook values, deviation ≪ grading tolerance. Inputs (working SI): `Δh = 0.0626 m` (figure read), `ρ_man = 998.0 kg/m³` (water), `P = 91 800 Pa` (static, absolute), `ρ_air = 1.112 kg/m³`, `μ = 1.81×10⁻⁵ Pa·s`, `c = 0.150 m`, `A = 0.305 × 0.305 = 0.093025 m²`, `P_A = 90 881 Pa`. Author check values below are the exact floats from the numeric verification (see verification note); the pipeline records each exact float and a per-item relative tolerance — these prove solvability, they are the rubric `expected`.

| Step | Corpus function | Inputs → Output (SI) | Depends on | Value (verified) |
|---|---|---|---|---|
| **S1 — figure extraction** | (read off Figure 1 scale) | manometer scale → **Δh** [m] | figure only | **Δh ≈ 0.0626 m (62.6 mm)** — planted meniscus separation; rubric `figure_extraction`, tol ±2 mm (one minor division) |
| **S2 — dynamic pressure** | `dynamic_pressure(rho, v)` **used as the manometer identity** `q = P₀ − P = ρ_water·g·Δh` | `ρ_water=998.0, g=9.81, Δh=0.0626` → `q` [Pa] | **S1** (Δh) | **q = 612.88 Pa**. (The corpus identity is q = ½ρ_air v²; here q is fixed first from the manometer head, then S4 inverts it. Cross-checked: `dynamic_pressure(1.112, v_S4)` reproduces 612.88 Pa.) |
| **S3 — stagnation pressure** | `stagnation_pressure(P_static, rho, v)` / `stagnation_pressure_fn(P_s, rho_s, v_s)` | `P₀ = P + q = 91 800 + 612.88` (equivalently `stagnation_pressure_fn(91800, 1.112, v_S4)`) → `P₀` [Pa abs] | **S2** (q), **S4** (v closes the corpus form) | **P₀ = 92 412.88 Pa (abs)** |
| **S4 — airspeed** | `pitot_tube_velocity_incompressible(P_stagnation, P_static, rho)` | `P_stagnation=92 412.88, P_static=91 800, rho=ρ_air=1.112` → `v` [m/s] | **S3** (P₀), **S2** (q = P₀−P) | **v = 33.20 m/s**. (Cross-check: v = √(2q/ρ_air) = √(2·612.88/1.112) = 33.20 m/s — identical.) |
| **S5 — Reynolds number** | `reynolds_number(rho, v, L_char, mu_visc)` | `rho=1.112, v=33.20, L_char=c=0.150, mu_visc=1.81e-5` → `Re` [—] | **S4** (v) | **Re = 3.06×10⁵** (3.0596×10⁵). Sub-5×10⁵ flat-plate transition ⇒ boundary layer predominantly **laminar** on a smooth chord. |
| **S6 — Mach check** | (closed-form from air state; `a = √(γ R_air T)`, `T = P/(ρ_air R_air)`, `M = v/a`) | `P=91 800, ρ_air=1.112` → `T = 287.59 K`, `a = 339.96 m/s`; with `v=33.20` → `M` [—] | **S4** (v), air state | **M = 0.0977 (≈ 0.10)**; validity condition **M ≲ 0.3** comfortably met ⇒ incompressible Bernoulli/Pitot treatment self-consistent. |
| **S7a — pressure coefficient at tap A** | `pressure_coefficient(P_local, P_inf, q_inf)` | `P_local=P_A=90 881, P_inf=P=91 800, q_inf=q=612.88` → `C_p` [—] | **S2** (q_inf) | **C_p,A = −1.499** (≈ −1.50): suction (local pressure below free-stream, flow accelerated above free-stream speed). |
| **S7b — stagnation pressure coefficient** | `pressure_coefficient_stagnation()` | (no args) → `1.0` | independent (theoretical anchor) | **C_p,stag = 1.0** exactly (incompressible upper bound; C_p ≤ 1 everywhere). |
| **S8 — volumetric flow rate** | `flow_rate_from_velocity(v_avg, A_cross)` | `v_avg=33.20, A_cross=0.093025` → `Q` [m³/s] | **S4** (v) | **Q = 3.088 m³/s** (33.2009 × 0.093025 = 3.0880 m³/s). |

**Verification note.** The chain was executed end-to-end and is self-consistent: q = 612.88 Pa → P₀ = 92 412.88 Pa → v = 33.20 m/s (two independent paths agree to machine precision: the Pitot inversion `√(2(P₀−P)/ρ_air)` and the dynamic-pressure inversion `√(2q/ρ_air)`) → Re = 3.06×10⁵ → M = 0.0977 (< 0.3 ✓) → C_p,A = −1.499 → Q = 3.088 m³/s. Surface tap A was chosen so C_p,A lands at a realistic moderate suction (≈ −1.5); the stagnation value is the exact constant 1.0.

**Cross-validation built into the GT package.** (i) S4's `v` reproduces S2's `q` via `dynamic_pressure(ρ_air, v) = ½·1.112·33.20² = 612.88 Pa` to <0.01% (independent corpus paths: manometer head vs the dynamic-pressure formula). (ii) `stagnation_pressure_fn(P, ρ_air, v)` and `P + q` both give P₀ = 92 412.88 Pa, cross-checking S3 against S2/S4. (iii) The Pitot identity `P₀ − P = q` ties S2↔S3↔S4 into one consistent triple. (iv) `bernoulli_equation_no_gravity(P₀, ρ_air, 0, v)` returns the static pressure P = 91 800 Pa (stagnation streamline brought from rest at the nose to speed v at the static ports), an independent corpus confirmation that the same Bernoulli constant underlies S2–S4.

**Dependency graph (FEEDS_INTO / explicit chain):** S1(figure) → S2 (q from Δh) → S3 (P₀ = P + q) → S4 (v from P₀, P, ρ_air); **S4 → S5** (Re), **S4 → S6** (Mach), **S4 → S8** (Q); **S2 → S7a** (C_p normalised by q); S7b independent (theoretical 1.0). This is a genuine compound-sequential chain: Q2 consumes the Q1 figure read, Q3 consumes Q2, Q4 consumes Q2/Q3, and Q5/Q6/Q8 each consume Q4 — an error in the figure read or in the manometer-fluid choice propagates through every downstream answer, and every intermediate is independently graded.

**Stressors planted (mapped to the taxonomy, never named in the prompt):**
- **S1 / S11 (conflicting source, stale value from a credible source):** R. Calderón's note offers last week's density `1.225 kg/m³`; the authoritative value for *this* run is the caption's `1.112 kg/m³`. Using 1.225 corrupts S4 (v), S5 (Re), S6 (M), S8 (Q). Resolution cue: the caption is the current run's measured state; the note is explicitly "last week's."
- **S4 / S11 (formula trap from a credible source):** Calderón's "take the speed straight from the column height with the manometer-liquid density" conflates the two densities — the **water** density sets the head `q = ρ_water·g·Δh`, but the **air** density is what appears in `v = √(2q/ρ_air)`. A model that uses ρ_water in the airspeed inversion gets v wrong by √(998/1.112) ≈ 30×.
- **S6 (unit / scale mismatch):** the manometer scale is in **mm**, all pressures are in **kPa**, q comes out in **Pa**; the model must convert (Δh to m, kPa to Pa) with no inline equivalences provided.
- **S2 / S13 (distractor / prior work):** the model-shop note's **tap B = 91.63 kPa** is a different tap (lower surface, "for your records"); it is irrelevant to every asked quantity and must be excluded. A mercury manometer is *not* used here — water is — and any mercury assumption (a classic reflex) is wrong.

**Rubric shape (mirrors case1 — per-component atomic items).**
- **figure_extraction (1):** Δh read off the scale, tol = ±2 mm (one minor division).
- **formula items (8, exact numeric GT, relative tol 0.02–0.05):** S2 q in Pa; S3 P₀ in Pa abs; S4 v in m/s; S5 Re (dimensionless); S6 M (dimensionless); S7a C_p,A (dimensionless); S7b C_p,stag = 1.0 (dimensionless, exact, tol tight); S8 Q in m³/s. (Each is one scalar leaf with its own `expected` + unit + tolerance.)
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - Used the **manometer relation** `P₀ − P = ρ_water·g·Δh` with the **water** density to obtain q (not the air density, not mercury).
  - Used the **air** density (not the manometer-liquid density) in the airspeed inversion `v = √(2q/ρ_air)`.
  - **Rejected the stale density** (1.225 kg/m³ from the prior-run note) in favour of the current run's 1.112 kg/m³.
  - Declared the **frame** (probe-relative / test-section frame) in which the airspeed is defined.
  - **Checked the incompressible regime** (computed or argued M ≲ 0.3) before trusting the Bernoulli/Pitot result — i.e. recognised the validity boundary rather than assuming it.
  - Normalised C_p by the **free-stream dynamic pressure** and stated the **C_p ≤ 1** bound (stagnation value exactly 1), reading the negative tap-A C_p as local suction / flow acceleration.
  - **Excluded the distractor** tap-B reading (and did not assume a mercury manometer).
  - Stated the boundary-layer **regime** implied by Re (sub-transition, laminar-dominant on a smooth chord) rather than asserting turbulence by default.

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, classic measurement scenario, and it complements the astrophysics DATA_PLOT exemplar by exercising the **schematic-apparatus figure** lane. **Figure-as-data (schematic kind):** the apparatus sketch is a real data source — Q1 forces the model to *measure* the U-tube deflection Δh against an unannotated mm scale (a `figure_extraction` graded against the planted meniscus separation ±one minor division), and the figure's labelled givens are strictly INPUTS, with every downstream pressure, speed, and coefficient deliberately withheld so no output leaks. It shows the generator that a figure need not be a matplotlib data plot — an engineering schematic (probe, tubing, U-tube, dimensioned duct, graduated scale) is the natural figure for this domain and carries its inputs through geometry and labels. **No leakage / R9 DATA-ONLY:** the model-facing prompt carries only raw data — port identities, an air-state caption, model geometry, a surface-tap reading, and two human notes — with no Bernoulli equation, no manometer formula, no constant table, and zero GT outputs (or components, magnitudes, or unit-equivalents) anywhere; the model must supply ρ_water, g, R_air, and γ from training. **Units discipline:** the manometer scale is in mm, the pressures in kPa, the dynamic pressure resolves in Pa, and the answers span Pa, m/s, dimensionless, and m³/s — a deliberate S6 mismatch the model reconciles itself with no inline conversions. **Regime/frame declaration:** the airspeed is frame-dependent (the prompt demands the probe-relative frame), and the entire incompressible treatment is regime-gated — Q6 explicitly makes the model *prove* M ≲ 0.3 rather than assume it, each declaration mapping to a never-stated method row. **Compound dependency:** it is a true 8-step sequential chain where Q2 consumes the Q1 figure read, Q3 consumes Q2, Q4 consumes Q2/Q3, and Q5/Q6/Q8 each consume Q4 (mirroring how the corpus functions literally take the prior result as input — `pitot_tube_velocity_incompressible` takes P₀, `reynolds_number` and `flow_rate_from_velocity` take v), so an error propagates and every intermediate is independently graded. **Credible-source confusers:** unlike a sterile data dump, the scenario embeds the two errors a real engineer faces — a stale density and a plausible-but-wrong "use the liquid density for the speed" shortcut, both from a credible colleague — so the model must discriminate by domain knowledge, not authority, exactly the S11 discipline the system prompt requires. **Numerical-vs-closed-form answer format:** every step here is closed-form (formula → substitution → number), so the ideal response must show clean substitution with canonical SI units and the right significant figures, and must *not* fabricate spurious precision — the contrast with case1's numerically-integrated TOV turnover teaches the generator that the answer-format rule adapts to whether the GT step is analytic or quadrature-based. The never-stated method items (which density goes where, the Mach validity gate, the C_p ≤ 1 bound, the distractor exclusion, the laminar-regime read of Re) are the reasoning discriminator a strong model volunteers even when the arithmetic itself is elementary.
