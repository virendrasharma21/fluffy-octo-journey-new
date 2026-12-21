# Template Conformance Report — per-case `results.json` vs the Alibaba LaTeX/SI/MCQ spec

**Pipeline:** `tracer_process/processes/physics/pipeline_alibaba_physics.py`
**Authoritative output template (the per-case "results.json"):** `alibaba_physics_examples/output_template/labs_phy_phase3_0015.json`
**Builder of that template:** `alibaba_physics/template_export.py::build_template_object` (written by `report.write_outputs` → `write_template_file`).
**Spec (on disk, verbatim-matches your paste):** `alibaba_physics/_reference/latex_formatting_standards.md` (LaTeX §1–12) + `alibaba_physics/_reference/alibaba_training_guidelines.md` (structure §3, metadata §6).

Status legend: ✅ compliant · ⚠️ partial · ❌ missing/wrong · ➖ N/A.
**`was_fixed?` legend: ✅ = fixed (auto-corrected and/or now enforced on the emitted template) · ➖ = by design / platform contract / out of scope (no code defect) · ❌ = not addressed.**

---

## 0. Executive summary

The repo already had a strong validator (`alibaba_physics/latex_rules.py`) encoding ~20 rules, but it was **never run on the deliverable**, and on the default path the two biggest fields were copied verbatim from upstream. This pass closes those gaps.

**What changed (this pass):**
- **New `alibaba_physics/normalize.py`** — deterministic, content-preserving *fixers* applied to the authored fields at the single emit choke point (`build_template_object`): delimiter form, em-dash, fenced-code/backtick removal, inline-`$` final answer, brace-aware `=`-spacing, slash→`\frac` (safe single-operand cases), answer-unit negative powers, Title-Case key points, `question_type`/`level` coercion.
- **`latex_rules.py`** — added 11 missing detectors (B11 un-delimited math, B12 SI-prefix-in-`\mathrm`, B13 punct-in-`$`, B14 upright-`d`, B15 integral thin-space, B16 trig, B17 log/exp, B18 `\mathrm` scripts, B19 scalable brackets, B20 align-in-`$$`, B21 mhchem), an SI **allowlist** (A4b), and **`validate_template_object()`** that validates the emitted template.
- **`template_export.py`** — `build_template_object` now normalizes every authored field; `write_template_file` runs `validate_template_object` and writes a `<case_id>.violations.json` sidecar for any residue; the opus-enrich lane no longer proposes the off-spec `essay-style`; added `audit_question_type_mix()` (set-level MCQ/numerical ratio).
- **`author.py`** — deterministic key-points now use the spec-correct `_to_title_case` (not `str.title()`).
- **`pipeline_alibaba_physics.py`** — run summary now reports/flags the MCQ < 40% / numerical+formula > 60% mix.

**Verification:** new `tests/test_normalize.py` (13 tests) + the existing template/validator tests all pass (**34/34** targeted). Full suite **71 passed**; the **11 failed / 17 errored are pre-existing** (missing `data/rlvr_physics/factory/...` fixtures — identical at `HEAD`, **zero regressions**). End-to-end on the real example: `final_answer` wrapped, `essay-style`→`latex_formula`, `Doctorate`→`Graduate`, key points Title-Cased, and `\frac` count `0→3` in `input_text`.

**Highest-impact items:**

| # | Item | Status before | was_fixed? |
|---|------|---------------|:---:|
| 1 | Validator never wired to the emitted template | ❌ | ✅ `validate_template_object` runs in `write_template_file` → sidecar |
| 2 | `question_type: "essay-style"` (not an allowed type) | ❌ | ✅ coerced to `latex_formula`; enrich lane no longer proposes it |
| 3 | `final_answer` without `$...$` | ❌ | ✅ `ensure_inline_answer` wraps it; A14 enforced |
| 4 | Slash fractions `a/b` pass through | ❌ | ✅ auto-rewritten (safe cases) + B4 enforced on residue |
| 5 | `knowledge_points` not Title Case | ❌ | ✅ Title-Cased at emit |
| 6 | No cross-case MCQ-ratio control | ❌ | ✅ `audit_question_type_mix` + pipeline hook |
| 7 | `discipline` flattened to one string | ⚠️ | ➖ platform single-slot (split lives in `samples.json`) |
| 8 | `level: "Doctorate"` out of vocabulary | ❌ | ✅ coerced to `Graduate` at emit |

