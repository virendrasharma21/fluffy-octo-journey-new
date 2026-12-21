# Few-shot exemplar — General Relativity (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generator's system-prompt example section. It teaches (a) figure-as-data (a labeled `DATA_PLOT` carrying INPUTS, never outputs — here the famous *cumulative-shift-of-periastron-time* curve whose parabolic envelope would BE a ground-truth output, so only discrete observed points are drawn), (b) a long compound-sequential chain where each answer feeds the next, (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / GT-output leakage — incl. unit-equivalents — in the model-facing prompt), (d) explicit regime / frame / coordinate declaration where the physics demands it, and (e) the numerical-vs-closed-form answer-format discipline (three of the six computed leaves have NO elementary hand form: a numerically orbit-averaged quadrupole luminosity, a brentq+quad periastron integral, and a quadrature time-to-merger). It is grounded in the corpus `dynamical_problem` theme **"Gravitational-radiation orbital decay and binary-pulsar timing"** so the ground-truth engine can actually execute every step by live calls to named corpus functions.
>
> **Domain:** General Relativity — Gravitational Waves / Binary-Pulsar Timing
> **Corpus theme:** `Gravitational-radiation orbital decay and binary-pulsar timing` (the canonical Hulse–Taylor test)
> **figure_kind:** `DATA_PLOT` (observed cumulative shift of periastron time vs. epoch; renderer = matplotlib)
> **Format vehicle:** F2 — Case Study / Vignette
> **chain_disclosure:** explicit
>
> **Corpus functions exercised (all verified to exist with the stated signatures, inputs, and SI return units / decorators in `data/File/physics_functions_01-06-2026.py`):**
> `chirp_mass(m1, m2) -> M_c [kg]` (`@enforce_units(m1='kg', m2='kg', _return='kg')`);
> `binary_pulsar_periastron_advance(M_total, P_b, e, a=None) -> omega_dot [rad/s]` (`@enforce_units(M_total='kg', P_b='s', a='m', _return='rad/s')`; **brentq turning points + quad of the Schwarzschild effective-potential orbit integral — not the closed form**);
> `gw_energy_loss_quadrupole(m1, m2, a_sep, e_orb=0.0, n_t=4000) -> P [W]` (`@enforce_units(m1='kg', m2='kg', a_sep='m', G=..., c=..., _return='W')`; **honest Kepler-solve + numpy.gradient third derivative + trapezoid orbit-average of the reduced mass quadrupole**);
> `bondi_mass_loss(L_gw) -> dM/dt [kg/s]` (`@enforce_units(L_gw='W', _return='kg/s')`; returns `-L_gw/c**2`);
> `binary_pulsar_orbit_decay(P_b, M1, M2) -> Pdot_b [s/s, dimensionless]` (`@enforce_units(P_b='s', M1='kg', M2='kg', _return='dimensionless')`; **circular-limit Peters–Mathews rate**);
> `inspiral_time_to_merger(f_gw, M_chirp, f_max=1.0) -> t_c [s]` (`@enforce_units(f_gw='Hz', M_chirp='kg', f_max='Hz', _return='s')`; **scipy.quad of the Peters frequency-evolution ODE** — see the f_max finiteness note below).
> All six carry `@enforce_units`; their SI return units are exactly as quoted. Engine constants are scipy CODATA `G=6.6743e-11`, `c=299792458.0`, with `M_sun=1.989e30 kg`.

---

## Dynamical problem

A relativistic double-neutron-star binary (a radio pulsar with a neutron-star companion, in the Hulse–Taylor mould) loses orbital energy to quadrupole gravitational radiation, so its orbit shrinks and its periastron advances. From the two component masses and the timing-measured orbital period and eccentricity, the case builds the standard chain of post-Keplerian and radiation observables: the **chirp mass** that controls all leading-order radiation; the **relativistic periastron-advance rate**; the **orbit-averaged gravitational-wave luminosity** of the eccentric orbit; the **rate of rest-mass-equivalent energy loss** (Bondi mass-loss); the **secular orbital-period decay** that the pulsar-timing residuals actually measure; and the **gravitational-wave-driven time to coalescence**. The figure (the observed *cumulative shift of periastron time* accumulated over three decades of timing) supplies one measured datum the model must extract and reconcile against the period-decay it computes.

