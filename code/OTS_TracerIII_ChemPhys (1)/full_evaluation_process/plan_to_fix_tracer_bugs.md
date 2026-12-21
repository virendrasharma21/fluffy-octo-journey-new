# Plan v2: Intermediates Capture and Grading Pipeline Fix

**Date:** 2026-05-24
**Status:** Ready for implementation
**Replaces:** Junior plan (rejected — 11 bugs, 3 pipeline breakers)

---

## 1. Problem Statement

Financial calculator functions (e.g., `black_swaption_price`) compute intermediate
values (`d1`, `d2`, `sqrt_t`) as local variables but only return the final scalar.
The GT pipeline captures only the return value. The rubric only grades the return
value. But the RCGS prose generator has creative freedom (Section 8.1) to split a
step into sub-questions asking for intermediates by name — creating questions that
can never be graded.

**User requirements:**

1. `ground_truth.json` must contain all intermediates for every step
2. `rubric.json` must have rubric items for intermediates (implicit visibility)
3. `prompt.md` must ask for final equation outputs, not intermediates by name
4. `prompt.md` must never ask for any value not in the rubric

---

## 2. Junior Plan Kill List — 11 Bugs Found

### PIPELINE BREAKERS (system crashes or silently produces wrong output)

#### BUG-1: `__intermediates__` dunder name fails AST validation
**Severity:** PIPELINE BREAKER
**Location:** Junior plan step 2 (`_intermediates.py`) vs `_safety.py:163-164`
**What happens:** The plan injects `__intermediates__["var_name"] = var_name` into
equation code. But `_safety.py` line 163-164 has:
```python
def visit_Name(self, node):
    if node.id.startswith("__"):
        violations.append(f"dunder_name: {node.id!r}")
```
Every instrumented function would fail AST validation. `compile_equation()` raises
`ValueError("unsafe code")` and NO equation executes.

#### BUG-2: `build_gt_json` drops intermediates — they never reach ground_truth.json
**Severity:** PIPELINE BREAKER
**Location:** Junior plan step 4 vs `generate_rlvr_cases.py:296-307`
**What happens:** The plan modifies `ground_truth.py` to store intermediates in
`StepResult`, but `build_gt_json()` manually picks fields:
```python
steps.append({
    "equation_id": s.get("equation_id", ""),
    "func_name": s.get("func_name", ""),
    "inputs_used": s.get("inputs_used", {}),
    "output": s.get("output"),
    "status": s.get("status", "ok"),
    "error": s.get("error"),
    "tolerance": s.get("tolerance", 1e-6),
})
```
No `"intermediates"` field. Even if intermediates are captured in the pipeline,
they get **silently dropped** when building the GT JSON. The user's requirement #1
(intermediates in ground_truth.json) is never fulfilled.

#### BUG-3: Audit check C3 fails every case with `int_` rubric items
**Severity:** PIPELINE BREAKER
**Location:** Junior plan step 5 vs `generate_rlvr_cases.py:698-702` (AUDIT_SYSTEM)
**What happens:** The audit prompt says:
```
C3 — RUBRIC COMPUTABILITY
  Every rubric item with check_type="formula" must correspond to a question or
  task in prompt_md that asks the model to compute or derive that metric.
```
The plan creates `int_` items with `check_type="formula"` and
`visibility="implicit"`. But C3 doesn't filter by visibility — it checks ALL
formula items against the prompt. Since implicit items have NO corresponding
question, C3 flags every `int_` item. Audit fails. Case gets rejected or
deleted (line 1424-1430 deletes failed case folders).

**Net effect:** Every generated case is rejected by the audit loop and deleted.

---

### CORRECTNESS BUGS (wrong behavior, wrong data, or silent corruption)

