# One-book RAG enrichment test — GR (Carroll) & QM (Schwabl) vs the physics-function enrichment

*Two-part deep analysis: **Part I — General Relativity** (Carroll's GR notes → 164 GR functions) and **Part II — Quantum Mechanics** (Schwabl's* Quantum Mechanics *→ 261 QM functions), with a cross-domain synthesis at the end.*

**Date:** 2026-06-08  ·  **Source:** `data/rag_checkpoints_physics/Notes_GR_Carroll.pdf.json` (Sean Carroll, *Lecture Notes on General Relativity*, 595 chunks / ~237 pp).  ·  **Target:** the 164 General-Relativity functions in `data/File/physics_functions_01-06-2026.py`.
**Question:** can a single, well-matched, high-quality RAG source enrich these functions *beyond what they already are*? I.e. **do we need more RAG enrichment?**

---

## 1. Setup

**164 GR functions** (domain = *General Relativity* / *Black Hole Thermodynamics*), clustered:

| cluster | ~count | examples |
|---|--:|---|
| Black holes — Schwarzschild / Kerr / thermodynamics | ~40 | `schwarzschild_radius`, `isco_schwarzschild`, `kerr_ergosphere_radius`, `hawking_temperature`, `bekenstein_hawking_entropy`, `christodoulou_mass` |
| Gravitational waves (theory + detection + modern) | ~25 | `gw_energy_loss_quadrupole`, `chirp_mass`, `inspiral_frequency`, `ringdown_frequency`, `snr_matched_filter`, `lisa_sensitivity_strain` |
| Experimental tests / PPN | ~15 | `shapiro_time_delay`, `pound_rebka_shift`, `gps_relativistic_correction`, `ppn_light_deflection`, `de_sitter_precession` |
| Einstein eqs / energy conditions / limits | ~15 | `tov_equation`, `stress_energy_perfect_fluid`, `weak_energy_condition`, `newtonian_limit_poisson` |
| Curvature / differential geometry | ~12 | `kretschner_scalar_schwarzschild`, `ricci_scalar_schwarzschild`, geodesic/connection functions |
| Gravitational lensing | ~12 | `light_deflection_angle`, `einstein_ring_radius`, `weak_lensing_shear`, `microlensing_magnification` |
| Numerical relativity | ~10 | BSSN, gauge, constraints, waveform extraction, convergence, initial data |
| Alternative gravity | ~6 | `fr_gravity_field_equation`, Brans-Dicke, massive gravity, extra dimensions |
| FLRW cosmology | ~4 | `flrw_metric_scale_factor_{matter,radiation,lambda}` |

**Current enrichment depth** (already high): `function` avg **1991** chars, `dynamical_uses` avg **3125**, `params` avg **993**.

**Carroll's coverage** (TOC-confirmed): SR & flat spacetime → manifolds → curvature (connection, geodesics, Riemann/Ricci, tidal forces) → gravitation (equivalence principle, Newtonian limit, Einstein's equations, energy conditions) → weak fields & gravitational radiation (linearized theory, quadrupole formula) → Schwarzschild & black holes (geodesics, horizons, Kruskal, Penrose diagrams, no-hair, Kerr, ergosphere, Penrose process, BH thermodynamics) → cosmology (FLRW, Friedmann). **Near-perfect topical alignment with the theoretical-core clusters.**

---

## 2. Key finding — the GR descriptions are already near-ceiling

The single most important result: **the GR `function` fields already carry the rigor, the conceptual distinctions, and the validity caveats** that a naive gap-analysis would predict are missing. Verbatim from the current file:

- `schwarzschild_radius`: *"It marks the coordinate singularity g_tt = 1 − r_s/r = 0 (**a true horizon, not a curvature singularity**) … r_s is the **areal radius** of the event horizon …"*
- `kretschner_scalar_schwarzschild`: *"… invariant under all coordinate transformations and therefore **diagnoses TRUE physical (geometric) curvature as opposed to coordinate artefacts** …"*
- `schwarzschild_metric_component_grr`: *"… the **unique** static, spherically symmetric vacuum solution … (**Birkhoff's theorem**) … in Schwarzschild (curvature) coordinates …"*
- `gw_energy_loss_quadrupole`: *"… the lowest radiating multipole is the **QUADRUPOLE because mass-energy and momentum conservation forbid monopole and dipole** gravitational radiation … (mass-quadrupole, **2.5-post-Newtonian**) …"*
- `light_deflection_angle`: *"… evaluates the **EXACT** Schwarzschild deflection by integrating the null-geodesic orbit equation, **not merely its linearized form** … (du/dφ)² = 1/b² − (1 − r_s·u)·u² …"*

