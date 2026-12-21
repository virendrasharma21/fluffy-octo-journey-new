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
