# Few-shot exemplar — Photonics & Laser Physics (figure-bearing, multi-part)

> **Purpose.** A gold-standard physics RLVR case for the system prompt's example section. It teaches the generator (a) figure-as-data (a labeled APPARATUS schematic carrying INPUTS, never outputs), (b) a long compound-sequential chain where each answer feeds the next, (c) strict R9 DATA-ONLY hygiene (no formulas / constant tables / GT-output leakage in the model-facing prompt), (d) regime declaration where the physics demands it (Class-B rate-equation regime, four-level vs quasi-three-level kinetics, steady-state vs transient), and (e) the numerical-vs-closed-form answer-format discipline. It is grounded in the corpus `dynamical_problem` theme **"Laser rate-equation transients: relaxation oscillations and turn-on spiking"** so the ground-truth engine can actually execute it.
>
> **Domain:** Photonics & Laser Physics — Laser Fundamentals / Rate-Equation Dynamics
> **Corpus theme:** `Laser rate-equation transients: relaxation oscillations and turn-on spiking`
> **figure_kind:** `APPARATUS` (diode-pumped microchip-laser cavity schematic; renderer = matplotlib patches / TikZ)
> **Format vehicle:** F2 — Case Study / Vignette
> **chain_disclosure:** explicit

---

## Dynamical problem

A diode-pumped Nd:YAG microchip laser is driven from below to well above threshold; the case follows it from cold-cavity loss budgeting, through the steady-state pumping/inversion balance, to the transient relaxation-oscillation (RO) ringing the photon field and the population inversion execute as the laser settles to CW. From the resonator geometry the case computes the cold-cavity photon lifetime; from the focused 808 nm pump it computes the per-ion pump rate and the transparency (inversion-onset) pump power; their ratio fixes how far above threshold the laser runs, which together with the photon lifetime and the upper-state lifetime sets the RO frequency that appears as intensity-noise sidebands; finally the case evaluates the saturated steady-state inversion against the transparency inversion and the bleached (saturated) gain coefficient at the operating circulating intensity. The compound chain exercises the corpus functions `cavity_photon_lifetime`, `photonics_three_level_pump_rate`, `three_level_laser_threshold_pump`, `relaxation_oscillation_frequency`, `photonics_stimulated_emission_rate`, `four_level_laser_inversion`, `photonics_population_inversion_threshold`, and `gain_saturation`. The figure (a labeled cavity schematic) supplies the mirror reflectances, the physical cavity length, the distributed internal loss, the pump wavelength, and the focused pump irradiance — every one an INPUT the student must read.

This is hard for an un-augmented model in exactly the way case1 (TOV) is: the RO step is a *linearization of the two coupled nonlinear rate ODEs about their CW fixed point* (the model must know the Class-B result, not just plug numbers), the per-ion→volumetric pump-rate bridge in the inversion step is a never-stated units conversion, and the regime claims (Class-B underdamped ringing, four-level lower-level depletion, gain clamped at loss in steady state, transparency crossed before oscillation) are physics the model must volunteer without being told.

---

## Figure (figure_spec)

**figure_kind:** `APPARATUS` — a longitudinal schematic of a diode-end-pumped microchip laser cavity, rendered with matplotlib patches (rectangles for the gain crystal and mirror coatings, a tapered pump-beam cone from the left, a double-headed dimension arrow for the cavity length, leader lines to value labels) or equivalently TikZ. **Renderer:** matplotlib patches / TikZ (`role = data_source`).

**What the schematic shows.** Left to right: an 808 nm fibre-coupled diode-pump beam (drawn as a shaded cone narrowing onto the crystal face), a high-reflector (HR) input coating deposited on the left facet, a short Nd:YAG gain crystal (hatched rectangle) of length equal to the cavity length, and an output-coupler (OC) coating on the right facet from which the 1064 nm output emerges (a single arrow, unlabeled in magnitude). A horizontal dimension arrow under the crystal marks the physical cavity length. Mirror coatings carry their power-reflectance labels; the crystal carries its internal-loss label; the pump cone carries its wavelength and focused-irradiance labels. The drawing is schematic and to-scale only in aspect; **no waveform, no photon-number trace, no inversion curve, and no output-power value is drawn** — the transient/RO behaviour the questions ask for is nowhere depicted.

