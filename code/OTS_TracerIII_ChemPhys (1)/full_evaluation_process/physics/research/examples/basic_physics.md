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
