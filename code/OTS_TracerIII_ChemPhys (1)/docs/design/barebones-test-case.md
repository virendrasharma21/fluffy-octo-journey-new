# Barebones test case (RLVR minimum artifact)

This defines the **smallest evaluable package** for one RLVR-style case: enough to **score** a model on **per-step** correctness **without** scenario prose, stressors, or capability taxonomies. It matches the **authoring order** in [CLAUDE.md](../../CLAUDE.md) **through step 4** (slice → intent → inputs → ground truth + rubric). Steps 5–7 (difficulty, capabilities, full case copy) are **out of scope** for this file.

**Use:** authoring scaffold, fixture format, or export target from a slice + execution harness. **Not** the same as `barebones_linking.json` ([python-go-linking-bus](python-go-linking-bus.md))—linking bus proposes **pedagogical structure**; this artifact holds **frozen inputs and verifiable answers**.

---

## 1. Integrity rules (from CLAUDE.md)

1. **Ground truth is never downstream of scenario text.** The barebones case contains GT and rubric **without** requiring any generated narrative.
2. **Every graded step** has a rubric row: **yes/no** or **value + comparison rule** (equality, tolerance band, set membership, extraction-then-compare).
3. **Compound sequential question:** `steps` are **ordered**. Step *k* may **read** outputs of steps *&lt;k* as inputs; the rubric grades each step’s answer independently.
4. **Visibility** (e.g. `NEVER_STATED`) is recorded so step 7 rendering never leaks hidden constraints into text—here as metadata only.

---

## 2. Top-level object: `BarebonesTestCase`

| Field | Required | Description |
|-------|----------|-------------|
| `schema_version` | yes | e.g. `"barebones_case.v1"`. |
| `case_id` | yes | Stable identifier (UUID or slug). |
| `provenance` | yes | `{ "ir_path"?, "constraint_graph_path"?, "slice_id"?, "created_at" }`. |
| `slice` | yes | What this case exercises (see §3). |
| `intent` | yes | Why this case exists (see §4)—no fluff, no difficulty. |
| `inputs` | yes | Frozen **fabricated or real** inputs (see §5). |
| `steps` | yes | Ordered list; each has **GT + rubric** (see §6). |
| `visibility` | optional | Map `step_id` or `constraint_node_id` → `STATED` \| `IMPLICIT` \| `NEVER_STATED` \| `CONFIGURABLE`. |
| `limitations` | optional | Same spirit as linking bus: regimes, bad data—**not** scored unless a rubric row exists. |
| `notes_author` | optional | Internal bullets for authors; **never** shown to the model. |

---

## 3. `slice`

Minimum slice reference (anyone of these patterns is valid if consistent):

```json
{
  "equation_ids": ["eq:corp:accounting_identity", "eq:corp:accrued_interest"],
  "constraint_node_ids": [],
  "graph_slice_bundle_ref": "path-or-uri-to-slice.json"
}
```

At least **one** of `equation_ids`, `constraint_node_ids`, or `graph_slice_bundle_ref` should be non-empty so the case can be traced to code/graph.

---

## 4. `intent`

```json
{
  "learning_objective_bullets": [
    "Apply identity X under constraint Y.",
    "Reconcile intermediate Z with definition W."
  ],
  "obligations_probed": ["PROCEDURE_STEP:accounting_identity", "CONSISTENCY:..."]
}
```

Bullets are for **authors and tooling**; they are **not** automatically inserted into the final prompt in the barebones stage.

---

## 5. `inputs`

Arbitrary JSON object: numbers, strings, enums, small tables. Conventions:

- Use **machine keys** (`annual_rate`, `notional`) aligned with procedure terms.
- Every symbol referenced in `steps[].rubric` or `steps[].ground_truth` should be **derivable** from `inputs` + prior step outputs (or explicitly listed as given in the step).

Example:

```json
{
  "principal": 100000,
  "annual_rate": 0.055,
  "term_months": 360
}
```

---

## 6. `steps` (core)

Each element:

| Field | Required | Description |
|-------|----------|-------------|
| `step_id` | yes | Stable string, e.g. `"S1"`, `"compute_payment"`. |
| `sequence` | yes | Integer ≥ 1; strict total order. |
| `sub_question_hint` | optional | One-line **authoring** hint for later step-7 copy—not shown to model in barebones harness. |
| `procedure_ref` | optional | Equation id, block id, or `func_name` from IR. |
| `computes` | optional | Name of quantity this step’s answer represents (for reports). |
| `ground_truth` | yes | Typed **expected** result (number, string, money object, structured dict)—serializable JSON. |
| `rubric` | yes | How to score (see §6.1). |
| `depends_on` | optional | `step_id[]` whose outputs are inputs to this step. |

### 6.1 `rubric` object

| Field | Required | Description |
|-------|----------|-------------|
| `criterion_id` | yes | Stable id for logs and exports. |
| `kind` | yes | `"yes_no"` \| `"value"`. |
| `comparison` | value kind | `"exact"` \| `"numeric_tolerance"` \| `"set_membership"` \| `"extraction_match"` (align with [ComparisonRule](../../python/tracer_kb/graph/enums.py) when wired). |
| `tolerance` | if numeric | e.g. `1e-9` or `"1bp" as string for harness interpretation`. |
| `allowed_set` | if set | JSON array of allowed values. |
| `expected_for_yes_no` | if yes_no | Usually `"yes"`. |
| `judge` | optional | `"formula"` \| `"llm_judge"` — use sparingly; RLVR prefers formula. |

Aligns conceptually with `BinaryRubricQuestion` in `go/tracer_kb/internal/nodes` and ingest rubric generation ([generator.go](../../go/tracer_kb/internal/rubric/generator.go)).

---

## 7. Minimal complete example (skeleton)

```json
{
  "schema_version": "barebones_case.v1",
  "case_id": "example-mortgage-payment-001",
  "provenance": {
    "ir_path": "data/graph/finance_graph_ir.json",
    "slice_id": "slice-example-abc",
    "created_at": "2026-04-08T00:00:00Z"
  },
  "slice": {
    "equation_ids": ["eq:file:monthly_payment"]
  },
  "intent": {
    "learning_objective_bullets": [
      "Compute level monthly payment from principal, annual rate, and term."
    ],
    "obligations_probed": []
  },
  "inputs": {
    "principal": 100000,
    "annual_rate": 0.06,
    "term_months": 360
  },
  "steps": [
    {
      "step_id": "S1",
      "sequence": 1,
      "procedure_ref": "monthly_payment",
      "computes": "monthly_payment",
      "ground_truth": { "amount": 599.55, "currency": "USD" },
      "rubric": {
        "criterion_id": "S1_payment_value",
        "kind": "value",
        "comparison": "numeric_tolerance",
        "tolerance": 0.02
      }
    }
  ],
  "visibility": {}
}
```

(`599.55` is illustrative; real cases must use execution-derived GT.)

---

## 8. Relationship to other artifacts

| Artifact | Role |
|----------|------|
| **This `BarebonesTestCase`** | Frozen inputs + per-step GT + rubric; **evaluable** without narrative. |
| [python-go-linking-bus.md](python-go-linking-bus.md) | Barebones **graph / pedagogy** links, narrative bridges—**does not** replace GT. |
| `variable_enrichment*.json` | Rich text enrichment; optional context for step-7 copy, not source of numeric GT. |
| `constraint_graph_ir.json` | Obligation topology; can inform `slice` and `obligations_probed`. |

---

## 9. Harness checklist (step 8 minimal)

- [ ] Every `steps[].ground_truth` is produced **before** any scenario field exists.
- [ ] Every rubric row maps to exactly one graded answer for one step.
- [ ] Units and tolerances are documented in `rubric` or `notes_author`.
- [ ] `depends_on` is acyclic and matches evaluation order.
- [ ] `NEVER_STATED` constraints do not appear in any `sub_question_hint` that will be copied verbatim to the model without filtering.

---

## 10. References

- Operational sequence: [CLAUDE.md](../../CLAUDE.md) § “Operational sequence (per test case)”.
- `TestVector`: [python/tracer_kb/graph/common.py](../../python/tracer_kb/graph/common.py).
- Rubric generation pattern: [go/tracer_kb/internal/rubric/generator.go](../../go/tracer_kb/internal/rubric/generator.go).