#### BUG-4: `execute_with_intermediates` namespace mismatch
**Severity:** HIGH — intermediates dict is always empty
**Location:** Junior plan step 3
**What happens:** The plan proposes:
```python
def execute_with_intermediates(self, fn, inputs, ns):
    ns["__intermediates__"] = {}
    result = fn(**inputs)
    intermediates = {k: v for k, v in ns["__intermediates__"].items() ...}
```
The `ns` parameter is passed by the caller, but the compiled function's globals
are the `ns` dict created inside `compile_equation()` (line 73: `ns = dict(self._namespace)`).
That dict is `fn.__globals__`, not the `ns` parameter. The injected
`__intermediates__` dict goes into the wrong namespace. The function's AST-injected
statements write to `fn.__globals__["__intermediates__"]` which doesn't exist.
Result: `KeyError` or (if the dunder issue were somehow fixed) empty dict.

#### BUG-5: Cache collision between plain and instrumented functions
**Severity:** MEDIUM — first-call wins, second variant never compiles
**Location:** Junior plan step 3 vs `executor.py:49-92`
**What happens:** `compile_equation()` caches by `eq_id` (line 50-51). The plan says
to "cache both plain and instrumented versions" but the cache is `dict[str, Callable]`
keyed only by `eq_id`. No mechanism to store two variants. If the plain version is
compiled first (e.g., by a different code path), the instrumented version is never
created.

#### BUG-6: AST rewriter fragility across 450+ diverse functions
**Severity:** MEDIUM — many functions will produce wrong or empty intermediates
**Location:** Junior plan step 2
**What happens:** The plan's AST rewriter injects capture statements after "each
qualifying local assignment." But DKG equations use diverse patterns:
- Tuple unpacking: `a, b = some_function(x)` — not a simple `ast.Assign` to one name
- Augmented assignment: `total += value` — `ast.AugAssign`, not `ast.Assign`
- Walrus operator: `if (n := compute()) > 0` — `ast.NamedExpr`
- Comprehensions: `[x*2 for x in data]` — creates scope, variables not intermediates
- Inner functions: `def helper(): ...` — variables inside are not equation intermediates
- Multiple return paths: early returns miss capture statements
- Try/except bodies: intermediate captured before exception check

The plan's filtering rules (skip loop bodies, skip `_` prefix, skip inputs) are
incomplete. Many legitimate intermediates would be missed; many non-intermediates
would be captured.

#### BUG-7: Specific d1/d2 examples in RCGS prompt — user explicitly forbade this
**Severity:** LOW — violates user requirement #3
**Location:** Junior plan step 6
**What happens:** The plan adds to Section 8.1:
```
do NOT write "First compute d1 and d2, then compute the premium"
```
User explicitly said: "no need to give that as specific example in the system prompt."
The rule should be generic, not reference specific variable names.

---

### DESIGN ISSUES (not bugs per se, but architectural problems)

#### BUG-8: Agent pipeline not updated
**Severity:** LOW (monolithic pipeline is the active path)
**Location:** Junior plan scope vs `python/tracer_kb/rlvr/agents/`
**What happens:** The system has two pipelines:
1. `Pipeline.generate_case()` — monolithic (used by `generate_rlvr_cases.py`)
2. `Orchestrator.run()` — agent-based (6-agent architecture)

The plan only touches the monolithic pipeline. The agent pipeline has separate
executor, rubric, and writer agents. If the agent pipeline is activated later,
it produces cases without intermediates.

#### BUG-9: `_build_equation_descriptions` not updated — LLM can't write correct ideal_response
**Severity:** HIGH — ideal_response shows wrong intermediate values
**Location:** Junior plan omission vs `generate_rlvr_cases.py:407-462`
**What happens:** `_build_equation_descriptions()` builds the computation chain sent
to the LLM for case generation. It includes each step's inputs and output_value.
The plan never updates this function to include intermediates. Without intermediate
values in the computation chain, the LLM generating `ideal_response_md` must
GUESS the intermediate values. It will compute them from the formula (often getting
slightly different floating-point results) or omit them entirely. The rubric's `int_`
items then fail scoring because the ideal_response has wrong numbers.

