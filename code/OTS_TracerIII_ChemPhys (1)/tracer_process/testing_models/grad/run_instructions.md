# Grad stump audit — complete run instructions

**Read this file top to bottom before doing anything.** It assumes you know nothing about this work.
Written 2026-08-10 by the session that started the run and hit the per-session subagent cap.

---

## 0. First actions, in order

1. **Check your memory directory.** `C:\Users\ISR831\.claude\projects\C--Users-ISR831-Documents-git-tracer-iii\memory\`
   — read `MEMORY.md`, then at minimum these entries:
   - `project_grad_stump_audit.md` — this run
   - `project_phd_stump_audit_1000.md` — the completed phd run this mirrors
   - `feedback_blocker_threshold_judgment.md` — how to call blockers
   - `feedback_stressor_not_defect.md` — stressors are design, not defects
2. **Confirm session settings** with the user if not already set: `/model opus`, `/effort max`.
3. **Check the subagent budget.** This job needs ~150 agent spawns. The default cap is **200 per
   session, cumulative** (it does NOT refill as agents finish). If `CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION`
   was not raised, you will run out partway — plan to hand off again, and say so up front.
4. **Run the state commands in §5** before launching anything. Never re-run completed work.

---

## 1. What this is

TRACER generates RLVR physics training cases. A "stumped" case is one a frontier model got wrong.
Before such a case is used for training, we must know whether the model was *actually* wrong or
whether the **case itself** is broken (bad ground truth, ambiguous question, wrong units).

You are auditing the **first 1000 cases** of
`tracer_process/testing_models/grad/stumped_physics_grad.json` (3696 records; the first 1000 are
already split into `audit/chunks/`).

**Grading contract:** the model passes if within **1% relative** of `final_answer`. `final_answer`
is therefore the *entire graded surface* — a wrong intermediate step inside `solution_process` is
cosmetic and must never, on its own, condemn a case.

Case record fields you care about: `case_id`, `input_text` (the prompt the model saw),
`solution_process` (the golden derivation), `final_answer` (graded GT), `answer_unit`.

---

## 2. Owner's standing rules — these are binding

1. **PhD-level physics.** Derive independently. **Never do arithmetic in your head** — every numeric
   evaluation goes through `python3 -c` / the venv python via Bash.
2. **Stressors and distractors are deliberate.** Prompts contain planted traps: superseded "older
   measurement" values, authority insertions ("Sze quotes…"), irrelevant constant dumps, red-herring
   geometry, cognitive diversions ("before computing, envision…"). These are traps **for the model**.
   A planted inconsistent value is a defect **only if the golden itself consumed the wrong one**.
   Never propose a "fix" that deletes a stressor.
3. **Grade on `final_answer`, and only on `final_answer`.** The model is scored solely on landing
   within 1% of it. So if the question is answerable and `final_answer` is correct, **the case is OK
   even when steps along the way in `solution_process` are wrong** — a bad intermediate, a
   mislabelled step, a cosmetic slip. Those are MINOR at most, never a blocker on their own. This is
   the single most common reason a first-pass blocker gets overturned.
4. **Be highly positive of your blockers.** Killing a usable case is as damaging as keeping a broken
   one — it discards a real stump *and* inflates the apparent defect rate.
5. **Credit efficiency is a hard requirement.** A previous run exhausted the owner's credits. Rules:
   - each agent reads **exactly two small files** — a rubric and its own packet;
   - never feed an agent the equations library, the DKG, the authoring spec, or any other JSON;
   - never re-run a chunk/packet that already has output.
6. **The ~10% blocker threshold is what we hope to achieve — it is NOT the target of the
   examination.** Below 10 = perfect, above 20 = we work it out. **Be as honest as possible:** report
   the number the physics actually produces. Do not soften real blockers to get under 10; do not
   manufacture blockers to look rigorous; do not tune toward the phd run's number or any other prior
   round. Knowing the true rate is the entire point — a wrong number that looks good is worthless.
7. **Deliver the whole thing.** Both reports (§7), not just the audit.

---

## 3. Environment facts you need

| Thing | Value |
|---|---|
| Repo root | `C:\Users\ISR831\Documents\git\tracer-iii` |
| Python | `.venv/Scripts/python.exe` (bare `python` is NOT on PATH) |
| Unicode | prefix commands with `PYTHONIOENCODING=utf-8` when printing physics text, or you get `UnicodeEncodeError` on cp1252 |
| Audit dir | `tracer_process/testing_models/grad/audit/` |
| Concurrency cap | **20 agents at once** |
| Spawn cap | **200 per session, cumulative** |
| Corpus (stage 3 only) | `data/File/physics_functions_01-06-2026.py` — **25 MB, NEVER read it, grep only** |
| Authoring spec (stage 3) | `config/rcgs_v2_system_prompt_physics.md` |
| Audit gates (stage 3) | `scripts/generate_rlvr_cases_physics.py` |

---

## 4. Directory layout

```
tracer_process/testing_models/grad/
├── stumped_physics_grad.json      # source, 3696 records (untracked — 53 MB)
├── run_instructions.md            # this file
├── report_physics.md              # deliverable 1 (auto-generated)
├── report_fix.md                  # deliverable 2 (auto-generated)
├── corpus_equation_defects.md     # deliverable 3 (auto-generated, if repeat offenders)
└── audit/
    ├── RUBRIC.md                  # stage 1 rubric (frozen — DO NOT EDIT MID-RUN)
    ├── ADJUDICATION.md            # stage 2 rubric
    ├── ATTRIBUTION.md             # stage 3 rubric (root cause)
    ├── CLASSIFY.md                # stage 3 rubric (problem class)
    ├── RESUME.md                  # short-form resume brief
    ├── PROGRESS.md                # auto-generated ledger — regenerate, never hand-edit
    ├── _ids.json                  # the 1000 case ids, in chunk order
    ├── chunks/p_001.json … p_100.json    # 10 cases each
    ├── out/o_NNN.md               # stage-1 findings
    ├── adj/in/a_gNNN.json         # stage-2 packets (grouped, 4 blockers each)
    ├── adj/out/v_gNNN.md          # stage-2 verdicts
    ├── attr/in/t_NNN.json         # stage-3 attribution packets (11 cases each)
    ├── attr/out/t_NNN.md          # stage-3 attribution verdicts
    ├── cls/in/c_NNN.md            # stage-3 classifier worksheets
    ├── cls/out/c_NNN.md           # stage-3 class assignments
    ├── audit_lib.py               # shared md parser used by every script below
    ├── sync_tally.py              # tally stage 1+2 → PROGRESS.md
    ├── build_adj_packets.py       # build stage-2 packets; --status shows pending
    ├── build_attr_packets.py      # build stage-3 packets (--attr) and worksheets (--cls)
    ├── make_report.py             # → report_physics.md
    └── make_fix_report.py         # → report_fix.md + corpus_equation_defects.md
