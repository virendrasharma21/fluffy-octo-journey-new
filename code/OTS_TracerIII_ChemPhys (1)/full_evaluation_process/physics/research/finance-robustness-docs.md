# Finance Evaluation Process — Robustness Requirements to Preserve in the Physics Fork

**Source docs distilled** (all under `full_evaluation_process/`):
- `files_case_specific.md`
- `files_needed_for_processes.md`
- `flow_analysis.md`
- `harness_and_assemble_plan_steps_2_and_3.md`  (= `plan_to_fix_tracer_bugs.md` companion; actual file content is the "Context-Aware Evaluation — Step 2 Serves Step 3" plan)
- `plan_prompt_ideal_response_rubrics_generation.md`  (= `prompt_suggestion.md` is the RCGS-2 prompt; this filename holds the *requesting brief* for it)
- `plan_to_fix_tracer_bugs.md`  (= "Plan v2: Intermediates Capture and Grading Pipeline Fix")
- `prompt_suggestion.md`  (= RCGS-2 generalized generation prompt — the actual prompt architecture)
- `rcgs_possible_hallucinations_weaknesses.md`  (48 weaknesses + user dispositions + final action items)

> Naming note for the fork: the on-disk filenames do **not** match their content one-to-one. `prompt_suggestion.md` is the real RCGS-2 system+user prompt; `plan_prompt_ideal_response_rubrics_generation.md` is the brief that *asked* for it. `harness_and_assemble_plan_steps_2_and_3.md` actually contains the Step-2→Step-3 context-aware grading fix. Preserve the *content roles*, not the filenames.

---

## 1. End-to-End FLOW (stages + artifacts per stage)

From `flow_analysis.md` (the authoritative pipeline trace). The pipeline runs **KG → Step 1 → Step 1b → Step 2 → Step 2b → Step 3**. Ground truth is computed deterministically in Step 1 *before* any prose exists.

### Step 0 — Equation selection via Knowledge Graph
- **Engine:** `orchestrate_knowledge_graph.py` (`search`/`list`/`select`/`merge`), Phases A–J.
- **Key op:** `EquationStacks.topo_sort_feeds_into()` = Kahn's algorithm over FEEDS_INTO edges (deterministic ordering).
- **Artifacts:** `stacks.json` (list-of-lists of equation func_names) → flattened to `seeds.json` (flat list with `eq:` prefix). Optional `merged_equations.md` (human review only, not consumed downstream).

### Step 1 — Case generation (`scripts/generate_rlvr_cases.py`)
Three phases. **Phase 0 is fully deterministic and produces ground truth + rubric BEFORE the LLM is ever called.**
- **Phase 0** — `Pipeline.generate_case()` (`python/tracer_kb/rlvr/pipeline.py`). Internal deterministic component chain:
  - `DKGWorldSampler.sample()` → `World` (entity, jurisdiction, regime, currency, period) — *seeded random, reproducible*.
  - `QuotaDistributionDesigner.next_request()` → quota targets.
  - `ChainStrategy.select()` (`slicer.py`) → `SliceBundle` (eq_ids, var_ids, topology_class, d_c_estimate, capability_tags) by walking FEEDS_INTO from seed up to `max_depth`.
  - `RangeFabricator.fabricate()` → input values inside each variable's `valid_range` — *seeded*.
  - `DKGFeasibilityCompiler.validate()` → checks all inputs feasible; **repairs if not**.
  - `compute_ground_truth()` (`ground_truth.py`) → executes each equation in `execution_order` → per-step output values → `GroundTruth`. Failed equations filtered to `ok_eqs` only.
  - `TemplateExhibitGenerator.generate()` → `ExhibitSet` (exhibits A–F, structured data, **poison variants**, `value_locations`).
  - `DKGRubricCompiler.compile()` → `Rubric` (≈180–317 binary items: formula / extraction / categorical / llm_judge).
  - `CompoundSequentialRenderer.render()` → compound sequential question text Q1..Qm.
  - Collect `hidden_constraints` from `implicit_constraints where never_stated=true`.
  - Bundle into `CanonicalTruthBundle` + `TestCase`.
