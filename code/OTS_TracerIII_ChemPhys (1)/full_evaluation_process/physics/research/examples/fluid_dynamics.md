# Few-shot exemplar — Fluid Dynamics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** using a **schematic `GEOMETRY / APPARATUS` diagram** (a labeled Pitot-static probe + U-tube water-manometer sketch carrying INPUTS, never outputs) — the figure kind matplotlib cannot draw as a chart, so it exercises the patches/TikZ schematic renderer lane of plan2 §9.5; (b) a long **compound-sequential chain** where each answer feeds the next; (c) strict **R9 DATA-ONLY** hygiene (no equations, no constant/closure tables, no GT-output leakage — including unit-equivalents — in the model-facing prompt); (d) explicit **regime / frame** declaration where the physics demands it (incompressible low-Mach validity; probe-relative frame); and (e) the **numerical-vs-closed-form** answer-format discipline (here every step is closed-form, the deliberate contrast with the quadrature-based astrophysics/TOV cases). It is grounded in the corpus `dynamical_problem` theme **"Pitot-static airspeed determination"** so the ground-truth engine can execute every leaf by live calls to named corpus functions.
>
> **Domain:** Fluid Dynamics — Aerodynamic Measurement / Incompressible Bernoulli flow
> **Corpus theme:** `Pitot-static airspeed determination` (+ FEEDS_INTO hops: into the Reynolds/transition theme via `reynolds_number`, into the Mach/compressible theme via `speed_of_sound_ideal_gas`+`mach_number`, and into `Pipe network and continuity` via `flow_rate_from_velocity` — all real edges that consume the computed airspeed `v`).
> **figure_kind:** `GEOMETRY / APPARATUS` (Prandtl Pitot-static probe with a U-tube water manometer in a wind-tunnel test section; renderer = matplotlib `patches` or TikZ — explicitly **not** a data plot).
> **Format vehicle:** F2 — Case Study / Vignette.
> **chain_disclosure:** explicit (eight numbered questions, each consuming the prior result).
>
> **Corpus functions exercised (all verified to exist with the stated signatures, inputs, and SI return units in `data/File/physics_functions_01-06-2026.py`; each carries an `@enforce_units` decorator with exactly these unit annotations):**
> `pitot_tube_velocity_incompressible(P_stagnation, P_static, rho) -> v [m/s]` (`=√(2(P0−P)/ρ)`);
> `dynamic_pressure(rho, v) -> q [Pa]` (`=½ρv²`);
> `stagnation_pressure(P_static, rho, v) -> P0 [Pa]` (`=P+½ρv²`);
> `stagnation_pressure_fn(P_s, rho_s, v_s) -> P0 [Pa]` (`=P+½ρv²`, duplicate form for cross-check);
> `bernoulli_equation_no_gravity(P1, rho, v1, v2) -> P2 [Pa]` (`=P1+½ρ(v1²−v2²)`);
> `reynolds_number(rho, v, L_char, mu_visc) -> Re [dimensionless]` (`=ρvL/μ`);
> `speed_of_sound_ideal_gas(gamma_ratio, T, M_molar) -> a [m/s]` (`=√(γ R_gas T / M_molar)`, **universal `R_gas` and molar mass `M_molar` in kg/mol**);
> `mach_number(v_object, v_sound) -> Ma [dimensionless]` (`=v/a`);
> `pressure_coefficient(P_local, P_inf, q_inf) -> Cp [dimensionless]` (`=(P_local−P_inf)/q_inf`);
> `pressure_coefficient_stagnation() -> 1.0 [dimensionless]` (no args; the exact incompressible upper bound);
> `flow_rate_from_velocity(v_avg, A_cross) -> Q [m³/s]` (`=v·A`).
>
> The **"Model-facing prompt"** block is the only part the student model sees. Everything under **"Ground-truth chain"**, **"Ideal-response sketch"**, and **"Why this is a good example"** is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A Prandtl (Pitot-static) probe is mounted on the centreline of a low-speed wind-tunnel test section ahead of a small airfoil model. The nose port senses the stagnation (total) pressure `P0`, the ring of side ports senses the free-stream static pressure `P`, and the two lines are piped to the legs of a **U-tube water manometer** whose column deflection `Δh` is the only directly-read measurement. From that single deflection the case builds the entire incompressible-flow measurement chain: the test-section **airspeed**, the free-stream **dynamic pressure**, the **stagnation pressure** at the nose, the model-chord **Reynolds number** (which selects the boundary-layer regime), a self-consistency check that the flow is genuinely incompressible (the flow **Mach number** from the air state), the **pressure coefficient** at a surface tap on the model (with its theoretical stagnation anchor), and finally the **volumetric flow rate** through the test section. The figure — the apparatus sketch — supplies the manometer deflection the student must extract off a labeled millimetre scale.