```

**Why the rubric must not change mid-run:** 32 chunks were already graded against the current
`RUBRIC.md`. Editing it makes the remaining 68 incomparable to them.

---

## 5. State commands — run these first, every time

```bash
cd C:/Users/ISR831/Documents/git/tracer-iii

# stage 1 status; writes PROGRESS.md
.venv/Scripts/python.exe tracer_process/testing_models/grad/audit/sync_tally.py

# stage 2: pack any new blockers into grouped packets, then show pending vs done
.venv/Scripts/python.exe tracer_process/testing_models/grad/audit/build_adj_packets.py --group 4
.venv/Scripts/python.exe tracer_process/testing_models/grad/audit/build_adj_packets.py --status

# stage 3 (only once stages 1+2 are complete)
.venv/Scripts/python.exe tracer_process/testing_models/grad/audit/build_attr_packets.py --attr --cls
```

Stage-2 packets are **grouped**: up to four flagged cases per packet (`a_gNNN.json` → `v_gNNN.md`),
filled in chunk order regardless of origin chunk. One packet per chunk costs ~3× the subagent
spawns for the same work, and the cap is the binding constraint. `--per-chunk` restores the old
layout; the four chunk-shaped verdicts already on disk (`v_002/003/009/012.md`) stay valid either
way, because every script keys on **case id**, not on packet name.

`PROGRESS.md` gives you:
- **chunks still to run** → launch one stage-1 agent each
- **chunks written but incomplete** (fewer than 10 graded cases = truncated mid-write) → re-run those
- current OK / MINOR / BLOCKER counts and the stage-2 overturn rate

---

## 6. How to run it — waves of 20

Launch agents with the Agent tool, `subagent_type: general-purpose`, in the background.
**Keep 20 in flight.** As each completion notification arrives, launch a replacement.

### Wave discipline
- Do **not** launch more than 20 at once — excess calls are rejected outright, not queued.
- Prioritise **stage 1** until it is complete; run stage-2 packets in whatever slots are free.
- After each batch of completions: re-run `sync_tally.py` and `build_adj_packets.py`.

### Two traps that will bite you
1. **A completion notification can arrive seconds before the agent's file lands on disk.** Never
   treat a notification as proof of output. `sync_tally.py` reads the filesystem — trust it, and
   re-run it a moment later if a chunk looks missing.
2. **An agent can finish with no file at all.** `PROGRESS.md` will list that chunk as missing; just
   relaunch it. This actually happened (chunk 026 was slow, others died silently).

### Stage-1 agent prompt — use VERBATIM, substituting NNN

```
Read the rubric, then audit your chunk. Read ONLY these two files; do not read anything else in the repo (no equation library, no DKG, no other JSON), and do not search the codebase.

