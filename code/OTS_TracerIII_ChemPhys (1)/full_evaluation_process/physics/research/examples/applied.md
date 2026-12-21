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