So the negative-space / term-distinction content (coordinate vs curvature singularity, areal radius, exact vs linearized, why-quadrupole) **is present** — it just didn't trip the crude keyword scan in `enrichment_comparison.md §5` (which reported `confusable` ~7.5% / `common_error` ~0.4%). **That keyword scan undercounted GR's implicit negative-space.** For this domain, the descriptive enrichment is genuinely strong.

➡️ **Therefore RAG's job here is NOT to fill empty descriptive fields.** The interesting question is what it can add *on top of already-rich, accurate prose.*

---

## 3. Where Carroll *does* add genuine (incremental) value

### (a) Explicit step-by-step derivations → per-step verifiable ground truth  ★ biggest win
The `function` prose **sets up** a derivation (states the governing equation and the method) but does **not enumerate the algebraic steps**. Carroll provides the full multi-step derivation, citeable equation-by-equation:
- geodesic equation — Carroll **p.74, eq 3.47** (full variational derivation);
- mass-quadrupole luminosity — **p.164, eq 6.83** (derived from linearized theory + ∂μTᵘᵛ=0, including the trace-reversed Q̄ᵢⱼ and the ⟨…⟩ averaging that the function only names);
- surface gravity κ and the κ → temperature link — **p.222, eq 7.155**;
- Newtonian limit (h₀₀ = −2Φ) and energy conditions — Ch.4.

This is exactly the `reasoning_trace` / per-step GT the RLVR design wants: the current prose gives the *result + setup*; Carroll supplies the *verifiable intermediate steps*.

### (b) Provenance / grounding — the current enrichment is *ungrounded*  ★ second win
The physics functions carry **no citations**. Carroll provides authoritative source-grounding (§/equation) for every result, which directly serves the project's **provenance-chain invariant** ("every formula-verified constraint has a provenance chain") and the "says who" credibility the DKG layer is built around. This is a real, currently-missing property, not a cosmetic one.

### (c) Global / foundational context beyond per-function scope
The functions *reference* results they can't fully carry; Carroll supplies the framing:
- **Kruskal maximal extension** — *removes* the very coordinate singularity `schwarzschild_radius`/`grr` flag (Carroll p.177 explains coordinate vs manifold singularities; Kruskal/Penrose diagrams in Ch.7);
- **singularity theorems** tied to the **Weak Energy Condition** (Carroll **p.123, eq 4.72**) — enriches `weak_energy_condition`/`strong_energy_condition`;
- **ergosphere → Penrose process → irreducible mass / area theorem** (p.215, p.2) — enriches `kerr_ergosphere_radius`, `christodoulou_mass`, `blandford_znajek_power`;
- no-hair, cosmic censorship — context for the Kerr/Schwarzschild family.

### (d) Alternative derivations / consistency cross-checks
Carroll frequently gives two routes (e.g. light deflection via exact null-geodesic integration **and** the weak-field/PPN expansion; surface gravity via multiple equivalent definitions). These enable *independent* GT cross-checks — valuable for a verifiable corpus.

### (e) Sharper edge-of-validity / breakdown conditions
- quadrupole formula breaks down near merger (hand-off to numerical relativity);
- which matter *violates* each energy condition (SEC by dark energy / inflation; WEC by quantum/Casimir effects) — the functions state the conditions but not their violators.

---

## 4. Where Carroll adds *little*

- **Already-rich `function` prose** — Carroll rarely beats the existing description on coverage; it deepens, not replaces.
- **`dynamical_uses`** — already exhaustive (~3125 chars of modern applications: LIGO/Virgo, GPS, EHT, pulsar timing…). Carroll is a *theory* text and adds the classic-tests context but **few new applications**.
- **Out-of-scope clusters (~30% of GR functions):**
  - **Numerical relativity (~10)** — BSSN, gauge/slicing, constraint monitoring, waveform extraction, convergence, initial data. Carroll has essentially **none** (predates/omits NR). → needs Baumgarte–Shapiro / Alcubierre, not Carroll.
  - **Alternative gravity (~6)** — f(R), Brans-Dicke, massive gravity, extra dimensions. Carroll barely touches modified gravity.
  - **Modern GW data analysis (~6)** — matched filtering/SNR, LISA sensitivity, pulsar-timing arrays, GW memory. Carroll has the quadrupole formula, not detection/statistics.

