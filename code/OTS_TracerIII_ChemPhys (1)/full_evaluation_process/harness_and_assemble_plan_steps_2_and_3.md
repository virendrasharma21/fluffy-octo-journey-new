# Plan: Context-Aware Evaluation — Step 2 Serves Step 3

## Context

Step 3 (`step_3_assemble`) builds `full_evaluation_package.json` and expects per-rubric-item fields from the eval report:
- `model_value` — the actual value the model computed for this item
- `relative_error_pct` — how far off the model was
- `absolute_error` — raw difference
- `explanation` — why it passed or failed
- `verdict` / `pass` — binary result

**Problem 1:** The harness output nests items under `passes[].items[]`, but step 3 reads `eval_report["results"]` or `eval_report["items"]` — a flat list at root level. So `eval_results` is empty today.

**Problem 2:** The harness `ItemResult` only has `result` (PASS/FAIL) and `detail`. No `model_value`, `relative_error_pct`, `absolute_error`, or `explanation`. The blind `numeric_match` can't produce these — it doesn't know which number the model computed for a given rubric item.

**Problem 3:** Without real `model_value`, poison analysis in step 3 can't detect whether the model was tricked.

## Changes

### File 1: `scripts/rlvr_eval_harness.py`

#### A. Extend `ItemResult` with new fields (line ~74)

```python
model_value: float | str | None = None
relative_error_pct: float = 0.0
absolute_error: float = 0.0
explanation: str = ""
```

#### B. Replace `pass1_formula` — remove blind `numeric_match`

Remove the current `numeric_match` / `extract_numbers` approach entirely. Replace with LLM-based context-aware extraction.

**One rubric item per LLM call** for maximum accuracy. For each formula rubric item with numeric expected value:

1. Send the LLM:
   - The full model response (not truncated)
   - The rubric item: description, equation_id, expected value, tolerance
   - The `inputs_used` from GT for that equation (so the LLM can distinguish inputs from computed outputs)
2. The LLM must:
   - Find the section where the model addresses that equation/step
   - Extract the model's actual computed value for that step
   - Explain where it found it and whether it matches expected
3. LLM returns:
   ```json
   {
     "item_id": "gt_001",
     "model_value": 5.48,
     "found_in_context": "quote showing where the value appears",
     "result": "PASS|FAIL",
     "reasoning": "explanation"
   }
   ```
4. The function computes `relative_error_pct` and `absolute_error` from `model_value` vs `expected`
5. Populates `model_value`, `relative_error_pct`, `absolute_error`, `explanation` on `ItemResult`

Boolean formula items: still deferred to Pass 4 (LLM judge) as before.

Uses the same `judge_model` from config (`--judge-model` CLI arg, default from `eval_harness_config.judge_model`) — currently `claude-opus-4-6`. No separate model config.

**No skip flags.** Remove `--skip-llm-judge` entirely. The LLM-based approach is the only path — both for formula extraction (Pass 1) and LLM judge (Pass 4).

#### C. Update `build_full_report` (line ~769)

Add a top-level `"results"` key — a single list of all items across all passes, with the fields step 3 expects:

```python
report["results"] = [
    {
        "item_id": i.item_id,
        "equation_id": i.equation_id,
        "check_type": i.check_type,
        "pass": i.result == "PASS",
        "verdict": i.result,
        "model_value": i.model_value,
        "extracted": i.model_value,
        "relative_error_pct": i.relative_error_pct,
        "absolute_error": i.absolute_error,
        "explanation": i.explanation,
        "reasoning": i.explanation,
        "d_c_weight": i.d_c_weight,
        "categories": i.categories,
    }
    for p in passes for i in p.items
]
```

#### D. Remove `numeric_match` and `extract_numbers` functions

These are the source of the false-positive problem. Delete them. Any other pass that uses them (Pass 2 extraction, Pass 5 structural) needs to be checked — if they call `numeric_match`, switch them to use the LLM-extracted `model_value` or remove the blind matching there too.

### File 2: `tracer_process/evaluation_cases_creation/orchestrate_evaluation.py`

Remove the `skip_llm_judge` passthrough (lines 972-973). The harness no longer accepts that flag.

## Files to Modify

| File | What |
|------|------|
| `scripts/rlvr_eval_harness.py` | Replace pass1_formula, extend ItemResult, update build_full_report, remove numeric_match, remove --skip-llm-judge |
| `tracer_process/evaluation_cases_creation/orchestrate_evaluation.py` | Remove skip_llm_judge passthrough |

## Verification

1. Run harness on existing case, check `eval_report.json` has `results` array with `model_value` populated per item
2. Run full pipeline (step 1 → 2 → 3), verify `full_evaluation_package.json` has real values in `rubric_items[].model_value` and meaningful `poison_analysis`
3. Check the `1.3556e-59` case: `model_value` should be whatever the model actually computed (e.g. `5.48`), not a false match against `0.0`