**LABELED GIVENS on the schematic / in its caption (these are INPUTS — every one is a value the model must read; NONE is a ground-truth output or any component, magnitude, or unit-equivalent of one):**

| Label (on figure or caption) | Value | Units | Role |
|---|---|---|---|
| Input mirror (HR) power reflectance, R₁ | `0.998` | — | cavity loss input |
| Output coupler power reflectance, R₂ | `0.97` | — | cavity loss input |
| Physical cavity length, L_cav | `8.0` | mm | cavity geometry input |
| Distributed internal (round-trip) power-loss coefficient, α | `0.20` | m⁻¹ | cavity loss input |
| Pump wavelength, λ_pump | `808` | nm | pump-photon-energy input |
| Focused pump irradiance at the crystal, I_pump | `1.6×10⁷` | W m⁻² | pump-rate input |

> Figure-extraction design: the student must read **two** givens off the schematic to answer Q1 and Q2 — the cavity length `L_cav = 8.0 mm` and the pair of mirror reflectances `(R₁, R₂)` for the photon-lifetime step (Q1), and the pump wavelength `λ_pump = 808 nm` together with the focused irradiance `I_pump = 1.6×10⁷ W m⁻²` for the pump-rate step (Q2). The labels sit on the drawing with leader lines; their exact values are recorded only in author notes / the figure-extraction rubric item as the fabricated inputs, and are graded by reading-back tolerance. No reflectance, length, or irradiance label coincides with any computed output.

**Hygiene note for the renderer.** The schematic must NOT display: the photon lifetime, the cold-cavity linewidth or finesse, the threshold pump power, the pump rate, the relaxation-oscillation frequency, the steady-state or threshold inversion, the saturated gain, the output power, or any RO/spiking waveform. It shows only the resonator geometry and the pump beam with the six labelled INPUT givens above. The cavity geometry is given in SI/practical units (mm, m⁻¹, nm, W m⁻²); the questions ask for answers in their own canonical units (ns, W, kHz, m⁻³, m⁻¹) — the model performs every unit conversion itself, and no inline unit equivalences (e.g. "= … s" next to a length) are printed anywhere. The remaining gain-medium and field parameters (cross-sections, ion density, mode volume, lifetimes, Einstein B, spectral energy density, circulating intensity, saturation intensity, small-signal gain, absorbed pump power) are supplied as DATA in the prose datasheet of the prompt, not on the figure.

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

![Schematic of the DPM-1064 diode-pumped microchip laser cavity](figure: apparatus_dpm1064_microchip_cavity.png)

*Figure 1 — Longitudinal schematic of the DPM-1064 microchip laser. Input high-reflector power reflectance R₁ = 0.998; output-coupler power reflectance R₂ = 0.97; physical cavity length L_cav = 8.0 mm; distributed internal power-loss coefficient α = 0.20 m⁻¹. Pump: λ_pump = 808 nm focused to an in-crystal irradiance I_pump = 1.6×10⁷ W m⁻². (The 1064 nm output beam exits the output coupler at right.)*

## Bench datasheet (DPM-1064 gain medium and operating field)
- Nd³⁺ active-ion number density in the pumped volume: **N_total = 6.0×10²⁵ m⁻³**
- Upper-laser-level (⁴F_3/2) fluorescence lifetime: **τ = 230 µs** (use this for both the upper-state storage time and the fluorescence time that governs the ringing)
- Pump-band absorption cross-section at 808 nm: **σ_abs(pump) = 7.0×10⁻²⁴ m²**
- Pumped mode volume in the crystal: **V = 4.0×10⁻¹² m³**
- Absorbed pump power at the operating point: **P_abs = 1.10 W**
- Stimulated-emission rate coefficient (Einstein B) for the 1064 nm transition: **B₂₁ = 1.5×10¹⁹ m³ J⁻¹ s⁻²**
- Spectral energy density of the circulating field at the laser line: **ρ(ν) = 2.6×10⁻¹⁶ J s m⁻³**
- Stimulated-emission cross-section at 1064 nm: **σ_em = 2.8×10⁻²³ m²**
- Ground-state reabsorption cross-section at 1064 nm: **σ_abs(signal) = 7.0×10⁻²⁵ m²**
- Small-signal (unsaturated) gain coefficient at the operating inversion: **g₀ = 0.85 m⁻¹**
- Circulating (intracavity) optical intensity at the operating point: **I_circ = 5.4×10⁹ W m⁻²**
- Gain-medium saturation intensity at 1064 nm: **I_sat = 1.8×10⁹ W m⁻²**