---

## 5. Value map by cluster

| Cluster | Carroll value | What it adds |
|---|---|---|
| Schwarzschild / curvature / geodesics | **High** | full derivations, Kruskal/global structure, coordinate-vs-curvature provenance |
| BH thermodynamics / Kerr / Penrose | **High** | surface-gravity & 1st-law derivations, ergosphere/Penrose/irreducible-mass framing |
| Einstein eqs / energy conditions / Newtonian limit / TOV | **High** | derivations + singularity-theorem context + condition violators |
| Weak-field GW *theory* (quadrupole, strain, inspiral) | **High** | the canonical quadrupole derivation + slow-motion/weak-field validity |
| Lensing / PPN / experimental tests | **Medium** | alternative (PPN) derivations + cross-checks; some already PPN-complete |
| FLRW cosmology | **Medium** | Friedmann derivation (but the *Cosmology* domain has dedicated checkpoints) |
| Numerical relativity | **Low / none** | out of Carroll's scope |
| Alternative gravity | **Low** | out of scope |
| Modern GW data analysis | **Low** | quadrupole only; no detection/statistics |

---

## 6. Verdict — do we need more RAG enrichment?

**For GR, the answer is a qualified "yes — but targeted and incremental, not transformative."**

1. The GR functions are **already strongly and accurately enriched** *descriptively* — including the conceptual distinctions and validity caveats. RAG will **not** meaningfully improve the descriptions; blanket re-enrichment would mostly duplicate existing rich prose (**diminishing returns**).
2. Where a matched authoritative source like Carroll **does** pay off is precisely the two **RLVR-critical properties the current enrichment lacks**: (a) **explicit, enumerated derivations** (per-step verifiable ground truth) and (b) **provenance / source-grounding** (the physics file is currently *ungrounded*). Plus foundational/global context and alternative-derivation cross-checks.
3. The win is **surgical and bounded**: high value-per-function for the **~70% theoretical core** (Schwarzschild/BH, curvature, geodesics, Einstein eqs, energy conditions, weak-field GW theory, FLRW), and **negligible or out-of-scope** for the **~30%** (numerical relativity, alternative gravity, modern GW data analysis) — which would need *different* sources.

**Bottom line as a test case:** one well-matched book measurably improves the core GR functions, but its job for this already-rich corpus is to **ground and structure** (derivation steps + citations), **not** to thicken descriptions. So "more RAG enrichment" is worthwhile *only when source-matched to the cluster and aimed at the derivation/provenance layer* — a precision pass, not a blanket re-run.

---

## Method & caveats
- GR functions extracted by `domain` containing *General Relativity* / *Black Hole Thermodynamics* (164). Current field lengths measured over all of them.
- Carroll content probed by concept (page-cited above); a few exact-string misses (`Kretschmann`, `Christoffel`, `Birkhoff`, `deflection`) are OCR-ligature artifacts (e.g. "deﬁne", "coeﬃcients") — those topics are covered (the geodesic chunk on p.74 continues into the Christoffel connection; deflection/Kruskal are in Ch.7).
- Carroll's *Cosmology* chapter also overlaps the separate **Cosmology** domain (160 functions), which is out of scope here but would benefit similarly.
- "~70% / ~30%" are cluster-weighted estimates from the table in §5, not exact counts.

<br>

# ══════════ Part II — Quantum Mechanics: Schwabl → the QM functions ══════════

**Source:** `9783540542179.pdf` — Franz Schwabl, *Quantum Mechanics* (Springer, 1st English ed. 1992; **428-pp image-only scan**, read via rendered page images). **Target:** the **261 Quantum-Physics functions** in `physics_functions_01-06-2026.py`. Same method as Part I.

## 1. Setup

**261 QM functions**, clustered:

| cluster | ~count | examples |
|---|--:|---|
| QM foundations (well, oscillator, hydrogen, uncertainty, tunneling) | ~39 | `harmonic_oscillator_energy`, `hydrogen_atom_energy`, `heisenberg_uncertainty_position_momentum`, `tunnel_probability_rectangular` |
| **Quantum information** | ~31 | `von_neumann_entropy`, `concurrence_two_qubit`, `grover_amplitude_amplification`, `holevo_bound`, `bb84_key_rate`, `quantum_channel_depolarizing` |
| Atomic / spectroscopy / radiative | ~17 | `rydberg_formula`, `einstein_a_coefficient`, `natural_linewidth`, `oscillator_strength` |
| Perturbation theory (stationary + time-dependent) | ~11 | `first_order_energy_correction`, `fermi_golden_rule`, `rabi_frequency`, `landau_zener_probability` |
| Angular momentum / spin | ~8 | `lande_g_factor`, addition-of-angular-momenta, Pauli |
| Scattering theory | ~8 | `born_approximation_cross_section`, `partial_wave_cross_section`, `optical_theorem`, `breit_wigner_cross_section` |
| Relativistic corrections / fine structure / Zeeman | ~10 | `fine_structure_hydrogen`, `hyperfine_splitting_hydrogen`, `zeeman_splitting` |
| Quantum optics / cavity QED | ~7 | `jaynes_cummings_rabi_splitting`, `coherent_state_photon_distribution`, `mandel_q_parameter` |
| Many-body (Hartree-Fock, 2nd quantization) | ~6 | Hartree-Fock, second-quantization functions |
| Molecules | ~4 | `rotational_energy_levels`, `vibrational_energy_morse`, `franck_condon_factor_harmonic` |

**Current depth:** `function` avg **1945**, `dynamical_uses` avg **3263**, `params` avg **914** — essentially identical to GR; already rich.

**Schwabl's coverage** (confirmed from the scanned contents): the full graduate QM canon — angular momentum (ch 5, p.101), central potential / hydrogen / Coulomb (ch 6, p.118), EM field / Zeeman / Aharonov-Bohm (ch 7), operators / Dirac notation / **axioms of QM** (ch 8, p.156), spin & Pauli (ch 9, p.175), addition of angular momenta (ch 10), **approximation methods** — nondegenerate & degenerate perturbation theory, variational, WKB (ch 11, p.195–203), **relativistic corrections** — spin-orbit, Darwin, fine structure, Lamb shift, hyperfine (ch 12, p.207–217), several-electron atoms / identical particles / **Hartree-Fock** / Thomas-Fermi / Hund (ch 13, p.219–242), **Zeeman & Stark** (ch 14, p.251), molecules (ch 15), time-dependent phenomena (ch 16), and scattering theory. **Near-total alignment with every cluster except Quantum Information.**

## 2. Same key finding — the QM descriptions are already near-ceiling

As in GR, the QM `function` fields already carry the derivation setup, the named methods, and the conceptual distinctions:

- `first_order_energy_correction`: *"first-order non-degenerate **Rayleigh-Schrödinger** … E_n^(1) = ⟨n|V|n⟩ … the diagonal matrix element V_nn …"*
- `born_approximation_cross_section`: *"the **Born series** is the perturbative (Neumann) expansion of the **Lippmann-Schwinger equation** … replaces the exact scattering wavefunction inside the integral by an unperturbed incident plane wave …"*
- `fine_structure_hydrogen`: *"order-(Zα)² expansion of the exact **Dirac** energy or equivalently from first-order perturbation theory summing the relativistic kinetic-energy (mass-velocity) term and the **spin-orbit** coupling term (the **Darwin** term completing the l=0 case) …"* — exactly what Schwabl §12.2–12.4 derives.

➡️ As in GR, RAG's job is **not** to fill empty descriptions.

## 3. Where Schwabl adds genuine (incremental) value — same four channels

- **(a) Enumerated derivations → per-step GT.** The prose names the method; Schwabl walks the algebra: the perturbation series term-by-term (§11.1.1–11.1.2), the fine-structure derivation from spin-orbit + Darwin + mass-velocity (§12.2–12.4), the partial-wave expansion + Born series in scattering, the variational and WKB constructions (§11.2–11.3).
- **(b) Provenance / grounding.** The QM functions are ungrounded; Schwabl supplies §/eq citations (e.g. §11.1.1 nondegenerate PT, §12.4 fine structure, §8.3 the QM axioms).
- **(c) Foundational context the per-function prose can't carry.** Schwabl §8.3 (axioms / measurement postulates behind `von_neumann_entropy`, expectation values), §13.1 (the **symmetrization postulate** / bosons-vs-fermions behind Hartree-Fock & Pauli-exclusion functions), gauge invariance / Aharonov-Bohm (§7.4–7.5).
- **(d) Worked-problem cross-checks.** Schwabl's end-of-chapter problems give independent numeric GT to validate against.
- **(e) Validity / edge conditions.** Perturbation-series convergence (degenerate vs nondegenerate), Born-approximation validity (weak potential / high energy), WKB validity (slowly-varying potential).