- **Phase 1** — `generate_case_prose()` → **LLM call** (`GENERATION_SYSTEM` + `user_msg`). Returns JSON: `prompt_md`, `ideal_response_md`, `hidden_constraints_md`, `world`, `difficulty_breakdown`, `stressor_manifest`, `constraints_tested`, `what_is_challenging`, `success_criteria`, `failure_taxonomy`, `model_correct_answer_components`.
- **Phase 2** — `audit_case()` → **LLM call**, returns `{passed, issues[], fix_list[]}`. Checks (original C1–C6): zero GT output values in prompt; every formula item has a matching question; question count = `len(execution_order)`; every question names an exhibit; conventions resolve ambiguities; no constraint IDs / meta-commentary.
- **Phase 3** — `write_factory_folder()`.
- **Artifacts (per case):** `data/rlvr/factory/{case_id}/` → `prompt.md`, `ideal_response.md`, `hidden_constraints.md`, `ground_truth.json`, `rubric.json`, `case_metadata.json`, `README.md`, `exhibits/exhibit_{a-f}.{json,txt}`. Plus **shared** `data/rlvr/factory/eval_harness.py` (written once, domain-agnostic) and `factory_config.json`.
- **LLM calls in Step 1:** 2 per case (generation + audit).

### Step 1b — Generate model response (`scripts/generate_response.py`)
- Reads `prompt.md`, POSTs to Go fan-out `/llm/batch`, writes run folder `{model_slug}_{YYYY-MM-DD}/`.
- **Artifacts:** `model_response.md`, `run_meta.json` (model, provider, temp, tokens, cost, wall_ms). One folder per model per day; counter-suffixed on collision. **No files overwritten** across model runs.

### Step 2 — Case evaluation (`scripts/run_case_eval.py`)
- Loads case artifacts + run artifacts; invokes shared `eval_harness.py` as subprocess; builds category breakdown + distractor analysis; `--compare-runs` produces cross-model `comparative_report.{json,md}`.
- **Artifacts:** `{run_dir}/eval_report.json`, `eval_report.md`.

### Step 2b — Deterministic harness, 5 passes (`scripts/rlvr_eval_harness.py`)
1. **FORMULA** — numeric proximity vs `expected` within `tolerance` (default 1e-4). *Note: `harness_and_assemble_plan_steps_2_and_3.md` replaces this blind `numeric_match` with LLM context-aware per-item extraction — see §3.*
2. **EXTRACTION** — `var:X not confusable var:Y`: response contains correct var but NOT confusable var (PASS/FAIL/WARN).
3. **CATEGORICAL** — keyword coverage ratio; PASS ≥0.5, WARN ≥0.25.
4. **LLM JUDGE** — nuanced/boolean items, batched 10 at a time.
5. **STRUCTURAL** — S1 question coverage, S2 formula display, S3 dependency chain, S4 numeric output presence, S5 length sanity, S6 exhibit references.
- **Aggregation:** per-category, per-equation, overall; `weighted_score = Σ(d_c_weight·verdict)/Σ(d_c_weight)`. Verdicts: PASS/FAIL/WARN/SKIP.
- **Artifacts:** verdict-bearing report JSON + Markdown.

### Step 3 — Package assembly (`scripts/assemble_package.py`)
- Loads case files (shared) + run files (model-specific) + shared `eval_harness.py`. **Computes SHA256 of every companion file.** Extracts scores, builds `category_breakdown` (7 TRACER categories), `step_by_step` with rubric cross-refs, `key_findings`, `stressor_map`, `cd_grpo` (difficulty vector, constraint graph, reward decomposition, stressor analysis, rewrite directives, GRPO reward vector, RL mechanisms), `sft_pair`, `poison_analysis`, `ground_truth_validations`.
- **Artifact:** `{run_dir}/full_evaluation_package.json` (one per model per run). Template: `data/rlvr/case_tamplate/full_evaluation_package_tamplate.json`.

### Required services
| Service | Port | Used by |
|---|---|---|
| Go RAG/LLM fan-out | 8788 | Step 1b, Step 2 |
| Retriever sidecar (LanceDB) | 8790 | Step 1 (optional for GT) |

