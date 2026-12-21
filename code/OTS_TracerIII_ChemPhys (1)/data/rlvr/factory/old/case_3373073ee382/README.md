# RLVR Test Case: 3373073ee382

## What's in this folder

| File | Purpose | Who sees it |
|------|---------|-------------|
| `prompt.md` | What the model receives | Model |
| `exhibits/` | Synthetic financial documents embedded in prompt | Model |
| `ideal_response.md` | Gold-standard step-by-step answer | Trainer only |
| `ground_truth.json` | Per-step numeric GT values | Evaluator only |
| `rubric.json` | 317 binary evaluation checks | Evaluator only |
| `hidden_constraints.md` | Never-stated obligations | Evaluator only |
| `eval_harness.py` | Executable evaluation script | Evaluator |
| `case_metadata.json` | World state, intent, traps | Auditor only |
| `case_breakdown.md` | Full human-readable analysis | Developer |

## How to evaluate a model response

1. Send `prompt.md` to the model being tested
2. Save the model's response to `response.txt`
3. Run the evaluation harness:

```bash
cd data/rlvr/factory/case_3373073ee382/
python eval_harness.py --response response.txt --verbose
```

## Case summary

- **22 equation steps** in a deep chain
- **317 rubric items** (98 formula, 87 extraction, 47 LLM judge, 85 categorical)
- **Hidden constraints** the model must satisfy without being told
- **6 exhibits** with embedded values and noise distractors
- **Adversarial traps** designed by the examiner agent

## Information compartmentalization

- The model sees ONLY `prompt.md` (which includes exhibits)
- The model NEVER sees ground truth values, rubric, hidden constraints, or ideal response
- The evaluator sees everything EXCEPT the model's internal state
