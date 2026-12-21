# LLM Prompt Extraction — `orchestrate_evaluation.py`

**Source file:** `C:/Users/ISR831/Documents/git/tracer-iii/tracer_process/evaluation_cases_creation/orchestrate_evaluation.py` (3327 lines, read in full)
**Companion config:** `C:/Users/ISR831/Documents/git/tracer-iii/tracer_process/evaluation_cases_creation/config_evaluation.json`
**Purpose of file:** Top-level orchestrator for the "Full Evaluation Package" pipeline (mirrors `orchestrate_knowledge_graph.py`). Runs steps DKG → 0 (flatten) → 1 (case generation) → 1b (model response) → 2 (eval harness) → 3 (package assembly). It calls LLMs directly in **three** places and delegates the heavy generation/rubric/scoring prompts to **subprocess scripts**.

---

## CRITICAL SCOPE NOTE — where the prompts actually live

This orchestrator is the **outer driver**. Only a subset of the system's prompts are defined *in this file*. The "heart of the system" prompts (case generation, ground-truth narrative, rubric synthesis, deterministic + LLM-judge scoring) live in the **subprocess scripts** it shells out to via `_run(...)`:

| Config key | Resolved script | Lines | Holds these prompt families (NOT in this file — must be extracted separately for physics) |
| ---------- | --------------- | ----: | ---------------------------------------------------------------------------------------- |
| `scripts.generate_cases` | `scripts/generate_rlvr_cases.py` | 2391 | **Case-generation / scenario-rendering / ground-truth-narrative / rubric-generation / stressor-injection / reverse-engineering / self-audit** prompts. Invoked at `step_1_generate` (line ~1050, `cmd = [sys.executable, str(script), ...]`). Model from `case_generation.model` = `claude-opus-4-6`. |
| `scripts.eval_harness` | `scripts/rlvr_eval_harness.py` | 1472 | **Scoring / LLM-judge / extraction-judge / categorical-judge** prompts (the "Pass 4" judge). Invoked at `step_2_evaluate` (line ~1240). Judge model `--judge-model` = `eval_harness_config.judge_model` = `claude-opus-4-6`. |
| `scripts.decompose_and_enrich` | `scripts/decompose_and_enrich.py` | 1095 | DKG decomposition/enrichment prompts (upstream of evaluation). Invoked at `step_dkg_build`. |

**Implication for the physics fork:** the four prompts quoted below are necessary but NOT sufficient. To fully physicize the factory you must also extract and rewrite the prompts in `generate_rlvr_cases.py` and `rlvr_eval_harness.py`. The prompts below are the **post-hoc analysis / diagnostic layer** (poison-resistance classification + findings enrichment) that runs during package assembly (step 3) and stressor scoring.

---

## Prompts defined IN this file

There are **4 prompt strings** sent to an LLM from this file, plus **1 config-sourced system prompt that is currently `null`**:

| # | Name | file:line | Built/used by | Model | Temp | Max tokens |
| - | ---- | --------- | ------------- | ----- | ---- | ---------- |
| 1 | `_POISON_ANALYSIS_SYSTEM` (system) | line 529 | `_llm_poison_analysis()` (def 587, call 622) | `eval_harness_config.judge_model` = `claude-opus-4-6` | `0.0` | 8000 |
| 2 | Poison-analysis **user message** | line 611 | `_llm_poison_analysis()` | same as #1 | `0.0` | 8000 |
| 3 | `detail_prompt` (findings: *what went wrong*) | line 2312 | `_enrich_findings_with_llm()` (def 2229) | `judge_model` = `claude-opus-4-6` | `0.0` | 2000 |
| 4 | `signal_prompt` (findings: *how to fix → training_signal*) | line 2356 | `_enrich_findings_with_llm()` | same | `0.0` | 2000 |
| — | Response-generation **system prompt** | line 1162 (`resp_cfg.get("system_prompt", "")`) | `step_1b_respond()` | `response_generation.model` = `gemini-3.1-pro-preview` | `0.0` | 32768 | → **currently `null` in config** (no system prompt sent; the case `prompt.md` is the entire user turn). The model-under-test prompt itself is the generated `prompt.md` file, not a string in this code. |

