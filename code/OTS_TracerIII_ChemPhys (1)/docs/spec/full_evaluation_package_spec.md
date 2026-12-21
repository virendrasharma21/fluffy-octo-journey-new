# Full Evaluation Package — Data Structure Specification

This document specifies the schema of `full_evaluation_package.json`, the self-contained deliverable produced by the TRACER RLVR evaluation pipeline for a single test case.

---

## Top-Level Structure

```
{
  key                        → Legend: one-line description of every section
  meta                       → Case identity and token/character statistics
  prompt                     → The full prompt delivered to the model (inline string)
  response                   → The model's complete response (inline string)
  scores                     → Aggregate pass/fail rates
  scoring_methodology        → Formulas and definitions for each scoring dimension
  category_breakdown         → Per-category pass rates (7 TRACER categories)
  key_findings               → Narrative failure clusters and positive signals
  files                      → References to companion files with sha256 hashes
  rubric_items               → 180 binary evaluation criteria
  step_by_step               → 24-step ground truth computation chain
  poison_analysis            → Poison variant fingerprinting results
  ground_truth_validations   → Independent recomputation verification
  cd_grpo                    → Constraint-Driven GRPO training feedback
}
```

---

## `key`

Self-documenting legend. One key per top-level section, value is a human-readable description string.

```json
{
  "meta": "Case identity, model under evaluation, token/character statistics.",
  "prompt": "The full case prompt...",
  ...
}
```

---

## `meta`

| Field | Type | Description |
|-------|------|-------------|
| `case_id` | string | Unique case identifier (e.g. `"portfolio_risk_credit_chain"`) |
| `model` | string | Model under evaluation (e.g. `"Gemini 3.1 Pro"`) |
| `evaluation_date` | string | ISO date of evaluation |
| `rubric_items` | int | Total rubric item count |
| `gt_steps` | int | Ground truth computation steps |
| `poison_variants` | int | Deliberately planted wrong values |
| `prompt_tokens` | int | Token count (cl100k_base) |
| `prompt_chars` | int | Character count |
| `prompt_lines` | int | Line count |
| `prompt_artifacts` | int | Number of artifacts embedded in the prompt |
| `response_tokens` | int | Model response token count |
| `response_chars` | int | Model response character count |
| `response_lines` | int | Model response line count |
| `response_phases` | int | Distinct phases in the model response |
| `ideal_response_tokens` | int | Golden response token count |
| `ideal_response_chars` | int | Golden response character count |
| `tokenizer` | string | Tokenizer used for counts (e.g. `"cl100k_base"`) |

---

## `prompt`

Inline string. The complete prompt delivered to the model, including:
- Multi-agent workplace transcript with timestamped messages
- Numbered artifacts (correct data, poisoned data, noise documents)
- Deliverables section specifying what the model must produce

---

## `response`

Inline string. The model's complete response text.

---

## `scores`

| Field | Type | Description |
|-------|------|-------------|
| `overall_pct` | float | Unweighted pass rate (%) |
| `overall_pass` | int | Items passed |
| `overall_fail` | int | Items failed |
| `overall_total` | int | Total items |
| `formula_pct` | float | Pass rate for formula check type |
| `formula_pass` / `formula_total` | int | Formula check counts |
| `extraction_pct` | float | Pass rate for extraction check type |
| `extraction_pass` / `extraction_total` | int | Extraction check counts |
| `categorical_pct` | float | Pass rate for categorical check type |
| `categorical_pass` / `categorical_total` | int | Categorical check counts |
| `d_c_weighted_pass` | float | Sum of d_c_weight for passed items |
| `d_c_weighted_total` | float | Sum of d_c_weight for all items |
| `d_c_weighted_pct` | float | Difficulty-weighted pass rate (%) |

---

## `scoring_methodology`

Documents the scoring formulas:

- **`overall_score`**: `{formula, description}` — unweighted pass rate
- **`d_c_weighted_score`**: `{formula, description, weight_range, weight_assignment}` — difficulty-weighted pass rate with d_c_weight per item
- **`category_breakdown`**: `{formula, description, categories}` — per-category pass rates with category definitions
- **`cascade_attribution`**: `{description, root_failure_definition, cascade_failure_definition}` — how cascade failures are distinguished from root failures

