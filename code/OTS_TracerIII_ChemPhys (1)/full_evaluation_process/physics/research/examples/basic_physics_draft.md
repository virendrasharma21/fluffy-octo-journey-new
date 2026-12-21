# Few-shot exemplar — Basic Physics (figure-bearing, compound-sequential)

> **What this file is.** ONE gold-standard physics RLVR case, authored to teach the
> generator (`rcgs_v2_system_prompt_physics.md`) what a top-tier *Basic Physics* case looks
> like. It is grounded in a real `dynamical_problem` theme and named corpus functions from
> `data/File/physics_functions_01-06-2026.py`, so the GT engine can actually solve it. It
> obeys the real R1-R10 rules — especially **R9 (prompt_md is DATA ONLY: no formulas,
> derivations, or constant tables)** and **R2 (zero GT-output leakage, including
> unit-equivalents and any component/magnitude of a structured output)**. It carries a
> figure whose labels are **inputs only**, and a chain of **6** follow-up questions, each
> consuming the previous result, one of which is a `figure_extraction` step.

- **domain:** Basic Physics
- **dynamical_problem theme:** `rolling motion and friction-driven slip-to-roll transition`
- **corpus functions exercised (the frozen GT chain):**
  `moment_of_inertia_solid_sphere`, `friction_force_static_max`, `kinetic_friction_force`,
  `friction_force_regime`, `rolling_with_slipping`, `rolling_condition`,
  `rotational_kinetic_energy_basic`
- **figure_kind:** `FREE_BODY` / `MECHANICS` (apparatus sketch of a tilted bowling lane with
  a free-body overlay; renderer = matplotlib patches)
- **chain_disclosure:** `explicit` (questions say "use your result from Q_n")
- **stressors:** none in the model-facing prompt for this exemplar (a clean teaching case,
  like `case1`); the difficulty comes from the hidden physics, the regime declaration, and
  the no-closed-form numerical step. (A production case may layer S1/S6/S11 on top.)

---

## Dynamical problem

A bowling ball is delivered down a lane with a slight downhill tilt. It leaves the hand
**skidding** — moving forward but not yet spinning — so the contact patch slides against the
lane and Coulomb **kinetic** friction acts backward on the translation while its torque
**spins the ball up**. The forward speed falls and the spin rises until the no-slip condition
`v = ωR` is met, after which the ball rolls without slipping the rest of the way to the pins.
The scenario exercises the solid-sphere moment of inertia (`moment_of_inertia_solid_sphere`),
the static-friction ceiling and the kinetic-friction force that actually acts
(`friction_force_static_max`, `kinetic_friction_force`), the regime resolver that decides
whether a contact holds or slips (`friction_force_regime`), the coupled Newton-Euler
integration to the rolling-onset instant (`rolling_with_slipping`, which has **no elementary
closed form on a slope** and must be integrated numerically), the rolling constraint that
ties spin to speed (`rolling_condition`), and the rotational kinetic energy carried in the
spin at rolling onset (`rotational_kinetic_energy_basic`).

---

## Figure (figure_spec)

**figure_kind:** `FREE_BODY` / `MECHANICS` — an apparatus + free-body sketch.
**renderer:** matplotlib (Line2D + `patches.FancyArrow` for force vectors, `patches.Arc` for
the tilt angle; `patches.Circle` for the ball). No data axes. Rendered per case so the
printed labels are *this* case's fabricated input values.

**What the diagram shows (a single panel):**
- A lane drawn as a long straight surface inclined slightly below horizontal, left (foul
  line) to right (pins). A thin dashed horizontal reference line meets the lane at the foul
  line, with an **angle arc** between them labeled with the tilt.
- A ball (circle) sitting on the lane near the foul line, its center marked.
- A short horizontal **velocity arrow** at the center pointing down-lane, labeled with the
  release speed; a curved **"no spin at release"** annotation at the ball (i.e. the release
  angular speed is zero — stated as a label, not a number to compute).
- A downward **weight arrow** from the center; a **normal arrow** perpendicular to the lane
  surface at the contact point; a short **friction arrow** at the contact point pointing
  *up-lane* (opposing the forward skid). These three force arrows are drawn as *directions
  only* — they are NOT annotated with magnitudes (a magnitude label would leak a GT output).
