# Enrichment comparison — Finance DKG vs Physics functions

**Date:** 2026-06-08  ·  **ultracode** (120-pair qualitative + full quantitative).

**Question:** is the **finance** enrichment (`data/graph/dkg_enriched.json`, built from `financial_functions_03-04-2026_4.py`) *more enriched* than the **physics** enrichment (`physics_functions_01-06-2026.py`) in the four text fields: `function`, `params`, `dynamical_uses`, `dynamical_problem_other_group_members`?

Finance has no literal `function` field, so two mappings are reported: **strict** (`description`+`function_context`+`formal_definition`) and **full** (strict **+** `reasoning_trace`+`edge_cases`). Finance `params`=`input_variables[].how_used`; `dynamical_uses`=`use_case`+`canonical_scenarios`; `dpogm`=`feeds_in_from`+`feeds_out_to`+`y_as_x`.

## TL;DR verdict

- **Strict mapping → PHYSICS is more enriched in all four fields.** Physics has ~2× the `function` text, ~3× the `dynamical_uses`, far richer `dpogm` (thematic groups vs raw edges), and similar-or-better `params`.
- **Full mapping (crediting finance's `reasoning_trace`+`edge_cases`):** finance's `function_full` is ~2.5× *longer* by raw chars (4979 vs 1943) — yet in the blind 120-pair quality compare **physics still wins `function_full` ~95% of the time.** Length favors finance; *depth and specificity* favor physics, because finance's `description`/`function_context`/`formal_definition` are frequently near-verbatim duplicates of each other while physics packs a bespoke first-principles derivation into the one field.
- **Two decisive quality flags against finance:** `use_case` is **100% templated** ("Applied in <domain>"), and `dpogm` is bare function-name edges (~3 words). Physics `dynamical_uses` (avg 362 words of concrete applications) and `dpogm` (named thematic groups) are genuinely bespoke.
- **But finance is richer *outside* these four fields** — `reasoning_trace`, `edge_cases`, per-variable `is_not`/`confusable_with` negative-space, `common_errors`, `implicit_constraints`, plus a full graph structure with 1,325 first-class variable nodes. Physics enrichment is denser *prose in the four named fields*; finance enrichment is broader *structured graph metadata*.

## 1. Quantitative — across ALL functions

Physics n=3140 · Finance n=803. Cells = coverage% / avg chars / avg words.

| Field | Physics | Finance |
|---|---|---|
| `function` (strict) | 99.3% / 1943 / 284 | 100.0% / 895 / 137 |
| `function` (full +trace+edges) | 99.3% / 1943 / 284 | 100.0% / 4979 / 621 |
| `params` | 92.9% / 1100 / 166 | 100.0% / 962 / 151 |
| `dynamical_uses` | 99.2% / 3165 / 362 | 100.0% / 1118 / 126 |
| `dpogm` | 99.2% / 306 / 18 | 100.0% / 55 / 3 |

> Finance `use_case` templated rate: **100.0%** (starts with "Applied in").

## 2. Qualitative — 120 stratified pairs (multi-dimensional)

Each pair judged on depth, specificity (bespoke vs templated), and usefulness. Win counts:

| Comparison | Physics wins | Finance wins | Tie |
|---|---:|---:|---:|
| `function` (strict) | 120 (100%) | 0 (0%) | 0 |
| `function` (full) | 114 (95%) | 3 (2%) | 3 |
| `params` | 102 (85%) | 13 (10%) | 5 |
| `dynamical_uses` | 120 (100%) | 0 (0%) | 0 |
| `dpogm` | 118 (98%) | 1 (0%) | 1 |

## 3. Per-field analysis

### `function`
Strict: physics wins ~100% — bespoke physics/validity/units prose vs finance's frequently *triplicated* description (description≈function_context≈formal_definition). Full: even crediting finance's `reasoning_trace`+`edge_cases` (making it ~2.5× longer by chars), physics still wins ~95% of pairs on quality — length favors finance, depth/specificity favors physics.
- *Sample 'physics richer' (function_strict):* Physics gives a full 5-stage GR/thermo derivation (surface gravity, Hawking T, entropy, heat capacity, luminosity) with closed forms and units; finance repeats the same 2 sentences three times verbatim. · Physics derives Gibbs entropy with limits (pure state, uniform=Boltzmann, MaxEnt->canonical), von Neumann generalization, conventions. Finance repeats its CCyB description verbatim three times.
- *Sample 'physics richer' (function_full):* Finance gains a real 5-step reasoning_trace plus concrete edge cases; but physics's multi-stage derivation is far longer and more bespoke even without the structured scaffold. · Finance's reasoning_trace and edge cases (all-zero returns, tiny denominator) are real and useful, but physics's tangent-space chaos method writeup is dramatically longer and more bespoke.

### `params`
Comparable length; physics has higher coverage and consistent per-parameter physical detail, finance `how_used` is solid but the linked variable nodes' secondary fields (formal_definition/conventions) are largely empty.
- *Sample 'physics richer' (params):* Physics details the single mass input plus how it scales every output (r_s, kappa, T_H~1/M, S~M^2, C~-M^2, L~1/M^2). Finance has two well-sourced params but covers less mechanism. · Physics documents 9 parameters each with role in the Jacobian, units, defaults, regime selection (Ueda vs Holmes well). Finance has two simple array params (returns, dollar_volume).
- *Sample 'finance richer' (params):* Physics params field is EMPTY (nullary function). Finance fully documents sigma_func/t/T with HJM equation refs and integrability requirement. Finance wins by default, real vs absent content. · Physics params field is EMPTY (function takes no args). Finance gives four well-cited params (futures vs forward measure, sigma^2 scaling, T_j-t notation, textbook eq 6.88). Finance wins by default plus quality.

### `dynamical_uses`
Physics dominates: avg ~362 words of concrete, named real-world applications vs finance's 100%-templated `use_case` (the richer `canonical_scenarios` covers only ~60%).
- *Sample 'physics richer' (dynamical_uses):* Physics lists ~20 concrete tagged scenarios (PBH GRBs, dark matter window, MeV background, firewall, analogue horizons). Finance opens with templated 'Applied in...' plus one note, no scenarios. · Physics enumerates ~30 concrete uses (H-theorem, Landauer, Jarzynski, annealing, spin ice, BH analogy). Finance has 'Applied in...' boilerplate plus two worked scenarios with generic tags.

### `dpogm`
Physics wins decisively: named thematic problem-groups vs finance's bare function-name edges (~3 words).
- *Sample 'physics richer' (dpogm):* Physics is a labeled theme grouping 8 named related functions; finance is a raw '["eq:delinquency-ratio"] 1' ID stub. · Physics has two labeled themes grouping six named functions; finance is a raw '["eq:cet1-ratio"] 1' stub.
- *Sample 'finance richer' (dpogm):* Physics dpogm is literally '{}' (empty). Finance has real related-function groupings (credit_var, credit_portfolio_variance) plus eq IDs. Only side with content.

## 4. Conclusion

**No — the finance enrichment is NOT more enriched than physics in the four named fields. The PHYSICS enrichment is more enriched, decisively.** In the blind 120-pair quality compare physics wins `function_strict` 100%, `function_full` ~95%, `params` ~85%, `dynamical_uses` 100%, and `dpogm` ~98%. The single place finance leads is **raw character count of `function_full`** (~2.5×), but that extra volume is partly templated/duplicated, so it loses on quality. Finance's genuine strength is **breadth of structured metadata** — `reasoning_trace`, `edge_cases`, per-variable `is_not`/`confusable_with`, graph relations, 1,325 first-class variable nodes — i.e. it is the richer *knowledge graph*, while physics is the deeper *prose enrichment in exactly the four fields asked about*.

## Method & caveats

- Quantitative over all 3140 physics functions and 803 finance equations; qualitative over 120 random stratified physics↔finance pairs judged by independent agents on enrichment quality (not topic difficulty).
- Topics differ (physics vs finance), so qualitative judgments compare *enrichment style/depth*, not correctness.
- Finance `params` were assembled from `input_variables[].how_used`; the linked variable nodes carry additional (often deeper) per-variable enrichment not counted here.
- Fields physics lacks entirely (finance's `reasoning_trace`, `edge_cases`, `implicit_constraints`, variable `is_not`) are summarized but are outside the four requested fields except where folded into `function` (full).

## 5. Can the four prose fields *replace* the finance DKG's structured info (information-wise, not structure-wise)?

**Short answer: partly — yes for the *descriptive* layer (the prose is a superset there), but NOT a full replacement.** Two categories of DKG information are not in the prose. Coverage was measured by probing the physics `function:` prose for each info-type (n=3117).

### What the four prose fields *do* carry

| DKG structured info | In physics prose? | evidence |
|---|---|---|
| formal definition + mechanism | ✅ rich | the `function` field |
| param semantics + units | ✅ rich | `params`; units present in **79%** |
| use scenarios (`use_case`/`canonical_scenarios`) | ✅ **richer** | `dynamical_uses` |
| derivation (`reasoning_trace`) | 🟡 partial | **58%** have derivation prose, but qualitative (not step-verifiable) |
| edge cases / validity / breakdown | 🟡 partial | ~**50%** edge/boundary, 47% validity, 24% breakdown — qualitative, not enumerated boundary values |
| relationships / data-flow | 🟡 partial | `dpogm` thematic groups + `y_as_x`, but not the precise producer→consumer DAG |

### What the prose is genuinely missing
**(a) Negative-space / trap material — descriptive, but the physics enrichment skipped it:** `common_errors` appears in **0.4%** of functions; `is_not`/`confusable_with` in **~7.5%**. This is real information the DKG holds and the prose lacks (the `TERM_DISTINCTION` / `COMMON_ERROR_AVOIDANCE` layer). Recoverable only by **generating** it, not by reading existing prose.

**(b) Computed graph / RLVR metadata — not "prose" for anyone:** `difficulty_tier`/`d_c_score`, `category_assignments` (9 rubric categories), `stressor_targets`, graph topology (`orbit`/`scc_id`/`is_cyclic`/degrees/`cycles`), `cross_validation`. These are **derived** from graph analysis, a taxonomy, or executing the code — finance didn't get them from prose either; it computed them.

### Verdict
- **Descriptive layer:** prose can replace and exceed the DKG's descriptive fields. ✅
- **Derivation / edge / constraint layer:** ~half-present in prose; LLM-extractable with some loss. 🟡
- **Negative-space (traps/confusions):** not in the prose — must be generated. ❌
- **Computed graph/RLVR metadata:** not derivable from any prose — must be computed by the pipeline. ❌

**Bottom line:** the four physics fields are a *better source* to **build** a DKG's descriptive + derivation + relationship + scenario fields than finance had — but they are **not a drop-in substitute** for the structured KG, because you would still have to (1) **generate** the missing confusion/error/trap content and (2) **run the structuring pipeline** for difficulty, rubric categories, stressor targets, graph topology, and cross-validation. The prose is a richer *input*, not a replacement for the *constraint engine*.