This is hard for a tool-less model in exactly the way case1 (TOV) is. `binary_pulsar_periastron_advance` integrates the Schwarzschild effective-potential orbit (scipy `brentq` for the relativistic turning points, then `quad` over an inverse-square-root-singular integrand); `gw_energy_loss_quadrupole` solves Kepler's equation, forms a numerical third time-derivative of the reduced mass-quadrupole tensor, and trapezoid-averages over one orbit; `inspiral_time_to_merger` is a `quad` of the Peters frequency ODE — none has an elementary closed hand form (closed forms exist only as cross-checks). And the regime/frame claims (weak-field slow-motion 2.5-PN, quadrupole-not-dipole radiation, no-monopole/dipole theorem, the eccentricity-enhancement of an eccentric orbit, the barycentric vs. orbital frames, the *direction* of the period change, circularization before merger) are never-stated physics the model must volunteer.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — the observed **cumulative shift of periastron time** of the binary pulsar versus observation epoch, rendered as a publication-quality matplotlib scatter+errorbar plot (Bloomberg/Reuters-grade styling: titled, gridded, axis-labelled, legend). **Renderer:** matplotlib (reuses the finance chart lane; `role = data_source`). This is the natural and iconic `figure_kind` for binary-pulsar GR: the discrete timing measurements whose markers ARE the data, the same observable Weisberg & Taylor made famous.

**What the plot shows.** Measured cumulative periastron-time shift (the running difference, in seconds, between observed periastron epochs and those a *non-decaying* orbit would have produced) versus calendar year, for the fabricated binary pulsar **"PSR J1907+0918"**. Horizontal axis: **Year**, range 1992–2024, gridlines every 2 years. Vertical axis: **Cumulative periastron shift (s)**, range −45 to +2 s (the shift is negative and grows in magnitude, i.e. the curve bends *downward*), gridlines every 5 s. The series is ~17 filled circular markers with small vertical error bars (±0.3 s), one per observing season, tracing points that lie on a gently **downward-curving** track — a fraction of a second of accumulated shift in the early 1990s deepening to roughly −44 s by 2024. Markers are dense and of equal visual weight; **no marker is annotated with its numeric value, no target marker is highlighted, and the target point is not the last point** (it sits in the mid-record at the year 2008).