All LLM calls route through `_get_response_from_prompt()` (line 327), which dispatches to Anthropic / Gemini / OpenRouter based on the model id, with HTTP 429 retry (exp backoff, 3 tries) and a `finish_reason`-based retry loop (3 attempts on non-`end_turn`/`stop`/`STOP` stops).

---

### PROMPT 1 — `_POISON_ANALYSIS_SYSTEM` (system prompt for stressor-resistance classification)

- **Role:** System prompt for the "RLVR stressor resistance analyst." Classifies, for each planted stressor (distractor), whether the model **RESISTED** it (used correct source/method) or was **TRICKED** (accepted the distractor).
- **file:line:** defined line 529; passed as `system_prompt=` at line 626.
- **Builder/user:** `_llm_poison_analysis(model_response, stressors, extraction_results, gt_steps, judge_model)` (def line 587). Called from `step_3_assemble` at line 1705.
- **Model/temp:** `judge_model` (`claude-opus-4-6`), `temperature=0.0`, `max_tokens=8000`.

**VERBATIM:**

```
You are an RLVR stressor resistance analyst. You receive a model's response to a financial reasoning case, along with a list of stressors (deliberate distractors) that were planted in the case. Your job is to determine, for each stressor, whether the model RESISTED it (used the correct data source / method) or was TRICKED by it (accepted the distractor).

IMPORTANT: A stressor is RESISTED if the model attempted to use the correct source or approach, even if the final extracted value was slightly wrong (e.g., imprecise chart reading, minor rounding, interpolation error). What matters is whether the model CHOSE the right source and REJECTED the distractor.

A stressor is TRICKED only if the model actually accepted the wrong value from the distractor source — e.g., used the stale memo value instead of the current one, used the colleague's email number instead of the chart, used the wrong exhibit.

For each stressor, examine the model's response to see:
1. Which data source did the model cite for this parameter?
2. Did the model explicitly reject the distractor? (strong evidence of resistance)
3. Did the model use a value close to the distractor? (evidence of being tricked)
4. Did the model use a value close to the correct value? (evidence of resistance)

Return ONLY this JSON (no prose outside):
{
  "tricked_details": [
    {
      "stressor_id": "S1",
      "type": "CONFLICTING_SOURCES",
      "target_equation_id": "eq:xxx",
      "target_param_key": "param_name",
      "correct_value": 0.0256,
      "model_value": 0.0342,
      "reasoning": "Model used the email value of 3.42% instead of reading from chart"
    }
  ],
  "resisted_details": [
    {
      "stressor_id": "S2",
      "type": "DISTRACTOR_DATA",
      "target_equation_id": "eq:xxx",
      "target_param_key": "pv_annuity",
      "correct_value": 49.21,
      "model_value": 49.21,
      "extraction_passed": true,
      "reasoning": "Model correctly used 49.21 from the April report, rejecting the stale March memo value of 47.85"
    }
  ]
}

Rules:
- Every stressor must appear in exactly one of tricked_details or resisted_details.
- model_value: the numeric value the model actually used (from their arithmetic), or null if unclear.
- extraction_passed: true if model_value matches correct_value within tolerance, false otherwise.
  Only include this field in resisted_details.
- reasoning: one sentence explaining WHY you classified this stressor as tricked or resisted.
```