---

## 2. ROBUSTNESS DEMANDS / anti-failure measures

These are the **hard-won, must-preserve** guarantees. Each cites doc + section.

### A. Ground-truth-before-content (the central invariant)
- **GT is computed deterministically in Step 1 Phase 0, before any prose LLM call** (`flow_analysis.md` §"Step 1 → Phase 0", and §"Determinism Summary": Phase 0 = DET; Phases 1–2 = NON-DET). The RCGS integrity chain in CLAUDE.md ("Ground truth and rubric are never downstream of scenario copy") is operationalized exactly here.
- **R1 (Immediate fail):** "Ground truth is frozen before prose — never invent or approximate formula outputs." (`prompt_suggestion.md` §1 Core Requirements table.)
- **Determinism is explicit and tabulated:** same seed + same DKG ⇒ identical GT, rubric, exhibits, render (`flow_analysis.md` §"Determinism Summary" + per-substep table). ~85–90% of scoring signal is machine-verified; non-determinism is confined to (i) prose generation, (ii) the model-under-test, (iii) the optional LLM judge.

### B. No GT-output leakage into the prompt
- **R2 (Immediate fail):** "prompt_md contains ZERO ground-truth output values from the provided steps." (`prompt_suggestion.md` §1.) Reinforced by GENERATION_SYSTEM rule 1 and AUDIT_SYSTEM check C1 (`flow_analysis.md` §"Phase 2: Audit").
- **Chained-output nuance (user-ratified):** a prior step's output feeding a later question is **legitimate intermediate context, not leakage** — but it must be referenced as "use your result from [prior step]," never by numeric value (`rcgs_possible_hallucinations_weaknesses.md` Point 1 / W2 disposition; Final Disposition rejects W2 as a non-bug).
- **Unit-representation leakage is real and must be caught by the JUDGE in alternate units** (%/bps/ppm), not by a literal string scan (`rcgs_..._weaknesses.md` W21; Final Disposition W21 → harness Pass 1/4 LLM judge).

### C. Rubric atomicity (binary or value-with-compare-rule)
- Rubric items are **binary** with explicit `check_type ∈ {formula, extraction, categorical, llm_judge}`, an `expected`, a `tolerance`, `visibility`, `d_c_weight`, `categories` (`flow_analysis.md` §"build_rubric_json"; full_evaluation_package schema `rubric_items[]`). This is the executable form of CLAUDE.md invariant 8 ("every constraint and answer component is judgeable as yes/no or as a value under a specified rule").
- **Every GT step must map to a formula rubric item** (AUDIT C3 / agent C5). The fork must keep one-criterion-per-sub-answer.
- **Coverage-honesty fix:** extraction items must NOT carry `expected=None` (which inflates coverage while being non-numerically-gradeable). Resolve `expected` at compile time from `executor_output.ground_truth`, wrapped in `try/except` → retry with a different value on failure (`rcgs_..._weaknesses.md` W35; Final Disposition W35; user Point 9/3).

### D. Provenance & integrity hashing
- **Every companion file is SHA256-hashed into the package** (`flow_analysis.md` §"Step 3 → Compute file hashes"; `files[]` block has `ref` + `sha256` + `chars`). The fork must keep cryptographic provenance for prompt, response, ideal_response, GT, rubric, harness.
- **Independent GT recomputation** lives in the package as `ground_truth_validations` (`all_passed`, `steps_validated`) (`flow_analysis.md` schema). Per Final Disposition, "no re-execution with ideal_response inputs" (W45) is *handled by C1 / NumericReverifier* — so a numeric reverification path is mandatory.
- Shared infra scripts `provenance.py` (SHA256 tracking) and `verify_shadow.py` (closed-loop grounding re-score / cross-validation) are imported by enrichment passes (`files_needed_for_processes.md` §1 indirect, §3 shared). The fork should retain an equivalent provenance + shadow-verify pair.