## Questions (answer all; show the equations, method, and reasoning for each)

**Q1.** From Figure 1, read the resonator geometry (the two mirror power reflectances and the physical cavity length) and the internal loss, and determine the **cold-cavity photon lifetime** of the empty resonator (no gain). Report it in nanoseconds, and state how you located each value on the schematic. Show your work.

**Q2.** From Figure 1, read the pump wavelength and the focused in-crystal pump irradiance. Determine the **per-ion optical pumping rate** (the probability per unit time that a single ground-state Nd³⁺ ion absorbs a pump photon) at this irradiance. Report it in s⁻¹. State the photon-energy value you used and how you obtained it from the pump wavelength. Show your work.

**Q3.** Using the datasheet, determine the **absorbed pump power at which the gain medium just reaches inversion (transparency) onset** for this active-ion density, upper-state lifetime, pump-photon energy, and pumped mode volume. Report it in milliwatts. Then, using the operating absorbed pump power from the datasheet, give the **dimensionless pump parameter** (how many times above that inversion-onset pump the laser is actually driven). Show your work.

**Q4.** Using your cold-cavity photon lifetime from Q1, the upper-state lifetime, and your dimensionless pump parameter from Q3, determine the laser's **relaxation-oscillation frequency** — the natural ringing frequency at which the intracavity photon number and the population inversion exchange energy as the laser settles toward CW after turn-on. Report it in kHz. State explicitly which dynamical regime this laser is in and why a relaxation oscillation (rather than a monotonic relaxation) is expected. Show your work.

**Q5.** From the Einstein-B coefficient and the spectral energy density in the datasheet, determine the **per-ion stimulated-emission rate** of the circulating field. Then, combining this with the pumping established in Q2 and the upper-state lifetime, determine the **steady-state population-inversion density** the operating laser holds. Report the stimulated-emission rate in s⁻¹ and the inversion density in m⁻³. State and justify the level-scheme idealization you adopt for the inversion, and be explicit about how you convert the per-ion pumping of Q2 into the volumetric pump rate the inversion balance requires. Show your work.

**Q6.** Determine the **transparency (threshold) inversion density** at the 1064 nm signal for this gain medium from its emission and reabsorption cross-sections and total ion density, and compare it with your operating inversion from Q5 (state by what factor the operating inversion exceeds transparency). Then determine the **saturated (bleached) gain coefficient** the circulating field actually experiences at the operating intracavity intensity. Report the transparency inversion in m⁻³ and the saturated gain in m⁻¹, and comment on what the relationship between the saturated gain and the round-trip loss implied by Q1 says about steady-state operation. Show your work.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by **live calls** to the named corpus functions in `data/File/physics_functions_01-06-2026.py`. Engine constants: `c = scipy.constants.c = 299792458.0 m/s`, `h = 6.62607015e-34 J s` (the photon energy `h_nu_pump = h*c/λ_pump` is computed, not given). Model-facing constants are the standard rounded values; deviation ≪ grading tolerance. Inputs are exactly the figure givens + datasheet (SI): `R1=0.998, R2=0.97, L_cav=8.0e-3 m, alpha=0.20 m^-1, λ_pump=808e-9 m, I_pump=1.6e7 W/m^2`; `N_total=6.0e25 m^-3, tau=230e-6 s, sigma_abs_pump=7.0e-24 m^2, V=4.0e-12 m^3, P_abs=1.10 W, B21=1.5e19, rho=2.6e-16, sigma_em=2.8e-23 m^2, sigma_abs_sig=7.0e-25 m^2, g0=0.85 m^-1, I_circ=5.4e9 W/m^2, I_sat=1.8e9 W/m^2`. (The "Computed value" column below is the exact float emitted by the live call, rounded for display; the pipeline records the full float and a per-component relative tolerance per the rubric — these are the GT `expected`, frozen before any prose.)