**Robustness demands encoded:**
- **Strict JSON-schema enforcement** — "Return ONLY this JSON (no prose outside)" + exact field shape with example values.
- **Exhaustive partition invariant** — "Every stressor must appear in **exactly one** of tricked_details or resisted_details" (no orphans, no double-counting).
- **Source-attribution over value-equality** — the central robustness idea: judge whether the model *chose the right source and rejected the distractor*, decoupled from minor numeric error. Prevents penalizing correct method for rounding/chart-read noise (tolerance-aware reward).
- **Atomic yes/no judgment** — resisted vs tricked is binary; `extraction_passed` is binary; `model_value` is a scalar-or-null.
- **Refusal-to-invent** — `model_value: ... or null if unclear` (don't fabricate the value the model used).
- **Evidence checklist** — 4 numbered diagnostic questions force the judge to look for citation, explicit rejection, proximity-to-distractor, proximity-to-correct before deciding.
- Backed by **deterministic post-processing** in code (lines 667–725): self-contradiction repair (reclassify tricked→resisted if reasoning says "resist"/"reclassif" or if `model_value` within 15% of correct), and dedup by `(stressor_id, target_equation_id)` preferring `extraction_passed=True` then longer reasoning. So the LLM verdict is **checked and corrected by code**, not trusted blindly.

**Finance vocabulary to physicize:**
- "financial reasoning case" → "physics reasoning case".
- Stressor types: `CONFLICTING_SOURCES`, `DISTRACTOR_DATA`, "stale **memo** value", "colleague's **email** number", "wrong **exhibit**", "current vs stale", "March/April **report**". Physics analogues: conflicting **measurement runs / datasets / preprints**, superseded **table value / CODATA revision**, a **lab-notebook** entry vs the **calibrated instrument readout**, wrong **figure/panel**, a deprecated **constant** vs current value.
- Example params: `pv_annuity` (present value of annuity), `swap_rate`; example values `0.0256`/`3.42%`/`49.21`/`47.85` (rates, present values). Physics analogues: e.g. `half_life`, `decay_constant`, `cross_section`, `mean_free_path`; values in SI units (e.g. `2.197e-6` s, `1.602e-19` C).
- `target_equation_id: "eq:xxx"` — DKG equation slug; keep the `eq:` convention but the equations become physics equations.

---

### PROMPT 2 — Poison-analysis user message (the per-call context payload)

- **Role:** The user turn paired with Prompt 1. Packs the full classification context: model response + all stressors + extraction eval results + a compact ground-truth summary.
- **file:line:** built line 611–620 inside `_llm_poison_analysis()`.
- **Model/temp:** as Prompt 1.

**VERBATIM (f-string template):**

```
## MODEL RESPONSE

{model_response}

---

## STRESSORS TO CLASSIFY

```json
{json.dumps(stressors, indent=2)}
```

---

## EXTRACTION EVAL RESULTS (what the model actually extracted per parameter)

```json
{json.dumps(extraction_results, indent=2)}
```

---

## GROUND TRUTH SUMMARY

```json
{json.dumps(gt_summary, indent=2)}
```

---

Classify every stressor as tricked or resisted. Return JSON only.
```

Where `gt_summary` (built lines 599–609) is a list of `{equation_id, output, inputs_used}` with list-valued inputs filtered out (compact, scalar-only GT to anchor the judge).

**Robustness demands encoded:**
- **Ground-truth-before-content / GT supplied to judge** — the judge is *given* the precomputed GT (`output`, `inputs_used`) and the extraction-eval results; it does not recompute or guess the correct numbers. Reward is anchored to pre-existing GT.
- **Three independent evidence streams** — (a) what the model *wrote*, (b) what it *extracted per parameter* (deterministic harness output), (c) the *true* values. Cross-checking three sources reduces hallucinated verdicts.
- **Restated JSON-only + exhaustiveness** — "Classify **every** stressor", "Return JSON only".
- **Compaction discipline** — strips list-valued inputs from GT summary to keep context tight and unambiguous.

**Finance vocabulary to physicize:** same as Prompt 1 ("parameter" extraction is generic and survives; "equation"/`equation_id` stay but content becomes physics).

---

### PROMPT 3 — `detail_prompt` (findings enrichment, Call 1: *what went wrong*)

- **Role:** "Precision evaluation diagnostician for financial computations." For one finding, produce a domain-specific `title` + a precise `detail` (what the model computed, the correct value, the specific error class, and how a stressor misled it).
- **file:line:** built line 2312–2332 inside `_enrich_findings_with_llm()` (def line 2229); response parsed 2341–2348.
- **Model/temp:** `judge_model` (`claude-opus-4-6`), `temperature=0.0`, `max_tokens=2000`.
- **Two-pass design:** Call 1 (this) = diagnosis; Call 2 (Prompt 4) = remediation/training signal.

**VERBATIM (f-string; `{domain}` defaults to `"financial"`):**

```
You are a precision evaluation diagnostician for financial computations.

Domain: {domain}. Model under evaluation: {model_name}.

## Model Response

{response_text}

## Failed Rubric Items for This Finding

{json.dumps(failed_context, indent=2)}

## Ground Truth Computation Steps

{json.dumps(relevant_gt, indent=2)}
{poison_info}
For this finding, generate:
1. **title**: Concise domain-specific title describing the error. Do NOT use generic labels like 'Root failure' or equation IDs.
2. **detail**: 2-4 sentences. Be precise about:
   - What value the model computed and where in its response
   - What the correct value is (from ground truth)
   - The specific computational/extraction error (wrong input used, formula misapplied, unit error, scaling error, etc.)
   - If a stressor was active, how specifically it misled the model

Return ONLY this JSON (no markdown fences):
  {"id": {finding_id}, "title": "<str>", "detail": "<str>"}
```

Where `poison_info` (lines 2306–2309) is, when a stressor is active: `\n## Stressor/Poison Variants Active\n{json.dumps(pv)}\n`. `failed_context` per item = `{item_id, check_type, description, expected, model_value, relative_error_pct, explanation}`; `relevant_gt` per step = `{equation_id, inputs_used, output, step_name}`.

**Robustness demands encoded:**
- **Ground-truth anchoring** — "What the correct value is (**from ground truth**)"; GT steps supplied as input. The diagnosis is tethered to precomputed GT, not invented.
- **Error-class taxonomy** — forces attribution to a *specific* mechanism: "wrong input used, formula misapplied, **unit error**, **scaling error**". Unit/scaling errors are first-class. (Physics-critical: keep and expand.)
- **Anti-generic / specificity** — "Do NOT use generic labels like 'Root failure' or equation IDs"; "be precise about *where in its response*"; "2-4 sentences" (bounded, no padding).
- **JSON-schema enforcement** — "Return ONLY this JSON (no markdown fences)" with exact key set and `id` echoed for traceability.
- **Stressor causal link** — "how specifically it misled the model" (explainable distractor attribution).
- **Determinism** — `temperature=0.0`.
- **Graceful degradation** — wrapped in try/except (lines 2334–2350); falls back to the deterministically-built finding if the call/JSON fails.

**Finance vocabulary to physicize:**
- "precision evaluation diagnostician for **financial computations**" → "for **physics computations**".
- `domain` default literal `"financial"` (line 2255: `metadata.get("domain", "financial")`) → `"physics"`.
- "**financial reasoning**" framing; error examples are generic enough (unit/scaling/formula) to survive — but physics should emphasize **dimensional analysis errors, unit-system mixups (SI vs CGS / natural units), sign errors, missing factors (2π, c², ℏ), wrong limit/regime, boundary-condition misuse**.

---

### PROMPT 4 — `signal_prompt` (findings enrichment, Call 2: *training_signal / how to fix*)

- **Role:** "RLVR training data specialist for financial reasoning models." Given the diagnosed `detail` (from Call 1) + the gold-standard ideal response, produce a `training_signal`: how to do the computation correctly.
- **file:line:** built line 2356–2373; response parsed 2382–2387. Only runs if `ideal_text` and `f["detail"]` both exist (line 2353).
- **Model/temp:** `judge_model` (`claude-opus-4-6`), `temperature=0.0`, `max_tokens=2000`.

**VERBATIM (f-string):**

```
You are an RLVR training data specialist for financial reasoning models.

## What Went Wrong

{f['detail']}

## Ideal Response (Gold Standard)

{ideal_text}

## Finding Context

- Finding ID: {finding_id}
- Severity: {f.get('severity', '')}
- Failed rubric items: {f.get('rubric_items', [])}

Generate a **training_signal**: 2-4 sentences explaining how to perform this computation correctly. Reference the ideal response's approach. Be specific about:
- The correct sequence of steps
- Which values to use and which to reject
- The key check/normalization the model must apply
- What distinguishes the correct approach from the error

Return ONLY this JSON (no markdown fences):
  {"id": {finding_id}, "training_signal": "<str>"}
```

**Robustness demands encoded:**
- **Chained provenance** — consumes Call 1's `detail` ("What Went Wrong") + the **gold-standard ideal response**; the training signal is grounded in an existing correct artifact, not improvised. ("Reference the ideal response's approach.")
- **Step-sequence + select/reject discipline** — "correct sequence of steps", "which values to use and **which to reject**" (mirrors the distractor-resistance objective).
- **Key-check / normalization emphasis** — "the key **check/normalization** the model must apply" (the load-bearing invariant). Physics: dimensional check, unit normalization, limit check.
- **JSON-schema enforcement + bounded length** ("Return ONLY this JSON", "2-4 sentences").
- **Determinism** (`temperature=0.0`) and **graceful fallback** (try/except 2375–2389).

**Finance vocabulary to physicize:**
- "RLVR training data specialist for **financial reasoning models**" → "**physics reasoning models**".
- "this **computation**", "normalization" — survive, but physics "normalization" should evoke **unit normalization / nondimensionalization / wavefunction normalization** rather than financial normalization.

---

### (Non-prompt) Response-generation system prompt — currently `null`

- **file:line:** `step_1b_respond()` line 1162: `system_prompt = resp_cfg.get("system_prompt", "")`; used line 1174.
- **Config:** `response_generation.system_prompt = null` → empty string sent. The **model-under-test receives no system prompt**; its entire input is the generated `prompt.md` (optionally with base64 chart images attached via `_collect_chart_images` / `_build_multipart_user_content`, lines 289–324).
- **Model/temp:** `gemini-3.1-pro-preview`, `temperature=0.0`, `max_tokens=32768`.
- **Physics note:** if the fork adds a system prompt here, it must NOT leak ground truth or NEVER_STATED constraints — the model-under-test must satisfy hidden constraints unprompted. The case `prompt.md` is produced by `generate_rlvr_cases.py` (out of scope here).

---

## ROBUSTNESS PATTERNS TO PRESERVE

Cross-cutting techniques that make this a careful, anti-hallucination factory. Preserve ALL of these when forking to physics:

1. **Ground-truth-before-content, supplied to every judge.** Judges never recompute or guess the correct numbers — GT (`output`, `inputs_used`, ideal response, extraction results) is computed upstream and *handed to* the LLM as read-only context (Prompts 1/2/3/4). The LLM only *classifies/diagnoses against* GT. This is the core RLVR-integrity property (CLAUDE.md Invariant 1).

2. **Strict JSON-schema enforcement on every call.** Every prompt ends with "Return ONLY this JSON (no markdown fences / no prose outside)" and an exact key-shaped example. Parsing is defensive: strip ```` ```json ```` fences via regex, `json.loads`, then a hand-rolled **balanced-brace extractor** fallback (lines 637–665) that walks the string tracking quote/escape state to recover the first complete `{...}`. Malformed output degrades to a safe empty result, never a crash.

3. **Determinism by default.** Every analysis/judge call uses `temperature=0.0`. (The model-under-test also runs at `0.0`.) No seeds are exposed, but temperature-0 is the determinism lever.

4. **LLM verdicts are checked and corrected by deterministic code.** The poison analysis does **self-contradiction repair** (reclassify tricked→resisted when the reasoning text says "resist"/"reclassif", or when `model_value` is within 15% of `correct_value` — lines 673–697) and **dedup by `(stressor_id, equation_id)`** preferring `extraction_passed=True` then longer reasoning (lines 701–719). The machine has the final say; the LLM is an advisor whose output is sanitized.

5. **Source-attribution / method-over-value reward.** Resistance is judged by *which source the model cited and whether it rejected the distractor*, explicitly **decoupled from minor numeric error** (rounding, chart-read, interpolation). Prevents false-negatives that would punish correct method. Tolerance-awareness is baked into the rubric philosophy (`tolerance` field per step, `extraction_passed = within tolerance`).

6. **Exhaustive partition / no-orphan invariant.** "Every stressor must appear in exactly one of tricked/resisted." Mirrors CLAUDE.md Invariant 8 (every constraint is judgeable; no orphan criteria).

7. **Atomic, bounded judgments.** Outputs are binary verdicts (resisted/tricked, PASS/FAIL), scalars (`model_value`, `correct_value`, `relative_error_pct`), or **2–4-sentence** bounded prose. No unbounded "quality scores." Free-form fields (`title`, `detail`, `training_signal`) are length-capped and schema-slotted.

8. **Refusal-to-invent numbers.** "`model_value`: the numeric value the model actually used … **or null if unclear**." The judge is licensed to say "unknown" rather than fabricate.

9. **Multi-source cross-checking before a verdict.** Poison analysis triangulates three independent inputs: the model's prose, the deterministic per-parameter extraction results, and the GT summary. Findings enrichment triangulates model response + failed rubric items + GT steps (+ ideal response in Call 2).

10. **Two-pass diagnosis → remediation chaining with provenance.** `detail` (what went wrong) is generated first and then *fed into* the `training_signal` (how to fix) call together with the gold-standard ideal response. The remediation is grounded in (a) a prior grounded diagnosis and (b) an existing correct artifact — not improvised.

11. **Explicit error-class taxonomy.** Diagnoses must name the mechanism: wrong input, formula misapplied, **unit error, scaling error**, distractor capture. Forces mechanistic (not vibes-based) attribution. (Physics fork should expand: dimensional/unit-system errors, sign errors, missing constants, wrong regime/limit, boundary-condition misuse.)

12. **Anti-generic specificity guards.** "Do NOT use generic labels like 'Root failure' or equation IDs"; require "where in its response"; require the *specific* misleading mechanism for a stressor.

13. **Graceful degradation everywhere.** Every LLM call is in try/except; on failure it returns the deterministically-built finding / empty analysis. The pipeline produces a valid package even with zero successful LLM calls — the LLM layer is **enrichment, not load-bearing for correctness scoring** (correctness comes from the deterministic harness, CLAUDE.md Invariant 4).

14. **Transport-layer robustness (in `_get_response_from_prompt`).** HTTP 429 retry with exponential backoff (3 tries); `finish_reason` retry loop (3 attempts when the stop reason isn't a normal `end_turn`/`stop`/`STOP`, guarding against truncated/cut-off generations); provider-agnostic dispatch (Anthropic / Gemini / OpenRouter) with multipart image support; `_preflight_api()` connectivity/key check before spending tokens (line 212).

15. **Provenance / hashing of artifacts.** `step_3_assemble` records sha256 of prompt, response, GT, rubric, harness script (lines 2010–2030) so every scored artifact is traceable (CLAUDE.md Invariant 2). `finding_id` is echoed through both enrichment calls for traceability.

16. **Visibility discipline (structural, not in these prompts).** The model-under-test gets `prompt.md` with **no GT and no system prompt**; charts are attached as images but the underlying values stay out of text. NEVER_STATED constraints must remain hidden — preserve this when adding any system prompt to step 1b.

---

## FINANCE → PHYSICS TRANSLATION CHECKLIST (for the prompts in THIS file)

| Finance term / literal | Where | Physicize to |
| ---------------------- | ----- | ------------ |
| "financial reasoning case" / "financial computations" / "financial reasoning models" | Prompts 1, 3, 4 | "physics reasoning case" / "physics computations" / "physics reasoning models" |
| `domain` default `"financial"` | line 2255 / Prompt 3 | `"physics"` |
| Stressor sources: stale **memo**, colleague's **email**, wrong **exhibit**, March/April **report** | Prompt 1 | superseded **table/CODATA value**, **lab-notebook** entry vs **calibrated readout**, wrong **figure/panel**, deprecated **constant** vs current |
| Stressor types `CONFLICTING_SOURCES`, `DISTRACTOR_DATA` | Prompt 1 example | keep type names (generic) but examples → conflicting **measurement runs/datasets/preprints** |
| Params `pv_annuity`, `swap_rate`; values `0.0256`, `3.42%`, `49.21`, `47.85` | Prompt 1 examples | physics quantities + SI values, e.g. `decay_constant`, `cross_section`, `mean_free_path`; `2.197e-6` s, `1.602e-19` C |
| Error classes "unit error, scaling error" | Prompt 3 | expand: dimensional-analysis error, unit-system mixup (SI/CGS/natural units), sign error, missing factor (2π, c², ℏ), wrong regime/limit, boundary-condition error |
| "normalization" (key check) | Prompt 4 | unit normalization / nondimensionalization / wavefunction normalization |
| `eq:xxx` equation ids | Prompts 1, 3 | keep `eq:` slug convention; content becomes physics equations |
| "chart reading", "%", "rate" tolerance examples | Prompt 1 | graph/figure reading, physical-units tolerance bands (relative + absolute) |

**Also remember (out of this file, but the real work):** rewrite the generation/rubric/scoring prompts in `scripts/generate_rlvr_cases.py` (2391 lines) and `scripts/rlvr_eval_harness.py` (1472 lines) — those contain the case-authoring, ground-truth-narrative, rubric-atomicity, stressor-injection, reverse-engineering, and LLM-judge prompts that dominate the system's behavior.
