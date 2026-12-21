# Few-shot exemplar — Medical Physics

> **Domain:** Medical Physics
> **dynamical_problem theme:** *proton / heavy-ion Bragg-peak depth-dose and range modelling*
> **figure_kind:** `DATA_PLOT` (pristine proton depth-dose curve in a water phantom; labels = inputs only)
> **chain_disclosure:** `explicit` (each sub-question says "use your result from Q_n")
> **Corpus functions exercised (GT chain is exactly these):**
> `bragg_peak_range_proton`, `bragg_peak_proton_depth`, `range_straggling_proton`,
> `highland_multiple_scattering`, `relative_biological_effectiveness`, `proton_rbe`
> (with `carbon_ion_rbe` used only as the author's distractor/contrast anchor — NOT a graded GT leaf).
>
> This is an authoring template for the generator. The **Model-facing prompt** section is the only part
> the student/policy sees. Everything under **Ground-truth chain** and **Why this is a good example** is
> author-only and is NEVER shown to the model (it would violate R2/R9 leakage rules).

---

## Dynamical problem

A clinical proton-therapy pencil beam enters a water phantom (the standard tissue surrogate for
commissioning and treatment-planning QA). A monoenergetic proton beam slows in the continuous-slowing-down
approximation and deposits its dose maximum in the sharply localized **Bragg peak** just before stopping; a
plastic **range-shifter** slab upstream pulls the peak shallower, and the beam must reach a tumour at a
prescribed depth in soft tissue. The case asks the student to (1) read the incident energy and geometry off
a measured depth-dose curve, (2) compute the CSDA range in water, (3) propagate that range through a
denser tissue to a geometric Bragg-peak depth, (4) quantify the distal-edge sharpness from range straggling,
(5) quantify the lateral penumbra from Highland multiple-Coulomb-scattering, and (6) convert a prescribed
physical dose into a clinical RBE-weighted biological dose and back-solve the measured proton isoeffect
dose into an RBE for cross-check. The scenario exercises the corpus functions
`bragg_peak_range_proton`, `bragg_peak_proton_depth`, `range_straggling_proton`,
`highland_multiple_scattering`, `relative_biological_effectiveness`, and `proton_rbe`.

This is a genuine *compound-sequential* chain: the range (Q2) feeds the straggling width (Q4); the read-off
energy and momentum (Q1) feed both the range and the scattering angle; the geometric peak depth (Q3) sets
the slab path length used in scattering; the RBE-weighted dose (Q5) and the back-solved RBE (Q6) close the
biological loop. No step's answer is stated anywhere; each must be earned, and the figure carries two of the
inputs.

---

## Figure (figure_spec)

**figure_kind:** `DATA_PLOT` — pristine (unmodulated) proton depth-dose curve.
**renderer:** matplotlib (single panel; reuse the chart-codegen lane). Curve drawn as a smooth relative-dose
profile vs depth with a low entrance plateau, a gentle rise, a sharp Bragg peak, and a steep distal
fall-off. Gridlines on. The peak's *position* and *height* must NOT be annotated with a numeric value —
the model may see the curve shape, but the peak depth is a GT output (Q3-adjacent) and must be read by the
solver from physics, not lifted off an axis label.

**Title:** "Measured pristine Bragg curve — proton beam line QA, water phantom"

**Axes:**
- x-axis: "Depth in water (cm)" — linear, 0 to ~22 cm, gridlines every 2 cm. (Range tick marks present so
  the *given* slab/standoff geometry can be read, but the peak is deliberately positioned mid-grid so its
  depth is NOT a clean gridline value — reading the peak depth off the axis is forbidden and would be
  wrong anyway because the question asks for the depth in *muscle*, not water.)
- y-axis: "Relative dose (% of peak)" — 0 to 110 %, gridlines every 20 %.

**Labeled givens on the figure (these are INPUTS the model must read; none is a GT output):**

| Label on figure | Value (with units) | Role |
| --- | --- | --- |
| Annotation box "Beam energy at phantom entrance" | **E = 160 MeV** | leaf input → Q1 momentum, Q2 range |
| Annotation box "Range-shifter (PMMA) in beam" | **slab thickness t = 1.20 cm** | geometry context (NOT consumed by GT leaves; realistic distractor / sets the standoff) |
| Horizontal dimension arrow "Phantom-entrance → distal QA chamber" | **path length L = 3.5 cm** | leaf input → Q4 Highland scattering path |
| Inset text "Proton rest energy" | **m_p c² = 938.3 MeV** | physical constant the model must use (declared as a value, not a formula) |
| Caption note | "Curve normalized to peak = 100 %. Beam current and chamber gain omitted." | sets the y-normalization convention |

**Leakage guardrails on the figure (author must enforce):**
- The Bragg-peak depth, the straggling σ, the lateral penumbra, the RBE, and the biological dose
  **never appear** as a label, callout, gridline value, or text box. The figure shows only the curve shape
  plus the five labeled givens above.
- The distal fall-off is drawn from a generic blur kernel chosen for *appearance only*; its width must not
  encode the true `range_straggling_proton` output (no "σ = … mm" annotation, no measurable 80–20 distance
  printed). If a careful reader could back out σ to 2 significant figures from printed tick values, the
  figure leaks — redraw with the distal edge between gridlines.
- The energy label reads "160 MeV" exactly once; do not also tabulate it in the prose (chart-first rule:
  the energy is a figure-only given).

---

## Model-facing prompt (the case the student sees)

> Everything below is the prompt the policy receives. It contains DATA + the figure reference + the
> compound chain. No equations, no constant tables, no worked values, no GT outputs.

---

# Proton Beam Commissioning — Bragg Peak, Beam Spread, and Biological Dose

## Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT** use web search or any external reference;
run code, numerical solvers, or a calculator tool; or read any file from disk. Think and write a single
worked solution as a markdown response. State the governing physics and your method, **declare your frame,
coordinate convention, and any regime/limit assumptions you rely on** (this beam line operates in a regime
where some standard approximations apply and others do not — say which, and justify it with the relevant
dimensionless comparison), and give clearly labeled final numbers in the requested units. Put a short list
of your final numerical answers at the end.

## Setting
You are the medical physicist commissioning a new pencil-beam scanning proton line. This morning's QA scan
in the water phantom is shown in the figure below. The clinical target for the afternoon's plan is a small
lesion embedded in **skeletal muscle** (treat the muscle as the relevant soft tissue for range scaling).
The radiation-oncology resident has asked you to work through the beam's physical reach, the sharpness of
its distal edge, how much the beam spreads sideways before the distal QA chamber, and finally the biological
dose the patient will actually receive.

## Figure

![Measured pristine Bragg curve — proton beam line QA, water phantom](figure_assets/medical_bragg_depthdose.png)

*Read the beam energy at phantom entrance and the entrance-to-distal-chamber path length directly from the
figure. The curve is normalized to its own peak.*

## Deliverables (answer all parts; show the governing equations, method, and reasoning at each step)

**Q1.** From the figure, read off the proton kinetic energy at phantom entrance. Using that energy and the
proton rest energy given on the figure, determine the proton's **momentum** (state your units). Show your
work.

**Q2.** Using **your result from Q1's** incident energy, determine the proton beam's **range in liquid
water** (report in cm). Show your work, and state explicitly which slowing-down model and energy regime your
range estimate assumes.

**Q3.** The lesion sits in skeletal muscle, which is denser than water. Using **your result from Q2's**
energy basis, determine the **geometric depth of the Bragg peak in skeletal muscle** (report in cm).
Explain how tissue density enters and in which direction the peak depth shifts relative to water. Show your
work.

**Q4.** Distal-edge sharpness. Using **your result from Q2** (the water range) as the mean stopping depth,
estimate the **range-straggling standard deviation** of the stopping-depth distribution (report in mm), and
from it state the approximate distal 80 %–20 % fall-off distance. Then, separately, using **your momentum
from Q1** and the entrance-to-distal-chamber path length read from the figure, estimate the **RMS lateral
multiple-Coulomb-scattering angle** of the beam at the distal QA chamber (report in milliradians). For the
scattering estimate, take the radiation length of water as a known property of the medium and state the
value you use. Show your work for both quantities.

**Q5.** The plan prescribes a **physical absorbed dose of 2.00 Gy** to the lesion per fraction with the
proton beam. Convert this to the **clinical RBE-weighted biological dose** the protocol will report (give
the value and its unit convention). Show your work and state the assumption your conversion makes about how
RBE varies along the beam.

**Q6.** Cross-check against measurement. In a parallel clonogenic assay run on the same cell line, the
reference 250 kVp X-ray dose needed to reach the prescribed survival endpoint was measured, and the proton
dose needed to reach the **same** endpoint was measured to be **smaller** than the reference dose. Using the
two measured isoeffect doses provided in the QA note below, determine the **measured RBE** of this proton
beam at the assay point, and compare it against the clinical value you used in **your result from Q5**.
State whether the measurement is consistent with the clinical convention, and explain physically why the
true end-of-range RBE could differ from the convention. Show your work.

### QA note (for Q6 only)
> Clonogenic isoeffect doses to 10 % survival, same cell line, measured this week:
> reference 250 kVp X-rays — **2.0 Gy**; this proton beam at the assay point — **1.82 Gy**.
> (Endpoint, cell line, and dose range identical for both arms; doses are physical absorbed doses.)

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

All GT computed by live calls to the named corpus functions in
`data/File/physics_functions_01-06-2026.py`. Units below are the functions' true I/O units
(from their signatures / `@enforce_units` decorators). Per-component atomic rubric leaves are listed so the
generator can emit one `formula` item per scalar.

**Frozen inputs (from figure + prose):**
- `E = 160.0` MeV (figure: beam energy at entrance) — leaf input.
- `m_p c² = 938.3` MeV (figure: proton rest energy) — constant for momentum.
- `tissue = 'muscle'` (prose) — selects ρ = 1.05 g/cm³ inside `bragg_peak_proton_depth`.
- `L = 3.5 cm = 0.035` m (figure: entrance→distal-chamber path) — Highland path length.
- `X0(water) = 0.36` m (model must supply; stated as "known property" in Q4) — Highland radiation length.
- `z = 1`, proton.
- Q5 prescribed physical dose `D_phys = 2.00` Gy (prose).
- Q6 measured isoeffect doses `D_ref = 2.0` Gy, `D_test = 1.82` Gy (QA note).

**Step 1 — momentum (Q1).** Closed-form relativistic kinematics (NOT a single corpus fn; it is the
physics the figure forces and the input to Highland):
- total energy `E_tot = E + m_p c² = 160.0 + 938.3 = 1098.3` MeV;
- `p c = sqrt(E_tot² − (m_p c²)²) = sqrt(1098.3² − 938.3²) ≈ 570.84` MeV → **p ≈ 5.708×10² MeV/c**.
- depends on: figure read (E) + figure constant (m_p c²).
- rubric leaf: `p_MeV_c` (tol_rel 0.03).

**Step 2 — range in water (Q2).** `bragg_peak_range_proton(E_MeV=160.0)`
- returns metres: `0.0022 * 160**1.77 * 0.01`. 160**1.77 ≈ 7.967×10³ → `R = 0.0022*7966.96*0.01 ≈ 0.175273` m.
- **R_water ≈ 0.17527 m = 17.53 cm.**
- depends on: Q1 energy (same E read from figure).
- rubric leaf: `R_water_cm` (tol_rel 0.03). (Function has no `@enforce_units`; input MeV, output m — author
  converts to cm for reporting; rubric stores SI metres internally with cm display.)

**Step 3 — Bragg-peak depth in muscle (Q3).** `bragg_peak_proton_depth(E_initial_MeV=160.0, tissue='muscle')`
- internal: `R_water_cm = 0.0022*160**1.77 = 17.527` cm; `R_muscle_cm = 17.527 * (1.00/1.05) = 16.693` cm;
  returns `*0.01` → metres.
- **depth_muscle ≈ 0.16693 m = 16.69 cm** (shallower than water, since ρ_muscle > ρ_water).
- depends on: Q2 (same energy/range basis), tissue density scaling.
- rubric leaf: `depth_muscle_cm` (tol_rel 0.03).
- never-stated method leaf (llm_judge): "scaled geometric depth by ρ_water/ρ_tissue, recognized denser
  tissue → shallower peak."

**Step 4a — range straggling (Q4).** `range_straggling_proton(R_range=0.175273, sigma_fraction=0.012)`
- `@enforce_units(R_range='m', _return='m')`. `σ_R = 0.012 * 0.175273 = 0.0021033` m.
- **σ_R ≈ 2.103×10⁻³ m = 2.10 mm.** Distal 80–20 ≈ (2.3–3.5)·σ_R ≈ 4.8–7.4 mm (author-band, judge item).
- depends on: Q2 output R_water (this is the y_as_x chain: Q2's metres feed Q4 directly).
- rubric leaf: `sigma_R_mm` (tol_rel 0.05).

**Step 4b — Highland multiple scattering (Q4).**
`highland_multiple_scattering(p_MeV=570.84, L=0.035, X0=0.36, m_MeV=938.3, z=1)`
- `@enforce_units(p_MeV='MeV', L='m', X0='m', m_MeV='MeV', _return='rad')`.
- `beta = 570.84/sqrt(570.84² + 938.3²) = 570.84/1098.3 ≈ 0.5197`;
  `x/X0 = 0.035/0.36 = 0.09722`; `ln_arg = 0.09722 * 1 / 0.5197² = 0.09722/0.2701 = 0.3599`;
  `theta0 = (13.6/(0.5197*570.84)) * 1 * sqrt(0.09722) * (1 + 0.038*ln(0.3599))`
  `= (13.6/296.66) * 0.31180 * (1 + 0.038*(−1.0219))`
  `= 0.045844 * 0.31180 * (1 − 0.03883) ≈ 0.013738` rad.
- **θ₀ ≈ 1.374×10⁻² rad = 13.74 mrad.**
- depends on: Q1 momentum (p), Q1 rest energy (m), figure path length L.
- rubric leaf: `theta0_mrad` (tol_rel 0.05).
- never-stated method leaf (llm_judge): "used the relativistic β = pc/E with the proton rest mass (NOT
  β≈1); recognized the low-β factor inflates θ₀; identified Gaussian-core validity / non-Gaussian
  single-scatter tail excluded."

**Step 5 — RBE-weighted biological dose (Q5).** `proton_rbe()` → `1.1`; then `D_bio = RBE * D_phys`.
- `D_bio = 1.1 * 2.00 = 2.20` Gy(RBE).
- **D_bio = 2.20 Gy(RBE).**
- depends on: prescribed 2.00 Gy (prose) × clinical proton RBE.
- rubric leaves: `proton_rbe_value = 1.1` (tol_rel 0.0, exact); `D_bio_Gy = 2.20` (tol_rel 0.01).
- never-stated method leaf (llm_judge): "applied the fixed clinical proton RBE = 1.1 uniformly; flagged
  that true RBE rises toward the distal edge so 1.1 underestimates end-of-range biological dose."

**Step 6 — measured RBE cross-check (Q6).**
`relative_biological_effectiveness(D_ref=2.0, D_test=1.82)`
- `@enforce_units(D_ref='Gy', D_test='Gy', _return='dimensionless')`. `RBE = 2.0/1.82 = 1.0989`.
- **RBE_measured ≈ 1.099 ≈ 1.10** (matches the `# check:` in the corpus). Consistent with the clinical 1.1.
- depends on: Q5 (compares against the clinical value used there); independent measured inputs.
- rubric leaf: `RBE_measured` (tol_rel 0.02).
- never-stated method leaf (llm_judge): "correctly used reference/test (not test/reference) ordering;
  concluded measurement is consistent with the 1.1 convention; gave a track-structure / clustered-DNA-damage
  reason why end-of-range RBE can exceed 1.1."

**Cross-validation / contrast anchors (author-only, not graded):**
- Newtonian-free contrast: a *carbon* beam to the same endpoint would carry `carbon_ion_rbe() = 3.0`
  (≈3× the proton RBE) — author distractor to confirm the model does not confuse proton vs heavy-ion RBE.
- The range-shifter slab `t = 1.20 cm` PMMA is a deliberate non-consumed given (it shifts the *water-phantom*
  peak but the GT leaves ask for muscle depth and water range at the stated entrance energy); a model that
  tries to subtract it from the range without justification is over-reaching the question (R8 resolvable:
  the entrance energy is already post-slab, as the figure label says "at phantom entrance").

**Dependency graph (FEEDS_INTO):**
```
figure:E ─┬─> Q1:p ─┬───────────────> Q4b:theta0
          │         └─(+m_pc2, +L)──┘
          └─> Q2:R_water ─┬─> Q3:depth_muscle
                          └─> Q4a:sigma_R
prose:D_phys ─> Q5:D_bio  (×proton_rbe)
QA:D_ref,D_test ─> Q6:RBE_measured ──compare──> Q5
```

**Atomic rubric summary:** 7 formula leaves (`p_MeV_c`, `R_water_cm`, `depth_muscle_cm`, `sigma_R_mm`,
`theta0_mrad`, `D_bio_Gy`, `RBE_measured`) + 1 exact-value leaf (`proton_rbe_value = 1.1`) +
4 never-stated llm_judge method leaves (density scaling, relativistic-β in Highland, fixed-RBE caveat,
RBE ordering + end-of-range physics) + 1 figure_extraction leaf (read E = 160 MeV and L = 3.5 cm off the
figure). ~85 % machine-verified by construction.

---

## Why this is a good example

This exemplar teaches the generator every property a top-tier physics case needs. **Units discipline:** the
chain crosses MeV → MeV/c → m → cm → mm → rad → mrad → Gy → Gy(RBE) → dimensionless, and each corpus
function has a *fixed* I/O unit (e.g. `bragg_peak_range_proton` silently returns metres, `highland_*`
returns radians) so the model is forced to convert and the rubric grades in SI with display units — a model
that reports the range in cm-as-if-metres fails a leaf. **No leakage (R2/R9):** the prompt contains zero
formulas, zero constant tables, and zero GT outputs; the Bragg-peak depth, straggling width, scattering
angle, and biological dose appear nowhere — the model must supply all physics from training. **Figure-as-data:**
the depth-dose plot carries two genuine leaf inputs (E and L) that exist nowhere in the prose (chart-first
rule), and the peak depth is deliberately *off-gridline* so it cannot be lifted off the axis — it must be
computed in muscle, not read in water, which also makes the figure a mild stressor. **Regime/frame
declaration:** Q1–Q4 demand a relativistic-kinematics call (β = pc/E with the real proton rest mass, not the
ultrarelativistic β≈1 default), and the prompt explicitly asks the model to justify which approximations
hold via a dimensionless comparison — rewarding the student who notices a 160 MeV proton is mildly
relativistic (β≈0.52) and that the CSDA range law is valid only in the ~10–250 MeV window. **Compound
dependency:** it is a true sequential chain — Q1's momentum feeds Q4's scattering, Q2's range feeds both Q3's
depth and Q4's straggling (the corpus `y_as_x` edge), and Q6 closes back on Q5 — so an early arithmetic slip
propagates and is caught at multiple graded leaves, exactly the multi-step reasoning RLVR rewards.
**Numerical vs closed-form answer format:** several leaves are closed-form-then-numeric (momentum, RBE),
while the range/straggling/scattering leaves are numeric outputs of empirical fits, and the prompt requires
labeled final numbers with units and scientific notation where appropriate — teaching the generator to mix
analytic and numerical answer formats with explicit tolerances per leaf.

Sources (web calibration only — structure/difficulty, not copied): The physics of proton therapy, *Phys.
Med. Biol.* 60 (2015) R155 (https://iopscience.iop.org/article/10.1088/0031-9155/60/8/R155); IAEA-TECDOC-1560,
Dose Reporting in Ion Beam Therapy (https://www-pub.iaea.org/MTCD/Publications/PDF/te_1560_web.pdf);
Investigating the Implications of a Variable RBE… across a Pencil-Beam SOBP, PMC4838672
(https://pmc.ncbi.nlm.nih.gov/articles/PMC4838672/).