| Step | Corpus function | Inputs → Output (SI) | Depends on | Computed value (live call) |
|---|---|---|---|---|
| **S1 — cold-cavity photon lifetime** | `cavity_photon_lifetime(R1, R2, L_cav, alpha_loss)` | `R1=0.998, R2=0.97, L_cav=8.0e-3, alpha_loss=0.20` → `tau_c` [s] = `2·L_cav / (c·(−ln(R1·R2) + 2·alpha·L_cav))` | figure only (R₁,R₂,L_cav,α) | `tau_c = 1.4966e-9 s` → **1.497 ns** |
| **S2 — pump photon energy + per-ion pump rate** | `photonics_three_level_pump_rate(sigma_abs, I_pump, h_nu)` with `h_nu = h·c/λ_pump` | `sigma_abs=7.0e-24, I_pump=1.6e7, h_nu=h·c/808e-9` → `R` [s⁻¹] = `sigma_abs·I_pump/h_nu` | figure (λ_pump, I_pump) | `h_nu_pump = 2.4585e-19 J (= 1.534 eV)`; `R = 455.6 s⁻¹` → **≈ 4.56×10² s⁻¹** |
| **S3 — transparency pump power + pump parameter r** | `three_level_laser_threshold_pump(N_total, tau_upper, h_nu_pump, V_mode_vol)` | `N_total=6.0e25, tau_upper=230e-6, h_nu_pump=2.4585e-19, V_mode_vol=4.0e-12` → `P_th` [W] = `N_total·h_nu_pump·V/(2·tau_upper)` | **S2** (uses the S2 pump-photon energy) | `P_th = 0.12827 W` → **128.3 mW**; `r = P_abs/P_th = 1.10/0.12827 =` **8.576** (dimensionless) |
| **S4 — relaxation-oscillation frequency** | `relaxation_oscillation_frequency(tau_c, tau_f, r_pump)` | `tau_c=1.4966e-9` (from S1), `tau_f=230e-6`, `r_pump=8.576` (from S3) → `f_ro` [Hz] = `sqrt((r−1)/(tau_c·tau_f))/(2π)` | **S1 and S3** (joins the loss branch and the pump branch) | `f_ro = 7.4665e5 Hz` → **746.7 kHz** |
| **S5a — per-ion stimulated-emission rate** | `photonics_stimulated_emission_rate(B_coeff, rho_radiation)` | `B_coeff=1.5e19, rho_radiation=2.6e-16` → `W_stim` [s⁻¹] = `B·rho` | independent (field inputs) | `W_stim = 3900 s⁻¹` (W_stim·τ = 0.897, moderate saturation) |
| **S5b — steady-state inversion density** | `four_level_laser_inversion(R_pump, W_stim, tau_upper)` | `R_pump = R·N_total = 455.6·6.0e25 = 2.733e28 s⁻¹m⁻³` (per-ion→volumetric bridge), `W_stim=3900` (S5a), `tau_upper=230e-6` → `ΔN` [m⁻³] = `R_pump·tau_upper/(1+W_stim·tau_upper)` | **S2 and S5a** (volumetric pump rate from S2; saturation from S5a) | `ΔN = 3.314e24 m⁻³` → **≈ 3.31×10²⁴ m⁻³** |
| **S6a — transparency (threshold) inversion** | `photonics_population_inversion_threshold(N_total, sigma_em, sigma_abs)` | `N_total=6.0e25, sigma_em=2.8e-23, sigma_abs=7.0e-25` → `N2_th` [m⁻³] = `sigma_abs·N_total/(sigma_em+sigma_abs)` | independent (signal-line inputs) | `N2_th = 1.4634e24 m⁻³`; `ΔN/N2_th =` **2.26** (operating inversion is ~2.3× transparency ⇒ net gain, lasing) |
| **S6b — saturated (bleached) gain** | `gain_saturation(g0, I_intensity, I_sat)` | `g0=0.85, I_intensity=5.4e9, I_sat=1.8e9` → `g` [m⁻¹] = `g0/(1+I/I_sat)` | independent (field inputs) | `g = 0.2125 m⁻¹` → **0.213 m⁻¹** (compressed from g₀=0.85 ⇒ ~4× saturated) |

