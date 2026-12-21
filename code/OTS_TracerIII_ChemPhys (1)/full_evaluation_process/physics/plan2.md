# Plan v2 — Physics RLVR Evaluation Factory (red-teamed, corrected)

**Supersedes** `full_evaluation_process/physics/plan.md` (the v1 "fork checklist").
**Target final file:** `tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py`
**Date:** 2026-06-12
**Basis:** 10-agent adversarial review (5 lenses × critique→independent-refute), **53 verified-real findings**. Full evidence: `full_evaluation_process/physics/research/redteam_digest.md` (physics, full) + `redteam_digest_compact.md` (engineering/prompt/audit/holistic). Finding IDs (PHYS-/ENG-/GP-/AP-/H-) are cited inline.

---

## 0. Why v1 was killed — the six root causes

v1 read as junior because it was a **file-by-file fork checklist** layered on top of a finance engine it assumed was domain-agnostic plumbing. It is not. The 53 findings reduce to six root causes; **plan v2 is organized around fixing these, not around copying files.**

| # | Root cause | The proof (verified) | The reframe |
|---|------------|----------------------|-------------|
| **RC1** | **The engine's data contract is scalar-only finance; physics is not.** | `types.py:104 StepResult.output: float\|None`, `:168 RubricItem.expected: float\|bool\|str\|None`, `:108 tolerance: float`. **692 equations** return non-scalar (non_closed_form 461, branched 138, tuple 61, dict 32) + **85 complex** (tagged `scalar`, coerced to `{real,imag}`) + booleans/strings. These are **rejected at Pydantic construction** → the physics path crashes on case #1 (ENG-1, H1). v1 filed `types.py` as "Mechanical, no logic change." | The **data contract is the first deliverable**, not a mechanical copy. Define a structured, unit-bearing, per-component `GTValue`/`RubricItem` (case1 already does this: one formula item per scalar component). |
| **RC2** | **v1 asserted physics semantics the DKG cannot compute, and trusted enrichment fields that are constant/empty/unreliable.** | **Conservation:** zero conserved-quantity / before-after / state field in the 52-key schema; the 302 `conservation_law` constraints are single-equation *input preconditions* (PHYS-01, AP-03). **Frame:** `report_frame == 'lab'` for **all 3116** eqs; no boost data (PHYS-02). **stressor_targets:** empty on all 3116 (H-missed). **symmetry_class:** 3 values, 1:1 with coordinate, mislabels cubic→spherical (PHYS-11, AP-05). | Re-ground every physics-rigor claim as **(a) deterministically COMPUTED from the GT chain** where a real signal exists, **(b) explicit-criteria LLM-judge** in the ≤15% bucket, or **(c) dropped**. No unverifiable criterion in the 85% machine-verified bucket (CLAUDE.md inv. 8). |
| **RC3** | **Fabricator/feasibility are finance and ignore the machine-evaluable physics the corpus already ships; failures are silent.** | Fabricator samples every input independently (`fabricator.py:106-129`); feasibility keys are finance (`_MUST_BE_POSITIVE={rate,volatility,...}`). It ignores **2554 `condition_evaluable` predicates** (2199 hard) + **559 branch_conditions**. Result: `bcs_gap_temperature(T≥Tc)→0.0`, `bragg_angle→NaN`, madelung diverges — and these **return-not-raise**, so they're stamped `status='ok'` and **enshrined as GT** (PHYS-04 + physics-missed); raising ones are **silently dropped** by `pipeline.py:113 ok_eqs`. Also: **456 callable-arg** fns and **232 matrix-input** fns the fabricator can't synthesize (ENG-3, PHYS-10); 31% of vars have no usable `quantity_kind`→garbage ranges (PHYS-10). | Drive fabrication/feasibility from the corpus's own data: precondition rejection-sampling, branch-steering, **output finiteness validation**, callable/matrix synthesis, reverse-engineering for boundary/regime. **Pipeline RAISES** on a failed step inside a selected chain — never silently drops, never enshrines NaN. |
| **RC4** | **v1 never read the real prompts, so its prompt-engineering is fictional.** | It forks the **wrong file** — code loads `config/rcgs_v2_system_prompt.md` (3193 L), not `rlvr_tcgs_turnkey.md` (dead) (GP-01). It says "R1-R8" (real prompt has **R1-R10**; the two it omits, R9 "DATA ONLY / no formulas" and R10, are the ones that break physics) (GP-02). It says audit is "C1-C13" — real `AUDIT_SYSTEM` runs **C1-C16 + S1-S5**, so v1's new C14-C19 **collide** with existing checks (AP-02). `AUDIT_MODEL='claude-sonnet-4-6'` is a hardcoded constant that **ignores config** (AP-missed). | Fork the **right** file; physicize the **real** R1-R10 / C1-C16; renumber physics checks to a fresh `P1…Pn` namespace; make the audit model config-driven. Every prompt change quotes the real line it edits. |
| **RC5** | **No end-to-end data contract or cross-cutting design.** | No units flow (the `@enforce_units` `input_units`/`units=` conversion is never used; H4); no reverse-engineering (H3); "SI-aware compare" doesn't exist in code and `convert_units` both **false-positives K↔J** and **raises on the flagship Hz↔rad/s** (PHYS-03, AP-04); determinism claim is byte-identical SHA256 of raw adaptive-solver floats (false across BLAS) (PHYS-09); harness tolerance has a **hardcoded `1e-10` floor** that scores every sub-1e-10 physics answer correct (ENG-missed). | Specify the **contracts between stages** (units, finiteness, determinism, model-roles, constants) as first-class, with deterministic gates. |
| **RC6** | **"Full parallel engine = clone ~78 files" is itself the anti-pattern that produced the junior framing.** | Every BREAKS finding sits on a module v1 labeled "Mechanical" (`types.py`, `ground_truth.py`, `world.py`, `fabricator.py`). Cloning + import-rewriting hides the design work. | The deliverable is a **design** (data contract + executor/fabricator adapters + computed-check generators + grounded prompt rewrites). Forking files is a *consequence*. Isolation is kept (a `rlvr_physics` package) but **every module is classified Real-vs-mechanical by the findings**, not by guess. |