RUBRIC: C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\testing_models\grad\audit\RUBRIC.md
CHUNK (10 cases): C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\testing_models\grad\audit\chunks\p_NNN.json

The rubric requires a mandatory debunking pass before any BLOCKER — a second independent derivation plus the three overturn tests. Follow it.

Write your findings, in the rubric's exact per-case format, to:
C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\testing_models\grad\audit\out\o_NNN.md

Then reply with ONLY one line: `case_id=VERDICT; case_id=VERDICT; ...`
```

### Stage-2 agent prompt — use VERBATIM, substituting NNN

```
You are adjudicating stage-1 BLOCKER verdicts from a physics case audit. Read ONLY these two files; do not read anything else in the repo (no equation library, no DKG, no other JSON) and do not search the codebase.

RUBRIC: C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\testing_models\grad\audit\ADJUDICATION.md
PACKET: C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\testing_models\grad\audit\adj\in\a_gNNN.json

Each flagged case comes with the stage-1 finding, including the `debunk:` line recording the refutation stage 1 already attempted. Attack from a DIFFERENT angle than that one. Your job is to try to REFUTE each blocker, per the rubric.

Write your verdicts, in the rubric's exact per-case format, to:
C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\testing_models\grad\audit\adj\out\v_gNNN.md

Then reply with ONLY one line: `case_id=UPHELD|OVERTURNED→OK|OVERTURNED→MINOR; ...`
```

**Every stage-1 BLOCKER must be adjudicated.** Stage-1 agents already self-refute, but that does not
replace an independent check — see §9.

---

## 7. Stage 3 and the reports

The phd run's `ATTRIBUTION.md`, `build_attr_packets.py`, `make_report.py` and `make_fix_report.py`
were deleted along with `phd/audit/`. **They have been rebuilt for grad** (2026-08-10) and are in
`audit/`, together with `CLASSIFY.md` and the shared parser `audit_lib.py`. The two surviving phd
reports show what the output should look like — read them for structure only:
`../phd/report_physics.md`, `../phd/report_fix.md`, `../phd/corpus_equation_defects.md`.

Order of operations once stages 1+2 are complete:

```bash
.venv/Scripts/python.exe .../audit/build_attr_packets.py --attr --cls   # packets + worksheets
#   → launch one agent per attr/in/t_NNN.json with ATTRIBUTION.md
#   → launch one agent per cls/in/c_NNN.md      with CLASSIFY.md
.venv/Scripts/python.exe .../audit/make_report.py       # → report_physics.md
.venv/Scripts/python.exe .../audit/make_fix_report.py   # → report_fix.md + corpus_equation_defects.md
```

`make_fix_report.py` picks up per-class remediation prose from `audit/fixes_prose.md` if it exists
(one `## <class name>` section per class); without it, the report falls back to the aggregated
per-case `upstream_fix` lines, so it is never empty. It also re-checks the gate-inventory drift
itself, directly against the spec and the generator — that number is computed, not agent-reported.

### 7a. Stage 3 — root-cause attribution

For every **upheld** defect, assign one primary code (and a secondary where blame is shared):

| Code | Meaning |
|---|---|
| `CORPUS-EQ` | the library function computes wrong physics — GT wrong at source |
| `CORPUS-DOC` | function correct, but its docstring/units/param naming misled the case author |
| `SPEC-GAP` | the authoring spec never *requires* the thing whose absence broke the case |
| `GATE-MISS` | an existing audit gate should have caught it and didn't — **must name the C-number and why it failed to fire** |
| `GATE-ABSENT` | no gate covers this failure mode; a new check is needed |
| `FABRICATOR` | equations/spec/gates fine; the chosen input values made the case unusable |

Hard rules for attribution agents:
- **Never read the 25 MB corpus.** Grep for `def <name>` and read a ±40-line window.
- **Never read the spec or generator end to end.** Grep for the gate ID, read the block.
- **A cited gate must be verified** by grepping its implementation. An unverified C-number is
  disallowed — say `GATE-ABSENT` instead.
- Build small self-contained packets (~11 cases each) so no agent re-reads a big file.