> **Physical-honesty note (author).** The cumulative periastron-time shift accumulates as Δt(T) ≈ ½ (Ṗ_b / P_b) T², a *downward-opening parabola* in elapsed time T because Ṗ_b < 0. With the system parameters below and the **eccentricity-enhanced** decay (Ṗ_b ≈ −2.40×10⁻¹², i.e. the circular-limit −2.03×10⁻¹³ × f(e)=11.85; P_b ≈ 27 907 s), the parabola passes through ≈ −1.5 s in 1998, ≈ −11.0 s in 2008, and ≈ −43.9 s by 2024 over the ~32-year baseline from 1992 — consistent with the plotted −44 s endpoint and the −45..+2 s axis range. (The *circular-limit* Ṗ_b alone would give only ≈ −3.7 s by 2024, ~12× too shallow — so the data's curvature visibly demands the f(e) enhancement, the never-stated Q6 point.) The observed markers scatter realistically (±0.3 s) around this parabola. The renderer **must draw the discrete data points only** and must **NOT** overlay the smooth GR parabola, any fitted curve, or any Ṗ_b / P_b annotation: the parabola's curvature *is* a ground-truth output (Ṗ_b, computed in Q5), so drawing it would leak the answer. Only the scattered points are honest data.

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

**Hygiene note for the renderer (R9 / §9.5).** The plot must NOT display: the GR cumulative-shift parabola, any best-fit curve or its coefficients, Ṗ_b, the chirp mass, the periastron-advance rate, the GW luminosity, the mass-loss rate, the time to merger, or the component masses re-expressed as outputs. It shows **only** the raw observed (year, cumulative-shift) markers plus the labelled component-mass / period / eccentricity givens in the caption. The component masses are in **SI (kg)** while the plot axes are in **astronomer/observer units** (years, seconds) — and the answers below are requested in mixed units (solar masses, deg/yr, W, M_sun/yr, s/s, Gyr) — a deliberate S6 unit-mismatch the model resolves itself; **no inline unit equivalences are provided** in the model-facing prompt. The recursive leakage audit (C1 / §10) must scan every numeric leaf (incl. the SI↔observer unit-equivalents of all GT outputs) and find nothing in the figure labels or caption.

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

![Observed cumulative shift of periastron time for PSR J1907+0918](figure: data_plot_psr_j1907_periastron_shift.png)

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

All GT is computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. Engine constants `G = const.G = 6.6743×10⁻¹¹`, `c = const.c = 299792458.0`, `M_sun = 1.989×10³⁰ kg` (scipy CODATA). The model-facing prompt quotes no constants (R9), so the only constants the model supplies are its own standard values (`G = 6.674×10⁻¹¹`, `c = 2.998×10⁸`, `M_sun = 1.989×10³⁰` etc.), whose rounding shifts every result by ≲3×10⁻⁵ relative — far inside the grading tolerances below.

**Locked inputs (SI):** `M1 = 2.8638e30 kg` (≈1.4398 M_sun), `M2 = 2.7619e30 kg` (≈1.3886 M_sun), `P_b = 27906.98 s`, `e = 0.6171`. Derived relative-orbit semi-major axis (Kepler third law, total mass M = M1+M2): `a = (G·M·(P_b/2π)²)^(1/3) ≈ 1.9493×10⁹ m` (≈2.802 R_sun) — used internally by `gw_energy_loss_quadrupole`; the model may compute it but it is not a graded leaf.
**Unit factors used in author arithmetic / the harness comparator:** `M_sun = 1.989e30 kg`, `1 yr = 3.15576e7 s` (Julian), `1 deg = π/180 rad`, `1 Gyr = 3.15576e16 s`, `rad = dimensionless`. The present dominant GW frequency for Q7 is `f_gw = 2/P_b ≈ 7.1667×10⁻⁵ Hz` (twice the orbital frequency).

> The "approx. value" column is the author check at ~4–5 sig figs proving solvability; the pipeline records the exact float and a per-item relative tolerance — **do NOT treat these as the rubric `expected`.**

| Step | Corpus function (live call) | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1 — chirp mass** | `chirp_mass(M1, M2)` | `m1=2.8638e30, m2=2.7619e30` → `M_c` [kg] | independent (mass inputs) | M_c = (M1·M2)^0.6/(M1+M2)^0.2 ≈ **2.4482×10³⁰ kg ≈ 1.2309 M_sun** |
| **S2 — periastron advance** | `binary_pulsar_periastron_advance(M1+M2, P_b, e)` | `M_total=5.6257e30, P_b=27906.98, e=0.6171` (`a=None` → Kepler) → `ω̇` [rad/s] | **S1 conceptually** (same binary; numerically uses M_total) | brentq turning points + quad of `(L/r²)/√(2(E−V_eff))`; ω̇ ≈ **2.338×10⁻⁹ rad/s ≈ 4.224 deg/yr** (matches the corpus `# check:` for a B1913+16-class system, ~4.2 deg/yr) |
| **S3 — GW luminosity** | `gw_energy_loss_quadrupole(M1, M2, a, e_orb=e)` | `m1=2.8638e30, m2=2.7619e30, a_sep=1.9493e9, e_orb=0.6171` → `P` [W] | independent (masses, e; a from Kepler) | numerical Kepler+gradient+trapezoid orbit-average; P ≈ **7.408×10²⁴ W**. (Closed-form Peters circular = 6.558×10²³ W; ×f(e)=11.853 ⇒ 7.773×10²⁴ W. The n_t=4000 finite-difference under-resolves the e=0.617 periastron burst by ~5%, so the corpus output 7.408×10²⁴ W is ~95% of the closed form — **GT = the function's value; tolerance set to 0.07** to bracket this honest numerical-vs-closed-form gap.) |
| **S4 — Bondi mass-loss** | `bondi_mass_loss(P_S3)` | `L_gw = 7.408e24` → `dM/dt` [kg/s] | **S3** (consumes the luminosity) | dM/dt = −L/c² ≈ **−8.242×10⁷ kg/s ≈ −1.307×10⁻¹⁵ M_sun/yr** |
| **S5 — orbital-period decay** | `binary_pulsar_orbit_decay(P_b, M1, M2)` | `P_b=27906.98, M1=2.8638e30, M2=2.7619e30` → `Ṗ_b` [s/s] | **S1 conceptually** (chirp mass internal) | circular-limit Peters–Mathews; Ṗ_b(circ) ≈ **−2.027×10⁻¹³ s/s**. *Physical eccentric value* = ×f(e)=11.853 ⇒ ≈ −2.403×10⁻¹² s/s — but the **corpus function returns the circular limit**, so GT = −2.027×10⁻¹³ s/s and the never-stated rubric item credits the model for *stating* the f(e) enhancement (the figure in Q6 reflects the eccentric value; see reconciliation note). |
| **S6 — figure extraction + reconciliation** | (read off Figure 1) + check vs S5 | year `2008` → **observed** cumulative shift; reconcile with Δt ≈ ½(Ṗ_b/P_b)T², T=16 yr | figure + **S5** | observed marker ≈ **−11.0 s** (`figure_extraction`, tol = ±0.3 s = one error bar). Reconciliation: T=16 yr (1992→2008) = 5.05×10⁸ s. Using the **circular-limit** Ṗ_b=−2.027×10⁻¹³ gives ½(Ṗ_b/P_b)T² ≈ −0.93 s — far too shallow; using the **eccentricity-enhanced** Ṗ_b=Ṗ_b(circ)×f(e)=−2.403×10⁻¹² gives ≈ −11.0 s — matching the figure. So the data is consistent only with the *eccentric* decay, the never-stated f(e) point (the figure's curvature demands it). INPUT, not a GT output. |
| **S7 — time to merger** | `inspiral_time_to_merger(f_gw, M_c, f_max=1.0)` | `f_gw=7.1667e-5, M_chirp=2.4482e30, f_max=1.0` → `t_c` [s] | **S1** (chirp mass), present f_gw from P_b | `quad` of the Peters frequency ODE; t_c ≈ **5.162×10¹⁶ s ≈ 1.637 Gyr**. (Closed-form `(5/256)(c³/GM_c)^(5/3)(πf)^(−8/3) = 5.162×10¹⁶ s` confirms.) **FINITENESS GATE (see below):** must pass `f_max=1.0 Hz`, NOT the default 1e4 Hz. |

**The `inspiral_time_to_merger` finiteness gate (a deliberate teaching point; plan2.md RC3 "validate the OUTPUT").** `inspiral_time_to_merger` integrates `1/(df/dt)` from `f_gw` to `f_max` with `scipy.integrate.quad`. For a *wide* binary pulsar, `f_gw = 2/P_b ≈ 7.2×10⁻⁵ Hz`, and the function's **default `f_max=1e4 Hz`** forces `quad` to span ~8.5 decades of a steeply-falling integrand; quad's adaptive sampling misses the dominant low-frequency region and returns **garbage (≈ −9.86×10⁻⁶ s, negative)**. The GT engine therefore calls it with a physically appropriate `f_max=1.0 Hz` (any value in `[1e-3, 1e3]` Hz gives the correct 1.637 Gyr to 5 sig figs, because the contribution above ~1 Hz is `~(f_gw/f_max)^(8/3) ~ 10⁻¹⁰` negligible). The release gate (§14.1) asserts the output is finite and positive and cross-checks it against the closed form before enshrining it; a NaN/negative result must `RAISE`, never be stamped `status='ok'`. *(This is the GR analogue of the corpus-function output-validation requirement and is itself worth teaching: the model, reasoning by hand, naturally uses the closed form and gets 1.637 Gyr; the engine must steer the numerical function onto its valid regime.)*

**Cross-validation built into the GT package.**
(i) **Two independent GW-power paths agree to ~5%:** S3's `gw_energy_loss_quadrupole` (honest numerical orbit-average) vs. the closed-form Peters circular × f(e) (7.408×10²⁴ vs. 7.773×10²⁴ W); the ~5% gap is the documented finite-difference under-resolution of the periastron burst at e=0.617, bracketed by the tol=0.07. The corpus `# check:` (e=0 → Peters circular within ~1%; e=0.5 → f(e)≈5.02) confirms the function on its own checkpoints.
(ii) **S4 ties to S3 exactly:** `bondi_mass_loss` is `−L/c²`; substituting S3 reproduces S4 to machine precision.
(iii) **S5 ↔ S1/S7 chirp-mass consistency:** `binary_pulsar_orbit_decay` and `inspiral_time_to_merger` both reduce to functions of the *same* chirp mass M_c from S1; recomputing M_c from S5's internal `(M1·M2)^0.6/(M1+M2)^0.2` reproduces S1 identically.
(iv) **S2 closed-form bracket:** the quadrature periastron rate matches the PN closed form `6πGM/(c²a(1−e²))/P_b` within a few percent (the corpus `# check:` line), and equals ≈4.22 deg/yr, the textbook B1913+16-class value.
(v) **S6 figure↔S5 reconciliation:** the observed −11.0 s cumulative shift at T=16 yr reproduces `½(Ṗ_b/P_b)T²` with the *eccentricity-enhanced* Ṗ_b (−2.40×10⁻¹², giving −11.0 s) and NOT the circular-limit Ṗ_b (−2.03×10⁻¹³, giving only −0.93 s) — the computed (never-stated) consistency check that the model must volunteer the f(e) factor to close.
(vi) **Regime gate (computed):** the orbital velocity `v ≈ √(GM/a) ≈ 4.4×10⁵ m/s`, so `v/c ≈ 1.5×10⁻³ ≪ 1`, and the compactness `2GM/(ac²) ≈ 8.5×10⁻⁶ ≪ 1` ⇒ the **weak-field, slow-motion (leading-order 2.5-PN quadrupole)** treatment is correct; full strong-field numerical relativity is unnecessary at this orbital separation (the deliberate contrast with the near-merger regime, and with case1/TOV where the interior is strong-field).

**Leakage scan (R9 / §9.5 — verified).** Every prompt/figure INPUT (in SI and in any displayed unit) was compared against every GT OUTPUT expressed in every plausible unit (M_sun, kg, deg/yr, rad/s, W, M_sun/yr, kg/s, s/s, Gyr, s, yr). **No input collides with any output.** The four caption numbers (M₁=2.8638e30 kg, M₂=2.7619e30 kg, P_b=27906.98 s, e=0.6171) are inputs; the masses re-expressed (1.4398, 1.3886 M_sun) are nowhere near the chirp-mass output (1.2309 M_sun) or any other leaf. The observed figure datum (−11.0 s) is an input distinct from every output. The figure deliberately omits the cumulative-shift parabola precisely because its curvature encodes Ṗ_b (the S5 output) — only the scattered points are shown.

**Dependency graph (FEEDS_INTO / explicit chain).** S1(chirp mass) → **S2** (periastron advance, same binary) ; S3(luminosity) → **S4** (Bondi mass-loss, `−L/c²`) ; S1 → **S5** (period decay via chirp mass) ; S5 + figure(S6 read) → **S6 reconciliation** ; S1 → **S7** (time to merger via chirp mass + present f_gw). A genuine compound-sequential chain: Q2 consumes Q1; Q4 consumes Q3; Q6 consumes Q5 *and* the figure read; Q7 consumes Q1. An error at Q1 propagates into Q2, Q5, and Q7; an error at Q3 propagates into Q4; and every intermediate is independently graded.

**Rubric shape (mirrors case1 — per-component atomic items; one scalar leaf per item, each with its own `expected` + unit + tolerance).**
- **figure_extraction (1):** observed cumulative shift at 2008, tol = ±0.3 s (one error bar). [`check_type = figure_extraction`]
- **formula items (6, exact numeric GT, relative tol 0.03–0.07):**
  1. S1 `M_c` in M_sun (tol 0.03)
  2. S2 `ω̇` in deg/yr (tol 0.05) *(numerical brentq+quad)*
  3. S3 `P` (GW luminosity) in W (tol 0.07) *(numerical orbit-average; tol brackets the documented ~5% finite-difference gap)*
  4. S4 `dM/dt` in M_sun/yr (tol 0.07) *(inherits S3's tolerance via −L/c²)*
  5. S5 `Ṗ_b` in s/s, dimensionless (tol 0.03) *(circular-limit corpus value)*
  6. S7 `t_c` in Gyr (tol 0.05) *(numerical quadrature; closed-form cross-checked)*
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - Declared the **frame** (binary barycentric / centre-of-mass inertial frame) before computing the masses-derived and radiation quantities, and recognised the masses are source-frame (not redshifted detector-frame) values.
  - Declared the **weak-field, slow-motion (leading-order 2.5-PN, quadrupole) regime** and justified it via `v/c ~ 10⁻³ ≪ 1` (i.e. did **not** invoke full strong-field numerical relativity for the inspiral — the deliberate contrast with the late-merger regime and with the TOV interior).
  - Stated the **no-monopole / no-dipole theorem**: gravitational radiation has no monopole (mass conservation) or mass-dipole (momentum conservation) term, so the **mass quadrupole** is the lowest radiating multipole (Q3).
  - Used the **Peters eccentricity-enhancement factor** f(e) = (1 + 73/24 e² + 37/96 e⁴)/(1−e²)^(7/2) to enhance the eccentric-orbit luminosity / period decay over the circular value, and recognised the corpus circular-limit period-decay must be multiplied by f(e) to match the *observed* decay (Q5/Q6 reconciliation).
  - Stated the correct **sign** of Ṗ_b (negative — the orbit shrinks, period decreases) and explained it as energy/angular-momentum loss to GWs (Q5).
  - Correctly converted the **SI component-mass givens** to solar masses, and the various SI rates to the requested observer units (deg/yr, M_sun/yr, Gyr) without being told (caught the kg / M_sun and rad/s / deg/yr mismatches).
  - Reconciled the **figure datum** (cumulative periastron shift) with the computed decay via the parabolic accumulation Δt ≈ ½(Ṗ_b/P_b)T², recognising the cumulative shift grows *quadratically* in elapsed time and bends *downward* because Ṗ_b<0 (Q6).
  - Stated that the orbit **circularizes before merger** (de/dt < 0, eccentricity radiated away faster than the semi-major axis), so a **circular-orbit** time-to-merger from the *current* (still-eccentric) frequency is an **over-estimate** of the true lifetime (Q7).

---

## Ideal-response sketch (AUTHOR NOTES — the reference solution the judge grades against)

**Declarations (preamble, before any computation).** *Frame:* the binary barycentric (centre-of-mass) inertial frame; the component masses, period and eccentricity are source-frame quantities (no cosmological redshift applied — this is a Galactic source). The periastron advance and orbital decay are secular (orbit-averaged) quantities in that frame. *Coordinates:* relative-orbit polar coordinates (r, φ) for the two-body problem, reduced to a one-body problem in the Schwarzschild effective potential for the periastron advance. *Regime:* weak-field, slow-motion, leading-order (2.5-PN, mass-quadrupole) general relativity; valid because the orbital velocity v ≈ √(GM/a) gives v/c ~ 1.5×10⁻³ ≪ 1 and the orbital compactness 2GM/(ac²) ~ 10⁻⁵ ≪ 1 — full numerical relativity is unnecessary until the final seconds before merger.

**Q1 — chirp mass.** M_c = (M₁M₂)^(3/5)/(M₁+M₂)^(1/5). With M₁=2.8638×10³⁰ kg, M₂=2.7619×10³⁰ kg: M_c ≈ 2.448×10³⁰ kg = **≈ 1.231 M_sun** (the single mass combination that controls all leading-order radiation; note M_c < both component masses, as always for the chirp mass).

**Q2 — periastron advance.** The relativistic apsidal precession follows from the extra attractive −GML²/(c²r³) term in the Schwarzschild effective potential; the weak-field result is ω̇ = 6πGM/(c²a(1−e²)P_b) with a from Kepler's third law. With M=M₁+M₂, P_b=27906.98 s, e=0.6171: **ω̇ ≈ 4.22 deg/yr** (a large, cleanly measurable strong-binary precession — ~10⁵× Mercury's). *Regime stated: weak-field PN; the same value emerges from integrating the exact effective-potential orbit.*

**Q3 — GW luminosity.** The Einstein quadrupole formula L = (G/5c⁵)⟨d³Q̄_ij/dt³ d³Q̄_ij/dt³⟩, evaluated for an eccentric Keplerian orbit, gives L = (32/5)(G⁴/c⁵) M₁²M₂²(M₁+M₂)/a⁵ · f(e) with f(e)=(1+73/24 e²+37/96 e⁴)/(1−e²)^(7/2). At e=0.6171, f(e) ≈ 11.85, so the eccentric orbit radiates ~12× the circular value: **L ≈ 7.4×10²⁴ W**. *Lowest multipole:* the mass **quadrupole** — monopole radiation is forbidden by mass-energy conservation and mass-dipole radiation by momentum conservation, so the quadrupole is the leading term (unlike electromagnetism, where the dipole dominates).

**Q4 — mass-loss rate.** By the Bondi mass-loss theorem dM/dt = −L_GW/c²: **dM/dt ≈ −8.2×10⁷ kg/s ≈ −1.3×10⁻¹⁵ M_sun/yr** — a minuscule fractional mass-loss, yet enough to drive the measurable orbital decay over decades.

**Q5 — orbital-period decay.** From the Peters–Mathews result Ṗ_b = −(192π/5)(GM_c/c³)^(5/3)(2π/P_b)^(5/3) for a circular orbit. Numerically **Ṗ_b(circular) ≈ −2.0×10⁻¹³ s/s**. The sign is **negative** — the orbit loses energy to GWs, hardens, and the period shrinks. For this *eccentric* orbit the magnitude is enhanced by the same f(e) ≈ 11.85, giving the physically observed Ṗ_b ≈ −2.4×10⁻¹² s/s. *(The reported leaf is the circular-limit value the standard formula returns; the eccentricity enhancement is stated explicitly and used in Q6.)*

**Q6 — figure reconciliation.** Locate the year 2008 on the x-axis of Figure 1 and read the marker height: **≈ −11.0 s** (±0.3 s). The cumulative periastron-time shift accumulates as Δt(T) ≈ ½(Ṗ_b/P_b)T² (a downward parabola because Ṗ_b<0). Over the elapsed baseline T = 2008 − 1992 = 16 yr ≈ 5.05×10⁸ s, using the eccentricity-enhanced Ṗ_b ≈ −2.40×10⁻¹²: Δt ≈ ½·(−2.40×10⁻¹²/27906.98)·(5.05×10⁸)² ≈ −11 s — **consistent** with the observed −11.0 s within the scatter. (The circular-limit Ṗ_b alone would predict only ≈ −0.9 s, ~12× too shallow, so the agreement *requires* the f(e) eccentricity enhancement — the data's curvature confirms the orbit's eccentricity.)

**Q7 — time to merger.** The present dominant GW frequency is f_gw = 2/P_b ≈ 7.17×10⁻⁵ Hz. Integrating the Peters frequency-evolution ODE (equivalently t_c = (5/256)(c³/GM_c)^(5/3)(πf_gw)^(−8/3)): **t_c ≈ 5.2×10¹⁶ s ≈ 1.6 Gyr**. As the system inspirals, **de/dt < 0**: gravitational radiation circularizes the orbit faster than it shrinks the semi-major axis, so by merger the orbit is nearly circular. Because the *current* orbit is still eccentric (and eccentric orbits radiate faster, f(e)>1), the true lifetime is **shorter** than this circular-from-current-frequency estimate — the quoted t_c is an upper bound.

**Final answers.** M_c ≈ 1.231 M_sun; ω̇ ≈ 4.22 deg/yr; L ≈ 7.4×10²⁴ W; dM/dt ≈ −1.3×10⁻¹⁵ M_sun/yr; Ṗ_b ≈ −2.0×10⁻¹³ s/s (circular limit; eccentric ≈ −2.4×10⁻¹²); observed cumulative shift at 2008 ≈ −11.0 s (consistent with the eccentric decay); t_c ≈ 1.6 Gyr (upper bound; the orbit circularizes before merger).

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, *corpus-executable* scenario — the canonical Hulse–Taylor GR test, re-fabricated with original (non-textbook) masses so the answer cannot be memorised.

**Figure-as-data.** The cumulative-periastron-shift curve is a genuine data source — Q6 forces the model to *read* an observed shift off dense, unannotated markers (a `figure_extraction` graded against the planted marker height ±one error bar), and the figure's labelled givens are strictly INPUTS. Crucially the figure is **physically honest yet leakage-safe**: the cumulative shift genuinely follows a downward parabola Δt≈½(Ṗ_b/P_b)T², but the parabola's *curvature is the Q5 output* (Ṗ_b), so the renderer draws only the scattered points — never the fitted curve or its coefficient. This is the sharpest possible illustration of "figure shows inputs, never outputs."

**No leakage / R9 DATA-ONLY.** The model-facing prompt carries only the four binary parameters and the raw observed markers — no chirp-mass formula, no quadrupole formula, no Peters expressions, no constant table — so the model must supply all physics from training. A full recursive leakage scan (every input vs every GT output in every unit) confirms zero ground-truth outputs, components, magnitudes, or **unit-equivalents** appear anywhere; the component masses (1.44, 1.39 M_sun) are inputs distinct from the chirp-mass output (1.23 M_sun), and the observed −11.0 s figure datum is an input distinct from every computed leaf.

**Units discipline.** Component masses are given in **SI (kg)** while the answers are requested in a *spread* of observer units — solar masses, deg/yr, watts, M_sun/yr, dimensionless s/s, gigayears — a deliberate S6 mismatch the model must reconcile itself with no inline conversions provided. Several conversions (kg→M_sun, rad/s→deg/yr, kg/s→M_sun/yr, s→Gyr) are each load-bearing for a correct final number.

**Regime / frame / coordinate declaration.** The prompt explicitly demands the model declare its frame (binary barycentric, source-frame masses), coordinates (relative-orbit polar / Schwarzschild effective potential), and regime before computing. The correct regime here is **weak-field slow-motion 2.5-PN** (v/c ~ 10⁻³) — the model must justify *why* leading-order quadrupole GR suffices and full strong-field numerical relativity is unnecessary at this separation, the deliberate inverse of the near-merger regime. Each declaration maps 1:1 to a method rubric row.

**Compound dependency.** It is a true 7-question sequential chain where Q2/Q5/Q7 all consume the Q1 chirp mass, Q4 consumes the Q3 luminosity (exactly as `bondi_mass_loss` literally takes `L_gw`), and Q6 consumes both Q5 and the figure read — mirroring the corpus FEEDS_INTO topology of the theme. An error propagates and every intermediate is independently graded; two independent corpus paths (numerical quadrupole orbit-average vs. closed-form Peters×f(e); brentq+quad periastron integral vs. its PN closed form; numerical time-to-merger quadrature vs. its closed form) cross-validate the chain.

**Numerical-vs-closed-form answer format, and output-finiteness.** S1/S2 (well, S2 is numerical) — concretely S3 (`gw_energy_loss_quadrupole`, Kepler-solve + numpy.gradient + trapezoid), S2 (`binary_pulsar_periastron_advance`, brentq + quad), and S7 (`inspiral_time_to_merger`, scipy.quad of the Peters ODE) have **no elementary hand form**; the ideal response states the governing equation, the method, and the converged number with canonical units, never fabricated hand arithmetic, exactly as case1 distinguishes closed-form prefactors from the numerically-integrated TOV turnover. The exemplar also embeds a **finiteness-gate teaching point**: `inspiral_time_to_merger` *returns garbage at its default `f_max=1e4 Hz` for a wide binary*, so the GT engine must steer it onto its valid regime (`f_max=1.0 Hz`) and validate the output against the closed form before enshrining it — the GR instance of plan2.md's "validate the OUTPUT, never stamp NaN as `status='ok'`." The never-stated method items (no-dipole theorem, quadrupole-leading, f(e) eccentricity enhancement, negative Ṗ_b sign, circularization-before-merger, weak-field justification, parabolic cumulative-shift accumulation) are the reasoning discriminator a strong model volunteers even while a tool-less model may miss the quadrature- and finite-difference-dependent numbers.