#### BUG-10: "any named value not in rubric" constraint is too broad
**Severity:** LOW — could suppress legitimate interpretation questions
**Location:** Junior plan step 6
**What happens:** The plan adds: "prompt_md must NOT ask for any named value that is
not in the rubric." But the rubric includes `llm_judge` items for interpretation
questions (e.g., "Comment on adequacy"). These don't have numeric expected values.
The constraint should specifically target NUMERIC/computable values, not "any named
value."

#### BUG-11: Redundant rubric item when intermediate equals return value
**Severity:** LOW — inflates rubric count, no functional impact
**Location:** Junior plan step 5
**What happens:** Consider:
```python
def f(x):
    result = x * 2
    return result
```
The local `result` is captured as an intermediate AND as the step output. The rubric
gets both `gt_001` (output=result) and `int_002` (intermediate result=same value).
Both grade the same number — redundant.

#### BUG-12: No guard against the LLM reframing what the equation computes
**Severity:** HIGH — creates ungradeable questions from gradeable equations
**Location:** Junior plan omission (not addressed at all)
**What happens:** The GT pipeline computes `black_swaption_price(...)` → returns
the premium per unit (e.g., 8.891685). The rubric grades exactly that number.
But the RCGS LLM has creative freedom to **reframe** the equation's output. It
can write: "compute the fair value of the swaption **position**" — which means
`Notional × Premium`, a different number entirely. The rubric only has 8.891685.
The model computes Notional × 8.891685, gets (say) 88,916,850 — a number with
NO rubric item.

**Real example from existing output:**
`data/rlvr/factory/case_1_seeds/case_1_seeds_case_1/prompt.md` Q1 asks for
"the fair value (premium) of the receiver swaption position" but `rubric.json`
`gt_001` only grades 8.891685 (the per-unit premium, not the position value).

This is the same class of bug as intermediates — the prompt asks for a value
that cannot be graded — but it's MORE dangerous because it happens on the
FINAL output, not just intermediates. The junior plan doesn't address it at all.

---

## 3. Plan v2: Corrected Implementation

### 3.1 Architecture Decision: `sys.settrace` instead of AST rewriting

The junior plan's AST-rewriting approach is fundamentally broken (BUG-1, BUG-4,
BUG-5, BUG-6). Plan v2 uses Python's `sys.settrace()` to capture local variables
at function return time. This approach:

- **Does NOT modify equation code at all** — no conflict with `_safety.py` validation
- **Does NOT need a separate cache** — uses the same compiled function
- **Handles ALL function patterns** — tuple unpacking, augmented assignment,
  comprehensions, inner functions, multiple returns — all captured correctly
- **Zero fragility** — works on any Python function without pattern-matching
- **Thread-safe** — `sys.settrace` is per-thread (safe with `ThreadPoolExecutor`)
- **Minimal performance overhead** — returns `None` for non-equation frames,
  so numpy/scipy internals are not traced

**How it works:**

```python
import sys

def execute_with_intermediates(self, fn, inputs):
    captured = {}
    input_keys = set(inputs.keys())
    target_code = fn.__code__

    def _tracer(frame, event, arg):
        if event == 'call' and frame.f_code is target_code:
            def _local(frame, event, arg):
                if event == 'return':
                    for k, v in frame.f_locals.items():
                        if k in input_keys:
                            continue
                        if isinstance(v, bool):
                            continue
                        if isinstance(v, (int, float)):
                            captured[k] = float(v)
                        elif isinstance(v, np.generic) and np.ndim(v) == 0:
                            captured[k] = float(v)
                        elif isinstance(v, np.ndarray) and v.ndim == 0:
                            captured[k] = float(v.item())
                return _local
            return _local
        return None  # Don't trace numpy/scipy internals

    old = sys.gettrace()
    sys.settrace(_tracer)
    try:
        result = fn(**inputs)
    finally:
        sys.settrace(old)

    return _coerce_numeric_result(result), captured
```

When the equation function returns, `frame.f_locals` contains all local variables
at that point. We filter out:
- Input parameter names (those are inputs, not intermediates)
- Booleans (flags, not numeric intermediates)
- Non-scalar values (arrays, strings, objects)