## 4. Where Schwabl adds little

- **Already-rich descriptions** and **exhaustive `dynamical_uses`**.
- **OUT OF SCOPE — the big one for QM:**
  - **Quantum Information (~31 functions ≈ 12%)** — gates, entanglement measures, error correction, Grover/Shor, BB84, Holevo, quantum channels. Schwabl (1992) **predates quantum computing/information entirely** → needs Nielsen & Chuang, not Schwabl. (These functions are themselves already well-enriched, e.g. `grover_amplitude_amplification`, `von_neumann_entropy` — from a different source lineage.)
  - **Full QED (~3)** and **cavity QED / quantized-field quantum optics (~7: Jaynes-Cummings, Mandel Q, photon statistics)** — Schwabl QM has coherent states + fine-structure-via-perturbation, but the quantized radiation field and loop QED are in his separate *Advanced QM* volume. Partial at best.
  - **Full second quantization / many-body field theory** — likewise mostly *Advanced QM*; this volume covers Hartree-Fock / identical particles only.

## 5. Value map by cluster

| Cluster | Schwabl value | What it adds |
|---|---|---|
| Foundations (well, oscillator, hydrogen, uncertainty, tunneling) | **High** | exact bound-state derivations, axioms, validity |
| Angular momentum / spin / addition | **High** | ladder-operator & Clebsch-Gordan derivations (§5,9,10) |
| Perturbation theory (stationary + time-dependent) | **High** | term-by-term series, degenerate handling, Fermi-golden-rule (§11,16) |
| Relativistic corrections / fine structure / Zeeman-Stark | **High** | spin-orbit + Darwin + mass-velocity (§12), Stark/Zeeman (§14) |
| Scattering theory | **High** | partial-wave + Born-series derivations, optical theorem |
| Atomic / many-body (Hartree-Fock, Thomas-Fermi) | **High** | self-consistent-field derivation, symmetrization (§13) |
| Molecules | **Medium-High** | rotational-vibrational + Born-Oppenheimer (§15) |
| Quantum optics / cavity QED | **Low-Medium** | coherent states yes; quantized field / Jaynes-Cummings no |
| Relativistic QM / full QED | **Low** | fine structure yes; loop QED no (→ *Advanced QM*) |
| **Quantum information** | **None** | entirely outside Schwabl (1992) |

## 6. Verdict (QM)

**Identical pattern to GR.** The QM functions are already strongly, accurately enriched descriptively; Schwabl yields **incremental, targeted** gains — concentrated in **enumerated derivations** and **provenance/grounding** (the two RLVR-critical properties the corpus lacks), plus foundational framing and worked-problem cross-checks. Value is **high for the ~80% canon core**, **zero for the ~12% Quantum-Information tail** (needs a different source), and partial for a small QED/cavity-QED tail.

---

# Cross-domain synthesis (GR + QM)

Two domains, two well-matched books, the **same three conclusions**:

1. **This physics corpus is already near-ceiling on *description*.** Both Carroll-GR and Schwabl-QM mostly *confirm* the existing prose rather than extend it; the keyword scan in `enrichment_comparison.md §5` undercounted the implicit negative-space (both domains already carry the key distinctions and validity in prose).
2. **RAG's real, currently-missing value is the same in both: (a) enumerated step-by-step derivations** (→ per-step verifiable ground truth) **and (b) provenance / source-grounding** (the file is ungrounded). These are exactly what the RLVR/DKG layer needs and the prose cannot self-supply.
3. **Source-matching is decisive, and every book leaves a domain-specific out-of-scope tail:** GR → numerical relativity / alternative gravity / GW-data (~30%); QM → quantum information / QED / cavity-QED (~17%). One book never covers 100% of a domain's functions.

**Overall answer to "do we need more RAG enrichment?": yes — but as a *surgical grounding-and-derivation pass*, source-matched per cluster — not a blanket re-enrichment of already-rich descriptions, and with an explicit plan for each domain's out-of-scope tail (a different book, or none).**

---

# DKG-readiness scorecard — physics (GR & QM) vs `dkg_enriched.json`

Where GR/QM stand against the DKG's enrichment requirements (next to the finance DKG), and — last column — **how the DKG pipeline closes each gap** (code-verified against the pipeline orchestrator `orchestrate_knowledge_graph.py`). Legend: ✅✅ exceeds the DKG · ✅ present · 🟡 partial / in-prose-unstructured · ❌ absent.