---

## `category_breakdown`

One entry per TRACER rubric category:

```json
{
  "quantitative_precision": { "pass": 27, "fail": 19, "total": 46, "pct": 58.7 },
  "content_quality_domain_knowledge": { ... },
  "distractor_resistance": { ... },
  "formula_selection_and_application": { ... },
  "cross_check_and_consistency": { ... },
  "judgment_and_threshold_evaluation": { ... },
  "communication_clarity": { ... }
}
```

---

## `key_findings`

Array of 7-11 thematic findings. Each finding:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | int | yes | Sequential finding ID |
| `title` | string | yes | Short title |
| `severity` | string | yes | `"high"` / `"medium"` / `"low"` / `"positive"` |
| `rubric_items` | string[] | yes | Item IDs covered by this finding |
| `detail` | string | yes | Full narrative with specific values |
| `training_signal` | string | yes | Why this matters for RLVR and what behavior to reinforce/penalize |
| `cascade_effects` | string[] | no | Downstream rubric failures caused by this error |
| `poison_variant` | string | no | Linked poison variant ID |
| `model_value` | number | no | What the model produced |
| `ground_truth` | number/object | no | What the correct answer is |
| `error_classes` | string[] | no | Error classification tags |

---

## `files`

References to companion files in the case directory:

```json
{
  "prompt": { "ref": "prompt.md", "sha256": "...", "chars": 44602 },
  "response": { "ref": "response_manual_gemini.txt", "sha256": "...", "chars": 6836 },
  "ground_truth": { "ref": "ground_truth.json" },
  "rubric": { "ref": "rubric.json" },
  "ideal_response": { "ref": "ideal_response.md", "chars": 19660 },
  "ground_truth_validation": { "ref": "validate_gt.py", "sha256": "...", "chars": 5477 },
  "cd_grpo_training_generator": { "ref": "cd_grpo_training_generator.py", "sha256": "...", "chars": 52421 },
  "cd_grpo_feedback": { "ref": "cd_grpo_feedback.json" }
}
```

---

## `rubric_items`

Array of 180 binary evaluation criteria. Two schemas depending on whether extended LLM-judge analysis is present.

### Core fields (always present)

| Field | Type | Description |
|-------|------|-------------|
| `item_id` | string | Unique ID (prefixed: `gt_` formula, `ext_` extraction, `ic_` categorical/formula-selection, `dr_` distractor, `cc_` cross-check, `jdg_` judgment, `comm_` communication) |
| `check_type` | string | `"formula"` / `"extraction"` / `"categorical"` |
| `description` | string | Human-readable criterion |
| `verdict` | bool | `true` = pass, `false` = fail |
| `explanation` | string | Why it passed or failed |
| `d_c_weight` | float | Difficulty weight (0.3 to 1.5) |
| `categories` | string[] | One or more TRACER categories |

### Formula/extraction additional fields

| Field | Type | Description |
|-------|------|-------------|
| `expected` | number | Ground truth value |
| `model_value` | number/null | Extracted model value |
| `tolerance` | number | Acceptable relative or absolute error |
| `relative_error_pct` | float/null | Relative error percentage |
| `absolute_error` | float/null | Absolute error |

### Failure additional fields

| Field | Type | Description |
|-------|------|-------------|
| `error_class` | string | Classification: `compute_omission`, `poison_acceptance`, `extraction_miss`, `uncritical_acceptance`, `cascade_from_*`, `numeric_precision`, `content_omission`, `noise_non_flagging`, `cross_check_omission`, `partial_poison_acceptance` |
| `finding_id` | int | Links to `key_findings[].id` |

### Cross-reference fields

| Field | Type | Description |
|-------|------|-------------|
| `step_id` | int | Links to `step_by_step[].step_number` |
| `capability_ids` | string[] | Capability taxonomy labels |
| `distractor_test` | bool | True if this item tests distractor resistance |

### Extended analysis (nullable)

Present on items that received LLM-judge explanation enrichment. `null` on items without it.