- A small materials callout near the contact patch giving the two surface coefficients.
- A separate labeled box ("Ball") listing the ball's mass and diameter.

**Every labeled given (each is an INPUT, with units — NO ground-truth outputs):**

| Label on figure | Symbol | Value | Unit | Role |
|---|---|---|---|---|
| Lane tilt below horizontal | θ | 1.5 | degrees | incline angle |
| Release speed (down-lane) | v₀ | 8.0 | m/s | initial CM speed |
| Spin at release | ω₀ | "none (released flat)" | — | initial ω = 0 (verbal label, not a value to read as a quantity) |
| Ball mass | m | 6.0 | kg | mass |
| Ball diameter | d | 0.216 | m | gives R = d/2 = 0.108 m |
| Lane–ball static coefficient | μ_s | 0.14 | dimensionless | static-friction ceiling |
| Lane–ball kinetic coefficient | μ_k | 0.10 | dimensionless | sliding friction |

**Leakage audit for the figure (mandatory):** the rolling-onset time, the roll speed, the
spin at rolling onset, the friction force magnitudes, the normal-force magnitude, the
moment of inertia, the dissipated energy, and the rotational kinetic energy are **GT outputs
or intermediates** and appear **nowhere** on the figure — not as a number, not as a
unit-equivalent, not as a magnitude on any arrow. The force arrows carry direction only. The
diameter (not the radius) is printed so even R is a one-step derivation, not a given output.
Use `g = 9.81 m/s²` is **not** printed on the figure or in the prompt as a "constants table";
the model supplies standard gravity from its own training (R9).

*(Figure-extraction target: Q1 requires the student to read **θ, v₀, m, d, μ_s, μ_k** off the
figure. The fabricated inputs and the figure labels are the same numbers, compared within
tolerance by the `figure_extraction` check.)*

---

## Model-facing prompt (the case the student sees)

> This is the exact text + figure the tested model receives. It contains **DATA ONLY** — no
> formulas, no constant tables, no GT outputs. Copy it as `prompt.md`.

```md
# Lane delivery: skid, then roll

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may NOT use web search or any external
reference; run code or call any solver, package, or calculator tool; or read any file from
disk. Think and write a single worked solution as a markdown response. State any reference
frame, coordinate choice, and physical regime you adopt where the physics calls for it, show
the governing relations and your method, and give clearly labeled final numbers in the
requested SI units.

## Setup
The figure shows a bowling ball delivered down a lane that is tilted slightly downhill from
the foul line toward the pins. The ball is released **flat** — moving forward but not yet
spinning — so at first it skids along the lane before it settles into rolling. Treat the ball
as a uniform solid sphere and the lane as a straight inclined surface. All quantities you
need are labeled in the figure.

![](data:image/png;base64,...)
*Delivery geometry and the forces acting on the ball at the instant of release. Arrows show
directions only.*

## Questions (answer in order; show the relations, method, and reasoning you use)

1. Read the delivery conditions and ball properties from the figure. State the lane tilt, the
   release speed, the ball's mass and radius, and the two surface coefficients, each with
   units, and determine the ball's moment of inertia about its center.

2. Using your result from Q1, find the contact normal force the lane exerts on the ball
   during the skid, and from it the magnitude of the friction force that actually acts on the
   ball while it is skidding. State explicitly which friction regime governs the skid phase
   and why, and report the largest friction force the contact could have supplied without the
   stated sliding occurring.

3. Using your results from Q1 and Q2, determine how long after release the ball stops
   skidding and begins to roll without slipping, and the speed of the ball's center at that
   instant. State the boundary condition that defines the end of the skid and the frame in
   which you evaluate it.

4. Using your result from Q3, determine the ball's spin rate at the instant rolling begins,
   and confirm it is consistent with the speed you found in Q3.

5. Using your results from Q1 and Q4, determine the kinetic energy carried in the ball's spin
   at the instant rolling begins.

6. Using the quantities you computed above, determine the total mechanical energy converted
   to heat at the sliding contact during the skid phase, and state in one sentence why a ball
   released flat on a level lane would reach a roll speed independent of how slippery the lane
   is, whereas on this tilted lane that is not exactly the case.

Report: the tilt in degrees and all other inputs in SI base units (Q1); forces in newtons
and the regime as a word (Q2); time in seconds and speed in m/s (Q3); spin rate in rad/s
(Q4); energies in joules (Q5, Q6). Put a short list of your final numerical answers at the
end.
```

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