**Cross-validation built into the GT package.** (i) Loss consistency: the per-round-trip fractional power loss `δ_rt = −ln(R1·R2) + 2·α·L_cav` that `cavity_photon_lifetime` uses to make `tau_c` (S1) must reproduce `tau_c = 2·L_cav/(c·δ_rt)` to machine precision — a single-function internal check. (ii) Above-threshold consistency: `r > 1` (S3) is a hard precondition for `relaxation_oscillation_frequency` (S4) to return a real number; the pipeline asserts `r_pump > 1` before the S4 call (it is 8.576, safely above). (iii) Gain-clamping sanity: the saturated gain g (S6b) and the inversion ratio ΔN/N2_th > 1 (S6a) must be mutually consistent with a laser that oscillates (positive net gain at transparency-exceeded inversion) yet clamps near the round-trip loss in steady state — the author check confirms ΔN/N2_th = 2.26 > 1 and g compressed well below g₀. (iv) Units bridge: S5b's `R_pump` is volumetric (s⁻¹ m⁻³) whereas S2's `R` is per-ion (s⁻¹); the GT multiplies by `N_total`, and the harness records `inputs_used` for S5b as the volumetric value so the per-ion→volumetric step is auditable (and is the never-stated method item below).

**Dependency graph (FEEDS_INTO / explicit chain):** S1(figure) → **S4**; S2(figure) → **S3** → **S4** (S4 consumes both S1 and S3); S2 → **S5b**; S5a → **S5b**; S6a, S6b independent leaves compared against S5b/S1. This is a genuine compound-sequential chain: Q3 consumes Q2's photon energy, Q4 consumes both Q1 and Q3, Q5 consumes Q2 (as a volumetric rate) and Q5a, and Q6 compares against Q5 and against the loss implied by Q1. An error in the photon energy (Q2) propagates into both the threshold power (Q3 → the pump parameter → Q4) and the inversion (Q5); an error in the photon lifetime (Q1) propagates into Q4.

**Rubric shape (mirrors case1 — per-component atomic items).**
- **figure_extraction (2):** the cavity length `L_cav = 8.0 mm` read off the dimension arrow (tol ±0.1 mm); the focused pump irradiance `I_pump = 1.6×10⁷ W m⁻²` read off the pump-cone label (tol ±5% rel). (Mirror reflectances and λ_pump are also figure reads but are consumed inside S1/S2 numeric items rather than graded as standalone extractions.)
- **formula items (8, exact numeric GT, relative tol 0.02–0.05):** S1 tau_c in ns; S2 R in s⁻¹; S3 P_th in mW; S3 pump parameter r (dimensionless); S4 f_ro in kHz; S5a W_stim in s⁻¹; S5b ΔN in m⁻³; S6a N2_th in m⁻³; S6b saturated g in m⁻¹. (Each is one scalar leaf with its own `expected`+unit+tolerance; the pump parameter r is graded as a value, not derived from a leaked output.)
- **llm_judge / never_stated method items (yes/no, ~10–15% of reward):**
  - Declared the **Class-B (underdamped) rate-equation regime** — slow photon decay and slow inversion decay, fast polarization adiabatically eliminated — and explained that the lag between gain and loss is what makes the relaxation *oscillate* rather than relax monotonically (Class-A) before computing f_ro.
  - Used the **cold-cavity (no-gain)** loss budget for the photon lifetime — i.e. recognized τ_c is a passive-resonator property set by mirror + distributed loss, not the above-threshold gain-clamped state.
  - Correctly bridged the **per-ion pump rate (s⁻¹) to a volumetric pump rate (s⁻¹ m⁻³)** by multiplying by the ion density before using the four-level inversion balance — and did not feed the bare per-ion rate into the inversion formula (the planted units trap).
  - Adopted and justified the **four-level idealization** for the inversion (lower laser level rapidly depleted ⇒ ΔN ≈ N₂), and stated that the same stimulated rate that gives gain also saturates the inversion (the 1/(1+W·τ) clamp).
  - Recognized that the laser must **cross transparency before it can oscillate** (ΔN must exceed the transparency inversion N2_th for net signal gain), and that the lasing-oscillation threshold is *higher still* than the bare inversion-onset pump because round-trip cavity loss must also be overcome — i.e. the transparency pump of Q3 is a lower bound, not the oscillation threshold.
  - Stated that in steady-state CW the **saturated round-trip gain clamps to the round-trip loss** (gain = loss), so the bleached g of Q6 is the operating-point gain, and the small-signal g₀ applies only transiently/below saturation.
  - Reported the RO frequency as a **transient/noise property** (it sets the relative-intensity-noise sideband and the direct-modulation resonance), not a steady-state observable, and noted it scales as √(r−1) and as the geometric-mean inverse of the two lifetimes.