What remains are the numeric intermediates: `d1`, `d2`, `sqrt_t`, etc.

### 3.2 File-by-File Changes

#### File 1: `python/tracer_kb/rlvr/types.py` — Add intermediates field

**Change:** Add one field to `StepResult` (line 95-104):

```python
class StepResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    equation_id: str
    func_name: str
    inputs_used: dict[str, float | list[float] | str]
    output: float | None
    intermediates: dict[str, float] | None = None  # NEW
    status: Literal["ok", "failed", "skipped"]
    error: str | None
    tolerance: float
```

**Why this is safe:** `None` default means existing code that doesn't pass
`intermediates` still works. Frozen model is fine — field is set at construction.

---

#### File 2: `python/tracer_kb/rlvr/executor.py` — Add `execute_with_intermediates`

**Change:** Add one new method to `DKGExecutor`. No changes to existing methods.
Add `import sys` at top.

```python
def execute_with_intermediates(
    self, fn: Callable[..., Any], inputs: dict[str, Any],
) -> tuple[float, dict[str, float]]:
    """Run a compiled equation, capturing intermediate local variables.

    Uses sys.settrace to inspect frame.f_locals at function return.
    Only the equation function's frame is traced (numpy/scipy internals
    are skipped by returning None from the global tracer).
    """
    captured: dict[str, float] = {}
    input_keys = set(inputs.keys())
    target_code = fn.__code__

    def _tracer(frame: Any, event: str, arg: Any) -> Any:
        if event == "call" and frame.f_code is target_code:
            def _local(frame: Any, event: str, arg: Any) -> Any:
                if event == "return":
                    for k, v in frame.f_locals.items():
                        if k in input_keys or isinstance(v, bool):
                            continue
                        if isinstance(v, (int, float)):
                            captured[k] = float(v)
                        elif isinstance(v, np.generic) and np.ndim(v) == 0:
                            captured[k] = float(v)
                        elif isinstance(v, np.ndarray) and v.ndim == 0:
                            captured[k] = float(v.item())
                return _local
            return _local
        return None

    old_trace = sys.gettrace()
    sys.settrace(_tracer)
    try:
        result = fn(**inputs)
    finally:
        sys.settrace(old_trace)

    return _coerce_numeric_result(result), captured
```

**Key properties:**
- No AST modification — no conflict with `_safety.py` (fixes BUG-1)
- Uses `fn.__code__` identity check — only traces the equation function (fixes BUG-6)
- No namespace parameter — uses the function's own frame (fixes BUG-4)
- No cache changes needed — same compiled function (fixes BUG-5)
- Thread-safe — `sys.settrace` is per-thread

---

#### File 3: `python/tracer_kb/rlvr/ground_truth.py` — Use new executor method

**Change:** In the `try` block (lines 102-109), replace `engine.execute` with
`engine.execute_with_intermediates` and filter out intermediates that equal the
output (fixes BUG-11):

```python
try:
    fn = engine.compile_equation(eq_data)
    result, raw_intermediates = engine.execute_with_intermediates(fn, eq_inputs)

    # Filter out intermediates that duplicate the return value
    intermediates = {
        k: v for k, v in raw_intermediates.items()
        if abs(v - result) > 1e-12 if result is not None
    } if raw_intermediates else None

    steps.append(StepResult(
        equation_id=eq_id, func_name=func_name,
        inputs_used=eq_inputs, output=result,
        intermediates=intermediates or None,
        status="ok", error=None, tolerance=1e-6,
    ))
```

**Why filter duplicates:** If a function does `answer = x * 2; return answer`,
then `answer` appears as both the output AND an intermediate. The `gt_` rubric
item already grades it. A redundant `int_` item adds no signal.

---

#### File 4: `python/tracer_kb/rlvr/rubric.py` — Emit `int_` items for intermediates

**Change:** After the `gt_` item block (after line 68), add intermediate items:

```python
# --- 1b. Intermediate value checks (implicit visibility) ---
if step.intermediates:
    for var_name, var_value in step.intermediates.items():
        counter += 1
        items.append(
            RubricItem(
                item_id=f"int_{counter:03d}",
                equation_id=step.equation_id,
                check_type="formula",
                description=(
                    f"Intermediate '{var_name}' in "
                    f"{eq_data.get('human_name', step.func_name)}"
                ),
                expected=var_value,
                tolerance=1e-4,
                visibility="implicit",
                d_c_weight=0.3,
                categories=eq_cats,
                source_constraint_id=None,
            )
        )
```

---

#### File 5: `scripts/generate_rlvr_cases.py` — Four changes

**Change 5a:** Update `build_gt_json` (line 296-321) to include intermediates
(fixes BUG-2):

```python
steps.append({
    "equation_id": s.get("equation_id", ""),
    "func_name": s.get("func_name", ""),
    "inputs_used": s.get("inputs_used", {}),
    "output": s.get("output"),
    "intermediates": s.get("intermediates"),      # NEW
    "status": s.get("status", "ok"),
    "error": s.get("error"),
    "tolerance": s.get("tolerance", 1e-6),
})
```

**Change 5b:** Update `_build_equation_descriptions` (line 407-462) to include
intermediates in the computation chain sent to the LLM (fixes BUG-9):

```python
desc = {
    "equation_id": eq_id,
    "inputs": input_details,
    "output_value": output,
    "intermediates": step.get("intermediates"),   # NEW
    "status": step.get("status", "ok"),
}
```

**Change 5c:** Update `build_user_msg` (line 506-619) — add to the
"GROUND TRUTH COMPUTATION CHAIN" section header text, after the
`computation_chain` explanation:

```python
f"- **intermediates**: internal computed values within each equation. "
f"These are provided so ideal_response_md can show correct arithmetic. "
f"Do NOT create questions asking for intermediate values by name.\n\n"
```

And add to the "Question Structure" section (line 596-605), REPLACE the
"You may split one step into sub-questions" bullet with:

```python
f"- You may group multiple computation steps into a single question\n"
f"- You may add context, interpretation, or reconciliation questions\n"
f"- FORBIDDEN: Do NOT create questions that ask for intermediate\n"
f"  computation values by name. Ask for equation OUTPUTS only.\n"
f"  Use 'Show your work' to let the model display intermediates naturally.\n"
f"- FORBIDDEN: Do NOT ask the model to compute any specific named numeric\n"
f"  value that is not a GT step output. Every requested computation must\n"
f"  be gradeable against the rubric.\n"
f"- FORBIDDEN: Do NOT reframe or extend what an equation computes.\n"
f"  Each question must target the EXACT quantity the GT step returns.\n"
f"  For example, if the GT output is a per-unit premium, ask for that — do NOT ask\n"
f"  for 'fair value of the position' (notional x premium), 'total P&L',\n"
f"  or any derived quantity that requires an additional computation step\n"
f"  not present in the GT chain. Use the equation's own output description\n"
f"  (func_name / equation_id) to phrase the question accurately.\n"
```

**Change 5d:** Update `AUDIT_SYSTEM` (line 675-803) — fix C3 to skip
implicit-visibility items (fixes BUG-3):

Replace the C3 text:
```
C3 — RUBRIC COMPUTABILITY
  Every rubric item with check_type="formula" must correspond to a question or task in \
prompt_md that asks the model to compute or derive that metric. The questions need NOT \
be 1:1 with execution_order — they may be grouped, split, or restructured — but every \
formula rubric item must be answerable from the scenario.
```

With:
```
C3 — RUBRIC COMPUTABILITY
  Every rubric item with check_type="formula" AND visibility="stated" must correspond \
to a question or task in prompt_md that asks the model to compute or derive that metric. \
Items with visibility="implicit" (such as intermediate computation values) are graded \
from the model's shown work and do NOT need a corresponding question. The questions \
need NOT be 1:1 with execution_order — they may be grouped, split, or restructured — \
but every stated formula rubric item must be answerable from the scenario.
```

