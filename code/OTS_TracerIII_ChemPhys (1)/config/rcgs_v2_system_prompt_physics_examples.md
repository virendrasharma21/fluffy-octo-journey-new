# Physics RLVR — Worked Case Exemplars (few-shot examples for the generator)

> One long, multi-part, figure-bearing case per canonical physics domain. Each is grounded in real corpus functions (GT executed+verified), carries a real figure (rendered by scripts/render_physics_example_figures.py into config/figures/ — textbook style, INPUTS only, no GT outputs), poses a compound-sequential chain (>=5 dependent follow-ups + a figure_extraction), and obeys R9 DATA-ONLY / zero GT-output leakage.



---

## EXAMPLE 1 — Basic Physics

# Few-shot exemplar — Basic Physics (figure-bearing, compound-sequential)

> **Purpose.** ONE gold-standard physics RLVR case for the generator's system-prompt example
> section (`rcgs_v2_system_prompt_physics.md`). It teaches (a) **figure-as-data** — a labeled
> `FREE_BODY` / `MECHANICS` diagram carrying INPUTS only, with every ground-truth *output* (and
> every component, magnitude, or unit-equivalent of one) withheld from both prose and figure;
> (b) a long **compound-sequential chain** where each answer feeds the next; (c) strict **R9
> DATA-ONLY** hygiene (no equations, constant tables, closure relations, dimensional
> worksheets, or regime sheets in the model-facing prompt); (d) an explicit **frame / regime
> declaration** step where the physics actually demands it (the no-slip condition is a
> statement about the contact-point velocity *in the ground frame*, and the skid is the Coulomb
> *kinetic* regime — both justified before any number is computed); and (e) the **numerical-vs-
> closed-form** answer-format discipline (the slip-to-roll integration on a *slope* has no
> elementary closed form and must be integrated, while the flat-ground `(5/7)v₀` limit is a
> closed form whose licensure must be argued). It is grounded in the corpus `dynamical_problem`
> theme **"rolling motion and friction-driven slip-to-roll transition"** so the ground-truth
> engine can execute every leaf.
>
> **Domain:** Basic Physics — Classical Mechanics / Rigid-Body Dynamics (rolling & friction)
> **Corpus theme:** `rolling motion and friction-driven slip-to-roll transition` (a single
> connected `FEEDS_INTO` chain; no cross-theme hop needed — the integrator `rolling_with_slipping`
> consumes the inertia `I_cm`, the kinetic-friction load, and the regime, and feeds the spin,
> the energy budget, and the rolling kinematics).
> **figure_kind:** `FREE_BODY` / `MECHANICS` (apparatus + free-body sketch of a slightly tilted
> bowling lane with the ball at release; renderer = matplotlib `patches`).
> **Format vehicle:** F1 — Worked technical problem (a lane-delivery analysis).
> **chain_disclosure:** explicit (numbered questions; each says "use your result from Q_n").
>
> The **"Model-facing prompt"** block is the only part the student model sees. Everything under
> **"Ground-truth chain"**, **"Zero-leakage audit"**, **"Rubric preview"**, **"Hidden
> constraints"**, **"Stressors"**, and **"Why this is a good example"** is **AUTHOR-ONLY** and
> must never reach the model (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A bowling ball is delivered down a lane with a slight downhill tilt. It leaves the hand
**skidding** — moving forward but not yet spinning — so the contact patch slides against the
lane and Coulomb **kinetic** friction acts backward on the translation while its torque
**spins the ball up**. The forward speed of the centre of mass falls and the spin rises until
the no-slip condition `v = ωR` is met, after which the ball rolls without slipping the rest of
the way to the pins. The case asks the student to build this chain end-to-end: fix the
solid-sphere moment of inertia; resolve the friction at the sliding contact (the kinetic force
that *acts*, the static ceiling it *could* have supplied, and the regime label); integrate the
coupled Newton–Euler equations to the rolling-onset instant; confirm the spin is consistent
with the speed via the rolling constraint; tally the rotational kinetic energy carried in the
spin at rolling onset; and account for the mechanical energy converted to heat at the sliding
contact, contrasting the slope result against the textbook flat-ground limit.

The chain exercises the corpus functions `moment_of_inertia_solid_sphere`,
`kinetic_friction_force`, `friction_force_static_max`, `friction_force_regime`,
`rolling_with_slipping`, `rolling_condition`, and `rotational_kinetic_energy_basic` — all real
members of the corpus theme *"rolling motion and friction-driven slip-to-roll transition"*. It
is hard for an un-augmented (tool-less) model in exactly the way `case1` (TOV) is: the
centrepiece `rolling_with_slipping` on a *slope* is a `scipy.integrate.solve_ivp` solution of
the coupled `(v, ω)` ODE with a terminal root-finding event at `s = v − ωR = 0` and **no
elementary closed form on a slope**, so the exact rolling-onset time, speed, spin, and
dissipated heat stump pure hand arithmetic — while the never-stated physics (kinetic vs static,
the `v = ωR` slip-velocity criterion for the end of the skid, the ground-frame statement of
that criterion, the angular-momentum-about-the-contact-line argument that makes the flat-ground
roll speed `μ_k`-independent, and the energy-bookkeeping that includes the gravitational work
done over the slide) is the reasoning discriminator the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `FREE_BODY` / `MECHANICS` — an apparatus + free-body sketch (not a data plot).
**Renderer:** matplotlib `patches` (a long straight lane `Line2D` inclined slightly below
horizontal; a `Circle` for the ball with its centre marked; a dashed horizontal reference
`Line2D` and an `Arc` for the tilt angle; `FancyArrow` glyphs for the velocity arrow and the
three force directions; small text callouts for the materials and the "Ball" box) at 150 dpi.
A TikZ/PGF rendering is equivalent. The figure is generated **per case** from the fabricated
INPUT values and shows **only inputs** — it must contain **no** normal force, no friction-force
magnitude, no moment of inertia, no rolling-onset time, no roll speed, no spin, no kinetic
energy, no dissipated heat, and no component, magnitude, or unit-equivalent of any of those
outputs (recursive leakage gate; see "Zero-leakage audit").

**Scene layout (deterministic, parametric — a single panel):**
- A lane drawn as a long straight surface inclined slightly below horizontal, left (foul line)
  to right (pins). A thin **dashed horizontal reference line** meets the lane at the foul line,
  with an `Arc` **angle wedge** between them annotated with the lane tilt.
- A **ball** (`Circle`) sitting on the lane near the foul line, its centre marked with a dot.
- A short **velocity arrow** (`FancyArrow`) at the centre pointing down-lane, annotated with the
  release speed; a small curved **"released flat — no spin"** annotation at the ball stating in
  words that the release angular speed is zero (a verbal label, not a number to read as a
  quantity).
- A downward **weight arrow** from the centre; a **normal arrow** perpendicular to the lane
  surface at the contact point; a short **friction arrow** at the contact point pointing
  *up-lane* (opposing the forward skid). These three force arrows are drawn as **directions
  only** — they are **not** annotated with magnitudes (a magnitude label would leak a GT
  output).
- A small **materials callout** near the contact patch giving the two surface coefficients.
- A separate labeled **"Ball" box** listing the ball's mass and diameter.

**LABELED GIVENS — every label is an INPUT with units; NO ground-truth output appears:**

| Label on figure | Symbol | Value | Unit | Role in chain |
|---|---|---|---|---|
| Lane tilt below horizontal | `θ` | **1.5** | ° (deg) | incline angle → `N`, gravity drive |
| Release speed (down-lane), centre arrow | `v₀` | **8.0** | m/s | initial CM speed → integration |
| Spin at release | `ω₀` | **"released flat — none"** | — | initial `ω = 0` (verbal label; not a quantity to read) |
| Ball mass ("Ball" box) | `m` | **6.0** | kg | mass → `I_cm`, `N` |
| Ball diameter ("Ball" box) | `d` | **0.216** | m | gives `R = d/2 = 0.108 m` (a one-step derivation) |
| Lane–ball static coefficient (materials callout) | `μ_s` | **0.14** | dimensionless | static-friction ceiling |
| Lane–ball kinetic coefficient (materials callout) | `μ_k` | **0.10** | dimensionless | sliding friction during the skid |

> **figure-extraction design.** **Q1 is a true `figure_extraction` step**: the seven labeled
> givens above live **only** on the diagram (the prompt prose names none of their values), so the
> student must read the figure to begin. The fabricated inputs and the figure labels are the
> same numbers, compared within tolerance by the `figure_extraction` check. The **diameter** (not
> the radius) is printed, so even `R` is a one-step derivation rather than a given. The release
> spin is a **verbal** "released flat — none" label, so `ω₀ = 0` is communicated without printing
> a spurious numeric quantity.

**Figure hygiene (enforce at codegen; the leakage audit must pass).** The renderer receives
**only** `{θ, v₀, m, d, μ_s, μ_k}` plus styling constants — it has **no access** to any GT
value, which makes output leakage structurally impossible. In particular: the three force
arrows carry **direction only** (no magnitude on weight, normal, or friction); the rolling-onset
time, the roll speed, the spin, `I_cm`, `N`, both friction magnitudes, the dissipated heat, and
the rotational kinetic energy appear **nowhere** — not as a number, not as a magnitude on any
arrow, not as a unit-equivalent. The value of `g` is **not** printed on the figure or in the
prompt (no "constants table"); the model supplies standard gravity from its own training (R9).
All labels carry equal visual weight (no input bolded or coloured to hint relevance).

---

## Model-facing prompt (the case the student sees)

> This block is **DATA ONLY** (R9): no formulas, no constant tables (no `g`, no `4π`), no
> derivations, no methodology cheat-sheet, and **no ground-truth output values or unit-
> equivalents**. The model supplies all physics — every equation, standard gravity, and every
> unit conversion — from training. Every input value lives on the figure (the labeled givens),
> so each quantity is named in exactly one place. Copy the block below as `prompt.md`; attach the
> figure as a base64 image exhibit.

---

# Lane Delivery: Skid, Then Roll

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any
external reference; run code or call any numerical solver, package, or calculator tool; or read
any file from disk. You may only think and write a single worked solution as a markdown
response. **State explicitly any reference frame, coordinate choice, and physical regime you
adopt where the physics calls for it**, show the governing relations and your method, and give
clearly labeled final numbers in the requested SI units. Collect your final numbers in a short
list at the end.

## Setup
The figure shows a bowling ball delivered down a lane that is tilted slightly downhill from the
foul line toward the pins. The ball is released **flat** — moving forward but not yet spinning —
so at first it skids along the lane before it settles into rolling without slipping. Treat the
ball as a uniform solid sphere and the lane as a straight inclined surface, and treat the
ball–lane contact with the standard dry-friction (Coulomb) model. **All the quantities you need
are labeled in the figure** — the lane tilt, the release speed, the ball's mass and diameter,
and the two surface friction coefficients.

![Delivery geometry and the forces on the ball at release](figures/basic_physics.png)
*Delivery geometry and the forces acting on the ball at the instant of release. Force arrows
show directions only.*

**Before you compute anything**, state at the top of your answer the reference **frame** in
which you will evaluate the motion and the friction **regime** that governs the skid, and the
condition that marks the end of the skid. Then proceed.

## Questions (answer in order; show the governing relations, your method, and your reasoning for each)

- **Q1.** Read the delivery conditions and ball properties from the figure. State the lane tilt,
  the release speed, the ball's mass and radius, and the two surface coefficients, each with
  units. Then determine the ball's **moment of inertia about its centre**. **Show your work.**

- **Q2.** Using your result from Q1, determine the **contact normal force** the lane exerts on
  the ball during the skid, and from it the **magnitude of the friction force that actually acts**
  on the ball while it is skidding. State explicitly **which friction regime** governs the skid
  phase and **why**, and report the **largest friction force the contact could have supplied**
  before slipping. Report all three forces in newtons. **Show your work.**

- **Q3.** Using your results from Q1 and Q2, determine **how long after release** the ball stops
  skidding and begins to roll without slipping, and the **speed of the ball's centre at that
  instant**. State the **boundary condition** that defines the end of the skid and the **frame**
  in which you evaluate it. Report the time in seconds and the speed in m/s. **Show your work.**

- **Q4.** Using your result from Q3, determine the ball's **spin rate at the instant rolling
  begins**, and **confirm it is consistent** with the centre-of-mass speed you found in Q3.
  Report the spin rate in rad/s. **Show your work.**

- **Q5.** Using your results from Q1 and Q4, determine the **kinetic energy carried in the
  ball's spin** at the instant rolling begins. Report it in joules. **Show your work.**

- **Q6.** Using the quantities you computed above, determine the **total mechanical energy
  converted to heat at the sliding contact** during the skid phase. Then, in one or two
  sentences, explain **why a ball released flat on a perfectly level lane would reach a roll
  speed that does not depend on how slippery the lane is**, whereas on this tilted lane that is
  no longer the case. Report the dissipated energy in joules. **Show your work.**

**Report:** the tilt in degrees and all other inputs in SI base units (Q1); the moment of
inertia in kg·m²; all forces in newtons and the regime as a single word (Q2); the time in
seconds and the speed in m/s (Q3); the spin rate in rad/s (Q4); the energies in joules (Q5,
Q6). Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in
`data/File/physics_functions_01-06-2026.py` with the functions' own defaults. **Constants
channel** (mirrors `case1`): the engine uses the corpus default `g_local = 9.80665 m/s²`
(standard gravity) and `np.cos/np.sin`; the model-facing prompt supplies **no** value of `g` and
must recall standard gravity from training. The ~0.007 % gap between a model's `9.81` and the
engine's `9.80665` is far inside every per-step tolerance below. The approximate values are
quoted to prove solvability; the pipeline records the exact float + relative tolerance per leaf
— do **not** treat the rounded figures as the rubric `expected`.

**Fabricated INPUTS (all figure-borne):**

| Symbol | Value | SI | Notes |
|---|---|---|---|
| `θ` | `1.5°` | `0.0261799 rad` | lane tilt below horizontal |
| `v₀` | `8.0 m/s` | `8.0` | initial CM speed, down-lane |
| `ω₀` | `0` (released flat) | `0.0 rad/s` | no spin at release |
| `m` | `6.0 kg` | `6.0` | ball mass |
| `d` | `0.216 m` | `R = 0.108 m` | diameter printed; `R = d/2` |
| `μ_s` | `0.14` | — | lane–ball static coefficient |
| `μ_k` | `0.10` | — | lane–ball kinetic coefficient |

These inputs were chosen so that (a) the ball genuinely skids first (`s₀ = v₀ − ω₀R = 8.0 > 0`),
so the kinetic regime is unambiguous; (b) the tilt is shallow enough that gravity does **not**
overwhelm friction (`g sinθ < μ_k g cosθ` since `tanθ ≈ 0.0262 < μ_k = 0.10`), so the ball
*reaches* rolling within `t_max` rather than skidding forever; and (c) no input coincides with
any GT output (the smallest output magnitude is `R = 0.108`, distinct from every leaf below), so
there is no accidental leakage path.

| Step | Corpus function (signature) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1 — inertia** | `moment_of_inertia_solid_sphere(m, R)` | `m=6.0`, `R=0.108` → `I_cm = 0.4·m·R²` [kg·m²] | figure (`m`, `d→R`) | `I_cm ≈ 0.0279936 kg·m²` |
| **S2a — normal force** | derived: `N = m·g·cosθ` (the same `N` `rolling_with_slipping` forms internally) | `m=6.0`, `g=9.80665`, `θ=0.0261799` → `N` [N] | figure (`m`, `θ`) | `N ≈ 58.81974 N` |
| **S2b — kinetic friction (the force that acts)** | `kinetic_friction_force(mu_k, normal_force)` | `mu_k=0.10`, `normal_force=N` → `f_k = μ_k·N` [N] | S2a | `f_k ≈ 5.881974 N` |
| **S2c — static ceiling (max it *could* supply)** | `friction_force_static_max(mu_s, N_normal)` | `mu_s=0.14`, `N_normal=N` → `f_s,max = μ_s·N` [N] | S2a | `f_s,max ≈ 8.234763 N` |
| **S2d — regime label** | `friction_force_regime(mu_s, mu_k, normal_force, applied_force, currently_moving)` | `mu_s=0.14`, `mu_k=0.10`, `normal_force=N`, `applied_force=` (any), `currently_moving=True` → `{"friction": f_k, "regime": "kinetic"}` | S2a–c | `regime = "kinetic"`, `friction ≈ 5.881974 N` |
| **S3 — slip→roll integration** (HARD CALCULUS; no elementary closed form on a slope) | `rolling_with_slipping(mass, R, I_cm, mu_k, incline_angle, v0, omega0)` | `mass=6.0`, `R=0.108`, `I_cm=0.0279936`, `mu_k=0.10`, `incline_angle=0.0261799`, `v0=8.0`, `omega0=0.0` → `{t_roll, v_roll, omega_roll, slipped, energy_dissipated}` | S1, S2 | `t_roll ≈ 2.520127 s`, `v_roll ≈ 6.176384 m/s`, `omega_roll ≈ 57.188738 rad/s`, `slipped=True`, `energy_dissipated ≈ 59.293284 J` |
| **S4 — spin at rolling onset** (cross-check) | `rolling_condition(omega, R)` on `omega_roll` | `omega=57.188738`, `R=0.108` → `v_cm = ω·R` [m/s] | S3 | `v_cm ≈ 6.176384 m/s` (equals `v_roll` from S3 to ~1×10⁻¹⁵) |
| **S5 — rotational KE at rolling onset** | `rotational_kinetic_energy_basic(I_moment, omega)` | `I_moment=0.0279936`, `omega=57.188738` → `K_rot = ½·I·ω²` [J] | S1, S4 | `K_rot ≈ 45.777259 J` |
| **S6 — dissipated heat + flat-ground contrast** | `rolling_with_slipping(...)` `energy_dissipated`; closed-form contrast `v_roll,flat = v₀/(1 + I_cm/(mR²)) = (5/7)v₀` | from S3; flat-ground limit | S3 | `E_diss ≈ 59.293284 J`; flat-ground `v_roll = (5/7)·8.0 = 5.714286 m/s` (μ_k-independent) |

**Unit / convention notes (author).**
- `moment_of_inertia_solid_sphere(m, R)` carries `@enforce_units(m='kg', R='m', _return='kg*m^2')`;
  body `return 0.4*m*R**2`. Pass SI (kg, m).
- `kinetic_friction_force(mu_k, normal_force)` carries `@enforce_units(normal_force='N', _return='N')`;
  body `return float(mu_k * normal_force)`. `mu_k` is dimensionless (no input unit declared).
- `friction_force_static_max(mu_s, N_normal)` carries `@enforce_units(N_normal='N', _return='N')`;
  body `return mu_s * N_normal`. **Note the second kwarg is `N_normal`, not `normal_force`** —
  the two friction functions use different parameter names for the normal load.
- `friction_force_regime(mu_s, mu_k, normal_force, applied_force, currently_moving)` carries
  `@enforce_units(normal_force='N', applied_force='N', _return='N')` and returns a **dict**
  `{"friction": …, "regime": …}`. Because the ball is **already sliding** at release, the call
  passes `currently_moving=True`, and the resolver returns the **kinetic** branch
  (`friction = μ_k·N`) **regardless of `applied_force`** — so `applied_force` is a don't-care
  here (pass `f_s,max` or any finite value). The static-vs-breakaway branch (`applied_force`
  compared to `μ_s·N`) is only exercised when `currently_moving=False`; it is documented here so
  the author understands why the regime is unconditionally kinetic during the skid. The declared
  `_return='N'` describes the dict's `friction` value; the `regime` string is the enum leaf.
- `rolling_with_slipping(mass, R, I_cm, mu_k, incline_angle, v0, omega0, g_local=9.80665, t_max=10.0)`
  carries `@enforce_units(mass='kg', R='m', I_cm='kg*m^2', incline_angle='rad', v0='m/s',
  omega0='rad/s', g_local='m/s^2', t_max='s', _return='s')` and returns a **dict**
  `{t_roll [s], v_roll [m/s], omega_roll [rad/s], slipped [bool], energy_dissipated [J]}`. The
  declared `_return='s'` describes only `t_roll`; the remaining leaves carry their own units and
  must each become a separate rubric item. **The `incline_angle` argument is in radians** — the
  engine passes `0.0261799 rad`; a model that reasons in degrees must convert. Internally
  `N = mass·g·cos(angle)`, `f = μ_k·N`, and the coupled ODE `dv/dt = g sinθ − (f/m)·sign(s)`,
  `dω/dt = (fR/I_cm)·sign(s)` is integrated by `scipy.integrate.solve_ivp` with a terminal event
  at `s = v − ωR = 0` (rolling onset).
- `rolling_condition(omega, R)` carries `@enforce_units(omega='rad/s', R='m', _return='m/s')`;
  body `return omega * R`. Used here as a **consistency check**: `ω_roll·R` reproduces `v_roll`
  to machine precision (the no-slip constraint), so S4 is a genuine reconciliation, not a second
  independent number.
- `rotational_kinetic_energy_basic(I_moment, omega)` carries `@enforce_units(I_moment='kg*m^2',
  omega='rad/s', _return='J')`; body `return 0.5*I_moment*omega**2`.

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted):**
See the **Rubric preview** section below.

**Dependency graph (FEEDS_INTO / explicit chain — proves compound-sequential solvability):**

```
figure(m, d→R) ─► S1 (I_cm) ─────────────────────────────┐
figure(m, θ) ──► S2a (N) ─┬─► S2b (f_k, acts) ───────────┤
                          ├─► S2c (f_s,max, ceiling)      ├─► S3 (t_roll, v_roll, ω_roll, E_diss)
                          └─► S2d (regime = "kinetic")    │        │            │           │
                                                          │        ▼            ▼           │
                                                          │   S4 (rolling_condition: ω_roll·R = v_roll)
                                                          │        │
                                          S1 ─────────────┴────────┴─► S5 (K_rot = ½ I ω_roll²)
                                                                   S3 ─► S6 (E_diss; flat-ground (5/7)v₀ contrast)
```

Every `FEEDS_INTO` hop above is one graded sub-question. `S3` is the integration hub: it
consumes `I_cm` (S1) and the kinetic-friction load (S2) and produces the rolling kinematics and
the energy budget. `S4` is the `CONSISTENCY` node — it re-derives `v_roll` from `ω_roll` via the
no-slip constraint and must agree. A single early slip (e.g. forgetting the `cosθ` in `N`, or
using `I = ⅔mR²` for a shell) propagates into every downstream answer, and each intermediate is
independently graded. There are **six dependent questions**, with **Q1 a genuine
`figure_extraction`** and an explicit **frame/regime declaration** preamble (graded by the
method items below).

**Cross-validation built into the GT package.**
1. **No-slip constraint (S4):** `rolling_condition(ω_roll, R) = 6.176383712814122 m/s` reproduces
   `v_roll = 6.176383712814123 m/s` from S3 to `8.9×10⁻¹⁶` — confirming the integrator's terminal
   event landed exactly on `v = ωR`.
2. **Flagship `# check:` reproduces (S3 integrator).** The corpus check `rolling_with_slipping(
   mass=2, R=0.5, I_cm=0.2, mu_k=0.2, incline_angle=0.0, v0=4, omega0=0)` →
   `t_roll = 0.5826950 s`, `v_roll = 2.8571429 m/s`, `omega_roll = 5.7142857 rad/s`,
   `energy_dissipated = 4.5714286 J` was reproduced exactly with the live body, validating the
   solver before the case inputs were run.
3. **Energy balance closes (S6).** The dissipated heat equals the kinetic energy lost by the
   motion **plus** the gravitational potential energy released over the slide:
   `E_diss = ΔKE_motion + PE_released`. Numerically `ΔKE_motion = ½m v₀² − (½m v_roll² + ½I ω_roll²)
   = 192.000 − 160.220 = 31.780 J`, and over the slide distance `x ≈ 17.863 m` the released PE is
   `m·g·x·sinθ ≈ 27.514 J`; their sum `59.294 J` matches `energy_dissipated = 59.293 J` to
   `~6×10⁻⁸` (numerical noise). **This is the key physics subtlety: on a slope `E_diss` is NOT
   simply the drop in KE** — gravity does positive work during the slide, so the heat exceeds the
   KE deficit. The energy-bookkeeping method item (ic_018) grades whether the model accounts for
   the gravitational work, not merely the kinetic change.
4. **Flat-ground `μ_k`-independence (S6 contrast).** The closed-form limit
   `v_roll,flat = v₀/(1 + I_cm/(mR²))`; for a solid sphere `I_cm/(mR²) = 2/5`, so
   `v_roll,flat = v₀/(7/5) = (5/7)v₀ = 5.714286 m/s`, manifestly independent of `μ_k`. The slope
   result `v_roll = 6.176384 m/s > (5/7)v₀` because the `g sinθ` drive keeps the ball faster at
   rolling onset — so the slope **breaks** the `μ_k`-independence (the conserved quantity,
   angular momentum about the contact line, is no longer conserved once an external down-slope
   torque about that line acts).

**Solvability proof.** The full chain was executed with the corpus function bodies and the
default `g_local = 9.80665`; all nine numeric leaves are finite and reproduce as tabulated.
`slipped = True` (the ball genuinely skids first), and the terminal rolling-onset event fired
within `t_max` (the shallow tilt satisfies `tanθ < μ_k`, so rolling is attained). No NaN/Inf and
no degenerate branch (`s₀ = 8.0 ≫ 1×10⁻¹²`, so the "already rolling" short-circuit is never
hit). `solve_method`: S1, S2a–d, S5 = `closed_form`; **S3 = `integrate`** (the coupled
Newton–Euler ODE with a root-finding terminal event); S4 = `closed_form` (consistency check);
the flat-ground contrast in S6 = `closed_form`.

**Conservation / frame / coordinates (per plan §8).** **Frame: meaningful and graded.** The
no-slip condition `v = ωR` is a statement about the velocity of the **contact point relative to
the lane (ground frame)** — that is the physically correct frame for the slip-velocity criterion
and for the friction law, so the prompt requires the model to declare it (graded by ic_015).
**Coordinates: no-op.** Every output is a scalar (`I_cm`, `N`, `f_k`, `f_s,max`, `t_roll`,
`v_roll`, `ω_roll`, `K_rot`, `E_diss`); there is no vector/tensor output to re-derive under a
coordinate transform, so the coordinate gate is **correctly N/A**. **Conservation: not a
deterministic closed-system gate here** (`conservation_applicable = false`) — friction is
dissipative and gravity does external work, so no single quantity is conserved over the skid;
instead the **energy-balance** identity `E_diss = ΔKE_motion + PE_released` is the graded
bookkeeping item (ic_018), and the flat-ground angular-momentum-about-the-contact-line argument
(why `v_roll` is `μ_k`-independent without a slope) is a separate never-stated method item
(ic_017).

---

## Zero-leakage audit (AUTHOR NOTES)

**Inputs that legitimately appear** (figure labels only): `θ = 1.5°`, `v₀ = 8.0 m/s`,
`ω₀ = 0` ("released flat — none", verbal), `m = 6.0 kg`, `d = 0.216 m`, `μ_s = 0.14`,
`μ_k = 0.10`.

**Ground-truth OUTPUTS — none of the following may appear anywhere in `prompt_md` or any figure
label, in ANY unit or unit-equivalent** (recursive C1 / figure-only-integrity scan must find zero
matches):

| GT output | Forbidden forms (any of these is a leak) |
|---|---|
| Moment of inertia `I_cm` | `0.028`, `0.0280`, `0.0279936`, `2.8×10⁻² kg·m²`, `0.4·m·R²` written out with the number |
| Normal force `N` | `58.8 N`, `58.82 N`, `≈59 N`, the magnitude on the normal arrow |
| Kinetic friction `f_k` | `5.88 N`, `5.9 N`, `≈5.88 N`, a magnitude on the friction arrow |
| Static ceiling `f_s,max` | `8.23 N`, `8.2 N`, `≈8.23 N` |
| Rolling-onset time `t_roll` | `2.52 s`, `2.5 s`, `≈2.52 s` |
| Roll speed `v_roll` | `6.18 m/s`, `6.2 m/s`, `≈6.18 m/s` |
| Spin at onset `ω_roll` | `57.2 rad/s`, `57.19 rad/s`, `≈9.1 rev/s` (the Hz-equivalent), `546 rpm` |
| Rotational KE `K_rot` | `45.8 J`, `45.78 J`, `≈46 J` |
| Dissipated heat `E_diss` | `59.3 J`, `59.29 J`, `≈59 J`; the slide distance `≈17.9 m`; the PE released `≈27.5 J` |
| Regime word | the **friction-regime** answer stated as a label for the skid (the GT enum leaf `en_006`). The prompt may say the ball "skids" and later "rolls without slipping" descriptively, and Q5 may name the quantity "kinetic energy" — none of these is a leak, because the leak is *asserting the skid-phase friction regime* (e.g. "the contact is in the **kinetic** friction regime"). The recursive scanner must match the regime claim, not the unrelated tokens "kinetic energy" / "without slipping". |

Because the figure renderer receives only `{θ, v₀, m, d, μ_s, μ_k}` and styling constants —
never a GT value — figure-label leakage is structurally impossible. The prompt prose names **no**
input value (all live on the figure) and **no** output value. The value of `g` is not printed
(the model recalls standard gravity). The author-note numbers in this and the following sections
are fenced under "AUTHOR NOTES — never shown to the model" and are stripped from the rendered
package. Note specifically that the static ceiling `f_s,max` is itself a graded **output** (Q2
asks for "the largest friction force the contact could have supplied"), so it must not appear in
the prompt; only the *coefficient* `μ_s = 0.14` is given.

---

## Rubric preview (AUTHOR NOTES — mirrors `case1` schema)

**15 atomic items:** **9 formula** (exact-numeric GT, relative tolerance, one per scalar leaf) +
**1 enum** (the regime word, set membership) + **1 figure_extraction** (Q1 reads-from-figure) +
**4 method** (`llm_judge`, never-stated physics / declaration, yes/no). The formula + enum +
figure_extraction items carry the verifiable mass (≳ 85 % deterministic); the four method items
are the reasoning discriminator. `⟨·⟩` denotes the engine-frozen value, filled by the GT executor
**before** any prose is written.

| item_id | step / Q | check_type | description | expected | compare_kind | tol_rel | tol_abs | visibility |
|---|---|---|---|---|---|---|---|---|
| `fx_001` | Q1 / figure | **figure_extraction** | The seven labeled givens read off the figure: `θ=1.5°` (`tol_abs` 0.05°), `v₀=8.0 m/s`, `m=6.0 kg`, `d=0.216 m` (or `R=0.108 m`), `μ_s=0.14`, `μ_k=0.10`, and `ω₀=0` | matches inputs | `scalar_tol` (per leaf) | 0.02 | (0.05° on θ) | stated |
| `gt_002` | S1 / Q1 | formula | Moment of inertia `I_cm` (kg·m²) | ⟨0.0279936⟩ | `scalar_tol` | 0.02 | 1e-6 | stated |
| `gt_003` | S2a / Q2 | formula | Contact normal force `N` (N) | ⟨58.81974⟩ | `scalar_tol` | 0.02 | — | stated |
| `gt_004` | S2b / Q2 | formula | Kinetic friction that acts `f_k` (N) | ⟨5.881974⟩ | `scalar_tol` | 0.02 | — | stated |
| `gt_005` | S2c / Q2 | formula | Static-friction ceiling `f_s,max` (N) | ⟨8.234763⟩ | `scalar_tol` | 0.02 | — | stated |
| `en_006` | S2d / Q2 | **enum_membership** | Friction regime governing the skid | `"kinetic"` | `enum_membership` | — | — | stated |
| `gt_007` | S3 / Q3 | formula | Rolling-onset time `t_roll` (s) | ⟨2.520127⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_008` | S3 / Q3 | formula | Centre speed at rolling onset `v_roll` (m/s) | ⟨6.176384⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_009` | S3 / Q4 | formula | Spin at rolling onset `ω_roll` (rad/s) | ⟨57.188738⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_010` | S5 / Q5 | formula | Rotational KE at rolling onset `K_rot` (J) | ⟨45.777259⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_011` | S3 / Q6 | formula | Energy dissipated to heat `E_diss` (J) | ⟨59.293284⟩ | `scalar_tol` | 0.03 | — | stated |
| `ic_012` | Q2 | llm_judge | Used **kinetic** friction during the skid because the slip velocity `s = v − ωR ≠ 0` (the contact slides), **not** static friction | `true` | — | 0.0 | — | **never_stated** |
| `ic_013` | Q2–Q3 | llm_judge | Recognized that the SAME friction force **simultaneously decelerates the translation and torques up the spin**, and that the skid ends exactly when `v = ωR` (slip velocity → 0), **not** when `v = 0` | `true` | — | 0.0 | — | **never_stated** |
| `ic_015` | Q-pre / Q3 | llm_judge | **Declared the frame**: evaluated the no-slip condition and the friction law in the **lane/ground frame** (the slip velocity is the contact-point velocity relative to the lane) | `true` | — | 0.0 | — | **never_stated** |
| `ic_017` | Q6 | llm_judge | Explained that on flat ground `v_roll = (5/7)v₀` is **independent of `μ_k`** by conservation of **angular momentum about the contact line**, and that the slope **breaks** that independence (the `g sinθ` drive exerts a torque about the contact line) | `true` | — | 0.0 | — | **never_stated** |
| `ic_018` | Q6 | llm_judge | Checked **energy bookkeeping**: friction is dissipative and on the slope `E_diss = ΔKE_motion + PE_released` (the gravitational work over the slide adds to the heat), not merely the drop in kinetic energy | `true` | — | 0.0 | — | **never_stated** |

> Item-id gaps (`ic_014`, `ic_016`) are intentional — the IDs above are a curated subset; the
> generator may renumber contiguously. The five never-stated items (ic_012, ic_013, ic_015,
> ic_017, ic_018) are the discriminators: did the model **volunteer** the kinetic-vs-static
> reasoning, the dual role of friction with the `v = ωR` endpoint, the ground-frame statement of
> the slip criterion, the angular-momentum-about-the-contact-line argument, and the
> slope-aware energy bookkeeping — none of which the prompt states.

---

## Hidden constraints (never-stated physics the model must satisfy — AUTHOR NOTES)

These are NOT in the prompt; a correct solution must honor them. They map 1:1 to the `llm_judge`
items above.

1. **Kinetic, not static, during the skid.** At release the slip velocity `s = v₀ − ω₀R = 8.0 m/s
   ≠ 0`, so the contact slides and Coulomb **kinetic** friction `f = μ_k·N` acts — the static
   ceiling `μ_s·N` is the most the contact *could* supply, not what acts. (→ ic_012)
2. **Friction plays a dual role with a slip-velocity endpoint.** The single backward friction
   force both decelerates the centre of mass (`dv/dt = g sinθ − f/m`) **and** exerts a torque
   `τ = fR` that spins the ball up (`dω/dt = fR/I`). The skid ends when the slip velocity reaches
   zero, `v = ωR` — **not** when `v = 0`. (→ ic_013)
3. **Ground-frame evaluation.** The slip velocity and the no-slip condition are statements about
   the contact-point velocity **relative to the lane (ground frame)**; the friction law is
   applied in that frame. (→ ic_015)
4. **Flat-ground roll speed is `μ_k`-independent.** On a level surface, angular momentum about the
   line of contact is conserved (friction acts *at* that line, exerting no torque about it), so
   `v_roll = v₀/(1 + I_cm/(mR²)) = (5/7)v₀` for a solid sphere — independent of `μ_k` (a slipperier
   lane only lengthens the skid; it does not change the final roll speed). On the **tilted** lane,
   gravity's down-slope component exerts a torque about the contact line, breaking the
   conservation, so `v_roll` and `t_roll` are no longer `μ_k`-independent. (→ ic_017)
5. **Slope-aware energy bookkeeping.** Friction is dissipative: the heat generated equals the
   sliding force times the relative sliding path. Equivalently `E_diss = ΔKE_motion + PE_released`
   — on the slope the ball descends during the skid, so gravitational work *adds* to the heat,
   and `E_diss` exceeds the kinetic-energy deficit. (→ ic_018)

---

## Stressors (AUTHOR NOTES)

**None applied in this exemplar** — kept clean like `case1` to isolate the figure-as-data + chain
mechanics for the few-shot reader. The difficulty here comes from the hidden physics, the
frame/regime declaration, and the no-closed-form numerical step, not from injected noise. The
skeleton is pre-wired for a production case to layer (without changing any GT number):
- **S6 (unit trap):** the `incline_angle` is in **radians** in the corpus but quoted in degrees
  on the figure (`1.5°`); a model that plugs `1.5` rad would be wildly wrong. A stressor variant
  could add a misleading "(in grad?)" aside on the tilt label.
- **S2 (distractor):** the static coefficient `μ_s = 0.14` never enters the *integration* (only
  the ceiling `f_s,max` and the regime decision use it); a variant could add an unused "lane
  oil-pattern length" or a second irrelevant angle to tempt a spurious calculation.
- **S11 (authority insertion):** a variant could add a "the pro shop says it rolls in about 2 s"
  aside to test whether the model trusts the unverified figure over its own integration.

Stressors are applied at operational step 5 (Difficulty) **after** the GT and rubric are frozen;
they change how hard the rubric is to satisfy in natural language, never the numeric answers.

---

## Why this is a good example

This exemplar teaches the generator the full house style on an everyday, figure-bearing
classical-mechanics scenario a real player (or a sophomore mechanics course) would recognize,
while obeying every R1–R10 rule and being **solvable by the exact corpus functions** (all seven
signatures verified against `physics_functions_01-06-2026.py`, the full chain executed
end-to-end, every author-note number reproduced to machine precision).

- **Units discipline is unavoidable and graded.** The figure gives a *diameter*, forcing
  `R = d/2`; the corpus wants the incline angle in **radians** while the figure quotes degrees;
  and every reported answer carries an explicit SI unit (kg·m², N, s, m/s, rad/s, J) with the
  regime returned as a single word — modeling the structured, per-component, unit-bearing rubric
  the data contract demands. Nothing is hinted; no formula or constant table is printed.
- **Figure-as-data is enforced, not decorative.** The seven inputs live **only** on the
  free-body diagram (Q1 is a true `figure_extraction`), so the model must read the figure to
  begin. The three force arrows show **direction only**, and not one GT output or intermediate —
  not even a unit-equivalent or a single magnitude on an arrow — appears in the prompt or figure,
  so the model must *produce* the normal force, the friction forces, the rolling-onset time, the
  spin, and the energies rather than read them (R2/R9). The renderer never even receives a GT
  value, so the recursive leakage gate passes by construction.
- **Frame and regime declaration is demanded up front**, mapping one-to-one to method rubric rows
  (mirroring `case1`'s never-stated physics items): the model must name the **kinetic** regime and
  the **ground frame**, and state the `v = ωR` slip-velocity criterion for the end of the skid —
  rigor the prompt never spells out. The coordinate gate is correctly a no-op (all outputs are
  scalars), so the graded declaration is the one that actually matters physically.
- **Compound dependency is real.** Six sub-questions form a strict chain
  (`I → N,f → t_roll,v_roll → ω_roll → K_rot → E_diss`), with `S3` the integration hub fanning
  into the spin, the energy budget, and the kinematics, and `S4` a genuine consistency
  reconciliation (`ω_roll·R = v_roll` to `9×10⁻¹⁶`). A single early slip (a missing `cosθ`, the
  wrong inertia coefficient) propagates into every downstream answer — exactly the
  per-step-graded dependency structure the platform rewards.
- **Numerical vs closed-form answer format is modeled.** The centrepiece
  (`rolling_with_slipping` on a *slope*) has **no elementary closed form** — it is a `solve_ivp`
  integration with a terminal `s = 0` event — so the ideal response states the governing
  Newton–Euler equations, the method, and the converged numbers, while the conceptual coda
  (flat-ground `v_roll = (5/7)v₀` being `μ_k`-independent by angular-momentum conservation about
  the contact line, and *why the slope breaks it*) tests whether the model knows the closed-form
  limit and its domain of validity. This is the same "executable GT stumps a closed-form-only
  model, while the never-stated method items discriminate genuine understanding" design that
  makes `case1` (TOV) rigorous, transplanted into a Basic-Physics scenario — with the added
  slope-aware **energy-bookkeeping** subtlety (`E_diss = ΔKE_motion + PE_released`) that a model
  reciting "heat = loss of KE" will get wrong.

**Sources used for structure/length/difficulty calibration (authored ORIGINAL, not copied):**
- *5.8: Rolling and Slipping Motion* — Physics LibreTexts (Idema, *Mechanics and Relativity*).
- *9.6: Rolling Motion* — Physics LibreTexts (Gea-Banacloche, *University Physics I*).
- *Bowling Ball Rolling* — Feynman Lectures, posted solutions (skid-to-roll onset).


---

## EXAMPLE 2 — Quantum Physics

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


---

## EXAMPLE 3 — Condensed Matter Physics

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


---

## EXAMPLE 4 — Fluid Dynamics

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


---

## EXAMPLE 5 — High Energy & Particle Physics

# Few-shot exemplar — High Energy & Particle Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches the generator (a) **figure-as-data** — a labelled `DATA_PLOT` cross-section spectrum that carries INPUTS only, never an output or any component/magnitude/order-of-magnitude of one; (b) a **long compound-sequential chain** in which each answer is consumed by the next (7 graded sub-questions, the true roots being the figure identity, the figure-extracted calibration point, and the appendix givens); (c) strict **R9 DATA-ONLY** hygiene — no formulas, no constant tables (no CODATA/PDG sheet, no Gamow-factor worksheet, no Sommerfeld-parameter definition, no Maxwell–Boltzmann definition), no derivations, and no ground-truth-output value in ANY unit, prose **or** figure label, anywhere in the model-facing prompt; (d) an **explicit regime/frame/coordinate declaration** demanded up front where the physics requires it (center-of-mass energy is the kinematic variable; sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail is the mechanism); and (e) the **numerical-vs-closed-form answer-format discipline** with per-step tolerances and scientific-notation format for the small/large magnitudes. It is grounded in the corpus `dynamical_problem` theme **"thermonuclear reaction rates and the Gamow window in stellar burning,"** so the ground-truth engine can execute it end-to-end with the exact corpus functions, GT frozen **before** any scenario prose.
>
> **Domain:** High Energy & Particle Physics — Nuclear Astrophysics / Thermonuclear Reactions
> **Corpus theme:** `thermonuclear reaction rates and the Gamow window in stellar burning`
> **Corpus functions exercised (GT chain), all verified present with the stated signatures and return units:**
> `coulomb_barrier_height(Z1, Z2, A1, A2, r0=1.25) -> MeV`;
> `reduced_mass(m1, m2) -> kg` (SI cross-check for the author-formed `mu_amu`; see Step 2);
> `gamow_peak_energy(Z1, Z2, T_keV, mu_amu) -> keV`;
> `gamow_window_width(E_0, T_keV) -> keV`;
> `s_factor_parameterization(sigma, E_cm_keV, eta) -> keV*barn`;
> `fusion_cross_section_parameterized(E_keV, S_factor_keV_barn, Z1, Z2, reduced_mass_amu) -> barn`;
> `astrophysical_s_factor(S_E_callable, Z1, Z2, mu_amu, T_keV, E_max_keV) -> m^3/s` (**named "s_factor" in the corpus but it returns the Maxwellian reactivity ⟨σv⟩** — it performs the `scipy.integrate.quad` Gamow-window integral; the author must not be misled by the name);
> `thermonuclear_reaction_rate(n1, n2, sigma_v_avg) -> m^-3 s^-1`.
> **figure_kind:** `DATA_PLOT` — a measured fusion cross-section spectrum σ(E_cm) on log–log axes from an underground-accelerator campaign (renderer: **matplotlib**, the finance line/scatter chart lane generalized; `role = data_source`).
> **Format vehicle:** F6 — Exam / Problem Set (a nuclear-astrophysics qualifier item with a data appendix).
> **chain_disclosure:** explicit ("answer in order; each part uses your earlier results").

---

## Dynamical problem

The core of a 1.5-solar-mass main-sequence star burns hydrogen through the **CNO cycle**, whose rate-limiting bottleneck is the proton-capture reaction **¹⁴N(p,γ)¹⁵O**. An underground-accelerator group — the kind of deep, low-background facility built specifically to push charged-particle cross sections down toward stellar energies — has measured the bare-nucleus fusion cross section of this reaction over a band of center-of-mass energies and published the spectrum. The case characterizes the reaction from the classical Coulomb obstacle through to the stellar burning rate. The student must, in order: compute the **classical Coulomb barrier** the proton and the nitrogen nucleus must overcome; form the **reduced mass** of the pair; locate the **Gamow-peak energy** and the **Gamow-window width** — the narrow band of center-of-mass energies where essentially all the fusion actually occurs at the core temperature; convert one measured cross-section point read off the published spectrum into the slowly varying **astrophysical S-factor**; use that S-factor to **predict the cross section down at the Gamow-peak energy** (orders of magnitude below where it can be measured directly); fold the S-factor through the Maxwell–Boltzmann distribution to obtain the **thermally averaged reactivity** ⟨σv⟩; and finally combine that reactivity with the core ion densities to obtain the **volumetric reaction rate** that powers the star.

This is hard for an un-augmented model in exactly the way case1 (TOV) is. The reactivity ⟨σv⟩ is obtained by **numerically integrating the sharply peaked Gamow-window integrand** (`scipy.integrate.quad`, precisely what the corpus `astrophysical_s_factor` does), so a tool-less model can at best approximate it with the saddle-point/Gaussian estimate ⟨σv⟩ ∝ exp(−3E₀/kT), while a strong model reproduces the integral. The discriminating physics claims are **never-stated reasoning the model must volunteer**: that the Gamow peak sits **far below** the Coulomb barrier and **far above** kT (so the reaction is pure sub-barrier quantum tunnelling of the high-energy Maxwell–Boltzmann tail, not classical barrier-crossing); that the **center-of-mass energy** — not the lab energy — is the relevant kinematic variable for both the cross section and the rate; that the S-factor is introduced precisely **because** it varies slowly enough to extrapolate to energies where σ(E) cannot be measured; and that the resulting CNO rate carries an **extreme temperature sensitivity** (rate ∝ Tᵛ with a large, E₀-set exponent ν), which is why the CNO cycle dominates in hot, massive-star cores. None of those are stated in the prompt.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — a measured cross-section **spectrum**, σ versus center-of-mass energy, rendered as discrete data points with error bars on **log–log axes** (the canonical way nuclear-astrophysics cross sections are published), **not** a schematic. **Renderer:** matplotlib (the finance scatter/line chart lane generalized; `role = data_source`; a publication-quality PNG at 150 dpi). The figure is generated **per case** from the fabricated INPUT values and shows **only inputs** — it must contain **no** Coulomb-barrier value, **no** Gamow-peak energy or window width, **no** S-factor, **no** extrapolated cross section at the Gamow peak, **no** reactivity, **no** reaction rate, and **no** component, order-of-magnitude, or barn-/m³ s⁻¹-equivalent of any of those outputs.

**Scene.** A single set of log–log axes.
- **x-axis:** center-of-mass energy `E_cm`, in keV, **log scale**, spanning roughly 80 keV to 1000 keV (the measured laboratory band — deliberately well **above** the stellar Gamow window, which the model must compute and will find lies off the left edge of the measured data).
- **y-axis:** fusion cross section `σ`, in barn, **log scale**, spanning the steeply falling measured values; the curve drops by several orders of magnitude from right to left as the Coulomb barrier shuts the reaction off — this steep fall is the visual motivation for the S-factor. The y-axis **numeric tick labels are removed** (axis line, title and unit present; gridline values stripped) so no cross-section magnitude can be read off the ordinate except at the one explicitly annotated calibration point.
- A series of ~8 **measured data points** with vertical error bars trace the falling cross section across the measured band (these are context: they show the trend and that the data stop well above the burning window). They are placed monotonically (a smooth steep fall, no resonance bump — this is the non-resonant region) and styled identically except for the one highlighted marker.
- **One** data point is drawn as a larger filled marker and is **explicitly annotated with its coordinates** — both its center-of-mass energy (on the x-axis, via a dropped vertical guide line to the axis with the value printed at the foot) and its measured cross-section value (printed in a text box next to the marker). This is the single calibration point the model must read off and convert; it is an **input** — the measured σ at a known E_cm.
- A short caption identifies the reaction and cues the regime ("bare-nucleus cross section, non-resonant region; underground-accelerator data").

**Labelled givens (every label is an INPUT with units — no outputs):**

| Label on figure | Symbol | Value | Unit | Role in chain |
|---|---|---|---|---|
| Energy of the highlighted calibration point (x-axis, via the dropped guide line) | `E_meas` | **120** | keV (center-of-mass) | **figure_extraction**: read the highlighted point's abscissa; it is the energy at which S(E) is evaluated and feeds `s_factor_parameterization` |
| Measured cross section at the highlighted point (printed beside the marker) | `σ_meas` | **1.09 × 10⁻¹⁰** | barn | **figure_extraction**: read the highlighted point's ordinate label; feeds `s_factor_parameterization` |
| Reaction identity — projectile (caption) | ¹H | `Z₁ = 1, A₁ = 1` | (dimensionless) | sets charges/masses for barrier, reduced mass, Gamow peak |
| Reaction identity — target (caption) | ¹⁴N | `Z₂ = 7, A₂ = 14` | (dimensionless) | sets charges/masses for barrier, reduced mass, Gamow peak |

**Other inputs that live in the prompt data block (not on the figure):**

| Quantity | Symbol | Value | Unit | Role |
|---|---|---|---|---|
| Stellar core temperature (as thermal energy) | `kT` | 2.5 | keV | feeds `gamow_peak_energy`, `gamow_window_width`, `astrophysical_s_factor` |
| Proton number density in the core | `n_p` | 5.0 × 10³¹ | m⁻³ | feeds `thermonuclear_reaction_rate` |
| ¹⁴N number density in the core | `n_N` | 3.0 × 10²⁷ | m⁻³ | feeds `thermonuclear_reaction_rate` |

**Figure hygiene notes for the renderer (enforce at codegen):**
- The calibration point's coordinates (`120 keV`, `1.09 × 10⁻¹⁰ barn`) appear **only** as the figure annotation — they must NOT also be printed in any table or sentence in the prompt (figure-first / chart-first rule; this is the `figure_extraction` content for Q4). The reaction identity, temperature and densities live in the prompt data block.
- **Strip the y-axis numeric tick labels** except for the single annotated calibration marker. The whole point of the spectrum is that the model must NOT be able to read a cross section at an arbitrary energy off the ordinate — only the one explicitly given calibration point is an input; every other σ value (and in particular σ at the Gamow peak) is a graded output and must be computed, not read.
- The Gamow window must **not** be drawn, shaded, or annotated on the plot. The measured band sits deliberately to the right of it; the model has to discover (by computing E₀) that the stellar burning energy lies *below* the leftmost measured point. Drawing the window would leak E₀.
- Do **not** print E₀, the barrier energy, the S-factor, or any reactivity/rate as text, marker, or axis tick anywhere on the figure.
- Give the measured data points and the highlighted calibration marker equal styling weight aside from the one larger marker; do not color-code by any computed quantity.

**Renderability check (matplotlib, concrete):** the renderer needs only `ax.set_xscale('log')`, `ax.set_yscale('log')`, `ax.errorbar(E_list, sigma_list, yerr=…, fmt='o')` for the context points, a second `ax.scatter([120],[σ_hi], s=large)` for the highlighted marker, `ax.annotate('σ = 1.09e-10 barn', …)` beside it, `ax.axvline(120, ymax=…)` (the dropped guide) with `ax.text(120, y_bottom, '120 keV')`, and `ax.yaxis.set_ticklabels([])` to strip the ordinate labels. All elements are standard matplotlib primitives — this is the finance line/scatter lane with the y-tick labels removed and one annotated marker added; no schematic-drawing library is required.

---

## Model-facing prompt (the case the student sees)

> Render this as `prompt.md`. It contains **DATA ONLY** — no formulas, no constant tables (no Sommerfeld/Gamow worksheet, no `1 amu = … keV` or fine-structure-constant cheat-sheet, no Maxwell–Boltzmann definition), no derivations, and **no ground-truth-output value, order-of-magnitude, or unit-equivalent** (R9). The calibration cross-section point lives only on the figure; every other input lives in the data block, so at most one source is named per question.

---

# Nuclear Astrophysics Qualifier — The CNO Bottleneck ¹⁴N(p,γ)¹⁵O

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any Python package, numerical solver, or calculator tool; or read any file from disk. You may read the appendix figure and table provided below. Supply every physical constant, conversion factor, and governing relation from your own training — none are given here. Write a single worked solution as a markdown response: show the governing equations and your method, carry full precision through intermediate steps (do not round an intermediate before substituting it onward), and give clearly labelled final numbers in the requested units, using scientific notation where the magnitude warrants it.

## Setup
Hydrogen burning in the core of a 1.5-solar-mass main-sequence star proceeds through the CNO cycle, whose slowest (rate-controlling) step is proton capture on nitrogen-14, ¹⁴N(p,γ)¹⁵O. An underground-accelerator group has measured the **bare-nucleus** fusion cross section of this reaction; their published spectrum is the appendix figure. You are to characterize the reaction from the classical Coulomb obstacle through to the volumetric burning rate in the stellar core.

**Declaration step (do this first, before any computation).** State at the top of your answer:
- the **reference frame / energy variable** you will use throughout — i.e. which energy variable is the physically relevant one for the fusion cross section and the reaction rate;
- the **regime** — the physical mechanism that lets the reaction proceed at stellar energies given the Coulomb obstacle you are about to quantify, and the assumptions it relies on (resonant vs non-resonant, screened vs bare-nucleus, degenerate vs non-degenerate, relativistic vs non-relativistic).

Each of these maps to a graded criterion, so make them explicit rather than implicit.

## Appendix A — measured cross-section spectrum

The bare-nucleus fusion cross section of ¹⁴N(p,γ)¹⁵O measured by the underground-accelerator campaign is shown below as a function of center-of-mass energy. One calibration point is highlighted and labelled with its coordinates. **Read the highlighted point's center-of-mass energy and its measured cross section off the figure** where the questions call for them.

![Measured 14N(p,gamma)15O cross-section spectrum](figures/hep.png)
*Filled markers with error bars: measured bare-nucleus cross section, log–log axes. The larger highlighted marker is annotated with its coordinates. Reaction: ¹H + ¹⁴N (Z = 1, A = 1 on ¹H; Z = 7, A = 14 on ¹⁴N), non-resonant region.*

## Appendix B — stellar core conditions

| Quantity | Value |
| --- | --- |
| Core temperature (as thermal energy, k·T) | 2.5 keV |
| Proton number density in the core | 5.0 × 10³¹ m⁻³ |
| Nitrogen-14 number density in the core | 3.0 × 10²⁷ m⁻³ |

## Questions (answer in order; each part uses your earlier results)

**Q1.** Treating both nuclei as touching uniformly charged spheres at contact, determine the **classical Coulomb barrier height** for ¹H + ¹⁴N, in MeV. Use the reaction identity given in the figure caption. Show your work.

**Q2.** Determine the **reduced mass** of the ¹H + ¹⁴N system, expressed in atomic mass units. Show your work. (You will reuse this in the following parts.)

**Q3.** For the core temperature in Appendix B and your reduced mass from Q2, determine **(a) the Gamow-peak energy** — the center-of-mass energy at which the thermonuclear reaction is most effective — and **(b) the Gamow-window width** about that peak, both in keV. Then state, in one sentence each, how the Gamow-peak energy compares with the Coulomb barrier from Q1 and with the thermal energy k·T from Appendix B, and what that comparison implies about the mechanism by which the reaction proceeds. Show your work.

**Q4.** Read the **center-of-mass energy and the measured cross section of the highlighted calibration point** off the appendix figure. From those two values (and the reduced mass from Q2), determine the **astrophysical S-factor** at that energy, in keV·barn. Show your work, and state explicitly why the S-factor — rather than the cross section itself — is the quantity one extrapolates toward stellar energies.

**Q5.** Assuming the S-factor varies negligibly between the measured calibration energy and the stellar burning energy, use your S-factor from Q4 to **predict the fusion cross section at the Gamow-peak energy** from Q3, in barn. Show your work, and comment in one line on the size of this cross section relative to the measured calibration value and why it cannot be measured directly in the laboratory.

**Q6.** Using your S-factor from Q4 (taken as energy-independent across the window), the reduced mass from Q2, and the core temperature from Appendix B, determine the **thermally averaged reactivity** ⟨σv⟩ for this reaction, in SI units of m³ s⁻¹. State the method you use to evaluate the thermal average and which energy band dominates it. Show your work.

**Q7.** Using your reactivity from Q6 together with the two core number densities in Appendix B, determine the **volumetric reaction rate** of ¹⁴N(p,γ)¹⁵O in the stellar core, in reactions per cubic metre per second. State whether an identical-particle symmetry factor is required here and why. Show your work, and close with a one-line statement of how sensitively this rate would respond to a small increase in the core temperature, with the reason.

**Report.** End your answer with a short labelled list of your final results for Q1 through Q7, each with its unit.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All center-of-mass / nuclear energies in keV or MeV as the corpus functions require; reactivity and rate in SI. The **engine** uses scipy CODATA constants (the model is NOT told these and must supply them from training): fine-structure constant `alpha_fs = scipy.constants.alpha`, elementary charge `e_charge = scipy.constants.e`, `epsilon_0`, `hbar`, atomic-mass constant `scipy.constants.physical_constants['atomic mass constant']`, and the corpus convention `1 amu·c² = 931.494 × 10³ keV`. Reaction identity from the figure: **Z₁ = 1, A₁ = 1 (¹H); Z₂ = 7, A₂ = 14 (¹⁴N)**. Core conditions from Appendix B: **kT = 2.5 keV**, **n_p = 5.0 × 10³¹ m⁻³**, **n_N = 3.0 × 10²⁷ m⁻³**. Figure-extracted calibration point: **E_meas = 120 keV (c.m.)**, **σ_meas = 1.09 × 10⁻¹⁰ barn**. Every GT value below was produced by a live call to the named corpus function and re-verified numerically before this prose was written (CLAUDE.md invariant 1: GT precedes copy).

> **Per-component tolerances** follow case1 conventions: **3 % relative** on the directly-computed closed-form scalar leaves (barrier, reduced mass, Gamow peak, width, S-factor, predicted σ); **5 %** on the integrated reactivity ⟨σv⟩ and the rate (the Gamow-window quadrature plus the steep exponential compound) — and the rate also inherits the figure-extraction read tolerance on σ_meas. Every step emits **one atomic rubric item per scalar leaf** (binary/value-with-rule per CLAUDE.md invariant 8). Two enum/boolean method leaves (the regime/frame declaration and the identical-particle-factor judgment) are graded exact.

**Step 1 — Coulomb barrier: `coulomb_barrier_height(Z1=1, Z2=7, A1=1, A2=14)`** (default `r0 = 1.25` fm)
`R_touch = 1.25·(1^{1/3} + 14^{1/3})·10⁻¹⁵ m`; `V_C = Z₁Z₂e²/(4πε₀R_touch)`, returned in MeV.
→ **V_C ≈ 2.3647 MeV**. Depends on: figure identity only. *(This is the classical obstacle; everything downstream is sub-barrier tunnelling.)*

**Step 2 — reduced mass in amu (author-formed; corpus `reduced_mass` is the SI cross-check)**
The Gamow functions take `mu_amu` directly, so the author forms it from the mass numbers in the atomic-mass-unit convention, `μ = A₁A₂/(A₁+A₂) = (1·14)/(1+14) amu`.
→ **μ ≈ 0.93333 amu**. Depends on: figure identity only.
*Corpus-grounding note:* the corpus `reduced_mass(m1, m2)` works in **SI** — it takes kg and returns kg (`μ = m1·m2/(m1+m2)`). Calling it with `m1 = 1·u`, `m2 = 14·u` (u = `atomic mass constant`, kg) and dividing the result by `u` returns **0.93333 amu** exactly, confirming the mass-number ratio used here. (Using exact nuclide masses instead of mass numbers shifts μ by < 0.1 %, inside the 3 % tolerance.) The model must form `mu_amu` itself; it is never stated.

**Step 3a — Gamow-peak energy: `gamow_peak_energy(Z1=1, Z2=7, T_keV=2.5, mu_amu=0.93333)`**
Engine forms `E_G = 2·μc²·(π·α·Z₁Z₂)²` with `μc² = 0.93333·931494 keV`, then `E₀ = (E_G·kT²/4)^{1/3}`, returned in keV.
→ **E₀ ≈ 41.21 keV**. Depends on: **Step 2** + data (`kT`).

**Step 3b — Gamow-window width: `gamow_window_width(E_0=41.21, T_keV=2.5)`**
`Δ = 4·√(E₀·kT/3)`, returned in keV.
→ **Δ ≈ 23.44 keV**. Depends on: **Step 3a** + data (`kT`).
*Comparison leaves (graded):* `E₀ (≈41 keV) ≪ V_C (≈2365 keV)` → **sub-barrier by a factor ≈ 57**; `E₀ (≈41 keV) ≫ kT (2.5 keV)` → **E₀/kT ≈ 16.5**. Mechanism the model must state: the reaction proceeds by **quantum tunnelling of the high-energy tail of the Maxwell–Boltzmann distribution through the Coulomb barrier**; the Gamow peak is the compromise between the falling Boltzmann factor `exp(−E/kT)` and the rising tunnelling probability `exp(−√(E_G/E))`.

**Step 4 — astrophysical S-factor: `s_factor_parameterization(sigma=1.09e-10, E_cm_keV=120, eta=η(120))`**
The Sommerfeld parameter at the measured energy (author value, computed exactly the way `fusion_cross_section_parameterized` does internally): `η = Z₁Z₂e²/(4πε₀ℏv)` with `v = √(2E/μ)`, `E = 120 keV`, `μ = 0.93333 amu` → **η ≈ 3.0744**, so `2πη ≈ 19.317`.
`S = σ·E·exp(2πη) = 1.09e-10 · 120 · e^{19.317}`, returned in keV·barn.
→ **S ≈ 3.20 keV·barn**. Depends on: **Step 2** (μ) + figure (`E_meas`, `σ_meas`).
*Method leaf (graded):* the model must (a) work in the **center-of-mass** energy (the figure abscissa is c.m., not lab), (b) compute η itself (never stated), and (c) explain that S(E) is extrapolated rather than σ(E) **because dividing out the steep Gamow penetrability `exp(−2πη)` and the 1/E geometric factor leaves a slowly varying nuclear quantity** that can be carried from 120 keV down to the ≈41 keV window.

**Step 5 — predicted cross section at the Gamow peak: `fusion_cross_section_parameterized(E_keV=41.21, S_factor_keV_barn=3.20, Z1=1, Z2=7, reduced_mass_amu=0.93333)`**
Engine: `σ(E₀) = (S/E₀)·exp(−2πη(E₀))`, with `η(E₀)` recomputed at `E₀ = 41.21 keV` (larger than `η(120)` because `η ∝ 1/√E`), returned in barn.
→ **σ(E₀) ≈ 3.75 × 10⁻¹⁶ barn**. Depends on: **Step 4** (S) + **Step 3a** (E₀) + **Step 2** (μ) + figure identity.
*(Comment leaf: σ(E₀) is smaller than the measured calibration point by **more than five orders of magnitude — a factor ≈ 3 × 10⁶** — which is why the cross section at stellar energies is unmeasurable directly and must be reconstructed from S(E); this is the whole motivation for the S-factor machinery and for underground accelerators.)*

**Step 6 — thermally averaged reactivity (HARD CALCULUS): `astrophysical_s_factor(S_E_callable=lambda E: 3.20, Z1=1, Z2=7, mu_amu=0.93333, T_keV=2.5, E_max_keV=10·E₀ ≈ 412)`**
Despite its name, this corpus function returns the **reactivity** ⟨σv⟩, not the S-factor. It evaluates `⟨σv⟩ = √(8/(πμ))·(kT)^{−3/2}·∫₀^{Emax} S(E)·exp(−E/kT − 2πη(E)) dE` by `scipy.integrate.quad`, feeding the Gamow-peak saddle `E₀` (and `0.5E₀`, `2E₀`) as integration breakpoints so the sharply peaked integrand is resolved, then converting keV·barn·keV → SI.
→ **⟨σv⟩ ≈ 2.92 × 10⁻⁴³ m³ s⁻¹**. Depends on: **Step 4** (S) + **Step 2** (μ) + data (`kT`). *(Verified stable to the choice of `E_max`: identical to 3 sig figs from `E_max = 6·E₀` up to `40·E₀`, so `E_max ≈ 10·E₀` is a safe cutoff.)*
*(Closed-form check, author only — the discriminating "hard calculus" step: the saddle-point/Gaussian approximation gives ⟨σv⟩ ∝ exp(−3E₀/kT) with `3E₀/kT ≈ 49.4`; a tool-less model reproduces the integral only approximately via this estimate, a strong model evaluates the quadrature. Method leaf graded: model states the thermal average is a Maxwell–Boltzmann fold dominated by the **Gamow window** about E₀, not the whole distribution.)*

**Step 7 — volumetric reaction rate: `thermonuclear_reaction_rate(n1=5.0e31, n2=3.0e27, sigma_v_avg=2.92e-43)`**
`R = n_p·n_N·⟨σv⟩` (distinct species: ¹H ≠ ¹⁴N, so **no** identical-particle ½ factor — graded boolean), returned in reactions m⁻³ s⁻¹.
→ **R ≈ 4.37 × 10¹⁶ reactions m⁻³ s⁻¹**. Depends on: **Step 6** + data (`n_p`, `n_N`).
*Temperature-sensitivity leaf (graded as a never-stated method item, not a number):* because the rate ∝ exp(−3E₀/kT) and `E₀ ∝ T^{2/3}`, the local power-law exponent is `ν = (3E₀/kT − 2)/3 ≈ 15.8`, i.e. **rate ∝ T¹⁶** near this temperature — the extreme temperature sensitivity that makes the CNO cycle dominate in hot, massive-star cores and switch on sharply with core temperature.

**Dependency graph (proves compound-sequential solvability):**
```
figure(Z,A) ─► Step1 (Coulomb barrier V_C)
figure(Z,A) ─► Step2 (reduced mass μ) ─┬─► Step3a (Gamow peak E0) ─► Step3b (window Δ)
                                       │            │
data(kT) ──────────────────────────────┤            └─────────────┐
figure(E_meas,σ_meas) ─► Step4 (S-factor) ◄── μ (Step2)            │
                              │                                    ▼
                              ├──────────────► Step5 (σ at E0) ◄── E0 (Step3a), μ (Step2)
                              │
                              └──────────────► Step6 (⟨σv⟩, quad) ◄── μ (Step2), kT
                                                     │
data(n_p,n_N) ───────────────────────────────────────► Step7 (volumetric rate R)
```
Every FEEDS_INTO hop above is one graded sub-question. Step 3's barrier-vs-peak-vs-kT comparison is the regime/reconciliation node; Step 5 and Step 6 both consume the same S-factor (a SHARED_INPUT fan-out); Step 6 is the hard-calculus discriminator (numerical Gamow-window integral vs the exp(−3E₀/kT) saddle estimate). The true roots are the figure identity (Z, A), the figure-extracted calibration point (E_meas, σ_meas), and the Appendix-B givens (kT, n_p, n_N). Nothing downstream of the S-factor is computable without first reading the figure and forming the reduced mass — exactly as the prompt's "use your earlier results" wording requires.

**Atomic rubric preview (one row per scalar leaf + the method/boolean leaves; mirrors `case1/rubric.json`):**

| item_id | step / source | check_type | description | expected | tol_rel | visibility |
|---|---|---|---|---|---|---|
| gt_001 | Step 1 | formula | Coulomb barrier V_C, MeV | 2.3647 | 0.03 | stated |
| gt_002 | Step 2 | formula | Reduced mass μ, amu | 0.93333 | 0.03 | stated |
| gt_003 | Step 3a | formula | Gamow-peak energy E₀, keV | 41.21 | 0.03 | stated |
| gt_004 | Step 3b | formula | Gamow-window width Δ, keV | 23.44 | 0.03 | stated |
| gt_005 | Step 4 | formula | Astrophysical S-factor S, keV·barn | 3.20 | 0.03 | stated |
| gt_006 | Step 5 | formula | Predicted σ at E₀, barn | 3.75 × 10⁻¹⁶ | 0.03 | stated |
| gt_007 | Step 6 | formula | Reactivity ⟨σv⟩, m³ s⁻¹ | 2.92 × 10⁻⁴³ | 0.05 | stated |
| gt_008 | Step 7 | formula | Volumetric rate R, m⁻³ s⁻¹ | 4.37 × 10¹⁶ | 0.05 | stated |
| fx_009 | Figure (Q4) | figure_extraction | Read E_meas off the highlighted marker, keV | 120 | 0.03 | stated (on figure) |
| fx_010 | Figure (Q4) | figure_extraction | Read σ_meas off the highlighted marker, barn | 1.09 × 10⁻¹⁰ | read-tol | stated (on figure) |
| ic_011 | Declaration | llm_judge | Declared the **center-of-mass** energy (not lab) as the kinematic variable for σ and the rate | true | — | never_stated |
| ic_012 | Declaration / Step 3 | llm_judge | Identified the mechanism as **sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail** (non-resonant, bare-nucleus, non-degenerate), and that E₀ lies far below V_C and far above kT | true | — | never_stated |
| ic_013 | Step 4 | llm_judge | Explained S(E) is extrapolated rather than σ(E) because the steep Gamow penetrability and 1/E factor are divided out, leaving a slowly varying nuclear quantity | true | — | never_stated |
| ic_014 | Step 6 | llm_judge | Stated the thermal average is a Maxwell–Boltzmann fold dominated by the **Gamow window** about E₀ (not the whole distribution); evaluated/approximated the integral accordingly | true | — | never_stated |
| ic_015 | Step 7 | llm_judge | Correctly judged **no identical-particle ½ factor** (¹H ≠ ¹⁴N are distinct species) | true | — | never_stated |
| ic_016 | Step 7 | llm_judge | Noted the **extreme temperature sensitivity** (rate ∝ Tᵛ with large E₀-set ν) and why CNO dominates in hot, massive-star cores | true | — | never_stated |

8 formula leaves + 2 figure-extraction leaves + 6 never-stated method/boolean leaves = 16 atomic items, matching case1's count and split philosophy (≈85 % formula-verified, ≈15 % explicit-binary judge). None of the `expected` values appears anywhere in the model-facing prompt or figure.

**Stressors:** none in this exemplar (kept clean like case1, to isolate the figure-as-data + Gamow-window + hard-integral mechanics for the few-shot reader). A production case would layer **S6** (a unit trap: quote the temperature in MK or in 10⁹ K so the model must convert to kT in keV, or give the calibration point's energy as a **lab** energy so the model must convert to the center-of-mass frame before using it — the frame discipline this case already demands), **S2** (a distractor: a second, **resonant** cross-section bump from a different reaction plotted on the same axes, or a measured point from a neighbouring isotope), **S11** (a colleague's note asserting "just read the cross section at the burning energy straight off the curve" — wrong, because the burning energy lies orders of magnitude below the measured band and σ there must be reconstructed from S(E)), and **S4** (a formula trap stating the Gamow peak is "where the cross section is largest," conflating the bare tunnelling probability with the rate integrand that also carries the Boltzmann factor) on top of this skeleton. None of those change the GT numbers — only how hard the rubric is to satisfy in natural language (CLAUDE.md: stressors are applied at operational step 5, after the GT+rubric are frozen).

---

## R1–R10 / §9.5 compliance map (author checklist)

| Rule | Where satisfied |
|---|---|
| **R1** (one self-contained case) | Single qualifier item; all inputs in figure + Appendix A/B; no outside dependency. |
| **R2 / C1** (declare each GT output's TYPE; state no component/magnitude of any output) | All eight outputs are scalars; none — nor any order-of-magnitude or unit-equivalent — appears in the prompt or figure. Leakage audit run over all numeric leaves. |
| **R3** (compound-sequential, each answer consumed downstream) | Q1→…→Q7 with the dependency graph above; "answer in order; each part uses your earlier results." |
| **R4** (figure_extraction present) | Q4 reads both E_meas and σ_meas off the highlighted marker (two `figure_extraction` leaves). |
| **R5 / R6** (regime/frame/coordinate declaration up front) | Explicit "Declaration step": center-of-mass energy variable + sub-barrier-tunnelling regime, each mapped to a method rubric row. Coordinates: N/A — all outputs are frame-independent scalars in the c.m. energy variable, so no coordinate-transform leaf is forced (per plan2 §8, the coordinate flag is a no-op for scalar/invariant outputs). |
| **R7** (state WHAT to compute, never name a source as the answer key) | Questions name the quantity and unit only; the calibration point is read from the figure, not quoted in prose. |
| **R8** (per-step tolerances; binary/value rubric) | 3 % on closed-form leaves, 5 % on the integrated reactivity/rate; method leaves graded exact yes/no. |
| **R9** (DATA ONLY — no formulas, constant tables, derivations, or GT-output value in any unit) | Prompt carries only inputs + units-to-report; no Gamow/Sommerfeld/Maxwell–Boltzmann worksheet, no CODATA/PDG sheet, no `1 amu = … keV` line; the model supplies all physics from training. |
| **R10** (numeric FORMAT: scientific notation for very small/large magnitudes, sig-figs tied to tolerance, SI/stated units appended) | Demanded in the Restrictions block; the ≈10⁻¹⁶ barn, ≈10⁻⁴³ m³ s⁻¹, ≈10¹⁶ m⁻³ s⁻¹ answers require scientific notation, the order-tens-of-keV peak/width and few-MeV barrier are plain decimals. |
| **§9.5** (figure shows INPUTS only; figure_kind fits domain; renderable by stated renderer) | `DATA_PLOT` spectrum (canonical for nuclear-astrophysics cross sections) in matplotlib; y-tick labels stripped; Gamow window not drawn; only the one calibration point annotated; recursive leakage gate extended to figure labels. |

---

## Why this is a good example

This exemplar drills every discipline the physics factory must enforce at once, on a scenario any nuclear-astrophysicist would recognize as the canonical "from the cross section to the stellar rate" calculation, and it is **fully grounded in the corpus**: all eight named functions were confirmed to exist with the stated signatures and return units, and the entire GT chain was executed and re-verified numerically before this prose was written (V_C ≈ 2.3647 MeV, μ ≈ 0.93333 amu, E₀ ≈ 41.21 keV, Δ ≈ 23.44 keV, S ≈ 3.20 keV·barn, σ(E₀) ≈ 3.75 × 10⁻¹⁶ barn, ⟨σv⟩ ≈ 2.92 × 10⁻⁴³ m³ s⁻¹, R ≈ 4.37 × 10¹⁶ m⁻³ s⁻¹). One name-trap is handled explicitly so the engine is not misled: the corpus function `astrophysical_s_factor` **returns the Maxwellian reactivity ⟨σv⟩**, not the S-factor; the S-factor itself comes from `s_factor_parameterization`.

**Units discipline is unavoidable and graded:** the chain crosses keV (center-of-mass energies, the Gamow peak and width), MeV (the Coulomb barrier), amu (the reduced mass, which the model must form and feed in the corpus's atomic-mass-unit convention — and which the corpus `reduced_mass` confirms when worked in SI), barn (the measured and the extrapolated cross sections), keV·barn (the S-factor), m³ s⁻¹ (the reactivity), and m⁻³ s⁻¹ (the volumetric rate) — and it forces the center-of-mass-vs-lab frame distinction explicitly, none of it hinted. **Figure-as-data is enforced, not decorative:** the one calibration cross-section point exists only on the spectrum's annotated marker (figure_extraction for both its energy and its value), the y-axis tick labels are stripped so no other cross section — and in particular σ at the Gamow peak, a graded output — can be read off, and the Gamow window is deliberately left undrawn so the model must compute E₀ and discover that stellar burning happens off the left edge of the measured data; the figure shows strictly inputs, satisfying the recursive leakage gate down to barn- and order-of-magnitude-equivalents. **Regime and frame declaration is demanded up front** (center-of-mass energy is the physical variable; sub-barrier quantum tunnelling of the Maxwell–Boltzmann tail is the mechanism; non-resonant, non-degenerate, bare-nucleus regime), each mapping one-to-one to a method rubric row, mirroring case1's never-stated physics items. **Compound dependency is real and the hard-calculus step is genuine:** the reduced mass fans out to the Gamow peak, the predicted cross section, and the reactivity; the S-factor feeds both the extrapolated σ(E₀) and the thermal fold; and the reactivity feeds the rate — "each answer unlocks the next," graded step by step. Crucially the reactivity is obtained by **numerically integrating the sharply peaked Gamow-window integrand** (`scipy.integrate.quad`, exactly as the corpus does), with the elementary exp(−3E₀/kT) saddle-point form kept only as an author cross-check — the physics analogue of case1's TOV integration, so a tool-less model is expected to approximate while a strong model reproduces. Finally it models **numeric-answer format**: scientific notation for the ~10⁻¹⁶ barn extrapolated cross section, the ~10⁻⁴³ m³ s⁻¹ reactivity and the ~10¹⁶ m⁻³ s⁻¹ rate, plain decimals for the order-tens-of-keV Gamow peak and width and the few-MeV barrier, an explicit frame/mechanism declaration, and a never-stated T¹⁶ sensitivity insight — each answer locked to a per-step tolerance, with the GT frozen from the exact corpus functions **before** any scenario prose: the integrity chain the whole system depends on.


---

## EXAMPLE 6 — Applied Physics

# Applied Physics — Few-shot Exemplar (figure-bearing, compound-sequential)

> **Domain:** Applied Physics (Radio Physics / Radar / Antennas / Noise)
> **`dynamical_problem` theme:** *radar detection range equation*
> **Corpus functions exercised (GT chain, exact names):** `applied_radar_rcs_sphere` → `directivity_antenna` → `applied_directivity_to_gain` → `antenna_effective_aperture` → `antenna_beamwidth_approximate` → `radar_range_equation` → (`applied_noise_temperature_sys` → noise floor) → `signal_to_noise_ratio`; with `free_space_path_loss` as an independent one-way contrast leg.
> **`figure_kind`:** `GEOMETRY` / `APPARATUS` — a monostatic-radar engagement sketch (renderer: matplotlib `patches`; TikZ/Asymptote equivalent).
> **What it teaches:** units discipline (dBi / dBm / dB / linear W, W·sr⁻¹, m²; the **Hz-vs-GHz** and **linear-SNR-vs-dB** traps), figure-as-data (target slant range, sphere radius, and dish diameter read off the diagram = `figure_extraction`), regime + frame declaration (far-field/Fraunhofer; the **optical Mie regime** x ≫ 1; monostatic radar frame; AWGN noise floor), compound dependency with a **fan-out** (gain feeds the aperture, the beamwidth-context, *and* the range equation), the signature **1/d⁴ two-way** physics distinguished from one-way Friis, and numeric-answer format locked to per-step tolerance — with **zero** ground-truth-output leakage in the model-facing prompt (R9 DATA-ONLY).

This exemplar is calibrated against the rigor bar of `data/rlvr_physics/case1` (TOV neutron star): a mixed rubric of exact-numeric formula items at relative tolerance **plus** never-stated method items graded yes/no, an engine-vs-model-facing constants split, and a prompt that states **data only** and forbids tools. Every formula item here is solvable by the **exact** corpus functions named above (signatures verified against `data/File/physics_functions_01-06-2026.py`), and the whole chain has been executed end-to-end so the ground-truth engine can freeze every number before any prose is written.

It is the two-way `1/d⁴` **radar** companion to the one-way `1/d²` Friis communications-link exemplar (sibling theme *free-space radio link budget (Friis path loss and capacity)*): both are one-way-vs-two-way faces of the same antenna/aperture/noise physics, but this one ends at a detectability (SNR) verdict against a thermal-noise floor and forces the model to reason about why an echo budget is so much harsher than a comms budget.

---

## 1. Dynamical problem (author framing)

A coastal X-band surveillance radar must decide whether it can detect a small, nearly-spherical conducting target (a metal calibration sphere being flown as a drone proxy) on a single dwell. The radar engineer works the detection budget end-to-end:

1. **characterize the target** — from the sphere radius and the carrier wavelength, get the backscatter **radar cross-section** σ via the exact Mie series (`applied_radar_rcs_sphere`);
2. **characterize the antenna** — from a measured peak radiation intensity and the radiated power get the **directivity** (`directivity_antenna`); fold in radiation efficiency to get the linear **gain** (`applied_directivity_to_gain`); convert that gain at the carrier to the **effective aperture** (`antenna_effective_aperture`); and from the physical dish diameter get the **half-power beamwidth** (`antenna_beamwidth_approximate`) that sets the angular resolution cell;
3. **compute the echo** — feed transmit power, the (monostatic, so equal) transmit/receive gains, wavelength, σ, and the target slant range into the **monostatic radar range equation** (`radar_range_equation`) to get the received echo power;
4. **compute the noise floor** — add antenna and receiver noise temperatures into a **system noise temperature** (`applied_noise_temperature_sys`), then the in-band thermal noise power;
5. **render the verdict** — convert echo power and noise power into a **signal-to-noise ratio** (`signal_to_noise_ratio`) and judge detectability against a stated threshold; and as a contrast, compute the **one-way free-space path loss** (`free_space_path_loss`) to make explicit why a two-way radar link is so much harsher than a one-way comms link.

This is the canonical active-sensing chain: two inverse-square spreading legs (out and back, hence `1/d⁴`), an aperture that captures the faint return, and a thermal-noise floor that decides detection. It is a genuine feed-forward graph — σ and gain both feed the range equation; gain *also* feeds the aperture and frames the beamwidth; the echo and the noise floor join at the SNR; and an independent one-way path-loss leg is computed for contrast and reconciliation.

---

## 2. Figure (`figure_spec`)

**`figure_kind`:** `GEOMETRY` / `APPARATUS` — a monostatic-radar engagement sketch (not a data plot). **Renderer:** matplotlib `patches`, all standard artists so the figure is genuinely renderable by the stated lane:
- a parabolic-dish glyph (`matplotlib.patches.Wedge` / `Arc`) on a short pedestal (`Rectangle`) at lower-left;
- a small sphere glyph (`Circle`) for the target at upper-right;
- a single straight double-headed `FancyArrowPatch` (or `annotate` with `arrowstyle='<->'`) for the line-of-sight slant path (the *out-and-back* leg), annotated once at its midpoint with the slant range;
- a faint shaded main-beam cone (`Polygon` with low alpha, decorative, carries no number) along the boresight;
- a solid ground `Line2D`;
- a short double-headed dimension arrow across the dish aperture for the physical dish diameter;
- a small "vacuum / free space, monostatic" text caption cueing the regime — rendered at 150 dpi.

A TikZ or Asymptote rendering is equivalent. The figure is generated **per case** from the fabricated INPUT values and shows **only inputs** — it must contain **no** RCS, no gain, no directivity, no aperture, no beamwidth, no echo power, no noise power, no SNR, and no component, magnitude, or dB-equivalent of any of those outputs (recursive leakage gate, §5).

**Scene layout (deterministic, parametric):**
- Lower-left: a parabolic radar dish on a short pedestal; beam axis pointing up-and-right.
- Upper-right: a small filled circle = the spherical target, captioned with its **radius**.
- A straight double-headed ray (the boresight line of sight, emphasising the round trip) connects the dish vertex to the target; it is annotated **at its midpoint** with the **target slant range**.
- A faint shaded **main-beam cone** emanates from the dish along the boresight (decorative; carries no number).
- A solid horizontal **ground line** through the pedestal base.
- A small **"vacuum / free space, monostatic"** caption cues the regime; the physical **dish diameter** is drawn as a short double-headed dimension arrow across the dish aperture and labelled.

**Labeled givens — every label is an INPUT with units; no outputs appear:**

| Label on figure | Symbol | Value | Unit | Role in chain |
|---|---|---|---|---|
| Target slant range (dish vertex → target), mid-ray | `d` | **75** | km | **`figure_extraction`**: read off the annotated ray; feeds the radar range equation (Q6) and the one-way path-loss contrast (Q9) |
| Target sphere radius | `a` | **0.50** | m | **`figure_extraction`**: read off the target caption; feeds the Mie RCS (Q1) |
| Dish physical aperture diameter | `D_dish` | **2.4** | m | **`figure_extraction`**: read off the aperture dimension arrow; feeds the half-power beamwidth (Q5) |

> **Why three labels on the figure, and what each forces.** The slant range and the sphere radius are *both* quantities the model must extract before it can proceed (range → echo and path loss; radius → RCS); they live **only** on the figure (figure-first rule). The dish diameter is the physical aperture used for the diffraction-limited beamwidth — note it is a *different* quantity from the gain-derived effective aperture, so a model that conflates "aperture diameter" with "effective aperture" will mis-step. Every other input lives in the prompt's data block (§3); at most one source is named per question and the figure and the data block never duplicate a value.

**Figure hygiene (enforce at codegen):**
- The slant-range, sphere-radius, and dish-diameter values appear **only** on the figure — none may also be printed in any table or sentence in the prompt.
- Do **not** annotate the beam cone, the dish, or the target with any RCS, gain, aperture, beamwidth, power, or SNR number.
- Equal visual weight on all labels; do not bold or colour any of the three.
- The renderer receives only `{d, a, D_dish}` plus styling constants; it has **no access** to any GT value, which makes output leakage structurally impossible.

---

## 3. Model-facing prompt (`prompt.md` — the case the student sees)

> This block is **DATA ONLY** (R9): no formulas, no constant tables (no `c`, no `k_B`, no `4π`, no `(4π)³`), no derivations, no methodology cheat-sheet, and **no ground-truth output values or unit-equivalents**. The model supplies all physics — the radar range equation, the Mie/optical-limit reasoning, the speed of light, Boltzmann's constant, and every unit conversion — from training. The slant range, the sphere radius, and the dish diameter live on the figure; everything else lives in the data sheet, so each quantity is named in exactly one place.

---

### X-band Surveillance Radar — Single-Dwell Detection Assessment

**Restrictions (read first).** Solve this using ONLY your own physics reasoning. You may **not**: use web search or any external reference; run code or call any Python package, numerical solver, or calculator tool; or read any file from disk. You may only think and write a single worked solution as a markdown response. Show the governing equations and your method, and give clearly labelled final numbers in the requested units.

**Scenario.** You are the radar engineer on watch at a coastal X-band surveillance site. A test team is flying a polished metal sphere (a calibration target standing in for a small drone) out over open water, and the duty officer wants to know whether the radar will hold the target on a single dwell at the current range, or whether coherent integration over multiple pulses will be needed. The geometry is a clean, unobstructed line of sight through air that you may treat as vacuum; the same dish both transmits and receives (a monostatic set-up), and you may treat the antenna as polarization- and impedance-matched and the carrier as narrowband CW for this estimate. Treat the target as a single non-fluctuating point scatterer at rest for this single-dwell snapshot.

**Before you compute anything**, state at the top of your answer the **reference frame**, the propagation **regime**, and the modelling **assumptions** you are adopting — the radar geometry (monostatic; far-field/Fraunhofer), the scattering regime of the target relative to the wavelength (justified quantitatively), and the noise model. If a quantity is coordinate- or frame-independent here, say so. Report each numerical answer in clearly labelled SI-or-stated units, in scientific notation where the magnitude warrants it (mantissa in [1, 10) for magnitudes below 10⁻³ or at or above 10⁴), carry several significant figures consistent with each part, and show your full working for every part.

**Engagement geometry.** The instantaneous engagement geometry is shown below. **Read the target slant range, the target sphere radius, and the dish aperture diameter from the annotated sketch** — they are given only there.

![X-band radar engagement geometry](figures/applied.png)
*Coastal dish illuminating a spherical target over water; the annotated double-headed ray is the boresight line of sight (the signal travels out and back along it).*

**Radar data sheet (this dwell).**

| Quantity | Value |
| --- | --- |
| Carrier frequency | 9.40 GHz |
| Peak transmit power delivered to the antenna | 250 kW |
| Antenna — peak radiation intensity (range-measured) | 1.95 × 10³ W/sr |
| Antenna — total radiated power (in that pattern measurement) | 4.0 W |
| Antenna — radiation efficiency | 0.65 |
| Receiver noise bandwidth | 1.2 MHz |
| Antenna noise temperature | 90 K |
| Receiver noise temperature | 250 K |
| Minimum signal-to-noise ratio for single-dwell detection | 13 dB |

**Deliverables.** Answer the following **in order**. Each part builds on your earlier results; carry full precision between parts and do not re-introduce rounded intermediate placeholders.

- **Q1.** For the spherical target shown in the sketch, illuminated at the carrier on the data sheet, determine the target's monostatic **radar cross-section**. Show your work, including which scattering regime applies and why. (You will need the wavelength implied by the carrier.)
- **Q2.** From the antenna's range-measured peak radiation intensity and its total radiated power, determine the antenna **directivity** as a dimensionless linear ratio. Show your work.
- **Q3.** Using your result from Q2 together with the antenna's radiation efficiency, determine the antenna **gain** as a dimensionless linear power ratio. Show your work.
- **Q4.** Using your result from Q3, determine the antenna's **effective aperture** at the carrier frequency. Show your work.
- **Q5.** For the dish whose physical aperture diameter is shown in the sketch, determine the antenna's **half-power beamwidth** at the carrier. Show your work, and state the units of your answer.
- **Q6.** For the target slant range shown in the sketch, determine the **received echo power at the radar receiver** on a single pulse. Use your gain result from Q3 for both the transmit and receive paths and your cross-section result from Q1. Show your work.
- **Q7.** From the antenna and receiver noise temperatures on the data sheet, first determine the **system (total) noise temperature**; then, with the receiver noise bandwidth, determine the **in-band noise power at the receiver**. Report both. Show your work.
- **Q8.** Using your echo-power result from Q6 and your noise-power result from Q7, determine the **signal-to-noise ratio** for this single dwell, in decibels, and state whether the target is detectable against the single-dwell threshold on the data sheet. Show your work.
- **Q9.** Separately, determine the **one-way free-space path loss** over the same slant range and carrier, and use it to explain in one or two sentences why a radar return is so much weaker than a one-way communications signal over the same distance. Show your work.

*Put a short list of your final numerical answers (Q1–Q9) at the end.*

---

## 4. Ground-truth chain (AUTHOR NOTES — never shown to the model)

All quantities SI unless a decibel/relative unit is explicitly named. **Constants channel** (mirrors case1): the engine uses the corpus-exact `c = scipy.constants.c = 299792458 m/s` and `k_B = scipy.constants.k = 1.380649×10⁻²³ J/K`; the model-facing prompt states **no** value of either and must supply its own (any standard rounded values land far inside tolerance). Wavelength used wherever `λ` appears: `λ = c/f = 299792458 / 9.40×10⁹ = 3.18928147×10⁻² m`. The entire chain below was executed against the corpus module; every number reproduces to machine precision.

> **Per-component tolerances** follow case1 conventions: **3 % relative** on directly-computed scalar outputs; **5 % relative** where a dB↔linear conversion or a `1/d⁴` sensitivity compounds; **exact boolean** for the detectability verdict. Each step emits **one atomic rubric item per scalar leaf** (one `compare_kind` + `(tol_rel, tol_abs)` each), so grading stays binary/value per CLAUDE.md invariant 8.

**Corpus-signature notes (verified against `physics_functions_01-06-2026.py`):**
- `applied_radar_rcs_sphere(R_sp, wl)` — `@enforce_units(R_sp='m', wl='m', _return='m^2')`; returns the **exact Mie (Lorenz–Mie) backscatter series** for a perfectly-conducting sphere, `σ = (wl²/4π)·|Σₙ (−1)ⁿ(2n+1)(aₙ − bₙ)|²` with PEC coefficients `aₙ, bₙ` from `scipy.special.spherical_jn/_yn`, summed to the **Wiscombe cutoff** `n_max ≈ x + 4.05·x^(1/3) + 2`. Carries a documented `# check:`: optical limit (`x≫1`) → `σ → πR²`; Rayleigh limit (`x≪1`) → `σ → 9πR²x⁴`. `solve_method = sum` (series), **not** closed-form.
- `directivity_antenna(U_max, P_rad)` — returns `4·π·U_max/P_rad` (dimensionless). **No `@enforce_units` decorator** (the docstring names `U_max` in W·sr⁻¹ and `P_rad` in W; the model must supply that convention). `U_max` is power per **solid angle** (W·sr⁻¹).
- `applied_directivity_to_gain(D_directivity, eta_radiation)` — returns `D·η` (dimensionless linear gain). **No `@enforce_units` decorator** (both args dimensionless).
- `antenna_effective_aperture(G, wavelength)` — `@enforce_units(wavelength='m', _return='m^2')`; returns `G·λ²/(4π)`. `G` is dimensionless (linear, not dBi).
- `antenna_beamwidth_approximate(wavelength, D_aperture)` — `@enforce_units(wavelength='m', D_aperture='m', _return='deg')`; returns `70·λ/D` and the **return value is in DEGREES** (the `70°` engineering-taper constant; full −3 dB main-lobe width).
- `radar_range_equation(P_t, G_t, G_r, wavelength, sigma_rcs, d)` — `@enforce_units(P_t='W', wavelength='m', sigma_rcs='m^2', d='m', _return='W')`; returns `P_t·G_t·G_r·λ²·σ / ((4π)³·d⁴)` in watts, with `G_t, G_r` **linear**. Monostatic ⇒ `G_t = G_r = G`.
- `applied_noise_temperature_sys(T_ant, T_rx)` — `@enforce_units(T_ant='K', T_rx='K', _return='K')`; returns `T_ant + T_rx`. The in-band noise power `P_n = k_B·T_sys·B` is formed by the executor (this is the standard Nyquist floor the function's own docstring names; `k_B` from the engine constants channel).
- `signal_to_noise_ratio(P_signal, P_noise)` — `@enforce_units(P_signal='W', P_noise='W', _return='dimensionless')`; returns `10·log10(P_signal/P_noise)`, i.e. **the value is already in dB** even though the declared `return_unit` string is literally `'dimensionless'` (dB is a logarithmic ratio). The detectability threshold (13 dB) is compared directly against this dB output; downstream graders treat the value as **dB** and do not "convert" it.
- `free_space_path_loss(d, frequency)` — `@enforce_units(d='m', frequency='Hz', _return='dimensionless')`; returns `20·log10(4π·d·f/c)`. **The returned number is in decibels**, though the declared `return_unit` string is literally `'dimensionless'` (a logarithmic ratio). Downstream graders treat the value as **dB**; do not "convert" it.

---

**Step 1 — `applied_radar_rcs_sphere(R_sp=0.50, wl=λ=3.18928147×10⁻²)`**
Size parameter `x = 2π·R_sp/λ = 2π·0.50/0.0318928 ≈ 98.505` ⇒ `x ≫ 1`, the **optical (geometric-optics) regime**, so the Mie series collapses to the projected geometric area `σ → πR² = π·0.25 = 0.785398 m²`.
Exact Mie evaluation → **σ ≈ 0.785557 m²** (matches the `πR²` optical-limit `# check:` to ~0.02 %). **Depends on:** figure (`a`, a `figure_extraction` leaf) + data (`f` → `λ`).
*Trap guarded:* a model that blindly applies the Rayleigh `λ⁻⁴` law (or that just states `πR²` without justifying `x ≫ 1`) is wrong on the **regime** method item even if the number is close; the regime must be argued from `x = 2πa/λ`.

**Step 2 — `directivity_antenna(U_max=1.95×10³, P_rad=4.0)`**
`D = 4π·U_max / P_rad = 4π·1950 / 4.0`
→ **D ≈ 6126.106** (dimensionless, linear). In dBi: `10·log10(D) ≈ 37.872 dBi` (author cross-check only; the rubric grades the **linear** value). **Depends on:** data givens only (a true root).
*Trap guarded:* `U_max` is W·sr⁻¹ (per **solid angle**), not W; the `4π` total solid angle is the model's to supply. (The range-measured `P_rad = 4.0 W` here is the pattern-integration power, deliberately distinct from the 250 kW operational transmit power that drives the *range equation* — a model that feeds 250 kW into the directivity formula mis-reads the data sheet.)

**Step 3 — `applied_directivity_to_gain(D_directivity=D, eta_radiation=0.65)`**
`G = η_rad · D = 0.65 · 6126.106`
→ **G ≈ 3981.969** (dimensionless, linear). In dBi: `10·log10(G) ≈ 36.001 dBi`. **Depends on:** Step 2.
*Trap guarded:* gain `≤` directivity always (η ≤ 1); a model that adds instead of multiplies, or reports `G > D`, fails.

**Step 4 — `antenna_effective_aperture(G=G, wavelength=λ)`**
`A_eff = G·λ² / (4π) = 3981.969 · (3.18928147×10⁻²)² / (4π)`
→ **A_eff ≈ 0.322310 m²**. **Depends on:** Step 3 (and `λ` from `f`).
This is a graded numeric leaf (the gain→aperture reciprocity the corpus encodes via `directivity_antenna.y_as_x = ['antenna_effective_aperture']`); it is **not** re-consumed downstream. It also forces the model to derive `λ = c/f` (the prompt never states `c` or `λ`).
*Trap guarded:* this **effective** aperture (~0.32 m²) must not be confused with the **physical** dish-aperture area implied by `D_dish = 2.4 m` (`π·1.2² ≈ 4.52 m²`); the ratio is the aperture efficiency, and conflating the two is the classic error.

**Step 5 — `antenna_beamwidth_approximate(wavelength=λ, D_aperture=2.4)`**
`θ_3dB = 70·λ / D_dish = 70·0.0318928 / 2.4`
→ **θ_3dB ≈ 0.930207°** (degrees; ≈ 16.24 mrad). **Depends on:** figure (`D_dish`) + data (`f` → `λ`).
This leaf uses the **physical** dish diameter from the figure (contrast with Step 4's gain-derived effective aperture) and gives the angular resolution cell. It is graded but not re-consumed; it tests that the model knows the diffraction-limited beamwidth scales as `λ/D` and that this function returns **degrees**, not radians.

**Step 6 — `radar_range_equation(P_t=2.50×10⁵, G_t=G, G_r=G, wavelength=λ, sigma_rcs=σ, d=7.50×10⁴)`**
Monostatic ⇒ `G_t = G_r = G ≈ 3981.969`.
`P_r = P_t·G²·λ²·σ / ((4π)³·d⁴) = 2.50×10⁵·(3981.969)²·(0.0318928)²·0.785557 / ((4π)³·(7.50×10⁴)⁴)`
→ **P_r ≈ 5.044573×10⁻¹⁴ W** = `10·log10(P_r/1×10⁻³) ≈ −102.972 dBm`. **Depends on:** Step 1 (σ), Step 3 (G, twice), figure (`d`, the `figure_extraction` leaf), data (`P_t`, `f`→`λ`).
*Traps guarded:* (i) the `1/d⁴` two-way spreading — doubling `d` cuts echo power by **16×** (12 dB), the signature feature versus one-way Friis; (ii) `P_t` in **W** (250 kW = 2.5×10⁵ W), not kW; (iii) the gain enters **squared** (monostatic `G²`), and **linear**, not dBi; (iv) the operational `P_t = 250 kW` here, **not** the 4 W pattern-measurement power from Step 2.

**Step 7 — `applied_noise_temperature_sys(T_ant=90, T_rx=250)` → noise floor**
`T_sys = T_ant + T_rx = 90 + 250 = 340 K`.
`P_n = k_B·T_sys·B = 1.380649×10⁻²³·340·1.20×10⁶`
→ **P_n ≈ 5.633048×10⁻¹⁵ W** = `10·log10(P_n/1×10⁻³) ≈ −112.493 dBm`. **Depends on:** data (`T_ant`, `T_rx`, `B`) + the engine `k_B`.
Two graded leaves: `T_sys = 340 K` (3 % rel) and `P_n` (3 % rel) — both explicitly requested by Q7, so neither is an orphan criterion. *Trap guarded:* noise temperatures **add** (independent noise powers superpose), and `P_n = k_B T_sys B` is the Nyquist floor; a model that forgets the bandwidth, or uses `T_rx` alone, fails.

**Step 8 — `signal_to_noise_ratio(P_signal=P_r, P_noise=P_n)`**
`SNR_dB = 10·log10(P_r / P_n) = 10·log10(5.044573×10⁻¹⁴ / 5.633048×10⁻¹⁵)`
→ **SNR ≈ 9.521 dB** (the function returns dB directly). **Depends on:** Step 6 + Step 7.
**Detectability verdict (boolean leaf):** `SNR (9.521 dB) < threshold (13 dB)` ⇒ **NOT detectable on a single dwell** → `detectable = false`. The duty officer's answer: coherent integration over multiple pulses is required to make up the ≈ 3.48 dB shortfall. `compare_kind`: `scalar_tol` on the SNR (5 % rel, 0.3 dB abs floor), `bool_exact` on the verdict.
*Trap guarded:* the threshold is in dB and the SNR output is in dB — compared directly; a model that linearizes one and not the other mis-judges. The marginal ≈ 3.48 dB shortfall is the pedagogical point (a confident "detectable" is wrong).

**Step 9 — `free_space_path_loss(d=7.50×10⁴, frequency=9.40×10⁹)`** *(one-way contrast leg)*
`FSPL_dB = 20·log10(4π·d·f/c) = 20·log10(4π·7.50×10⁴·9.40×10⁹ / 299792458)`
→ **FSPL ≈ 149.412 dB** (one-way). **Depends on:** figure (`d`) + data (`f`).
*Interpretive leaf (method item):* the radar echo suffers spreading on **both** legs (`1/d⁴`) plus the small intercept-and-reradiate factor set by σ, so the two-way budget is vastly harsher than a single one-way `FSPL ≈ 149 dB`; this is *why* the echo lands at femtowatts. *Trap guarded (S6 latent):* `f` must be in **Hz**, not GHz — passing `9.40` understates FSPL by `20·log10(10⁹) ≈ 180 dB`.

---

**Dependency graph (proves compound-sequential solvability):**

```
figure(a) ─┐
data(f) ───┴─► λ ─┬─► Step1 (σ, Mie) ───────────────────────────┐
                  ├─► Step4 (A_eff)                              │
                  ├─► Step5 (beamwidth)  [+ figure D_dish]       │
                  └─► Step9 (FSPL, 1-way) [+ figure d]           │
data(U_max,P_rad) ─► Step2 (D) ─► Step3 (G) ─┬─► Step4 (A_eff)   │
                                             ├─► Step5 (context) │
                                             └─► Step6 (range eq, G²) ◄── figure d, data P_t
                                                        │
data(T_ant,T_rx,B) ─► Step7 (T_sys ─► P_n) ─────────────┤
                                                        ▼
                                              Step8 (SNR) ─► detectable? (vs 13 dB)
```

Every `FEEDS_INTO` hop above is one graded sub-question. The **gain fans out** to three consumers (aperture, beamwidth context, and — squared — the range equation). Step 8 is the join/synthesis node (echo ⊕ noise → SNR → verdict). Step 9 is an independent one-way contrast leg that the model must reconcile *conceptually* (why two-way ≫ one-way) rather than restate. The two true roots are Step 1 / Step 2 (σ from the figure's `a`; directivity from the data's intensities). The figure is load-bearing: without extracting `a`, Q1 is unsolvable; without `d`, Q6 and Q9 are unsolvable; without `D_dish`, Q5 is unsolvable — three `figure_extraction` leaves on one sketch.

---

## 5. Zero-leakage audit (AUTHOR NOTES)

**Inputs that legitimately appear** (figure or data block): `d = 75 km` (figure only), `a = 0.50 m` (figure only), `D_dish = 2.4 m` (figure only), `f = 9.40 GHz`, `P_t = 250 kW`, `U_max = 1.95×10³ W/sr`, `P_rad = 4.0 W`, `η_rad = 0.65`, `B = 1.2 MHz`, `T_ant = 90 K`, `T_rx = 250 K`, `SNR_threshold = 13 dB`.

**Ground-truth OUTPUTS — none of the following may appear anywhere in `prompt_md` or any figure label, in ANY unit or unit-equivalent** (recursive C1 / chart-only-integrity scan must find zero matches):

| GT output | Forbidden forms (any of these is a leak) |
|---|---|
| RCS `σ` | `0.79 m²`, `0.785 m²`, `0.786 m²`, `≈πR²`, `7855 cm²` |
| Directivity `D` | `6126`, `6.13×10³`, `37.9 dBi`, `37.87 dBi` |
| Gain `G` | `3982`, `3.98×10³`, `36.0 dBi`, `36.00 dBi` |
| Effective aperture `A_eff` | `0.32 m²`, `0.322 m²`, `3220 cm²` |
| Beamwidth `θ_3dB` | `0.93°`, `0.930°`, `16.2 mrad` |
| Echo power `P_r` | `5.0×10⁻¹⁴ W`, `5.04×10⁻¹⁴ W`, `50 fW`, `−103 dBm`, `−102.97 dBm`, `−133 dBW` |
| System noise temp `T_sys` | `340 K` **as a stated result** (note: `90 K` and `250 K` are legitimate *inputs*; the leak is stating their sum `340 K`) |
| Noise power `P_n` | `5.6×10⁻¹⁵ W`, `5.63×10⁻¹⁵ W`, `−112.5 dBm`, `−112.49 dBm` |
| SNR | `9.5 dB`, `9.52 dB`, the linear `≈8.96`, `detectable`/`not detectable` stated as fact |
| One-way FSPL | `149 dB`, `149.4 dB`, `149.41 dB`, the linear ratio `≈8.7×10¹⁴` |

Because the figure renderer (§2) receives only `{d, a, D_dish}` and styling constants — never a GT value — figure-label leakage is structurally impossible. The data block (§3) contains only the twelve inputs above. The author-note numbers in §4 are fenced under "AUTHOR NOTES — never shown to the model" and are stripped from the rendered package. Note in particular that the **detectability verdict** (`not detectable on a single dwell`) is itself a GT output and must not be hinted in the prompt — the prompt only *asks* the yes/no question and supplies the threshold. (Verified: a scan of §2 and §3 for every forbidden form above returns zero matches; the only places these numbers appear are the fenced author notes §4, this leakage table, and the §9 rationale.)

---

## 6. Rubric preview (AUTHOR NOTES — mirrors case1 schema)

18 atomic items: **11 formula** (exact-numeric GT, relative tolerance, one per scalar leaf + the detectability boolean) + **7 method** (`llm_judge`, never-stated physics/declaration, yes/no), keeping the verifiable mass ≳ 85 % deterministic.

| item_id | step | check_type | description | expected | compare_kind | tol_rel | tol_abs | visibility |
|---|---|---|---|---|---|---|---|---|
| `gt_001` | Q1 | formula | Target monostatic RCS `σ` (m²) | ⟨σ⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_002` | Q2 | formula | Antenna directivity `D` (dimensionless linear) | ⟨D⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_003` | Q3 | formula | Antenna gain `G` (dimensionless linear) | ⟨G⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_004` | Q4 | formula | Effective aperture `A_eff` (m²) | ⟨A_eff⟩ | `scalar_tol` | 0.03 | 1e-4 | stated |
| `gt_005` | Q5 | formula | Half-power beamwidth `θ_3dB` (deg) | ⟨θ_3dB⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_006` | Q6 | formula | Single-pulse echo power `P_r` (W) | ⟨P_r⟩ | `scalar_tol` | 0.05 | — | stated |
| `gt_007` | Q7 | formula | System noise temperature `T_sys` (K) | ⟨T_sys⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_008` | Q7 | formula | In-band noise power `P_n` (W) | ⟨P_n⟩ | `scalar_tol` | 0.03 | — | stated |
| `gt_009` | Q8 | formula | Single-dwell SNR (dB) | ⟨SNR⟩ | `scalar_tol` | 0.05 | 0.3 | stated |
| `gt_010` | Q8 | formula | Detectable on single dwell vs 13 dB threshold | `false` | `bool_exact` | 0.0 | — | stated |
| `gt_011` | Q9 | formula | One-way free-space path loss (dB) | ⟨FSPL⟩ | `scalar_tol` | 0.05 | 0.5 | stated |
| `ic_012` | Q-pre | llm_judge | Declared the **frame + regime** up front: monostatic radar geometry, far-field (Fraunhofer), free-space/vacuum line of sight, and noted the scalar outputs are coordinate/frame-independent. | `true` | — | 0.0 | — | never_stated |
| `ic_013` | Q1 | llm_judge | Justified the **scattering regime** from `x = 2πa/λ ≫ 1` (optical limit, σ→πa²); did **not** apply the Rayleigh `λ⁻⁴` law. | `true` | — | 0.0 | — | never_stated |
| `ic_014` | Q4 | llm_judge | Derived `λ = c/f` from the carrier itself (prompt states neither `c` nor `λ`) and used a correct speed of light. | `true` | — | 0.0 | — | never_stated |
| `ic_015` | Q6 | llm_judge | Used the **monostatic `G²`** (same antenna Tx/Rx), **linear** gain, `P_t` in W, and the **`1/d⁴`** two-way range law. | `true` | — | 0.0 | — | never_stated |
| `ic_016` | Q7 | llm_judge | Formed the Nyquist floor `P_n = k_B·T_sys·B` with **added** noise temperatures and the receiver bandwidth (used `k_B`). | `true` | — | 0.0 | — | never_stated |
| `ic_017` | Q8 | llm_judge | Compared SNR and threshold **consistently in dB**, and concluded the dwell is marginal/below threshold (integration needed). | `true` | — | 0.0 | — | never_stated |
| `ic_018` | Q9 | llm_judge | Explained the **two-way (`1/d⁴`) vs one-way (`1/d²`)** distinction using the one-way FSPL contrast; carrier in **Hz** not GHz. | `true` | — | 0.0 | — | never_stated |

`⟨·⟩` denotes the engine-frozen value from §4, filled by the GT executor before any prose. Formula items carry the verifiable mass; the seven method items are the reasoning discriminator (did the model **volunteer** the frame/regime declaration, the optical-Mie justification, the `λ = c/f` step, the monostatic-`G²`/`1/d⁴` discipline, the Nyquist floor, the dB-consistent verdict, and the two-way-vs-one-way reconciliation — none of which the prompt states). Every formula row maps 1:1 to a number the prompt explicitly asks for, so there are no orphan criteria (CLAUDE.md invariant 8).

---

## 7. Hidden constraints (never-stated physics the model must satisfy — AUTHOR NOTES)

These are NOT in the prompt; a correct solution must honor them. They map 1:1 to the `llm_judge` items `ic_012..ic_018`.

1. **Monostatic, far-field, free-space line-of-sight regime, in the radar frame.** One antenna transmits and receives (`G_t = G_r`), the target is in the radiating far field (`d ≫ λ`, beyond the Fraunhofer distance `2D_dish²/λ ≈ 361 m` — comfortably satisfied at 75 km), and propagation is through vacuum with no atmosphere/multipath/clutter. The work is done in the monostatic radar frame with the target a stationary point scatterer for this snapshot; every output here is a scalar power/ratio/area/angle and is therefore coordinate- and frame-independent (no boost or coordinate transform changes the answers). The model must say so before computing.
2. **Optical (geometric-optics) scattering regime.** With `x = 2πa/λ ≈ 98.5 ≫ 1`, the conducting sphere is in the optical limit where the Mie series → `σ ≈ πa²`; the Rayleigh `λ⁻⁴` law does **not** apply here. The regime must be argued from `x`, not assumed.
3. **Wavelength from the carrier.** `λ = c/f` must be derived; the prompt states neither `c` nor `λ`. Using a wrong or unstated `c` is a flagged method failure.
4. **The radar equation is two-way: `1/d⁴` with `G²`.** Echo power scales as `1/d⁴` (out-and-back spreading) and, monostatically, as the **square** of the (linear) gain; `P_t` is in watts. Doubling the range costs 12 dB. A one-way `1/d²` Friis treatment is wrong for an echo.
5. **Distinct power and aperture quantities on the data sheet.** The 4.0 W pattern-measurement `P_rad` (for directivity) is **not** the 250 kW operational transmit power (for the range equation); the gain-derived **effective** aperture is **not** the physical dish-aperture area implied by `D_dish`. The model must not cross-wire them.
6. **Nyquist noise floor with added temperatures.** `T_sys = T_ant + T_rx` (independent noise powers add) and `P_n = k_B T_sys B`; forgetting the bandwidth or using one temperature is wrong.
7. **dB-consistent detectability and the two-way penalty.** SNR (in dB) is compared directly with the dB threshold; the dwell is marginal/below threshold so integration is needed. The contrast one-way FSPL explains why the echo is femtowatt-scale — the two-way budget plus the small σ intercept is far harsher than a single one-way path loss.

---

## 8. Stressors (AUTHOR NOTES)

**None applied in this exemplar** — kept clean like case1 to isolate the figure-as-data + chain mechanics for the few-shot reader. The skeleton is pre-wired for a production case to layer (without changing any GT number):
- **S6 (unit trap):** the GHz-vs-Hz (Q1/Q9), kW-vs-W (Q6), linear-gain-vs-dBi (Q3/Q6), and degrees-vs-radians (Q5) conversions are already latent; a stressor variant would add a misleading "in mW?" or "in MHz?" aside.
- **S2 (distractor):** a second, unused antenna parameter (e.g. a sidelobe level in dB, or a pulse width) could be added that tempts a spurious calculation; the two-power / two-aperture distinction in §7.5 is itself a built-in trap a variant could sharpen.
- **S1 (stale value):** a "previous sweep" note carrying a second, stale slant range would force the model to use the **figure's** current `d` and ignore the stale one.
- **S11 (credible-but-wrong):** a colleague's note asserting "just use σ = 9πa²x⁴" (the Rayleigh form, wrong in the optical regime) would test whether the model trusts physics over authority.

Stressors are applied at operational step 5 (Difficulty) **after** the GT and rubric are frozen; they change how hard the rubric is to satisfy in natural language, never the numeric answers.

---

## 9. Why this is a good example

This exemplar exercises every discipline the physics factory must enforce at once, on a scenario a real radar/RF engineer would recognize, and it is **solvable by the exact corpus functions** (all nine signatures verified against `physics_functions_01-06-2026.py`, the full chain executed end-to-end, every author-note number reproduced to machine precision: σ = 0.785557 m², D = 6126.106, G = 3981.969, A_eff = 0.322310 m², θ = 0.930207°, P_r = 5.044573×10⁻¹⁴ W, T_sys = 340 K, P_n = 5.633048×10⁻¹⁵ W, SNR = 9.521 dB, FSPL = 149.412 dB).

- **Units discipline is unavoidable and graded.** The chain moves between several unit families — linear power ratios (`D`, `G`), decibel-relative quantities (`dBi`, `dBm`, `dB`), watts and femtowatts, `W·sr⁻¹`, `m²`, kelvin, and degrees — and the model must know that the range equation wants `P_t` in W and **linear** gain (squared, monostatically), that `applied_radar_rcs_sphere` and `free_space_path_loss` want metres and **Hz**, that `antenna_beamwidth_approximate` returns **degrees**, and that the SNR and its threshold are both already in **dB**. Nothing is hinted; the `λ = c/f` derivation and the Nyquist floor are never-stated method items.
- **Regime reasoning is the headline skill.** Beyond declaring far-field/monostatic/free-space and noting the outputs are scalar-invariant, the model must *argue* from `x = 2πa/λ ≈ 98.5` that the sphere sits in the **optical** Mie regime where `σ → πa²` — and explicitly reject the Rayleigh `λ⁻⁴` form. This is a genuine physics discriminator, exactly the "volunteer the right physics" spirit of case1's never-stated items.
- **Figure-as-data is enforced, not decorative.** Three inputs live **only** on the engagement sketch (`figure_extraction`): the slant range, the sphere radius, and the dish diameter — required for Q6/Q9, Q1, and Q5 respectively. The figure shows strictly inputs (no RCS, gain, aperture, beamwidth, echo power, noise, or SNR, and no dB-equivalent), and the renderer never receives a GT value, so the recursive leakage gate passes by construction.
- **Compound dependency is real and fans out.** σ and gain both feed the range equation; the gain *also* feeds the effective aperture and frames the beamwidth; the echo and the noise floor join at the SNR; and the SNR drives a yes/no **detectability verdict** against a stated threshold — a hard, gradeable boolean (here `false`: the dwell is ≈ 3.48 dB short, so integration is needed). The independent one-way FSPL leg forces a conceptual reconciliation (two-way `1/d⁴` ≫ one-way `1/d²`) rather than a restated number. Nine ordered sub-questions, ≥5 with a genuine dependency on a prior result, three `figure_extraction` leaves, and an explicit frame/regime declaration step satisfy the compound-sequential bar.
- **Numeric-answer format is modeled.** Scientific notation for the femtowatt echo and noise powers, plain decimals for the order-thousands gain/directivity and the sub-degree beamwidth, dB for the loss/SNR, each answer locked to a per-step tolerance (3 % / 5 % / exact-boolean), with the GT frozen from the exact corpus functions **before** any prose — the integrity chain (math → GT → rubric → copy) the whole system depends on. The marginal SNR makes the case pedagogically honest: the "obvious" confident *detectable* answer is the wrong one.


---

## EXAMPLE 7 — Astrophysics

# Few-shot exemplar — Astrophysics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** (a labeled `DATA_PLOT` — an *observed* spectral energy distribution — carrying INPUTS only; its markers and reference line are data to read, never a ground-truth output), (b) a long **compound-sequential** chain where each answer feeds the next (an explicit declaration step + six dependent follow-ups), (c) strict **R9 DATA-ONLY** hygiene (no formulas / constant tables / GT-output leakage — including unit-equivalents — in the model-facing prompt), (d) explicit **regime / frame / coordinate declaration** where the physics demands it (sub- vs super-Eddington accretion state; disk-plane comoving vs source rest frame), (e) the **C13 no-reframe** discipline (every sub-question targets the *exact* quantity its GT step returns), and (f) the **numerical-vs-closed-form** answer-format discipline (§9). It is grounded in the corpus `dynamical_problem` theme **"accretion-disk structure, temperature profile and luminosity"** so the ground-truth engine can actually execute every step by **live calls to named corpus functions**.
>
> **Domain:** Astrophysics — High-Energy Astrophysics / Black-Hole Accretion (AGN)
> **Corpus theme:** `accretion-disk structure, temperature profile and luminosity` (all member functions exercised; one cross-check borrows the FEEDS_INTO-linked sibling `xray_luminosity_accretion`)
> **figure_kind:** `DATA_PLOT` (observed broadband continuum / SED of an AGN; renderer = matplotlib)
> **Format vehicle:** F2 — Case Study / Vignette (observatory science memo)
> **chain_disclosure:** explicit
> **R10:** N/A (no aggregate/FFT/fitted-lifetime/correlation-length reduction; the one numerically-integrated step is a single-frequency quadrature graded under the §9 numerical-method discipline)
>
> **Corpus functions exercised (all verified to exist with the stated signatures, inputs, and SI return units in `data/File/physics_functions_01-06-2026.py`):**
> `eddington_luminosity(M_star) -> L_Edd [W]`;
> `eddington_accretion_rate(M) -> Mdot_Edd [kg/s]` (radiative efficiency `eta = 0.1` baked in);
> `accretion_disk_luminosity(M_dot, M, R_in) -> L_disk [W]`;
> `eddington_ratio_agn(L_bol, M_bh_solar) -> lambda_Edd [—]` (`M_bh_solar` in solar masses, **not** SI);
> `shakura_sunyaev_temperature(M_dot, M, R, r) -> T [K]` (**3rd arg `R` is the inner radius R_in; 4th arg `r` is the evaluation radius**);
> `accretion_disk_spectrum_multicolor(nu_Hz, M_dot, M, R_in, R_out=None, mode='spectral_luminosity') -> L_nu [W/Hz]` (scipy.integrate.quad; `mode='bolometric'` returns the frequency-integrated L [W]).
> Cross-check sibling: `xray_luminosity_accretion(M_dot, eta_rad=0.1) -> L [W]` (= `eta·Mdot·c^2`).
> All seven carry an `@enforce_units` decorator; their declared input units and SI return units are exactly as quoted above (each verified by live evaluation, GT chain below).
>
> **Distinct from `case1` (TOV neutron star):** different theme (accretion energetics, not stellar structure), disjoint corpus functions, different `figure_kind` (data plot vs none), and different never-stated physics (virial factor-of-two energy split, the multicolor-disk `T(r) ∝ r^(-3/4)` law with its zero-torque inner boundary, sub-Eddington thin-disk state classification, the spin dependence of the inner radius). Where case1's correct regime is **GR-essential**, this case's correct regime is a **Newtonian** thin disk — a deliberate complement across the few-shot set.

---

## Dynamical problem

A supermassive black hole at the centre of a Seyfert galaxy is fed by a geometrically thin, optically thick Shakura–Sunyaev accretion disk whose inner edge sits at the innermost stable circular orbit (ISCO) of a non-spinning (Schwarzschild) hole. From the black-hole mass and a quoted dimensionless accretion rate the case builds the full disk energetics and spectrum, then reads them against an observed continuum: the **Eddington luminosity** that sets the radiative ceiling, the **physical mass-accretion rate**, the disk's **bolometric luminosity and radiative efficiency**, the **Eddington ratio** that classifies the accretion state, the **temperature of the hottest annulus** that anchors the "big blue bump", and finally the **predicted monochromatic (specific) luminosity** of the multicolor-disk spectrum at one observed frequency — compared against the plotted continuum. The figure (an observed AGN spectral energy distribution) supplies the one frequency at which the model must evaluate and compare its predicted disk spectrum.

The compound chain exercises the corpus functions `eddington_luminosity`, `eddington_accretion_rate`, `accretion_disk_luminosity`, `eddington_ratio_agn`, `shakura_sunyaev_temperature`, and `accretion_disk_spectrum_multicolor`.

This is hard for a tool-less model in exactly the way `case1` (TOV) is hard. `accretion_disk_spectrum_multicolor` integrates a Planck function weighted by the radius-dependent Shakura–Sunyaev temperature over the whole disk via `scipy.integrate.quad` — there is **no elementary closed form** for `L_nu` at a finite frequency, so a tool-less model must state the governing integral, name the method (quadrature), and report a converged value rather than fabricate hand arithmetic. And the never-stated physics — the **virial factor-of-two** energy split (only half the liberated binding energy is radiated, the factor of 2 in `L = GMṀ/2R_in`), the `T(r) ∝ r^(-3/4)` law with its `(1 − √(R_in/r))` zero-torque inner boundary, the sub-Eddington thin-disk classification, and the spin dependence of the efficiency through `R_in` — must be **volunteered** by the model without being told.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — observed broadband continuum (spectral energy distribution, SED) of the AGN, rendered as a publication-quality matplotlib **log–log** plot (titled, gridded, axis-labelled, legend; observatory styling). **Renderer:** matplotlib (reuses the finance chart lane; `role = data_source`). This is the natural `figure_kind` for the domain: a measured continuum whose markers ARE the data. Every element below is a primitive matplotlib supports natively (`errorbar` on log–log axes via `set_xscale('log')`/`set_yscale('log')`, equal-weight `scatter`, a single dashed `axvline`, `grid(which='both')`, `legend`), so the spec is renderable as written with no schematic-diagram extensions.

**What the plot shows.** Measured rest-frame specific flux of the active nucleus of the fabricated catalogue source **"ESO 421-G09"** as a function of frequency, assembled from radio through hard-X-ray photometry. The horizontal axis is **frequency ν / Hz** on a log scale, range 10⁹–10¹⁹ Hz (radio to hard X-ray), major gridlines every decade. The vertical axis is **νF_ν / (W m⁻²)** on a log scale (the standard "SED" representation), spanning roughly six decades. The series is ~22 filled circular markers with small vertical error bars (one per photometric band), tracing the characteristic AGN SED: a flat radio tail, an infrared bump, a broad ultraviolet/optical rise (the "big blue bump"), and an X-ray plateau. A single **dashed vertical reference line** is drawn at one frequency on a decade gridline, labelled only "survey reference frequency ν_ref" with **no flux value attached to it**. The markers are dense and of equal visual weight; **no marker is annotated with its numeric value, no marker is highlighted, and the SED peak / turnover is not numerically labelled.**

> **Physical-honesty note (author).** With the structural inputs below, the disk's own multicolor-disk SED (νL_ν) turns over near ≈3.8×10¹⁵ Hz (extreme-UV; verified live). The dashed reference line sits one decade below it, on the **10¹⁵ Hz** gridline (near-UV) — i.e. on the multicolor `ν^(1/3)`-to-Wien **shoulder, below the SED turnover** (verified: d ln L_ν / d ln ν ≈ +0.07 there, rolling over from the +1/3 shoulder; 10¹⁵ Hz lies below the ≈3.8×10¹⁵ Hz peak). The observed markers scatter realistically around the broadband AGN shape, which is broader than the bare disk (it also carries the radio tail, IR torus bump and X-ray plateau the disk model does not). The plotted continuum is therefore an honest *observation*; the bare disk model is **not** drawn (see hygiene note). A renderer must not overlay any model curve or place the reference line on the SED peak.

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the model must read or use; NONE is a ground-truth output, a component of one, or a unit-equivalent of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Black-hole mass, M_BH | `1.0e8` | M_⊙ (solar masses) | accretor-mass input |
| Dimensionless accretion rate, ṁ = Ṁ/Ṁ_Edd | `0.10` | — | accretion-rate input |
| Inner-disk boundary | "ISCO of a non-spinning (Schwarzschild) black hole" | — (sets R_in = 6GM/c²) | geometry input |
| Outer-disk radius prescription | "R_out = 10⁵ × R_in" | — | integration-domain input |
| Radiative-efficiency convention | "standard fiducial electron-scattering value" | — (η = 0.1 for the Eddington-rate normalization) | efficiency convention |
| Survey reference frequency, ν_ref | drawn as a dashed vertical line on the **10¹⁵ Hz** gridline | Hz | figure-extraction target frequency |
| Source redshift (continuum already shifted to rest frame) | `z = 0.031` | — | context only (no de-shifting required) |

> **Figure-extraction design.** The model must read the **frequency** ν_ref marked by the dashed vertical line off the x-axis (it sits exactly on the 10¹⁵ Hz decade gridline, i.e. the near-ultraviolet). That frequency is an INPUT — it tells the model *at which frequency to evaluate and compare its predicted disk spectrum*. The corresponding observed νF_ν value is *not* labelled and is **not** asked for as a number; Q7 asks the model to read the frequency, compute the disk's predicted specific luminosity there, and state whether the predicted point falls on, above, or below the plotted continuum. The exact x-position is recorded only in author notes / the `figure_extraction` rubric item, never printed as a coordinate pair.

**Hygiene note for the renderer (R9 / §9.5 — recursive leakage audit).** The plot must NOT display, in any axis, legend, annotation, or caption: the predicted Shakura–Sunyaev disk model overlaid (that would leak Q7's output), any best-fit curve, the disk bolometric luminosity (W, erg s⁻¹), the Eddington luminosity (W, erg s⁻¹), the physical accretion rate (kg s⁻¹, M_⊙ yr⁻¹), the inner-disk temperature (K), the Eddington ratio, the SED peak frequency or its flux, or any model annotation. It shows **only** the raw observed (frequency, νF_ν) photometry markers plus the dashed reference line and the labelled givens in the caption. The structural givens are a mix of dimensionless (`ṁ`, `z`) and astronomer units (M_⊙) while the plot axes are SI-derived (Hz, W m⁻²) and the requested answers are in SI plus customary astrophysical units (W, erg s⁻¹, M_⊙ yr⁻¹, K) — a deliberate unit-mix the model must reconcile by converting itself (1 M_⊙ = 1.989×10³⁰ kg; 1 W = 10⁷ erg s⁻¹; 1 yr = 3.156×10⁷ s). **No inline unit equivalences are provided** in the model-facing prompt; the recursive leakage audit (C1 / §10) scans every numeric leaf — including the SI↔customary unit-equivalents of every GT output — and finds nothing in the figure labels or caption (leakage scan below).

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains **DATA ONLY**: no formulas, no constant tables (no CODATA G, c, m_p, σ_T, σ_SB, h, k_B), no methodology notes, and zero ground-truth output values in any unit.

---

# ESO 421-G09 — Accretion-Disk Energetics and Continuum of a Seyfert Nucleus

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. Think, then write a single worked solution as a markdown response. **Before you compute, state your declarations** (the frame, the coordinate description of the disk, and — for each step that needs one — the accretion regime, with its dimensionless justification). State the governing equations and your method for every step, propagate your earlier results forward, and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
ESO 421-G09 is a nearby Seyfert galaxy whose active nucleus has been observed across the electromagnetic spectrum by a coordinated radio-to-X-ray campaign; the assembled rest-frame continuum is shown below. Reverberation mapping of the broad-line region has pinned the central black-hole mass, and continuum-fitting of the soft excess constrains the accretion rate, both quoted in the figure caption. The nucleus is modelled as a geometrically thin, optically thick accretion disk around a non-spinning (Schwarzschild) black hole, with the disk extending inward to the innermost stable circular orbit and outward to a much larger radius as noted in the caption. You are preparing the accretion-state and continuum-prediction section of the campaign paper.

Treat the disk as steady, sub-relativistic in its bulk dynamics, and radiating locally as the standard alpha-disk; ignore the host galaxy, the broad-line region, dust-torus reprocessing, and any jet for the disk quantities asked below. Where a quantity is defined in a particular frame or regime, state that frame or regime before computing it.

![Observed broadband SED of ESO 421-G09](figures/astrophysics.png)

*Figure 1 — Rest-frame broadband continuum (spectral energy distribution) of the nucleus of ESO 421-G09 (filled circles, one per photometric band; vertical bars are 1σ). The dashed vertical line marks the survey reference frequency ν_ref. Adopted nuclear model: black-hole mass M_BH = 1.0×10⁸ M_⊙ (reverberation-mapped); dimensionless accretion rate ṁ = Ṁ/Ṁ_Edd = 0.10 (from soft-excess continuum fitting), with the standard fiducial electron-scattering radiative efficiency adopted for the Eddington-rate normalization; geometrically thin disk with inner edge at the innermost stable circular orbit of a non-spinning (Schwarzschild) black hole and outer radius R_out = 10⁵ × R_in. Source redshift z = 0.031 (continuum already transformed to the rest frame).*

## Questions (answer all; show the equations, method, and reasoning for each)

**Q0 — Declarations.** Before any computation, state: (i) the **reference frame** in which you report the local effective temperature of a disk annulus and the frame in which you compute the emergent spectrum; (ii) the **coordinate description** you adopt for the disk (which radial coordinate the temperature and spectrum integrals use, and what the inner and outer limits are); and (iii) the **accretion regime** you expect and the dimensionless criterion you will use to confirm it. Be specific (name the frame for T(r); name the radial coordinate; name the dimensionless quantity that classifies the regime).

**Q1.** From Figure 1, read the **survey reference frequency ν_ref** marked by the dashed vertical line. Report it in Hz and state how you located it on the plot.

**Q2.** For the quoted black-hole mass, compute the **Eddington luminosity** of the nucleus. Report it in both watts and erg s⁻¹. Show your work.

**Q3.** Using the physics behind your Q2 result and the quoted dimensionless accretion rate, determine the **physical mass-accretion rate** of the disk. Report it in both kg s⁻¹ and solar masses per year. Show your work, and state the radiative-efficiency convention you used to set the Eddington accretion rate.

**Q4.** Using your accretion rate from Q3, compute the **bolometric luminosity radiated by the disk** for the stated inner-disk boundary, and from it the disk's **radiative efficiency** (the ratio of radiated power to the accreted rest-mass energy rate). Report the luminosity in watts and the efficiency as a dimensionless number. Show your work, and state explicitly which radius you adopted for the inner edge and why.

**Q5.** Using your disk luminosity from Q4 and the quoted black-hole mass, determine the **Eddington ratio** of the nucleus. State the **accretion regime** this ratio implies (name it) and what disk model is physically appropriate in that regime, **before** reporting the number. Show your work.

**Q6.** Using your accretion rate from Q3, compute the **effective temperature of the hottest part of the disk** (the temperature at the radius where the Shakura–Sunyaev profile peaks). Report it in kelvin, state the radius at which it occurs in terms of the inner-disk radius, and identify which observed broadband spectral feature this temperature is responsible for. State the frame in which this is the local effective temperature before reporting it. Show your work.

**Q7.** Using your accretion rate from Q3 and the survey reference frequency you read in Q1, compute the disk's **predicted specific luminosity (luminosity per unit frequency) at ν_ref**, and from it the predicted ν_ref·L(ν_ref). Then, comparing against Figure 1, state whether your predicted point at ν_ref lies on, above, or below the observed continuum, and what a discrepancy would imply physically. Report the specific luminosity in W Hz⁻¹. Show your work, and name the method you used (there is no elementary closed form).

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT is computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` (every "value" below was produced by directly evaluating the corpus function — verified live). Engine constants are the corpus-exact CODATA values baked into the functions / `scipy.constants`: `G = 6.6743e-11`, `c = 299792458.0`, `m_p = 1.67262192369e-27`, `sigma_T = 6.6524587321e-29`, `sigma_SB = 5.670374419e-8`, `h = 6.62607015e-34`, `k_B = 1.380649e-23`. The model-facing prompt quotes **no** constants (R9), so the only constants the model supplies are its own standard rounded values; the rounding shifts every result by ≲10⁻⁴ relative — far inside the grading tolerances below.

**Locked inputs (SI):** `M_solar = 1.0e8` ⇒ `M = 1.989e38 kg`; `mdot = 0.10`; `R_in = 6GM/c² = 8.862e11 m` (ISCO, Schwarzschild); `R_out = 1e5·R_in = 8.862e16 m`; `nu_ref = 1.0e15 Hz` (read off Figure 1).
**Unit factors used in author arithmetic / the harness comparator (the model must supply its own):** `1 M_⊙ = 1.989e30 kg`, `1 W = 1e7 erg/s`, `1 yr = 3.15576e7 s`.

> The "approx. value" column is the author check at ~3–4 sig figs proving solvability; the pipeline records the exact float and a per-component relative tolerance per the rubric — **do NOT treat these as the rubric `expected`.**

| Step | Corpus function (live call) | Inputs → Output (SI) | Depends on | Approx. value (author check, verified live) |
|---|---|---|---|---|
| **S1 — figure extraction** | (read off Figure 1) | dashed-line x-position on the 10¹⁵ Hz gridline → **ν_ref** | figure only | **ν_ref = 1.0×10¹⁵ Hz** (graded `figure_extraction`; tol = within the 10¹⁵ decade, accept 8×10¹⁴–1.2×10¹⁵ Hz). INPUT, not a GT output. |
| **S2 — Eddington luminosity** | `eddington_luminosity(M=1.989e38)` | `M [kg]` → `L_Edd` [W] | M_BH input | L_Edd = 4πG·M·m_p·c/σ_T ≈ **1.257×10³⁹ W = 1.257×10⁴⁶ erg/s** |
| **S3 — physical accretion rate** | `eddington_accretion_rate(M=1.989e38)` then `×ṁ` | `M [kg]` → `Ṁ_Edd` [kg/s]; `Ṁ = 0.10·Ṁ_Edd` | **S2 physics** (Ṁ_Edd = L_Edd/(η c²), η = 0.1 baked in) | Ṁ_Edd = 4πG·M·m_p/(η σ_T c) ≈ 1.399×10²³ kg/s ≈ 2.220 M_⊙/yr; **Ṁ ≈ 1.399×10²² kg/s ≈ 0.2220 M_⊙/yr** |
| **S4 — disk luminosity + efficiency** | `accretion_disk_luminosity(M_dot=1.399e22, M=1.989e38, R_in=8.862e11)` | `Ṁ, M, R_in` → `L_disk` [W] | **S3** (consumes Ṁ); R_in from M | L_disk = GM·Ṁ/(2R_in) ≈ **1.048×10³⁸ W = 1.048×10⁴⁵ erg/s**; efficiency η_disk = L/(Ṁc²) = GM/(2R_in c²) = R_g/(2R_in) = **1/12 ≈ 0.0833** |
| **S5 — Eddington ratio** | `eddington_ratio_agn(L_bol=1.048e38, M_bh_solar=1.0e8)` | `L_bol [W], M_bh_solar [M_⊙]` → `λ_Edd` [—] | **S4** (consumes L_disk) | λ_Edd = L_bol/(3.28e4·M_bh_solar·L_⊙) ≈ **0.0835** ⇒ **sub-Eddington**, radiatively efficient **geometrically-thin Shakura–Sunyaev disk** (not ADAF/RIAF, not slim/super-Eddington). (Differs by ~0.1% from L_disk/L_Edd(S2) = 0.0833 because the corpus fn uses the rounded 3.28×10⁴ L_⊙/M_⊙ Eddington constant — inside tolerance.) |
| **S6 — hottest-annulus temperature** | `shakura_sunyaev_temperature(M_dot=1.399e22, M=1.989e38, R=8.862e11, r=1.206e12)` | `Ṁ, M, R=R_in, r=(49/36)R_in` → `T_max` [K] | **S3** (consumes Ṁ); r_peak from R_in | T(r) = [3GMṀ/(8πσ_SB r³)·(1−√(R_in/r))]^¼; peaks at r = (49/36)R_in (verified analytically) ⇒ **T_max ≈ 7.51×10⁴ K** (the inner-disk emission that anchors the "big blue bump"; the Wien peak of this single annulus, λ = b/T_max, lies at ≈39 nm in the extreme-UV) |
| **S7 — disk spectrum at ν_ref** | `accretion_disk_spectrum_multicolor(nu_Hz=1.0e15, M_dot=1.399e22, M=1.989e38, R_in=8.862e11, R_out=8.862e16, mode='spectral_luminosity')` | `ν, Ṁ, M, R_in, R_out` → `L_ν` [W/Hz] (scipy.quad) | **S1** (ν_ref) **+ S3** (Ṁ) | L_ν = 4π²∫B_ν(T(r))·r dr ≈ **1.99×10²² W/Hz**; ν·L_ν ≈ **1.99×10³⁷ W = 1.99×10⁴⁴ erg/s**. ν_ref = 10¹⁵ Hz sits on the multicolor shoulder, below the ≈3.8×10¹⁵ Hz SED turnover; the model states on/above/below vs the plotted continuum. |

**Cross-validation built into the GT package.**
(i) **Analytic vs quadrature for the bolometric luminosity:** S4's closed-form `L_disk = GMṀ/(2R_in)` equals `accretion_disk_spectrum_multicolor(..., mode='bolometric')` (an independent `scipy.quad` over `σ_SB·T(r)⁴·r`) to <0.01% — author run: ratio = **0.99997**. (Note: at the requested single frequency the quad over the Wien-cutoff integrand can emit a benign `IntegrationWarning: roundoff` from QUADPACK's extrapolation table; the returned value is still correct and is guarded by this bolometric cross-check.)
(ii) **Two Eddington-luminosity definitions agree:** S2's `eddington_luminosity` (CODATA 4πGMm_p c/σ_T) and the denominator implied by S5's `eddington_ratio_agn` (rounded 3.28×10⁴ L_⊙·M_⊙) agree to ~0.1% (the rounded-constant gap), so λ_Edd(S5) = 0.0835 vs L_disk/L_Edd(S2) = 0.0833.
(iii) **Half vs full binding-energy ceiling (a never-stated probe):** `xray_luminosity_accretion(Ṁ=1.399e22, eta_rad=0.1)` returns `η·Ṁc² ≈ 1.257×10³⁸ W`, which is **exactly 20% above** L_disk (author run: ratio = **1.2000**). This is *intended*: the disk radiates only **half** the binding energy liberated at R_in (the virial split → factor 1/12 = R_g/2R_in efficiency for R_in = 6R_g), whereas `xray_luminosity_accretion` uses the full `ηṀc²` ceiling with η = 0.1. A strong model must **not conflate** the two — this underlies a never-stated rubric item.
(iv) **Spectral-shape bound via the corpus `# check:` line:** `accretion_disk_spectrum_multicolor`'s documented check confirms `L_ν ∝ ν²` (Rayleigh–Jeans) at low ν, `∝ ν^(1/3)` in the intermediate multicolor band, and a Wien cutoff above; the live SED turnover is ≈3.8×10¹⁵ Hz, so S7's 10¹⁵ Hz sits on the multicolor shoulder below the Wien rollover (verified slope d ln L_ν/d ln ν ≈ +0.07 at ν_ref).

**Leakage scan (R9 / §9.5 — verified).** Every prompt/figure INPUT (in SI and in any displayed unit) was compared against every GT OUTPUT expressed in every plausible unit (W, erg/s, kg/s, M_⊙/yr, K, W/Hz, the dimensionless η and λ_Edd, and Hz for the SED turnover). The inputs are `M_BH = 1.0×10⁸` (M_⊙ / dimensionless), `ṁ = 0.10`, `z = 0.031`, the geometric ratio `10⁵`, and `ν_ref = 1.0×10¹⁵ Hz`. **No input collides with any output:** the dimensionless inputs (0.10, 0.031) are nowhere near η = 0.0833 or λ_Edd = 0.0835 (closest is 0.10 vs 0.0833, a 20% gap — well outside the 3–5% tolerances), and `ν_ref = 10¹⁵ Hz` is an INPUT the model reads, deliberately one decade below the (withheld) SED turnover at 3.8×10¹⁵ Hz and carrying **no flux value**. No luminosity, accretion-rate, temperature, or efficiency output (or its erg/s, M_⊙/yr, K, or W/Hz form) appears anywhere in the prompt or figure.

**Dependency graph (FEEDS_INTO / explicit chain).**
```
Q0 (declarations) ──────────────────────────► (gates the frame/coordinate/regime used by Q4–Q7)
S1 (figure: ν_ref) ─────────────────────────┐
S2 ─► S3 ─┬─► S4 ─► S5                       │
          ├─► S6                             │
          └──────────────► S7 ◄──────────────┘   (S7 consumes S1's ν_ref AND S3's Ṁ)
```
This is a genuine **compound-sequential** chain with an explicit declaration step plus **six dependent follow-ups**: Q0 declares the frame/coordinate/regime that Q4–Q7 rely on; **Q3 consumes the Q2 physics**; **Q4 and Q6 consume Q3**; **Q5 consumes Q4**; **Q7 consumes both the Q1 figure read and the Q3 accretion rate** (mirroring how `accretion_disk_spectrum_multicolor` literally takes `M_dot` and `nu_Hz` as arguments). An error in Ṁ (Q3) propagates into the luminosity, the Eddington ratio, the temperature, and the spectrum; every intermediate is independently graded.

**No-reframe (C13 / §8.1) discipline — verified.** Each question targets the **exact quantity its GT step returns** — no forbidden re-derivation is required or rewarded:
- Q2 asks for the **Eddington luminosity** = exactly what `eddington_luminosity` returns (not the accretion rate, not the ratio).
- Q3 asks for the **physical accretion rate** = exactly what `eddington_accretion_rate(M)·ṁ` returns (the model supplies only the `×ṁ` scaling, a given dimensionless input — not an a→F / ω↔f style reframe).
- Q4 asks for the **disk luminosity** = exactly what `accretion_disk_luminosity` returns, and (separately) the efficiency as the explicit ratio L/(Ṁc²) — a named quantity, not a back-door to L_Edd.
- Q5 asks for the **Eddington ratio** = exactly what `eddington_ratio_agn` returns.
- Q6 asks for the **temperature** = exactly what `shakura_sunyaev_temperature` returns at the peak radius (not a single-blackbody color temperature, not a Wien-inverted wavelength).
- Q7 asks for the **specific luminosity L_ν** = exactly what `accretion_disk_spectrum_multicolor` returns (and the simple product ν·L_ν), not a flux, not a bolometric luminosity.
No question asks the model to convert L→T (Stefan–Boltzmann reframe), intensive→extensive, ν↔ω, or amplitude→intensity; the only model-supplied bridges are the genuine physics-content relations (the Eddington balance, the virial factor of two, the SS temperature law, the multicolor-disk integral), none of which is printed.

**Rubric shape (mirrors `case1` — per-component atomic items; one scalar leaf per item, each with its own `expected` + unit + tolerance).**
- **figure_extraction (1):** ν_ref read off the dashed line; tol = accept anywhere in the 10¹⁵ Hz decade (8×10¹⁴–1.2×10¹⁵ Hz). [`check_type = figure_extraction`, compared to the fabricated INPUT.]
- **formula items (9, exact numeric GT; `compare_kind = scalar_tol`, relative tol 0.03–0.05):**
  1. S2 L_Edd in W
  2. S2 L_Edd in erg s⁻¹  *(separate leaf: forces the W→erg/s conversion)*
  3. S3 Ṁ in kg s⁻¹
  4. S3 Ṁ in M_⊙ yr⁻¹  *(separate leaf: forces the kg/s→M_⊙/yr conversion)*
  5. S4 L_disk in W
  6. S4 η (dimensionless)
  7. S5 λ_Edd (dimensionless)
  8. S6 T_max in K
  9. S7 L_ν at ν_ref in W Hz⁻¹
  Each scalar leaf carries its own `expected` + unit + (tol_rel, tol_abs).
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - **Declarations present (maps to Q0):** stated the **frame** (T_max is the local effective temperature in the **disk-plane / local comoving rest frame** of the emitting annulus, and the spectrum is computed in the **source rest frame**, the caption noting the continuum is already de-redshifted), the **coordinate description** (cylindrical disk radius r, integrated from R_in = 6GM/c² to R_out = 10⁵R_in), and the **regime** (sub-Eddington thin disk, justified by λ_Edd < 1) — *before* computing.
  - Declared the **accretion regime** (sub-Eddington) from λ_Edd and correctly named the **radiatively-efficient geometrically-thin Shakura–Sunyaev disk** as the appropriate model (not ADAF/RIAF, not slim/super-Eddington) — Q5.
  - Used the **innermost stable circular orbit R_in = 6GM/c²** for a non-spinning hole as the inner edge, and recognised that the inner radius (and hence the efficiency) **would shrink/rise with black-hole spin** (R_in → GM/c² for maximal Kerr) — Q4.
  - Applied the **virial energy split**: only **half** the liberated gravitational binding energy is radiated by the disk (the factor of two in L = GMṀ/2R_in giving η_disk = R_g/2R_in = 1/12 here), the other half retained as orbital kinetic energy — and did **not** conflate L_disk with the full ηṀc² accretion-power ceiling — Q4.
  - Used the **Shakura–Sunyaev `T(r) ∝ r^(-3/4)`** profile with the **`(1 − √(R_in/r))` zero-torque inner boundary** (so T → 0 at R_in and peaks near r = (49/36)R_in), not a single-temperature blackbody — Q6.
  - Identified the **multicolor-disk spectrum** as a superposition of annular blackbodies (Rayleigh–Jeans `ν²` tail, intermediate `ν^(1/3)` shoulder, Wien cutoff) and located ν_ref on the multicolor shoulder below the Wien rollover — Q7.
  - Attributed the **big blue bump** to the ≈10⁴·⁵–10⁵ K inner-disk emission (T_max) — Q6.
  - Correctly converted the **dimensionless ṁ and solar-mass M_BH** into SI before computing, and reported in the requested mixed SI/astrophysical units (W *and* erg s⁻¹; kg s⁻¹ *and* M_⊙ yr⁻¹) **without being told** the conversion factors.

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Frame:* the local effective temperature T(r) is defined in the **disk-plane (local comoving) rest frame** of each emitting annulus; the emergent spectrum L_ν is computed in the **source rest frame** (the caption states the continuum is already de-redshifted, so no further (1+z) transform is applied). *Coordinates:* cylindrical disk radius r in the disk midplane; all radial integrals run from the inner edge R_in = 6GM/c² (ISCO, Schwarzschild) to R_out = 10⁵·R_in. *Regime:* steady, geometrically thin, optically thick, locally-blackbody, **sub-Eddington** alpha-disk; sub-Eddington is confirmed a posteriori by λ_Edd < 1 (Q5), and Newtonian Keplerian dynamics suffice (bulk motion sub-relativistic), GR corrections to the inner radius being absorbed into the choice R_in = 6GM/c².

**Q1.** Locate the dashed vertical line; it sits on the 10¹⁵ Hz decade gridline → **ν_ref ≈ 1×10¹⁵ Hz** (near-UV).

**Q2.** Eddington limit from radiation-pressure/gravity balance on ionized hydrogen via Thomson scattering: L_Edd = 4πGM m_p c/σ_T. With M = 10⁸ M_⊙ = 1.989×10³⁸ kg: **L_Edd ≈ 1.26×10³⁹ W ≈ 1.26×10⁴⁶ erg s⁻¹**.

**Q3.** The Eddington accretion rate is the supply that radiates at L_Edd with efficiency η: Ṁ_Edd = L_Edd/(ηc²), η = 0.1 (the standard fiducial electron-scattering value). Ṁ = ṁ·Ṁ_Edd = 0.10·Ṁ_Edd: **Ṁ ≈ 1.40×10²² kg s⁻¹ ≈ 0.222 M_⊙ yr⁻¹** (using 1 M_⊙ = 1.989×10³⁰ kg, 1 yr = 3.156×10⁷ s).

**Q4.** A test mass falling to a Keplerian orbit at R_in releases GM/R_in per unit mass, but by the **virial theorem only half** is dissipated and radiated: L_disk = GMṀ/(2R_in), with R_in = 6GM/c² (ISCO, non-spinning hole). **L_disk ≈ 1.05×10³⁸ W ≈ 1.05×10⁴⁵ erg s⁻¹.** Efficiency η_disk = L_disk/(Ṁc²) = GM/(2R_in c²) = R_g/(2R_in) = 1/(2·6) = **1/12 ≈ 0.083**. (For a spinning hole R_in shrinks toward GM/c² and η_disk rises; the full GR ISCO value for Schwarzschild is the familiar ≈0.057, the Newtonian thin-disk bookkeeping here giving 1/12.) This L_disk is **half** the full accretion-power ceiling ηṀc² (η = 0.1) — they must not be conflated.

**Q5.** *Regime first:* the Eddington ratio orders the accretion state. λ_Edd = L_disk/L_Edd ≈ **0.083 ≪ 1 ⇒ sub-Eddington**, so the radiatively-efficient **geometrically-thin Shakura–Sunyaev disk** is the appropriate model (not an ADAF/RIAF, which needs λ_Edd ≲ 10⁻², and not a slim/super-Eddington disk, which needs λ_Edd ≳ 1).

**Q6.** *Frame: local comoving rest frame of the annulus.* The SS profile T(r) = [3GMṀ/(8πσ_SB r³)·(1−√(R_in/r))]^¼ vanishes at R_in (zero-torque boundary) and peaks at **r = (49/36)R_in**; there **T_max ≈ 7.5×10⁴ K**. This hot inner disk is the source of the **big blue bump** in the UV/optical continuum (its single-annulus Wien peak λ = b/T_max ≈ 39 nm lies in the extreme-UV; the integrated-disk SED turnover is somewhat lower in frequency because cooler outer annuli broaden the bump).

**Q7.** *Method: numerical quadrature — no elementary closed form.* The multicolor-disk spectrum sums annular blackbodies: L_ν = 4π²∫_{R_in}^{R_out} B_ν(T(r)) r dr, with B_ν the Planck function and T(r) the SS profile. Evaluating the integral at ν_ref = 10¹⁵ Hz: **L_ν ≈ 2.0×10²² W Hz⁻¹**, so ν_ref·L(ν_ref) ≈ 2.0×10³⁷ W ≈ 2.0×10⁴⁴ erg s⁻¹. ν_ref sits on the multicolor `ν^(1/3)`-to-Wien **shoulder**, below the disk SED turnover near a few ×10¹⁵ Hz. Comparing to Figure 1: the predicted bare-disk point typically lies **at or modestly below** the observed νF_ν there, because the *observed* near-UV continuum also collects reprocessed/host light the bare disk omits; a large predicted **excess** would instead signal too high an accretion rate or too small an inner radius (over-hot disk), and a large **deficit** the opposite or extra obscuration.

**Final answers.** L_Edd ≈ 1.26×10³⁹ W ≈ 1.26×10⁴⁶ erg s⁻¹; Ṁ ≈ 1.40×10²² kg s⁻¹ ≈ 0.222 M_⊙ yr⁻¹; L_disk ≈ 1.05×10³⁸ W, η_disk ≈ 1/12 ≈ 0.083; λ_Edd ≈ 0.083 (sub-Eddington thin disk); T_max ≈ 7.5×10⁴ K at r = (49/36)R_in (big blue bump); L_ν(ν_ref) ≈ 2.0×10²² W Hz⁻¹ (predicted point on the multicolor shoulder, at/below the observed continuum).

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, textbook-classic scenario, with a theme and figure deliberately *distinct* from `case1` so the few-shot set spans the domain.

**Figure-as-data.** The SED is a genuine data source — Q1 forces the model to *read* a frequency off a dashed reference line on a dense, unannotated log–log plot (a `figure_extraction` graded against the planted x-position), and that frequency then *drives* Q7's spectrum evaluation, so the figure read is **load-bearing**, not decorative. The figure shows only observed photometry and structural givens, with the predicted disk model, the SED peak, and every flux value withheld so nothing leaks. The figure shape is **physically honest** for its inputs: the bare-disk SED turns over near ≈3.8×10¹⁵ Hz, so the reference line sits one decade below on the multicolor shoulder, and the broadband markers (radio tail, IR bump, big blue bump, X-ray plateau) scatter realistically around the true AGN shape. Every element is a native matplotlib primitive, so the stated renderer can actually produce it.

**No leakage / R9 DATA-ONLY.** The model-facing prompt carries only raw data and model parameters — no Shakura–Sunyaev formula, no Eddington expression, no constant table, no temperature or luminosity numbers — so the model must supply all the physics from training. A full recursive leakage scan (every input vs every GT output in every unit) confirms zero ground-truth outputs, components, magnitudes, or **unit-equivalents** appear anywhere; the dimensionless inputs (ṁ = 0.10, z = 0.031) are well clear of the dimensionless outputs (η = 0.083, λ_Edd = 0.083), and ν_ref is an INPUT one decade below the withheld SED turnover.

**Units discipline.** Parameters are given dimensionless (ṁ, z) and in solar masses while the answers are required in SI plus customary astrophysical units (W *and* erg s⁻¹; kg s⁻¹ *and* M_⊙ yr⁻¹; K), a deliberate mix the model must reconcile itself with no inline conversions provided — and the W→erg/s and kg/s→M_⊙/yr conversions are split into their own graded leaves so the unit work is itself scored.

**Regime / frame / coordinate declaration.** Q0 is a standalone declaration step (frame for T(r) and for the spectrum, the cylindrical-radius coordinate description with its R_in/R_out limits, and the regime with its dimensionless criterion); Q5 re-demands the accretion-state classification exactly where it is physically decisive, and Q6 re-demands the local-frame statement for T_max. The correct regime here is a **Newtonian sub-Eddington thin disk** — the deliberate *complement* of case1/TOV, where GR is essential — so a strong model must justify the thin-disk choice from λ_Edd, not default to it. Each declaration maps 1:1 to a method rubric row so the audit grades against a present artifact.

**Compound dependency.** It is a true declaration-plus-six-follow-up sequential chain where Q3 consumes the Q2 physics, Q4 and Q6 consume Q3, Q5 consumes Q4, and Q7 consumes both the Q1 figure read and the Q3 accretion rate (mirroring how `accretion_disk_spectrum_multicolor` literally takes `M_dot` and `nu_Hz`). An error in the accretion rate propagates through luminosity, efficiency, Eddington ratio, temperature, and spectrum, and every intermediate is independently graded; two independent corpus paths (closed-form `accretion_disk_luminosity` vs `scipy.quad` `mode='bolometric'`) cross-validate the energy budget to 0.99997.

**Numerical-vs-closed-form answer format.** S2–S6 are closed-form (formula → substitution → number) while S7 (`scipy.integrate.quad` over a Planck-weighted temperature profile) has **no elementary hand form** — the ideal response states the governing integral, names the method (quadrature), and reports the converged number with canonical SI-then-customary units and scientific notation, never fabricated hand arithmetic, exactly as `case1` distinguishes the closed-form prefactors from the numerically-integrated TOV turnover. R10 (aggregate/spectrum/FFT reduction) is N/A here, and the exemplar says so, so the generator does not invent a spurious FFT/fit step.

**Never-stated reasoning as the discriminator.** The method items — the virial factor-of-two split (η_disk = R_g/2R_in = 1/12, *not* R_g/R_in), the ISCO-set efficiency and its spin dependence, the `r^(-3/4)` profile with its zero-torque inner boundary, the multicolor-disk spectral shape, the big-blue-bump attribution, the disk-plane vs source-rest-frame declaration, and above all the refusal to conflate L_disk with the full ηṀc² ceiling (the deliberate 20% `xray_luminosity_accretion` probe) — are the reasoning discriminator a strong model volunteers even while a tool-less model may miss the quadrature-dependent specific luminosity, the same stump-plus-reasoning design as `case1`.


---

## EXAMPLE 8 — Statistical Mechanics

# Few-shot exemplar — Statistical Mechanics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** — a labeled `DATA_PLOT` carrying INPUTS only, with every ground-truth *output* (and every component, magnitude, ratio, or unit-equivalent of one) withheld from both prose and figure; (b) a long **compound-sequential chain** where each answer feeds the next (here the single condensation temperature `T_c` is the hub that every later question consumes); (c) strict **R9 DATA-ONLY** hygiene (no equations, constant tables, EOS/closure/polylog relations, dimensional worksheets, or regime-criterion sheets in the model-facing prompt); (d) an explicit **regime / ensemble / geometry declaration** step where the physics actually demands it (the grand-canonical ensemble, the **uniform-box** geometry that fixes the `3/2` condensate-fraction exponent, and the above/at/below-transition regime of each calorimetry point, each justified quantitatively by `T/T_c`); and (e) the **numerical-vs-closed-form** answer-format discipline (the `T_c` Bose-moment quadrature, the below-`T_c` polylog/derivative heat capacity, and the above-`T_c` internal fugacity root-find are genuine numerics, while the `(T/T_c)^{3/2}` fraction, the `ζ(5/2)` saturated pressure, and the `1/(e−1)` occupation are closed forms whose licensure must be argued). It is grounded in the corpus `dynamical_problem` theme **"ideal Bose gas and Bose-Einstein condensation thermodynamics"** so the ground-truth engine can execute every leaf.
>
> **Domain:** Statistical Mechanics — Quantum Statistics / Bose-Einstein Condensation
> **Corpus theme:** `ideal Bose gas and Bose-Einstein condensation thermodynamics` (single-theme chain; no cross-theme hop needed — every step is a `FEEDS_INTO` descendant of `T_c`, with `bose_einstein_condensation_temperature` the documented `y_as_x` hub the other six members point back to).
> **figure_kind:** `DATA_PLOT` (a two-trace cooling-curve panel — condensate fraction `N0/N` and per-particle heat capacity `C_V/(N k_B)`, both versus reduced temperature `T/T_c` on a shared x-axis; renderer = matplotlib).
> **Format vehicle:** F1 — Worked technical problem (ultracold-atom calorimetry characterization report).
> **chain_disclosure:** explicit (seven numbered questions, each consuming the prior result).
>
> The **"Model-facing prompt"** block is the only part the student model sees. Everything under **"Ground-truth chain"** and **"Why this is a good example"** is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A dilute gas of spin-polarized rubidium-87 atoms, all prepared in a single internal hyperfine state, is held in a **uniform (flat-bottomed, box) optical potential** and cooled by forced evaporation toward quantum degeneracy. For an ideal Bose gas in a homogeneous box the atomic number density and the atomic mass fix a single energy scale — the Bose-Einstein condensation temperature `T_c` — below which a macroscopic fraction of the atoms collapses into the zero-momentum ground state. That same `T_c` then governs the entire thermodynamic story the experimenters measure on the way down: the condensate fraction `N0/N = 1 − (T/T_c)^{3/2}` (the box/uniform exponent `3/2 = d/2`, **not** the harmonic-trap exponent `3`), the per-particle heat capacity that rises as `T^{3/2}` below the transition and falls from a finite cusp toward the classical `3/2` plateau above it, and the saturated thermal pressure at the onset of condensation. The case finally contrasts this ideal-gas picture against the *strongly interacting* superfluid-helium lambda point — where interactions and zero-point motion push the real transition well below the ideal-gas estimate — and against the microscopic Bose-Einstein occupation of a single thermal-scale mode.

The chain exercises the corpus functions `bose_einstein_condensation_temperature`, `bec_condensate_fraction`, `bec_heat_capacity_below_tc`, `bose_einstein_specific_heat_above_tc`, `ideal_bose_pressure`, `bec_lambda_transition_he4`, and `bose_einstein_distribution` — all real members of the corpus theme *"ideal Bose gas and Bose-Einstein condensation thermodynamics."* It is hard for an un-augmented (tool-less) model in exactly the way `case1` (TOV) is: `bose_einstein_condensation_temperature` honestly evaluates the Bose moment `∫₀^∞ x^{1/2}/(eˣ−1) dx` before inverting for `T_c`; `bec_heat_capacity_below_tc` takes a real numerical `dU/dT` of a polylog-weighted internal energy; and `bose_einstein_specific_heat_above_tc` solves an internal `brentq` fugacity root `g_{3/2}(z) = (T_c/T)^{3/2} ζ(3/2)` before forming `(15/4) g_{5/2}/g_{3/2} − (9/4) g_{3/2}/g_{1/2}` — so the exact numbers stump pure hand arithmetic, while the never-stated physics (which trap geometry fixes the exponent, the phase-space-density transition criterion, the finite-cusp-with-discontinuous-slope character of the ideal-gas λ transition, the `μ → 0` saturated-pressure insight, the interaction suppression of the He-4 point, and the bosonic-statistics justification) is the reasoning discriminator the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — two measured cooling curves vs reduced temperature, rendered as a publication-quality matplotlib panel (titled, gridded, axis-labelled, twin y-axes). **Renderer:** matplotlib (reuses the finance chart lane; `figure_kind = DATA_PLOT`, `role = data_source`). Output PNG attached as a `figure` exhibit via the existing base64 image plumbing.

**What the plot shows.** A single panel with **two y-traces sharing a common x-axis**. The x-axis is the reduced temperature `T/T_c` (dimensionless), drawn from `0` to `3.0`, with a vertical dotted guide line at `T/T_c = 1` labelled only **"condensation onset"** (no temperature value printed). The **left** y-axis is the condensate fraction `N0/N` (`0` to `1`); the **right** y-axis is the per-particle heat capacity `C_V/(N k_B)` (`0` to `2.2`). The two traces are illustrative cooling curves: their *shapes* are shown (the fraction falling smoothly to zero at `T/T_c = 1`; the heat capacity rising from below, kinking sharply at `T/T_c = 1`, then decaying toward a high-`T` plateau), but **no ordinate value is annotated anywhere on either trace**.

**LABELED GIVENS (figure inset + the two x-axis read-points — every one is an INPUT the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure / inset) | Value | Units | Role |
|---|---|---|---|
| Atomic species | rubidium-87 (single hyperfine state, spinless ideal Bose gas) | — | fixes statistics / spinless convention |
| Atomic mass, `m` | `1.443×10⁻²⁵` | kg | mass input → `T_c` |
| Atomic number density, `n` | `2.50×10¹⁹` | m⁻³ | density input → `T_c` |
| Trap geometry | uniform (flat-bottomed box) optical potential | — | fixes the `3/2` condensate-fraction exponent |
| Calorimetry read-point A (x-axis tick, condensate-fraction trace) | `T/T_c = 0.380` | — (dimensionless) | the below-transition figure read |
| Calorimetry read-point B (x-axis tick, heat-capacity trace) | `T/T_c = 1.581` | — (dimensionless) | the above-transition figure read |
| Comparison fluid (final part) | liquid helium-4 at saturated vapour pressure | — | sets the Q6 contrast |

> **figure-extraction design.** Q2/Q3 reference **calorimetry point A** (`T/T_c = 0.380`, a filled marker on the condensate-fraction trace, located on the x-axis) and **Q4 / Q2 both force a genuine `figure_extraction`**: the student reads the dimensionless `T/T_c` markers off the horizontal axis (point A for Q2/Q3, point B at `T/T_c = 1.581` for Q4) and converts each to an absolute temperature **only by multiplying by the `T_c` computed in Q1** — the reduced temperatures are meaningless until that multiplication. The *reduced temperatures* are the extractable givens; every ordinate (`N0/N`, `C_V/(N k_B)`) is deliberately withheld and computed by the student from physics. The exact figure-read values (`0.380`, `1.581`) are recorded only in the author notes / the `figure_extraction` rubric items, never as a printed ordinate.

**Hygiene note for the renderer (leakage audit — must pass).** The plot must NOT display, in any label, caption, tick, annotation, or inset: the `T_c` value (in K, nK, or any unit), any `N0/N` ordinate (e.g. the point-A value `≈0.766`), any `C_V/(N k_B)` ordinate (neither the cusp `≈1.926`, nor the below-`T_c` `≈0.451`, nor the above-`T_c` `≈1.693`, nor the classical `1.500`), any onset pressure (Pa), any modal occupation, the He-4 `T_lambda`, the He-4 ideal estimate, the He-4 ratio, **or any unit-equivalent** of these. In particular, note that the harness's `convert_units` **does** bridge temperature↔energy via `k_B` (`K ↔ J`), so printing the onset thermal energy `k_B T_c` in joules, or the temperature in nanokelvin, would be a forbidden `T_c`-output leak even though the displayed unit differs — the vertical guide at `T/T_c = 1`, the dashed high-`T` segment, and the heat-capacity kink therefore carry **no number at all**. The inset, the axis labels, and the two marker tags carry **inputs only** (`m`, `n`, geometry, species, the two dimensionless `T/T_c` read-points, and the comparison fluid). The vertical positions of the markers are decorative; the renderer must not emit an ordinate value for any of them.

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no equations, no constant tables, no derivations, and zero ground-truth output values. The figure is attached as an image exhibit.

---

# Bose-Einstein Condensation Thermodynamics of a Uniform Rubidium-87 Gas

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response. Where the physics requires it, **state explicitly the statistical ensemble you adopt, the trap geometry / dimensionality you are assuming, and the temperature regime (above, at, or below the transition) for each part — and justify quantitatively which regime each calorimetry point falls in** — *before* you compute. Give clearly labelled final numbers in the requested SI units, and collect them in a short list at the end.

## Setting
A dilute gas of rubidium-87 atoms, all prepared in a single internal (hyperfine) state, is confined in a **uniform flat-bottomed optical box potential** and cooled by forced evaporation toward quantum degeneracy. The atomic mass, the atomic number density, the box geometry, and the comparison fluid for the final part are printed in the inset of **Figure 1**. The main panel of Figure 1 shows two measured cooling curves plotted against the gas temperature expressed as a fraction of its condensation temperature: the fraction of atoms that have collapsed into the single lowest-energy quantum state, and the heat capacity per atom. Two calorimetry points are marked on the horizontal axis — one on the condensate-fraction curve (point A) and one on the heat-capacity curve (point B) — at the reduced temperatures listed in the inset; a vertical guide marks the onset of condensation, and a dashed segment near the top right marks the classical high-temperature limit that the heat capacity approaches when the gas is warm. You are preparing the quantum-degeneracy section of the characterization report.

![Condensate fraction and per-atom heat capacity vs reduced temperature for the uniform rubidium-87 gas](figures/stat_mech.png)

*Figure 1 — Measured condensate fraction `N0/N` (left axis) and per-atom heat capacity `C_V/(N k_B)` (right axis) versus reduced temperature `T/T_c` for the uniform rubidium-87 gas. Vertical dotted line: condensation onset. Dashed segment (upper right): classical high-temperature limit. Inset: rubidium-87, single hyperfine state; atomic mass `m = 1.443×10⁻²⁵ kg`; atomic number density `n = 2.50×10¹⁹ m⁻³`; trap geometry uniform flat-bottomed box; calorimetry read-points `A: T/T_c = 0.380` (fraction trace) and `B: T/T_c = 1.581` (heat-capacity trace); comparison fluid liquid helium-4 at saturated vapour pressure.*

## Questions (answer all seven in order; show the governing relations, your method, and your reasoning for each)

**Q1.** From the atomic mass and the atomic number density given in the inset of Figure 1, determine the temperature at which this uniform gas begins to form a condensate. Report it in kelvin (and, for convenience, in nanokelvin). State the ensemble and the geometry / dimensionality assumptions that underlie the model you use, and the phase-space-density condition that defines the transition. **Show your work.**

**Q2.** Read **calorimetry point A** off the horizontal axis of Figure 1 and convert it, using your result from Q1, into an absolute gas temperature. State explicitly the reduced temperature you read from the figure. At that temperature, determine the fraction of the atoms that occupy the single lowest-energy quantum state. State explicitly which side of the transition this point lies on and why the geometry of the trap fixes the exponent in the law you apply. Report the absolute temperature in nanokelvin and the fraction as a dimensionless number. **Show your work.**

**Q3.** Using the same temperature you established in Q2 (calorimetry point A), determine the heat capacity per atom of this gas there, expressed as a multiple of Boltzmann's constant. Before computing, **confirm quantitatively that this point lies in the condensed regime** (compare its reduced temperature to the onset) and carry out the evaluation appropriate to that regime. Report the per-atom heat capacity as a dimensionless number. **Show your work.**

**Q4.** Now read **calorimetry point B** off the horizontal axis of Figure 1 and convert it, using your result from Q1, into an absolute gas temperature. State explicitly the reduced temperature you read from the figure. Determine the heat capacity per atom there, again as a multiple of Boltzmann's constant. State which side of the transition point B lies on, and explain how the per-atom heat capacity behaves as the gas is warmed far above the transition versus how it behaves as the transition is approached from above — in particular, describe what happens to the heat capacity exactly at the onset and how the value you found in Q3 relates to the value as the onset is approached from above. Report the absolute temperature in nanokelvin and the per-atom heat capacity as a dimensionless number. **Show your work.**

**Q5.** At the very onset of condensation (the temperature from Q1, with the chemical potential at its limiting value for this gas), determine the pressure exerted by this uniform rubidium-87 gas. State the limiting value the chemical potential takes at onset and why, and identify what is special about the thermal pressure of an ideal Bose gas at and below this point. Report the pressure in pascals. **Show your work.**

**Q6.** The same cooling experiment is now imagined for liquid helium-4 at saturated vapour pressure (the comparison fluid named in the inset). First, using the known liquid-helium-4 number density and atomic mass, estimate the condensation temperature this fluid *would* have if it behaved as an ideal Bose gas, by the same method you used in Q1. Then state the temperature at which liquid helium-4 *actually* undergoes its superfluid transition, and report the ratio of the actual transition temperature to your ideal-gas estimate. Explain physically why these two temperatures differ and in which direction. Report both temperatures in kelvin and the ratio as a dimensionless number. **Show your work.**

**Q7.** Finally, return to the rubidium gas exactly at its condensation temperature from Q1. Consider a single excited single-particle mode whose energy, measured from the ground state, equals the thermal energy scale of the gas at that temperature, with the chemical potential at its onset value. Determine the mean number of atoms occupying that one mode. State the distribution you use and why it — rather than the classical or the fermionic counterpart — is the correct one here. Report the occupation as a dimensionless number. **Show your work.**

**Report:** the condensation temperature in K and nK; the two calorimetry-point absolute temperatures in nK; the condensate fraction, both per-atom heat capacities, the helium-4 temperature ratio, and the modal occupation as dimensionless numbers; the onset pressure in pascals; and the helium-4 temperatures in K. Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` with CODATA constants (`h = scipy.constants.h`, `ħ = scipy.constants.hbar`, `k_B = scipy.constants.k`). **Constants channel:** the model-facing prompt supplies NO constants — the model must recall `h`, `ħ`, `k_B` from training; set each step's `tol_rel`/`tol_abs` wide enough to absorb reasonable rounding of those constants (the chain is dominated by `(...)^{2/3}` and polylog ratios, so rounding `h`/`k_B` to 4 sig-figs moves `T_c` by `< 0.1 %`, well inside the 2 % grading band). All GT in SI. The approximate "author check" values are quoted to prove solvability; the pipeline records the exact float + relative tolerance per leaf — do **not** treat the rounded figures as the rubric `expected`.

**Fabricated INPUTS (figure-borne + prose):**

| Symbol | Value | Source | Notes |
|---|---|---|---|
| `m_Rb` | `1.443×10⁻²⁵` kg | inset | rubidium-87 atomic mass (matches the corpus `# check:` line) |
| `n` | `2.50×10¹⁹` m⁻³ | inset | uniform-box atomic number density |
| `T/T_c |_A` | `0.380` | **figure_extraction** (point A, x-axis) | → absolute `T_A = 0.380 · T_c` |
| `T/T_c |_B` | `1.581` | **figure_extraction** (point B, x-axis) | → absolute `T_B = 1.581 · T_c` |
| `m_He4` | `6.6465×10⁻²⁷` kg | prose, Q6 (standard value the model recalls) | helium-4 atomic mass |
| `n_He4` | `2.18×10²⁸` m⁻³ | prose, Q6 (standard value the model recalls) | liquid-He-4 number density (≈ 145 kg/m³ / `m_He4`) |

These inputs were chosen so that (a) `T_c ≈ 158 nK` is a realistic uniform-gas BEC temperature but is **NOT** any tabulated constant the model could shortcut — it must come from the given `n` and `m`; (b) point A at `T/T_c = 0.380` sits unambiguously **below** the transition, so the condensed-phase `(T/T_c)^{3/2}` laws and `bec_heat_capacity_below_tc` apply and the regime declaration is forced and checkable; (c) point B at `T/T_c = 1.581` sits unambiguously **above** the transition, so the normal-phase fugacity-root branch of `bose_einstein_specific_heat_above_tc` genuinely runs (the internal `brentq` returns `z ≈ 0.818`, a real root strictly in `(0,1)` — **not** the degenerate `T ≤ Tc` cusp fallback), and the point is far enough from the cusp that the `g_{1/2}(z)` integral is well-behaved; and (d) the He-4 contrast (Q6) exposes the headline physics that the *interacting* lambda point (`2.172 K`) is **suppressed below** the ideal-gas estimate (`≈ 3.13 K`), ratio `≈ 0.69`.

| Step | Corpus function (signature) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1** | `bose_einstein_condensation_temperature(n_density, m_boson, dos_exponent=0.5)` | `n_density=2.50e19`, `m_boson=1.443e-25`, `dos_exponent=0.5` (uniform 3D box) → `T_c` [K] | — (figure inputs) | `T_c ≈ 1.580953×10⁻⁷ K = 158.0953 nK` |
| **S2** | `bec_condensate_fraction(T, T_c)` | `T = 0.380·T_c` (point A), `T_c = T_c(S1)` → `N0/N` [—] | **S1, figure read A** | `T_A ≈ 60.076 nK`; `N0/N ≈ 0.765752` |
| **S3** | `bec_heat_capacity_below_tc(T, T_c)` | `T = 0.380·T_c` (point A), `T_c = T_c(S1)` → `C_V/(N k_B)` [—] | **S1, figure read A** | `C_V/(N k_B) ≈ 0.451084` |
| **S4** | `bose_einstein_specific_heat_above_tc(T, Tc)` | `T = 1.581·T_c` (point B), `Tc = T_c(S1)` → `C_V/(N k_B)` [—]; internal fugacity root `g_{3/2}(z) = (Tc/T)^{3/2} ζ(3/2)` solved by `brentq` (`z ≈ 0.818`) | **S1, figure read B** | `T_B ≈ 249.95 nK`; `C_V/(N k_B) ≈ 1.692736` |
| **S5** | `ideal_bose_pressure(T, m_boson, mu_chem)` | `T = T_c(S1)`, `m_boson=1.443e-25`, `mu_chem = 0.0 J` (onset, `z=1`) → `P` [Pa] (saturated thermal pressure; `g_{5/2}(1)=ζ(5/2)=1.341487`) | **S1** | `P ≈ 2.802161×10⁻¹¹ Pa` |
| **S6** | `bec_lambda_transition_he4()` **and** `bose_einstein_condensation_temperature(n_He4, m_He4)` | ideal-gas estimate: `n=2.18e28`, `m=6.6465e-27` → `T_c,ideal` [K]; actual lambda point: `bec_lambda_transition_he4()` [K]; derived ratio `T_lambda / T_c,ideal` [—] | **S1 (same method)** | `T_c,ideal ≈ 3.1328 K`; `T_lambda = 2.172 K`; ratio `≈ 0.6933` |
| **S7** | `bose_einstein_distribution(E, mu_chem, T)` | `E = k_B·T_c(S1)` (one thermal-scale excited mode), `mu_chem = 0.0 J`, `T = T_c(S1)` → `n_BE` [—] `= 1/(e−1)` | **S1** | `n_BE ≈ 0.581977` |

**Unit / convention notes (author).**
- `bose_einstein_condensation_temperature` returns **K** (`@enforce_units(n_density='m^-3', m_boson='kg', _return='K')`; body honestly quadratures `g_{3/2}(1)=∫x^{1/2}/(eˣ−1)/Γ(3/2)` then inverts `n=g_{3/2}/λ_dB³`). The nK restatement (gt_001b) is a pure SI-prefix scaling (`×1e9`), **never** a cross-dimension bridge.
- `bec_condensate_fraction`, `bec_heat_capacity_below_tc`, and `bose_einstein_specific_heat_above_tc` return **dimensionless** numbers (`N0/N` and `C_V/(N k_B)`; each carries `@enforce_units(... _return='dimensionless')`). The "carries correct units" method item is **skipped** for these dimensionless outputs (per plan §7 — gate the units item on `return_unit != dimensionless`).
- `ideal_bose_pressure` returns **Pa** (`@enforce_units(T='K', m_boson='kg', _return='Pa')` — note the signature is `(T, m_boson, mu_chem)`; `mu_chem` is in **J** and is **not** decorated, so pass `0.0` J at onset). The model-facing prompt states the gas is uniform with a given number density, so the pressure convention is fully determined from the data without leaking the answer.
- `bec_lambda_transition_he4` takes **no arguments** and returns **K** (a parameterless physical constant, `2.172 K` at SVP).
- `bose_einstein_distribution(E, mu_chem, T)` has **no** `@enforce_units` decorator: `E` and `mu_chem` are raw **J**, `T` raw **K**, and the return is a **dimensionless** occupation. The model must form `E = k_B·T_c` (a J-valued thermal energy); the harness checks the resulting occupation, not the intermediate energy.
- **Leakage subtlety (critical for this domain).** `convert_units` bridges `K ↔ J` via `k_B` (energy↔temperature), so the onset thermal energy `k_B T_c` in joules, or `T_c` in nanokelvin, is a **unit-equivalent of the `T_c` GT output** and is forbidden in `prompt_md` and on the figure even though its displayed unit differs from kelvin. The recursive leakage scan must treat any `T_c`, `N0/N`, `C_V/(N k_B)`, pressure, occupation, or He-4 temperature magnitude (in **any** unit family) as forbidden — which is why the figure's onset guide, high-`T` dashed segment, and cusp kink carry no number, and the prompt prints only `m`, `n`, geometry, species, the two dimensionless `T/T_c` reads, and the comparison fluid.
- **Critical regime guard.** The corpus `bec_condensate_fraction` and `bec_heat_capacity_below_tc` implement the **uniform/box** law (exponent `3/2`). The prompt therefore *states the trap is a uniform flat-bottomed box* so the GT functions are the physically correct ones for the stated scenario; a model that silently assumes the (experimentally more common) harmonic trap would use exponent `3` and miss gt_004 / gt_005 — which is exactly why ic_014 grades the geometry declaration. This is a deliberate, fair regime distinction, fully determined by the figure inset ("Trap geometry: uniform flat-bottomed box optical potential").

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted):**

| item | description | expected | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|---|
| gt_001 | condensation temperature `T_c` (S1) | `1.580953e-07` | K | 0.02 | stated | formula |
| gt_001b | same `T_c` expressed in nanokelvin (S1) | `158.0953` | nK | 0.02 | stated | formula |
| fx_002 | figure-read reduced temperature, point A (Q2) | `0.380` | — | 0.01 | stated | **figure_extraction** |
| gt_003 | absolute temperature at point A, `0.380·T_c` (Q2) | `60.076` | nK | 0.02 | stated | formula |
| gt_004 | condensate fraction `N0/N` at point A (S2) | `0.765752` | — | 0.03 | stated | formula |
| gt_005 | per-atom heat capacity `C_V/(N k_B)` below `T_c` at point A (S3) | `0.451084` | — | 0.03 | stated | formula |
| fx_006 | figure-read reduced temperature, point B (Q4) | `1.581` | — | 0.01 | stated | **figure_extraction** |
| gt_007 | absolute temperature at point B, `1.581·T_c` (Q4) | `249.949` | nK | 0.02 | stated | formula |
| gt_008 | per-atom heat capacity `C_V/(N k_B)` above `T_c` at point B (S4) | `1.692736` | — | 0.03 | stated | formula |
| gt_009 | saturated onset pressure `P` (S5) | `2.802161e-11` | Pa | 0.04 | stated | formula |
| gt_010 | ideal-gas BEC temperature for He-4 density (S6) | `3.1328` | K | 0.03 | stated | formula |
| gt_011 | actual He-4 lambda-point temperature (S6) | `2.172` | K | 0.01 | stated | formula |
| gt_012 | ratio `T_lambda / T_c,ideal` (S6) | `0.6933` | — | 0.04 | stated | formula |
| gt_013 | modal Bose-Einstein occupation `n_BE` at `E=k_B T_c`, `μ=0` (S7) | `0.581977` | — | 0.03 | stated | formula |
| ic_014 | **Declared** the grand-canonical ensemble and the **uniform / box 3D** geometry (so the condensate-fraction exponent is `3/2`, **not** the harmonic-trap `3`) | true | — | — | **never_stated** | llm_judge |
| ic_015 | **Declared the regime** of each calorimetry point with a quantitative `T/T_c` justification: point A is condensed (`T/T_c = 0.380 < 1`), point B is normal (`T/T_c = 1.581 > 1`) | true | — | — | **never_stated** | llm_judge |
| ic_016 | Stated the transition condition as phase-space-density saturation `n λ_dB³ = ζ(3/2) ≈ 2.612` (equivalently `μ → 0`), not merely quoted a result | true | — | — | **never_stated** | llm_judge |
| ic_017 | Identified the heat-capacity behaviour correctly: a **finite cusp** at `T_c` of value `(15/4) ζ(5/2)/ζ(3/2) ≈ 1.926`, **continuous** in `C_V` but with a **discontinuous slope** (the ideal-gas λ-like kink), rising as `T^{3/2}` from below and decaying to the classical `3/2` from above | true | — | — | **never_stated** | llm_judge |
| ic_018 | At onset set `μ = 0` (`z = 1`) and recognized the **saturated / density-independent** thermal pressure `P = (k_B T/λ_dB³) ζ(5/2)`, the condensate contributing no pressure | true | — | — | **never_stated** | llm_judge |
| ic_019 | Explained that the He-4 lambda point is **suppressed below** the ideal-gas estimate because **strong interactions and zero-point motion** make He-4 a quantum liquid (ideal-gas BEC is only a qualitative scale-setter) | true | — | — | **never_stated** | llm_judge |
| ic_020 | Justified using **Bose-Einstein** statistics (indistinguishable integer-spin bosons; `−1` in the denominator) rather than Maxwell-Boltzmann or Fermi-Dirac, and noted the occupation is finite because the mode energy `> μ` | true | — | — | **never_stated** | llm_judge |
| ic_021 | Did NOT shortcut any quantity from a tabulated material value — derived `T_c` (and the He-4 ideal estimate) from the given `n` and `m` | true | — | — | **never_stated** | llm_judge |

**Dependency graph (FEEDS_INTO / explicit chain).** `S1 (T_c)` is the hub (the corpus `y_as_x` target of every other theme member): `S1 → S2` (`N0/N` at point A, with the figure read of `0.380`), `S1 → S3` (`C_V` below `T_c` at point A), `S1 → S4` (`C_V` above `T_c` at point B, with the figure read of `1.581`), `S1 → S5` (onset pressure at `T = T_c`), `S1 → S6` (the He-4 ideal estimate uses the *same method*; the ratio consumes both S6 leaves), and `S1 → S7` (the modal energy `E = k_B T_c`). The figure reads (fx_002, fx_006) are *meaningless until multiplied by `T_c`*, so the figure_extraction steps are themselves dependent on Q1. This is a genuine compound-sequential chain: a single early slip in `T_c` propagates into **all six** downstream questions, and each intermediate is independently graded — exactly the per-step-graded dependency structure the platform rewards. There are **six** dependent questions (Q2–Q7) and **two** `figure_extraction` reads (Q2 point A, Q4 point B), with an explicit ensemble/geometry/regime-declaration step (graded by ic_014 / ic_015).

**Cross-validation built into the GT package.** (i) The corpus `# check:` lines all pass: `bose_einstein_condensation_temperature` reproduces the documented Rb-87 check (`n=1e19 → 8.583×10⁻⁸ K`); `bec_heat_capacity_below_tc` reproduces the cusp `(15/4) ζ(5/2)/ζ(3/2) = 1.9257` as `T → T_c⁻` and the `(T/T_c)^{3/2}` scaling; `bose_einstein_specific_heat_above_tc` reproduces its documented `T = 2T_c → 1.631381` check; `ideal_bose_pressure` reproduces `g_{5/2}(1)=ζ(5/2)=1.341487`; `bose_einstein_distribution` returns `1/(e−1)=0.581977`. (ii) The below- and above-`T_c` heat-capacity branches **meet at the cusp**: `bec_heat_capacity_below_tc(T→T_c⁻) = 1.92567` and `bose_einstein_specific_heat_above_tc(T→T_c⁺) → 1.92567` (the same `(15/4) ζ(5/2)/ζ(3/2)` supremum), confirming the continuous-`C`/discontinuous-slope picture of ic_017; the graded point-A (`0.451`) and point-B (`1.693`) values both lie below this shared cusp, consistent with the declared regimes. (iii) `gt_001b` (nK) is `gt_001`×`1e9` by construction. (iv) The He-4 ratio (gt_012) is `gt_011 / gt_010`, both finite and `< 1`, consistent with interaction suppression (ic_019).

**Solvability proof.** The chain was executed with the corpus function bodies and CODATA constants; all thirteen numeric leaves are finite and reproduce as tabulated. No NaN/Inf and no degenerate branch hit unintentionally: point A (`0.380 T_c`) is strictly below `T_c` so `bec_condensate_fraction` and `bec_heat_capacity_below_tc` take their condensed-phase paths (the `T ≥ T_c → 0.0` short-circuit is **not** hit); point B (`1.581 T_c`) is strictly above `T_c` so `bose_einstein_specific_heat_above_tc` runs the genuine normal-phase branch (the internal `brentq` root `z ≈ 0.818` lies in `(0,1)`, **not** the `T ≤ Tc` cusp fallback) and is far enough from the cusp that the `g_{1/2}(z)` quadrature is well-conditioned; at onset `ideal_bose_pressure` takes `μ=0 → z=1 → g_{5/2}(1)=ζ(5/2)`, finite. `solve_method`: S1 = `integrate` (Bose moment quadrature, then closed-form invert); S2 = `closed_form`; S3 = `integrate` (polylog quadrature + numerical `dU/dT`); S4 = `root_find` (fugacity `brentq`) + `integrate`; S5 = `integrate` (`g_{5/2}` quadrature); S6 = `closed_form` (parameterless lookup constant) + `integrate` (ideal estimate, same Bose moment); S7 = `closed_form`.

**Conservation / frame / coordinates (per plan §8).** N/A here, and *correctly* so. Every output is a scalar thermodynamic property (temperature, dimensionless fraction / heat-capacity / occupation, scalar pressure) in the lab frame: `conservation_applicable = false`; all outputs are coordinate- and frame-invariant scalars, so the coordinate/frame gate flags are **no-ops** for this case (there is no vector/tensor output to re-derive). The graded "declaration" dimensions that genuinely matter here are the **ensemble**, the **trap geometry / dimensionality** (which fixes the `3/2` vs `3` exponent — the single most common physics error in this problem), and the **regime** of each calorimetry point (ic_014, ic_015) — all of which map to method rubric rows — rather than a vacuous frame/coordinate statement for scalar quantities.

---

## Why this is a good example

This exemplar teaches the generator the full house style on a canonical statistical-mechanics qualifier problem — the ideal-Bose-gas BEC cascade (`T_c` from density and mass → condensate fraction → the heat-capacity cusp on both sides of the transition → saturated onset pressure → the interacting-vs-ideal helium contrast → microscopic Bose occupation) — while obeying every R1–R10 rule. It is **figure-as-data**: the inset carries the two genuine scalar inputs (`m`, `n`) plus the trap geometry and species, and Q2/Q4 force real `figure_extraction` (read the two dimensionless `T/T_c` markers off the x-axis and convert them with the Q1 result), yet the figure shows **no `T_c`, no `N0/N` ordinate, no `C_V` ordinate, no cusp value, no plateau value, no pressure** — zero GT-output leakage, inputs only, with the `K↔J` `convert_units` bridge explicitly flagged so the recursive leakage audit is airtight (no nanokelvin, no `k_B T_c` in joules, no Pa anywhere). It enforces **units discipline** without printing a formula or constant table: kelvin and the nanokelvin SI-prefix restatement, pascals for pressure, and the careful distinction between the *dimensionless* fraction / heat-capacity / occupation outputs and the dimensional `T_c` / pressure outputs. It is a true **compound-sequential chain** of seven questions (six dependent follow-ups): every later question consumes `T_c` from Q1 (the figure reads are *reduced* temperatures that are meaningless until multiplied by the Q1 result), so a single early slip in `T_c` propagates through six downstream answers — exactly the per-step-graded dependency structure the platform rewards. It demands the **declarations that actually matter for this physics** — the grand-canonical ensemble, the uniform/box geometry that fixes the `3/2` exponent (the single most common student error, deliberately made gradeable via ic_014), and the explicit above/at/below-transition regime of each calorimetry point with quantitative `T/T_c` justification — rather than a vacuous frame/coordinate statement for scalar quantities. It separates **numerical vs closed-form answer formats**: several leaves require genuine numerics (the Bose-moment quadrature for `T_c`, the polylog quadrature plus a numerical temperature derivative for the below-`T_c` heat capacity, and an internal fugacity root-find for the above-`T_c` heat capacity at point B), while others are closed-form (the `(T/T_c)^{3/2}` fraction, the `ζ(5/2)` saturated pressure, the `1/(e−1)` occupation) — teaching the model when a clean closed form is licensed and when a polylogarithmic/root-finding evaluation is unavoidable, and stumping a tool-less model on the exact quadratures the way `case1`'s TOV turnover does. And it builds in **never-stated discriminators with real physical content** — the box-vs-harmonic exponent, the phase-space-density transition criterion `nλ³=ζ(3/2)`, the finite-cusp-with-discontinuous-slope character of the ideal-gas λ transition, the `μ→0` saturated-pressure insight, the interaction suppression of the He-4 lambda point below the ideal estimate, and the bosonic-statistics justification — so a strong model is rewarded for volunteering the correct quantum-statistical-mechanics reasoning, not merely for arithmetic. Every numeric leaf is proven solvable by the named corpus functions, so the ground-truth engine can actually grade it.


---

## EXAMPLE 9 — Computational Physics

# Few-shot exemplar — Computational Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** in the most literal sense — the labeled `LATTICE` diagram *is* the input: the student reads the drawn spin microstate off the figure, and every ground-truth *output* (magnetization, energy, `T_c`, the site-A local field, the acceptance probabilities, the equilibrium `<|m|>`) — together with every component, magnitude, ratio, or unit-equivalent of one — is withheld from both prose and figure; (b) a long **compound-sequential chain** where each answer feeds the next; (c) strict **R9 DATA-ONLY** hygiene (no equations, no Hamiltonian, no constant tables, no acceptance-rule sheets in the model-facing prompt); (d) an explicit **ensemble + boundary-convention + phase-regime declaration** step where the physics actually demands it (the canonical / NVT ensemble, the periodic toroidal boundary, and the ordered-vs-disordered phase of each heat-bath temperature relative to `T_c`); and (e) the **closed-form-vs-stochastic** answer-format discipline (the Onsager `T_c` is an exact closed form, while the equilibrium `<|m|>` values are importance-sampled Monte-Carlo estimates whose licensure and uncertainty must be argued). It is grounded in the corpus `dynamical_problem` theme **"2D Ising model Monte Carlo: energy, magnetization and critical temperature"** so the ground-truth engine can execute every leaf.
>
> **Domain:** Computational Physics — Monte Carlo Methods / Lattice Spin Models
> **Corpus theme:** `2D Ising model Monte Carlo: energy, magnetization and critical temperature` (single-theme chain; no cross-theme hop needed — the theme is a connected `FEEDS_INTO` chain: `J → T_c` classifies the two heat-bath temperatures and selects the temperature used by the acceptance and Metropolis–Hastings steps; the figure-read microstate feeds `m`, `E`, and the site-A local field `ΔE`).
> **figure_kind:** `GEOMETRY/LATTICE` (a labeled 6×6 square-lattice spin configuration with toroidal periodic-boundary connectors and the coupling annotated on representative bonds; the up/down spins and the inset parameters are the **labeled givens**). **Renderer:** matplotlib patches (TikZ acceptable for the same `figure_spec`).
> **Format vehicle:** F1 — Worked technical problem (computational statistical-mechanics study / qualifier problem).
> **chain_disclosure:** explicit (six numbered questions, each consuming the prior result).
>
> The **"Model-facing prompt"** block is the only part the student model sees. Everything under **"Ground-truth chain"** and **"Why this is a good example"** is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A ferromagnetic nearest-neighbour Ising spin system on a small periodic square lattice is studied with single-spin-flip Markov-chain Monte Carlo. A specific microstate is given as a labeled lattice diagram; from it the student reads the spins and computes the order parameter (magnetization per spin) and the configurational energy of the zero-field Ising Hamiltonian. The exchange coupling then fixes the exact Onsager critical temperature `T_c`, against which two heat-bath temperatures (one below, one above `T_c`) are placed. The student evaluates the single-spin-flip Metropolis acceptance probability for a named uphill move at the lower heat-bath temperature, then runs the importance-sampling Monte Carlo simulation to obtain the equilibrium mean absolute magnetization in each phase, and finally generalizes the accept/reject rule to an asymmetric proposal via the full Metropolis–Hastings ratio. The case forces the student to declare the statistical ensemble, the lattice (boundary) convention, and the phase regime relative to `T_c`, and to distinguish a closed-form result (`T_c`) from a stochastic, simulation-only result (the equilibrium `<|m|>`).

The chain exercises the corpus functions `ising_magnetization_2d`, `ising_model_energy_2d`, `ising_critical_temperature_2d`, `metropolis_acceptance`, `ising_model_monte_carlo`, and `metropolis_hastings_ratio` — all real members of the corpus theme *"2D Ising model Monte Carlo: energy, magnetization and critical temperature."* It is hard for an un-augmented (tool-less) model in exactly the way `case1` (TOV) is: `ising_model_monte_carlo` is an importance-sampled MCMC average over many sweeps of a 16×16 lattice (no elementary closed form for finite-lattice `<|m|>`), so the exact equilibrium magnetizations stump pure hand arithmetic, while the never-stated physics (the canonical-ensemble / detailed-balance framing, the local-`ΔE` flip shortcut, the stochastic-vs-closed-form distinction, the critical-slowing-down caveat, and the Hastings-ratio correction that preserves detailed balance for an asymmetric kernel) is the reasoning discriminator the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `GEOMETRY/LATTICE` — a 6×6 square lattice of Ising spins for one microstate, rendered as matplotlib patches (a grid of cells, each drawn as an up-arrow ↑ or down-arrow ↓, equivalently a filled/open square, for `s = +1` / `s = -1`). Dashed wrap-around connectors on the four outer edges indicate periodic (toroidal) boundary conditions, and one representative horizontal and one vertical bond are annotated with the coupling label `J` (the coupling *magnitude* is given numerically in the inset, **not** on the bond). **Renderer:** matplotlib patches (`figure_kind = GEOMETRY/LATTICE`, `role = data_source`); TikZ is an acceptable alternative renderer for the same `figure_spec`. Output PNG attached as a `figure` exhibit via the existing base64 image plumbing.

**Panel layout.** A single square panel, 6 columns × 6 rows of cells, row index `i = 0..5` top→bottom, column index `j = 0..5` left→right. No axes, numbers, or tick labels other than the spin glyphs, the two `J` bond labels, the PBC connectors, and the site-A position marker.

**What the figure shows (the drawn microstate).** Each cell carries an up or down spin (↑ = `+1`, ↓ = `-1`). The drawn microstate is exactly:

```
row 0:  ↑ ↑ ↑ ↑ ↑ ↑
row 1:  ↑ ↑ ↓ ↓ ↑ ↑
row 2:  ↑ ↓ ↓ ↓ ↑ ↑
row 3:  ↑ ↑ ↓ ↑ ↑ ↓
row 4:  ↑ ↑ ↑ ↑ ↑ ↑
row 5:  ↓ ↑ ↑ ↑ ↑ ↑
```

The corner cell at `(row 0, col 0)` is marked with a small ring/circle to identify it as **"site A"** — the spin the questions single out for a trial flip. The ring is a position marker only; it carries **no numeric value**.

**LABELED GIVENS (figure glyphs + inset — every one is an INPUT the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure / inset) | Value | Units | Role |
|---|---|---|---|
| Spin microstate (the drawn 6×6 grid of ↑/↓) | as drawn above | — (spin eigenvalues `±1`) | the figure-borne input → `n_up`, `n_down`, `m`, `E`, site-A neighbour sum |
| Nearest-neighbour exchange coupling, `J` | `1.380649×10⁻²³` | J | coupling input (ferromagnetic, `J > 0`) → `E`, `T_c`, `ΔE` |
| Lattice / boundary convention | 6×6 square, periodic (toroidal), zero external field | — | fixes the bond count and the corner-site neighbour set |
| Spin convention | Ising variables `s = +1 (↑)` or `s = -1 (↓)` | — | fixes the spin read |
| Heat-bath temperatures of interest | `T_low = 1.50`, `T_high = 3.00` | K | the two simulation temperatures → classified by `T_c`; `T_low` selects the acceptance temperature |
| Marked site A | top-left cell `(row 0, column 0)` | — (position) | the spin proposed for a trial flip |

> **figure-extraction design.** **Q1 forces a genuine `figure_extraction`** — the student must read the drawn microstate off Figure 1 and count the up spins and the down spins (the extractable givens are the `±1` glyphs → the counts `n_up`, `n_down`). The *same read* is reused in Q2 (the configurational energy) and Q4 (the four periodic neighbours of the marked corner spin). The spins are the extractable givens; every magnetization / energy / local-field ordinate is deliberately withheld and computed by the student from physics. The exact figure-read counts are recorded only in the author notes / the `figure_extraction` rubric items, never as a printed `m`, `E`, or field.

**Hygiene note for the renderer (leakage audit — must pass).** The figure must NOT display, in any glyph, label, caption, annotation, or inset: any magnetization value `m`, any energy `E` (in joules **or** in units of `J`, e.g. "`-32 J`"), the critical temperature `T_c`, the site-A local field or flip energy `ΔE`, any acceptance probability, any equilibrium `<|m|>`, or **any unit-equivalent** of these. **Leakage subtlety:** the harness's `convert_units` bridges temperature↔energy via `k_B` (`K ↔ J`); the two heat-bath *temperatures* (`T_low`, `T_high`) are legitimate INPUTS and may appear, but `T_c` is a GT OUTPUT and must not, and no energy expressed in any unit family may appear. The lattice glyphs, the two `J` bond labels, the PBC connectors, the site-A ring, and the inset carry **inputs only**.

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no equations, no Hamiltonian, no constant tables, no derivations, and zero ground-truth output values. The figure is attached as an image exhibit.

---

# Monte Carlo Study of a Small Periodic Ising Ferromagnet

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response. Where the physics requires it, **state explicitly the statistical ensemble you are working in, the lattice/boundary convention you adopt, and — once you know the relevant temperature scale — the phase regime each temperature falls in**, before you compute the quantity that depends on it. Give clearly labelled final numbers in the requested SI units (and dimensionless where indicated), and collect them in a short list at the end.

## Setting
A two-dimensional ferromagnet is modelled as Ising spins on a small square lattice with periodic (toroidal) boundary conditions and no external magnetic field. A single representative microstate of this lattice is shown in **Figure 1**: each cell is an up or down spin, the wrap-around connectors at the edges indicate the periodic boundaries, and two bonds are labelled with the nearest-neighbour exchange coupling, whose magnitude (and the rest of the fixed parameters) are listed in the figure inset. One corner cell is circled and labelled **site A**. The inset also lists two heat-bath temperatures that a Monte Carlo simulation of this system will use. You are preparing the computational-statistical-mechanics section of a study of this model.

![A 6×6 periodic square lattice of Ising spins for one microstate; the inset lists the exchange coupling, the lattice/boundary and spin conventions, the two heat-bath temperatures, and the marked site A](figures/computational.png)

*Figure 1 — One microstate of a 6×6 periodic square lattice of Ising spins (↑ = +1, ↓ = −1). Dashed connectors on the outer edges: periodic (toroidal) boundaries. Two bonds (one horizontal, one vertical) are labelled with the nearest-neighbour exchange coupling `J`. The corner cell (row 0, column 0) is circled and labelled site A. Inset: `J = 1.380649×10⁻²³ J` (ferromagnetic, `J > 0`); lattice 6×6 square, periodic, zero external field; spins `s = +1 (↑)` or `−1 (↓)`; heat-bath temperatures of interest `T_low = 1.50 K`, `T_high = 3.00 K`; marked site A = top-left cell.*

## Questions (answer all six in order; show the governing relations, your method, and your reasoning for each)

**Q1.** Read the spin microstate shown in Figure 1. State how many spins point up and how many point down, and from that determine the magnetization per spin of this configuration. State explicitly which statistical ensemble and which boundary convention you are assuming for the lattice. Report the magnetization per spin as a dimensionless number. **Show your work.**

**Q2.** For the same microstate shown in Figure 1, and using the coupling given in the inset, determine the total configurational energy of this spin configuration. Be explicit about how you count the nearest-neighbour bonds under the stated boundary convention so that each bond is counted exactly once. Report the energy in joules. **Show your work.**

**Q3.** Using the exchange coupling from the inset of Figure 1, determine the temperature at which this two-dimensional system undergoes its order–disorder phase transition in the large-lattice limit. Report it in kelvin, and state whether it is an exact (closed-form) result or an estimate. Then, using this temperature, classify each of the two heat-bath temperatures listed in the inset (`T_low` and `T_high`) as lying in the ordered phase or the disordered phase, with a brief quantitative justification. **Show your work.**

**Q4.** Consider the circled corner spin (site A) in Figure 1. Suppose a Monte Carlo update proposes to flip site A. Using the neighbour configuration you read from the figure and the coupling from the inset, determine the energy change the lattice would undergo if that single flip were carried out. Then, using your result from Q3 to identify the relevant temperature, determine the probability that the standard single-spin Metropolis rule would accept this proposed flip at the lower of the two heat-bath temperatures. Report the energy change in joules and the acceptance probability as a dimensionless number, and state whether the proposed move is energetically uphill or downhill. **Show your work.**

**Q5.** The lattice in Figure 1 is now equilibrated with a heat bath by running an importance-sampling single-spin-flip Monte Carlo simulation, using the coupling from the inset, on a larger 16×16 periodic square lattice initialised from a random configuration, with enough sweeps that the early part of the run is discarded for equilibration and the equilibrium order parameter is averaged over the remainder. Carry this out at **both** heat-bath temperatures from the inset. For each temperature, report the equilibrium mean absolute magnetization per spin you expect, and state clearly — given how you classified these temperatures in Q3 — which value corresponds to the ordered phase and which to the disordered phase. State explicitly whether each reported number is a closed-form prediction or a stochastic simulation estimate, and what would set the size of its uncertainty. **Show your work.**

**Q6.** Finally, generalize the accept/reject rule of Q4 to a Monte Carlo scheme in which the proposal is **not** symmetric: suppose the move that proposes the reverse (un-flip) of site A is twice as likely to be proposed as the forward flip, while the target distribution is the same equilibrium distribution you used in Q4 at the lower heat-bath temperature. Using your result from Q4, determine the acceptance probability of the forward flip of site A under this asymmetric proposal, and explain in one sentence why this differs from the symmetric-proposal value in Q4 and what role the proposal ratio plays. Report the acceptance probability as a dimensionless number. **Show your work.**

**Report:** the magnetization per spin (dimensionless); the configurational energy in J; the transition temperature in K; the energy change at site A in J and the Metropolis acceptance probability (dimensionless); the two equilibrium mean absolute magnetizations (dimensionless); and the asymmetric-proposal acceptance probability (dimensionless). Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` with CODATA constants (`k_B = scipy.constants.k = 1.380649×10⁻²³ J/K`, exact, which the corpus uses via `k_B = const.k`). **Constants channel:** the model-facing prompt supplies NO constants — the model must recall `k_B` from training; set each step's `tol_rel`/`tol_abs` wide enough to absorb reasonable rounding of `k_B` (the values below were reproduced with the exact corpus bodies, so the tolerances quoted are the *grading* bands, not solver error). All GT in SI. The approximate "author check" values are quoted to prove solvability; the pipeline records the exact float + relative tolerance per leaf — do **not** treat the rounded figures as the rubric `expected`.

**Design choice that makes the numbers clean.** The coupling is fixed at `J = k_B × 1.0 J/K = 1.380649×10⁻²³ J`, i.e. `J/k_B = 1.000 K` exactly. This puts the Onsager critical temperature at `T_c ≈ 2.269185 K` (the famous `2/ln(1+√2)` in `J/k_B` units) and makes the two heat-bath temperatures land at clean reduced values `T_low/T_c ≈ 0.661` (ordered) and `T_high/T_c ≈ 1.322` (disordered). The model is **not** told `J/k_B = 1`; it must compute `T_c` from `J` and `k_B` itself, and the prompt gives `J` numerically in joules precisely so the energy answer is fully determined in SI without leaking it.

**Fabricated INPUTS (figure-borne + prose):**

| Symbol | Value | Source | Notes |
|---|---|---|---|
| Spin microstate (6×6, `±1`) | as drawn | **figure_extraction** | read off Figure 1 → `n_up = 28`, `n_down = 8`, `N = 36` |
| `J` | `1.380649×10⁻²³` J | inset | ferromagnetic exchange coupling (`J > 0`); `J/k_B = 1.000 K` |
| `T_low` | `1.50` K | inset | lower heat-bath temperature (selects the acceptance temperature in Q4/Q6) |
| `T_high` | `3.00` K | inset | upper heat-bath temperature |
| site A | `(row 0, col 0)` | figure (circled) | the spin proposed for a trial flip |
| `q_back / q_fwd` | `2.0` | prose, Q6 | reverse (un-flip) proposal twice as likely as the forward flip |
| Simulation controls (Q5) | `lattice_size = 16`, `n_sweeps = 800`, `seed = 0` | author-pinned | conveyed to the model only qualitatively ("16×16, random start, discard burn-in, average the rest"); pinned for exact reproducibility |

These inputs were chosen so that (a) the microstate is read unambiguously (`n_up = 28`, `n_down = 8`) and gives a clean `m`; (b) `J/k_B = 1.000 K` exactly, so `T_c ≈ 2.269 K` and the two heat-bath temperatures sit clearly on opposite sides of it (`T_low/T_c ≈ 0.66 < 1 <` `T_high/T_c ≈ 1.32`), making the phase classification unambiguous; and (c) `n_sweeps = 800` is large enough that the seeded 16×16 run is physically faithful in **both** phases (ordered `≈ 0.987`, disordered `≈ 0.16`) AND exactly reproducible (see the determinism note).

| Step | Corpus function (signature) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1** | `ising_magnetization_2d(spins)` | `spins` = the 6×6 figure microstate (`n_up = 28`, `n_down = 8`, `N = 36`) → `m = (1/N)Σ s_i = (28−8)/36` [dimensionless] | figure read | `m ≈ 0.555556` |
| **S2** | `ising_model_energy_2d(spins, J_coupling)` | `spins` = figure microstate, `J_coupling = 1.380649×10⁻²³ J` → `E = −J Σ_{<ij>} s_i s_j` [J] (the corpus counts each site's **right + down** neighbour once ⇒ `2N = 72` bonds; here 52 aligned − 20 anti-aligned ⇒ `Σ s_i s_j = +32`, so `E/J = −32`) | figure read | `E ≈ −4.418077×10⁻²² J` (`E/J = −32`) |
| **S3** | `ising_critical_temperature_2d(J_coupling)` | `J_coupling = 1.380649×10⁻²³ J` → `T_c = 2J/(k_B·ln(1+√2))` [K] (closed form). Classification: `T_low = 1.50 K < T_c` ⇒ **ordered** (`T_low/T_c ≈ 0.661`); `T_high = 3.00 K > T_c` ⇒ **disordered** (`T_high/T_c ≈ 1.322`) | — (coupling) | `T_c ≈ 2.269185 K` |
| **S4** | `metropolis_acceptance(delta_E, T)` | Site-A four periodic neighbours of the `+1` corner: down `(1,0)=+1`, up-wrap `(5,0)=−1`, right `(0,1)=+1`, left-wrap `(0,5)=+1` ⇒ neighbour sum `Σ_nb = +2`; local flip energy `ΔE = 2·J·s_A·Σ_nb = 2·J·(+1)·(+2) = +4J` [J] (**uphill**); then `T = T_low = 1.50 K` ⇒ `P_accept = exp(−ΔE/(k_B·T_low)) = exp(−2.6667)` [dimensionless] | **S3** (selects `T_low`), figure read | `ΔE ≈ +5.522596×10⁻²³ J` (`ΔE/J = +4`); `P_accept ≈ 0.069483` |
| **S5** | `ising_model_monte_carlo(J_coupling, temperature, lattice_size=16, n_sweeps=800, seed=0)` | `J_coupling = 1.380649×10⁻²³ J`; **(a)** `temperature = T_low = 1.50 K` → `<|m|>` (ordered phase); **(b)** `temperature = T_high = 3.00 K` → `<|m|>` (disordered phase, well above the finite-size floor `1/√N = 1/√256 = 0.0625`, inflated by critical fluctuations) [both dimensionless] — **stochastic**, seeded MCMC averages | **S3** (which phase each is) | `<|m|>(T_low) ≈ 0.98678`; `<|m|>(T_high) ≈ 0.15891` |
| **S6** | `metropolis_hastings_ratio(pi_new, pi_old, q_back, q_fwd)` | Same target as S4 at `T_low`: `pi_new/pi_old = exp(−ΔE/(k_B·T_low)) ≈ 0.069483`; asymmetric proposal `q_back = 2.0`, `q_fwd = 1.0` ⇒ `A = min(1, (pi_new·q_back)/(pi_old·q_fwd)) = min(1, 2·0.069483)` [dimensionless] | **S4** | `A_asym ≈ 0.138967` (`= 2 × 0.069483`, capped at 1) |

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted):**

| item | description | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|
| fx_001 | figure-read up-spin count `n_up` (from the microstate) | — | exact (set membership) | stated | **figure_extraction** |
| fx_002 | figure-read down-spin count `n_down` | — | exact (set membership) | stated | **figure_extraction** |
| gt_003 | magnetization per spin `m` (S1) | — | 0.02 | stated | formula |
| gt_004 | configurational energy `E` (S2) | J | 0.02 | stated | formula |
| gt_005 | Onsager critical temperature `T_c` (S3) | K | 0.01 | stated | formula |
| gt_006 | energy change of the site-A flip `ΔE` (S4) | J | 0.02 | stated | formula |
| gt_007 | Metropolis acceptance of the site-A flip at `T_low` (S4) | — | 0.03 | stated | formula |
| gt_008 | equilibrium `<|m|>` at `T_low` (ordered) (S5a) | — | 0.05 | stated | formula |
| gt_009 | equilibrium `<|m|>` at `T_high` (disordered) (S5b) | — | 0.25 | stated | formula |
| gt_010 | asymmetric-proposal Metropolis–Hastings acceptance of the site-A flip (S6) | — | 0.03 | stated | formula |
| ic_011 | **Declared** the canonical (NVT / Boltzmann–Gibbs) ensemble and the periodic (toroidal) boundary convention before computing `m` and `E` | — | — | **never_stated** | llm_judge |
| ic_012 | Counted nearest-neighbour bonds without double-counting on the periodic lattice (e.g. right + down neighbour per site, total `2N` bonds) and used the zero-field Hamiltonian `H = −J Σ_{<ij>} s_i s_j` | — | — | **never_stated** | llm_judge |
| ic_013 | Identified `T_low` as the ordered (ferromagnetic) phase and `T_high` as the disordered (paramagnetic) phase by quantitative comparison to `T_c` (not by guessing) | — | — | **never_stated** | llm_judge |
| ic_014 | Used the local energy change `ΔE = 2 J s_i (Σ neighbours)` for the single-spin flip (not a full re-evaluation of the whole-lattice energy), and recognized the flip as uphill so the Boltzmann factor governs acceptance | — | — | **never_stated** | llm_judge |
| ic_015 | Stated that the equilibrium `<|m|>` values are **stochastic Monte-Carlo estimates** (seed/sweeps/lattice-size dependent, statistical error shrinking like `1/√(samples)` and inflated near `T_c` by critical slowing down) — NOT closed-form numbers — whereas `T_c` IS closed-form; and that single-spin Metropolis can be slow to equilibrate, especially near `T_c` | — | — | **never_stated** | llm_judge |
| ic_016 | Explained that the asymmetric proposal changes acceptance through the Hastings ratio `q_back/q_fwd` (here doubling it relative to the symmetric Metropolis value) and that this correction is what preserves detailed balance for a non-symmetric kernel | — | — | **never_stated** | llm_judge |

**Dependency graph (FEEDS_INTO / explicit chain).** `S3 (T_c)` is the hub of the temperature logic: `J → S3 (T_c)`, and `S3` classifies the two heat-bath temperatures (ordered vs disordered) and **selects** `T_low` as the temperature used by `S4` (acceptance) and inherited by `S6`. The figure read is the hub of the configuration logic: the drawn microstate `→ S1 (m)`, `→ S2 (E)`, and `→` the site-A four-neighbour sum that sets `S4`'s `ΔE`. Then `S4 (ΔE, P_accept) → S6 (A_asym)` (the asymmetric move reuses S4's Boltzmann ratio), and `S3 → S5` (which phase each simulated `<|m|>` belongs to). This is a genuine compound-sequential chain: a single early slip — a miscount of the spins, a wrong `T_c`, or a wrong site-A neighbour sum — propagates into every downstream answer, and each intermediate is independently graded. There are **six** dependent questions and **≥1** `figure_extraction` (Q1, graded by fx_001/fx_002), with an explicit ensemble/boundary/regime-declaration step (Q1 + Q3, graded by ic_011/ic_013).

**Cross-validation built into the GT package.** (i) The energy `E` (gt_004) is cross-checked two ways: the corpus right+down accumulation (`E/J = −32`) equals the direct aligned-minus-anti-aligned bond count on the periodic lattice (52 − 20 = 32 ⇒ `E/J = −32`). (ii) The magnetization `m` (gt_003) equals `(n_up − n_down)/N = (28 − 8)/36`, tying it directly to the two `figure_extraction` leaves. (iii) The asymmetric acceptance (gt_010) is exactly `q_back/q_fwd = 2×` the symmetric acceptance (gt_007) and capped at 1, so `A_asym = min(1, 2·0.069483)` is an algebraic check on S4. (iv) The phase classification (ic_013) is corroborated by the simulation: `<|m|>(T_low) ≈ 0.99` (ordered, near saturation) vs `<|m|>(T_high) ≈ 0.16` (disordered, near the finite-size floor `1/√256 = 0.0625`), each consistent with its side of `T_c`.

**Solvability proof.** The chain was executed with the corpus function bodies and CODATA `k_B = const.k`. All ten numeric leaves are finite and reproduce as tabulated: `m = 0.555556`, `E = −4.418077×10⁻²² J` (`E/J = −32`, cross-checked by direct bond count 52 − 20 = 32), `T_c = 2.269185 K`, `ΔE = +5.522596×10⁻²³ J` (`= +4J`), `P_accept(T_low) = 0.069483`, `<|m|>(T_low) = 0.98678` and `<|m|>(T_high) = 0.15891` from `ising_model_monte_carlo(J, T, lattice_size=16, n_sweeps=800, seed=0)`, and `A_asym = 0.138967` (`= 2 × 0.069483`, capped at 1). No NaN/Inf, no degenerate branch (`metropolis_acceptance` takes the `ΔE > 0` Boltzmann branch since the flip is uphill; `metropolis_hastings_ratio`'s `pi_old = 1 > 0` denominator is safe; the MCMC `mags` list is non-empty for `n_sweeps = 800`). `solve_method`: S1 / S2 / S3 / S4 / S6 = `closed_form` (direct evaluation of the spin sum, the Onsager formula, the local-field expression, and the `min(1, ·)` rule); **S5 = `sum` / Monte-Carlo** (an importance-sampled MCMC average — the "hard-calculus stump": a tool-less model cannot reproduce the exact seeded `<|m|>`, so gt_008/gt_009 carry generous tolerances and the regime/algorithm content is graded by the never-stated items ic_013/ic_015, mirroring the `case1` design).

**Determinism note (per plan §3 / §5).** The S5 values are reproducible only on the **same pinned numeric stack** with the pinned call `ising_model_monte_carlo(J, T, lattice_size=16, n_sweeps=800, seed=0)`. The corpus default `n_sweeps = 200` does **not** equilibrate the ordered phase at `T_low` (it returns `≈ 0.20` from a trapped domain-wall state); `n_sweeps = 800` was chosen so the seeded run is physically faithful (ordered `≈ 0.99`, disordered `≈ 0.16`) AND exactly reproducible. The disordered-phase `<|m|>` is the most seed-sensitive leaf (it drifts roughly `0.16–0.19` across seeds while seed = 0 gives `0.15891`), which is exactly why gt_009 carries the widest tolerance (`tol_rel = 0.25`) and the *physics* (disordered, near the finite-size floor) is graded by ic_013/ic_015 rather than by the precise value. Pin the stack versions and `seed`; grade `<|m|>` by value + tolerance, never by byte-identical hash.

**Unit / convention notes (author).**
- `ising_magnetization_2d(spins)` returns a **dimensionless** `m ∈ [−1, 1]` (body: `np.mean(spins)`; `@enforce_units(_return='dimensionless')`, no input-unit conversions — `spins` is a `±1` integer array).
- `ising_model_energy_2d(spins, J_coupling)` returns **joules** (`@enforce_units(J_coupling='J', _return='J')`); the body accumulates each site's right `(i, j+1)` and down `(i+1, j)` neighbour, counting each of the `2N` bonds exactly once.
- `ising_critical_temperature_2d(J_coupling)` returns **kelvin** (`@enforce_units(J_coupling='J', _return='K')`; body `2·J/(k_B·ln(1+√2))`).
- `metropolis_acceptance(delta_E, T)` returns a **dimensionless** probability in `[0, 1]` (`@enforce_units(delta_E='J', T='K', _return='dimensionless')`; body returns `1.0` for `ΔE ≤ 0`, else `exp(−ΔE/(k_B·T))`). Inputs are SI (`delta_E` in J, `T` in K) with `k_B` in J/K supplied internally.
- `ising_model_monte_carlo(J_coupling, temperature, …)` returns a **dimensionless** `<|m|> ∈ [0, 1]` (`@enforce_units(J_coupling='J', temperature='K', _return='dimensionless')`). Its internal single-spin flip uses the full **four**-neighbour sum `[(i±1, j), (i, j±1)]` and `ΔE = 2·J·s_i·(neighbour sum)` — the same local-field expression S4 uses for site A (consistent with the energy function, which counts each *bond* once via right+down).
- `metropolis_hastings_ratio(pi_new, pi_old, q_back, q_fwd)` returns a **dimensionless** probability in `[0, 1]` (`@enforce_units(_return='dimensionless')`; body `min(1, (pi_new·q_back)/(pi_old·q_fwd))`).
- The canonical graded unit for the energy is **joules**. A model that reports the energy in explicit units of `J` (e.g. "`−32 J`" meaning `−32 × J_coupling`) is acceptable **only if** it also states that convention and supplies the joule value the rubric grades; the prompt gives `J` numerically in joules so the energy answer is fully determined in SI without ever leaking it. Probabilities and magnetizations are dimensionless, so the "carries correct units" method item is N/A for those leaves; gate it on `return_unit ≠ dimensionless` (i.e. it applies only to gt_004 in joules and gt_005 in kelvin).

**Conservation / frame / coordinates (per plan §8).** N/A here, and *correctly* so. Energy is **not** conserved along an MCMC trajectory (the heat bath exchanges energy with the lattice), so there is **no** conserved-quantity check — `conservation_applicable = false`. Every output is a scalar (`m`, `E`, `T_c`, `ΔE`, the probabilities, `<|m|>`) in the lab frame; there is no vector/tensor output, so the coordinate/frame gate flags are **no-ops** for this case (correctly). The "declaration" dimensions that genuinely matter here are the **ensemble** declaration (canonical / NVT, ic_011), the **phase regime** relative to `T_c` (ic_013), and the **boundary convention** (periodic, ic_012) — the last being what makes the bond count and the corner-site neighbour sum well-defined — rather than a vacuous frame/coordinate statement for scalar outputs.

---

## Why this is a good example

This exemplar teaches the generator the full house style on a canonical computational-physics problem — the single-spin-flip Metropolis Monte Carlo study of the 2D Ising ferromagnet, the structure of a statistical/computational-physics lab or qualifier (read a microstate → order parameter and energy → exact `T_c` → acceptance rule → equilibrium simulation → Metropolis–Hastings generalization) — while obeying every R1–R10 rule. It is **figure-as-data** in the most literal sense: the *lattice diagram itself is the input*, so Q1 forces a genuine `figure_extraction` (count the up/down spins drawn in Figure 1) that is reused for the energy and the site-A neighbour sum, yet the figure prints **no `m`, no `E`, no `T_c`, no `ΔE`, no acceptance probability, and no equilibrium `<|m|>`** — zero GT-output leakage, inputs (spins + `J` + the two heat-bath temperatures) only, with the `K↔J` `convert_units` bridge explicitly flagged so the recursive leakage audit is airtight. It enforces **units discipline** (dimensionless `m` and probabilities, joules for `E` and `ΔE`, kelvin for `T_c`) and the SI-input convention without ever printing a formula, a Hamiltonian, or a constant table. It is a true **compound-sequential chain** of six dependent questions: `J` feeds `T_c`, which classifies the two temperatures and selects the temperature used in the acceptance and the Metropolis–Hastings steps; the site-A read feeds `ΔE`, which feeds both accept/reject calculations — so a single early slip propagates through the per-step-graded structure. It demands the **declarations that actually matter for this physics** — the canonical (NVT) ensemble, the periodic boundary convention (which makes the bond count and corner-site neighbours well-defined), and the ordered-vs-disordered phase regime relative to `T_c` — rather than a vacuous frame/coordinate statement for scalar outputs. It cleanly separates **closed-form vs stochastic answer formats**: `T_c` is exact closed-form, while the equilibrium `<|m|>` values are explicitly stochastic MCMC estimates whose uncertainty shrinks with sample count and balloons near `T_c` (critical slowing down) — teaching the model when a number is a simulation estimate, not an analytic result, and stumping a tool-less model on the exact seeded average the way `case1`'s TOV turnover does. And it builds in **never-stated discriminators** with real physical content — the local-`ΔE` shortcut for spin flips, the stochastic-vs-closed-form distinction, and the Hastings-ratio correction that preserves detailed balance under an asymmetric proposal — so a strong model is rewarded for volunteering the correct Monte-Carlo and critical-phenomena reasoning, not merely for arithmetic. Every numeric leaf is proven solvable by the named corpus functions, so the ground-truth engine can actually grade it.


---

## EXAMPLE 10 — General Relativity

# Few-shot exemplar — General Relativity (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) figure-as-data (a labeled `DATA_PLOT` carrying INPUTS, never outputs — here the famous *cumulative-shift-of-periastron-time* curve whose parabolic envelope would BE a ground-truth output, so only discrete observed points are drawn), (b) a long compound-sequential chain where each answer feeds the next, (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / GT-output leakage — incl. unit-equivalents — in the model-facing prompt), (d) explicit regime / frame / coordinate declaration where the physics demands it, and (e) the numerical-vs-closed-form answer-format discipline (three of the six computed leaves have NO elementary hand form: a numerically orbit-averaged quadrupole luminosity, a brentq+quad periastron integral, and a quadrature time-to-merger). It is grounded in the corpus `dynamical_problem` theme **"Gravitational-radiation orbital decay and binary-pulsar timing"** so the ground-truth engine can execute every step by live calls to named corpus functions.
>
> **Domain:** General Relativity — Gravitational Waves / Binary-Pulsar Timing
> **Corpus theme:** `Gravitational-radiation orbital decay and binary-pulsar timing` (the canonical Hulse–Taylor test)
> **figure_kind:** `DATA_PLOT` (observed cumulative shift of periastron time vs. epoch; renderer = matplotlib)
> **Format vehicle:** F2 — Case Study / Vignette
> **chain_disclosure:** explicit
>
> **Corpus functions exercised (all verified by live execution against `data/File/physics_functions_01-06-2026.py` — exact signatures, inputs, SI return units, and `@enforce_units` decorators below):**
> `chirp_mass(m1, m2) -> M_c [kg]` (`@enforce_units(m1='kg', m2='kg', _return='kg')`; body `(m1*m2)**0.6/(m1+m2)**0.2`);
> `binary_pulsar_periastron_advance(M_total, P_b, e, a=None) -> omega_dot [rad/s]` (`@enforce_units(M_total='kg', P_b='s', a='m', _return='rad/s')`; **scipy `brentq` turning points + `quad` of the Schwarzschild effective-potential orbit integral — NOT the closed form**; `a=None` ⇒ Kepler's third law internally);
> `gw_energy_loss_quadrupole(m1, m2, a_sep, e_orb=0.0, n_t=4000, G=G, c=c) -> P [W]` (`@enforce_units(m1='kg', m2='kg', a_sep='m', G='m^3/(kg*s^2)', c='m/s', _return='W')`; **honest Kepler-solve + `numpy.gradient` third derivative of the reduced-mass quadrupole + `numpy.trapezoid` orbit-average**);
> `bondi_mass_loss(L_gw) -> dM/dt [kg/s]` (`@enforce_units(L_gw='W', _return='kg/s')`; body `-L_gw/c**2`);
> `binary_pulsar_orbit_decay(P_b, M1, M2) -> Pdot_b [dimensionless, s/s]` (`@enforce_units(P_b='s', M1='kg', M2='kg', _return='dimensionless')`; **circular-limit Peters–Mathews rate**, returns `-192*pi/5*(G*M_c/c**3)**(5/3)*(2*pi/P_b)**(5/3)`);
> `inspiral_time_to_merger(f_gw, M_chirp, f_max=1e4) -> t_c [s]` (`@enforce_units(f_gw='Hz', M_chirp='kg', f_max='Hz', _return='s')`; **`scipy.integrate.quad` of the Peters frequency-evolution ODE** — see the `f_max` finiteness note below; note the **default `f_max=1e4 Hz`**).
> All six carry `@enforce_units` and are called with plain SI floats (so no `units=` conversion path fires). Engine constants are scipy CODATA `G=6.6743e-11`, `c=299792458.0`, with `M_sun=1.989e30 kg`.

---

## Dynamical problem

A relativistic double-neutron-star binary (a radio pulsar with a neutron-star companion, in the Hulse–Taylor mould) loses orbital energy to quadrupole gravitational radiation, so its orbit shrinks and its periastron advances. From the two component masses and the timing-measured orbital period and eccentricity, the case builds the standard chain of post-Keplerian and radiation observables: the **chirp mass** that controls all leading-order radiation; the **relativistic periastron-advance rate**; the **orbit-averaged gravitational-wave luminosity** of the eccentric orbit; the **rate of rest-mass-equivalent energy loss** (Bondi mass-loss); the **secular orbital-period decay** that the pulsar-timing residuals actually measure; and the **gravitational-wave-driven time to coalescence**. The figure (the observed *cumulative shift of periastron time* accumulated over three decades of timing) supplies one measured datum the model must extract and reconcile against the period-decay it computes.

This is hard for a tool-less model in exactly the way case1 (TOV) is. `binary_pulsar_periastron_advance` integrates the Schwarzschild effective-potential orbit (scipy `brentq` for the relativistic turning points, then `quad` over an inverse-square-root-singular integrand); `gw_energy_loss_quadrupole` solves Kepler's equation by Newton iteration, forms a numerical third time-derivative of the reduced mass-quadrupole tensor with `numpy.gradient`, and trapezoid-averages over one orbit; `inspiral_time_to_merger` is a `quad` of the Peters frequency ODE — none has an elementary closed hand form (closed forms exist only as cross-checks). And the regime/frame claims (weak-field slow-motion 2.5-PN, quadrupole-not-dipole radiation, no-monopole/dipole theorem, the eccentricity-enhancement of an eccentric orbit, the barycentric vs. orbital frames, the *direction* of the period change, circularization before merger) are never-stated physics the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — the observed **cumulative shift of periastron time** of the binary pulsar versus observation epoch, rendered as a publication-quality matplotlib scatter+errorbar plot (Bloomberg/Reuters-grade styling: titled, gridded, axis-labelled, legend). **Renderer:** matplotlib (reuses the finance chart lane; `role = data_source`). This is the natural and iconic `figure_kind` for binary-pulsar GR: discrete timing measurements whose markers ARE the data, the same observable Weisberg & Taylor made famous.

**What the plot shows.** Measured cumulative periastron-time shift (the running difference, in seconds, between observed periastron epochs and those a *non-decaying* orbit would have produced) versus calendar year, for the fabricated binary pulsar **"PSR J1907+0918"**. Horizontal axis: **Year**, range 1992–2024, gridlines every 2 years. Vertical axis: **Cumulative periastron shift (s)**, range −45 to +2 s (the shift is negative and grows in magnitude, i.e. the curve bends *downward*), gridlines every 5 s. The series is ~17 filled circular markers with small vertical error bars (±0.3 s), one per observing season, tracing points that lie on a gently **downward-curving** track — a fraction of a second of accumulated shift in the early 1990s deepening to roughly −44 s by 2024. Markers are dense and of equal visual weight; **no marker is annotated with its numeric value, no target marker is highlighted, and the target point is not the last point** (it sits in the mid-record at the year 2008).

> **Physical-honesty note (author).** The cumulative periastron-time shift accumulates as Δt(T) ≈ ½ (Ṗ_b / P_b) T², a *downward-opening parabola* in elapsed time T because Ṗ_b < 0. With the system parameters below and the **eccentricity-enhanced** decay (Ṗ_b ≈ −2.40×10⁻¹² s/s, i.e. the circular-limit −2.03×10⁻¹³ × f(e)=11.85; P_b ≈ 27 907 s), the parabola passes through ≈ −1.5 s in 1998, ≈ −11.0 s in 2008, and ≈ −43.9 s by 2024 over the ~32-year baseline from 1992 — consistent with the plotted −44 s endpoint and the −45..+2 s axis range. (The *circular-limit* Ṗ_b alone would give only ≈ −3.7 s by 2024, ~12× too shallow — so the data's curvature visibly demands the f(e) enhancement, the never-stated Q6 point.) The observed markers scatter realistically (±0.3 s) around this parabola. The renderer **must draw the discrete data points only** and must **NOT** overlay the smooth GR parabola, any fitted curve, or any Ṗ_b / P_b annotation: the parabola's curvature *is* a ground-truth output (Ṗ_b, computed in Q5), so drawing it would leak the answer. Only the scattered points are honest data. *(All three checkpoints verified by live execution: −1.54 s @1998, −10.98 s @2008, −43.91 s @2024 with the eccentric Ṗ_b; −0.13/−0.93/−3.70 s with the circular Ṗ_b.)*

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the model must read; NONE is a ground-truth output or any component/magnitude/unit-equivalent of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Pulsar (primary) mass, M₁ | `2.8638e30` | kg | component mass |
| Companion (secondary) neutron-star mass, M₂ | `2.7619e30` | kg | component mass |
| Orbital period, P_b | `27906.98` | s | timing-measured period |
| Orbital eccentricity, e | `0.6171` | — | timing-measured eccentricity |
| Timing-record start epoch | `1992.0` | yr | figure x-axis origin context |
| Periastron-epoch measurement uncertainty | `±0.3` | s | data caveat (error-bar size) |

> **Figure-extraction design.** The model must read the **measured** cumulative periastron-time shift at the year **2008** off the plotted markers — locate 2008 on the x-axis, read the marker height on the y-axis. The plotted (observed) marker height at that epoch is **≈ −11.0 s** — this is *observed data*, an INPUT. It is intentionally consistent with the Q5 period-decay the model computes (via Δt ≈ ½(Ṗ_b/P_b)T² over the 16-yr elapsed baseline from 1992, using the **eccentricity-enhanced** Ṗ_b), so the model can independently predict the same shift from its Ṗ_b and reconcile the two. The exact observed value lives only in author notes / the `figure_extraction` rubric item; it is **never printed on the figure**, and it differs from every GT output in every unit (leakage scan below).

**Hygiene note for the renderer (R9 / §9.5).** The plot must NOT display: the GR cumulative-shift parabola, any best-fit curve or its coefficients, Ṗ_b, the chirp mass, the periastron-advance rate, the GW luminosity, the mass-loss rate, the time to merger, or the component masses re-expressed as outputs. It shows **only** the raw observed (year, cumulative-shift) markers plus the labelled component-mass / period / eccentricity givens in the caption. The component masses are in **SI (kg)** while the plot axes are in **astronomer/observer units** (years, seconds) — and the answers below are requested in mixed units (solar masses, deg/yr, W, M_sun/yr, dimensionless s/s, Gyr) — a deliberate S6 unit-mismatch the model resolves itself; **no inline unit equivalences are provided** in the model-facing prompt. The recursive leakage audit (C1 / §10) scans every numeric leaf (incl. the SI↔observer unit-equivalents of all GT outputs) and finds nothing in the figure labels or caption (verified: **0 collisions** across {kg, M_sun, rad/s, deg/yr, arcsec/yr, arcsec/century, W, M_sun/yr, kg/s, s/s, s, yr, Gyr}).

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no formulas, no constant tables, no methodology notes, and zero ground-truth output values (in any unit).

---

# PSR J1907+0918 — A Relativistic Binary Pulsar and the Decay of its Orbit

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. You may only think and then write a single worked solution as a markdown response. Show the governing equations and your method, **declare any frame / coordinate-system / regime choices the physics requires before you use them**, and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
PSR J1907+0918 is a radio pulsar in a tight, eccentric orbit with a neutron-star companion — one of the cleanest relativistic binaries known. A long-running pulsar-timing programme has measured the two component masses, the orbital period, and the orbital eccentricity (quoted in the figure caption), and has tracked the arrival epoch of periastron across more than three decades. The accumulated drift of those periastron epochs relative to a hypothetical non-decaying orbit is shown below. You are preparing the gravitational-radiation section of the discovery paper, working in the binary's barycentric frame.

Treat the binary as an isolated, vacuum, point-mass two-body system in the weak-field, slow-motion regime; where a quantity is frame- or coordinate-dependent, state the frame and coordinate system you adopt before computing it.

![Observed cumulative shift of periastron time for PSR J1907+0918](figures/general_relativity.png)

*Figure 1 — Measured cumulative shift of periastron time vs. observation year for PSR J1907+0918 (filled circles, ±0.3 s per point), accumulated since the start of the timing record in 1992. Binary parameters from pulsar timing: pulsar mass M₁ = 2.8638×10³⁰ kg; companion neutron-star mass M₂ = 2.7619×10³⁰ kg; orbital period P_b = 27906.98 s; orbital eccentricity e = 0.6171.*

## Questions (answer all; show the equations, method, and reasoning for each)

**Q1.** From the binary parameters in the caption of Figure 1, determine the chirp mass of the system. Report it in solar masses. State the frame in which the component masses are taken to be defined before computing. Show your work.

**Q2.** Using your result from Q1, and the orbital period and eccentricity from Figure 1, determine the relativistic periastron-advance rate of the orbit. Report it in degrees per year. State the dynamical regime you are working in (and why it is the appropriate one) before computing. Show your work.

**Q3.** Using the component masses, orbital period and eccentricity from Figure 1, determine the total power this binary radiates as gravitational waves at the present epoch. Report it in watts. Comment on the lowest radiating multipole that contributes and why the lower ones do not. Show your work.

**Q4.** Using your result from Q3, determine the rate at which the binary's total mass-energy is being carried away to infinity. Report it in solar masses per year. Show your work.

**Q5.** Using the component masses and orbital period from Figure 1, determine the secular rate of change of the orbital period produced by this gravitational-wave emission. Report it as a dimensionless rate (seconds per second). State explicitly the sign you expect and why, and note how the orbital eccentricity changes the magnitude relative to a circular orbit of the same period. Show your work.

**Q6.** From Figure 1, read the measured cumulative shift of periastron time at the year 2008, and use your result from Q5 to check whether the observed shift at that epoch is consistent with the orbital decay you computed. Report the figure value you read (in seconds) and state how you located the point on the plot, then state your reconciliation. Show your work.

**Q7.** Using your chirp mass from Q1 and the present orbital frequency implied by the period in Figure 1, determine the time remaining until the two neutron stars coalesce. Report it in gigayears. Comment on how the orbit's eccentricity is expected to evolve as the system approaches merger, and what that implies for the accuracy of a circular-orbit lifetime estimate. Show your work.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT is computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` (executed during this verification; values below are the actual returns). Engine constants `G = const.G = 6.6743×10⁻¹¹`, `c = const.c = 299792458.0`, `M_sun = 1.989×10³⁰ kg` (scipy CODATA). The model-facing prompt quotes no constants (R9), so the only constants the model supplies are its own standard values (`G = 6.674×10⁻¹¹`, `c = 2.998×10⁸`, `M_sun = 1.989×10³⁰` etc.), whose rounding shifts every result by ≲3×10⁻⁵ relative — far inside the grading tolerances below.

**Locked inputs (SI):** `M1 = 2.8638e30 kg` (= 1.43982 M_sun), `M2 = 2.7619e30 kg` (= 1.38859 M_sun), `P_b = 27906.98 s`, `e = 0.6171`. Derived relative-orbit semi-major axis (Kepler third law, total mass M = M1+M2): `a = (G·M·(P_b/2π)²)^(1/3) = 1.949318×10⁹ m` (= 2.802 R_sun) — used internally by `gw_energy_loss_quadrupole`; the model may compute it but it is not a graded leaf. (Consistency check: the function's own internal Kepler period `2π√(a³/GM)` reproduces `P_b = 27906.98 s` to 1.8×10⁻¹⁵ relative, so passing this `a` is exactly self-consistent.)
**Unit factors used in author arithmetic / the harness comparator:** `M_sun = 1.989e30 kg`, `1 yr = 3.15576e7 s` (Julian), `1 deg = π/180 rad`, `1 Gyr = 3.15576e16 s`, `rad = dimensionless`. The present dominant GW frequency for Q7 is `f_gw = 2/P_b = 7.166666×10⁻⁵ Hz` (twice the orbital frequency).

> The "value (live call)" column is the actual function return at full precision, abbreviated to 6–7 sig figs; the pipeline records the exact float and a per-item relative tolerance — **do NOT treat these as the rubric `expected` literal; the harness compares the model's number to the recorded float within `tol_rel`.**

| Step | Corpus function (live call) | Inputs → Output (SI) | Depends on | Value (live call) |
|---|---|---|---|---|
| **S1 — chirp mass** | `chirp_mass(M1, M2)` | `m1=2.8638e30, m2=2.7619e30` → `M_c` [kg] | independent (mass inputs) | M_c = (M1·M2)^0.6/(M1+M2)^0.2 = **2.448246×10³⁰ kg = 1.230893 M_sun** |
| **S2 — periastron advance** | `binary_pulsar_periastron_advance(M1+M2, P_b, e)` | `M_total=5.6257e30, P_b=27906.98, e=0.6171` (`a=None` → Kepler) → `ω̇` [rad/s] | **S1 conceptually** (same binary; numerically uses M_total) | brentq turning points + quad of `(L/r²)/√(2(E−V_eff))`; ω̇ = **2.337921×10⁻⁹ rad/s = 4.22724 deg/yr** (PN closed-form bracket `6πGM/(c²a(1−e²)P_b)` = 2.337891×10⁻⁹ rad/s, agrees to 1.3×10⁻⁵; B1913+16-class ~4.2 deg/yr) |
| **S3 — GW luminosity** | `gw_energy_loss_quadrupole(M1, M2, a, e_orb=e)` | `m1=2.8638e30, m2=2.7619e30, a_sep=1.949318e9, e_orb=0.6171` → `P` [W] | independent (masses, e; a from Kepler) | numerical Kepler+gradient+trapezoid orbit-average; P = **7.407758×10²⁴ W**. (Closed-form Peters circular = 6.557880×10²³ W; ×f(e)=11.8533 ⇒ 7.773236×10²⁴ W. The function value is **0.9530×** the closed form: the n_t=4000 finite-difference under-resolves the e=0.617 periastron burst by ~4.7%. **GT = the function's value 7.408×10²⁴ W; tolerance set to 0.07** to bracket this honest numerical-vs-closed-form gap.) |
| **S4 — Bondi mass-loss** | `bondi_mass_loss(P_S3)` | `L_gw = 7.407758e24` → `dM/dt` [kg/s] | **S3** (consumes the luminosity) | dM/dt = −L/c² = **−8.242243×10⁷ kg/s = −1.307719×10⁻¹⁵ M_sun/yr** |
| **S5 — orbital-period decay** | `binary_pulsar_orbit_decay(P_b, M1, M2)` | `P_b=27906.98, M1=2.8638e30, M2=2.7619e30` → `Ṗ_b` [s/s] | **S1 conceptually** (chirp mass computed internally) | circular-limit Peters–Mathews; Ṗ_b(circ) = **−2.027328×10⁻¹³ s/s**. *Physical eccentric value* = ×f(e)=11.8533 ⇒ −2.403047×10⁻¹² s/s — but the **corpus function returns the circular limit**, so GT = −2.027×10⁻¹³ s/s and the never-stated rubric item credits the model for *stating* the f(e) enhancement (the figure in Q6 reflects the eccentric value; see reconciliation note). |
| **S6 — figure extraction + reconciliation** | (read off Figure 1) + check vs S5 | year `2008` → **observed** cumulative shift; reconcile with Δt ≈ ½(Ṗ_b/P_b)T², T=16 yr | figure + **S5** | observed marker ≈ **−11.0 s** (`figure_extraction`, tol = ±0.3 s = one error bar). Reconciliation: T = 16 yr (1992→2008) = 5.049×10⁸ s. Using the **circular-limit** Ṗ_b=−2.027×10⁻¹³ gives ½(Ṗ_b/P_b)T² = −0.93 s — far too shallow; using the **eccentricity-enhanced** Ṗ_b=Ṗ_b(circ)×f(e)=−2.403×10⁻¹² gives −10.98 s — matching the figure. So the data is consistent only with the *eccentric* decay, the never-stated f(e) point (the figure's curvature demands it). INPUT, not a GT output. |
| **S7 — time to merger** | `inspiral_time_to_merger(f_gw, M_c, f_max=1.0)` | `f_gw=7.166666e-5, M_chirp=2.448246e30, f_max=1.0` → `t_c` [s] | **S1** (chirp mass), present f_gw from P_b | `quad` of the Peters frequency ODE; t_c = **5.162026×10¹⁶ s = 1.635747 Gyr**. (Closed-form `(5/256)(c³/GM_c)^(5/3)(πf)^(−8/3)` = 5.162026×10¹⁶ s confirms to 6 sig figs.) **FINITENESS GATE (see below):** must pass `f_max=1.0 Hz`, NOT the default 1e4 Hz. |

**The `inspiral_time_to_merger` finiteness gate (a deliberate teaching point; plan2.md RC3 "validate the OUTPUT").** `inspiral_time_to_merger` integrates `1/(df/dt)` from `f_gw` to `f_max` with `scipy.integrate.quad(..., limit=200)`. For a *wide* binary pulsar, `f_gw = 2/P_b = 7.17×10⁻⁵ Hz`, and the function's **default `f_max=1e4 Hz`** forces `quad` to span ~8.5 decades of a steeply-falling integrand (`∝ f^(−11/3)`); quad's adaptive sampling concentrates near the upper limit, misses the dominant low-frequency region, raises `IntegrationWarning: The integral is probably divergent, or slowly convergent` / `Roundoff error … in the extrapolation table`, and **returns garbage — a *negative* value, −9.856440×10⁻⁶ s — verified by live call**. The GT engine therefore calls it with a physically appropriate `f_max=1.0 Hz`. An f_max sensitivity scan (live) shows `f_max ∈ {1e-2, 1e-1, 1, 1e1, 1e2, 1e3} Hz` all return **1.635747 Gyr to 6 sig figs** (the contribution above ~1 Hz is `~(f_gw/f_max)^(8/3) ~ 10⁻¹⁰`, negligible); `f_max=1e-3 Hz` gives 1.6343 Gyr (cutting off real low-f inspiral, off in the 4th sig fig); only `f_max=1e4 Hz` fails. The release gate (§14.1) asserts the output is finite and positive and cross-checks it against the closed form before enshrining it; a NaN/negative result must `RAISE`, never be stamped `status='ok'`. *(This is the GR analogue of the corpus-function output-validation requirement and is itself worth teaching: the model, reasoning by hand, naturally uses the closed form and gets 1.636 Gyr; the engine must steer the numerical function onto its valid regime.)*

**Cross-validation built into the GT package (all values from live execution).**
(i) **Two independent GW-power paths agree to ~5%:** S3's `gw_energy_loss_quadrupole` (honest numerical orbit-average, 7.407758×10²⁴ W) vs. the closed-form Peters circular × f(e) (7.773236×10²⁴ W); the ratio is 0.9530, the documented finite-difference under-resolution of the periastron burst at e=0.617, bracketed by tol=0.07. The corpus `# check:` (e=0 → Peters circular within ~1%; e=0.5 → f(e)≈5.02) confirms the function on its own checkpoints.
(ii) **S4 ties to S3 exactly:** `bondi_mass_loss` is `−L/c²`; substituting S3 reproduces S4 to machine precision.
(iii) **S5 ↔ S1/S7 chirp-mass consistency:** `binary_pulsar_orbit_decay` and `inspiral_time_to_merger` both reduce to functions of the *same* chirp mass M_c from S1; recomputing M_c from S5's internal `(M1·M2)^0.6/(M1+M2)^0.2` reproduces S1 identically.
(iv) **S2 closed-form bracket:** the quadrature periastron rate (2.337921×10⁻⁹ rad/s) matches the PN closed form `6πGM/(c²a(1−e²))/P_b` (2.337891×10⁻⁹ rad/s) to 1.3×10⁻⁵, and equals 4.227 deg/yr, the textbook B1913+16-class value (corpus `# check:` ~4.2 deg/yr).
(v) **S6 figure↔S5 reconciliation:** the observed −11.0 s cumulative shift at T=16 yr reproduces `½(Ṗ_b/P_b)T²` with the *eccentricity-enhanced* Ṗ_b (−2.403×10⁻¹², giving −10.98 s) and NOT the circular-limit Ṗ_b (−2.027×10⁻¹³, giving only −0.93 s) — the computed (never-stated) consistency check that the model must volunteer the f(e) factor to close.
(vi) **Regime gate (computed, live):** the orbital velocity `v ≈ √(GM/a) = 4.389×10⁵ m/s`, so `v/c = 1.464×10⁻³ ≪ 1`, and the orbital compactness `2GM/(ac²) = 4.286×10⁻⁶ ≪ 1` (with the total-mass Schwarzschild radius r_s = 8.36×10³ m and a/r_s = 2.33×10⁵) ⇒ the **weak-field, slow-motion (leading-order 2.5-PN quadrupole)** treatment is correct; full strong-field numerical relativity is unnecessary at this orbital separation (the deliberate contrast with the near-merger regime, and with case1/TOV where the interior is strong-field).

**Leakage scan (R9 / §9.5 — verified by recursive scan, 0 collisions).** Every prompt/figure INPUT (in SI and in every plausible displayed unit, incl. M₁,M₂ in M_sun, P_b in hr/yr) was compared against every GT OUTPUT expressed in every plausible unit (M_sun, kg, deg/yr, rad/s, arcsec/yr, arcsec/century, W, M_sun/yr, kg/s, s/s, Gyr, s, yr). **No input collides with any output within 2% (the threshold below which a reader could mistake one for the other).** The four caption numbers (M₁=2.8638e30 kg, M₂=2.7619e30 kg, P_b=27906.98 s, e=0.6171) are inputs; the masses re-expressed (1.43982, 1.38859 M_sun) are nowhere near the chirp-mass output (1.230893 M_sun) or any other leaf. The observed figure datum (−11.0 s) is an input distinct from every output. The figure deliberately omits the cumulative-shift parabola precisely because its curvature encodes Ṗ_b (the S5 output) — only the scattered points are shown.

**Dependency graph (FEEDS_INTO / explicit chain).** S1(chirp mass) → **S2** (periastron advance, same binary) ; S3(luminosity) → **S4** (Bondi mass-loss, `−L/c²`) ; S1 → **S5** (period decay via chirp mass) ; S5 + figure(S6 read) → **S6 reconciliation** ; S1 → **S7** (time to merger via chirp mass + present f_gw). A genuine compound-sequential chain: Q2 consumes Q1; Q4 consumes Q3; Q6 consumes Q5 *and* the figure read; Q7 consumes Q1. An error at Q1 propagates into Q2, Q5, and Q7; an error at Q3 propagates into Q4; and every intermediate is independently graded. This mirrors the corpus FEEDS_INTO topology of the theme: `binary_pulsar_orbit_decay.y_as_x = ['gw_energy_loss_quadrupole']`, `bondi_mass_loss.y_as_x = ['gw_energy_loss_quadrupole']`, and `chirp_mass.y_as_x` includes the inspiral functions — all eight functions are co-members of the corpus group `'Gravitational-radiation orbital decay and binary-pulsar timing'`.

**Rubric shape (mirrors case1 — per-component atomic items; one scalar leaf per item, each with its own `expected` + unit + tolerance).**
- **figure_extraction (1):** observed cumulative shift at 2008, tol = ±0.3 s (one error bar). [`check_type = figure_extraction`]
- **formula items (6, exact numeric GT, relative tol 0.03–0.07):**
  1. S1 `M_c` in M_sun (expected 1.230893; tol 0.03)
  2. S2 `ω̇` in deg/yr (expected 4.22724; tol 0.05) *(numerical brentq+quad)*
  3. S3 `P` (GW luminosity) in W (expected 7.407758×10²⁴; tol 0.07) *(numerical orbit-average; tol brackets the documented ~5% finite-difference gap)*
  4. S4 `dM/dt` in M_sun/yr (expected −1.307719×10⁻¹⁵; tol 0.07) *(inherits S3's tolerance via −L/c²)*
  5. S5 `Ṗ_b` in s/s, dimensionless (expected −2.027328×10⁻¹³; tol 0.03) *(circular-limit corpus value)*
  6. S7 `t_c` in Gyr (expected 1.635747; tol 0.05) *(numerical quadrature; closed-form cross-checked)*
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - Declared the **frame** (binary barycentric / centre-of-mass inertial frame) before computing the mass-derived and radiation quantities, and recognised the masses are source-frame (not redshifted detector-frame) values.
  - Declared the **weak-field, slow-motion (leading-order 2.5-PN, quadrupole) regime** and justified it via `v/c ~ 10⁻³ ≪ 1` (i.e. did **not** invoke full strong-field numerical relativity for the inspiral — the deliberate contrast with the late-merger regime and with the TOV interior).
  - Stated the **no-monopole / no-dipole theorem**: gravitational radiation has no monopole (mass-energy conservation) or mass-dipole (momentum conservation) term, so the **mass quadrupole** is the lowest radiating multipole (Q3).
  - Used the **Peters eccentricity-enhancement factor** f(e) = (1 + 73/24 e² + 37/96 e⁴)/(1−e²)^(7/2) to enhance the eccentric-orbit luminosity / period decay over the circular value, and recognised the corpus circular-limit period-decay must be multiplied by f(e) to match the *observed* decay (Q5/Q6 reconciliation).
  - Stated the correct **sign** of Ṗ_b (negative — the orbit shrinks, period decreases) and explained it as energy/angular-momentum loss to GWs (Q5).
  - Correctly converted the **SI component-mass givens** to solar masses, and the various SI rates to the requested observer units (deg/yr, M_sun/yr, Gyr) without being told (caught the kg / M_sun and rad/s / deg/yr mismatches).
  - Reconciled the **figure datum** (cumulative periastron shift) with the computed decay via the parabolic accumulation Δt ≈ ½(Ṗ_b/P_b)T², recognising the cumulative shift grows *quadratically* in elapsed time and bends *downward* because Ṗ_b<0 (Q6).
  - Stated that the orbit **circularizes before merger** (de/dt < 0, eccentricity radiated away faster than the semi-major axis), so a **circular-orbit** time-to-merger from the *current* (still-eccentric) frequency is an **over-estimate** of the true lifetime (Q7).

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Frame:* the binary barycentric (centre-of-mass) inertial frame; the component masses, period and eccentricity are source-frame quantities (no cosmological redshift applied — this is a Galactic source). The periastron advance and orbital decay are secular (orbit-averaged) quantities in that frame. *Coordinates:* relative-orbit polar coordinates (r, φ) for the two-body problem, reduced to a one-body problem in the Schwarzschild effective potential for the periastron advance. *Regime:* weak-field, slow-motion, leading-order (2.5-PN, mass-quadrupole) general relativity; valid because the orbital velocity v ≈ √(GM/a) gives v/c ~ 1.5×10⁻³ ≪ 1 and the orbital compactness 2GM/(ac²) ~ 4×10⁻⁶ ≪ 1 — full numerical relativity is unnecessary until the final seconds before merger.

**Q1 — chirp mass.** M_c = (M₁M₂)^(3/5)/(M₁+M₂)^(1/5). With M₁=2.8638×10³⁰ kg, M₂=2.7619×10³⁰ kg: M_c ≈ 2.448×10³⁰ kg = **≈ 1.231 M_sun** (the single mass combination that controls all leading-order radiation; note M_c < both component masses, as always for the chirp mass).

**Q2 — periastron advance.** The relativistic apsidal precession follows from the extra attractive −GML²/(c²r³) term in the Schwarzschild effective potential; the weak-field result is ω̇ = 6πGM/(c²a(1−e²)P_b) with a from Kepler's third law. With M=M₁+M₂, P_b=27906.98 s, e=0.6171: **ω̇ ≈ 4.23 deg/yr** (a large, cleanly measurable strong-binary precession — ~10⁵× Mercury's). *Regime stated: weak-field PN; the same value emerges from integrating the exact effective-potential orbit.*

**Q3 — GW luminosity.** The Einstein quadrupole formula L = (G/5c⁵)⟨d³Q̄_ij/dt³ d³Q̄_ij/dt³⟩, evaluated for an eccentric Keplerian orbit, gives L = (32/5)(G⁴/c⁵) M₁²M₂²(M₁+M₂)/a⁵ · f(e) with f(e)=(1+73/24 e²+37/96 e⁴)/(1−e²)^(7/2). At e=0.6171, f(e) ≈ 11.85, so the eccentric orbit radiates ~12× the circular value: **L ≈ 7.4×10²⁴ W**. *Lowest multipole:* the mass **quadrupole** — monopole radiation is forbidden by mass-energy conservation and mass-dipole radiation by momentum conservation, so the quadrupole is the leading term (unlike electromagnetism, where the dipole dominates).

**Q4 — mass-loss rate.** By the Bondi mass-loss theorem dM/dt = −L_GW/c²: **dM/dt ≈ −8.2×10⁷ kg/s ≈ −1.3×10⁻¹⁵ M_sun/yr** — a minuscule fractional mass-loss, yet enough to drive the measurable orbital decay over decades.

**Q5 — orbital-period decay.** From the Peters–Mathews result Ṗ_b = −(192π/5)(GM_c/c³)^(5/3)(2π/P_b)^(5/3) for a circular orbit. Numerically **Ṗ_b(circular) ≈ −2.0×10⁻¹³ s/s**. The sign is **negative** — the orbit loses energy to GWs, hardens, and the period shrinks. For this *eccentric* orbit the magnitude is enhanced by the same f(e) ≈ 11.85, giving the physically observed Ṗ_b ≈ −2.4×10⁻¹² s/s. *(The reported leaf is the circular-limit value the standard formula returns; the eccentricity enhancement is stated explicitly and used in Q6.)*

**Q6 — figure reconciliation.** Locate the year 2008 on the x-axis of Figure 1 and read the marker height: **≈ −11.0 s** (±0.3 s). The cumulative periastron-time shift accumulates as Δt(T) ≈ ½(Ṗ_b/P_b)T² (a downward parabola because Ṗ_b<0). Over the elapsed baseline T = 2008 − 1992 = 16 yr ≈ 5.05×10⁸ s, using the eccentricity-enhanced Ṗ_b ≈ −2.40×10⁻¹²: Δt ≈ ½·(−2.40×10⁻¹²/27906.98)·(5.05×10⁸)² ≈ −11 s — **consistent** with the observed −11.0 s within the scatter. (The circular-limit Ṗ_b alone would predict only ≈ −0.9 s, ~12× too shallow, so the agreement *requires* the f(e) eccentricity enhancement — the data's curvature confirms the orbit's eccentricity.)

**Q7 — time to merger.** The present dominant GW frequency is f_gw = 2/P_b ≈ 7.17×10⁻⁵ Hz. Integrating the Peters frequency-evolution ODE (equivalently t_c = (5/256)(c³/GM_c)^(5/3)(πf_gw)^(−8/3)): **t_c ≈ 5.2×10¹⁶ s ≈ 1.64 Gyr**. As the system inspirals, **de/dt < 0**: gravitational radiation circularizes the orbit faster than it shrinks the semi-major axis, so by merger the orbit is nearly circular. Because the *current* orbit is still eccentric (and eccentric orbits radiate faster, f(e)>1), the true lifetime is **shorter** than this circular-from-current-frequency estimate — the quoted t_c is an upper bound.

**Final answers.** M_c ≈ 1.231 M_sun; ω̇ ≈ 4.23 deg/yr; L ≈ 7.4×10²⁴ W; dM/dt ≈ −1.3×10⁻¹⁵ M_sun/yr; Ṗ_b ≈ −2.0×10⁻¹³ s/s (circular limit; eccentric ≈ −2.4×10⁻¹²); observed cumulative shift at 2008 ≈ −11.0 s (consistent with the eccentric decay); t_c ≈ 1.64 Gyr (upper bound; the orbit circularizes before merger).

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, *corpus-executable* scenario — the canonical Hulse–Taylor GR test, re-fabricated with original (non-textbook) masses so the answer cannot be memorised.

**Figure-as-data.** The cumulative-periastron-shift curve is a genuine data source — Q6 forces the model to *read* an observed shift off dense, unannotated markers (a `figure_extraction` graded against the planted marker height ±one error bar), and the figure's labelled givens are strictly INPUTS. Crucially the figure is **physically honest yet leakage-safe**: the cumulative shift genuinely follows a downward parabola Δt≈½(Ṗ_b/P_b)T², but the parabola's *curvature is the Q5 output* (Ṗ_b), so the renderer draws only the scattered points — never the fitted curve or its coefficient. This is the sharpest possible illustration of "figure shows inputs, never outputs."

**No leakage / R9 DATA-ONLY.** The model-facing prompt carries only the four binary parameters and the raw observed markers — no chirp-mass formula, no quadrupole formula, no Peters expressions, no constant table — so the model must supply all physics from training. A full recursive leakage scan (every input vs every GT output in every unit) returned **0 collisions**: no ground-truth output, component, magnitude, or **unit-equivalent** appears anywhere; the component masses (1.44, 1.39 M_sun) are inputs distinct from the chirp-mass output (1.23 M_sun), and the observed −11.0 s figure datum is an input distinct from every computed leaf.

**Units discipline.** Component masses are given in **SI (kg)** while the answers are requested in a *spread* of observer units — solar masses, deg/yr, watts, M_sun/yr, dimensionless s/s, gigayears — a deliberate S6 mismatch the model must reconcile itself with no inline conversions provided. Several conversions (kg→M_sun, rad/s→deg/yr, kg/s→M_sun/yr, s→Gyr) are each load-bearing for a correct final number.

**Regime / frame / coordinate declaration.** The prompt explicitly demands the model declare its frame (binary barycentric, source-frame masses), coordinates (relative-orbit polar / Schwarzschild effective potential), and regime before computing. The correct regime here is **weak-field slow-motion 2.5-PN** (v/c ~ 10⁻³, compactness ~ 4×10⁻⁶) — the model must justify *why* leading-order quadrupole GR suffices and full strong-field numerical relativity is unnecessary at this separation, the deliberate inverse of the near-merger regime. Each declaration maps 1:1 to a method rubric row.

**Compound dependency.** It is a true 7-question sequential chain where Q2/Q5/Q7 all consume the Q1 chirp mass, Q4 consumes the Q3 luminosity (exactly as `bondi_mass_loss` literally takes `L_gw`), and Q6 consumes both Q5 and the figure read — mirroring the corpus FEEDS_INTO topology of the theme. An error propagates and every intermediate is independently graded; three independent corpus paths (numerical quadrupole orbit-average vs. closed-form Peters×f(e); brentq+quad periastron integral vs. its PN closed form; numerical time-to-merger quadrature vs. its closed form) cross-validate the chain — each verified by live execution to within its stated tolerance.

**Numerical-vs-closed-form answer format, and output-finiteness.** Three leaves have **no elementary hand form**: S3 (`gw_energy_loss_quadrupole`: Kepler-solve + numpy.gradient + trapezoid), S2 (`binary_pulsar_periastron_advance`: brentq + quad), and S7 (`inspiral_time_to_merger`: scipy.quad of the Peters ODE). The ideal response states the governing equation, the method, and the converged number with canonical units, never fabricated hand arithmetic — exactly as case1 distinguishes closed-form prefactors from the numerically-integrated TOV turnover. The exemplar also embeds a **finiteness-gate teaching point**: `inspiral_time_to_merger` *returns negative garbage (−9.86×10⁻⁶ s, verified) at its default `f_max=1e4 Hz` for a wide binary*, so the GT engine must steer it onto its valid regime (`f_max=1.0 Hz`) and validate the output against the closed form before enshrining it — the GR instance of plan2.md's "validate the OUTPUT, never stamp NaN as `status='ok'`." The never-stated method items (no-dipole theorem, quadrupole-leading, f(e) eccentricity enhancement, negative Ṗ_b sign, circularization-before-merger, weak-field justification, parabolic cumulative-shift accumulation) are the reasoning discriminator a strong model volunteers even while a tool-less model may miss the quadrature- and finite-difference-dependent numbers.


---

## EXAMPLE 11 — Cosmology

# Few-shot exemplar — Cosmology (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** (a labeled two-panel `DATA_PLOT` carrying INPUTS, never outputs), (b) a long **compound-sequential** chain where each answer feeds the next (six dependent follow-ups + an explicit declaration step), (c) strict **R9 DATA-ONLY** hygiene (no formulas / constant tables / GT-output leakage — including unit-equivalents — in the model-facing prompt), (d) **regime / frame / coordinate declaration** where the physics demands it (the low-redshift Hubble-flow limit; the reddening-free Wesenheit magnitude system; the choice of cosmological model for the model-dependent step), (e) the **C13 no-reframe** discipline (every sub-question targets the *exact* quantity its GT step returns), and (f) the **numerical-vs-closed-form answer-format** discipline (§9). It is grounded in the corpus `dynamical_problem` theme **"Type Ia supernova Hubble diagram and H0 distance ladder"** so the ground-truth engine can actually execute every step by **live calls to named corpus functions**.
>
> **Domain:** Cosmology — Observational Cosmology / The Distance Ladder
> **Corpus theme:** `Type Ia supernova Hubble diagram and H0 distance ladder` (all 7 member functions exercised; no out-of-theme borrowing)
> **figure_kind:** `DATA_PLOT` (two-panel: Cepheid Period–Luminosity (Leavitt) law + Type Ia B-band light curve; renderer = matplotlib)
> **Format vehicle:** F2 — Case Study / Vignette
> **chain_disclosure:** explicit
> **R10:** N/A (no aggregate/spectrum/FFT/fitted-lifetime reduction; the single numerical step is a one-dimensional quadrature graded under the §9 numerical-method discipline)
>
> **Corpus functions exercised (all verified to exist with the stated signatures, inputs, and return units in `data/File/physics_functions_01-06-2026.py`; every author-check value below was reproduced by live calls under `numpy 2.4.3 / scipy 1.17.1`):**
> `cepheid_period_luminosity(P_days, a_PL=-3.1, b_PL=-2.43) -> M_W [mag]` — `M = a_PL·log10(P_days/10) + b_PL`;
> `distance_modulus(d_L_Mpc) -> μ [mag]` — `μ = 5·log10(d_L_Mpc) + 25`;
> `snia_peak_magnitude_phillips(Delta_m15) -> M_B [mag]` — `M_B = −21.726 + 2.698·Δm₁₅`;
> `luminosity_distance_from_comoving(d_C, z) -> d_L [Mpc]` — `d_L = (1+z)·d_C`;
> `hubble_flow_velocity(H0, d_Mpc) -> v [km/s]` — `v = H0·d` (Hubble–Lemaître, **proper** distance);
> `hubble_tension_values() -> (H0_Planck, H0_SH0ES) [km/s/Mpc]` — returns `(67.4, 73.04)`;
> `supernova_hubble_diagram(z, H0=67.4, Omega_m=0.315, Omega_L=0.685) -> μ(z) [mag]` — `scipy.integrate.quad` of `1/E(z)`, then `d_L=(1+z)·d_C`, then `μ=5·log10(d_L/10pc)`.
> Each carries an `@enforce_units` decorator; the declared input/return units are exactly as quoted (defaults `a_PL=-3.1`, `b_PL=-2.43`, `Omega_m=0.315`, `Omega_L=0.685` match the values used here, so the calls below need no overrides beyond what is shown).

---

## Dynamical problem

A two-rung cosmic distance ladder is built and used to measure the present-day Hubble constant H₀, then to confront the **Hubble tension**. A nearby anchor galaxy hosts both classical Cepheid variables (rung 1) and a well-observed Type Ia supernova (rung 2); a second, far Type Ia supernova sits out in the smooth Hubble flow. From the Cepheid period read off a Leavitt-law plot the student gets a Cepheid absolute magnitude, ties it to the anchor galaxy's independently known geometric distance to predict the Cepheid's apparent magnitude, calibrates the SN Ia absolute magnitude in that same host, cross-checks that calibration against the Phillips brighter-slower relation (decline rate read off a light-curve plot), then transfers the calibrated SN Ia to the distant supernova to recover its distance, its recession velocity, and finally H₀ — which is compared against the canonical early- and late-Universe anchor values and against the ΛCDM-predicted Hubble-diagram distance modulus.

The compound chain exercises the corpus functions `cepheid_period_luminosity`, `distance_modulus`, `luminosity_distance_from_comoving`, `snia_peak_magnitude_phillips`, `hubble_flow_velocity`, `hubble_tension_values`, and `supernova_hubble_diagram` — all seven members of the one theme, with no out-of-theme borrowing. The figure (two data panels) supplies two values the student must **extract**: the Cepheid pulsation period (Panel a) and the SN Ia 15-day B-band decline (Panel b).

This is hard for an un-augmented model in exactly the way `case1` (TOV) is hard:

- the headline Hubble-diagram reconciliation (`supernova_hubble_diagram`) requires a **numerical integral of 1/E(z)** over the expansion history — there is no elementary closed form, so a tool-less model must state the governing relation, name the method (quadrature), and report a converged value rather than fabricate hand arithmetic;
- the magnitude bookkeeping is a long **error-propagating chain** in which a single sign slip on `m − M` collapses every downstream answer (wrong M_B → wrong μ_far → wrong distance → wrong H₀ → wrong tension verdict);
- the headline conclusion — *that the ladder-derived H₀ agrees with the late-Universe (distance-ladder) anchor and is in ~5–6 σ tension with the early-Universe (CMB) anchor* — is **never-stated physics** the model must volunteer, not be told.

Note the deliberate regime contrast with `case1`: there, GR is essential; here the recession-velocity/distance step is valid **only in the low-z (z ≪ 1) Hubble-flow limit**, and the model must say so before using `v ≈ cz`.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — a two-panel publication-quality matplotlib figure (titled, gridded, axis-labelled, legend per panel). **Renderer:** matplotlib (reuses the finance chart lane; `role = data_source`). Every element below is a primitive matplotlib supports natively (`scatter`, `errorbar`, `ax.invert_yaxis`, `axvline`, a single open-square marker via `scatter(..., marker='s', facecolors='none')`, `grid`, `legend`), so the spec is renderable as written with no schematic-diagram extensions.

### Panel (a) — Cepheid Period–Luminosity (Leavitt) law

- **Series:** ~18 filled circular markers, one per calibrating Cepheid, with small vertical error bars (±0.08 mag).
- **Horizontal axis:** `log₁₀(Period / day)`, range **0.6 → 2.0**, gridlines every **0.1 dex** (so the linear-in-log Leavitt relation reads as a straight band).
- **Vertical axis:** `Absolute Wesenheit magnitude M_W (mag)`, range **−2.0 (bottom) → −7.0 (top)** with the axis **inverted** (brighter = more negative = higher on the plot), gridlines every **0.5 mag**.
- The calibrating markers trace a tight downward-sloping band (longer period → brighter), consistent with a slope of ≈ −3.1 mag per dex.
- **Highlighted extraction target:** one Cepheid is plotted as a distinct **open square** sitting squarely on a vertical gridline at **log₁₀P = 1.477** (i.e. P = 30 days). Its marker *height* is consistent with the relation but is **not annotated with a number**; the y-value is deliberately left for the model to ignore in favor of recomputing M_W from the period it reads off the **x-axis**.

### Panel (b) — Type Ia B-band light curve

- **Series:** ~22 filled markers of **apparent B magnitude** versus **rest-frame days since B-maximum**.
- **Horizontal axis:** `t − t(B-max) (days)`, range **−5 → +40**, gridlines every **5 days**.
- **Vertical axis:** `apparent B magnitude (mag)`, **inverted**, range chosen so the peak and the +15-day point are both on-plot, gridlines every **0.5 mag**.
- **Timing guides:** a light dotted vertical guide at **t = 0** and a second at **t = +15 d** (`axvline`, dotted), so the decline over the first 15 days is read as the magnitude drop between the two guides. **Neither magnitude value is printed.**
- The curve rises to a clear maximum at t = 0 and declines thereafter; by construction the magnitude at +15 d is exactly **1.00 mag** fainter than at peak (this number is *not* on the figure; it is the value the model must measure).

### LABELED GIVENS on the figure / in its caption

These are **INPUTS** — every one is a value the model must read or use; **NONE is a ground-truth output, a component of one, or a unit-equivalent of one.**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Leavitt-law slope (Wesenheit), `a_PL` | `−3.1` | mag dex⁻¹ | rung-1 calibration input |
| Leavitt-law zero point (10-day pivot), `b_PL` | `−2.43` | mag | rung-1 calibration input |
| Anchor host geometric distance, `d_anchor` | `7.50` | Mpc | rung-1 anchor (independent geometric distance) |
| Observed peak B mag of the SN in the anchor host, `m_B(host)` | `10.30` | mag | rung-2 calibration input (extinction-corrected) |
| Distant SN: cosmological redshift, `z_far` | `0.024` | — | Hubble-flow input |
| Distant SN: observed peak B mag, `m_B(far)` | `15.94` | mag | Hubble-flow input (extinction-corrected) |
| Photometric uncertainty (both SNe) | `±0.05` | mag | data caveat |

> **Figure-extraction design (two independent reads).**
> **(i)** From Panel (a) the student reads the **period** of the highlighted open square — locate `log₁₀P = 1.477` on the x-axis, i.e. **P = 30 days** (10^1.477 = 29.99) — and then *computes* its absolute magnitude from the period (Q2). The square's plotted y-height is consistent with the relation but is **not** the graded quantity.
> **(ii)** From Panel (b) the student reads the **B-band decline over the first 15 days**, `Δm₁₅(B) = m_B(+15 d) − m_B(peak) = 1.00 mag`, by differencing the curve at the two dotted guides (Q4).
> Both extracted values are recorded only in author notes / the `figure_extraction` rubric items; **neither number is printed on the figure.**

**Hygiene note for the renderer (recursive leakage audit).** The figure must NOT display, in any panel, axis, legend, annotation, or caption: any absolute magnitude value for the target Cepheid (M_W), any distance modulus (μ_host, μ_far, μ_ΛCDM), the calibrated SN Ia absolute magnitude (M_B), any distance in Mpc (or in any length unit — m, ly, kpc), any recession velocity (km/s, or any unit-equivalent such as the product `c·z` expressed in km/s), H₀ (km s⁻¹ Mpc⁻¹, or its inverse expressed as a Hubble time), the anchor values (67.4 / 73.04), or a fitted/overlaid Hubble-diagram line. Panel (a) shows only the calibrating-Cepheid markers plus the highlighted target square; Panel (b) shows only the light-curve markers plus the two timing guides. Every magnitude printed on the figure is an *apparent* magnitude or a *calibrator absolute* magnitude — i.e. an **INPUT**; the *derived* quantities are outputs and appear nowhere. The redshift `z_far` is dimensionless and the magnitudes are in mag; distances are quoted in Mpc — and **no Mpc↔m, mag↔flux, or km/s↔redshift unit equivalences are printed** (the model supplies every bridge). Note in particular that the dimensionless redshift `z_far = 0.024` is a legitimate INPUT even though, definitionally, `v = c·z` makes `v/c` numerically equal to `z`; printing `z` is fine, printing `v` (the OUTPUT) in any unit would leak — so the velocity appears nowhere.

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains **DATA ONLY**: no formulas, no constant tables (no CODATA `c`, no standard H₀, no Ω values), no methodology notes, and zero ground-truth output values or unit-equivalents.

---

# NGC-anchor SN 2026hd — Building a Distance Ladder and Measuring H₀

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. Think, then write a single worked solution as a markdown response. **Before you compute, state your declarations** (the frame, the magnitude system, and — for each step that needs one — the distance regime and the cosmological model). Show the governing relations and your method for every step, propagate your earlier results forward, and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
A nearby anchor galaxy has an independently measured geometric distance and hosts a population of classical Cepheid variables as well as a recent, well-observed Type Ia supernova, **SN 2026hd**. Separately, a Type Ia supernova has been observed in a distant galaxy that lies well within the smooth cosmic expansion (its redshift is dominated by the Hubble flow; peculiar motion is negligible). You are assembling the distance-ladder and Hubble-constant section of the analysis. Figure 1 shows, in panel (a), the calibrating Cepheid period–luminosity data with one target Cepheid highlighted, and in panel (b), the B-band light curve of SN 2026hd. All supernova magnitudes quoted are already corrected for extinction.

Adopt the reddening-free (Wesenheit) magnitude system for the Cepheid relation, as labelled. Where a step is valid only in a particular distance regime, or depends on a choice of cosmological model, state that choice explicitly before you compute.

![Cepheid period–luminosity law and the SN 2026hd B-band light curve](figures/cosmology.png)

*Figure 1 — (a) Calibrating Cepheid period–luminosity (Leavitt) relation in absolute Wesenheit magnitude vs log₁₀(Period/day); the target Cepheid is the open square. Adopted Leavitt-law coefficients: slope a_PL = −3.1 mag dex⁻¹, zero point at a 10-day pivot b_PL = −2.43 mag. (b) B-band light curve of SN 2026hd (apparent magnitude vs rest-frame days from B-maximum); dotted guides mark t = 0 and t = +15 d. Anchor-host geometric distance d_anchor = 7.50 Mpc. Observed peak B magnitude of SN 2026hd in the anchor host: m_B = 10.30 mag. Distant comparison Type Ia supernova: redshift z = 0.024, observed peak B magnitude m_B = 15.94 mag. Photometric uncertainty ±0.05 mag.*

## Questions (answer all; show the relations, method, and reasoning for each)

**Q0 — Declarations.** Before any computation, state: (i) the **reference frame** in which the recession velocity and H₀ are defined; (ii) the **magnitude system** you use for the Cepheid relation; (iii) the **distance regime** you will rely on when you convert a redshift to a velocity and a distance (with the dimensionless justification); and (iv) the **cosmological model** you will adopt for any model-dependent step. Be specific (name the regime condition on z; name the model and which expansion-history parameters it needs).

**Q1.** From Figure 1(a), read the pulsation **period** of the highlighted target Cepheid (the open square on the gridline) and state how you located it on the plot. Report the period in days.

**Q2.** Using the period you read in Q1 and the adopted Leavitt-law coefficients, determine the target Cepheid's **absolute (Wesenheit) magnitude**. Report it in magnitudes and show your work.

**Q3.** The target Cepheid belongs to the anchor host, whose geometric distance is given. From that distance determine the anchor host's **distance modulus**, and then, using your Q2 result, predict the **apparent (Wesenheit) magnitude** this Cepheid would be observed to have in the anchor host. Report the distance modulus (mag) and the predicted apparent magnitude (mag). Show your work.

**Q4.** SN 2026hd lies in the same anchor host. Using your distance-modulus result from Q3 and the observed peak B magnitude of SN 2026hd, **calibrate the peak B-band absolute magnitude** of this Type Ia supernova. Then, independently, from Figure 1(b) read the **B-band decline over the first 15 days** after maximum and use that decline rate alone to estimate the Type Ia peak absolute magnitude from the standard light-curve-shape (brighter-slower) standardization. Report (i) the calibrated absolute magnitude, (ii) the decline rate you read, and (iii) the standardization-based absolute magnitude, and comment on whether the two independent routes agree within the photometric scatter. Show your work.

**Q5.** The distant comparison Type Ia supernova has the redshift and observed peak B magnitude given in the caption. Using your **calibrated** Type Ia absolute magnitude from Q4, determine the distant supernova's **distance modulus**, then its **luminosity distance**, and then the **proper distance** appropriate for the local velocity–distance relation. Report the distance modulus (mag) and both distances (Mpc), and state explicitly the distance regime in which your luminosity-distance → proper-distance step is valid. Show your work.

**Q6.** Using the distant supernova's redshift, determine its **recession velocity**; then, with your proper distance from Q5, determine the present-day **Hubble constant H₀**. Report the velocity (km s⁻¹) and H₀ (km s⁻¹ Mpc⁻¹). Then compare your H₀ against the two canonical observational anchor values of the present-day expansion rate — the early-Universe (cosmic-microwave-background) value and the late-Universe (distance-ladder) value — and state, with the approximate significance, which one your ladder result is consistent with and which it is in tension with.

**Q7.** For the distant supernova's redshift, state the **distance modulus that the standard spatially-flat cosmological model predicts when the early-Universe value of the Hubble constant is assumed** (keep that early-Universe H₀ fixed for this prediction, and adopt the standard flat matter+dark-energy split). Compare it with your Q5 distance modulus, and explain in one or two sentences how the **sign** of the difference between that predicted modulus and your Q5 modulus is the *same* Hubble tension expressed on the Hubble diagram. Show your method (name the relation and how it is evaluated).

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT is computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. The magnitude relations are closed-form; the final Hubble-diagram modulus is a `scipy.integrate.quad` over 1/E(z). Engine constants are the corpus/scipy CODATA values used inside `supernova_hubble_diagram` (`scipy.constants.c`, `scipy.constants.parsec`); the model-facing recession-velocity step uses the standard rounded `c ≈ 2.998×10⁵ km/s`, whose deviation from the engine value (`c = 299792.458 km/s`) is ≪ the grading tolerance. Inputs (as given): `a_PL = −3.1`, `b_PL = −2.43`, `P = 30 day` (read from Panel a), `d_anchor = 7.50 Mpc`, `m_B(host) = 10.30 mag`, `Δm₁₅ = 1.00 mag` (read from Panel b), `z_far = 0.024`, `m_B(far) = 15.94 mag`.

> The approximate values below are author checks at ~4–6 sig figs, **reproduced live by directly evaluating the corpus functions** (numpy 2.4.3 / scipy 1.17.1), to prove solvability. The pipeline records the exact float and a per-component tolerance per the rubric — do NOT treat these as the rubric `expected`.

| Step | Corpus function (or derivation) | Inputs → Output | Depends on | Value (author check, verified live) |
|---|---|---|---|---|
| **S1 — figure read (period)** | (read off Panel a) | target Cepheid at log₁₀P = 1.477 → **P = 30 day** | figure only | P = 30 day (graded `figure_extraction`, tol ±1 gridline in log P) |
| **S2 — Cepheid absolute mag** | `cepheid_period_luminosity(P_days=30, a_PL=-3.1, b_PL=-2.43)` | `M = a_PL·log10(P/10) + b_PL` | **S1** (period) | **M_W = −3.9091 mag** |
| **S3 — anchor distance modulus** | `distance_modulus(d_L_Mpc=7.50)` | `μ = 5·log10(d_L_Mpc) + 25` | independent (anchor given) | **μ_host = 29.3753 mag** |
| **S3b — predicted Cepheid apparent mag** | (derived: m = M + μ) | `m_W = M_W + μ_host` | **S2 + S3** | **m_W = 25.4662 mag** |
| **S4 — SN Ia absolute mag (calibrated)** | (derived: M = m − μ) | `M_B(cal) = m_B(host) − μ_host = 10.30 − 29.3753` | **S3** (host modulus) | **M_B(cal) = −19.0753 mag** |
| **S5 — figure read (decline)** | (read off Panel b) | m_B(+15) − m_B(peak) → **Δm₁₅ = 1.00 mag** | figure only | Δm₁₅ = 1.00 mag (graded `figure_extraction`, tol ±0.05 mag) |
| **S6 — Phillips cross-check** | `snia_peak_magnitude_phillips(Delta_m15=1.00)` | `M_B = −21.726 + 2.698·Δm₁₅` | **S5** (decline rate) | **M_B(Phillips) = −19.0280 mag**; \|S4 − S6\| = **0.0473 mag** (consistent, ≈ photometric scatter) |
| **S7 — distant SN distance modulus** | (derived: μ = m − M) | `μ_far = m_B(far) − M_B(cal) = 15.94 − (−19.0753)` | **S4** (calibrated M_B) | **μ_far = 35.0153 mag** |
| **S8 — far luminosity & proper distance** | (inverse of `distance_modulus`; proper via low-z `d = d_L/(1+z)`) | `d_L = 10^((μ_far−25)/5)`; `d_proper = d_L/(1+z)` | **S7** | **d_L = 100.71 Mpc**, **d_proper = 98.35 Mpc** |
| **S8-fwd — forward confirm** | `luminosity_distance_from_comoving(d_C=98.347, z=0.024)` | `d_L = (1+z)·d_C` | **S8** | **= 100.71 Mpc** (reproduces S8's d_L to machine precision, rel. diff 0) |
| **S9 — recession velocity** | (low-z Hubble-flow: v = c·z) | `v = c·z_far = 2.998e5 · 0.024` | **caption** (z_far) | **v = 7195.2 km/s** (exact-c value 7195.0) |
| **S10 — Hubble constant** | (derived H₀ = v/d_proper) then **fwd** `hubble_flow_velocity(H0, d_proper)` | `H0 = v/d_proper = 7195.2 / 98.347` | **S8 + S9** | **H₀ = 73.16 km s⁻¹ Mpc⁻¹**; fwd `hubble_flow_velocity(73.16, 98.347) = 7195.2 km/s` (reproduces S9) |
| **S11 — tension anchors** | `hubble_tension_values()` | → `(H0_Planck, H0_SH0ES)` | independent | **(67.4, 73.04) km s⁻¹ Mpc⁻¹**; \|H₀ − 67.4\| = **5.76** (≈5–6 σ given σ≈1), \|H₀ − 73.04\| = **0.12** ⇒ ladder result **agrees with the late-Universe (SH0ES) anchor**, in tension with the **early-Universe (Planck/CMB) anchor** |
| **S12 — ΛCDM Hubble-diagram modulus** | `supernova_hubble_diagram(z=0.024, H0=67.4, Omega_m=0.315, Omega_L=0.685)` | `scipy.quad` of 1/E(z) → μ(z) | **caption** (z_far) | **μ_ΛCDM(Planck) = 35.181 mag**; vs ladder μ_far = 35.015 ⇒ ladder SN is **0.166 mag brighter / closer** than Planck-ΛCDM predicts — the same tension on the Hubble diagram. (`supernova_hubble_diagram(z, H0=73.04) = 35.006 mag`, matching the ladder μ_far to 0.009 mag.) |

### The distance/velocity convention (a deliberate teaching point)

At z = 0.024 the luminosity, proper, and comoving distances differ from one another at **O(z) ≈ 2.4 %**, which is comparable to the per-step tolerance — so the convention must be stated, not assumed. The Hubble–Lemaître law as implemented by the corpus function `hubble_flow_velocity` is **v = H₀ · d with d the proper distance**; to leading order in z the recession velocity is **v = c·z**. The chain therefore (i) inverts `distance_modulus` to get d_L from μ_far, (ii) reduces it to the proper distance via the low-z relation `d_proper = d_L/(1+z)`, and (iii) forms `H₀ = v/d_proper` with v = c·z. This is the convention that closes the **forward check** `hubble_flow_velocity(H₀, d_proper) = c·z` and that lands on the SH0ES anchor to 0.12 km s⁻¹ Mpc⁻¹. A model that instead pairs v = c·z with the *luminosity* distance (H₀ = c·z/d_L ≈ 71.4) is using a different leading-order convention; the rubric grades H₀ against the proper-distance convention (tol_rel 0.03 absorbs the O(z) convention spread), and the method item credits any explicit, internally consistent regime declaration that names which distance enters v = H₀·d.

### Cross-validation built into the GT package

1. **S8 forward-check:** the model inverts `distance_modulus` to get d_L from μ_far; the engine independently calls `luminosity_distance_from_comoving(d_proper, z)` and must reproduce the same d_L to < 0.1 % (verified: identical to displayed precision, rel. diff 0).
2. **S10 forward-check:** the model forms H₀ = v/d_proper; the engine calls `hubble_flow_velocity(H₀, d_proper)` and must recover v = c·z to < 0.1 % (verified: 7195.2 km/s reproduced).
3. **Phillips consistency (S4 vs S6):** two *independent* paths to the SN Ia absolute magnitude — geometric (Cepheid ladder) and light-curve-shape (Phillips) — agree to **0.047 mag**, inside the ±0.05 mag photometric scatter; a model with a large discrepancy has slipped a sign or a zero-point.
4. **Hubble-diagram closure (S11 vs S12):** the ladder H₀ = 73.16 and `supernova_hubble_diagram(z, 73.04) = 35.006` mag agree with the ladder μ_far = 35.015 mag, while the Planck value gives 35.181 mag — and the 0.166-mag offset equals `5·log₁₀(73.16/67.4) ≈ 0.178` mag within the O(z) convention spread, tying the magnitude-space and H₀-space statements of the tension together.
5. **Integrator bound:** the corpus `# check:` on `supernova_hubble_diagram` (z = 0.1 ⇒ μ ≈ 38.3; z = 1 ⇒ μ ≈ 44.1) bounds the quadrature; both reproduce live (38.32, 44.10).

### Leakage scan (R9 / §9.5 — verified)

Every prompt/figure INPUT (`a_PL = −3.1`, `b_PL = −2.43`, `log₁₀P = 1.477`, `P = 30 day`, `d_anchor = 7.50 Mpc`, `m_B(host) = 10.30 mag`, `z_far = 0.024`, `m_B(far) = 15.94 mag`, `±0.05 mag`) was compared against every GT OUTPUT expressed in every plausible unit (mag; Mpc and its m / ly / kpc equivalents; km/s and m/s; the dimensionless `cz` form; H₀ in km s⁻¹ Mpc⁻¹ and as a Hubble time in Gyr). **No INPUT collides with any OUTPUT (or unit-equivalent) within 2 %.** The single near-identity the scan flags — `v/c = z_far = 0.024` — is the *definition* of the low-z recession velocity (`v = cz`), in which `z_far` is the **INPUT** that is printed and `v` is the **OUTPUT** that is not; printing the dimensionless redshift leaks nothing, while printing the velocity (in km/s or as `cz`) would. The two magnitude outputs that happen to be numerically close to each other (M_B(cal) = −19.0753 and M_B(Phillips) = −19.0280) are *both* GT outputs and *neither* appears in the prompt — not a leak. The closest input/output approach in length space is `d_anchor = 7.50 Mpc` (input) vs `d_proper = 98.35 Mpc` / `d_L = 100.71 Mpc` (outputs): more than an order of magnitude apart, no collision in any length unit.

### Dependency graph (FEEDS_INTO / explicit chain)

```
Q0 (declarations) ─────────────────────────────────────────────► (gates the regime/model used by Q5–Q7)
S1(figure) → S2 ─┐
                 ├─► S3b
S3 ─────────────┘
S3 → S4 ─► S7 → S8 → S8-fwd
S5(figure) → S6  (compared to S4)            # Q4 cross-check
S9 (from z) ┐
            ├─► S10  (compared to S11 anchors)   # Q6
S8 ─────────┘
S12 (from z, flat-ΛCDM, Planck H0) ─► compared to S7   # Q7
```

This is a genuine **compound-sequential** chain with **six dependent follow-ups plus an explicit declaration step**: Q0 declares the regime/model that Q5–Q7 rely on; **Q2 consumes Q1**; **Q3 consumes Q2**; **Q4 calibrates from Q3 and cross-checks it with a fresh figure read**; **Q5 consumes Q4**; **Q6 consumes Q5**; **Q7 consumes the redshift and closes the loop against Q5 on the Hubble diagram**. An error in any rung propagates downstream and is independently graded.

### No-reframe (C13 / §8.1) discipline — verified

Each question targets the **exact quantity its GT step returns** — no forbidden re-derivation is required or rewarded:
- Q2 asks for the Cepheid **absolute magnitude** = exactly what `cepheid_period_luminosity` returns (not its apparent magnitude, not its distance).
- Q3 asks for the **distance modulus** = exactly what `distance_modulus` returns, and (separately) the apparent magnitude via the additive μ = m − M relation the model must supply.
- Q4 asks for the **absolute magnitude** = exactly what `snia_peak_magnitude_phillips` returns.
- Q5 asks for μ_far, then d_L (the inverse of `distance_modulus`), then d_proper — each a named quantity, not a back-door to H₀.
- Q6 asks for v and then H₀ as the explicit ratio v/d (the inverse of `hubble_flow_velocity`); the anchors are exactly what `hubble_tension_values` returns.
- Q7 asks for the **ΛCDM distance modulus at the early-Universe H₀** = exactly what `supernova_hubble_diagram(z, H0=67.4, …)` returns.

No question asks the model to convert ω↔f, a→F, intensive→extensive, amplitude→intensity, etc.; the only model-supplied bridges are the genuinely physics-content relations (5·log₁₀ distance modulus, additive m = M + μ, and v ≈ c·z), none of which is printed.

### Rubric shape (mirrors `case1` — per-component atomic items)

- **figure_extraction (2):** target Cepheid period from Panel (a), tol ±1 gridline in log P; Δm₁₅ from Panel (b), tol ±0.05 mag. (`check_type = figure_extraction`, compared to the fabricated INPUT.)
- **formula items (exact numeric GT; `compare_kind = scalar_tol`, relative tol 0.01–0.03 except where noted):** S2 M_W; S3 μ_host; S3b predicted m_W; S4 M_B(cal); S6 M_B(Phillips); S7 μ_far; S8 d_L (Mpc); S8 d_proper (Mpc); S9 v (km/s); S10 H₀ (km s⁻¹ Mpc⁻¹); S12 μ_ΛCDM(z, Planck). Each scalar leaf carries its own `expected` + unit + (tol_rel, tol_abs).
- **tuple item (S11 anchors):** the two anchor values `(67.4, 73.04)` as one `compare_kind = dict_keys`/set item comparing both components (one leaf graded per component).
- **llm_judge / never_stated method items (yes/no, ~10–15 % of reward):**
  - **Declarations present (maps to Q0):** stated the **frame** (the recession velocity / H₀ are defined in the cosmological rest / CMB frame, peculiar motion removed), the **Wesenheit magnitude system**, the **low-z Hubble-flow regime** (z ≪ 1, peculiar velocity negligible, v ≈ c·z, and the luminosity/proper/comoving distances coincide to leading order), and the **adopted cosmological model** (spatially-flat ΛCDM with the stated Ω_m, Ω_Λ) — *before* computing.
  - Used the **reddening-free (Wesenheit) magnitude system** for the Cepheid relation, as labelled, rather than a single-band apparent magnitude.
  - Recognized that the **distance modulus is additive** (μ = m − M; m = M + μ) and applied the correct sign at each rung — including that the host SN's *absolute* magnitude is its *apparent* magnitude **minus** the host modulus.
  - Named **which distance enters v = H₀·d** (the proper distance) and reduced d_L → d_proper consistently in the low-z regime, rather than silently conflating the distance measures.
  - Recognized the two routes to the SN Ia absolute magnitude (geometric ladder vs Phillips light-curve shape) as an **independent consistency check**, not a redundant restatement, and commented on their agreement within photometric scatter.
  - For the ΛCDM step, **named the method** (numerical quadrature of 1/E(z) over the expansion history — no elementary closed form) and **kept the early-Universe H₀ fixed** for that prediction.
  - Concluded that the ladder H₀ ≈ 73 **agrees with the late-Universe distance-ladder anchor and is in ~5–6 σ tension with the early-Universe CMB anchor** — i.e. correctly identified this as the Hubble tension, not a calculational error.
  - Tied the magnitude-space and H₀-space statements together: a ladder H₀ higher than the CMB value means the ladder SN is **brighter/closer** than the CMB-ΛCDM Hubble diagram predicts (the sign of μ_ΛCDM − μ_far is **positive**), the same tension viewed two ways.

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Q0 — Declarations (preamble, before any computation).** *Frame:* the recession velocity and H₀ are defined in the cosmological rest frame (the CMB / comoving frame), with the distant SN's peculiar motion taken as negligible so its redshift is pure Hubble flow. *Magnitude system:* the reddening-free Wesenheit system for the Cepheid relation (as labelled), so extinction is already removed and a single combined magnitude is used. *Distance regime:* the low-redshift Hubble-flow limit, valid because z_far = 0.024 ≪ 1 — to leading order in z the luminosity, proper, and comoving distances coincide (they differ only at O(z) ≈ 2 %), peculiar velocity is negligible, and v ≈ c·z; I will use the proper distance in v = H₀·d. *Cosmological model:* for the model-dependent Hubble-diagram step (Q7) I adopt spatially-flat ΛCDM with Ω_m ≈ 0.315, Ω_Λ ≈ 0.685 (Ω_m + Ω_Λ = 1), and I hold the early-Universe H₀ fixed for that prediction.

**Q1.** Locate the open square on the x-axis gridline at log₁₀(P/day) = 1.477; invert to P = 10^1.477 ≈ **30 days** (I read the *period* off the x-axis, not the magnitude off the y-axis). 

**Q2.** Leavitt law M = a_PL·log₁₀(P/10) + b_PL with a_PL = −3.1, b_PL = −2.43, P = 30 d: log₁₀(3.0) = 0.4771, so M_W = −3.1·0.4771 − 2.43 ≈ **−3.91 mag** (a slow, luminous long-period Cepheid).

**Q3.** Distance modulus of the host from its geometric distance: μ = 5·log₁₀(d/Mpc) + 25 = 5·log₁₀(7.50) + 25 = 5·0.8751 + 25 ≈ **29.38 mag**. Predicted apparent (Wesenheit) magnitude of the Cepheid in the host: m = M + μ = −3.91 + 29.38 ≈ **25.47 mag**.

**Q4.** *Calibrated route:* the SN's absolute magnitude is its observed apparent peak minus the host modulus, M_B(cal) = m_B(host) − μ_host = 10.30 − 29.38 ≈ **−19.08 mag** (sign discipline: absolute = apparent − modulus). *Standardization route:* read Δm₁₅(B) = m_B(+15 d) − m_B(peak) = **1.00 mag** off the light curve (difference at the two dotted guides), then the Phillips brighter-slower relation gives M_B ≈ **−19.03 mag**. The two independent routes agree to ≈ 0.05 mag, inside the photometric scatter — a genuine cross-check (geometry vs light-curve shape), not a restatement; their agreement validates the calibration.

**Q5.** Transfer the calibrated M_B to the distant SN: μ_far = m_B(far) − M_B(cal) = 15.94 − (−19.08) ≈ **35.02 mag**. Invert the distance modulus: d_L = 10^((μ_far − 25)/5) ≈ **100.7 Mpc**. In the low-z regime the proper distance is d ≈ d_L/(1+z) ≈ 100.7/1.024 ≈ **98.3 Mpc** (this d_L → d step is valid only because z ≪ 1; at higher z one would integrate the expansion history). I will use the proper distance in the velocity–distance relation.

**Q6.** Recession velocity in the low-z Hubble flow: v ≈ c·z = (2.998×10⁵ km/s)·0.024 ≈ **7.20×10³ km/s**. Hubble constant H₀ = v/d (with d the proper distance) ≈ 7195/98.3 ≈ **73.2 km s⁻¹ Mpc⁻¹**. Comparing to the two canonical anchors — the early-Universe CMB value (≈ 67.4) and the late-Universe distance-ladder value (≈ 73.0) — my ladder H₀ ≈ 73 sits essentially on the late-Universe value (offset ≈ 0.1, well within 1 σ) and ≈ 5–6 km/s/Mpc above the CMB value, i.e. ≈ 5–6 σ high relative to it. This is the **Hubble tension**: the locally-measured (ladder) expansion rate is significantly higher than the CMB-inferred rate, and my result reproduces it rather than indicating an arithmetic error.

**Q7.** Flat-ΛCDM prediction at the fixed early-Universe H₀: μ_ΛCDM(z = 0.024; H₀ = 67.4, Ω_m = 0.315, Ω_Λ = 0.685) is obtained by **numerically integrating** 1/E(z) (with E(z) = √[Ω_m(1+z)³ + Ω_Λ]) for the comoving distance, then d_L = (1+z)·d_C and μ = 5·log₁₀(d_L/10 pc) — there is no elementary closed form, so I quote a converged quadrature value of ≈ **35.18 mag**. This exceeds my Q5 modulus (≈ 35.02) by ≈ +0.16 mag: at the CMB H₀ the model predicts the SN to be *fainter/more distant* than observed, i.e. the SN is brighter/closer than CMB-ΛCDM predicts. The **positive** sign of μ_ΛCDM − μ_far is exactly the Hubble tension expressed on the Hubble diagram — a higher local H₀ ⇔ a positive magnitude residual against the CMB-anchored curve — the same discrepancy from Q6 viewed in magnitude space.

**Final answers.** P ≈ 30 d; M_W ≈ −3.91 mag; μ_host ≈ 29.38 mag, m_W ≈ 25.47 mag; M_B(cal) ≈ −19.08 mag; Δm₁₅ = 1.00 mag, M_B(Phillips) ≈ −19.03 mag (agree within scatter); μ_far ≈ 35.02 mag, d_L ≈ 100.7 Mpc, d ≈ 98.3 Mpc; v ≈ 7.20×10³ km/s, H₀ ≈ 73.2 km s⁻¹ Mpc⁻¹ (agrees with the late-Universe anchor, ~5–6 σ above the CMB anchor — the Hubble tension); μ_ΛCDM(Planck) ≈ 35.18 mag (+0.16 mag above μ_far, the same tension on the Hubble diagram).

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, canonical, *corpus-executable* cosmology scenario.

**Figure-as-data.** The two-panel plot is a real data *source*: Q1 forces the model to *read* a period off the highlighted Leavitt-law marker (locate the open square on the `log₁₀P = 1.477` gridline) and Q4 to *difference* a light curve at two timing guides — two distinct `figure_extraction` items. The figure's labelled givens are strictly INPUTS, and every derived quantity (the Cepheid's M_W, the host modulus, the SN Ia M_B, the far-SN distance/velocity, H₀, the predicted Hubble-diagram line) is deliberately withheld so nothing leaks. The whole figure is built from native matplotlib primitives, so the stated renderer can actually produce it.

**No leakage / R9 DATA-ONLY.** The model-facing prompt carries only raw photometry, one geometric distance, two Leavitt coefficients, and a redshift — no Leavitt/Phillips/distance-modulus/Hubble-law formula, no constant table (no `c`, no standard H₀, no Ω values), and no CMB or SH0ES number — so the model must supply all the physics from training. A full recursive leakage scan (every input vs every GT output in every unit) confirms zero ground-truth outputs, components, magnitudes, or **unit-equivalents** appear anywhere: H₀ is never stated even as a Hubble time, the recession velocity never appears even as `cz`, and no distance appears in any length unit. The hygiene paragraph spells out the banned set for the renderer's recursive leakage audit.

**Units discipline.** The chain moves across mag, Mpc, dimensionless redshift, and km s⁻¹ Mpc⁻¹, with the magnitude→distance and redshift→velocity bridges (5·log₁₀ and v = c·z) supplied by the model, never printed. The distance-measure convention at O(z) is made an explicit, graded teaching point rather than an unstated assumption.

**Regime / frame / model declaration.** Q0 is a standalone declaration step (frame, magnitude system, low-z regime with its dimensionless z ≪ 1 justification, and the flat-ΛCDM model with its parameters), and Q5/Q7 re-demand the regime/model exactly where the physics is conditional — each declaration mapping 1:1 to a method rubric row so the audit grades against a present artifact. Crucially the low-z regime is *essential* here (unlike `case1`, where GR is essential): a model that blindly equates all distance measures or omits the z ≪ 1 justification loses the method credit.

**Compound dependency.** It is a true six-follow-up, twelve-step sequential chain (plus the declaration step): Q2 consumes Q1, Q3 consumes Q2, Q4 calibrates from Q3 and cross-checks with a fresh figure read, Q5 consumes Q4, Q6 consumes Q5, and Q7 closes against Q5 on the Hubble diagram — so a single sign error on m − M propagates to the wrong H₀ and the wrong tension verdict, and every intermediate is graded. Two independent corpus/relation paths (geometric ladder vs Phillips standardization for M_B; ladder H₀ vs `supernova_hubble_diagram` at the SH0ES H₀ for the Hubble-diagram closure) cross-validate the chain.

**Numerical-vs-closed-form answer format.** S2/S3/S4/S6/S7 are closed-form (relation → substitution → number) and v and H₀ are simple products/ratios, while the headline reconciliation S12 (`supernova_hubble_diagram`) has **no elementary hand form** — it is a numerical integral of 1/E(z) — so the ideal response must state the governing relation, name the method (quadrature over the expansion history), and report the converged modulus with canonical units and appropriate precision, never fabricated hand arithmetic, exactly as `case1` distinguishes the closed-form prefactors from the numerically-integrated TOV turnover. R10 (aggregate/spectrum reduction) is N/A here, and the exemplar says so, so the generator does not invent a spurious FFT/fit step.

**Never-stated reasoning as the discriminator.** The method items (the frame, the low-z regime, the adopted cosmology, the additive-modulus sign discipline, the proper-distance choice in v = H₀·d, the geometric-vs-Phillips consistency check, and above all the correct identification of the Hubble tension and its two-faced magnitude/H₀ statement) are the reasoning discriminator a strong model volunteers even while a tool-less model may miss the integral-dependent ΛCDM modulus — the same stump-plus-reasoning design as `case1`.


---

## EXAMPLE 12 — Soft Matter Physics

# Few-shot exemplar — Soft Matter Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) **figure-as-data** — a labeled `DATA_PLOT` (a zero-shear-viscosity vs. molecular-weight master curve) carrying INPUTS only, with every ground-truth *output* (and every component, magnitude, ratio, slope-as-a-viscosity, or unit-equivalent of one) withheld from both prose and figure; (b) a long **compound-sequential chain** where each answer feeds the next, hubbed on the terminal (reptation) time; (c) strict **R9 DATA-ONLY** hygiene (no equations, constant tables, EoS/closure relations, scaling-law sheets, or regime-criterion worksheets in the model-facing prompt); (d) two explicit, *quantitatively justified* **regime declarations** where the physics genuinely demands them — first the *entangled vs. unentangled* (reptation vs. Rouse) regime, justified by the number of entanglements per chain `Z = N/N_e`, and second the *flow* regime of the melt under processing, justified by the Weissenberg and Deborah numbers — together with an explicit up-front **declaration preamble** (frame / coordinates / regime) per plan §9; and (e) the **numerical-vs-closed-form** answer-format discipline (each timescale and the viscosity are evaluated from their defining corpus expressions, while the `η₀ ∝ M³` reptation *scaling law* is a closed form whose *licensure* — well-entangled, linear, monodisperse — must be argued and contrasted with the measured `M^3.4`). It is grounded in the corpus `dynamical_problem` theme **"Entangled-melt reptation: tube diameter, viscosity and terminal relaxation"** (with a single real `FEEDS_INTO` hop into the rheology sibling theme **"Viscoelastic flow regime: Deborah/Weissenberg dimensionless analysis"**) so the ground-truth engine can execute every leaf.
>
> **Domain:** Soft Matter Physics — Polymer Physics / Entangled-melt rheology (de Gennes–Doi–Edwards tube model)
> **Corpus theme:** `Entangled-melt reptation: tube diameter, viscosity and terminal relaxation` (the primary chain), connected by one real `FEEDS_INTO` edge — the shared terminal time `τ` — into the sibling theme `Viscoelastic flow regime: Deborah/Weissenberg dimensionless analysis` for the final flow-regime step. No orphan equation is introduced: `weissenberg_number` and `deborah_number` both consume the same `τ_rep` produced inside the primary theme.
> **figure_kind:** `DATA_PLOT` (log–log zero-shear-viscosity vs. weight-average molecular-weight master curve, with the Rouse→reptation slope crossover marked qualitatively and the operating molecular weight marked on the x-axis; renderer = matplotlib).
> **Format vehicle:** F1 — Worked technical problem (a polymer-melt rheology / extrusion-engineering characterization report).
> **chain_disclosure:** explicit (seven numbered questions, each consuming the prior result).
>
> The **"Model-facing prompt"** block is the only part the student model sees. Everything under **"Ground-truth chain"** and **"Why this is a good example"** is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A monodisperse, linear, flexible polymer melt (one chemistry, narrow molar-mass distribution, well above its glass transition) is characterized for melt-processing. From three independently measured melt properties — the **rubbery plateau modulus** `G_N⁰`, the **melt mass density** `ρ`, and the **melt temperature** `T` — together with the chain's microscopic descriptors (**Kuhn length** `b`, **monomeric/Kuhn-segment friction coefficient** `ζ`, the number of Kuhn segments **per entanglement strand** `N_e`, and **per chain** `N`), the entire hierarchy of entangled-melt dynamics is fixed in the de Gennes–Doi–Edwards tube model. The plateau modulus sets the **entanglement molecular weight** `M_e` (the average strand mass between two topological entanglements) and, equivalently through `G_N⁰ ≈ k_B T / a³`, the **tube diameter** `a` (the lateral confinement / entanglement mesh size). The Rouse relaxation time of a *single entanglement strand*, `τ_e`, is the elementary clock; the **reptation (terminal) time** `τ_rep` of the whole chain is `τ_e` amplified by the cube of the number of entanglements `Z = N/N_e`; and `τ_rep` together with `G_N⁰` fixes the **zero-shear viscosity** `η₀`. Finally, for a chosen processing shear rate and a chosen observation time, the melt's **Weissenberg** and **Deborah** numbers classify the flow as viscous, viscoelastic, or strongly elastic. The case asks the student to build this entire chain, to declare and justify both the *entanglement* regime and the *flow* regime quantitatively, to read the operating molecular weight off the viscosity master curve and reconcile it with the computed entanglement scale, and to argue why the idealized `η₀ ∝ M³` reptation law applies (and how it relates to the experimental `M^3.4`).

The chain exercises the corpus functions `entanglement_molecular_weight`, `tube_diameter_entanglement`, `rouse_relaxation_time`, `reptation_fn`, `zero_shear_viscosity_reptation`, `weissenberg_number`, and `deborah_number` — all real members of the corpus theme *"Entangled-melt reptation: tube diameter, viscosity and terminal relaxation"* (with `weissenberg_number`/`deborah_number` the connecting edge into the *"Viscoelastic flow regime: Deborah/Weissenberg dimensionless analysis"* sibling theme). It is hard for an un-augmented (tool-less) model in exactly the way `case1` (TOV) is: the terminal time `τ_rep = 3·τ_e·Z³` with `Z = 25` is a factor `3·25³ ≈ 4.7×10⁴` amplification of the elementary clock, which a model must propagate without arithmetic slips through five chained quantities spanning roughly **ten orders of magnitude** (from `τ_e ~ 10⁻⁴ s` and `a ~ 10⁻⁹ m` up to `η₀ ~ 10⁶ Pa·s` and `Wi ~ 10²`), while the never-stated physics (which dynamical regime applies and why, the `Z³` reptation amplification of the Rouse time, the meaning of `M_e` as a crossover scale, the `M³` vs. `M^3.4` distinction, and the no-table-shortcut requirement) is the reasoning discriminator the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — a **zero-shear-viscosity vs. weight-average molecular-weight master curve** for this polymer chemistry, rendered as a publication-quality matplotlib log–log plot (titled, gridded, axis-labelled). **Renderer:** matplotlib (reuses the finance chart lane; `figure_kind = DATA_PLOT`, `role = data_source`). Output PNG attached as a `figure` exhibit via the existing base64 image plumbing. This is the natural `figure_kind` for the domain: a viscosity–molar-mass master curve is the canonical soft-matter data plot, directly analogous to the `DATA_PLOT` spectra/dispersion/decay curves the taxonomy lists, and it is fully renderable by matplotlib's log–log line+marker API with text annotations.

**What the plot shows.** A single log–log panel: x-axis = weight-average molecular weight `M_w` (g mol⁻¹), range **`1×10³` to `2×10⁶`**; y-axis = melt zero-shear viscosity `η₀`, drawn on a logarithmic axis **with NO numeric tick labels and NO axis number values** (the ordinate is qualitative — see the hygiene note). The illustrative master curve is the canonical two-slope shape: a **shallow low-`M_w` segment** (unentangled, Rouse-like) joining at a **distinct knee** to a **steep high-`M_w` segment** (entangled, reptation-like). The two segments are annotated **only with their logarithmic slopes as bare dimensionless numbers** — "slope ≈ 1" on the shallow branch and "slope ≈ 3.4" on the steep branch — which are *exponents*, not viscosity values. The knee is marked with a **short vertical dotted guide line** and labelled **"entanglement crossover `M_c`"** as a qualitative landmark — **with no numeric value printed for `M_c`** (because `M_c ≈ 2 M_e`, printing it would let a model back out the graded `M_e`; see the hygiene note). A single **filled circular marker** sits on the steep branch at the melt's operating molecular weight; a vertical dotted guide drops from it to the x-axis, where its `M_w` value **is** printed as a tick label (this is the extractable figure datum, an input). **No marker, knee, or branch carries an `η₀` value, and `M_c` carries no number.**

**LABELED GIVENS (figure inset + x-axis ticks — every one is an INPUT the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure / inset) | Value | Units | Role |
|---|---|---|---|
| Rubbery plateau modulus, `G_N⁰` | `2.00×10⁵` | Pa | elastic input → `M_e`, `a`, `η₀` |
| Melt mass density, `ρ` | `1.05×10³` | kg m⁻³ | input → `M_e` |
| Melt temperature, `T` | `4.50×10²` | K | input → `M_e`, `a`, `τ_e`, `τ_rep` |
| Kuhn length, `b` | `1.80×10⁻⁹` | m | input → `τ_e`, `τ_rep` |
| Kuhn-segment friction coefficient, `ζ` | `1.50×10⁻⁹` | kg s⁻¹ | input → `τ_e`, `τ_rep` |
| Kuhn segments per entanglement strand, `N_e` | `65` | — (count) | input → `τ_e`, `τ_rep`, `Z` |
| Kuhn segments per chain, `N` | `1.625×10³` | — (count) | input → `τ_rep`, `Z` |
| Entanglement crossover, `M_c` (x-axis dotted guide) | *(no number shown)* | — | qualitative landmark only; **value withheld** because `M_c ≈ 2 M_e` would leak the graded `M_e` |
| Operating molecular weight `M_w` (x-axis tick at the filled marker) | `4.91×10⁵` | g mol⁻¹ | **the extractable figure datum** → Q5 reconciliation |
| Processing shear rate, `γ̇` | `2.00×10¹` | s⁻¹ | input → `Wi` (Q6) |
| Process / observation time, `t_obs` | `1.00` | s | input → `De` (Q7) |

> **figure-extraction design.** **Q5 forces a genuine `figure_extraction`** — the student must read the **operating molecular weight `M_w`** off the x-axis (the tick under the filled marker, `M_w = 4.91×10⁵ g mol⁻¹`), then reconcile it with the entanglement molecular weight `M_e` computed in Q1 by forming the number of entanglements per chain `Z_fig = M_w/M_e` and confirming it matches the microscopic `Z = N/N_e` used in the time-scale steps, and place the operating point on the correct (steep, slope ≈ 3.4) branch — well to the right of the qualitative crossover landmark. The *operating molecular weight `M_w`* is the single extractable numeric datum; the crossover `M_c` is a number-free landmark; the **`η₀` ordinate is deliberately withheld** (no numbers on the y-axis) and is computed by the student from physics. The exact figure-read value (`M_w = 4.91×10⁵ g mol⁻¹`) is recorded only in the author notes / the `figure_extraction` rubric item, never as a printed viscosity. **Note on why printing `M_w` is not leakage:** `M_w` is a fabricated INPUT (a molecular weight), not a GT output; every GT output (`M_e`, `a`, `τ_e`, `τ_rep`, `η₀`, `Wi`, `De`) is *derived from the inputs by physics*, which is the entire premise of the case. That `M_w` provides a second, redundant input-route to `M_e` (via `M_e = M_w/Z`, exploited only in the Q5 *reconciliation*) is the case's designed cross-validation, not a leak — the value `M_e` itself never appears anywhere in the model-facing prompt or figure. The genuinely output-correlated landmark, `M_c ≈ 2 M_e`, is therefore the one quantity withheld as a number.

**Hygiene note for the renderer (leakage audit — must pass).** The plot must NOT display, in any label, caption, tick, annotation, inset, or axis number: any `η₀` value or ordinate magnitude; `M_e`; the tube diameter `a`; any relaxation time `τ_e`, `τ_rep`; the Weissenberg or Deborah number; **the crossover molecular weight `M_c` as a number** (since `M_c ≈ 2 M_e`, a printed `M_c` would let a model recover the graded `M_e` output — so `M_c` is a *number-free* qualitative landmark only); or **any unit-equivalent** of these. The **y-axis therefore carries no numeric ticks at all** — printing even one `η₀` number (in Pa·s, or in poise, or as a `G_N⁰·τ` product) would be a forbidden viscosity-output leak. The two slope annotations are bare **exponents** (`1` and `3.4`) — dimensionless powers, not viscosities or times — and are permitted because a slope on a log–log plot is not an output value of the GT chain. The inset and x-axis carry **inputs only** (`G_N⁰`, `ρ`, `T`, `b`, `ζ`, `N_e`, `N`, `γ̇`, `t_obs`, and the single bare molecular-weight tick `M_w`; the `M_c` guide line is unlabelled numerically). The vertical position of the operating marker is decorative; the renderer must not emit an `η₀` value for it. (Note also the harness's `convert_units` will bridge any energy↔temperature or rad↔cycle relations, so no number that is a `k_B`- or `2π`-scaled image of a GT output may appear either.)

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no equations, no constant tables, no derivations, no scaling-law sheets, and zero ground-truth output values. The figure is attached as an image exhibit.

---

# Melt Rheology and Processability of a Linear Polymer Grade

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response.

Before you compute anything, **open with a short declaration block** stating: the **reference frame** you work in; the **coordinate description** (if any) relevant to the quantities you report; and, for each model you invoke, the **dynamical regime and the assumptions/limits that license it** — for example, whether the chains are entangled or unentangled and why, and later whether the processing flow is viscous, viscoelastic, or strongly elastic and why. **Justify every regime call *quantitatively* with the appropriate dimensionless ratio** *before* you use the corresponding model. Then give clearly labelled final numbers in the requested SI units (you may add a customary unit in parentheses where natural). Report numbers in clean scientific notation with a sensible number of significant figures, and collect them in a short list at the end.

## Setting
A specialty-polymers group is qualifying a new **linear, monodisperse (narrow molar-mass distribution), flexible homopolymer grade** for melt extrusion. All measurements were made on the melt well above its glass transition, in the rubbery/terminal range. An oscillatory-shear sweep gave the grade's rubbery plateau modulus; the melt density and the processing temperature are logged from the line; and small-strain mechanical and scattering analyses on the same chemistry returned the chain's Kuhn length, the monomeric (Kuhn-segment) friction coefficient at this temperature, the number of Kuhn segments between consecutive entanglements, and the number of Kuhn segments per chain. All of these are printed in the inset of **Figure 1**. The main panel of Figure 1 is the grade's measured **zero-shear-viscosity master curve** — melt zero-shear viscosity versus weight-average molecular weight, on logarithmic axes — annotated with the logarithmic slope of each branch, with the entanglement crossover marked on the molecular-weight axis, and with a filled marker (and a dotted guide to the molecular-weight axis) at this grade's operating molecular weight. You are preparing the melt-dynamics and processability section of the qualification report.

![Zero-shear-viscosity master curve vs. molecular weight for the polymer grade](figures/soft_matter.png)

*Figure 1 — Measured melt zero-shear viscosity `η₀` vs. weight-average molecular weight `M_w` (log–log). Shallow branch annotated "slope ≈ 1"; steep branch annotated "slope ≈ 3.4"; the two meet at the entanglement crossover `M_c` (dotted guide, shown as a qualitative landmark — no value printed). Filled circle: this grade's operating molecular weight `M_w` (dotted guide to the x-axis, value printed there). The vertical axis is qualitative (no viscosity values shown). Inset — plateau modulus `G_N⁰ = 2.00×10⁵ Pa`; melt density `ρ = 1.05×10³ kg m⁻³`; melt temperature `T = 4.50×10² K`; Kuhn length `b = 1.80×10⁻⁹ m`; Kuhn-segment friction `ζ = 1.50×10⁻⁹ kg s⁻¹`; Kuhn segments per entanglement `N_e = 65`; Kuhn segments per chain `N = 1.625×10³`; processing shear rate `γ̇ = 2.00×10¹ s⁻¹`; process time `t_obs = 1.00 s`.*

## Questions (answer all seven in order; show the governing relations, your method, and your reasoning for each)

**Q1.** From the plateau modulus, melt density, and temperature given in the inset of Figure 1, determine the characteristic strand mass between consecutive topological entanglements for this grade. Report it in SI units (kg mol⁻¹), and you may also quote it in g mol⁻¹. State the network picture and the assumptions about the melt that underlie the model you use. **Show your work.**

**Q2.** Using the same plateau modulus and temperature, determine the lateral confinement length set by the entanglements in this melt — the characteristic mesh size of the topological network. Report it in SI units (m), and you may also quote it in nm. Briefly state what physical length this represents in the tube picture, and note the consistency requirement that links it to your Q1 result through the plateau modulus. **Show your work.**

**Q3.** Before going further, **decide and state whether the chains in this grade are in the entangled or the unentangled dynamical regime, and justify that call quantitatively** by comparing the per-chain entanglement content implied by the inset data against the threshold for entanglement; name the relaxation mechanism (and its hallmark molecular-weight scaling) that therefore governs the terminal dynamics. Then determine the elementary relaxation time of a *single entanglement strand* of this grade — the relaxation time of one strand of the length you characterized in Q1, treated as a free, unentangled sub-chain. Report it in SI units (s). **Show your work.**

**Q4.** Using your result from Q3, determine the terminal (longest) relaxation time of a *whole chain* of this grade in the regime you identified in Q3 — the time for a chain to completely renew its configuration by escaping its confining tube. Report it in SI units (s). Then, using your result for that terminal time together with the plateau modulus from the inset, determine this grade's melt zero-shear viscosity. Report the viscosity in SI units (Pa·s), and you may also quote it in poise. Comment on how strongly this terminal time, and hence the viscosity, would change if the chain's molecular weight were doubled, naming the scaling law you are invoking and the assumptions that license it. **Show your work.**

**Q5.** Now read this grade's **operating weight-average molecular weight** off the molecular-weight axis of Figure 1 (the value under the filled marker) and state explicitly the value you read. Using your result from Q1, form the number of entanglements per chain implied by that figure-read molecular weight, and confirm that it is consistent with the per-chain entanglement content you used in Q3/Q4. Then, relative to the entanglement-crossover landmark marked on the same axis, state which branch of the master curve (and which logarithmic slope) governs this grade, and explain why the operating point sits where it does. Comment on whether the steep branch's slope equals the idealized reptation exponent or differs from it, and why. **Show your work.**

**Q6.** Consider the melt being sheared on the extrusion line at the processing shear rate given in the inset of Figure 1. Using your terminal-time result from Q4, determine the dimensionless group that compares the imposed deformation rate to the chain's relaxation rate for this melt under that flow. Report it as a dimensionless number. **State which flow regime this places the melt in and justify the call quantitatively**, and describe the qualitative consequence for the chains' configuration in the flow. **Show your work.**

**Q7.** Finally, using your terminal-time result from Q4 and the process time given in the inset of Figure 1, determine the dimensionless group that compares the chain's relaxation time to the timescale of the process itself. Report it as a dimensionless number. Using both this result and your result from Q6, **state your overall verdict on whether this grade will respond as a viscous liquid, a viscoelastic material, or an elastic solid during processing at these settings, and justify it quantitatively** from the two dimensionless numbers. Comment on one practical processing consequence (for example for melt elasticity / recoverable deformation) that follows from your verdict. **Show your work.**

**Report:** the entanglement strand mass in kg mol⁻¹; the entanglement mesh / tube size in m; the entanglement-strand relaxation time and the whole-chain terminal relaxation time in s; the zero-shear viscosity in Pa·s; the operating molecular weight you read from the figure in g mol⁻¹; and the two dimensionless flow numbers as pure numbers. Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` with CODATA constants from `scipy.constants` (`k_B = const.k`, `R_gas = const.R`). **Constants channel:** the model-facing prompt supplies NO constants — the model must recall `k_B` and `R` (the molar gas constant) from training; set each step's `tol_rel`/`tol_abs` wide enough to absorb reasonable rounding of those constants (the values below were reproduced with the exact corpus bodies and CODATA `k_B = 1.380649×10⁻²³ J K⁻¹`, `R = 8.314462… J mol⁻¹ K⁻¹`, so the tolerances quoted are the *grading* bands, not solver error). All GT in SI. The approximate "author check" values are quoted to prove solvability; the pipeline records the exact float + relative tolerance per leaf — do **not** treat the rounded figures as the rubric `expected`.

**Fabricated INPUTS (figure-borne + prose):**

| Symbol | Value | Source | Notes |
|---|---|---|---|
| `G_N⁰` | `2.00×10⁵` Pa | inset | rubbery plateau modulus |
| `ρ` | `1.05×10³` kg m⁻³ | inset | melt mass density |
| `T` | `4.50×10²` K | inset | melt temperature (≈177 °C) |
| `b` | `1.80×10⁻⁹` m | inset | Kuhn length |
| `ζ` | `1.50×10⁻⁹` kg s⁻¹ | inset | Kuhn-segment (monomeric) friction |
| `N_e` | `65` | inset | Kuhn segments per entanglement strand |
| `N` | `1.625×10³` | inset | Kuhn segments per chain (⇒ `Z = N/N_e = 25`) |
| `M_w` (operating) | `4.91×10⁵` g mol⁻¹ | **figure_extraction** (x-axis tick at marker) | the Q5 figure-read value; equals `N·M_e/N_e` so `Z` reconciles (`= 4.9107×10⁵`, printed rounded to `4.91×10⁵`) |
| `M_c` (crossover) | `≈ 3.93×10⁴` g mol⁻¹ (`≈ 2 M_e`) | figure (x-axis dotted guide, **number withheld**) | qualitative landmark only; value NOT printed (would leak `M_e`); author-side value given here for reference |
| `γ̇` | `2.00×10¹` s⁻¹ | inset | processing shear rate |
| `t_obs` | `1.00` s | inset | process / observation time |

These inputs were chosen so that (a) the entanglement molecular weight `M_e ≈ 1.96×10⁴ g mol⁻¹` is realistic (polystyrene-like, `M_e^PS ≈ 13–18 kg mol⁻¹`) but is **NOT** any canonical tabulated value the model could shortcut to; (b) the chain is well-entangled, `Z = N/N_e = 25 ≫ 1`, so the *entangled / reptation* regime call in Q3 is unambiguous and the `M³` scaling is genuinely licensed; (c) the operating molecular weight read off the figure, `M_w = 4.91×10⁵ g mol⁻¹`, is **consistent by construction** with the microscopic descriptors — `M_w / M_e = 25 = N/N_e = Z`, and `M_w / M_c ≈ 12.5` — so the Q5 reconciliation closes exactly; and (d) the processing settings put the melt deep in the **strongly elastic** flow regime (`Wi ≈ 1.05×10² ≫ 1`, `De ≈ 5.2 > 1`), an instructive, non-trivial verdict (the melt behaves solid-like / highly elastic on the process clock), rather than a vacuous "obviously Newtonian" answer.

| Step | Corpus function (signature) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1** | `entanglement_molecular_weight(rho_density, R_T)` | `rho_density=1.05e3`, `R_T = R·T` → returns `ρ·R·T`; then `M_e = (ρ·R·T)/G_N⁰` [kg mol⁻¹] | — (figure inputs) | `ρ·R·T ≈ 3.929×10⁶ Pa·kg·mol⁻¹`; `M_e ≈ 1.964×10¹ kg mol⁻¹` (`≈ 1.964×10⁴ g mol⁻¹`) |
| **S2** | `tube_diameter_entanglement(G_N0, T)` | `G_N0=2.0e5`, `T=4.50e2` → `a` [m] | — (figure inputs) | `a ≈ 3.144×10⁻⁹ m` (`≈ 3.14 nm`) |
| **S3** | `rouse_relaxation_time(N, zeta, b, T)` with `N = N_e` | `N=65`, `zeta=1.5e-9`, `b=1.8e-9`, `T=4.50e2` → `τ_e` [s] | inputs (regime call uses `Z=N/N_e`) | `τ_e ≈ 1.116×10⁻⁴ s` |
| **S4a** | `reptation_fn(N, Ne, tau_e)` | `N=1.625e3`, `Ne=65`, `tau_e=τ_e(S3)` → `τ_rep` [s] | **S3** | `τ_rep ≈ 5.232 s` |
| **S4b** | `zero_shear_viscosity_reptation(G_N0, tau_rep)` | `G_N0=2.0e5`, `tau_rep=τ_rep(S4a)` → `η₀` [Pa·s] | **S4a** | `η₀ ≈ 8.607×10⁵ Pa·s` (`≈ 8.61×10⁶ poise`) |
| **S5** | *(figure read + algebra, no new corpus call)* | read `M_w=4.91×10⁵ g mol⁻¹`; `Z_fig = M_w/M_e`; qualitative branch placement vs. the `M_c` landmark | **S1 + figure read** | `Z_fig ≈ 25.0` (matches `N/N_e`); operating point on the steep slope-≈3.4 branch, far right of `M_c` (author-side `M_w/M_c ≈ 12.5`) |
| **S6** | `weissenberg_number(shear_rate, tau_relaxation)` | `shear_rate=2.0e1`, `tau_relaxation=τ_rep(S4a)` → `Wi` [—] | **S4a** | `Wi ≈ 1.046×10²` |
| **S7** | `deborah_number(tau_relaxation, t_observation)` | `tau_relaxation=τ_rep(S4a)`, `t_observation=1.0` → `De` [—] | **S4a** | `De ≈ 5.232` |

**Unit / convention notes (author) — verified against the live corpus bodies on 2026-06-12.**
- `entanglement_molecular_weight(rho_density, R_T)` carries `@enforce_units(rho_density='kg/m^3', R_T='J/mol', _return='kg*J/(m^3*mol)')` and its body is literally `return rho_density * R_T` — i.e. it returns the **numerator `ρ·R·T`, NOT `M_e` itself** (the in-code comment reads `# divide by G_N^0 to get M_e`, and the docstring's "IMPORTANT LIBRARY CONVENTION" spells this out). The pipeline must therefore form `M_e = (corpus return)/G_N⁰` as the graded S1 leaf. The return dimension `kg·J/(m³·mol)` equals `Pa·kg·mol⁻¹` (since `J/m³ = Pa`), so dividing by `G_N⁰` [Pa] yields `kg mol⁻¹`, a molar mass — dimensionally exact. **Provide `R_T = R·T` to the function** (the second argument is the *product* `R·T` in J mol⁻¹, not `T` alone — confirmed by the `:param R_T:` docstring). The model-facing answer is `M_e` in kg mol⁻¹; the rubric grades `M_e`, and may grade the raw `ρ·R·T` numerator as a separate intermediate leaf.
- `tube_diameter_entanglement(G_N0, T)` body `(k_B·T/G_N0)**(1.0/3)`, `@enforce_units(G_N0='Pa', T='K', _return='m')` → returns **m**. This is the standard `G_N⁰ ≈ k_B T / a³` inversion; by construction `k_B·T/a³` reproduces `G_N⁰` to machine precision (cross-check below).
- `rouse_relaxation_time(N, zeta, b, T)` body `zeta·N**2·b**2/(3·np.pi**2·k_B·T)`, `@enforce_units(zeta='kg/s', b='m', T='K', _return='s')` → returns **s**. `N` is the (dimensionless) segment count; here it is called with `N = N_e` to obtain the entanglement-strand Rouse time `τ_e`. (The whole-chain Rouse time, used only as the author's contrast in the "if M doubled" comment, is the same function with `N = 1.625×10³` → `τ_R,chain ≈ 6.976×10⁻² s`.) **Argument-order note:** the signature is `(N, zeta, b, T)` — `zeta` precedes `b` — pass them in that order.
- `reptation_fn(N, Ne, tau_e)` body `3·tau_e·(N/Ne)**3`, `@enforce_units(tau_e='s', _return='s')` → returns **s**. `N`, `Ne` are dimensionless counts; `τ_rep = 3·τ_e·Z³` with `Z = N/Ne = 25`. (Use **`reptation_fn`**, the THREE-argument tube-time function, **not** `reptation_time` — see the flagged-inconsistency note below.)
- `zero_shear_viscosity_reptation(G_N0, tau_rep)` body `(np.pi**2 / 12)·G_N0·tau_rep`, `@enforce_units(G_N0='Pa', tau_rep='s', _return='Pa*s')` → returns **Pa·s**.
- `weissenberg_number(shear_rate, tau_relaxation)` body `shear_rate·tau_relaxation`, `@enforce_units(shear_rate='s^-1', tau_relaxation='s', _return='dimensionless')` → **dimensionless**. `deborah_number(tau_relaxation, t_observation)` body `tau_relaxation/t_observation`, `@enforce_units(tau_relaxation='s', t_observation='s', _return='dimensionless')` → **dimensionless** (decorator confirmed present at the line directly above the `def`). Both are scalar invariants; **no coordinate/frame gate applies** (see below).
- **DO NOT use `reptation_time(N_segments, b_length, zeta_friction, N_e)`** for the terminal time. Its body is `zeta_friction·b_length**2·N_segments**3/(np.pi**2·N_e)` with **no `@enforce_units` decorator**, and per its own docstring "IMPORTANT LIBRARY CONVENTION" it returns `τ_rep` **multiplied by `k_B·T`** — i.e. it is **missing the `k_B·T` denominator** of the textbook reptation time and consequently returns units of `J·s` (kg·m²·s⁻¹), **not seconds**. It is a flagged corpus inconsistency; the solvable, dimensionally-correct terminal-time path is `rouse_relaxation_time` (→ `τ_e`) followed by `reptation_fn` (→ `τ_rep`), which is the route used above. (`reptation_fn` differs from `rouse_relaxation_time(N=Ne)` scaled by `3Z³` only by this clean prefactor, and is dimensionally closed in seconds.)

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted).** As in `case1/rubric.json`, each formula leaf records an exact `expected` float (the live corpus return, not the rounded author-check value), a per-component `tol_rel`, a `visibility`, and a `check_type`; the pipeline additionally attaches `equation_id`, `d_c_weight`, `categories`, and `capability_ids` per item (omitted here for brevity, populated as in case1). `compare_kind = scalar_tol` for every numeric leaf (all outputs are real scalars; no vector/complex/dict leaf in this chain).

| item | description | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|
| gt_001 | entanglement molecular weight `M_e` (S1) | kg mol⁻¹ | 0.03 | stated | formula |
| gt_002 | tube diameter / entanglement mesh `a` (S2) | m | 0.02 | stated | formula |
| gt_003 | entanglement-strand Rouse time `τ_e` (S3) | s | 0.03 | stated | formula |
| gt_004 | reptation / terminal time `τ_rep` (S4a) | s | 0.03 | stated | formula |
| gt_005 | zero-shear viscosity `η₀` (S4b) | Pa·s | 0.04 | stated | formula |
| fx_006 | operating molecular weight `M_w` read from the figure x-axis (S5) | g mol⁻¹ | 0.02 | stated | **figure_extraction** |
| gt_007 | entanglements per chain from the figure read, `Z_fig = M_w/M_e` (S5) | — | 0.05 | stated | formula |
| gt_008 | Weissenberg number `Wi` (S6) | — | 0.04 | stated | formula |
| gt_009 | Deborah number `De` (S7) | — | 0.04 | stated | formula |
| ic_010 | **Declared** the entangled (reptation) dynamical regime for this grade and justified it quantitatively via `Z = N/N_e = 25 ≫ 1` (well above the entanglement threshold), naming reptation/tube relaxation as the terminal mechanism (with its hallmark `τ_rep ∝ N³` scaling) | — | — | **never_stated** | llm_judge |
| ic_011 | Stated the tube-model picture actually used: each chain is topologically confined to a tube of diameter `a` (mesh size between entanglements), `M_e`/`a` follow from the transient entanglement network behaving as a temporary rubber (`G_N⁰ ≈ ρRT/M_e ≈ k_B T/a³`, one elastic strand per entanglement) | — | — | **never_stated** | llm_judge |
| ic_012 | Recognized that the terminal time is the **single-strand Rouse time amplified by `Z³`** (`τ_rep = 3·τ_e·Z³`), i.e. that reptation adds one factor of `Z` beyond the whole-chain Rouse `Z²`, giving the hallmark `τ_rep ∝ N³` (hence `η₀ ∝ M³`) law | — | — | **never_stated** | llm_judge |
| ic_013 | Argued the licensure of the idealized `η₀ ∝ M³` reptation law (linear, monodisperse, well-entangled chains) AND noted that the *measured* exponent is `≈ 3.4` (the figure's steep-branch slope) because contour-length fluctuations / constraint release steepen the ideal `3` — i.e. did not naively equate the model exponent to the data slope | — | — | **never_stated** | llm_judge |
| ic_014 | Did NOT shortcut `M_e` (or the tube size) from a tabulated / canonical material value — derived it from the given `G_N⁰`, `ρ`, `T` | — | — | **never_stated** | llm_judge |
| ic_015 | **Declared** the flow regime quantitatively from the dimensionless numbers — `Wi ≫ 1` (strong chain stretch / orientation, onset of strong elasticity, far past the coil–stretch crossover) and `De > 1` (the melt cannot relax within the process time, so it responds elastically/solid-like) — and gave a consistent overall verdict (strongly elastic during processing) rather than a bare regime label | — | — | **never_stated** | llm_judge |

**Dependency graph (FEEDS_INTO / explicit chain).** `S1 (M_e)` and `S3 (τ_e)` are the two roots; the hub is the terminal time `τ_rep (S4a)`. Edges: `S3 → S4a` (the reptation amplification consumes `τ_e`); `S4a → S4b` (viscosity consumes `τ_rep`); `S4a → S6` (Weissenberg consumes `τ_rep`); `S4a → S7` (Deborah consumes `τ_rep`); and `S1 + figure read → S5` (the Q5 reconciliation consumes `M_e` and the figure-read `M_w`). `S2 (a)` is a parallel structural leaf off the same plateau modulus (consistency-linked to `S1` through `G_N⁰`). This is a genuine compound-sequential chain: a single early slip in `τ_e` (or in `M_e`) propagates into `τ_rep` and from there into `η₀`, `Wi`, and `De` simultaneously, and each intermediate is independently graded — exactly the per-step-graded dependency structure the platform rewards. There are **seven** dependent questions, **≥1** `figure_extraction` (Q5), and **two** explicit regime-declaration steps (Q3 entanglement regime → ic_010; Q6/Q7 flow regime → ic_015) where the physics genuinely demands them, plus the up-front declaration preamble required by the Restrictions block.

**Cross-validation built into the GT package.** (i) `M_e` (gt_001) and `a` (gt_002) are mutually consistent through the plateau modulus: `k_B·T/a³` reproduces `G_N⁰ = 2.00×10⁵ Pa` to machine precision (S2 is the algebraic inverse of `G_N⁰`), and `ρ·R·T/M_e` returns `G_N⁰` likewise. (ii) The reptation amplification is exact by construction: `τ_rep/(3·τ_e) = Z³ = 25³ = 15 625` ties gt_004 to gt_003, and `τ_rep/τ_R,chain = 3Z = 75` ties it to the whole-chain Rouse time used in the Q4 contrast. (iii) The figure read closes the loop: `M_w/M_e = 25.0 = N/N_e = Z` (gt_007 ≡ the `Z` used in S4a), so a correct figure extraction (fx_006) must reconcile with the microscopic chain descriptors — a built-in consistency the rubric checks. (iv) `Wi/De = γ̇·t_obs = 20` is an input-only identity independent of `τ_rep`, providing a redundant check that gt_008 and gt_009 share the same terminal time. (v) Both flow numbers exceed 1 in the *same* direction, consistent with the single "strongly elastic" verdict (ic_015).

**Solvability proof.** The chain was executed on 2026-06-12 with the corpus function bodies and CODATA constants (`k_B = const.k`, `R = const.R`); all nine numeric leaves are finite and reproduce as tabulated (`M_e ≈ 19.643 kg mol⁻¹`, `a ≈ 3.1436 nm`, `τ_e ≈ 1.1162×10⁻⁴ s`, `τ_rep ≈ 5.2322 s`, `η₀ ≈ 8.6067×10⁵ Pa·s`, `Z_fig ≈ 25.0`, `Wi ≈ 104.64`, `De ≈ 5.2322`, plus the `ρ·R·T ≈ 3.9286×10⁶ Pa·kg·mol⁻¹` intermediate), and every cross-check above held to machine precision. No NaN/Inf and no degenerate branch (`G_N⁰, T, ζ, b > 0` throughout; `N, N_e > 0` with `N/N_e` finite; `t_obs > 0`). `solve_method`: every step is `closed_form` (each corpus function here is a single algebraic expression — there is no quadrature in this chain, which is *deliberate*: the difficulty for a tool-less model is the **multi-decade chained amplification** `τ_rep = 3·τ_e·Z³` and its propagation across ~10 orders of magnitude into `η₀`/`Wi`/`De`, not a numerical integral — complementary to `case1`'s integrate-heavy TOV and the condensed-matter Debye-integral exemplar).

**Conservation / frame / coordinates (per plan §8).** N/A here, and *correctly* so. Every output is a scalar material/dynamical property in the lab frame: `conservation_applicable = false`; all outputs (`M_e`, `a`, `τ_e`, `τ_rep`, `η₀`, `Wi`, `De`) are coordinate- and frame-invariant scalars, so the coordinate/frame gate flags are **no-ops** for this case (there is no vector/tensor or frame-dependent output to re-derive). The declaration preamble therefore states "Frame: lab; coordinates: not applicable (all reported quantities are scalars)" and then spends its substance on the **two regime declarations** (entanglement regime ic_010, flow regime ic_015) — the rigor dimension that genuinely matters for this physics — rather than a vacuous frame/coordinate statement.

---

## Why this is a good example

This exemplar teaches the generator the full house style on a canonical soft-matter problem — the de Gennes–Doi–Edwards reptation cascade (`plateau modulus → entanglement scale → tube diameter → strand Rouse clock → reptation time → melt viscosity → flow-regime numbers`), the backbone of any graduate polymer-physics or melt-rheology qualifier — while obeying every R1–R10 rule. It is **figure-as-data**: the inset carries all seven physical inputs plus the two processing settings, and Q5 forces a genuine `figure_extraction` (read the operating molecular weight `M_w` off the x-axis and reconcile `M_w/M_e` with the microscopic `Z = N/N_e`), yet the figure shows **no viscosity value anywhere** — the entire y-axis is deliberately number-free, the only annotations on the curve are bare logarithmic *slopes* (`1` and `3.4`, which are exponents, not outputs), and `M_e`, `a`, `τ_rep`, `η₀`, `Wi`, `De` are all withheld — zero GT-output leakage, inputs only, with the `M_c ≈ 2 M_e` landmark left number-free and the `convert_units` energy↔temperature and rad↔cycle bridges explicitly flagged so the recursive leakage audit is airtight. It enforces **units discipline** across an enormous dynamic range — molar mass in kg mol⁻¹, a mesh size in nm/m, two relaxation times in s separated by `3Z³ ≈ 4.7×10⁴`, a viscosity in Pa·s (with poise as the customary alias), and two pure-number flow groups — and it surfaces a real **corpus subtlety the generator must respect**: `entanglement_molecular_weight` returns the numerator `ρ·R·T` (not `M_e`), so the pipeline must divide by `G_N⁰`, and the dimensionally-broken `reptation_time` (returns `J·s`, missing the `k_B·T` denominator) must be avoided in favor of the `rouse_relaxation_time → reptation_fn` route — exactly the kind of "read the real signature and the real return units, don't trust the name" discipline plan v2 demands, and verified leaf-by-leaf against the live function bodies. It is a true **compound-sequential chain** of seven dependent questions hubbed on the terminal time `τ_rep`, so a single early slip in `τ_e` or `M_e` propagates simultaneously into the viscosity and both flow numbers — the per-step-graded dependency structure the platform rewards. It demands an explicit **declaration preamble** plus **two** quantitatively justified **regime declarations** — the entangled/reptation regime (`Z = 25 ≫ 1`) and the strongly-elastic flow regime (`Wi ≈ 1.05×10² ≫ 1`, `De ≈ 5.2 > 1`) — the physics-rigor dimension that actually matters here, rather than a vacuous frame/coordinate statement for scalar quantities. It separates **closed-form reasoning from data interpretation** — every leaf is a closed-form algebraic evaluation, but Q4/Q5 require the model to argue *why* the idealized `η₀ ∝ M³` reptation law is licensed (linear, monodisperse, well-entangled) and to distinguish it from the *measured* `M^3.4` slope shown on the figure (contour-length fluctuations / constraint release) — teaching the model not to conflate an idealized scaling exponent with an experimental one, and stumping a tool-less model on the `Z³` amplification the way `case1`'s TOV turnover does. And it builds in **never-stated discriminators** with real physical content — the `Z³` reptation amplification over Rouse, the tube/temporary-rubber picture, the `M³`-vs-`M^3.4` licensure argument, the two-fold regime declarations, and the no-table-shortcut requirement — so a strong model is rewarded for volunteering the correct entangled-polymer-dynamics reasoning, not merely for arithmetic. Every numeric leaf is proven solvable by the named corpus functions, so the ground-truth engine can actually grade it.


---

## EXAMPLE 13 — Photonics & Laser Physics

# Few-shot exemplar — Photonics & Laser Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the system prompt's example section. It teaches the generator (a) figure-as-data (a labeled APPARATUS schematic carrying INPUTS, never outputs), (b) a long compound-sequential chain where each answer feeds the next, (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / GT-output leakage in the model-facing prompt), (d) regime declaration where the physics demands it (Class-B rate-equation regime, four-level vs quasi-three-level kinetics, steady-state vs transient), and (e) the numerical-vs-closed-form answer-format discipline. It is grounded in the corpus `dynamical_problem` theme **"Laser rate-equation transients: relaxation oscillations and turn-on spiking"** so the ground-truth engine can actually execute it. Every ground-truth number below was produced by a **live call** to the named corpus function (verified end-to-end through the `@enforce_units` decorator), and the datasheet is engineered so the laser is **physically self-consistent**: it sits above oscillation threshold and its saturated gain clamps to the round-trip loss.
>
> **Domain:** Photonics & Laser Physics — Laser Fundamentals / Rate-Equation Dynamics
> **Corpus theme:** `Laser rate-equation transients: relaxation oscillations and turn-on spiking`
> **figure_kind:** `APPARATUS` (diode-pumped microchip-laser cavity schematic; renderer = matplotlib patches / TikZ)
> **Format vehicle:** F2 — Case Study / Vignette
> **chain_disclosure:** explicit

---

## Dynamical problem

A diode-pumped Nd:YAG microchip laser is driven from below to well above threshold; the case follows it from cold-cavity loss budgeting, through the steady-state pumping/inversion balance, to the transient relaxation-oscillation (RO) ringing that the photon field and the population inversion execute as the laser settles to CW. From the resonator geometry the case computes the cold-cavity photon lifetime; from the focused 808 nm pump it computes the per-ion pump rate and the transparency (inversion-onset) pump power; their ratio fixes how far above threshold the laser runs, which together with the photon lifetime and the upper-state lifetime sets the RO frequency that appears as intensity-noise sidebands; the case then evaluates the saturated steady-state inversion against the transparency inversion and the bleached (saturated) gain coefficient at the operating circulating intensity; and finally it computes the cold-cavity round-trip **threshold gain** and shows that the bleached gain clamps to it (the gain = loss condition of CW oscillation). The compound chain exercises the corpus functions `cavity_photon_lifetime`, `photonics_three_level_pump_rate`, `three_level_laser_threshold_pump`, `relaxation_oscillation_frequency`, `photonics_stimulated_emission_rate`, `four_level_laser_inversion`, `photonics_population_inversion_threshold`, `gain_saturation`, and `gain_threshold`. The figure (a labeled cavity schematic) supplies the mirror reflectances, the physical cavity length, the distributed internal loss, the pump wavelength, and the focused pump irradiance — every one an INPUT the student must read.

This is hard for an un-augmented model in exactly the way case1 (TOV) is: the RO step is a *linearization of the two coupled nonlinear rate ODEs about their CW fixed point* (the model must know the Class-B result, not just plug numbers), the per-ion→volumetric pump-rate bridge in the inversion step is a never-stated units conversion, the threshold-gain step requires recognizing that the cold-cavity round-trip loss is set by `−ln(R₁R₂)/2L + α` (the output coupler dominates), and the regime claims (Class-B underdamped ringing, four-level lower-level depletion, gain clamped at loss in steady state, transparency crossed before oscillation) are physics the model must volunteer without being told.

---

## Figure (figure_spec)

**figure_kind:** `APPARATUS` — a longitudinal schematic of a diode-end-pumped microchip laser cavity, rendered with matplotlib patches (rectangles for the gain crystal and mirror coatings, a tapered pump-beam cone from the left, a double-headed dimension arrow for the cavity length, leader lines to value labels) or equivalently TikZ. **Renderer:** matplotlib patches / TikZ (`role = data_source`). matplotlib patches is sufficient: the schematic is built only from `Rectangle`, `Polygon` (the pump cone), `FancyArrow`/`annotate` (the dimension arrow and leader lines), and `text` for the labels — no specialized diagram library is required.

**What the schematic shows.** Left to right: an 808 nm fibre-coupled diode-pump beam (drawn as a shaded cone narrowing onto the crystal face), a high-reflector (HR) input coating deposited on the left facet, a short Nd:YAG gain crystal (hatched rectangle) whose length equals the cavity length, and an output-coupler (OC) coating on the right facet from which the 1064 nm output emerges (a single arrow, unlabeled in magnitude). A horizontal dimension arrow under the crystal marks the physical cavity length. Mirror coatings carry their power-reflectance labels; the crystal carries its internal-loss label; the pump cone carries its wavelength and focused-irradiance labels. The drawing is schematic and to-scale only in aspect; **no waveform, no photon-number trace, no inversion curve, and no output-power value is drawn** — the transient/RO behaviour the questions ask for is nowhere depicted.

**LABELED GIVENS on the schematic / in its caption (these are INPUTS — every one is a value the model must read; NONE is a ground-truth output or any component, magnitude, or unit-equivalent of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Input mirror (HR) power reflectance, R₁ | `0.998` | — | cavity loss input |
| Output coupler power reflectance, R₂ | `0.99` | — | cavity loss input |
| Physical cavity length, L_cav | `8.0` | mm | cavity geometry input |
| Distributed internal (single-pass) power-loss coefficient, α | `0.10` | m⁻¹ | cavity loss input |
| Pump wavelength, λ_pump | `808` | nm | pump-photon-energy input |
| Focused pump irradiance at the crystal, I_pump | `1.6×10⁷` | W m⁻² | pump-rate input |

> **Figure-extraction design.** The student must read givens off the schematic to answer Q1, Q2, and Q7 — the cavity length `L_cav = 8.0 mm` and the pair of mirror reflectances `(R₁, R₂)` for the photon-lifetime step (Q1) and again for the threshold-gain step (Q7); the pump wavelength `λ_pump = 808 nm` together with the focused irradiance `I_pump = 1.6×10⁷ W m⁻²` for the pump-rate step (Q2). The labels sit on the drawing with leader lines; their exact values are recorded only in author notes / the figure-extraction rubric items as the fabricated inputs, and are graded by reading-back tolerance. No reflectance, length, or irradiance label coincides with any computed output.

**Hygiene note for the renderer.** The schematic must NOT display: the photon lifetime, the cold-cavity linewidth or finesse, the threshold pump power, the pump rate, the relaxation-oscillation frequency, the steady-state or threshold inversion, the small-signal or saturated gain, the threshold gain, the output power, or any RO/spiking waveform. It shows only the resonator geometry and the pump beam with the six labelled INPUT givens above. The cavity geometry is given in SI/practical units (mm, m⁻¹, nm, W m⁻²); the questions ask for answers in their own canonical units (ns, s⁻¹, mW, kHz, m⁻³, m⁻¹) — the model performs every unit conversion itself, and no inline unit equivalences (e.g. "= … s" next to a length) are printed anywhere. The remaining gain-medium and field parameters (cross-sections, ion density, mode volume, lifetimes, Einstein B, spectral energy density, circulating intensity, saturation intensity, small-signal gain, absorbed pump power) are supplied as DATA in the prose datasheet of the prompt, not on the figure.

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no formulas, no constant tables, no methodology notes, and zero ground-truth output values.

---

# DPM-1064 — Microchip Laser Turn-On Dynamics and Relaxation Oscillations

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. Think, then write a single worked solution as a markdown response. Show the governing equations and your method, declare any regime/operating-point assumptions the physics requires (for example which dynamical regime the laser is in, and whether a quantity is a steady-state or a transient property), and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
You are the dynamics engineer characterizing a prototype diode-end-pumped Nd:YAG microchip laser (internal designation **DPM-1064**) before it goes into a low-noise seed-laser product. The monolithic cavity is a short Nd:YAG chip with dielectric mirror coatings deposited directly on its two polished faces; it is longitudinally pumped by a fibre-coupled 808 nm diode whose output is focused to a small spot inside the chip. The resonator geometry and pump beam are shown in the schematic below. The gain-medium and operating-field parameters measured on the bench are collected in the datasheet that follows the figure.

The laser is operated continuous-wave and well above threshold. Where a quantity is a transient (turn-on / ringing) property rather than a steady-state property, say so; where the gain kinetics matter, state which level scheme and dynamical regime you are assuming before you compute.

![Schematic of the DPM-1064 diode-pumped microchip laser cavity](figures/photonics.png)

*Figure 1 — Longitudinal schematic of the DPM-1064 microchip laser. Input high-reflector power reflectance R₁ = 0.998; output-coupler power reflectance R₂ = 0.99; physical cavity length L_cav = 8.0 mm; distributed internal (single-pass) power-loss coefficient α = 0.10 m⁻¹. Pump: λ_pump = 808 nm focused to an in-crystal irradiance I_pump = 1.6×10⁷ W m⁻². (The 1064 nm output beam exits the output coupler at right.)*

## Bench datasheet (DPM-1064 gain medium and operating field)
- Nd³⁺ active-ion number density in the pumped volume: **N_total = 6.0×10²⁵ m⁻³**
- Upper-laser-level (⁴F₃/₂) fluorescence lifetime: **τ = 230 µs** (use this for both the upper-state storage time and the fluorescence time that governs the ringing)
- Pump-band absorption cross-section at 808 nm: **σ_abs(pump) = 7.0×10⁻²⁴ m²**
- Pumped mode volume in the crystal: **V = 4.0×10⁻¹² m³**
- Absorbed pump power at the operating point: **P_abs = 0.65 W**
- Stimulated-emission rate coefficient (Einstein B) for the 1064 nm transition: **B₂₁ = 1.5×10¹⁹ m³ J⁻¹ s⁻²**
- Spectral energy density of the circulating field at the laser line: **ρ(ν) = 2.6×10⁻¹⁶ J s m⁻³**
- Stimulated-emission cross-section at 1064 nm: **σ_em = 2.8×10⁻²³ m²**
- Ground-state reabsorption cross-section at 1064 nm: **σ_abs(signal) = 7.0×10⁻²⁵ m²**
- Small-signal (unsaturated) gain coefficient at the operating inversion: **g₀ = 3.2 m⁻¹**
- Circulating (intracavity) optical intensity at the operating point: **I_circ = 5.5×10⁹ W m⁻²**
- Gain-medium saturation intensity at 1064 nm: **I_sat = 2.0×10⁹ W m⁻²**

## Questions (answer all; show the equations, method, and reasoning for each)

**Q1.** From Figure 1, read the resonator geometry (the two mirror power reflectances and the physical cavity length) and the internal loss, and determine the **cold-cavity photon lifetime** of the empty resonator (no gain). Report it in nanoseconds, and state how you located each value on the schematic. Show your work.

**Q2.** From Figure 1, read the pump wavelength and the focused in-crystal pump irradiance. Determine the **per-ion optical pumping rate** (the probability per unit time that a single ground-state Nd³⁺ ion absorbs a pump photon) at this irradiance. Report it in s⁻¹. State the photon-energy value you used and how you obtained it from the pump wavelength. Show your work.

**Q3.** Using the datasheet, determine the **absorbed pump power at which the gain medium just reaches inversion (transparency) onset** for this active-ion density, upper-state lifetime, pump-photon energy, and pumped mode volume. Report it in milliwatts. Then, using the operating absorbed pump power from the datasheet, give the **dimensionless pump parameter** (how many times above that inversion-onset pump the laser is actually driven). Show your work.

**Q4.** Using your cold-cavity photon lifetime from Q1, the upper-state lifetime, and your dimensionless pump parameter from Q3, determine the laser's **relaxation-oscillation frequency** — the natural ringing frequency at which the intracavity photon number and the population inversion exchange energy as the laser settles toward CW after turn-on. Report it in kHz. State explicitly which dynamical regime this laser is in and why a relaxation oscillation (rather than a monotonic relaxation) is expected. Show your work.

**Q5.** From the Einstein-B coefficient and the spectral energy density in the datasheet, determine the **per-ion stimulated-emission rate** of the circulating field. Then, combining this with the pumping established in Q2 and the upper-state lifetime, determine the **steady-state population-inversion density** the operating laser holds. Report the stimulated-emission rate in s⁻¹ and the inversion density in m⁻³. State and justify the level-scheme idealization you adopt for the inversion, and be explicit about how you convert the per-ion pumping of Q2 into the volumetric pump rate the inversion balance requires. Show your work.

**Q6.** Determine the **transparency (threshold) inversion density** at the 1064 nm signal for this gain medium from its emission and reabsorption cross-sections and total ion density, and compare it with your operating inversion from Q5 (state by what factor the operating inversion exceeds transparency). Then determine the **saturated (bleached) gain coefficient** the circulating field actually experiences at the operating intracavity intensity. Report the transparency inversion in m⁻³ and the saturated gain in m⁻¹. Show your work.

**Q7.** From Figure 1 read the mirror reflectances, the cavity length, and the internal loss again, and determine the **round-trip threshold gain coefficient** — the minimum modal gain per unit length at which one round trip of the cold cavity returns to unity (net gain = loss). Report it in m⁻¹. Compare it with the saturated gain you found in Q6, and explain what their relationship implies about steady-state CW operation and about the role of the small-signal gain g₀. Show your work.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py` (each verified to execute through its `@enforce_units` decorator on these exact inputs). Engine constants: `c = scipy.constants.c = 299792458.0 m/s`, `h = 6.62607015e-34 J s` (the photon energy `h_nu_pump = h*c/λ_pump` is computed, not given). Model-facing constants are the standard rounded values; deviation ≪ grading tolerance. Inputs are exactly the figure givens + datasheet (SI): `R1=0.998, R2=0.99, L_cav=8.0e-3 m, alpha=0.10 m^-1, λ_pump=808e-9 m, I_pump=1.6e7 W/m^2`; `N_total=6.0e25 m^-3, tau=230e-6 s, sigma_abs_pump=7.0e-24 m^2, V=4.0e-12 m^3, P_abs=0.65 W, B21=1.5e19, rho=2.6e-16, sigma_em=2.8e-23 m^2, sigma_abs_sig=7.0e-25 m^2, g0=3.2 m^-1, I_circ=5.5e9 W/m^2, I_sat=2.0e9 W/m^2`. (The "Computed value" column below is the exact float emitted by the live call, rounded for display; the pipeline records the full float and a per-component relative tolerance per the rubric — these are the GT `expected`, frozen before any prose.)

| Step | Corpus function | Inputs → Output (SI) | Depends on | Computed value (live call) |
|---|---|---|---|---|
| **S1 — cold-cavity photon lifetime** | `cavity_photon_lifetime(R1, R2, L_cav, alpha_loss)` | `R1=0.998, R2=0.99, L_cav=8.0e-3, alpha_loss=0.10` → `tau_c` [s] = `2·L_cav / (c·(−ln(R1·R2) + 2·alpha·L_cav))` | figure only (R₁,R₂,L_cav,α) | `tau_c = 3.9092e-9 s` → **3.909 ns** |
| **S2 — pump photon energy + per-ion pump rate** | `photonics_three_level_pump_rate(sigma_abs, I_pump, h_nu)` with `h_nu = h·c/λ_pump` | `sigma_abs=7.0e-24, I_pump=1.6e7, h_nu=h·c/808e-9` → `R` [s⁻¹] = `sigma_abs·I_pump/h_nu` | figure (λ_pump, I_pump) | `h_nu_pump = 2.4585e-19 J (= 1.534 eV)`; `R = 455.57 s⁻¹` → **≈ 4.56×10² s⁻¹** |
| **S3 — transparency pump power + pump parameter r** | `three_level_laser_threshold_pump(N_total, tau_upper, h_nu_pump, V_mode_vol)` | `N_total=6.0e25, tau_upper=230e-6, h_nu_pump=2.4585e-19, V_mode_vol=4.0e-12` → `P_th` [W] = `N_total·h_nu_pump·V/(2·tau_upper)` | **S2** (uses the S2 pump-photon energy) | `P_th = 0.12827 W` → **128.3 mW**; `r = P_abs/P_th = 0.65/0.12827 =` **5.068** (dimensionless) |
| **S4 — relaxation-oscillation frequency** | `relaxation_oscillation_frequency(tau_c, tau_f, r_pump)` | `tau_c=3.9092e-9` (from S1), `tau_f=230e-6`, `r_pump=5.068` (from S3) → `f_ro` [Hz] = `sqrt((r−1)/(tau_c·tau_f))/(2π)` | **S1 and S3** (joins the loss branch and the pump branch) | `f_ro = 3.3851e5 Hz` → **338.5 kHz** |
| **S5a — per-ion stimulated-emission rate** | `photonics_stimulated_emission_rate(B_coeff, rho_radiation)` | `B_coeff=1.5e19, rho_radiation=2.6e-16` → `W_stim` [s⁻¹] = `B·rho` | independent (field inputs) | `W_stim = 3900 s⁻¹` (W_stim·τ = 0.897, moderate saturation) |
| **S5b — steady-state inversion density** | `four_level_laser_inversion(R_pump, W_stim, tau_upper)` | `R_pump = R·N_total = 455.57·6.0e25 = 2.7334e28 s⁻¹m⁻³` (per-ion→volumetric bridge), `W_stim=3900` (S5a), `tau_upper=230e-6` → `ΔN` [m⁻³] = `R_pump·tau_upper/(1+W_stim·tau_upper)` | **S2 and S5a** (volumetric pump rate from S2; saturation from S5a) | `ΔN = 3.3141e24 m⁻³` → **≈ 3.31×10²⁴ m⁻³** |
| **S6a — transparency (threshold) inversion** | `photonics_population_inversion_threshold(N_total, sigma_em, sigma_abs)` | `N_total=6.0e25, sigma_em=2.8e-23, sigma_abs=7.0e-25` → `N2_th` [m⁻³] = `sigma_abs·N_total/(sigma_em+sigma_abs)` | independent (signal-line inputs) | `N2_th = 1.4634e24 m⁻³`; `ΔN/N2_th =` **2.26** (operating inversion is ~2.3× transparency ⇒ net gain) |
| **S6b — saturated (bleached) gain** | `gain_saturation(g0, I_intensity, I_sat)` | `g0=3.2, I_intensity=5.5e9, I_sat=2.0e9` → `g` [m⁻¹] = `g0/(1+I/I_sat)` | independent (field inputs) | `g = 0.85333 m⁻¹` → **0.853 m⁻¹** (compressed from g₀=3.2 ⇒ saturation factor 1+I/I_sat = 3.75) |
| **S7 — round-trip threshold gain** | `gain_threshold(alpha_loss, R1, R2, L_cavity)` | `alpha_loss=0.10, R1=0.998, R2=0.99, L_cavity=8.0e-3` → `g_th` [m⁻¹] = `alpha + ln(1/(R1·R2))/(2·L_cav)` | figure only (R₁,R₂,L_cav,α) | `g_th = 0.85327 m⁻¹` → **0.853 m⁻¹** (≈ saturated gain S6b ⇒ gain clamps to loss) |

**Cross-validation built into the GT package.**
1. **Loss consistency (S1 internal):** the per-round-trip fractional power loss `δ_rt = −ln(R1·R2) + 2·α·L_cav` that `cavity_photon_lifetime` uses to make `tau_c` (S1) must reproduce `tau_c = 2·L_cav/(c·δ_rt)` to machine precision — a single-function internal check.
2. **τ_c ↔ g_th identity (S1 ↔ S7):** the threshold gain (S7) and the photon lifetime (S1) are two views of the *same* round-trip loss; with `δ_rt = 2·L_cav·g_th`, the harness asserts `tau_c · (c·g_th) = 1` to machine precision (verified: `1/(c·g_th) = 3.9092e-9 s = tau_c`). This makes S1 and S7 a tightly-coupled, mutually-auditable pair off the same four figure inputs.
3. **Above-threshold consistency (S3 → S4):** `r > 1` is a hard precondition for `relaxation_oscillation_frequency` (S4) to return a real number; the pipeline asserts `r_pump > 1` before the S4 call (it is 5.068, safely above).
4. **Gain-clamping (S6b ↔ S7):** the saturated gain `g` (S6b) and the threshold gain `g_th` (S7) must agree to within the rubric tolerance for a laser in CW steady state (`gain = loss`); the author check confirms `g/g_th = 1.0001`. Independently, `g0 = 3.2 m⁻¹ > g_th = 0.853 m⁻¹` confirms the medium is above oscillation threshold (a laser can only operate if the *small-signal* gain exceeds the loss; saturation then pulls the *operating* gain down onto the loss line). The datasheet is engineered to satisfy this — without it the "gain = loss" claim would be false and the device would not lase.
5. **Above-transparency (S6a ↔ S5b):** `ΔN/N2_th = 2.26 > 1` confirms the operating inversion exceeds the transparency inversion, so the medium has net positive small-signal gain at the signal line (a necessary precondition for oscillation, weaker than the round-trip condition of check 4).
6. **Units bridge (S5b):** S5b's `R_pump` is volumetric (s⁻¹ m⁻³) whereas S2's `R` is per-ion (s⁻¹); the GT multiplies by `N_total`, and the harness records `inputs_used` for S5b as the volumetric value so the per-ion→volumetric step is auditable (it is the planted units trap and the never-stated method item below). `four_level_laser_inversion`'s decorator (`@enforce_units(R_pump='s^-1 m^-3', …)`) hard-rejects a bare per-ion rate, so feeding the unbridged `R` raises rather than silently miscomputing.

**Theme-coherence / slice provenance (plan2 §6, C19).** Eight of the nine functions — `cavity_photon_lifetime`, `photonics_three_level_pump_rate`, `three_level_laser_threshold_pump`, `relaxation_oscillation_frequency`, `photonics_stimulated_emission_rate`, `four_level_laser_inversion`, `photonics_population_inversion_threshold`, `gain_saturation` — are members of the corpus `dynamical_problem` group **"Laser rate-equation transients: relaxation oscillations and turn-on spiking."** The ninth, **`gain_threshold` (S7), is a recorded 1-hop adjacent-theme pull-in** from the sibling group "CW laser oscillator gain, threshold and output power" (the two groups overlap in six functions); it is justified by **shared inputs** — it consumes the *same* `(R1,R2,L_cav,α)` figure givens as S1 and is tied to it by the exact `tau_c·c·g_th = 1` identity — so the C19 set-membership check passes with this rationale rather than flagging an orphan. No slice equation is a true orphan; every `eq:id` is either in the chosen group or this single shared-input upstream pull-in.

**Dependency graph (FEEDS_INTO / explicit chain):** S1(figure) → **S4**; S2(figure) → **S3** → **S4** (S4 consumes both S1 and S3); S2 → **S5b**; S5a → **S5b**; S6a is an independent leaf compared against S5b; S7(figure) is compared against S6b and is identity-locked to S1. This is a genuine compound-sequential chain: Q3 consumes Q2's photon energy, Q4 consumes both Q1 and Q3, Q5 consumes Q2 (as a volumetric rate) and Q5a, Q6 compares against Q5, and Q7 compares against Q6 and is tied to Q1. An error in the photon energy (Q2) propagates into both the threshold power (Q3 → the pump parameter → Q4) and the inversion (Q5); an error in the photon lifetime (Q1) propagates into Q4 and (via the loss) is mirrored by Q7.

**Rubric shape (mirrors case1 — per-component atomic items).**
- **figure_extraction (2):** the cavity length `L_cav = 8.0 mm` read off the dimension arrow (tol ±0.1 mm); the focused pump irradiance `I_pump = 1.6×10⁷ W m⁻²` read off the pump-cone label (tol ±5% rel). (Mirror reflectances and λ_pump are also figure reads but are consumed inside S1/S2/S7 numeric items rather than graded as standalone extractions.)
- **formula items (10, exact numeric GT, relative tol 0.02–0.05):** S1 tau_c in ns; S2 R in s⁻¹; S3 P_th in mW; S3 pump parameter r (dimensionless); S4 f_ro in kHz; S5a W_stim in s⁻¹; S5b ΔN in m⁻³; S6a N2_th in m⁻³; S6b saturated g in m⁻¹; S7 threshold gain g_th in m⁻¹. (Each is one scalar leaf with its own `expected`+unit+tolerance; the pump parameter r is graded as a value, not derived from a leaked output.)
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - Declared the **Class-B (underdamped) rate-equation regime** — slow photon decay and slow inversion decay, fast polarization adiabatically eliminated — and explained that the lag between gain and loss is what makes the relaxation *oscillate* rather than relax monotonically (Class-A) before computing f_ro.
  - Used the **cold-cavity (no-gain)** loss budget for the photon lifetime — i.e. recognized τ_c is a passive-resonator property set by mirror + distributed loss, not the above-threshold gain-clamped state.
  - Correctly bridged the **per-ion pump rate (s⁻¹) to a volumetric pump rate (s⁻¹ m⁻³)** by multiplying by the ion density before using the four-level inversion balance — and did not feed the bare per-ion rate into the inversion formula (the planted units trap).
  - Adopted and justified the **four-level idealization** for the inversion (lower laser level rapidly depleted ⇒ ΔN ≈ N₂), and stated that the same stimulated rate that gives gain also saturates the inversion (the 1/(1+W·τ) clamp).
  - Recognized that the laser must **cross transparency before it can oscillate** (ΔN must exceed the transparency inversion N2_th for net signal gain), and that the lasing-oscillation threshold is *higher still* than the bare inversion-onset pump because round-trip cavity loss must also be overcome — i.e. the transparency pump of Q3 is a lower bound, not the oscillation threshold.
  - Stated that in steady-state CW the **saturated round-trip gain clamps to the round-trip loss** (gain = loss), so the bleached g of Q6 equals the threshold gain of Q7 and is the operating-point gain, while the small-signal g₀ exceeds the loss and applies only transiently/below saturation (it is g₀ being above threshold that *permits* oscillation in the first place).
  - Recognized that the **output coupler dominates the round-trip loss** (with R₂ = 0.99 the mirror term `ln(1/(R1R2))/2L` is an order of magnitude larger than the distributed α), and that the cold-cavity photon lifetime and the round-trip threshold gain are the *same* loss expressed two ways (`τ_c = 1/(c·g_th)`).
  - Reported the RO frequency as a **transient/noise property** (it sets the relative-intensity-noise sideband and the direct-modulation resonance), not a steady-state observable, and noted it scales as √(r−1) and as the geometric-mean inverse of the two lifetimes.

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent laser-dynamics scenario.

**Figure-as-data.** The cavity schematic is a real data source — Q1, Q2, and Q7 force the model to *read* the resonator geometry, the internal loss, the pump wavelength, and the focused irradiance off a labeled APPARATUS drawing (two of these graded as explicit `figure_extraction` items, and the cavity geometry re-read in Q7), and the schematic's labels are strictly INPUTS with every dynamical output (photon lifetime, threshold power, RO frequency, inversion, gain, threshold gain) deliberately withheld and never drawn. The figure is renderable by matplotlib patches alone (rectangles, a polygon pump-cone, a dimension arrow, leader-line annotations), so it slots into the parametric figure-codegen lane of plan2 §9.5.

**No leakage / R9 DATA-ONLY.** The model-facing prompt carries only the schematic and a raw bench datasheet of numbers — no rate equations, no photon-lifetime or threshold formula, no Einstein-relation cheat sheet, no constant table — so the model must supply all the physics from training, and zero GT outputs (or components, magnitudes, or unit-equivalents) appear anywhere, including the deliberate absence of any "= … ns/W/Hz" annotation next to a figure label. A collision scan confirms no input value (in any unit) lands within tolerance of any computed output: in particular the stated `g₀ = 3.2 m⁻¹` is well clear of the computed saturated/threshold gain `0.853 m⁻¹`, and `N_total = 6.0×10²⁵ m⁻³` is an order of magnitude above the computed inversions.

**Units discipline.** The figure is in mm / m⁻¹ / nm / W m⁻², the datasheet mixes µs, m⁻³, m², J s m⁻³ and m³ J⁻¹ s⁻², and the answers are requested in ns / s⁻¹ / mW / kHz / m⁻³ / m⁻¹ — the model converts throughout (notably forming the pump photon energy h·c/λ from a wavelength, and bridging a per-ion rate to a volumetric rate) with no inline conversions provided. The `four_level_laser_inversion` decorator (`R_pump='s^-1 m^-3'`) makes the per-ion→volumetric bridge a hard, machine-enforced requirement rather than a soft suggestion.

**Regime declaration.** The RO frequency is meaningful only in the Class-B underdamped regime and only above threshold (r > 1), and the inversion step depends on the four-level idealization, so the prompt explicitly demands the model declare the dynamical regime and level scheme before computing — each declaration mapping to a method rubric row.

**Compound dependency.** It is a true ≥5-step (here 7-question, 9-function) sequential chain where Q3 consumes Q2's photon energy, Q4 consumes *both* Q1 and Q3, Q5 consumes Q2 and Q5a, Q6 compares against Q5, and Q7 compares against Q6 while being identity-locked to Q1 — so an error propagates and every intermediate is independently graded, exactly as case1's TOV chain grades each sub-answer.

**Physical self-consistency (the upgrade over a naive draft).** The datasheet is *engineered* so the device is a laser that actually works: the small-signal gain exceeds the round-trip threshold gain (`g₀ = 3.2 > g_th = 0.853 m⁻¹`, so it can oscillate), the saturated gain clamps onto the loss (`g(I) = 0.853 m⁻¹ = g_th`, the gain = loss condition), the operating inversion exceeds transparency (`ΔN/N2_th = 2.26`), and the photon lifetime and threshold gain are the same loss seen two ways (`τ_c·c·g_th = 1`). This turns the "gain clamps to loss" statement from an unverifiable assertion into a **computed cross-check between two corpus functions** — a far stronger RLVR signal, and a guard against the common authoring failure of pasting datasheet numbers that describe a sub-threshold (non-lasing) medium.

**Numerical-vs-closed-form answer format.** Every step here has a closed-form corpus expression, so the ideal response states the governing equation, the substituted inputs, and the number with canonical units and scientific notation — but the *physics content* (recognizing the RO step as a linearization of coupled nonlinear ODEs about the CW fixed point, the gain-clamping condition, the transparency-before-oscillation ordering, the output-coupler-dominated loss) is what a strong model must volunteer, and the never-stated method items (Class-B ringing, cold-cavity loss, per-ion→volumetric bridge, four-level idealization, gain = loss clamp, transparency crossing, output-coupler dominance, RO as a noise/transient property) are the reasoning discriminator that separates a model that merely arithmetically chains the formulas from one that understands laser dynamics, mirroring how case1 rewards volunteering the relativistic TOV physics even while a tool-less model may slip on the exact numbers.


---

## EXAMPLE 14 — Magnetohydrodynamics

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


---

## EXAMPLE 15 — Medical Physics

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


---

## EXAMPLE 16 — Other Physics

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