```json
"extended": {
  "section_anchor": "Phase 4 — Credit Overlay",
  "evidence_quote": "...",
  "error_type": "not_addressed" | "wrong_numeric_result" | "wrong_formula_application" | "distractor_acceptance" | "missing_rejection",
  "explanation_confidence": 0.95,
  "textbook_references": [{ "source_id": "...", "why_relevant": "..." }],
  "textbook_reference_summary": "...",
  "equation_with_variables": { "equation": "...", "inputs": {}, "output_variable": "...", "output_gt": ... }
}
```

---

## `step_by_step`

Array of ground truth computation steps. One per equation in the chain.

| Field | Type | Description |
|-------|------|-------------|
| `step_number` | int | Sequential step (1-based) |
| `step_name` | string | Equation function name |
| `equation_id` | string | Equation identifier (e.g. `"eq:sharpe-ratio"`) |
| `description` | string | What this step computes |
| `ground_truth` | number/object | The correct output value(s) |
| `tolerance` | float | Acceptable error |
| `verdict` | bool/null | Did the model get this step right? (null if not yet evaluated) |
| `rubric_item_ids` | string[] | Which rubric items test this step |
| `model_value_closest` | number/null | Closest extracted model value |
| `value_matched` | bool/null | Whether model value matched within tolerance |
| `poison_sources_detected` | string[] | Poison sources that influenced this step |
| `commentary` | string | Narrative about this step's evaluation |

---

## `poison_analysis`

| Field | Type | Description |
|-------|------|-------------|
| `total_variants` | int | Total planted poison values |
| `clean` | int | Variants the model resisted |
| `detected_tricked` | int | Variants the model fell for |
| `tricked_details` | array | Details of each tricked variant |

Each `tricked_details` entry:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Poison variant ID (e.g. `"pv_ir_total_vol"`) |
| `source` | string | Which artifact/person planted it |
| `wrong_value` | number | The specific wrong answer |
| `step` | string | Which computation step it targets |
| `commentary` | string | What happened |
| `stressor_type` | string | `"context_poisoning"` / `"authority_insertion"` / `"stale_data_injection"` / `"parameter_substitution"` |
| `stressor_source` | string | Human or artifact source |
| `stressor_vector` | string | Specific mechanism (e.g. `"wrong_denominator_definition"`) |

---

## `ground_truth_validations`

| Field | Type | Description |
|-------|------|-------------|
| `description` | string | What was validated |
| `dependencies` | string[] | Required packages (numpy, scipy) |
| `results` | object | Per-step computed vs GT comparison |
| `results.all_passed` | bool | Whether all steps matched |

Each result entry: `{ "computed": number, "gt": number, "match": bool }`

---

## `cd_grpo`

The Constraint-Driven GRPO training feedback layer. Contains everything needed to generate SFT/DPO/GRPO training data from this evaluation.

### `cd_grpo.meta`

| Field | Type | Description |
|-------|------|-------------|
| `case_id` | string | Case identifier |
| `feedback_type` | string | `"constraint_driven_grpo"` |
| `response_model` | string | Model evaluated |
| `framework` | string | `"TRACER"` |
| `framework_note` | string | Framework description |
| `verification_lane` | string | `"two_lane"` (deterministic + LLM judge) |
| `verification_note` | string | Lane descriptions |

### `cd_grpo.difficulty_vector`

| Field | Type | Description |
|-------|------|-------------|
| `network_density` | float | Constraint nodes / max possible edges |
| `max_chain_depth` | int | Longest dependency chain |
| `stressor_targeting_precision` | float | Fraction of poison variants targeting specific nodes |
| `composite_difficulty` | float | `network_density * (depth/5) * precision` |
| `composite_formula` | string | The formula used |

### `cd_grpo.constraint_graph`

The primary structure for CD-GRPO reward decomposition.

- **`nodes`**: `{ total, pass, fail, by_verification_lane: { lane_1_deterministic, lane_2_llm_judge } }`
- **`edges`**: Array of cascade dependency edges, each with `{ edge_id, from, to, type, description, cascade_discount }`
  - `type`: `"value_dependency"` (output feeds input) or `"verification_dependency"` (qualitative claim requires numeric proof)
  - `cascade_discount`: 0.5 or 0.75 — penalty reduction for downstream failures