---

## 1. Your two assertions — verdicts

### 1a. "Units output as SI — no unit mixing, input and output SI." → **Correct.** was_fixed: ✅
- ✅ Values/inputs/GT are SI: `units_mix = "off"` (`pipeline_alibaba_physics.py:459`), config note `off = all SI; GT stays SI`. (Unchanged — already correct.)
- The output-formatting gap is now addressed: `answer_unit` is rewritten to SI negative powers (`cm^3/s`→`cm^3 s^-1`), an SI **allowlist** (A4b) now flags non-SI units on the deliverable, and the CGS/imperial denylist (A4) is enforced via `validate_template_object`.

### 1b. "All equations/numbers/special characters in LaTeX." → **Correct (requirement); now enforced.** was_fixed: ✅
- The final answer is wrapped inline `$...$`; `\(\)`/`\[\]` are auto-converted to `$...$`/`$$...$$`; a new B11 detector flags math/Greek/scientific-notation left un-delimited, run on the deliverable. (Auto-*delimiting* arbitrary prose is unsafe, so B11 flags rather than rewrites — the gap "not enforced on the deliverable" is closed.)

---

## 2. Rule-by-rule difference table (required vs implemented vs fixed)

### LaTeX §1 — General rules

| Rule (spec) | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| Variables/numbers/Greek/sci-notation in `$...$` | ❌ missing | B11 detector added + run on the emit (sidecar) | ✅ |
| Inline `$...$` / display `$$...$$` | ⚠️ partial | `normalize_text` converts `\(\)`→`$`, `\[\]`→`$$`; B1/B2 enforced | ✅ |
| Forbid `\(...\)` / `\[...\]` | ⚠️ partial | auto-converted + B1/B2 run on the deliverable | ✅ |
| Whitespace around `=` | ⚠️ partial | auto-fixed (brace-aware `=`-spacing) | ✅ |
| `-` not em dash `—` | ⚠️ partial | auto dash→hyphen + B6 enforced | ✅ |
| `\times` as default multiplication | ❌ missing | bare `*` flagged (B5) on deliverable; symbol juxtaposition kept (standard) | ➖ |
| Units in `$\mathrm{...}$` with `\,` | ❌ missing | B3 now run on the deliverable; not auto-wrapped (`3 m` vs `4 L_0` ambiguous) | ✅ |
| SI prefixes outside `\mathrm` | ❌ missing | B12 detector added + run | ✅ |
| Punctuation outside `$...$` | ❌ missing | B13 detector added + run | ✅ |
| `\text{...}` for prose inside math | ❌ missing | no reliable detector (can't tell prose from symbols) | ❌ |

### LaTeX §2 — Fractions

| Rule | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| No slash fractions `a/b` (use `\frac`) | ❌ wrong | auto-rewrite of safe single-operand cases (subscripts, `\omega L_0/C_{A0}`, `F/A`); exponents `^{1/2}`, unit slashes `m/s`, chains `a/b/c` left intact; B4 flags residue | ✅ |

### LaTeX §5 — Calculus & compound units

| Rule | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| Upright `\mathrm{d}` derivatives | ❌ missing | B14 detector added + run | ✅ |
| Thin space before differential | ❌ missing | B15 detector added + run | ✅ |
| Compound units as negative powers | ⚠️ partial | `answer_unit` auto-converted (`m/s^2`→`m s^-2`); B4b enforced | ✅ |

### LaTeX §4 / §9 — Functions

| Rule | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| Standard trig/hyperbolic (`\sin`…) | ❌ missing | B16 detector added + run | ✅ |
| Standard `\ln`/`\exp`/`\log` | ❌ missing | B17 detector added + run | ✅ |

### LaTeX §3 / §7 / §8 — Vectors, alignment, scripts, brackets

| Rule | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| Vectors `\mathbf`/`\mathbb`/`\mathcal` | ❌ missing | unenforceable heuristically (cannot infer which symbols are vectors) | ❌ |
| `align`/`align*` not nested in `$...$` | ❌ missing | B20 detector added (ERROR) + run | ✅ |
| Multi-letter sub/superscripts in `\mathrm` | ❌ missing | B18 detector added + run | ✅ |
| Scalable brackets `\left(..\right)` | ❌ missing | B19 detector added + run | ✅ |
| Line breaks via `\\` | ❌ wrong | prose steps keep `\n` (matches the authoritative example); `\\` is for in-math `align`, now checked by B20 | ➖ |

### LaTeX §6 / §12 — Final answer, steps, key points

| Rule | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| Final answer inline `$...$` | ❌ wrong | `ensure_inline_answer` wraps; A14 enforced on the emit | ✅ |
| Final answer single, < 50 chars | ⚠️ partial | A3 enforced on the emit (formatter already guards) | ✅ |
| Numbered `Step N:` headers | ✅ compliant | (already guaranteed by `_deterministic_solution_steps`) | ✅ |
| Key points 3–5 | ⚠️ partial | `title_case_points` caps at 5; KP_count enforced; author path guarantees ≥3 | ✅ |
| Key points Title Case, topic-names | ❌ wrong | auto Title-Cased at emit; author uses `_to_title_case` | ✅ |

### Guidelines §3 / §6 — Structure & metadata

| Rule | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| `question_type` ∈ {numerical, latex_formula, mcq} | ❌ wrong | `classify_question_type` maps `essay-style`→`latex_formula`; enrich lane updated; QTYPE_enum enforced | ✅ |
| Single primary question | ⚠️ partial | A1 enforced on the emit (plus upstream structural drop) | ✅ |
| No proof/judgment/subjective | ⚠️ partial | A12 enforced on the emit | ✅ |
| No fenced code (``` / `~~~`) | ⚠️ partial | auto-stripped in `normalize_text`; B7 enforced | ✅ |
| SI answer unit | ⚠️ partial | A4 denylist + A4b allowlist enforced; `answer_unit` normalized | ✅ |
| MCQ exactly 10 (A–J) | ✅ compliant | (already enforced by schema + A9) | ✅ |
| MCQ correct in box A; final = letter | ⚠️ partial | deterministic path produces no MCQ; distractor generation out of scope | ➖ |
| MCQ < 40% / numerical+formula > 60% (set-level) | ❌ missing | `audit_question_type_mix()` + pipeline-summary hook | ✅ |
| Primary + Secondary discipline separate | ❌ wrong | per-case template uses the client's single `{name}` slot (primary-first); split is emitted in `samples.json` per the guideline | ➖ |
| Level ∈ {Undergraduate, Graduate} | ❌ wrong | `coerce_level_name` at emit + LEVEL_enum check | ✅ |
| Output usable JSON/JSONL | ✅ compliant | (already valid JSON; key-set test-enforced) | ✅ |

### LaTeX §11 — Chemistry (mhchem)

| Rule | Status before | Fix applied | was_fixed? |
|---|---|---|:---:|
| `\ce{...}` for species/reactions | ❌ missing | B21 detector added + run (N/A to physics content, but now covered) | ✅ |

---

## 3. Concrete deviations in the example (`labs_phy_phase3_0015.json`) — and their fix

| # | Deviation (quoted) | Fix | was_fixed? |
|---|---|---|:---:|
| 1 | `question_type: "essay-style"` | coerced to `latex_formula` | ✅ |
| 2 | `final_answer: "\frac{C_{A0}^2}{\omega L_0}"` (no `$`) | wrapped → `$\frac{C_{A0}^2}{\omega L_0}$` | ✅ |
| 3 | `knowledge_points` sentence-case (`"Magnetoacoustic waves"`, …) | Title-Cased (`Magnetoacoustic Waves`, …) | ✅ |
| 4 | Slash fractions `B_0 r / L_0`, `r/L_0`, `\omega L_0 / C_{A0}` | rewritten to `\frac{...}{...}` (verified `\frac` `0→3` in `input_text`) | ✅ |
| 5 | `($r=0$)` (no `=` spacing) | → `($r = 0$)` | ✅ |
| 6 | `discipline: {"name": "Physics, Plasma Physics, Magnetized Plasma"}` | platform single slot (primary-first); split in `samples.json` | ➖ |
| 7 | `level: {"name": "Doctorate"}` | coerced to `Graduate` | ✅ |
| 8 | nine steps joined by `\n`, zero `\\` | prose `\n` retained (matches the example); in-math `\\`/`align` covered by B20 | ➖ |
| 9 | products by juxtaposition; `4 L_0` plain space | juxtaposition kept (standard); bare `*` flagged | ➖ |

---

## 4. Example-vs-code divergences (the emitter is now spec-correct)

The example is the **client-submitted shape** (only field *names* are test-enforced). After this pass the **emitter** produces spec-correct values; the example file itself stays as the platform reference.

| Field | Example file | Emitter now produces | was_fixed? |
|---|---|---|:---:|
| `final_answer` | bare `\frac{…}` | `$\frac{…}$` (inline) | ✅ |
| `question_type` | `"essay-style"` | `numerical`/`latex_formula`/`mcq` | ✅ |
| `level.name` | `"Doctorate"` | `Undergraduate`/`Graduate` | ✅ |
| `status` | `"Submitted"` | `""` (platform sets it downstream) | ➖ |
| `model[].id`, `frontier_*`, `total_*` | platform ids | hard-coded bookkeeping (non-spec) | ➖ |

---

## 5. Files changed

| File | Change |
|---|---|
| `alibaba_physics/normalize.py` | **new** — deterministic spec fixers (frac/`=`/dash/fence/inline-answer/units/title-case/level/qtype) |
| `alibaba_physics/latex_rules.py` | +11 detectors (B11–B21), SI allowlist (A4b), `validate_template_object()` |
| `alibaba_physics/template_export.py` | normalize all authored fields in `build_template_object`; validation sidecar in `write_template_file`; `audit_question_type_mix()`; enrich vocab `essay-style`→`latex_formula` |
| `alibaba_physics/author.py` | deterministic key points use `_to_title_case` |
| `tracer_process/processes/physics/pipeline_alibaba_physics.py` | run-summary MCQ/numerical ratio report |
| `alibaba_physics/tests/test_normalize.py` | **new** — 13 tests (normalizers + emit integration + ratio audit) |

---

## 6. Remaining (deliberately not auto-changed)

- **`\text{}`-in-math (§1) and vectors `\mathbf` (§3)** — not enforceable deterministically without semantic knowledge of which symbols are prose/vectors; left for the LLM authoring/QA lane.
- **MCQ option surfacing / correct-in-A (§3.3b)** — the physics deterministic path never emits MCQ; would need a distractor generator (out of scope for this pilot).
- **Discipline split & `\\` line breaks** — intentionally kept to match the client platform's per-case template shape (the split *is* emitted in the guideline `samples.json`).
- **`\times`-as-default** — symbol juxtaposition retained as standard physics notation; bare `*` is flagged.

These are recorded (not silently dropped): every emitted template now gets a `<case_id>.violations.json` sidecar listing any residual LaTeX/structural items for human QA.

---

## Appendix — the two output shapes (unchanged)

1. **Per-case `results.json` template** (this report's subject) — `output_template/labs_phy_phase3_0015.json`, built by `template_export.py`; aggregated into `stumped_v1.json`.
2. **PDF guideline sample row** — `schema.py::to_pdf_sample_dict()` → `samples.json`/`.jsonl` (splits Primary/Secondary discipline per the guideline). Same LaTeX normalization now applies upstream via the authored `AlibabaQA`.