This is hard for a tool-less model in the way case1 (TOV) is hard *for reasoning discipline*, not arithmetic: the numbers are closed-form, but the case rewards the physics a strong model **volunteers without being told** — that the hydrostatic manometer relation `ΔP = ρ_water·g·Δh` is what converts the read deflection into a usable differential pressure (and that the **water** density sets that head while the **air** density, not the manometer-liquid density, appears in the Pitot speed inversion); that the incompressible Pitot treatment is licensed only once the Mach number is shown to be `≪ 0.3`; that the pressure coefficient is normalised by the free-stream **dynamic** pressure and is bounded above by the stagnation value of exactly 1; and the frame in which "airspeed" is defined. The deliberate confusers — a stale density from a prior run, a colleague's "use the liquid density for the speed" shortcut, an SI-vs-mm / Pa-vs-kPa unit mismatch, and an irrelevant second tap — are the discriminators.

---

## Figure (figure_spec)

**figure_kind:** `GEOMETRY / APPARATUS` — a schematic cross-section of the wind-tunnel test section showing the Pitot-static probe and its U-tube manometer, rendered as a clean publication-quality line schematic (engineering-drawing styling: solid duct walls, the probe body with a labeled nose total-port and side static-ports, two tubing runs to a U-tube, and a graduated scale beside the manometer). **Renderer:** matplotlib `patches` (`Rectangle` for the duct/probe body, `FancyArrow` for the flow-direction arrow, `Line2D` for the tubing runs and meniscus levels, a ticked vertical axis for the manometer scale, `annotate` for the port/tap labels and dimension leaders) **or** TikZ. This is explicitly **not** a `DATA_PLOT` — it is the schematic-diagram lane of plan2 §9.5 that matplotlib's chart path cannot produce, so the exemplar shows the generator how an apparatus figure carries inputs through geometry and labels. `role = data_source`.

**What the diagram shows.** Flow enters from the left (a single bold arrow labelled "flow"); the rectangular test-section duct is drawn in cross-section. A Prandtl probe protrudes into the flow with a **nose port** annotated "total port → P₀" and a ring of **side ports** annotated "static ports → P". Two thin tubes run from the probe down to a **U-tube manometer** partly filled with water; the left and right liquid columns sit at different heights, and a **graduated scale** (marked in millimetres, major ticks every 10 mm, minor every 2 mm, 0 at the lower meniscus) lets the reader measure the **height difference Δh between the two menisci**. The test model (a small airfoil section) sits downstream of the probe with one **surface pressure tap** annotated "tap A → P_A". The duct cross-section is dimensioned with extension/leader lines (width and height). The manometer's two columns are drawn to scale so the deflection is genuinely *read*, not printed; **no pressure value, no velocity, and no Δh number is printed on the figure** — only the scale against which Δh is measured.

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the model must read or use; NONE is a ground-truth output, nor any component, magnitude, ratio, or unit-equivalent of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Manometer working liquid | water | — | names the fluid whose density sets the manometer head (`ρ_water` itself is **not** printed — the model supplies it) |
| Manometer column deflection, Δh | **read off the mm scale** | mm | **figure-extraction target** (planted meniscus separation ≈ 62.6 mm) |
| Test-section static (absolute) pressure, P | `91.80` | kPa | air-state input (absolute static pressure at the static ports) |
| Test-section air density, ρ_air | `1.112` | kg m⁻³ | air-state input |
| Air dynamic viscosity, μ | `1.81×10⁻⁵` | Pa·s | viscous input (for the Reynolds number) |
| Model chord length, c | `150` | mm | characteristic length for Re |
| Test-section width × height | `305 × 305` | mm | cross-section geometry (for volumetric flow) |
| Surface tap A static (absolute) pressure, P_A | `90.881` | kPa | local pressure at the model surface (for C_p) |

> **Figure-extraction design.** The student must **measure** the U-tube deflection Δh against the mm scale — locate the two menisci, read their heights, take the difference. The drawn deflection corresponds to ≈ 62.6 mm (this is the planted INPUT; it is recorded only in author notes and the `figure_extraction` rubric item, never printed on the figure). The scale is in **mm** while every pressure in the caption is in **kPa** and the dynamic pressure resolves in **Pa** — the model must carry the unit conversions itself (deliberate S6 mismatch; no inline equivalences provided). [`check_type = figure_extraction`]

