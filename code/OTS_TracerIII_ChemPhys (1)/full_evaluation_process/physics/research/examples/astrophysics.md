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