Constants: GT computed with the corpus's own `g_local` default `9.80665 m/s²` (standard
gravity) and `np.cos/np.sin`. The model is told to use standard gravity from training; the
~0.007% gap between a model's `9.81` and the engine `9.80665` is far inside the per-step
tolerances. Inputs are the figure labels: `θ = 1.5° = 0.0261799 rad`, `v₀ = 8.0 m/s`,
`ω₀ = 0`, `m = 6.0 kg`, `d = 0.216 m → R = 0.108 m`, `μ_s = 0.14`, `μ_k = 0.10`.

| Step | Corpus function | Inputs → output (SI) | Depends on |
|---|---|---|---|
| **S1 — inertia** | `moment_of_inertia_solid_sphere(m=6.0, R=0.108)` | → `I_cm = 0.4·m·R² = 0.0279936 kg·m²` | figure (m, d→R) |
| **S2a — normal force** | (derived, fed by `cos θ`) `N = m·g·cos θ` | → `N = 6.0·9.80665·cos(0.0261799) = 58.81974 N` | figure (m, θ) |
| **S2b — kinetic friction (the force that acts)** | `kinetic_friction_force(mu_k=0.10, normal_force=58.81974)` | → `f_k = μ_k·N = 5.881974 N` | S2a |
| **S2c — static-friction ceiling (the max it *could* supply)** | `friction_force_static_max(mu_s=0.14, N_normal=58.81974)` | → `f_s,max = μ_s·N = 8.234763 N` | S2a |
| **S2d — regime label** | `friction_force_regime(mu_s=0.14, mu_k=0.10, normal_force=58.81974, applied_force=<demanded tangential to enforce instantaneous rolling at release>, currently_moving=True)` | → `{"friction": 5.881974, "regime": "kinetic"}` (the ball is already sliding at release, so the resolver returns the **kinetic** branch) | S2a–c |
| **S3 — slip-to-roll integration (HARD CALCULUS, no elementary closed form on a slope)** | `rolling_with_slipping(mass=6.0, R=0.108, I_cm=0.0279936, mu_k=0.10, incline_angle=0.0261799, v0=8.0, omega0=0.0)` | → `{t_roll = 2.520127 s, v_roll = 6.176384 m/s, omega_roll = 57.188738 rad/s, slipped = True, energy_dissipated = 59.293284 J}` | S1, S2 |
| **S4 — spin at rolling onset** | from S3, **cross-checked** with `rolling_condition(omega=57.188738, R=0.108)` | → `v_cm = ω·R = 6.176384 m/s` (equals `v_roll` from S3 to ~1e-15; this is the no-slip consistency check) | S3 |
| **S5 — rotational KE at rolling onset** | `rotational_kinetic_energy_basic(I_moment=0.0279936, omega=57.188738)` | → `K_rot = 0.5·I·ω² = 45.777259 J` | S1, S4 |
| **S6 — dissipated heat + the conceptual contrast** | from S3 `energy_dissipated = 59.293284 J`; conceptual: on flat ground `v_roll = v₀/(1 + I_cm/(mR²)) = (5/7)v₀` is **μ_k-independent** (angular-momentum conservation about the contact line); the slope adds the `g·sinθ` drive so `v_roll` and `t_roll` are no longer μ_k-independent | S3 |

**Rubric mapping (per-component, atomic — modeled on `case1`):**

- `figure_extraction` (Q1 reads-from-figure): θ = 1.5° (`tol_abs` 0.05°), v₀ = 8.0 m/s, m = 6.0 kg,
  d = 0.216 m (or R = 0.108 m), μ_s = 0.14, μ_k = 0.10 — each its own item, `tol_rel ≈ 0.02`.
- `formula` (numeric GT): `I_cm = 0.0279936 kg·m²`; `N = 58.81974 N`; `f_k = 5.881974 N`;
  `f_s,max = 8.234763 N`; `t_roll = 2.520127 s`; `v_roll = 6.176384 m/s`;
  `omega_roll = 57.188738 rad/s`; `K_rot = 45.777259 J`; `energy_dissipated = 59.293284 J`.
  Use `tol_rel = 0.03` on the integrated quantities (t_roll, v_roll, ω_roll, E_diss, K_rot)
  and `0.02` on the algebraic ones (I_cm, N, f_k, f_s,max).