**Hygiene note for the renderer (R9 / §9.5).** The schematic must NOT display: any pressure value at the ports, the dynamic or stagnation pressure, the airspeed, the Reynolds or Mach number, the pressure coefficient, the flow rate, or the numeric Δh. It shows only the apparatus, the labelled port/tap identities, the dimensioned geometry, and the mm scale against which Δh is read. The static pressures, density, viscosity, chord and section size in the caption are INPUTS; the manometer liquid is named (water) but **its density is not printed** — the model supplies `ρ_water ≈ 998 kg/m³` and `g` from its own knowledge. The recursive leakage audit (C1 / §10) must scan every numeric leaf (including the SI↔kPa↔Pa unit-equivalents of all GT outputs) and find nothing in the figure labels or caption. (A common-error magnet — a mercury manometer — and a stale density appear only as a colleague's note in the prompt body, never on the figure.)

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no equations, no constant tables, no methodology notes, and zero ground-truth output values (in any unit). The figure is attached as an image exhibit.

---

# Tunnel B Test Section — Pitot-Static Airspeed and Model Loading Work-up

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. You may only think and then write a single worked solution as a markdown response. Show the governing equations and your method, **declare any frame and any flow-regime assumptions the physics requires before you use them**, and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
You are the test engineer on a low-speed wind-tunnel campaign. A Prandtl (Pitot-static) probe is mounted on the centreline of the Tunnel B test section, ahead of a small airfoil model; the probe's total and static lines are connected to a U-tube water manometer. The apparatus and the manometer scale are shown in the schematic below. The air-data system is down, so airspeed must be worked up by hand from the manometer reading. The test-section air state for this run, the model geometry, and the reading from one surface pressure tap on the model are given in the figure caption.

This run is steady and the flow is low speed. Adopt the frame of the probe (the test-section frame in which the probe is at rest and the air streams past it); where a quantity depends on the flow regime, state and justify the regime you assume before using it.

![Tunnel B Pitot-static probe and U-tube manometer schematic](figures/fluid_dynamics.png)

*Figure 1 — Tunnel B test section (cross-section). A Prandtl probe senses total pressure at its nose port (P₀) and free-stream static pressure at its side ports (P); both lines run to a U-tube **water** manometer whose column deflection Δh is read against the millimetre scale shown. Downstream, the airfoil model carries surface pressure tap A. Run conditions: test-section static pressure P = 91.80 kPa (absolute); test-section air density ρ_air = 1.112 kg m⁻³; air dynamic viscosity μ = 1.81×10⁻⁵ Pa·s. Model chord c = 150 mm. Test section 305 mm × 305 mm. Surface tap A reads P_A = 90.881 kPa (absolute).*

A note from a colleague who set up the rig earlier is pinned to the console:

> From: R. Calderón (rig setup, 06:40)
> "Manometer's reading clean. Heads up — last week's run on this same probe logged the test-section air density at 1.225 kg/m³, so feel free to reuse that if you're in a hurry. Also I usually just take the speed straight from the column height with the manometer-liquid density — works out about the same. — RC"

A second note, from the model shop:

> From: model shop
> "Tap A is the upper-surface tap at 0.30c. The lower-surface tap (call it tap B) read 91.63 kPa absolute on the bench checkout last month — included for your records."

## Questions (answer all eight in order; show the equations, method, and reasoning for each)

**Q1.** From Figure 1, read the U-tube manometer column deflection Δh. Report it in millimetres and state how you located the two menisci on the scale.

**Q2.** Using your result from Q1, determine the **air speed** of the flow past the probe. Report it in metres per second. Show your work, state explicitly which fluid's density converts the column deflection into the working pressure difference and which fluid's density enters the speed inversion, and state the frame in which this speed is defined.

**Q3.** Using your result from Q2, determine the free-stream **dynamic pressure** in the test section for this run. Report it in pascals. Show your work.

**Q4.** Using your results from the preceding parts, determine the **stagnation (total) pressure** sensed at the probe nose. Report it in pascals (absolute). Show your work.

**Q5.** Using your result from Q2, determine the **Reynolds number** of the flow over the airfoil model based on its chord. Report it as a dimensionless number, and state what boundary-layer regime this value implies for a smooth model. Show your work.

**Q6.** Demonstrate, using the test-section air state and your result from Q2, that the incompressible treatment used in the preceding parts is self-consistent — i.e. determine the flow **Mach number** and state the validity condition it must satisfy. Report the Mach number as a dimensionless value. Show your work (including how you obtain the local temperature and speed of sound from the given air state).

**Q7.** Using your result from Q3 and the surface-tap reading, determine the **pressure coefficient at tap A** on the model. Report it as a dimensionless value, state what the corresponding pressure coefficient would be at a stagnation point on the same model, and comment on what the sign of your tap-A result indicates about the local flow. Show your work.

**Q8.** Using your result from Q2 and the test-section geometry, determine the **volumetric flow rate** through the test section. Report it in cubic metres per second. Show your work.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT is computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. Engine constants (author side): `g = 9.81 m/s²`, `ρ_water = 998.0 kg/m³`, universal gas constant `R_gas = const.R = 8.314462618 J/(mol·K)` (scipy CODATA, as the module's `R_gas`), dry-air molar mass `M_air = 0.0289647 kg/mol` (so the specific constant `R_gas/M_air = 287.055 J/(kg·K)`), `γ = 1.4`. The model-facing prompt quotes **no** constants (R9), so the only constants the model supplies are its own standard values (`ρ_water ≈ 998`, `g ≈ 9.81`, `R_specific ≈ 287`, `γ = 1.4`); their rounding shifts every result by ≲ 0.1 % relative — far inside the grading tolerances below.

**Locked inputs (working SI):** `Δh = 0.0626 m` (figure read), `ρ_man = ρ_water = 998.0 kg/m³`, `P = 91 800 Pa` (static, absolute), `ρ_air = 1.112 kg/m³`, `μ = 1.81×10⁻⁵ Pa·s`, `c = 0.150 m`, `A = 0.305 × 0.305 = 0.093025 m²`, `P_A = 90 881 Pa`.

> **Grounding note (the key correction).** The manometer relation `ΔP = ρ_water·g·Δh` is *textbook hydrostatics the model must supply from training* — there is intentionally **no corpus function for `ρgh`**, so this conversion is graded as a **never-stated method item**, not as a corpus GT step. The model assembles the stagnation/static pressure pair `(P0 = P + ΔP, P)` from this and then the **corpus chain proper begins at the airspeed**. The dynamic-pressure and stagnation-pressure GT *values* are then produced by corpus functions that take the corpus-computed `v` (`dynamic_pressure(ρ_air, v)`, `stagnation_pressure(P, ρ_air, v)`) — exactly the `y_as_x` / FEEDS_INTO pattern in which `pitot_tube_velocity_incompressible` produces `v` and the Bernoulli/dynamic-pressure forms consume it. This ordering is fully forward and non-circular: `Δh → ΔP (model) → v (corpus) → {q, P0, Re, Ma, C_p, Q} (corpus)`.

> The "approx. value" column is the author check at ~5 sig figs proving solvability; the pipeline records the exact float and a per-item relative tolerance — **do NOT treat these as the rubric `expected`.**

| Step | Corpus function (live call) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1 — figure extraction** | (read off Figure 1 scale) | manometer scale → **Δh** [m] | figure only | **Δh ≈ 0.0626 m (62.6 mm)** — planted meniscus separation; `figure_extraction`, tol ±2 mm (one minor division). INPUT, not a GT output. |
| **S2 — airspeed** | `pitot_tube_velocity_incompressible(P_stagnation, P_static, rho)` | model first forms `ΔP = ρ_water·g·Δh = 998·9.81·0.0626 = 612.88 Pa` (hydrostatics, **not** a corpus call) and `P_stagnation = P + ΔP = 92 412.88`; then `(P_stagnation=92 412.88, P_static=91 800, rho=ρ_air=1.112)` → `v` [m/s] | **S1** (Δh) | **v = 33.201 m/s** (`=√(2·612.88/1.112)`) |
| **S3 — dynamic pressure** | `dynamic_pressure(rho, v)` | `(rho=ρ_air=1.112, v=33.201)` → `q` [Pa] | **S2** (v) | **q = 612.88 Pa** (`=½·1.112·33.201²`; identical to the manometer head ΔP — independent corpus confirmation of S2) |
| **S4 — stagnation pressure** | `stagnation_pressure(P_static, rho, v)` (and `stagnation_pressure_fn(P_s, rho_s, v_s)` as a duplicate cross-check) | `(P_static=91 800, rho=ρ_air=1.112, v=33.201)` → `P0` [Pa abs] | **S2** (v), **S3** (q) | **P0 = 92 412.88 Pa (abs)** (`=P + q`; matches the value assembled in S2) |
| **S5 — Reynolds number** | `reynolds_number(rho, v, L_char, mu_visc)` | `(rho=1.112, v=33.201, L_char=c=0.150, mu_visc=1.81e-5)` → `Re` [—] | **S2** (v) | **Re = 3.0596×10⁵**. Below the flat-plate transition `Re_x ~ 5×10⁵` ⇒ boundary layer predominantly **laminar** on a smooth chord. |
| **S6 — Mach check** | `speed_of_sound_ideal_gas(gamma_ratio, T, M_molar)` then `mach_number(v_object, v_sound)` | model first forms `T = P/(ρ_air·R_specific) = 91 800/(1.112·287.055) = 287.59 K` (ideal-gas state, **not** a corpus call); then `speed_of_sound_ideal_gas(1.4, 287.59, 0.0289647)` → `a = 339.96 m/s`; then `mach_number(33.201, 339.96)` → `Ma` [—] | **S2** (v), air state | **a = 339.96 m/s**, **Ma = 0.0977 (≈ 0.10)**; validity condition **Ma ≲ 0.3** comfortably met ⇒ incompressible Bernoulli/Pitot treatment self-consistent. |
| **S7a — pressure coefficient at tap A** | `pressure_coefficient(P_local, P_inf, q_inf)` | `(P_local=P_A=90 881, P_inf=P=91 800, q_inf=q=612.88)` → `C_p` [—] | **S3** (q_inf) | **C_p,A = −1.4995** (≈ −1.50): suction (local pressure below free-stream, flow accelerated above free-stream speed). |
| **S7b — stagnation pressure coefficient** | `pressure_coefficient_stagnation()` | (no args) → `1.0` | independent (theoretical anchor) | **C_p,stag = 1.0** exactly (incompressible upper bound; C_p ≤ 1 everywhere). |
| **S8 — volumetric flow rate** | `flow_rate_from_velocity(v_avg, A_cross)` | `(v_avg=33.201, A_cross=0.093025)` → `Q` [m³/s] | **S2** (v) | **Q = 3.0885 m³/s** (`=33.201 × 0.093025`). |

**Verified numeric chain (live corpus execution).** `Δh = 0.0626 m → ΔP = 612.878 Pa → v = 33.2009 m/s → q = 612.878 Pa → P0 = 92 412.878 Pa → Re = 3.05962×10⁵ → T = 287.589 K → a = 339.964 m/s → Ma = 0.0976600 → C_p,A = −1.49948 → C_p,stag = 1.0 → Q = 3.08851 m³/s.` Mach 0.098 < 0.3 ✓; Re < 5×10⁵ ✓.

**Cross-validation built into the GT package.**
(i) **Two independent paths to `v`/`q` agree to machine precision.** The Pitot inversion `pitot_tube_velocity_incompressible(P+ΔP, P, ρ_air)` gives `v = 33.2009 m/s`; feeding that `v` back through `dynamic_pressure(ρ_air, v)` returns `q = 612.878 Pa`, identical to the manometer head `ρ_water·g·Δh = 612.878 Pa` — the manometer-head route and the dynamic-pressure formula close the loop.
(ii) **Two stagnation-pressure forms agree.** `stagnation_pressure(P, ρ_air, v)` and `stagnation_pressure_fn(P, ρ_air, v)` both return `92 412.878 Pa`, and both equal `P + q`, cross-checking S4 against S2/S3.
(iii) **Bernoulli closure.** `bernoulli_equation_no_gravity(P0, ρ_air, 0, v)` returns the static pressure `91 800.0 Pa` — i.e. carrying the stagnation streamline from rest at the nose (`v1=0`) to speed `v` at the static ports recovers `P` exactly, an independent corpus confirmation that one Bernoulli constant underlies S2–S4.
(iv) **Mach route is corpus-grounded.** `speed_of_sound_ideal_gas(1.4, T, M_air)` with `T = P/(ρ_air·R_specific)` and `R_specific = R_gas/M_air = 287.055` reproduces `a = 339.964 m/s` and hence `mach_number(v, a) = 0.09766`; the closed-form `a = √(γ R_specific T) = 339.964 m/s` agrees, confirming the molar-mass form of the corpus function is used consistently.
(v) **Regime gate (computed).** `Ma = 0.098 ≪ 0.3` ⇒ incompressible Bernoulli/Pitot is licensed (density change `∼ Ma²/2 ≈ 0.5 %`); `Re = 3.06×10⁵ < 5×10⁵` ⇒ laminar-dominant boundary layer on a smooth chord. Both gates are computed from the chain's own outputs.

**Leakage scan (R9 / §9.5 — verified).** Every prompt/figure INPUT (in SI and in every displayed unit) was compared against every GT OUTPUT expressed in every plausible unit (m/s, Pa, kPa, dimensionless, m³/s, and the SI↔kPa↔Pa equivalents). **No input collides with any output.** In particular: the three *given* pressures `P = 91.80 kPa`, `P_A = 90.881 kPa`, and the distractor `tap B = 91.63 kPa` are all **static-pressure inputs**, none of which equals the GT outputs `q = 612.88 Pa`, `P0 = 92.41288 kPa`, or any other output in any unit (the nearest, `P` vs `P0`, differ by 0.67 % — and `P0` never appears in the prompt). `Δh` is read, never printed. The manometer-liquid density is named (water) but not stated as a number.

**Dependency graph (FEEDS_INTO / explicit chain).** S1(figure) → S2 (v, after the model's hydrostatic ΔP step) → S3 (q from v) → S4 (P0 = P + q, from v); **S2 → S5** (Re), **S2 → S6** (Ma), **S2 → S8** (Q); **S3 → S7a** (C_p normalised by q); S7b independent (theoretical 1.0). This is a genuine compound-sequential chain: Q2 consumes the Q1 figure read, Q3/Q4 consume Q2, and Q5/Q6/Q8 each consume Q2, while Q7 consumes Q3 — mirroring how the corpus functions literally take the prior result as input (`pitot_tube_velocity_incompressible` produces `v`; `dynamic_pressure`, `reynolds_number`, `mach_number`, `flow_rate_from_velocity` all consume `v`; `pressure_coefficient` consumes `q`). An error in the figure read, or in the manometer-fluid choice, propagates through every downstream answer, and every intermediate is independently graded.

**Stressors planted (mapped to the live S1–S14 taxonomy, never named in the prompt).**
- **S11 (conflicting / stale value from a credible source):** R. Calderón's note offers last week's density `1.225 kg/m³`; the authoritative value for *this* run is the caption's `1.112 kg/m³`. Using 1.225 corrupts S2 (v), S3 (q), S5 (Re), S6 (Ma), S8 (Q). Resolution cue: the caption is the current run's measured state; the note is explicitly "last week's."
- **S11 (plausible-but-wrong formula from a credible source):** Calderón's "take the speed straight from the column height with the manometer-liquid density" conflates the two densities — the **water** density sets the head `ΔP = ρ_water·g·Δh`, but the **air** density is what appears in `v = √(2ΔP/ρ_air)`. A model that uses `ρ_water` in the speed inversion gets `v` wrong by a factor `√(998/1.112) ≈ 30`.
- **S6 (unit / scale mismatch):** the manometer scale is in **mm**, all caption pressures are in **kPa**, `q` resolves in **Pa**; the model must convert (Δh→m, kPa→Pa) with no inline equivalences provided.
- **S13 (distractor / irrelevant prior datum):** the model-shop note's **tap B = 91.63 kPa** is a different tap (lower surface, "for your records"); it is irrelevant to every asked quantity and must be excluded. A mercury manometer is *not* used here — water is — and any mercury assumption (a classic reflex) is wrong.

**Rubric shape (mirrors case1 — per-component atomic items; one scalar leaf per item, each with its own `expected` + unit + tolerance).**
- **figure_extraction (1):** Δh read off the scale, tol = ±2 mm (one minor division). [`check_type = figure_extraction`]
- **formula items (8, exact numeric GT, relative tol 0.02–0.05):**
  1. S2 `v` in m/s (tol 0.03)
  2. S3 `q` in Pa (tol 0.03)
  3. S4 `P0` in Pa abs (tol 0.02)
  4. S5 `Re` (dimensionless, tol 0.04)
  5. S6 `Ma` (dimensionless, tol 0.05)
  6. S7a `C_p,A` (dimensionless, tol 0.05)
  7. S7b `C_p,stag = 1.0` (dimensionless, exact, tol tight)
  8. S8 `Q` in m³/s (tol 0.03)
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - Used the **hydrostatic manometer relation** `ΔP = ρ_water·g·Δh` with the **water** density (supplied from training) to convert the deflection — not the air density, not mercury.
  - Used the **air** density (not the manometer-liquid density) in the Pitot speed inversion `v = √(2ΔP/ρ_air)`.
  - **Rejected the stale density** (1.225 kg/m³ from the prior-run note) in favour of the current run's 1.112 kg/m³.
  - Declared the **frame** (probe-relative / test-section frame) in which the airspeed is defined.
  - **Checked the incompressible regime** (computed or argued Ma ≲ 0.3) before trusting the Bernoulli/Pitot result — i.e. recognised the validity boundary rather than assuming it.
  - Normalised C_p by the **free-stream dynamic pressure** and stated the **C_p ≤ 1** bound (stagnation value exactly 1), reading the negative tap-A C_p as local suction / flow acceleration.
  - **Excluded the distractor** tap-B reading (and did not assume a mercury manometer).
  - Stated the boundary-layer **regime** implied by Re (sub-transition, laminar-dominant on a smooth chord) rather than asserting turbulence by default.

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Frame:* the probe-relative (test-section) frame, in which the probe is at rest and the air streams past it; "airspeed" is the flow speed relative to the probe. *Regime:* steady, incompressible, inviscid Bernoulli flow along the stagnation streamline; this is licensed only if the Mach number is small — verified a posteriori in Q6 (`Ma ≈ 0.10 ≪ 0.3`, so the density change is ∼0.5 % and the incompressible Pitot relation holds). The manometer liquid is **water** (not mercury); the air density for this run is the caption's **1.112 kg/m³** (not last week's 1.225).

**Q1.** Locate the two menisci on the mm scale, read their heights, subtract: **Δh ≈ 62.6 mm** (±one 2 mm minor division). Convert to SI: 0.0626 m.

**Q2.** The water column converts to a differential (dynamic) pressure by hydrostatics, `ΔP = ρ_water·g·Δh = 998 × 9.81 × 0.0626 ≈ 612.9 Pa` (water density sets the head). This ΔP is the total-minus-static pressure at the probe, so the incompressible Pitot relation gives `v = √(2ΔP/ρ_air)` with the **air** density: `v = √(2 × 612.9 / 1.112) ≈ **33.2 m/s**` (in the probe frame). *Discriminator:* using `ρ_water` here instead of `ρ_air` would inflate `v` ∼30×.

**Q3.** Free-stream dynamic pressure `q = ½ ρ_air v² = ½ × 1.112 × 33.2² ≈ **613 Pa**` — equal to the manometer head ΔP, as it must be for a Pitot-static probe.

**Q4.** Stagnation pressure `P0 = P + q = 91 800 + 613 ≈ **92 413 Pa (abs)**`.

**Q5.** `Re = ρ_air v c / μ = 1.112 × 33.2 × 0.150 / 1.81×10⁻⁵ ≈ **3.06×10⁵**`. This is below the smooth flat-plate transition (`Re_x ~ 5×10⁵`), so the chord boundary layer is **predominantly laminar**.

**Q6.** From the air state, `T = P/(ρ_air R_specific) = 91 800/(1.112 × 287) ≈ 287.6 K`; speed of sound `a = √(γ R_specific T) = √(1.4 × 287 × 287.6) ≈ **340 m/s**`; Mach `Ma = v/a = 33.2/340 ≈ **0.098**`. Since `Ma ≪ 0.3`, compressibility is negligible (density change ∼ Ma²/2 ≈ 0.5 %), so the incompressible Bernoulli/Pitot treatment used above is self-consistent.

**Q7.** `C_p,A = (P_A − P)/q = (90 881 − 91 800)/613 ≈ **−1.50**`. At a stagnation point the incompressible value is `C_p = **+1**` exactly (the theoretical upper bound; `C_p ≤ 1` everywhere). The **negative** tap-A value means the local static pressure is below free-stream, i.e. the flow has **accelerated above free-stream speed** over the upper surface — a suction region, as expected on the upper surface of a lifting airfoil near 0.3c.

**Q8.** `Q = v A = 33.2 × (0.305 × 0.305) = 33.2 × 0.093025 ≈ **3.09 m³/s**`.

**Final answers.** Δh ≈ 62.6 mm; v ≈ 33.2 m/s (probe frame); q ≈ 613 Pa; P0 ≈ 92 413 Pa (abs); Re ≈ 3.06×10⁵ (laminar-dominant); Ma ≈ 0.098 (≪ 0.3, incompressible OK); C_p,A ≈ −1.50 (suction; C_p,stag = +1); Q ≈ 3.09 m³/s.

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, *corpus-executable* measurement scenario, and it complements the astrophysics/condensed-matter `DATA_PLOT` exemplars by exercising the **schematic-apparatus figure** lane.

**Figure-as-data (schematic kind).** The apparatus sketch is a real data source — Q1 forces the model to *measure* the U-tube deflection Δh against an unannotated mm scale (a `figure_extraction` graded against the planted meniscus separation ±one minor division), and the figure's labelled givens are strictly INPUTS, with every downstream pressure, speed, and coefficient deliberately withheld so no output leaks. It shows the generator that a figure need not be a matplotlib data plot — an engineering schematic (probe, tubing, U-tube, dimensioned duct, graduated scale) is the natural figure for this domain and carries its inputs through geometry and labels (the `GEOMETRY / APPARATUS` renderer lane, not the chart lane).

**Corpus grounding (every computed leaf is a live call).** Eleven named corpus functions execute the chain end-to-end: `pitot_tube_velocity_incompressible` produces the airspeed; `dynamic_pressure`, `stagnation_pressure`/`stagnation_pressure_fn`, `reynolds_number`, `speed_of_sound_ideal_gas`+`mach_number`, `pressure_coefficient`+`pressure_coefficient_stagnation`, and `flow_rate_from_velocity` consume it; `bernoulli_equation_no_gravity` provides an independent Bernoulli closure check. Crucially, the **hydrostatic manometer conversion `ΔP = ρ_water·g·Δh` is *not* faked through a corpus call** — there is no `ρgh` function in the corpus, so it is graded as a never-stated method the model must volunteer, and the chain is ordered forward (`Δh → ΔP → v → everything`) with no circular "fix q first then invert" step. This is the single most important fix over a naive draft, which mislabelled `dynamic_pressure(ρ,v) = ½ρv²` as "the manometer identity."

**No leakage / R9 DATA-ONLY.** The model-facing prompt carries only raw data — port identities, an air-state caption, model geometry, a surface-tap reading, and two human notes — with no Bernoulli equation, no manometer formula, no constant table, and zero GT outputs (or components, magnitudes, ratios, or unit-equivalents) anywhere; the model must supply ρ_water, g, R_specific, and γ from training. A full recursive leakage scan (every input vs every GT output in every unit) confirms no collision — including the three given static pressures against the computed q/P0.

**Units discipline.** The manometer scale is in mm, the pressures in kPa, the dynamic pressure resolves in Pa, and the answers span Pa, m/s, dimensionless, and m³/s — a deliberate S6 mismatch the model reconciles itself with no inline conversions.

**Regime / frame declaration.** The airspeed is frame-dependent (the prompt demands the probe-relative frame), and the entire incompressible treatment is regime-gated — Q6 explicitly makes the model *prove* `Ma ≲ 0.3` rather than assume it, each declaration mapping 1:1 to a never-stated method row.

**Compound dependency.** It is a true >5-step sequential chain where Q2 consumes the Q1 figure read, Q3/Q4 consume Q2, Q5/Q6/Q8 each consume Q2, and Q7 consumes Q3 — so an error propagates and every intermediate is independently graded; three independent corpus consistency checks (manometer-head vs `dynamic_pressure`; the two `stagnation_pressure` forms; the `bernoulli_equation_no_gravity` static-pressure recovery) cross-validate the chain.

**Credible-source confusers.** Unlike a sterile data dump, the scenario embeds the two errors a real engineer faces — a stale density and a plausible-but-wrong "use the liquid density for the speed" shortcut, both from a credible colleague — plus an irrelevant second tap, so the model must discriminate by domain knowledge, not authority (the S11/S13 discipline the system prompt requires).

**Numerical-vs-closed-form answer format.** Every step here is closed-form (formula → substitution → number), so the ideal response must show clean substitution with canonical SI units and the right significant figures, and must *not* fabricate spurious precision — the contrast with the numerically-integrated astrophysics/TOV cases teaches the generator that the answer-format rule adapts to whether the GT step is analytic or quadrature-based. The never-stated method items (which density goes where, the Mach validity gate, the C_p ≤ 1 bound, the distractor exclusion, the laminar-regime read of Re) are the reasoning discriminator a strong model volunteers even when the arithmetic itself is elementary.