### E. Visibility / NEVER_STATED discipline
- **`hidden_constraints.md` = evaluator-only constraints (5–10) never mentioned in prompt_md** (`flow_analysis.md` §"Phase 1"; collected from `implicit_constraints where never_stated=true` in Phase 0). This is CLAUDE.md invariant 3.
- **Intermediate-value items get `visibility="implicit"`** and are graded from the model's shown work, with **no corresponding prompt question** (`plan_to_fix_tracer_bugs.md` File 4 + audit C3 fix). The audit must skip implicit items in the question-coverage check (C3 originally flagged them → pipeline-breaker BUG-3).
- **A convention that governs over a reference excerpt is itself a hidden constraint** (NEVER_STATED in prompt) (`prompt_suggestion.md` §7).

### F. QA / audit gates
- **Two-LLM gate in Step 1:** generation then audit; failed audit ⇒ case rejected/deleted (`flow_analysis.md` §"Phase 2"; `plan_to_fix_tracer_bugs.md` notes line 1424–1430 deletes failed case folders).
- **Audit checks to preserve & extend (C1–C13):** original C1–C6 (no GT leakage, formula↔question, count, exhibit naming, conventions, no meta) plus the bug-fix additions: **C11 no ungradeable questions**, **C12 no intermediate sub-questions**, **C13 no reframed/derived outputs** (`plan_to_fix_tracer_bugs.md` File 5d). The "passed" rule = ALL of C1–C13 pass.
- **Fix-loop convergence guard:** `MAX_RETRIES = 3` with a **monotonicity check** — if issue count at round N ≥ round N−1, break and reject (oscillation detection) (`rcgs_..._weaknesses.md` W38; Final Disposition; user Point 10).
- **`verify_cases.py`** enforces graph invariants (KG) and cross-language verification (eval) (`files_needed_for_processes.md` §3 shared).

### G. Confuser / stressor integrity (must-not-corrupt-signal)
- **Confuser values must differ from GT outputs:** assert `|confuser − gt_output| > tolerance` for all confuser/GT pairs, post-generation (`rcgs_..._weaknesses.md` W12; Final Disposition; user Point 2 "very good. it should not happen").
- **Array/matrix input completeness:** audit must verify all elements (or a configurable min-coverage threshold) of array inputs appear in exhibits (W22; user Point 4).
- **Data-availability check:** cross-reference each step's `inputs_used` against `value_locations` + prompt text — a question must have its inputs present (W24; user Point 5).
- **Citation accuracy:** audit must extract ideal_response citations ("from Exhibit A, line 12") and verify the cited exhibit actually contains the stated value (W26 + W48; user Points 6/13).
- **Impossible-value hard reject only:** reject truly impossible values (negative equity for a going concern, negative prices) but **preserve creative freedom** for unusual-but-possible (e.g. high margins). **Do NOT consolidate to "standard" values — that biases the model** (W31; user Point 8). *(For physics: forbid negative absolute temperature, negative mass, |v|>c in relativistic frames, negative variance, etc.; allow extreme-but-physical regimes.)*

### H. Determinism boundaries (where LLMs are allowed)
- Non-determinism is allowed at exactly three points and nowhere else: prose generation (Step 1.1), the model-under-test (Step 2a), the optional LLM judge (Step 2b Pass 4) (`flow_analysis.md` §"Determinism Summary"). GT, rubric, exhibits, render, and 4/5 harness passes stay deterministic. This mirrors CLAUDE.md invariant 4 (constraint graph mostly deterministic; LLM/embeddings only as labeled supplemental layers).

---

## 3. Known WEAKNESSES / bugs the physics fork must guard against

