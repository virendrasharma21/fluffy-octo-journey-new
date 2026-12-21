# Few-shot exemplar — Astrophysics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the generation system prompt's example section. It teaches the generator (a) figure-as-data (a labeled DATA_PLOT carrying INPUTS only — an *observed* spectral energy distribution whose markers and reference line are data to read, never a ground-truth output), (b) a long compound-sequential chain where each answer feeds the next, (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / GT-output values in the model-facing prompt), (d) regime/frame/coordinate declaration where the physics demands it (sub- vs super-Eddington accretion state; disk-plane vs observer frame), and (e) the numerical-vs-closed-form answer-format discipline. It is grounded in the corpus `dynamical_problem` theme **"accretion-disk structure, temperature profile and luminosity"** so the ground-truth engine can actually execute it by live calls to the named corpus functions.
>
> **Domain:** Astrophysics — High-Energy Astrophysics / Black-Hole Accretion (AGN)
> **Corpus theme:** `accretion-disk structure, temperature profile and luminosity`
> **Member functions exercised (all verified in `data/File/physics_functions_01-06-2026.py`):** `eddington_luminosity`, `eddington_accretion_rate`, `accretion_disk_luminosity`, `eddington_ratio_agn`, `shakura_sunyaev_temperature`, `accretion_disk_spectrum_multicolor` (+ `xray_luminosity_accretion` as a cross-check).
> **figure_kind:** `DATA_PLOT` (observed broadband continuum / SED of an AGN; renderer = matplotlib)
> **Format vehicle:** F2 — Case Study / Vignette (observatory science memo)
> **chain_disclosure:** explicit
> **Distinct from `case1` (TOV neutron star):** different theme (accretion, not stellar structure), different corpus functions, different figure_kind (data plot vs none), different never-stated physics (virial energy split, multicolor-disk law, Eddington-state classification).

---

## Dynamical problem

A supermassive black hole at the centre of a Seyfert galaxy is fed by a geometrically thin, optically thick Shakura–Sunyaev accretion disk whose inner edge sits at the innermost stable circular orbit (ISCO) of a non-spinning hole. From the black-hole mass and a quoted dimensionless accretion rate the case builds the full disk energetics and spectrum: the Eddington luminosity that sets the radiative ceiling, the physical mass-accretion rate, the disk's bolometric luminosity and radiative efficiency, the Eddington ratio that classifies the accretion state, the temperature of the hottest annulus that sets the "big blue bump", and finally the predicted monochromatic (specific) luminosity of the multicolor-disk spectrum at one observed frequency — compared against the observed continuum. The compound chain exercises the corpus functions `eddington_luminosity`, `eddington_accretion_rate`, `accretion_disk_luminosity`, `eddington_ratio_agn`, `shakura_sunyaev_temperature`, and `accretion_disk_spectrum_multicolor`. The figure (an observed AGN spectral energy distribution) supplies the one frequency at which the model must evaluate and compare its predicted disk spectrum.

This is hard for an un-augmented model in exactly the way `case1` (TOV) is: `accretion_disk_spectrum_multicolor` integrates a Planck function weighted by the radius-dependent Shakura–Sunyaev temperature over the whole disk via `scipy.integrate.quad` (no elementary closed form for `L_nu` at a finite frequency), and the never-stated physics — the virial factor-of-two energy split, the `T(r) ∝ r^(-3/4)` law and its `(1 - sqrt(R_in/r))` zero-torque inner boundary, the sub-Eddington thin-disk classification, and the spin dependence of the efficiency through `R_in` — must be volunteered by the model without being told.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — observed broadband continuum (spectral energy distribution, SED) of the AGN, rendered as a publication-quality matplotlib log–log plot (titled, gridded, axis-labelled, legend; observatory styling). **Renderer:** matplotlib (reuses the finance chart lane; `role = data_source`).