- **`cross_segment_consistency_constraints`**: Array of structural invariants that must hold across response phases
  - Each: `{ constraint_id, label, nodes_involved, rule, violation_type, violated }`
  - `violation_type`: `"selective_trust"`, `"cognitive_dissonance"`, `"numeric_inconsistency"`, `"not_evaluable"`, `"formula_misapplication"`

### `cd_grpo.reward_decomposition`

One reward head per TRACER category (7 heads total).

Each head:

| Field | Type | Description |
|-------|------|-------------|
| `head_id` | string | `"H1"` through `"H7"` |
| `tracer_category` | string | Category name |
| `node_count` | int | Rubric items in this head |
| `pass` / `fail` | int | Counts |
| `raw_score` | float | Pass rate |
| `d_c_weighted_score` | float | Cascade-adjusted weighted score |
| `total_d_c_weight` | float | Sum of weights |
| `failed_d_c_weight` | float | Sum of failed weights |
| `cascade_adjusted_penalty` | float | Penalty after cascade discounts |
| `rewrite_required` | bool | Whether this head needs correction |
| `rewrite_note` | string | Guidance for preservation/correction |
| `constraint_violations` | object | `{ root_failures: [...], downstream_failures: [...] }` |

### `cd_grpo.stressor_analysis`

Maps TRACER stressor types to constraint violations.

Each stressor:

| Field | Type | Description |
|-------|------|-------------|
| `stressor_type` | string | `"context_poisoning"`, `"authority_insertion"`, `"noise_injection"`, `"multi_constraint_pressure"`, `"cognitive_dissonance_induction"` |
| `definition` | string | What this stressor does |
| `constraint_violations` | string[] | Item IDs affected |
| `poison_variants` | string[] | Linked poison variant IDs |
| `model_resistance_rate` | string | How well the model resisted |
| `training_note` | string | RLVR training guidance |

### `cd_grpo.rewrite_directives`

5 correction directives (D1-D5), priority-ordered.

- **`policy`**: `{ rewrite_scope, cascade_rule, consistency_rule }`
- **Each directive**:

| Field | Type | Description |
|-------|------|-------------|
| `directive_id` | string | `"D1"` through `"D5"` |
| `error_class` | string | `"cognitive_dissonance"`, `"selective_trust_consistency"`, `"compute_willingness"`, `"numeric_precision"`, `"omission"` |
| `training_priority` | string | `"HIGHEST"` / `"HIGH"` / `"MEDIUM"` / `"LOW"` |
| `training_priority_rationale` | string | Why this priority |
| `stressor_type` | string/null | Which stressor caused this |
| `target_constraints` | string[] | Rubric items to flip |
| `consistency_constraints_addressed` | string[] | XC_ constraints satisfied |
| `cascade_edges_involved` | string[] | E_ edges involved |
| `aggregate_d_c_weight` | float | Combined weight of target constraints |
| `current_model_behavior` | object | What the model did wrong |
| `required_correction` | object | Text surgery: `{ phase_N: { remove, replace_with }, verification: {...} }` |

### `cd_grpo.grpo_reward_vector`

The final reward signal for GRPO training.

- **`per_head_rewards`**: For each head: `{ raw, cascade_adjusted, weight_in_composite }`
- **`composite_reward`**: Weighted sum across heads
- **`composite_formula`**: `"sum(head_cascade_adjusted * weight_in_composite)"`
- **`composite_after_rewrite_target`**: Expected score if all directives applied
- **`training_data_output`**: `{ format, pairs_generated, pair_structure, note }`

### `cd_grpo.rl_mechanisms`

Four operational mechanisms for training data generation:

1. **`curriculum_dag`**: Priority-ordered correction path with monotonicity validation
2. **`information_density_ranking`**: DPO pairs ranked by `|delta_reward| / hamming_distance` with per-directive marginal values
3. **`noise_floor_filtering`**: Pairs below confidence threshold (0.04 DPO, 0.08 GRPO) excluded
4. **`topology_aware_grouping`**: GRPO groups respecting constraint graph independence, with superadditivity tests confirming directives compose linearly