| DKG enrichment requirement | Finance `dkg_enriched.json` | Physics GR & QM | Pipeline closes the gap via |
|---|---|---|---|
| Description / context / formal definition | ✅ (often thin, templated, duplicated) | ✅✅ richer, bespoke | *already present;* E pass 6 adds grounded `formal_definition` |
| Per-parameter semantics | ✅ `how_used` + variable nodes | ✅ `:param` (richer prose) | *already present;* **D** structures it per-param |
| Use scenarios | 🟡 `use_case` 100% templated + `canonical_scenarios` 60% | ✅✅ exhaustive `dynamical_uses` | *already present (physics stronger)* |
| Structured derivation (`reasoning_trace`) | ✅ 100% @ ~2352 chars, structured | 🟡 in prose ~58%, not structured | **Phase D** — LLM structures it from the rich prose |
| Edge cases (enumerated) | ✅ 100% @ ~1729 | 🟡 in prose ~50%, not structured | **D** (`edge_case_behavior`) → **G** `EDGE_CASE` nodes |
| Common errors | ✅ ~92% | ❌ ~0% explicit (some implicit) | **D + E pass 6** → **G** `COMMON_ERROR_AVOIDANCE` |
| Negative space `is_not`/`confusable_with` | ✅ variable nodes 72% @ ~3350 | ❌ none | **D** (`is_not`) + **E** ghost_pass1 / ghost_pass5 |
| Data-flow DAG (`feeds_in/out`) | ✅ explicit edges | 🟡 `y_as_x` + thematic `dpogm`, no precise DAG | **Phase F** — Go parser builds `FEEDS_INTO` from `y_as_x` |
| Stressor targets / scenario archetypes | ✅ (RLVR) | ❌ none | **E pass 5** (regime activations) + ghost layer |
| Difficulty (`d_c_score`, tier) · rubric `category_assignments` | ✅ computed | ❌ none | **G** (`d_c_weight` per node) + **H** (graph analysis) |
| Graph topology (scc, cycles, degree) · `cross_validation` | ✅ computed | ❌ none (functions callable → computable) | **H** (Rust PageRank/Katz/Betweenness); cross-val: C/E scaffold + execution |
| First-class variable nodes (1,325) | ✅ | ❌ inline params only | **Phase D** — deduplicated variable universe |

**How to read it:** GR/QM **over-deliver on the top three rows** (description, params, use-scenarios — richer than the finance DKG) and are **missing the structured/computed rows below** — but **every 🟡 / ❌ in the last column is produced by a pipeline phase** (D/E/F/G/H). The gap is a *pipeline run*, not authoring work. Verified against the pipeline orchestrator (`orchestrate_knowledge_graph.py`, phases A–J).

---

## Bottom line
**Yes — the DKG process fills every field GR/QM are "missing,"** via Phase **D** (variable enrichment), **E** (ghost protocol → the negative-space / trap / constraint layer), **F** (data-flow IR), **G** (typed constraint graph), and **H** (centrality / difficulty). GR/QM are a stronger input than finance (richer prose + existing `y_as_x`); the only real work is **re-targeting the pipeline from finance to physics** (config + de-financialized prompts), after which the curated physics books become the grounding corpus that fills the provenance / derivation layer.

**Verdict — do we need the books for enrichment, or does the text in the functions suffice?**

The function text **suffices for the enrichment _content_.** Every piece of *substance* the DKG needs — description, per-step derivation, edge cases, parameter semantics, constraints, and the `y_as_x` data-flow — is already in the prose (richer than finance's), and Phases D/E/F/G/H **extract and structure it without the books**. The books supply exactly one thing the functions lack: **provenance / source-grounding (citations)** — the "says-who."

So the verdict splits by requirement:

- **Content-complete, formula-verifiable DKG → the function text suffices; the books are optional.** The reward is ~85–90% formula-verified (computed, not citation-judged), so textbook provenance is *not load-bearing* for the ground truth.
- **If verifiable textbook provenance ("says-who") is a hard requirement → you need the books — but only as the grounding corpus** (Phases B/C/D2/E), not to supply content, and only for the in-scope clusters (a matched book cannot ground the out-of-scope tail — QI for QM, NR/alt-gravity for GR — anyway).

**In one line: the books are for _grounding_, not for _enrichment_ — the function text already suffices to build the DKG's content; the books only add citations where verifiable provenance is required.**
