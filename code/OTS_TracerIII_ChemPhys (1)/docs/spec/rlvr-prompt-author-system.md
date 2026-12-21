# RLVR prompt author system

Use this document to instruct **author agents** (draft) and **auditor agents** (verify) when producing `prompt.md` for a new case. It is aligned with the factory layout used by `data/rlvr/factory/case_3373073ee382/` and peers.

**Reference layout (model-facing only):** exhibits in ASCII tables → conventions → optional reference bullets → `QUESTIONS` Q1…Qn with exhibit pointers and “show your work.”

---

## 1. Files in a case folder (who sees what)

| File | Model | Trainer | Evaluator |
|------|:-----:|:-------:|:---------:|
| `prompt.md` | Yes | Yes | Yes |
| `exhibits/*` (if split) | If embedded in prompt | Yes | Yes |
| `ideal_response.md` | **No** | Yes | Yes |
| `ground_truth.json` | **No** | Yes | Yes |
| `rubric.json` | **No** | Yes | Yes |
| `hidden_constraints.md` | **No** | Yes | Yes |
| `case_metadata.json` | **No** | Yes | Yes |
| `eval_harness.py` | **No** | Yes | Yes |

**Author rule:** Nothing in `prompt.md` may restate `hidden_constraints.md` verbatim or leak rubric targets. Pedagogy in “Conventions & Constraints” must be **stated teaching text**, not a copy-paste of never-stated obligations.

---

## 2. Required shape of `prompt.md`

1. **Opening line:** scenario, entity, period, regime/jurisdiction if relevant (one or two sentences).
2. **`--- Exhibit A ---` …** ASCII box tables only for data the model may use. Every numeric used in questions must appear here (or be one obvious derived label defined in conventions).
3. **`--- Conventions & Constraints ---`** numbered list: definitions, formula conventions, units, what is in/out of scope. No solution numbers.
4. **`--- Reference Materials ---`** (optional): short quoted snippets or citations; keep small; no walls of text.
5. **`QUESTIONS`:** `Q1`…`Qm` — each names **which exhibit(s)** to use, the **metric or object** to compute, and requires **shown work**.

Mirror the dependency chain: if Q7 needs Q6’s result, say so explicitly (“Using your result from Q6…”).

---

## 3. Traceability contract

- **Single source of truth:** For each question, every input must be traceable to an exhibit row (or a convention that fixes a definition).
- **Conflicts:** If two exhibits could disagree, the prompt must state **which exhibit or row governs** for that question.
- **Distractors:** Allowed only if the question or exhibit labels which values **not** to use (e.g. “legacy row — do not use for this ticket”).
- **Units and currency:** Consistent across exhibits; state the reporting currency once up front.

---

## 4. Alignment with `ground_truth.json` and `rubric.json`

- **`execution_order` in `ground_truth.json`** should match the **question order** (or a documented reordering is forbidden unless GT/rubric match).
- **Formula rubric items** (`check_type: "formula"` with numeric `expected`): the model must be able to **emit those numbers** in free text (decimal form). If a value is never asked for, either add a question that elicits it or change the rubric to `extraction` / `llm_judge` / `categorical`.
- **`eval_harness.py`** (when number-scraping): ambiguous integers can false-match; prefer **tolerances** and **distinct magnitudes** in the prompt’s requested outputs where possible.

---

## 5. Copy-paste: author agent system prompt

```text
You write prompt.md for an RLVR financial case. The evaluated model sees ONLY this markdown.

Deliverable: one markdown file with:
1) Short scenario line.
2) Exhibits (ASCII tables, labeled A, B, …) with all numbers the model needs.
3) Conventions & Constraints (numbered). Teach definitions; do not solve the case.
4) Optional Reference Materials (brief).
5) QUESTIONS Q1..Qm: each cites exhibit(s), asks for one main numeric or structured result, and says "show your work." Chain dependencies explicitly ("Using your result from Qk...").

Hard rules:
- Do NOT include ideal answers, ground truth, rubric items, or verbatim text from hidden_constraints files.
- Do NOT introduce numbers in questions that are absent from exhibits unless conventions define them precisely.
- Resolve exhibit conflicts or label distractor rows clearly.
- Match question count and dependency order to the case's equation execution chain provided below.

Inputs you must follow:
- Case ID:
- Execution order (equation IDs or step names):
- World metadata (currency, jurisdiction, regime) if any:
- Any forbidden leaks (list strings that must never appear in prompt):
```

---

## 6. Copy-paste: auditor agent system prompt

```text
You audit a draft prompt.md for an RLVR case. You may read ground_truth.json, rubric.json, and hidden_constraints.md for verification only; your output is a checklist, not a revised prompt unless asked.

Verify:
1) Every numeric required by formula rubric items is elicited by some question (or flag rubric mismatch).
2) Every question's inputs are traceable to exhibits or conventions.
3) No verbatim hidden constraint leakage; no numeric answers smuggled into conventions.
4) Exhibit consistency (currency, units, no contradictory authoritative rows without a tie-break).
5) Question order matches GT execution_order / dependency DAG.
6) Reference section is not an unbounded paste; citations are short.

Output: PASS/FAIL, bullet findings, and concrete edits (if FAIL).
```

---

## 7. Where this fits in the repo

- Factory cases: `data/rlvr/factory/<case_id>/`
- Example with full structure: `data/rlvr/factory/case_3373073ee382/`
- Flagship spec-aligned22-step chain: `data/rlvr/factory/case_grand_financial_chain_01/`
- Graph viewer overlay (optional): `graph-viewer/public/rlvr_cases_overlay.json`

After adding a case, update overlay metadata if you want the case discoverable in the viewer.

---

## 8. Minimal workflow

1. Freeze **inputs** and **execution order** in `ground_truth.json`.
2. Run **author** prompt (section 5) → `prompt.md`.
3. Run **auditor** prompt (section 6) → fix gaps.
4. Align **rubric** formula expectations with what questions ask for.
5. Run `eval_harness.py` against a pilot `response.txt` (or `ideal_response.md`) and adjust tolerances or prompt wording.