**What the plot shows.** Measured rest-frame specific flux of the active nucleus "Mrk-analogue" (fabricated catalogue name "ESO 421-G09" in the case) as a function of frequency, assembled from radio through hard-X-ray photometry. The horizontal axis is **log₁₀(frequency / Hz)**, range 10⁹–10¹⁹ Hz (radio to hard X-ray), major gridlines every decade. The vertical axis is **log₁₀(νF_ν / W m⁻² )** (the standard "SED" representation), range spanning roughly six decades. The series is ~22 filled circular markers with small vertical error bars (one per photometric band), tracing the characteristic AGN SED: a flat radio tail, an infrared bump, a broad ultraviolet/optical rise (the "big blue bump"), and an X-ray plateau. A single **dashed vertical reference line** is drawn at one frequency on a decade gridline, labelled only "survey reference frequency ν_ref" with **no flux value attached to it**. The markers are dense and of equal visual weight; **no marker is annotated with its numeric value, no marker is highlighted, and the SED peak / turnover is not numerically labelled**.

**LABELED GIVENS on the figure / in its caption (these are INPUTS — every one is a value the model must read; NONE is a ground-truth output or any component of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Black-hole mass, M_BH | `1.0e8` | M_⊙ (solar masses) | accretor mass input |
| Dimensionless accretion rate, ṁ = Ṁ/Ṁ_Edd | `0.10` | — | accretion-rate input |
| Inner-disk boundary | "ISCO of a non-spinning (Schwarzschild) black hole" | — (sets R_in = 6GM/c²) | geometry input |
| Outer-disk radius prescription | "R_out = 10⁵ × R_in" | — | integration-domain input |
| Radiative-efficiency convention | "standard fiducial (electron-scattering) value" | — (η = 0.1) | efficiency convention |
| Survey reference frequency, ν_ref | drawn as a dashed vertical line on the 10¹⁵ Hz gridline | Hz | figure-extraction target frequency |
| Source redshift (continuum already shifted to rest frame) | `z = 0.031` | — | context only (no de-shifting required) |

> **Figure-extraction design.** The student must read the **frequency** ν_ref marked by the dashed vertical line off the x-axis (it sits exactly on the 10¹⁵ Hz decade gridline, i.e. the near-ultraviolet). That frequency is an INPUT — it tells the model *at which frequency to evaluate and compare its predicted disk spectrum*. The corresponding observed νF_ν value is *not* labelled and is not asked for as a number; the question asks the model to read the frequency, compute the disk's predicted specific luminosity there, and state whether the predicted point falls on, above, or below the plotted continuum at that frequency. The exact x-position is recorded only in author notes / the figure-extraction rubric item, never printed as a coordinate pair.

**Hygiene note for the renderer.** The plot must NOT display: the predicted Shakura–Sunyaev disk model overlaid (that would leak Q7's output), any best-fit curve, the disk bolometric luminosity, the Eddington luminosity, the inner-disk temperature, the SED peak frequency or its flux, or any model annotation. It shows only the raw observed (frequency, νF_ν) photometry markers plus the dashed reference line and the labelled givens in the caption. The structural givens are a mix of dimensionless (`ṁ`, `z`) and astronomer units (M_⊙) while the plot axes are in SI-derived log quantities (Hz, W m⁻²) and the requested answers are in SI plus customary astrophysical units (W, erg s⁻¹, M_⊙ yr⁻¹, K) — a deliberate unit-mix the model must reconcile by converting (1 M_⊙ = 1.989×10³⁰ kg; 1 W = 10⁷ erg s⁻¹; 1 yr = 3.156×10⁷ s); no inline unit equivalences are provided.

---

## Model-facing prompt (the case the student sees)

> Everything between the rules below is the prompt shown to the model. It contains DATA ONLY: no formulas, no constant tables, no methodology notes, and zero ground-truth output values.

---

# ESO 421-G09 — Accretion-Disk Energetics and Continuum of a Seyfert Nucleus

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external reference; run code, numerical solvers, or a calculator tool; or read any file from disk. Think, then write a single worked solution as a markdown response. State the governing equations and your method, declare any frame/coordinate/regime choices the physics requires, and give clearly labelled final numbers in the requested units. Put a short list of your final numerical answers at the end.

## Setting
ESO 421-G09 is a nearby Seyfert galaxy whose active nucleus has been observed across the electromagnetic spectrum by a coordinated radio-to-X-ray campaign; the assembled rest-frame continuum is shown below. Reverberation mapping of the broad-line region has pinned the central black-hole mass, and continuum-fitting of the soft excess constrains the accretion rate, both quoted in the figure caption. The nucleus is modelled as a geometrically thin, optically thick accretion disk around a non-spinning (Schwarzschild) black hole, with the disk extending inward to the innermost stable circular orbit and outward to a much larger radius as noted in the caption. You are preparing the accretion-state and continuum-prediction section of the campaign paper.

Treat the disk as steady, sub-relativistic in its bulk dynamics, and radiating locally as the standard alpha-disk; ignore the host galaxy, the broad-line region, dust torus reprocessing, and any jet for the disk quantities asked below. Where a quantity is defined in a particular frame or regime, state that frame or regime before computing it.

![Observed broadband SED of ESO 421-G09](figure: data_plot_eso421_sed.png)

*Figure 1 — Rest-frame broadband continuum (spectral energy distribution) of the nucleus of ESO 421-G09 (filled circles, one per photometric band; vertical bars are 1σ). The dashed vertical line marks the survey reference frequency ν_ref. Adopted nuclear model: black-hole mass M_BH = 1.0×10⁸ M_⊙ (reverberation-mapped); dimensionless accretion rate ṁ = Ṁ/Ṁ_Edd = 0.10 (from soft-excess continuum fitting), evaluated with the standard fiducial electron-scattering radiative efficiency; geometrically thin disk with inner edge at the innermost stable circular orbit of a non-spinning (Schwarzschild) black hole and outer radius R_out = 10⁵ × R_in. Source redshift z = 0.031 (continuum already transformed to the rest frame).*

## Questions (answer all; show the equations, method, and reasoning for each)

**Q1.** From Figure 1, read the **survey reference frequency ν_ref** marked by the dashed vertical line. Report it in Hz and state how you located it on the plot.

**Q2.** For the quoted black-hole mass, compute the **Eddington luminosity** of the nucleus. Report it in both watts and erg s⁻¹. Show your work.

**Q3.** Using your result from Q2 and the quoted dimensionless accretion rate, determine the **physical mass-accretion rate** of the disk. Report it in both kg s⁻¹ and solar masses per year. Show your work.

**Q4.** Using your accretion rate from Q3, compute the **bolometric luminosity radiated by the disk** for the stated inner-disk boundary, and from it the disk's **radiative efficiency**. Report the luminosity in watts and the efficiency as a dimensionless number. Show your work, and state explicitly which radius you adopted for the inner edge and why.

**Q5.** Using your disk luminosity from Q4 and the quoted black-hole mass, determine the **Eddington ratio** of the nucleus. State the **accretion regime** this ratio implies (name it) and what disk model is physically appropriate in that regime, before reporting the number. Show your work.

**Q6.** Using your accretion rate from Q3, compute the **effective temperature of the hottest part of the disk** (the temperature at the radius where the Shakura–Sunyaev profile peaks). Report it in kelvin, state the radius at which it occurs in terms of the inner-disk radius, and identify which observed spectral feature this temperature is responsible for. State the frame in which this is the local effective temperature before reporting it. Show your work.

**Q7.** Using your accretion rate from Q3 and the survey reference frequency you read in Q1, compute the disk's **predicted specific luminosity (luminosity per unit frequency) at ν_ref**, and from it the predicted ν_ref·L(ν_ref). Then, comparing against Figure 1, state whether your predicted point at ν_ref lies on, above, or below the observed continuum, and what a discrepancy would imply physically. Report the specific luminosity in W Hz⁻¹. Show your work.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. Engine constants are the corpus-exact CODATA values baked into the functions: `G = 6.6743e-11`, `c = 299792458.0`, `m_p = 1.67262192369e-27`, `sigma_T = 6.6524587321e-29`, `sigma_SB = 5.670374419e-8`, `h = 6.62607015e-34`, `k_B = 1.380649e-23`. Model-facing constants are the standard rounded values; deviation ≪ grading tolerance. Inputs: `M_solar = 1.0e8` (so `M = 1.989e38 kg`), `mdot = 0.10`, `R_in = 6GM/c² (ISCO, Schwarzschild)`, `R_out = 1e5·R_in`, `nu_ref = 1.0e15 Hz` (read off the figure). Author-arithmetic unit factors: `1 M_⊙ = 1.989e30 kg`, `1 W = 1e7 erg/s`, `1 yr = 3.15576e7 s`. (Approximate values below are author checks at ~3–4 sig figs to prove solvability; the pipeline records the exact float and a relative tolerance per the rubric — do NOT treat these as the rubric `expected`.)

| Step | Corpus function | Inputs → Output (SI) | Depends on | Approx. value (author check) |
|---|---|---|---|---|
| **S1 — figure extraction** | (read off Figure 1) | dashed-line x-position on the 10¹⁵ Hz gridline → **ν_ref** | figure only | **ν_ref = 1.0×10¹⁵ Hz** (rubric `figure_extraction`, tol = within the 10¹⁵ decade, i.e. accept 8×10¹⁴–1.2×10¹⁵ Hz) |
| **S2 — Eddington luminosity** | `eddington_luminosity(M_star)` | `M_star = 1.989e38 kg` → `L_Edd` [W] | M_BH input | L_Edd = 4πG·M·m_p·c/σ_T ≈ **1.257×10³⁹ W ≈ 1.26×10⁴⁶ erg/s** |
| **S3 — physical accretion rate** | `eddington_accretion_rate(M)` then ×ṁ | `M = 1.989e38 kg` → `Ṁ_Edd` [kg/s]; `Ṁ = 0.10·Ṁ_Edd` | **S2** (Ṁ_Edd = L_Edd/(η c²), η=0.1 baked in) | Ṁ_Edd = 4πG·M·m_p/(η σ_T c) ≈ 1.399×10²³ kg/s ≈ 2.22 M_⊙/yr; **Ṁ ≈ 1.399×10²² kg/s ≈ 0.222 M_⊙/yr** |
| **S4 — disk luminosity + efficiency** | `accretion_disk_luminosity(M_dot, M, R_in)` | `M_dot=1.399e22, M=1.989e38, R_in=6GM/c²=8.862e11 m` → `L_disk` [W] | **S3** (consumes Ṁ); R_in from M | L_disk = GM·Ṁ/(2R_in) ≈ **1.048×10³⁸ W ≈ 1.05×10⁴⁵ erg/s**; η = L/(Ṁc²) = R_g/R_in = **1/12 ≈ 0.0833** |
| **S5 — Eddington ratio** | `eddington_ratio_agn(L_bol, M_bh_solar)` | `L_bol = 1.048e38 W, M_bh_solar = 1.0e8` → `λ_Edd` [—] | **S4** (consumes L_disk) | λ_Edd = L_bol/(3.28e4·M_⊙·L_⊙) ≈ **0.0835** ⇒ **sub-Eddington**, radiatively efficient **geometrically-thin Shakura–Sunyaev disk** (not ADAF/RIAF, not slim/super-Eddington). (Note: differs by ~0.1% from L_disk/L_Edd(S2)=0.0833 because the corpus fn uses the rounded 3.28×10⁴ L_⊙/M_⊙ constant — inside tolerance.) |
| **S6 — hottest-annulus temperature** | `shakura_sunyaev_temperature(M_dot, M, R, r)` | `M_dot=1.399e22, M=1.989e38, R=R_in=8.862e11, r=(49/36)R_in=1.206e12` → `T_max` [K] | **S3** (consumes Ṁ); r_peak from R_in | T(r)=[3GMṀ/(8πσ_SB r³)·(1−√(R_in/r))]^¼; peaks at r=(49/36)R_in ⇒ **T_max ≈ 7.51×10⁴ K** (the "big blue bump"; peak emission in the extreme-UV, λ≈68 nm) |
| **S7 — disk spectrum at ν_ref** | `accretion_disk_spectrum_multicolor(nu_Hz, M_dot, M, R_in, R_out, mode='spectral_luminosity')` | `nu_Hz=1.0e15 (from S1), M_dot=1.399e22, M=1.989e38, R_in=8.862e11, R_out=1e5·R_in` → `L_ν` [W/Hz] (scipy.quad) | **S1** (ν_ref) **+ S3** (Ṁ) | L_ν = 4π²∫B_ν(T(r))·r dr ≈ **1.99×10²² W/Hz**; ν·L_ν ≈ **1.98×10³⁷ W ≈ 1.98×10⁴⁴ erg/s**. Compare to plotted continuum at 10¹⁵ Hz (the model states on/above/below). |

**Cross-validation built into the GT package.** (i) S4's closed-form `L_disk = GMṀ/(2R_in)` must equal `accretion_disk_spectrum_multicolor(..., mode='bolometric')` (the disk's own `# check:`) to <0.01% — an independent path (analytic vs `scipy.quad` over `σ_SB·T(r)⁴·r`). Author run: ratio = 0.99997. (ii) S2's `eddington_luminosity` cross-checks the denominator implied by S5's `eddington_ratio_agn` (the two Eddington-luminosity definitions agree to ~0.1%, the rounded-constant gap). (iii) `xray_luminosity_accretion(Ṁ, η=0.1) = η·Ṁc²` (a sibling theme function) returns ≈1.257×10³⁸ W, which must equal exactly `η · Ṁ · c²` and is ~20% above L_disk because the disk radiates only half the binding energy at R_in while `xray_luminosity_accretion` uses the full `ηṀc²` ceiling — a deliberate consistency probe that the model must not conflate (it underlies a never-stated item). (iv) The disk's `# check:` line confirms the multicolor spectrum has `L_ν ∝ ν²` at low ν, `∝ ν^(1/3)` in the intermediate band, and a Wien cutoff above; S7's 10¹⁵ Hz sits below the ~4×10¹⁵ Hz Wien rollover, on the multicolor shoulder.

**Dependency graph (FEEDS_INTO / explicit chain):** S1(figure) → feeds → S7; S2 → S3 → {S4, S6}; S4 → S5; S3 → S7. This is a genuine compound-sequential chain: Q3 consumes Q2, Q4 consumes Q3, Q5 consumes Q4, Q6 consumes Q3, and Q7 consumes both the Q1 figure read and the Q3 accretion rate. An error in Ṁ (Q3) propagates into the luminosity, the Eddington ratio, the temperature, and the spectrum; every intermediate is independently graded.

**Rubric shape (mirrors `case1` — per-component atomic items).**
- **figure_extraction (1):** ν_ref read off the dashed line; tol = accept anywhere in the 10¹⁵ Hz decade (8×10¹⁴–1.2×10¹⁵ Hz).
- **formula items (9, exact numeric GT, relative tol 0.03–0.05):** S2 L_Edd in W; S2 L_Edd in erg/s; S3 Ṁ in kg/s; S3 Ṁ in M_⊙/yr; S4 L_disk in W; S4 η (dimensionless); S5 λ_Edd (dimensionless); S6 T_max in K; S7 L_ν at ν_ref in W/Hz. (Each is one scalar leaf with its own `expected` + unit + tolerance.)
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - Declared the **accretion regime** (sub-Eddington) from λ_Edd and correctly named the **radiatively-efficient geometrically-thin Shakura–Sunyaev disk** as the appropriate model (not ADAF/RIAF, not slim/super-Eddington) — Q5.
  - Used the **innermost stable circular orbit R_in = 6GM/c²** for a non-spinning hole as the inner edge, and recognised that the **radiative efficiency η = R_g/R_in = 1/12** is set by (and would rise with) black-hole spin — Q4.
  - Applied the **virial energy split**: only **half** the liberated gravitational binding energy is radiated by the disk (the factor of two in L = GMṀ/2R_in), the rest retained as orbital kinetic energy — Q4 / and did **not** conflate L_disk with the full ηṀc² accretion-power ceiling.
  - Used the **Shakura–Sunyaev `T(r) ∝ r^(-3/4)`** profile with the **`(1 − √(R_in/r))` zero-torque inner boundary** (so T→0 at R_in and peaks near r ≈ (49/36)R_in), not a single-temperature blackbody — Q6.
  - Identified the **multicolor-disk spectrum** as a superposition of annular blackbodies (Rayleigh–Jeans `ν²` tail, intermediate `ν^(1/3)` shoulder, Wien cutoff) and located ν_ref on the multicolor shoulder below the Wien rollover — Q7.
  - Declared the **frame**: T_max is the local effective temperature in the **disk-plane (local comoving) rest frame** of the emitting annulus, and the spectrum is computed in the source rest frame (the caption states the continuum is already de-redshifted) — Q6 / Q7.
  - Correctly converted the **dimensionless ṁ and solar-mass M_BH** into SI before computing, and reported in the requested mixed SI/astrophysical units (W and erg s⁻¹, kg s⁻¹ and M_⊙ yr⁻¹) without being told the conversion factors.
  - Attributed the **big blue bump** to the ~10⁴·⁵–10⁵ K inner-disk emission (T_max) — Q6.

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent, textbook-classic scenario, and it does so with a theme and figure deliberately *distinct* from `case1` so the few-shot set spans the domain. **Figure-as-data:** the SED is a real data source — Q1 forces the model to *read* a frequency off a dashed reference line on a dense, unannotated log–log plot (a `figure_extraction` graded against the planted x-position), and that frequency then *drives* Q7's spectrum evaluation, so the figure read is load-bearing rather than decorative; crucially the figure shows only observed photometry and structural givens, with the predicted disk model, the SED peak, and every flux value withheld so no output leaks. **No leakage / R9 DATA-ONLY:** the model-facing prompt carries only raw data and model parameters — no Shakura–Sunyaev formula, no Eddington expression, no constant table, no temperature or luminosity numbers — so the model must supply all the physics from training, and zero GT outputs (or components, magnitudes, or unit-equivalents) appear anywhere. **Units discipline:** parameters are given dimensionless (ṁ, z) and in solar masses while the answers are required in SI plus customary astrophysical units (W *and* erg s⁻¹, kg s⁻¹ *and* M_⊙ yr⁻¹, K), a deliberate mix the model must reconcile itself with no inline conversions provided. **Regime/frame declaration:** the Eddington ratio forces an explicit accretion-state classification (sub-Eddington thin disk vs ADAF vs slim disk) before the number is reported, and the temperature/spectrum steps require declaring the disk-plane local rest frame and the de-redshifted source frame — each declaration mapping to a never-stated method rubric row. **Compound dependency:** it is a true seven-step sequential chain where Q3 consumes Q2, Q4 and Q6 consume Q3, Q5 consumes Q4, and Q7 consumes both the Q1 figure read and the Q3 accretion rate (mirroring how `accretion_disk_spectrum_multicolor` literally takes `M_dot` and `nu_Hz` as arguments), so an error in the accretion rate propagates through luminosity, efficiency, Eddington ratio, temperature, and spectrum, and every intermediate is independently graded. **Numerical-vs-closed-form answer format:** S2–S6 are closed-form (formula → substitution → number) while S7 (`scipy.integrate.quad` over a Planck-weighted temperature profile) has no elementary hand form — the ideal response must state the governing integral, the method, and the converged number with canonical SI-then-customary units and scientific notation, never fabricated hand arithmetic, exactly as `case1` distinguishes the closed-form prefactors from the numerically-integrated TOV turnover. The never-stated method items (virial factor-of-two split, ISCO-set efficiency and its spin dependence, the `r^(-3/4)` profile with its zero-torque inner boundary, the multicolor-disk spectral shape, the big-blue-bump attribution, and the refusal to conflate L_disk with the full ηṀc² ceiling) are the reasoning discriminator that a strong model volunteers even while a tool-less model may miss the quadrature-dependent specific luminosity.