### From `plan_to_fix_tracer_bugs.md` (Intermediates Capture — 12 bugs; the "junior plan" kill list)
The fork's GT engine must capture **intermediate computed values**, not just the return scalar — otherwise the prose generator can ask for un-gradeable sub-values. Pitfalls to avoid:
- **BUG-1:** AST injection of `__intermediates__` dunder fails the safety validator (`_safety.py` rejects `__`-prefixed names). **Use `sys.settrace` to read `frame.f_locals` at function return instead of rewriting code** — zero AST modification, handles tuple-unpacking/augmented-assign/comprehensions/inner-functions/multiple-returns, thread-safe with ThreadPoolExecutor. (This is directly relevant: the physics engine is calculus-first Python functions with rich locals.)
- **BUG-2:** `build_gt_json` hand-picks fields and silently drops `intermediates` — must add the field everywhere the dict is rebuilt.
- **BUG-3 (pipeline breaker):** audit C3 flags implicit (`int_`) items as "no matching question" → every case rejected & deleted. C3 must skip `visibility="implicit"`.
- **BUG-9:** if the computation-chain handed to the prose LLM lacks intermediate values, the LLM **guesses** them in `ideal_response` (wrong FP results) → `int_` items fail. Feed intermediates into `_build_equation_descriptions`.
- **BUG-11:** intermediate equal to the return value creates a redundant rubric item — filter `|v − result| > 1e-12`.
- **BUG-12 (HIGH, the most dangerous):** the LLM **reframes/extends what the equation computes** — GT returns a per-unit premium (8.89) but the prompt asks for "fair value of the position" (notional × premium), a number with no rubric item. Guard = audit **C13 (no reframed outputs)** + generation FORBIDDEN rules. *Physics analogue: GT returns acceleration but the prompt asks for "force" (m·a), or returns angular velocity but asks for "tangential speed" (ω·r) — any quantity needing an extra step not in the GT chain.*

### From `harness_and_assemble_plan_steps_2_and_3.md` (Step 2 → Step 3 grading fix)
- **Blind `numeric_match`/`extract_numbers` produce false positives** — e.g. a model value of 5.48 spuriously "matches" GT 0.0, and the `1.3556e-59` case matches anything. **Replace with one-rubric-item-per-LLM-call context-aware extraction**: give the judge the full response + the rubric item (`description`, `equation_id`, `expected`, `tolerance`) + that step's `inputs_used` (so it distinguishes inputs from computed outputs); it returns `model_value`, `found_in_context`, `result`, `reasoning`; the harness then computes `relative_error_pct`/`absolute_error`.
- Step 2 must emit a flat top-level **`results[]`** list (not just nested `passes[].items[]`) with `model_value`/`relative_error_pct`/`absolute_error`/`explanation` — otherwise Step 3's `rubric_items[].model_value` and `poison_analysis` come out empty.