---

## 1. Decisions — carried forward, corrected, or flagged

| Decision (v1) | v2 status |
|---|---|
| Full parallel `rlvr_physics/` engine | **Kept for isolation, re-scoped.** The package exists, but §13 reclassifies every module: the data-contract + execution + fabrication + world + rubric modules are **Real rewrites** (they were the BREAKS). The genuinely domain-agnostic ones stay mechanical. The executor of record is the **bridge** (`PhysicsExecutor`), which must gain `execute_with_intermediates` (ENG-2/H2). |
| All LLM roles = `claude-opus-4-8` | **Kept, with the circularity flagged and mitigated, and the v1 self-contradiction fixed.** v1 said both "all roles opus-4-8 incl. model-under-test" (decision #2) AND "policy-under-test gemini-3.1-pro" (§10) — a contradiction (H9). Resolution in §11: authoring/GT-narrative/audit/judge = `claude-opus-4-8` (your "physics trusts only Opus" directive); **subject-under-test = `--model` (default opus-4-8)** with a hard **`subject_instance ≠ judge_instance`** isolation assertion and the verifiable mass pushed onto deterministic checks so circularity touches <15% of reward (AP-06). Also: `AUDIT_MODEL` becomes config-driven (it is currently a hardcoded `sonnet-4-6` constant). |
| Baseline physics rigor (units/conservation/coord/frame), always-on graded | **Kept as a goal, completely re-grounded (§8).** Each is now COMPUTED-or-JUDGED-or-DROPPED with the real (or absent) DKG signal named. The always-on *deterministic* conservation/frame gates are removed (uncomputable); they become conditional or judge items. |
| Force-on flags (`--use-stressors`, `--units-mix`, `--require-coordinate-transform`, `--require-frame-change`, **`--use-image`**) | **Kept, but gated on real signals (§6/§8/§9/§9.5).** Coordinate/frame flags only fire when the **output is genuinely coordinate/frame-dependent** (vector/tensor or frame-dependent energy/velocity) — they are no-ops for the 1114 dimensionless + scalar-invariant outputs (PHYS-11, PHYS-02). `--units-mix` reconciles with the prompt's existing "no inline unit translation" ban (GP-08). **`--use-image`** forces ≥1 figure-bearing sub-question (§9.5). |
| Dynamical-problem selection (hand-authored + auto group-mates, problem-anchored union) | **Kept, hardened (§6).** Add **family mutual-exclusion** (a crystal is cubic XOR hexagonal — both are co-members of the same Bragg group, PHYS-08) and **FEEDS_INTO-connectivity** filtering; make **C19 a deterministic Python set-membership check** (theme keys are 1005 free-text sentences, undecidable for an LLM; AP-07). Don't trust `symmetry_class`. |

---

## 2. The data contract (the new spine — RC1)

This is **M1a, the first real deliverable.** Everything downstream depends on it. Model it on the hand-built `data/rlvr_physics/case1` (which already does it right: one formula item per scalar component, each with its own `expected`+unit+tolerance; boolean GT; engine-vs-model-facing constants).

**`GTValue`** (replaces bare `float`): a tagged union with `kind ∈ {scalar, vector, tensor, complex, dict, bool, enum}` and a `components: list[{path, value, unit, tol_rel, tol_abs}]`. `coerce_physics_result` (bridge) already emits list/dict/`{real,imag}`/bool — wire its output into this, and make the `str()` fallback a **hard `status='failed'`** so a stringified error can never become GT (H-missed).

**`RubricItem`** (`types.py:168`): widen `expected: float|bool|str|None` → `GTValue`; add **`compare_kind ∈ {scalar_tol, vector_componentwise, vector_norm, complex_magphase, dict_keys, bool_exact, enum_membership}`**; keep tolerance **per component** as `(tol_rel, tol_abs)`. **Emit one atomic sub-item per scalar leaf** (R_km, M_Msun, …) so grading stays binary/value per CLAUDE.md inv. 8 (H1, ENG-1, PHYS-07, complex-missed).

**`StepResult`** (`types.py:104`): `output: GTValue`; `intermediates: dict[str, GTValue]`; add **`inputs_used: dict[str,{value, unit}]`** and **`solve_method ∈ {closed_form, integrate, root_find, optimize, eigen, fft, sum}`** (drives the numerical ideal-response mode, GP-03).

**`PhysicsWorldState`** (replaces finance `WorldState`, `types.py:42-57`, which is *frozen with required* `currency/jurisdiction/accounting_basis` and is constructed in 6 places — H7): fields `reference_frame, coordinate_system, unit_system, regime, environment, seed, timestamp, stressor_budget, visibility_regime`. Drop `currency/fx_*`. Update every constructor and every `world.<finance_field>` read (`world.py`, `fabricator.fabricate_variants`, `slicer.BatteryGenerator`).

**`InputSet`**: each value carries a **`unit`** (RC5/H4).

> Acceptance for the contract: a unit test round-trips a **dict-returning** (`debye_temp_common`), **vector-returning**, **complex-returning** (`drude_ac_conductivity`), and **bool-returning** (`*_is_stable`) corpus function end-to-end (execute → GTValue → RubricItem → harness compare). If any throws at construction, M1a is not done.

---

### 2.1 The `full_evaluation_package.json` template (answers Q1)

**Same template, same keys** — `data/rlvr/case_tamplate/full_evaluation_package_tamplate.json` is domain-neutral and is reused as-is (copy to `data/rlvr_physics/case_tamplate/…`). Three physics adaptations, **no structural/key change**:
1. **Descriptions/values physicized:** the `key` block prose ("multi-agent fund launch transcript with 32 artifacts…") → physics; `meta.domains_covered` → physics domains; `category_breakdown.judgment_and_threshold_evaluation` → regime/limit-validity framing (§8).
2. **Non-scalar values flow through the existing slots:** the template **already** carries object-valued ground truth (`step_by_step[].ground_truth = {cov_diagonal: []}`, `model_value_closest = {…}`), so per-component GT is anticipated. `rubric_items[].expected` / `model_value` simply widen from scalar `0` to the **GTValue** of §2 (one item per scalar component). No new top-level keys.
3. **`error_class`** (the closed enum, §10) populates `rubric_items` / `key_findings[].` So: keep the file, reword descriptions, let GTValue fill the value slots.

---

## 3. Ground-truth execution engine (physics)

| Concern | Fix | Finding |
|---|---|---|
| `PhysicsExecutor` lacks `execute_with_intermediates` that `ground_truth.py:104` calls | Add it `-> (GTValue, dict)`. **`@enforce_units` uses `functools.wraps`**, so to capture body intermediates `settrace` must target the **inner `__wrapped__` frame**, not the decorator wrapper (else zero capture) (H2). | ENG-2, H2 |
| `settrace` yields little for calculus-first corpus (work is in scipy C) | Prefer the corpus's **own returned named intermediates** (many calculus-first fns return dicts: `u_S`, `a_S`, `difference`…) and the documented **`# check:` closed-form cross-checks** (e.g. BCS `2Δ(0)/k_BTc=3.528`) as graded intermediate items. Keep `settrace` only for the pure-Python scalar-algebra subset. | ENG-7 |
| NaN/Inf/degenerate outputs stamped `status='ok'` → become GT | **Validate the OUTPUT:** `status='failed'` if any component is NaN/Inf, or a known degenerate-return branch was hit (parse `branch_conditions`). | physics-missed |
| `pipeline.py:113` silently drops failed equations, collapsing the chain | **RAISE** when any equation *inside a selected slice* fails after repair — chain collapse must be visible at build time (CLAUDE.md inv. 1). | PHYS-04 |
| Non-scalar GT propagated as downstream inputs without shape check | In `ground_truth.py:113-125`, gate output→downstream-input routing on shape/kind compatibility; route only the scalar component the downstream consumes. | ENG-missed |
| Determinism: byte-identical SHA256 of raw adaptive-solver floats is false across BLAS/scipy | Define determinism as **same pinned numeric stack** (record numpy/scipy/BLAS versions; `OMP_NUM_THREADS=1`). For the scoring/provenance gate, **quantize GT to the rubric tolerance** before hashing, or store `value+tolerance` and compare numerically. Reserve SHA256 for non-numeric companions (prompt.md, exhibits). | PHYS-09, ENG-9 |
| No independent cross-validation, though brief asks for it | The multi-language impl slots (`julia/r/rust/wolfram`) are **empty on all 3116 eqs** — multi-lang cross-val does **not** exist. Scope cross-validation to **python corpus vs sympy** (and/or the embedded sandbox code, after adding CODATA constants + `scipy.special` to its namespace). Quarantine eqs where the two disagree beyond tolerance. | H5, H5-missed |
| Constants: GT uses corpus-exact constants; model is told rounded ones | Add a **constants channel** (`constants_engine` vs `constants_model_facing`, as case1 does); render model-facing in the prompt; set per-step `tol_abs ≥` propagated constant-rounding error. | H12 |

---

## 4. Fabrication & feasibility (physics)

| Concern | Fix | Finding |
|---|---|---|
| Independent sampling violates 2554 `condition_evaluable` preconditions + 559 branch_conditions | For each slice eq, load `implicit_constraints`; **safe-eval (reuse `_safety.py` whitelist) every `condition_evaluable`** over fabricated inputs; **rejection-sample** until all `binding='hard'` predicates pass (or solve simple orderings: draw `Tc` then `T<Tc`). Parse `branch_conditions` to steer onto the non-degenerate branch. Skip-and-flag predicates referencing unresolvable symbols (don't crash). | PHYS-04 |
| Range logic is finance; physics kinds fall to `(1,100)`/`(0.001,1e6)` | Rewrite `_get_range` to call `physics_range(economic_type, valid_range)`; drop the finance floor; **sample log-uniform** for multi-decade kinds (energy/length/time/pressure); quantity-kind-aware sig-figs. | ENG-5 |
| 31% of vars (`unit_unknown`/`other`) → garbage magnitudes feeding real GT | Mine each var's `valid_range`+`how_used`/docstring to assign a real kind+range; **never blind-fallback to `(1,12)`/`(0,1e6)` for a var that feeds a GT computation — skip-and-flag instead** (a skipped case beats a silent-garbage case). Keep a narrow curated `integer_index` kind only for genuine small-integer quantum numbers/orders. | PHYS-10 |
| 456 callable-arg fns (`*_func/*_field`) unsynthesizable | Add a **callable-synthesis path**: fabricate a smooth low-order polynomial/sinusoid (random fabricated coefficients) as the callable; expose the **coefficients as the graded leaf inputs**. Detect by param-name suffix + `how_used='callable'`. | ENG-3 |
| 232 matrix/(N,3)/3×3 inputs; fabricator only builds 1-D | Structured-input fabrication: detect shape from `:param:` docstring/signature; emit correctly-shaped **and physically valid** arrays (charge-neutral basis, positive-definite lattice). | PHYS-10 |
| Velocity range `(-3e8,3e8)` feeds v→c into 256 non-relativistic fns | Per-kind **and per-domain** caps: `|v| ≤ 0.1c` (configurable, per-domain table) for non-relativistic fns; allow up to ~c only for GR/HEP/Cosmology or `solve_frame ∈ {rest,comoving}`. Gate on the eq's own `regime` constraints (1982 carry them) where present. | PHYS-05 |
| Impossible-value legality (|v|>c, T<0, prob∉[0,1], var<0) | Enforce **deterministically in feasibility** against `quantity_kind` bands at fabrication **and on GT outputs**; keep population-inversion (laser/NMR) negative-T as explicitly allowed on the answer-validation side. (Negative-T is unreachable in fabrication: T range floor is `1e-3`.) | PHYS-05, AP-09 |
| `_enforce_coherence` applies finance accounting identities to physics | Replace with a **physics coherence pass**: detect shared/derived quantities (`M=Σmᵢ`, `E_tot=ΣEᵢ`, charge balance), fabricate a free subset and **derive the rest**, verify before GT executes. | H6 |
| No reverse-engineering of inputs (regime/boundary pedagogy uncomputable forward-only) | Add a physics RE stage: given a target dimensionless gate (Re\*, v/c\*, compactness\*) or branch, solve backward via `scipy.optimize.brentq`/bisection over the corpus fn (respecting `@enforce_units`+ranges); place boundary cases at gate `=1±ε`; record design intent in `case_metadata`. Without it, **drop the regime-gate grading claims**. | H3 |

---

## 5. (intentionally merged into §3/§4) — execution + fabrication are the M1 spine

---

## 6. Slice & dynamical-problem selection (corrected §8a)

Selection model unchanged (hand-authored eqs + auto group-mates, problem-anchored union), with these **mandatory** corrections:

- **Family mutual-exclusion (PHYS-08):** before sampling group-mates, group candidates into **variant families** (shared `output_variable`, e.g. all `d_spacing_*`; or relativistic-vs-nonrelativistic of the same quantity; Stokes-vs-turbulent drag) and allow **at most one per family**. A crystal cannot be cubic AND hexagonal. Encode exclusivity as a curated/derived "variant group" relation.
- **Connectivity (PHYS-08):** restrict random group-mate additions to members **FEEDS_INTO-connected** to the authored chain (the groups are *topical bags*, not connected DAGs — e.g. 2/15 Bragg members have no FEEDS_INTO link). Allow the planned 1-2 hop extension only along real edges.
- **C19 is deterministic Python (AP-07):** Step 0 records `dynamical_problem.{name, members_added}` + the slice eq list; assert in code that every slice `eq:id` is a member of the chosen problem's group OR a FEEDS_INTO upstream pulled in for inputs; **hard-error on a true orphan**. The LLM only confirms the *prose* introduces no unbacked sub-question.
- **Don't trust `symmetry_class`** for any selection decision (it mislabels cubic→spherical, and it is 1:1 with `preferred_coordinate_system` — one coarse 3-value label, not two signals) (PHYS-11).
- **Physics D_C (H11):** recompute difficulty from physics signals (DKG `d_c_score`, transform/regime-gate count, FEEDS_INTO cascade depth, stressor density) with constants calibrated on the physics graph, not finance magic numbers. Record D_C provenance.

---

## 7. Rubric & scoring (deterministic-first)

- **Per-component atomic items (RC1):** one item per scalar leaf, each `compare_kind` + `(tol_rel, tol_abs)`. Vector→componentwise (or norm with abs floor); complex→`|z|` & `arg(z)` (accept `a+bj`, `(Re,Im)`, or mag/phase from the model); dict→per-key; bool→exact; enum→set membership.
- **Kill the hardcoded `1e-10` floor (ENG-missed):** `within_tol = |mv−exp| / max(|exp|, abs_floor) < tol_rel`, where `abs_floor` is **scale-aware per component** (`max(tol_abs, unit_epsilon)`), never a flat finance constant. Critical across 1e-59…1e+30.
- **Units checked deterministically, not by LLM (PHYS-03, AP-04, AP-10):** extractor returns `(value, unit_string)`; harness calls `convert_units(mv, mv_unit, return_unit)` in Python **after asserting dimensional-vector equality** (refuse the K↔J / E↔T bridge on the compare path; wrap in try/except → "not equivalent", never crash). Handle Hz↔rad/s and f↔ω as an **explicit separate 2π rule** keyed off `return_unit` (rad is a base dimension; `convert_units` correctly *refuses* it). Gate the "carries correct units" method item on `return_unit != dimensionless` (skip the 1114 dimensionless outputs).
- **Conservation as a COMPUTED check where it exists (PHYS-01, H8, AP-03):** for the curated subset of dynamical problems that close a system, author `{quantity, equations-that-must-agree, tolerance}` and compute the conserved sum from the GT chain's own outputs → a deterministic formula item. Otherwise it is an **explicit-binary LLM-judge** method item in the ≤15% bucket, or N/A. Driven by an explicit `conservation_applicable` flag on the dynamical-problem theme — **never** the LLM deciding applicability from prose.
- **Coordinate/frame items where computable (H8):** emit a formula item that re-derives the key result via the alternate operator/transform and asserts agreement — only when the output is genuinely coordinate/frame-dependent; else judge-only.

---

## 8. The physics-rigor model, re-grounded (replaces v1 §3)

For each rigor dimension: **the real DKG signal, and therefore how it is graded.** This is the holistic core v1 lacked.

| Dimension | Real signal in DKG/corpus | Grading (computed / judge / dropped) |
|---|---|---|
| **Units / dimensions** | `@enforce_units` `input_units`+`return_unit`; `convert_units` dimensional engine | **Computed** (dimension-locked convert + 2π rule, §7). Deterministic dimensional pre-pass in audit replaces LLM C14. Skip dimensionless outputs. |
| **Conservation** | **None** (no conserved-quantity/state/boundary field; 302 `conservation_law` are input preconditions) | **Curated computed** per closed-system dynamical problem, else **explicit-binary judge** (≤15%), else N/A. Never an always-on gate. |
| **Coordinates** | `preferred_coordinate_system` (coarse, 3 values, unreliable; cubic→spherical) | Gate flag on **vector/tensor/operator output** (detected from return shape, not the label). Computed re-derivation where the corpus has the alternate-operator function; else judge. No-op for scalars → not graded. |
| **Reference frame** | `solve_frame` (varied) but `report_frame ≡ lab` (dead); **no boost data** | **Curated subset only**: problems pairing a frame-dependent quantity with a code-implementable boost (compute both endpoints; overwrite `report_frame` per curated problem). Everything else **judge-only or dropped**. |
| **Regime / limits** | 1982 eqs carry `regime` constraints + `condition_evaluable` (e.g. `v/c<<1`) | **Computed** dimensionless-gate evaluation + reverse-engineering to place cases near gates (§4 H3). Method item grades the regime declaration. |
| **Impossible values** | `quantity_kind` bands (`QUANTITY_RANGES`) | **Computed** feasibility assertion at fabrication and on outputs (§4). Not an LLM check. |
| **Sign / missing factor** | GT vs model_value | **Computed** error-class subset: `sign(mv)≠sign(gt)`; missing 2π/2/c²/4πε₀ detected by `mv/gt` ratio near a known constant (AP-08). |

---

## 9. Prompts — grounded in the REAL files

**Fork the correct file (GP-01):** `config/rcgs_v2_system_prompt.md` → `config/rcgs_v2_system_prompt_physics.md`; point `generate_rlvr_cases_physics.py` `RCGS_V2_PROMPT_PATH` at it. **Delete `rlvr_tcgs_turnkey.md` from the fork surface (dead).** M0 grep-gate asserts the resolved basename and that finance markers are gone.

The real prompt is **R1-R10**, format taxonomy **F1-F9**, stressor **S1-S14**, ideal-response **§9**, hygiene **§12**, world schema **§13**. Physicize:

| Edit | What | Finding |
|---|---|---|
| **R9 (data-only)** | "`prompt_md` must contain DATA ONLY — no equations, derivations, constant tables (CODATA/PDG), EOS/closure relations, dimensional-analysis worksheets, regime-criterion sheets. The model supplies all physics from training." + banned-exhibit examples. | GP-02 |
| **R10** | physicize the aggregate/spectrum rule (FFT peak, fitted lifetime, correlation length, transport coeff). | GP-02 |
| **R2/C1 leakage → non-scalar** | declare each GT output's TYPE; forbid stating ANY component/magnitude/phase/norm/trace/eigenvalue/element; re-implement C1 to recurse over every numeric leaf of the structured GT. | GP-05 |
| **§9 numerical mode** | branch the ideal-response recipe on `solve_method`: closed-form keeps formula→substitution→result; numerical states governing equation + method + convergence tol + converged value + the corpus `# check:` checkpoints — **never fabricated hand arithmetic**. | GP-03, PHYS-06 |
| **§9b numeric FORMAT (new)** | scientific notation (coeff ∈ [1,10)×10ⁿ) for \|x\|<1e-3 or ≥1e4; sig-figs tied to the step's `tol_rel`; canonical SI unit appended; ± where uncertainty graded. Upgrade the extractor/C1 to a scale-aware normalizer. | GP-04 |
| **§9 declaration preamble (new)** | ideal response MUST emit before computing: `Frame:` / `Coordinates:` / `Regime/limits (with dimensionless justification)`. Each maps 1:1 to a method rubric row so audit grades against a present artifact. | GP-07 |
| **C13 / §8.1 no-reframe table** | physics forbidden-derivation table: a→F (×m), ω↔f (2π), ω→v (×r), E↔p, U→F (∇), intensive→extensive (×N/V), A→\|A\|², σ→Γ (×nv). Rule: each question targets the EXACT quantity the GT step returns. | GP-06 |
| **§6.2 unit-mix block** | per-`quantity_kind` non-SI display unit ↔ SI canonical (eV/keV/MeV↔J; Å/nm/pc↔m; barn↔m²; G↔T; cm⁻¹↔m⁻¹; K/eV). "GT+rubric are SI; model must convert; never present a given in the same unit-family+magnitude as any GT output." **Carve the explicit exception to §4's "no inline unit translation" ban** under `--units-mix`. | GP-08 |
| **§13 world schema** | replace finance keys with `regime/reference_frame/coordinate_system/unit_system/environment/seed/timestamp/visibility`; keep `world.py` emitted keys 1:1. | GP-09, H7 |
| **Reconcile exhibit-reference contradiction** | `build_user_msg` (L956-964) **forbids** naming sources in questions, but prompt §8.2 says "sometimes reference an exhibit." Make R7 = "state WHAT to compute, never name a source"; delete §8.2's reference clause; fix hygiene §12.6. | GP-missed |
| **One stressor taxonomy** | the live prompt §3 S1-S14 (referenced **by number** in `build_user_msg` L988-991) is the real taxonomy. Make the physics taxonomy **one consistent set** across prompt §3, `build_user_msg`, the poison classifier, and the harness — not a separate §6 list. | GP-missed, §10 |
| **Personas/format** | physicize F1-F9 structure (not just names), chart styles (spectra/dispersion/decay-curve/phase-diagram), and every "financial" persona string. | GP-10 |

---

## 9.5 Figures / images (answers Q2; adds `--use-image`)

**Reality (from `Doc1.docx`):** physics questions are *text + a schematic figure* — free-body diagrams, inclined planes, banked curves, pendulums, circuits, ray/optics, apparatus sketches — or a *data plot*. The `.docx` holds 7 screenshots (e.g. a before/after collision sketch labeled `V: 45 m/s → 0 m/s`; a grid of incline FBDs with `F_g`/`F_N`/`F_f` components and angles). **matplotlib makes data plots + field maps; it does NOT natively draw schematic diagrams** — so the finance "matplotlib chart" lane is insufficient and must be generalized.

**Figure taxonomy (`figure_kind`) → renderer:**
| `figure_kind` | examples | renderer |
|---|---|---|
| `DATA_PLOT` | spectrum, dispersion E(k), decay N(t), I–V, phase diagram | matplotlib (reuse finance chart lane) |
| `FIELD_MAP` | E/B field lines, flow field, potential contour | matplotlib quiver / streamplot / contour |
| `FREE_BODY` / `MECHANICS` | incline, pulley, banked curve, pendulum, projectile | matplotlib patches (arrows=forces, angle arcs) or TikZ |
| `CIRCUIT` | R/L/C networks | schemdraw / lcapy / TikZ |
| `RAY_OPTICS` | lens, mirror, refraction | matplotlib patches or TikZ |
| `GEOMETRY` / `APPARATUS` / `LATTICE` | setup sketch, crystal cell, geometry | TikZ / Asymptote or curated asset |

**Generation — two paths:**
1. **Parametric figure codegen (primary).** A declarative **`figure_spec` IR** (`figure_kind`, elements, **labeled givens bound to the case's fabricated INPUT values**, axis ranges) → a renderer dispatched by `figure_kind` → PNG. The figure must show **this case's numbers**, so it is generated per case (not a stock image), and it **renders INPUTS only — never GT outputs or any component of them** (recursive leakage audit, §10). This is the physics generalization of finance chart-codegen.
2. **Author/curated asset (secondary — the `Doc1` model).** For diagrams codegen can't yet make, an author supplies a PNG under `data/rlvr_physics/figure_assets/`; the fabricator then **reverse-fixes** the relevant inputs to match the figure's printed labels (figure→inputs, ties to the reverse-engineering stage H3), or the figure is context-only (no extractable value).

**Attachment & multimodality:** reuse the existing base64 image plumbing (`_collect_chart_images` / `_build_multipart_user_content` in the orchestrator already attaches images to the model-under-test). The subject model (opus-4-8) is multimodal → it reads the figure. No new transport.

**Grading:** new `check_type = figure_extraction` — the model reads a labeled given off the figure, compared to the fabricated input within tolerance (physics analogue of finance `chart_extraction`). **Leakage:** extend recursive C1 + the chart-only-integrity pre-pass (§10) to figures — assert no GT output (or component/magnitude/phase) appears in any figure label; inputs only.

**Flag `--use-image` (request 3):** forces ≥1 figure-bearing sub-question (generator emits a `figure` exhibit + a `figure_extraction` question). Config `case_options.use_image` (default `false`; text-only physics cases remain valid). Wires like finance `--enable-charts`, which it **supersedes** (matplotlib becomes one `figure_kind` of six). Record renderer deps (matplotlib, schemdraw, optional TeX) in provenance.

### 9.6 Few-shot exemplars with figures (request 4)

The generation prompt teaches by example. Deliverable: **≥1 long, multi-part, figure-bearing exemplar per canonical domain (16)** → `config/rcgs_v2_system_prompt_physics_examples.md`, slotted into `rcgs_v2_system_prompt_physics.md`'s example section at M2. Each exemplar must:
- be built on a real **`dynamical_problem` theme** from the corpus (`research/domain_function_index.md`) and **grounded in named corpus functions** (so the GT engine can actually solve it);
- carry a **figure** (`figure_spec` of the right `figure_kind`, labels = inputs, no GT leakage);
- pose a **compound-sequential chain of ≥5 follow-up questions** (each consuming the prior result), with regime/frame/coordinate declaration and ≥1 `figure_extraction` step;
- be **modeled on real high-quality web problems for structure/length but authored ORIGINAL** (not verbatim-copied), to avoid copyright while matching difficulty.

*(Authoring is in progress via a per-domain research+authoring workflow; outputs land in `research/examples/` then assemble into the examples file.)*

---

## 10. Audit / fix / harness / poison — grounded

- **Renumber, don't collide (AP-02):** the live audit is **C1-C16 + S1-S5**. Add physics checks as a **fresh `P1…Pn` namespace**; drop finance C14 (FX); map old C15 (chart-only) / C16 (domain-xval) to physics equivalents; update the `passed iff …` rule and `FIX_SYSTEM`'s C16-keyed branch; add a test that audit-IDs == fix-IDs.
- **Make checks checkable (AP-01):** inject a per-step **units block** (`return_unit, input_units, quantity_kind, preferred_coordinate_system, solve_frame`) into `audit_case()` (it currently passes none). Then move the deterministic ones **out of the LLM**: dimensional consistency (P-dim) = Python pre-pass via `convert_units`; unit-equivalent leakage (P-leak) = deterministic enumerate-alternate-units scan; impossible-value (P-phys) = feasibility band assertion; C19 coherence = set-membership (§6). The LLM audit keeps only genuinely qualitative checks.
- **Conservation audit conditional (AP-03):** fires only when `conservation_applicable` is set on the dynamical-problem theme; otherwise N/A. Never "LLM decides if a law applies."
- **Error taxonomy = closed enum (AP-08):** add `error_class ∈ {dimensional, unit_system, sign, missing_factor, regime, boundary_condition, coordinate, frame, extraction, arithmetic}` to `detail_prompt`'s output contract; validate on parse; **compute the deterministic subset in Python** (sign, missing-2π/2/c² by ratio) and pass it to the judge rather than asking.
- **Independent numeric reverifier on the ACTIVE path (AP-missed, CLAUDE inv. 2/7):** the only reverifier (`agents/auditor/numeric_reverifier.py`) is **off the active `generate_rlvr_cases` path**. Wire a Python reverifier into the active path: re-execute the corpus fn on `inputs_used`, and independently parse the final number(s) from `ideal_response_md` and compare to GT within tolerance — fail the case deterministically on mismatch. No single LLM is sole authority (W43).
- **Config-driven audit model (AP-missed):** `AUDIT_MODEL` is a hardcoded `claude-sonnet-4-6` constant ignored-from-config; make it config-driven, assert at startup it equals the declared author/judge family, log the actual model per role.
- **Monotonic fix loop (AP-12):** implement the promised guard — track `len(critical_issues)` per round, abort if it doesn't strictly decrease; `MAX_FIX_ROUNDS=3`; add `FIX_SYSTEM` clauses for each new physics check; reconcile rule "GT numbers immutable" with the unit-leakage fixes.
- **Harness (AP-11, ENG-4):** physicize all 8 harness + 3 orchestrator personas (grep-gate zero `financ*` except the `economic_type` slot); branch `float(expected)` on type before the unwrapped call; wire the deterministic units comparator (§7).

---

## 11. Model roles & circularity (RC-flag, AP-06, H9)

Resolve v1's contradiction and the self-grading risk:

- Authoring / GT-narrative / audit / LLM-judge = **`claude-opus-4-8`** (your directive: physics trusts only Opus).
- **Subject-under-test = `--model` (config default `claude-opus-4-8`).** Record `author_model`, `judge_model`, `subject_model` in `case_metadata`.
- **Hard isolation gate:** assert `subject_instance ≠ judge_instance` per run (separate API calls/sessions); a release gate **fails** if subject==judge in the same scored run for any `llm_judge` item.
- **Shrink the circular surface:** push verifiable mass onto deterministic checks (§7-§10) so `llm_judge` touches <15% of reward; recast conservation/units/frame method items as deterministic value checks wherever possible. Then opus-judging-opus only affects the small qualitative remainder.
- Delete the stray "policy-under-test gemini-3.1-pro" line from v1 §10 (contradiction).

---

## 12. Milestones — re-sequenced for real dependencies (H10)

v1's M1 ("deterministic GT+rubric, byte-identical, reproduces case1") was incoherent — it depended on the data contract (H1), `execute_with_intermediates` (H2), and computed checks (H8) that didn't exist. Correct order:

| Milestone | Deliverable | Acceptance (concrete) | Runs locally? |
|---|---|---|---|
| **M0** | Scaffold: `config_evaluation_physics.json` + `orchestrate_evaluation_physics.py`; repoint to the **right** prompt file; flags parse; grep-gate. | `status` runs; resolved prompt basename == `rcgs_v2_system_prompt_physics.md`; zero `financ*` tokens (except `economic_type`). | ✅ |
| **M1a** | **Data contract** (§2): `GTValue`/`RubricItem`/`StepResult`/`PhysicsWorldState`; `PhysicsExecutor.execute_with_intermediates` (wraps-aware); output finiteness; pipeline RAISES. | Round-trip unit test passes for a dict-, vector-, complex-, and bool-returning corpus fn (no Pydantic construction error). | ✅ |
| **M1b** | **Fabrication & feasibility** (§4): physics ranges+log-uniform; precondition rejection-sampling + branch-steering; callable/matrix synthesis; quantity_kind bands + velocity caps; reverse-engineering. | 200 fabricated cases over a domain sample produce **zero NaN/Inf/degenerate GT** and zero silent drops; preconditions (`bragg n·λ≤2d`, `bcs T<Tc`) hold. | ✅ |
| **M1c** | **Deterministic GT + rubric** (§3/§7): per-component items, scale-aware tolerances, units F0 flow, constants channel, computed conservation/coordinate where signal exists; python-vs-sympy cross-val. | **Reproduces `case1`'s rubric schema** (per-component items, bool item, two constant sets) AND a fresh multi-output numerical case (e.g. TOV) with finite GT, per-component grading, deterministic within the pinned stack. | ✅ |
| **M2** | **Prompts + audit/harness** (§9/§10): fork `rcgs_v2_system_prompt_physics.md`; R1-R10/§9/§9b/§13 physicization; renumbered `P1…Pn` audit with deterministic pre-passes; numeric reverifier; physicized personas; convert_units wired. | On handoff (Anthropic key): full physics case generated+audited; no GT/unit leakage (recursive C1); numerical steps use the method-narrative mode; audit IDs==fix IDs; fix loop monotone. | ⚠️ handoff |
| **M3** | **Stressors + flags** (§6/§8/§9): one consistent physics stressor taxonomy across all surfaces; **populate or replace `stressor_targets`** (empty today); flags gated on real signals; poison classifier deterministic-subset + judge; `subject≠judge` gate. | Flags plant the requested challenge + emit matching method items; GT numbers unchanged vs no-stressor (same seed); `subject_instance≠judge_instance` enforced. | ⚠️ handoff |

---

## 13. Fork surface, re-classified (Real vs mechanical)

**REAL rewrites (were mislabeled "Mechanical" in v1 — these are the breaks):** `types.py` (data contract), `ground_truth.py` (execute_with_intermediates call, finiteness, RAISE, shape-safe routing), `physics_eval_bridge.py` (execute_with_intermediates, str-fallback→fail, GTValue), `fabricator.py` (ranges, preconditions, callable/matrix synthesis, coherence), `feasibility.py` (quantity_kind bands, predicate eval), `rubric.py` (per-component, compare_kind, computed checks, scale tolerances), `world.py` (PhysicsWorldState), `renderer.py` (physics framing, unit-mix), `pipeline.py` (executor selection, RAISE), `slicer.py` (family-exclusion, connectivity, physics D_C).
**Genuinely mechanical (import-rewrite only):** `graph.py`, `distribution.py`, `protocols.py`, `registry.py`, `manifest.py`, `exhibit_ir.py`, `exporter.py`, `release_gates.py`.
**Scripts:** `generate_rlvr_cases_physics.py` (Real — prompt path, audit renumber, reverifier, numerical mode), `rlvr_eval_harness_physics.py` (Real — comparators, units, personas, scale tolerance).
**Configs:** `config/rcgs_v2_system_prompt_physics.md` (Real — the big rewrite), `config_evaluation_physics.json`. **Dead/dropped:** `rlvr_tcgs_turnkey.md`, `fx.py`, finance C14-FX audit block.
**Off active path (defer):** the `agents/` subtree — but **port `numeric_reverifier`'s logic onto the active path** (§10).

---

## 14. Release gates (no case ships without)

1. No GT component is NaN/Inf; no degenerate-branch output without an explicit intended flag.
2. Dimensional pre-pass: every step's executed output dimension == `return_unit` dimension.
3. Recursive leakage scan over all GT numeric leaves (incl. vector/complex/array) finds nothing in `prompt_md`.
4. Independent numeric reverifier: `ideal_response_md` numbers == GT within tolerance.
5. Deterministic within the pinned numeric stack (recorded versions; quantized hash).
6. `subject_instance ≠ judge_instance`; `author/judge/subject` recorded.
7. C19 set-membership: no orphan slice equation; no mutually-exclusive family co-selected.
8. Grep gate: zero `financ*` tokens except the documented `economic_type` slot.
9. Reproduces `case1` schema on the regression seed.

---

## 15. Open decisions for you

1. **Subject model:** keep default `--model claude-opus-4-8` (eval Opus on physics) with the `subject≠judge` isolation gate, or default the subject to a non-Opus model so the eval is non-circular? (I recommend: default Opus per your directive, but the isolation gate + <15% judge surface is mandatory either way.)
2. **`stressor_targets` is empty on all 3116 eqs.** Option (a) run a DKG enrichment pass to populate it before M3, or (b) derive stressor applicability from populated fields (`confusable_with`, `implicit_constraints`, `branch_conditions`). I recommend (b) for the pilot.
3. **Conservation/frame curation:** these only grade deterministically on a **curated subset** of dynamical problems. Do you want me to author that curated map (energy/momentum/charge invariants + frame boosts) for an initial domain set (e.g. mechanics + GR/astro), or keep them judge-only for the pilot?

> Net: v1 was a fork checklist over a finance engine whose scalar data contract, fabricator, prompts, and audit are all wrong for physics. v2 makes the **data contract, the corpus-driven fabrication, the deterministic physics checks, and the real-prompt rewrites** the actual work — and demotes file-cloning to a consequence.