Also add a new check after C10:

```
C11 — NO UNGRADEABLE QUESTIONS
  prompt_md must NOT ask the model to compute any specific named numeric value that \
does not have a corresponding formula rubric item (gt_ or int_ prefix) in rubric.json. \
Every computable value the prompt requests must be gradeable. Interpretation and \
commentary questions (non-numeric) are allowed.
  How to check: for each computation question in prompt_md, verify the requested \
output corresponds to at least one rubric item with check_type="formula".

C12 — NO INTERMEDIATE SUB-QUESTIONS
  prompt_md must NOT split a single equation into sub-questions asking for intermediate \
computation variables by name. Questions should ask for equation-level outputs, not \
internal calculation steps. The model should show intermediates via "show your work" \
instructions, not via explicit sub-questions.
  How to check: for each question, verify it asks for an equation output, not an \
intermediate variable name that only appears in the intermediates dict of \
ground_truth.json steps.

C13 — NO REFRAMED OUTPUTS
  prompt_md must NOT reframe, extend, or derive from what a GT step actually computes. \
Each computation question must target the EXACT quantity the GT step returns — not a \
derived quantity that requires additional computation. \
  Examples of violations: GT step returns a per-unit premium (e.g., 8.89) but prompt \
asks for "fair value of the position" (notional x premium); GT step returns a ratio \
but prompt asks for "total capital shortfall" (ratio × assets); GT step returns an \
annualized rate but prompt asks for "monthly payment" (requires amortization). \
  How to check: for each computation question, identify which GT step it targets. \
Compare the quantity asked for against the step's output description (func_name / \
equation_id / human_name). If the question asks for a quantity that requires \
multiplying, dividing, or otherwise transforming the GT output, flag as C13 violation.
```

Update the "passed" rule:
```
"passed" is true ONLY if ALL critical checks (C1–C13) pass.
```

---

#### File 6: `config/rcgs_v2_system_prompt.md` — Update Section 8.1

**Change:** In Section 8.1 (line 502-521), replace the bullet list:

Replace:
```markdown
- **Split one step** into sub-questions ("First identify the correct reserves figure,
  then compute the coverage ratio")
```

With:
```markdown
- **Ask for equation outputs** — each question targets a final equation result,
  not internal intermediate values
```

Add to the "hard constraints" list at the end of 8.1 (after line 520):
```markdown
- prompt_md must NOT ask for intermediate computation variables by name —
  use "Show your work" to let the model display them naturally
- prompt_md must NOT ask the model to compute any named numeric value that
  does not correspond to a rubric item
- prompt_md must NOT reframe what an equation computes — each question must
  target the EXACT quantity the GT step returns (e.g., if the equation
  returns a per-unit premium, ask for that, not "fair value of the position"
  which would require multiplying by notional)
```

**Note:** No specific variable names (d1, d2) as examples — per user requirement.

---

#### NO new file `_intermediates.py` — not needed

The `sys.settrace` approach requires zero AST manipulation. All logic lives in
one method added to `executor.py`. No new module needed.

---

### 3.3 Data Flow After Changes

