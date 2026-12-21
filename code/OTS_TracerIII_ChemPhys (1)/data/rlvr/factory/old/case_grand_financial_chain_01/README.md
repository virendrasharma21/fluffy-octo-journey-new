# `grand_financial_chain_01` — flagship RLVR financial chain

Authoring follows **`docs/spec/rlvr-prompt-author-system.md`**. Numeric chain is frozen to the same outputs as legacy case `3373073ee382`, with a **model-facing prompt** that fixes traceability (bridge EBIT vs operating EBIT, interest line tie-breakers, FCFF tax from Exhibit D).

## Evaluate

```bash
cd data/rlvr/factory/case_grand_financial_chain_01/
python3 eval_harness.py --response ideal_response.md --verbose
```

For a live model run, save output to `response.txt` and point `--response` there.

## Contents

| File | Role |
|------|------|
| `prompt.md` | Model input only |
| `ground_truth.json` | Per-step outputs & inputs |
| `rubric.json` | 22 formula checks (one per step) |
| `ideal_response.md` | Trainer reference |
| `hidden_constraints.md` | Evaluator-only |
| `eval_harness.py` | Number scrape vs rubric |