### From `rcgs_possible_hallucinations_weaknesses.md` (48 weaknesses; preserve the *accepted-fix* subset)
**CRITICAL (per the risk matrix) — but note the user's Final Disposition downgraded several:**
- W17/W18 tolerance decoupled (1e-4 rubric vs 1e-6 GT) & scale-blind tolerance — **user says: handled by per-step tolerance in rubric items** (Final Disposition). The fork must therefore set **per-step, scale-appropriate tolerances** (critical for physics' huge dynamic range: 1e-59 to 1e+30).
- W9 formula-variant not enforced (right answer via wrong formula) — user: handled by tolerance + rubric design. *Physics caution: error-cancellation is easier here; rely on intermediate `int_` items to constrain the derivation path.*
- W43 circular self-certification (LLM writes prompt+ideal+constraints+rubric AND audits) — user: architectural reality, mitigated by multi-LLM consensus + numeric reverification. **Keep an independent numeric reverifier (C1/NumericReverifier), do not let one LLM be sole authority.**
- W45 no re-execution with ideal_response inputs — user: handled by C1.

**Accepted fixes the fork MUST implement (Final Disposition table):** W12 (confuser ≠ GT), W21 (judge checks alternate units), W22 (array completeness), W24 (data-availability cross-ref), W26/W48 (citation verification), W29 (hedging detection complete in audit prompt — catch "appears", "likely", "suggests", not just "wait/actually"), W31 (impossible-value hard reject only), W35 (resolve extraction `expected` at compile time, try/except retry), W38 (3 rounds + monotonicity).

**Explicitly REJECTED (do NOT "fix" — they are stressor features or already handled):** W2 (chained intermediates), W3/W4 (R9↔§7 "contradictions" are stressor design), W9/W17/W18/W19/W20 (tolerance mechanics), W43/W45/W46/W47. The fork must not waste effort re-litigating these.

---

## 4. The "ideal response + rubric generation" methodology (the RCGS-2 recipe)

The real recipe lives in `prompt_suggestion.md` (RCGS-2 system + user prompt); `plan_prompt_ideal_response_rubrics_generation.md` is the brief specifying its goals (rich/realistic/diverse scenarios; optional plots & FX; up to 5 chains × 3–8 eqs = 15–40 steps; generalize — do not overfit to the two example transcripts).

**Recipe (RCGS-2):**
1. **Inputs to the generator (frozen-first):** the **frozen `ground_truth.json`**, the **compiled `rubric.json`**, and **world metadata** — handed to the LLM as immutable. The LLM produces prose *around* them; it never produces GT.
2. **Format is a free choice from a taxonomy** (`prompt_suggestion.md` §2): F1 Direct Analysis, F2 Case Study, F3 Client/Colleague Request, F4 Peer Review/Audit, F5 Multi-Actor Session, F6 Exam/Problem Set, F7 Research Brief, F8 Trading Desk, F9 Data-Exploration/LLM-assist, F_CUSTOM. Selection guided by chain size × domain count (table in §2.2) but not mandated → **diversity, anti-overfitting**.
3. **Eight absolute Core Requirements R1–R8** (§1): R1 GT frozen; R2 zero GT leakage; R3 every input in a labeled/findable source; R4 stressors mapped in `stressor_manifest`; R5 zero constraint IDs/labels/meta in prompt; R6 question order = `execution_order`; R7 every question cites its data source(s); R8 ambiguities resolvable from in-prompt info without revealing solution values.
4. **Stressor architecture S1–S14, format-agnostic** (§3) with allocation scaling by complexity class (§3.2): simple 3 / medium 4–5 / complex 6–8; mandatory S7 cascade (≥3 steps), S11 corrupted-reference (≥5), S13 prior-work-errors (≥8); S10 multi-source reinforcement for complex.
5. **Enrichment built in layers** (§5): L1 core data [always] → L2 ≥1 conflict [always] → L3 wrong-approach-from-credible-source [≥5 steps] → L4 noise [≥8] → L5 prior-work-with-errors [≥8] → L6 optional (charts/FX/temporal).
6. **Ideal-response generation (§9), the locked recipe:** show **full arithmetic for every step using the EXACT GT outputs**; state which inputs from which source; show formula → values → substitution → result-with-units; flag each stressor and explain the correct resolution; reconcile prior work if present. **Per user disposition: the ideal-response writer just *prints* GT values — it does not recompute, invent, or need the tolerance; it derives trap-avoidance from the fact that stressor values are absent from GT/rubric** (W46/W47 rejected).
7. **Hidden constraints (§10):** 3–10 evaluator-only, each with explicit pass/fail criteria; scale by complexity.
8. **Difficulty calibration D1–D7 (§11)** and a **12-point hygiene checklist (§12)** the LLM self-verifies (zero GT values, zero IDs/stressor-names/meta, every input present & labeled, full step coverage, every question cites a source, ambiguities resolvable, stressor minimum met, ≥1 correct + ≥1 corrupted reference, prior-work error count, "Using your result from…" wording, authentic professional tone with no "this tests…" language).
9. **Output = one strict JSON object** (§13 RCGS-2 schema) carrying `prompt_md`, `ideal_response_md`, `hidden_constraints_md`, `world`, `format_used`, `domain`, `intent`, `capability_tags`, `trap_descriptions`, `difficulty_breakdown`, `stressor_manifest`, `constraints_tested`, `exhibits`, `prior_work_errors`, evaluation metadata, and optional `chart_specifications` / `fx_requirements`. The pipeline splits the `*_md` fields into files and the rest into `case_metadata.json`.
10. **Then audited** (C1–C13) and fix-looped (3 rounds + monotonicity).

---

## 5. Stressors & difficulty

**Stressor taxonomy (S1–S14)** — `prompt_suggestion.md` §3.1 (canonical) and CLAUDE.md "16 types (8 content + 8 cognitive)":
S1 conflicting sources · S2 distractor data · S3 conflicting definitions · S4 formula trap · S5 noise injection · S6 unit/currency/scale mismatch (incl. wrong FX date) · S7 multi-step cascade (mandatory ≥3 steps) · S8 regime/context pressure · S9 irreconcilable data (≤1 per case; model must flag, not silently pick) · S10 authority-backed wrong approach (multi-source reinforcement; ≥3 channels for F5) · S11 corrupted reference material (mandatory ≥5 steps; ≥1 correct mixed with ≥1 corrupted) · S12 institutional/historical precedent trap · S13 prior work with errors (mandatory ≥8 steps) · S14 temporal disruption.

**Stressors are applied AFTER ground truth and rubric are frozen** (CLAUDE.md operational step 5; "stressors do not change ground truth or the rubric's expected values — only how hard it is to satisfy them in natural language"). The fork must keep this ordering: stressors never alter numeric answers.

**Stressor-integrity validations** (from §3.G above): confuser ≠ GT within tolerance (W12); the wrong-formula stressor must produce a *measurably different* output for the given inputs or it has no training value (W14, HIGH — partially mitigated by rubric design but worth a generator check); stressors listed in the manifest must actually be embedded (W15/W32 acknowledged).

**Difficulty model** — two complementary forms:
- **RCGS-2 D1–D7** (`prompt_suggestion.md` §11): D1 information volume · D2 information quality (confuser density / multi-channel depth) · D3 constraint density · D4 reasoning complexity (steps × depth × branching) · D5 hidden challenges (fraction of never_stated rubric items, 10–40%) · D6 contextual pressure · D7 reconciliation load.
- **CD-GRPO difficulty vector** in the package (`flow_analysis.md` Step-3 schema): `network_density`, `max_chain_depth`, `stressor_targeting_precision`, `composite_difficulty` (with formula). Drives curriculum DAG, information-density ranking, noise-floor filtering, topology-aware grouping in `cd_grpo.rl_mechanisms`.
- **D_C from slice structure** (CLAUDE.md): conflict edges ×0.40 + FEEDS_INTO cascade ×0.25 + CONSISTENCY clusters ×0.20 + overlay ×0.15. `d_c_weight` per rubric item drives the weighted score `Σ(d_c_weight·verdict)/Σ(d_c_weight)`.

---

## Physics-fork checklist (synthesis of must-preserve invariants)

1. **GT frozen before prose** — deterministic engine (seed + graph ⇒ identical GT/rubric/exhibits/render); LLM only writes the narrative around frozen numbers.
2. **Zero GT-output leakage** in prompt; chained outputs referenced as "use your prior result," never by value; unit-equivalent leakage caught by the judge (SI-unit aware: J vs eV, rad/s vs Hz, etc.).
3. **Capture intermediates via `sys.settrace`** (not AST rewrite); thread the `intermediates` field through GT JSON, rubric (`int_` items, `visibility="implicit"`), and the computation-chain handed to the prose LLM; filter intermediates equal to the return value.
4. **No reframed/derived outputs** (audit C13) — physics analogue: don't let the prompt ask for F when GT returns a, or speed when GT returns ω·r.
5. **Atomic rubric** — binary/value with per-step, scale-appropriate tolerance (essential across physics' dynamic range); every GT step ↔ one formula item; no `expected=None` (resolve at compile time, try/except retry).
6. **Context-aware LLM grading** (one rubric item per call with `inputs_used`) — never blind `numeric_match`; emit flat `results[]` with `model_value`/errors/explanation for Step 3.
7. **Provenance** — SHA256 every companion file; keep independent numeric reverification (C1) + shadow-verify.
8. **NEVER_STATED discipline** — hidden_constraints (5–10) absent from prompt; conventions-govern-over-references is itself hidden.
9. **Audit gate C1–C13 + fix loop 3 rounds with monotonicity** (reject on non-convergence).
10. **Confuser ≠ GT; array completeness; data-availability; citation accuracy; impossible-value hard-reject only** (forbid unphysical: |v|>c, negative absolute T, negative mass/variance; allow extreme-but-physical regimes; never collapse to "standard" values).
11. **Stressors applied after freeze**, S1–S14, scaled by complexity, never altering numeric answers.
12. **Determinism confined to 3 LLM points** (prose, model-under-test, optional judge); ~85–90% of signal machine-verified.