```
DKG equations (Python source code)
    |
    v
executor.compile_equation()          -- unchanged, AST validation via _safety.py
    |
    v
executor.execute_with_intermediates()  -- NEW: sys.settrace captures locals
    |
    v  (result: float, intermediates: dict[str, float])
    |
ground_truth.compute_ground_truth()  -- stores intermediates in StepResult
    |
    v  GroundTruth(steps=[StepResult(output=X, intermediates={d1: Y, d2: Z})])
    |
    +---> build_gt_json()            -- NOW includes intermediates in JSON
    |         |
    |         v  ground_truth.json   -- user requirement #1 fulfilled
    |
    +---> rubric.compile()           -- emits int_ items for intermediates
    |         |
    |         v  build_rubric_json()
    |              |
    |              v  rubric.json    -- user requirement #2 fulfilled
    |
    +---> _build_equation_descriptions()  -- includes intermediates
    |         |
    |         v  computation_chain sent to LLM
    |
    +---> build_user_msg()           -- FORBIDDEN rules added
              |
              v  user message to RCGS LLM
              |
              v  generate_case_prose()
              |
              v  prompt.md           -- req #3: no intermediate questions
              |                      -- req #4: no ungradeable questions
              |
              v  audit_and_fix()     -- C3 skips implicit items
              |                      -- C11 checks no ungradeable questions
              |                      -- C12 checks no intermediate sub-questions
              |
              v  write_factory_folder()
                   |
                   +-- ground_truth.json  (with intermediates)
                   +-- rubric.json        (with int_ items)
                   +-- prompt.md          (clean — no intermediate questions)
                   +-- ideal_response.md  (shows intermediates as "work shown")
                   +-- eval_harness.py    (grades int_ items by number matching)
```

---

## 4. Verification Plan

### Test 1: `sys.settrace` capture correctness
```python
# In a test file or REPL:
from tracer_kb.rlvr.executor import DKGExecutor

# Load DKG, get black_swaption_price equation data
executor = DKGExecutor()
fn = executor.compile_equation(eq_data)  # eq:black-swaption-price

inputs = {"S": 100, "K": 105, "r": 0.05, "sigma": 0.2, "T": 1.0, "q": 0.02}
result, intermediates = executor.execute_with_intermediates(fn, inputs)

assert "d1" in intermediates or "sqrt_t" in intermediates, "No intermediates captured"
assert "S" not in intermediates, "Input leaked into intermediates"
assert "K" not in intermediates, "Input leaked into intermediates"
assert isinstance(intermediates.get("d1", 0.0), float), "Non-float intermediate"
```

### Test 2: ground_truth.json contains intermediates
```python
# Run the GT pipeline
case_dict = compute_ground_truth_for_seed("eq:black-swaption-price", dkg_path, 42, 6)
gt_json = build_gt_json(case_dict, "test_case")

for step in gt_json["steps"]:
    if step["func_name"] in ("black_swaption_price",):
        assert step.get("intermediates") is not None, "No intermediates in GT JSON"
        assert "d1" in step["intermediates"] or len(step["intermediates"]) > 0
```

### Test 3: rubric.json has `int_` items
```python
rubric_json = build_rubric_json(case_dict, "test_case")
int_items = [i for i in rubric_json["items"] if i["item_id"].startswith("int_")]
assert len(int_items) > 0, "No intermediate rubric items"
for item in int_items:
    assert item["visibility"] == "implicit"
    assert item["check_type"] == "formula"
    assert isinstance(item["expected"], float)
```

### Test 4: Generated prompt does NOT ask for intermediates
```bash
python scripts/generate_rlvr_cases.py \
    --seeds eq:black-swaption-price \
    --n-per-seed 1 --max-depth 4

# Then manually inspect the output prompt.md:
# - Should NOT contain "compute d1" or "calculate d2" or "find sqrt_t"
# - SHOULD contain questions like "Compute the swaption premium"
# - SHOULD end computation questions with "Show your work" or equivalent
```

### Test 5: Eval harness scores intermediate items
```bash
cd data/rlvr/factory/case_1/
python eval_harness.py --response ideal_response.md --verbose

# Should show PASS for int_ items (d1, d2, sqrt_t values found in response)
```

### Test 6: Backward compatibility
```python
# Existing StepResult without intermediates still works:
step = StepResult(
    equation_id="eq:test", func_name="test",
    inputs_used={"x": 1.0}, output=2.0,
    status="ok", error=None, tolerance=1e-6,
    # intermediates not passed — defaults to None
)
assert step.intermediates is None
```

### Test 7: Audit passes with implicit items
```python
# The audit should NOT flag int_ items as uncovered (C3 fix)
# Run a full case and verify audit_report["passed"] == True
# and no "C3" entries in critical_issues
```

---

## 5. Implementation Order