- `enum_membership` (regime word): `regime = "kinetic"` for the skid phase (exact set member).
- `llm_judge` (never_stated method, yes/no — the reasoning discriminator):
  (a) used **kinetic** friction during the skid (slip velocity `s = v − ωR ≠ 0`), not static;
  (b) recognized friction simultaneously **decelerates translation and torques up the spin**,
  and that the skid ends exactly when `v = ωR` (slip velocity → 0), not when v = 0;
  (c) evaluated the no-slip condition and forces in the **lane/ground frame** (declared frame);
  (d) on flat ground `v_roll = (5/7)v₀` is **independent of μ_k** by angular-momentum
  conservation about the contact line — and explained why the slope breaks that independence;
  (e) checked **energy bookkeeping** (dissipated heat = loss of translational + rotational KE
  minus any gravitational PE change over the slide), i.e. friction is dissipative.

**Solvability proof:** every numeric leaf above is a finite real number produced by executing
the named corpus function on the figure inputs (verified by direct execution; the flagship
`# check:` of `rolling_with_slipping` — flat sphere `mass=2, R=0.5, I_cm=0.2, mu_k=0.2, v0=4`
→ `t_roll=0.582695, v_roll=2.857143, E_diss=4.571429` — reproduces exactly, confirming the
integrator). `rolling_condition(omega_roll, R)` returns `v_roll` to machine precision, so S4
is a genuine consistency check, not a second independent number.

---

## Why this is a good example

This case teaches every habit the generator must internalize. **Units discipline:** the
figure gives a *diameter*, forcing R = d/2, and every reported answer carries an explicit SI
unit (N, s, m/s, rad/s, J), with the regime returned as a word — modeling the structured,
per-component, unit-bearing rubric the data contract demands. **No leakage:** the three force
arrows on the figure show direction only, and not one GT output or intermediate — not even a
unit-equivalent or a single component — appears in the prompt or figure, so the model must
*produce* the normal force, the friction force, the rolling-onset time, and the energies
rather than read them (R2/R9). **Figure-as-data:** Q1 is a true `figure_extraction` step —
the labeled givens live only on the diagram, so reading the figure correctly is itself
graded. **Regime and frame declaration:** the case explicitly requires the model to name the
**kinetic** friction regime and the **ground frame**, and the never-stated rubric rewards
volunteering the slip-velocity criterion `v = ωR` for the end of the skid — physics rigor the
prompt never spells out. **Compound dependency:** six sub-questions form a strict chain (I →
N → f → t_roll/v_roll → ω_roll → K_rot → heat), each consuming the previous result, so an
error in any step propagates, exactly like a real multi-step computation. **Numerical vs
closed-form answer format:** the centerpiece (`rolling_with_slipping` on a *slope*) has no
elementary closed form — it must be integrated — so the ideal response states the governing
Newton-Euler equations, the method, and the converged numbers, while the conceptual coda
(flat-ground `v_roll = (5/7)v₀` being μ_k-independent) tests whether the model knows the
closed-form limit and *why the slope breaks it*. This is the same "executable GT stumps a
closed-form-only model, while the never-stated method items discriminate genuine
understanding" design that makes `case1` rigorous, transplanted into an everyday,
figure-bearing Basic-Physics scenario.

**Sources used for structure/length/difficulty calibration (authored ORIGINAL, not copied):**
- [5.8: Rolling and Slipping Motion — Physics LibreTexts](https://phys.libretexts.org/Bookshelves/University_Physics/Mechanics_and_Relativity_(Idema)/05:_Rotational_Motion_Torque_and_Angular_Momentum/5.08:_Rolling_and_Slipping_Motion)
- [9.6: Rolling Motion — Physics LibreTexts](https://phys.libretexts.org/Bookshelves/University_Physics/University_Physics_I_-_Classical_Mechanics_(Gea-Banacloche)/09:_Rotational_Dynamics/9.06:_Rolling_Motion)
- [Bowling Ball Rolling ω — Feynman Lectures (solutions)](https://www.feynmanlectures.caltech.edu/info/solutions/bowling_ball_rolling_sol_2.pdf)