---

## Why this is a good example

This exemplar teaches the generator the full bundle of physics-RLVR disciplines on one coherent laser-dynamics scenario. **Figure-as-data:** the cavity schematic is a real data source — Q1 and Q2 force the model to *read* the resonator geometry, the internal loss, the pump wavelength, and the focused irradiance off a labeled APPARATUS drawing (two of these graded as explicit `figure_extraction` items), and the schematic's labels are strictly INPUTS with every dynamical output (photon lifetime, threshold power, RO frequency, inversion, gain) deliberately withheld and never drawn. **No leakage / R9 DATA-ONLY:** the model-facing prompt carries only the schematic and a raw bench datasheet of numbers — no rate equations, no photon-lifetime or threshold formula, no Einstein-relation cheat sheet, no constant table — so the model must supply all the physics from training, and zero GT outputs (or components, magnitudes, or unit-equivalents) appear anywhere, including the deliberate absence of any "= … ns/W/Hz" annotation next to a figure label. **Units discipline:** the figure is in mm / m⁻¹ / nm / W m⁻², the datasheet mixes µs, m⁻³, m², J s m⁻³ and m³ J⁻¹ s⁻², and the answers are requested in ns / s⁻¹ / mW / kHz / m⁻³ / m⁻¹ — the model converts throughout (notably forming the pump photon energy h·c/λ from a wavelength, and bridging a per-ion rate to a volumetric rate) with no inline conversions provided. **Regime declaration:** the RO frequency is meaningful only in the Class-B underdamped regime and only above threshold (r > 1), and the inversion step depends on the four-level idealization, so the prompt explicitly demands the model declare the dynamical regime and level scheme before computing — each declaration mapping to a method rubric row. **Compound dependency:** it is a true ≥5-step (here 6-question, 8-function) sequential chain where Q3 consumes Q2's photon energy, Q4 consumes *both* Q1 and Q3, Q5 consumes Q2 and Q5a, and Q6 compares against Q5 and the Q1 loss — so an error propagates and every intermediate is independently graded, exactly as case1's TOV chain grades each sub-answer. **Numerical-vs-closed-form answer format:** every step here has a closed-form corpus expression, so the ideal response states the governing equation, the substituted inputs, and the number with canonical units and scientific notation — but the *physics content* (recognizing the RO step as a linearization of coupled nonlinear ODEs about the CW fixed point, the gain-clamping condition, the transparency-before-oscillation ordering) is what a strong model must volunteer, and the never-stated method items (Class-B ringing, cold-cavity loss, per-ion→volumetric bridge, four-level idealization, gain = loss clamp, transparency crossing, RO as a noise/transient property) are the reasoning discriminator that separates a model that merely arithmetically chains the formulas from one that understands laser dynamics, mirroring how case1 rewards volunteering the relativistic TOV physics even while a tool-less model may slip on the exact numbers.