```
Step 1: types.py (add field)
  |     No dependencies. Safe — None default.
  |
Step 2: executor.py (add execute_with_intermediates)
  |     No dependencies. Does not change existing execute().
  |     Test: unit test on a sample function.
  |
Step 3: ground_truth.py (use new executor method)
  |     Depends on: Step 1 (StepResult.intermediates), Step 2 (execute_with_intermediates)
  |     Test: run GT pipeline, check intermediates in output.
  |
Step 4: rubric.py (emit int_ items)
  |     Depends on: Step 1 (StepResult.intermediates field)
  |     Test: compile rubric from GT with intermediates.
  |
Step 5: generate_rlvr_cases.py — 4 sub-changes:
  |     5a: build_gt_json — add intermediates      (depends on Step 3)
  |     5b: _build_equation_descriptions — add intermediates  (depends on 5a)
  |     5c: build_user_msg — add FORBIDDEN rules    (independent)
  |     5d: AUDIT_SYSTEM — fix C3, add C11+C12      (independent)
  |
Step 6: rcgs_v2_system_prompt.md — update Section 8.1
  |     Independent of all code changes.
  |
Step 7: End-to-end test
        Run: python scripts/generate_rlvr_cases.py --seeds eq:black-swaption-price
        Verify all 7 test conditions above.
```

**Parallelizable:**
- Steps 1 + 2 can be done in parallel (no interdependency)
- Steps 5c + 5d + 6 can be done in parallel (pure prompt/text changes)
- Steps 3 + 4 depend on Steps 1+2 but are independent of each other

---

## 6. Backward Compatibility

| Concern | Status |
|---------|--------|
| Existing `StepResult` without intermediates | Safe — `None` default |
| Existing `ground_truth.json` files (no intermediates key) | Safe — `s.get("intermediates")` returns `None` |
| Existing rubric items (no int_ prefix) | Safe — new items are additive |
| Existing eval harness | Safe — processes all formula items regardless of prefix |
| `execute()` method unchanged | Safe — old callers still work |
| Agent pipeline (Orchestrator) | Unaffected — uses same executor, can adopt later |
| Combined case merging (`run_combined_case`) | Safe — intermediates flow through `build_gt_json` |

---

## 7. What This Plan Does NOT Do (Scope Boundaries)

1. **Does not modify the agent pipeline** (Orchestrator / 6 agents) — that pipeline
   is not the active path in `generate_rlvr_cases.py`. It can be updated later.

2. **Does not add `_intermediates.py`** — no new file needed. The `sys.settrace`
   approach is ~30 lines in `executor.py`.

3. **Does not change `_safety.py`** — no AST validation changes. The equation code
   is never modified.

4. **Does not change `compile_equation()`** — the function cache is untouched.
   `execute_with_intermediates` works with the same compiled function.

5. **Does not change the eval harness template** — it already scores all formula
   items by number-matching in the response text.

---

## Appendix: Bug Cross-Reference

| Junior Plan Step | Bugs Introduced | Fix in Plan v2 |
|-----------------|-----------------|----------------|
| Step 1 (types.py) | None — correct | Kept as-is |
| Step 2 (_intermediates.py) | BUG-1, BUG-6 | Replaced with sys.settrace (File 2) |
| Step 3 (executor.py) | BUG-4, BUG-5 | Replaced with execute_with_intermediates (File 2) |
| Step 4 (ground_truth.py) | None in isolation | Kept, minor adjustment (File 3) |
| Step 5 (rubric.py) | BUG-11 | Fixed with output-duplicate filter (File 3) |
| Step 6 (rcgs_v2_system_prompt.md) | BUG-7, BUG-10 | Rewritten without examples (File 6) |
| Step 7 (generate_rlvr_cases.py) | — | Expanded to 4 sub-changes (File 5) |
| Step 8 (ideal_response) | None | No change needed |
| **Omitted by junior plan** | BUG-2, BUG-3, BUG-9, BUG-12 | Fixed in File 5 (5a, 5d, 5b, 5c) + File 6 |