**Known from the phd run** (expect similar, verify don't assume): `GATE-MISS` 48%, `CORPUS-EQ` 25%,
`CORPUS-DOC` 19%, `FABRICATOR` 7%, `SPEC-GAP` ~0. Also verified there: the spec documents 41 gates
(C1–C30, C34, C36–C45) while the generator references 48 (adds C31, C32, C33, C46, C47, C48, C50) —
seven gates run undocumented. Re-check whether that drift still holds.

### 7b. `report_physics.md` — the evidence report

Write to `tracer_process/testing_models/grad/report_physics.md`:
- headline counts: cases graded, OK / MINOR / raw BLOCKER, adjudicated, overturned, **confirmed
  unusable**, true blocker rate;
- **table of every unusable case**: case | problem class | problem | required fix | equations used;
- **summary table of problem classes** with counts and shares;
- a table of the **overturned** cases (kept in the corpus) so the false-positive pattern is visible.

**Do not classify problem classes with keyword matching.** It was tried on phd and failed twice —
the rubric forces every verdict to *discuss* stressors, so words like "stale" appear even when the
stressor is being exonerated. Use 1–2 agents reading a compact worksheet of `defect:`/`fix:` lines
and assigning one class each from a fixed taxonomy.

### 7c. `report_fix.md` — the remediation report

Write to `tracer_process/testing_models/grad/report_fix.md`:
- the attribution rollup from §7a;
- **fixes by failure class**, ordered by yield, each aimed at the **upstream artefact** (corpus fix,
  spec rule, or specific gate) rather than at individual cases — patching cases one by one leaves
  the generator free to reproduce them next run;
- a collapsible per-class table of that class's cases (problem + required fix);
- a suggested order of work.

Also produce a per-function corpus defect list (like `../phd/corpus_equation_defects.md`) if the
attribution surfaces repeat-offender functions — on phd, 8 functions caused a quarter of all corpus
defects, which was the cheapest high-yield fix available.

---

## 8. Final state — RUN COMPLETE (2026-08-10)

All three stages finished in the second session. Regenerate with §5 to verify.

- **Stage 1: 100/100 chunks, 1000 cases** — 660 OK / 223 MINOR / **117 BLOCKER (11.7% raw)**
- **Stage 2: 117/117 adjudicated** — 108 upheld, **9 overturned (7.7%)**
- **Stage 3: 108/108 attributed and classified**
- **True blocker rate: 10.8%**

Deliverables written: `report_physics.md`, `report_fix.md`, `corpus_equation_defects.md`.

Cost: 115 subagent spawns (68 stage-1 + 28 stage-2 + 11 attribution + 2 classifier + 3 remediation
synthesis) — inside the 200 cap, because stage-2 packets were regrouped from one-per-chunk to four
blockers per agent (§5).

---

## 9. The open question this run existed to answer — ANSWERED

The phd run scored **17.6% raw → 15.9% confirmed**, with a **10% stage-2 overturn rate**.

For grad, the owner asked that the stage-1 audit agents also carry the debunking-agent guidance — so
`RUBRIC.md` contains a **mandatory refutation pass** before any BLOCKER, with a required `debunk:`
output field. The hypothesis was that this would make stage-1 blockers more reliable.

| Run | Raw blocker rate | Stage-2 overturn rate | Confirmed rate |
|---|---:|---:|---:|
| phd (no debunk pass in stage 1) | 17.6% | 10% (17/176) | 15.9% |
| **grad (debunk pass in stage 1)** | **11.7%** | **7.7% (9/117)** | **10.8%** |

**Verdict: the merged rubric held up — keep it, and port it to phd and chemistry.** Stage-1 blockers
came out *slightly more* reliable, not less (7.7% vs 10% false-positive rate), while the raw rate
fell by a third. The alarming **38% overturn rate seen at n=8 in the first session was sampling
noise**: it decayed monotonically as adjudications accumulated (38% → 8% → 6% → 7.7% final). Do not
read an overturn rate below n≈40.

One caveat worth carrying forward: a lower raw rate plus a lower overturn rate cannot by itself
distinguish "the rubric made graders more accurate" from "the rubric made graders more reluctant."
The grad and phd case pools are different draws, so the two runs are not a controlled comparison.
What is solid is that the debunk pass did not *degrade* stage-1 reliability, which is what the
change was on trial for.

---

## 10. Hard-won cautions

- **`phd/audit/` was deleted between sessions.** Its reports survived; every raw verdict and script
  did not. **Commit `grad/audit/` early** — it is currently untracked.
- The first grad session hit the 200-spawn cap at 32/100 chunks. Budget ~150 spawns for the rest
  (68 stage-1 + ~36 stage-2 + ~15 stage-3 + 2 classifiers).
- Do not do the audit by hand to work around the cap. It burns context for a few cases and cannot
  finish the job; hand off to a fresh session instead.
- Agents occasionally return a case-id list wrapped in backticks or with stray formatting — the
  parsers tolerate it, but always verify counts from `PROGRESS.md`, not from the chat.
