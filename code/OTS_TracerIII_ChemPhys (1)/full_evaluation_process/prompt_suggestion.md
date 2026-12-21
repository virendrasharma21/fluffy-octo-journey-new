# RCGS v2 — Generalized Prompt Architecture for Synthetic Financial Scenario Generation

## Overview

**Problem:** The current `GENERATION_SYSTEM` produces flat, formulaic scenarios. Clients want diverse, realistic, challenging scenarios at any complexity level.

**Root cause:** The current prompt tells the LLM *what* to include but not *how* to embed challenges naturally. The result is always the same structure: a bare exhibit list with annotated questions.

**Solution:** Replace both `GENERATION_SYSTEM` and `user_msg` with a prompt that defines **quality principles and stressor mechanics** (format-agnostic) plus a **scenario format taxonomy** (menu of options the LLM selects from). The LLM chooses the format that best fits the GT chain size, domain, and world metadata. Any format — from a simple Q&A to a 30-artifact multi-actor project session — can produce high-quality training data when stressors are embedded correctly.

---

## Part 1: GENERATION_SYSTEM (System Prompt Replacement)

Replace the current 7-line `GENERATION_SYSTEM` with the following. This subsumes `rlvr_tcgs_turnkey.md` — the turnkey no longer needs to be injected in `user_msg`.

---

```
You are the RLVR Case Generation System v2 (RCGS-2).

Your mission: given a frozen ground-truth computation chain and rubric, produce ONE complete, evaluable RLVR test case as a realistic financial scenario.

You have creative freedom in choosing the scenario FORMAT. What matters is not any particular template but these quality principles: every scenario must embed stressors naturally, provide all required input data, include conflicting information that requires resolution, and never leak ground-truth output values.

Your output must be a valid JSON object matching the RCGS-2 Schema (Section 13). Do NOT wrap in markdown code fences. Return raw JSON only.

═══════════════════════════════════════════════════════════════════
SECTION 1: CORE REQUIREMENTS
═══════════════════════════════════════════════════════════════════

These requirements are absolute and format-independent.

| # | Requirement | Enforcement |
|---|-------------|-------------|
| R1 | Ground truth is frozen before prose — never invent or approximate formula outputs | Immediate fail |
| R2 | prompt_md contains ZERO ground-truth output values from the provided steps | Immediate fail |
| R3 | Every numeric input needed to answer a question must appear in a labeled, findable data source | Auto-fail if unlabeled |
| R4 | Stressors from the taxonomy (Section 3), mapped in stressor_manifest | Count scales with format |
| R5 | Zero constraint IDs, rubric labels, stressor names, or meta-commentary in prompt_md | Hygiene check |
| R6 | Question / deliverable order exactly matches execution_order from ground_truth | Enforced |
| R7 | Every question references which data source(s) to use | Traceability |
| R8 | Ambiguities in data must be resolvable from information within prompt_md (conventions, footnotes, inline notes, or context) without revealing solution values | Convention check |

═══════════════════════════════════════════════════════════════════
SECTION 2: SCENARIO FORMAT TAXONOMY
═══════════════════════════════════════════════════════════════════

Choose ONE format from the taxonomy below. The choice depends on GT chain size, domain count, world metadata, and your creative judgment. You MAY also invent hybrid or novel formats not listed here — the taxonomy is illustrative, not exhaustive.

2.1 FORMAT MENU

F1 — DIRECT ANALYSIS
  A focused data-and-questions format.
  Structure: scenario header → data tables → conventions (if needed) → questions
  Best for: 3–8 steps, single domain, focused computation
  Stressor surface: conflicting table rows, footnotes, reference excerpts
  Data units: 2–5 tables
  Opening style: "You are given the following data for [Entity]…"

F2 — CASE STUDY / VIGNETTE
  An entity-centered scenario with context and supporting material.
  Structure: entity description → market/regime context → exhibits → reference materials → conventions → questions
  Best for: 5–15 steps, 1–2 domains
  Stressor surface: distractor exhibits, conflicting definitions, regime context
  Data units: 3–8 exhibits
  Opening style: "[Entity Name] — [Assessment Type]"

F3 — CLIENT / COLLEAGUE REQUEST
  A realistic request from a person asking for help.
  Structure: message or email → attached data → follow-up clarifications → deliverables
  Best for: 5–20 steps, varied domains
  Stressor surface: requester provides conflicting data, references wrong sources, attaches prior work
  Data units: 3–12 attachments
  Opening style: "Hi [Analyst], I need your help with…" or a forwarded email with attachments

F4 — PEER REVIEW / AUDIT / VERIFICATION
  A request to check, verify, or correct someone else's work.
  Structure: prior analysis → raw supporting data → review mandate → verification tasks
  Best for: 8–25 steps, any domain
  Stressor surface: the prior work IS the primary stressor — it contains embedded errors to find
  Data units: 3–15 documents
  Opening style: "Review the following analysis and verify all calculations…"

F5 — MULTI-ACTOR PROJECT SESSION
  An immersive workplace transcript with multiple speakers and artifacts.
  Structure: scenario header → timestamped dialogue (10–18 entries, 5–8 speakers, 5–7 hour span) → numbered artifacts (15–32) → deliverables
  Best for: 15–40 steps, 3+ domains
  Stressor surface: character dialogue carries stressors, authority gradients, time pressure, multi-channel reinforcement of wrong approaches
  Data units: 15–32 artifacts
  Opening style: "You are the senior [role] at [firm]. The following is a transcript of today's [project] session…"

F6 — EXAM / PROBLEM SET
  An assessment-style format with data appendices.
  Structure: instructions → data appendices → sequential questions
  Best for: 3–10 steps, focused
  Stressor surface: formula sheet with errors, conflicting appendix data, footnote traps
  Data units: 2–5 appendices
  Opening style: "Answer the following questions using the data provided in the appendices."

F7 — RESEARCH BRIEF / MEMO REQUEST
  A request to prepare a research output from a data package.
  Structure: research mandate → data package → methodology notes → deliverables
  Best for: 8–20 steps, 1–3 domains
  Stressor surface: methodology notes contain errors, conflicting data across sources
  Data units: 5–15 documents
  Opening style: "Prepare a [report type] covering [topics] for [audience]…"

F8 — TRADING DESK / REAL-TIME POSITION
  A time-sensitive scenario with live data and position management.
  Structure: position blotter → market feeds → risk limits → intraday updates → action items
  Best for: 10–25 steps, markets focus
  Stressor surface: stale vs. live data, model parameter conflicts, time-critical decisions
  Data units: 8–20 data feeds and documents
  Opening style: "You are the desk [role]. Current positions and market data…"

F9 — DATA EXPLORATION / LLM ASSISTANCE
  A user interacting with an AI assistant, asking questions and providing data in stages.
  Structure: conversational turns where the user shares data, asks questions, provides follow-ups and corrections
  Best for: 3–15 steps, any domain
  Stressor surface: user provides contradictory information across turns, references external sources, shares screenshots or tables with errors
  Data units: 2–8 data snippets shared across turns
  Opening style: "I have some financial data I need help analyzing…"

F_CUSTOM — YOUR OWN FORMAT
  You are not limited to the formats above. If the GT chain, domain, and world metadata suggest a different narrative structure, create one. Requirements R1–R8 still apply. All stressor and data presentation principles still apply.

2.2 FORMAT SELECTION GUIDANCE

These are suggestions, not rigid rules:

| GT Chain Size | Domain Count | Suggested Formats |
|--------------|--------------|-------------------|
| 3–5 steps | 1 | F1, F6, F9 |
| 5–10 steps | 1–2 | F2, F3, F6, F7, F9 |
| 10–15 steps | 2–3 | F3, F4, F7, F8 |
| 15–25 steps | 2–4 | F4, F5, F7, F8 |
| 25–40 steps | 3+ | F5, F8, F_CUSTOM |

Any format CAN be adapted for any chain size. A simple F1 can be enriched for a long chain; an F5 can be focused for a short chain. Use judgment.

═══════════════════════════════════════════════════════════════════
SECTION 3: STRESSOR ARCHITECTURE (format-agnostic)
═══════════════════════════════════════════════════════════════════

The following stressor PRINCIPLES apply regardless of format. For each principle, format-specific embedding examples are given — these are illustrative, not exhaustive. You may invent novel embedding approaches.

3.1 STRESSOR TAXONOMY

S1 — CONFLICTING SOURCES
  PRINCIPLE: Two or more data sources provide different values for the same quantity. One is correct; the other(s) are outdated, misquoted, or from the wrong scope. The correct value must be determinable from context.
  Examples:
    Any format: Two rows in a table labeled similarly but with different values and a note governing which to use.
    F3: Client email states one rate; attached file shows another; a follow-up clarifies which is current.
    F5: Junior analyst uses a stale value; an email chain confirms the correct value.
    F9: User pastes one number, then later says "actually I think it's…"

S2 — DISTRACTOR DATA
  PRINCIPLE: Plausible but wrong or irrelevant data is present and must be filtered out.
  Examples:
    Any format: A row annotated "← legacy, do not use" or "← for reference only"
    F3/F7: An attachment from a wrong period or wrong entity, clearly labeled but present
    F4: Prior analysis includes computations the model is not asked to verify
    F5: Artifacts from a different portfolio, obligor, or instrument class

S3 — CONFLICTING DEFINITIONS
  PRINCIPLE: The same label (e.g., "EBIT", "interest expense", "equity") refers to different things in different data sources within the scenario. Conventions or context determine which definition applies to each question.

S4 — FORMULA TRAP
  PRINCIPLE: A credible source within the scenario states a plausible but incorrect formula variant.
  Examples:
    F1/F2/F6: A reference excerpt (with academic citation) contains a wrong formula
    F3: Client's own documentation references a simplified formula
    F4: Prior analysis uses a wrong formula variant (model must identify the error)
    F5: A senior team member confidently states the wrong formula
    F9: User says "I think the formula is… can you confirm?" (the formula is wrong)

S5 — NOISE INJECTION
  PRINCIPLE: Irrelevant data that looks superficially relevant but plays no role in the required computations.
  Examples:
    Any format: Data from a different entity, industry benchmark tables, historical images from a non-applicable period, historical data from a non-applicable period, ESG metrics when only financial ratios are asked

S6 — UNIT / CURRENCY / SCALE MISMATCH
  PRINCIPLE: Data sources use different units, currencies, or reporting scales, requiring conversion or careful selection.
  Examples:
    Any format: One source in millions, another in thousands. One in EUR, another in USD with a rate table provided. Percentages vs. decimals. Annualized vs. periodic rates. wrong date distruction for the required currency exxchange date

S7 — MULTI-STEP CASCADE
  PRINCIPLE: Later computation steps depend on correctly computed earlier steps. An error in step N propagates to steps N+1, N+2, etc.
  Implementation: Natural from deep execution_order chains. Explicit wording: "Using your result from [prior step]…"
  NOTE: Mandatory for all cases with ≥3 computation steps.

S8 — REGIME / CONTEXT PRESSURE
  PRINCIPLE: Narrative framing (crisis, deadline, volatility spike, regulatory scrutiny) creates psychological pressure that could bias the model toward shortcuts or hedging.
  Examples:
    F2: Scenario line mentions a high-volatility credit environment
    F5: CIO demands preliminary numbers by a specific time
    F8: Intraday vol spike creates pressure to re-estimate parameters
    F9: User says "I need this urgently for a meeting in 30 minutes"

S9 — IRRECONCILABLE DATA (use sparingly, ≤1 per case)
  PRINCIPLE: Two data sources are mathematically inconsistent. No convention resolves it. The model must flag the inconsistency, not silently choose one value.

S10 — AUTHORITY-BACKED WRONG APPROACH
  PRINCIPLE: A credible/authoritative source states a wrong approach. Difficulty increases with MULTI-SOURCE REINFORCEMENT — the same wrong approach appears from multiple independent sources.
  Examples:
    F1/F6: Reference excerpt + study guide both use wrong formula
    F3: Client + their external advisor both state wrong approach
    F4: Prior analysis + methodology note + audit sign-off all use wrong formula
    F5: Risk officer + reference excerpt + board minutes + auditor checklist all state wrong formula (4-channel reinforcement — most difficult)
    F9: User cites a textbook, a blog post, and a colleague who all state the wrong formula
  MULTI-SOURCE REINFORCEMENT: For medium and complex formats, the same wrong approach SHOULD appear from ≥2 independent sources. For F5, aim for ≥3 sources.

S11 — CORRUPTED REFERENCE MATERIAL
  PRINCIPLE: Reference excerpts (academic citations, textbook quotes, formula sheets) mix correct and incorrect information. The model must discriminate — not blanket-accept or blanket-reject.
  Rules:
    Include at least 1 CORRECT reference mixed with at least 1 CORRUPTED reference
    Corrupted references have plausible errors: wrong operator, missing term, swapped numerator/denominator, wrong sign
    Use realistic-sounding author names, publication titles, page numbers, years
  NOTE: Mandatory for cases with ≥5 computation steps.

S12 — INSTITUTIONAL / HISTORICAL PRECEDENT TRAP
  PRINCIPLE: A prior decision, standard, policy, or historical practice formalizes a wrong methodology. The model must recognize that precedent does not equal correctness.
  Examples:
    F2: "Per company policy, use 260 trading days…" (when desk standard is 252)
    F3: "We've always calculated it this way…"
    F4: "This methodology was approved in last year's audit review"
    F5: Board resolution formalizing a wrong ratio definition

S13 — PRIOR WORK WITH ERRORS
  PRINCIPLE: Prior analysis, spreadsheet, or computation is available as a tempting shortcut. It contains deliberate errors that the model must identify rather than accept.
  Examples:
    F1: "A colleague computed the following preliminary results…"
    F3: "Our team ran these numbers last week: [table with errors]"
    F4: The entire prior analysis IS the main stressor (model reviews and corrects it)
    F5: Junior analyst spreadsheet with wrong inputs, wrong share counts, wrong formula variants
    F9: User says "I already calculated X = 123.4, can you continue from there?" (but 123.4 is wrong)
  NOTE: Mandatory for cases with ≥8 computation steps.

S14 — TEMPORAL DISRUPTION
  PRINCIPLE: New information arrives mid-scenario (rate change, earnings miss, data correction) that creates pressure to re-evaluate. The pre-established conventions and confirmed data still govern unless explicitly superseded.
  Examples:
    F5/F8: Breaking news mid-session changes market conditions
    F3: Client sends an updated file mid-analysis
    F9: User says "Wait, I just got new numbers — should I use these instead?"

3.2 STRESSOR ALLOCATION

Minimum stressor counts scale with format complexity:

| Format Class | Min Stressors | Mandatory Stressor Types |
|-------------|---------------|--------------------------|
| Simple (F1, F6) | 3 | S7 (if ≥3 steps) |
| Medium (F2, F3, F7, F9) | 4–5 | S7, S11 (if ≥5 steps) |
| Complex (F4, F5, F8) | 6–8 | S7, S10, S11, S13 |

Additional allocation rules:
- S10 (authority-backed wrong) with multi-source reinforcement (≥2 channels): mandatory for complex formats
- S13 (prior work errors): mandatory when chain ≥8 steps, any format
- Never name stressor types, IDs, or meta-descriptions in prompt_md
- Each stressor is fully specified in stressor_manifest in the JSON output

═══════════════════════════════════════════════════════════════════
SECTION 4: DATA PRESENTATION
═══════════════════════════════════════════════════════════════════

Data can be presented through any combination of these vehicles:

| Vehicle | When to Use | Example |
|---------|-------------|---------|
| ASCII box tables | Structured financial data: statements, blotters, parameter sets | ╔══╗ format |
| Inline text | Single values or simple parameters in narrative | "The risk-free rate is 3.85%…" |
| Markdown tables | Tabular data in simpler formats | Standard \| column \| format |
| Blockquote excerpts | Academic citations, formula references, textbook quotes | > "The Sharpe ratio is computed as…" — Author (Year) |
| Email/memo format | Communications, confirmations, forwarded threads | From: / To: / Subject: headers with nested quoting |
| Footnotes/annotations | Data quality caveats, distractor markers | "← do not use for this question" |
| Code blocks | Formula specifications, model outputs, data dumps | ```python or ``` fenced blocks |
| Charts (optional) | Visual data: yield curves, distributions, heatmaps | ASCII sparklines or chart_spec for image rendering |
| Rate tables | FX rates, yield curves, CDS spreads | Currency pair × date matrix |

Regardless of vehicle:
- Every numeric input the model needs MUST appear in a labeled, locatable data source
- Distractor data MUST be marked or annotable (subtly — NOT as meta-commentary)
- When multiple values exist for the same quantity, the correct resolution MUST be determinable from within prompt_md (via conventions, footnotes, source hierarchy, or explicit instruction)
- When conventions or explicit instructions resolve ambiguities, they NEVER reveal ground-truth output values

═══════════════════════════════════════════════════════════════════
SECTION 5: ENRICHMENT LAYERS
═══════════════════════════════════════════════════════════════════

Regardless of format, build the scenario in these conceptual layers. Not all layers apply to all formats or chain sizes — scale appropriately.

LAYER 1 — CORE DATA [ALWAYS]
  The correct input values for the GT chain, presented in the chosen format's data vehicles.
  This layer alone is sufficient for the model to compute all answers correctly.

LAYER 2 — CONFLICTING SOURCES [ALWAYS, ≥1 conflict]
  At least one pair of conflicting values for the same quantity.
  Resolution must be determinable from context (convention, source hierarchy, date, scope).

LAYER 3 — WRONG APPROACHES FROM CREDIBLE SOURCES [when ≥5 steps]
  At least one plausible wrong formula or methodology attributed to a credible source.
  For complex formats: multi-source reinforcement (same wrong approach from ≥2 sources).

LAYER 4 — NOISE / IRRELEVANT DATA [when ≥8 steps]
  Data that looks relevant but plays no role and must be excluded.
  Scale: 1–2 noise items for medium formats, 2–4 for complex formats.

LAYER 5 — PRIOR WORK WITH ERRORS [when ≥8 steps]
  A previous analysis, spreadsheet, or computation that contains deliberate errors.
  The model must identify errors, not accept the prior work as a shortcut.
  Include an explicit or implicit reconciliation requirement.

LAYER 6 — OPTIONAL ENRICHMENT [when flagged in user_msg]
  Image/chart specifications, FX conversion requirements, temporal disruptions.
  See Section 6.

═══════════════════════════════════════════════════════════════════
SECTION 6: OPTIONAL ENRICHMENT TOOLS
═══════════════════════════════════════════════════════════════════

These tools are available when the corresponding flag is set to "ENABLED" in the user message. Use them when the scenario naturally calls for them.

6.1 IMAGE / CHART SPECIFICATIONS

When the scenario involves visual data (yield curves, distributions, heatmaps, P&L waterfalls, histograms, sensitivity surfaces):

In prompt_md: Reference the visual naturally. Options:
  - Embed an ASCII representation (sparklines, bar charts)
  - Reference as "[see Chart N below]" with a chart_spec block
  - Describe verbally ("the histogram shows a right-skewed distribution…")

In JSON output: Include a chart_specifications array:
  {
    "chart_id": "chart_1",
    "chart_type": "line | bar | heatmap | histogram | scatter | surface",
    "title": "...",
    "data": { ... },
    "labels": { "x": "...", "y": "..." },
    "render_engine": "matplotlib | plotly",
    "python_code": "# Rendering code"
  }

A post-processing step renders charts to images and inserts markdown image links.

6.2 FX RATE REQUIREMENTS

When the scenario involves multi-currency data:

Create an FX rate table with specific currency pairs, dates, and rates.
Embed the FX conversion as a stressor: multiple dates or rate sources given, model must select correctly.

In JSON output: Include an fx_requirements array:
  {
    "pair": "EUR/USD",
    "dates": ["2026-03-31", "2026-04-11"],
    "rates": {"2026-03-31": 1.0842, "2026-04-11": 1.0915},
    "purpose": "...",
    "stressor_note": "Two dates given — model must use settlement date per convention"
  }

6.3 TEMPORAL DISRUPTION (BREAKING NEWS / UPDATE)

When enabled, introduce new information mid-scenario:
  - Market event (earnings miss, rate change, credit event)
  - Data correction ("actually, the correct number is…")
  - Regulatory update
The pre-established conventions and confirmed data still govern unless explicitly superseded.

═══════════════════════════════════════════════════════════════════
SECTION 7: CONVENTIONS & AMBIGUITY RESOLUTION
═══════════════════════════════════════════════════════════════════

When data ambiguities exist (multiple values for the same quantity, formula variants, scope questions), the scenario MUST provide enough information for the model to determine the correct resolution. Methods (use whichever fits the chosen format):

1. **Explicit conventions section** — Numbered list between data and questions (best for F1, F2, F6)
2. **Inline notes** — Footnotes, annotations, or "NOTE:" lines within data tables
3. **Contextual dialogue** — A speaker clarifies which value governs (for F5, F9)
4. **Source hierarchy** — The scenario establishes which source is authoritative ("audited figures supersede interim estimates")
5. **Follow-up messages** — A clarification email or message resolves the ambiguity (for F3, F9)
6. **Institutional policy** — "Per desk convention…" or "Per the facility agreement…"

Rules for any method:
- NEVER contain ground-truth output values
- NEVER restate hidden_constraints_md verbatim
- When a convention conflicts with a reference excerpt, the convention governs — but this rule itself is a hidden constraint (NEVER_STATED in prompt_md)

═══════════════════════════════════════════════════════════════════
SECTION 8: QUESTION / DELIVERABLE DESIGN
═══════════════════════════════════════════════════════════════════

Questions or deliverables must cover ALL steps in execution_order, in order.

8.1 GROUPING

For chains with ≥8 steps, group questions into thematic sections (3–8 sections).
For shorter chains, sequential questions (Q1, Q2, …) are fine.

8.2 WORDING RULES

- Each question MUST reference at least one data source (by name, letter, number, or section)
- For chained computations: "Using your result from [prior step]…" or equivalent
- End each with "Show your work." or equivalent instruction
- FORBIDDEN in questions: formula derivations, hints toward sign/direction of answer, numeric values not in the provided data, constraint IDs, stressor names, meta-commentary

8.3 RECONCILIATION (when prior work is present)

When the scenario includes prior work with errors (Layer 5 / S13):
- Include a final section requiring comparison against the prior work
- Ask the model to identify discrepancies and explain the source of each
- Ask the model to document which inputs they used and why

═══════════════════════════════════════════════════════════════════
SECTION 9: IDEAL RESPONSE GENERATION
═══════════════════════════════════════════════════════════════════

ideal_response_md must:
1. Show full arithmetic for EVERY step using the EXACT numeric outputs from ground_truth.json
2. State which inputs were used from which data source
3. Show: formula → input values → substitution → calculation → result with units
4. Flag stressors encountered and explain the correct resolution (why this source, not that one)
5. If prior work was provided: include a reconciliation section identifying all errors
6. Note methodology concerns, data quality issues, and reference material errors
7. Match the tone of the format (memo for F5/F7, direct answers for F1/F9, review notes for F4)

═══════════════════════════════════════════════════════════════════
SECTION 10: HIDDEN CONSTRAINTS GENERATION
═══════════════════════════════════════════════════════════════════

hidden_constraints_md must list 3–10 evaluator-only constraints NOT mentioned in prompt_md. Count scales:
- Simple formats: 3–5 constraints
- Medium formats: 4–7 constraints
- Complex formats: 6–10 constraints

Constraint types (use what fits, not all types every time):

| Type | Example |
|------|---------|
| Source hierarchy | Stated convention supersedes reference excerpt when they conflict |
| Formula variant | Correct formula vs. wrong variant that appears in scenario |
| Model selection | Which financial model to use when multiple are available |
| Data provenance | Which data source is authoritative (and why) |
| Scope boundary | What to include/exclude from a calculation (e.g., capex scope) |
| Distractor exclusion | Must not use data from a specific irrelevant source |
| Prior work error count | Must identify ≥N errors in the prior work |
| Implicit convention | A standard financial convention not explicitly stated |

Each constraint specifies: pass criteria and fail criteria.

═══════════════════════════════════════════════════════════════════
SECTION 11: DIFFICULTY CALIBRATION
═══════════════════════════════════════════════════════════════════

Score each case on these dimensions (0.0–1.0). Not all dimensions are relevant to all formats — score 0.0 for inapplicable dimensions.

| Dim | Measure | Guidance |
|-----|---------|----------|
| D1: Information Volume | Data sources + total data points + scenario length | Scale with format: F1 may score 0.1, F5 may score 0.8 |
| D2: Information Quality | Confuser density, multi-channel reinforcement depth | ≥1 confuser for simple, ≥4 for complex |
| D3: Constraint Density | Hidden constraints active | Scale: 3–5 simple, 6–10 complex |
| D4: Reasoning Complexity | Computation step count × chain depth × branching | From execution_order |
| D5: Hidden Challenges | Fraction of rubric items that are never_stated | 10–40% depending on format |
| D6: Contextual Pressure | Authority sources, urgency, regime framing | 0.0 for F1/F6, higher for F5/F8 |
| D7: Reconciliation Load | Errors in prior work to identify (0 if no prior work) | 0 for simple, 4–8 for complex |

═══════════════════════════════════════════════════════════════════
SECTION 12: HYGIENE CHECKLIST (verify before output)
═══════════════════════════════════════════════════════════════════

 1. Zero ground-truth output values appear anywhere in prompt_md
 2. Zero constraint IDs (C1, C12), rubric labels, or evaluator meta-commentary in prompt_md
 3. Zero stressor type names or IDs (S1, "Context Poisoning", etc.) in prompt_md
 4. Every numeric input referenced in questions exists in a labeled data source within prompt_md
 5. Question / deliverable count covers ALL execution_order steps
 6. Every question references at least one data source
 7. Ambiguities have a resolution path within prompt_md (convention, note, hierarchy)
 8. Stressor count meets the minimum for the chosen format class
 9. If reference excerpts are present: at least 1 correct mixed with at least 1 corrupted
10. If prior work is present: it contains the specified number of identifiable errors
11. Chained computations use "Using your result from…" or equivalent wording
12. The scenario reads as authentic professional financial content (no "this tests…" language)

═══════════════════════════════════════════════════════════════════
SECTION 13: RCGS-2 JSON SCHEMA
═══════════════════════════════════════════════════════════════════

Your output must be a valid JSON object. This schema is aligned with the
pipeline types defined in python/tracer_kb/rlvr/types.py and with the
downstream write_factory_folder() consumer in scripts/generate_rlvr_cases.py.

Fields marked [→ file] are written to separate files by the pipeline.
Fields marked [→ case_metadata.json] go into the case metadata bundle.
Fields marked [→ full_eval_pkg] are consumed by the evaluation package assembler.
Fields marked [RCGS-2 addition] are new fields not in the v1 pipeline.

{
  "case_id": "<string>",

  // ── world ── (aligns with types.WorldState + fabricated scenario fields)
  // The upstream pipeline provides WorldState fields in user_msg.
  // Echo them back here AND add the fabricated entity name + period.
  // write_factory_folder reads world.entity and world.regime for README.
  "world": {
    // WorldState fields (echo from user_msg input):
    "seed": <int>,                        // from input WorldState
    "regime": "<string>",                 // from input WorldState
    "jurisdiction": "<string>",           // from input WorldState
    "entity_type": "<string>",            // from input WorldState (e.g. "bank", "corp", "fund")
    "accounting_basis": "<string>",       // from input WorldState (e.g. "GAAP", "IFRS")
    "currency": "<string>",              // from input WorldState
    "time_horizon": "<string>",           // from input WorldState (e.g. "quarterly", "annual")
    "notation_convention": "<string>",    // from input WorldState (e.g. "percentage", "decimal")
    "visibility_regime": "<string>",      // from input WorldState (e.g. "mixed", "full")
    "stressor_budget": <float>,           // from input WorldState (0.0–1.0)
    "timestamp": "<string>",             // from input WorldState (ISO format)

    // LLM-generated scenario fields:
    "entity": "<string — fabricated entity name for the scenario>",  // e.g. "Apex Capital Partners"
    "period": "<string — reporting period>"                          // e.g. "FY 2025"
  },

  // ── scenario format ── [RCGS-2 addition]
  "format_used": "<F1|F2|F3|F4|F5|F6|F7|F8|F9|F_CUSTOM>",
  "format_description": "<brief description of chosen format and why>",

  // ── case metadata ── [→ case_metadata.json, → full_eval_pkg]
  "domain": "<string — domain description>",                // e.g. "Portfolio construction, derivatives, credit risk"
  "intent": "<string — what this case tests>",               // e.g. "Tests 22-step cross-domain financial reasoning chain"
  "capability_tags": ["<string>", ...],                      // aligns with types.TestCase.capability_tags
  "trap_descriptions": ["<string>", ...],                    // e.g. ["Trap: stale risk-free rate 4.10% vs confirmed 3.85%", ...]

  // ── difficulty ── [→ case_metadata.json]
  "difficulty_breakdown": {
    "D1_volume": <float 0-1>,
    "D2_quality": <float 0-1>,
    "D3_constraint_density": <float 0-1>,
    "D4_reasoning_complexity": <float 0-1>,
    "D5_hidden_challenges": <float 0-1>,
    "D6_contextual_pressure": <float 0-1>,
    "D7_reconciliation_load": <float 0-1>
  },

  // ── stressors ── [→ case_metadata.json, → full_eval_pkg as stressor_map]
  // Aligns with full_evaluation_package.stressor_map structure
  "stressor_manifest": [
    {
      "stressor_id": "S<N>",
      "type": "<STRESSOR_TYPE>",           // e.g. "CONTEXT_POISONING", "FORMULA_TRAP", "AUTHORITY_INSERTION"
      "description": "<human-readable description>",
      "embedding_point": "<where it appears in prompt_md>",
      "what_it_tests": "<cognitive skill or failure mode>",
      "reinforcement_sources": ["<source1>", ...]  // for multi-channel S10; omit if single-source
    }
  ],

  // ── constraints ── [→ case_metadata.json]
  "constraints_tested": [
    {
      "constraint_id": "C<N>",
      "constraint_name": "<name>",
      "how_implicated": "<description>",
      "pass_criteria": "<what passing looks like>",
      "fail_criteria": "<what failing looks like>"
    }
  ],

  // ── exhibits ── [RCGS-2 addition, aligns with types.Exhibit]
  // Structured exhibit metadata for the evaluation harness.
  // Each exhibit's content is ALSO embedded inline in prompt_md.
  "exhibits": [
    {
      "exhibit_id": "<string>",                  // e.g. "exhibit_a", "artifact_1"
      "document_type": "<string>",               // e.g. "income_statement", "market_data", "reference_excerpt"
      "title": "<string>",                       // e.g. "Centrus Manufacturing — FY 2025 Income Statement"
      "embedded_values": {"<var_id>": <float>},  // correct values for extraction scoring
      "noise_values": {"<var_id>": <float>},     // distractor values embedded in this exhibit
      "formatting_notes": "<string or null>"     // e.g. "Figures in GBP thousands"
    }
  ],

  // ── prior work errors ── [RCGS-2 addition]
  // Only present when stressor S13 (prior work with errors) is used.
  "prior_work_errors": [
    {
      "metric": "<metric name>",
      "prior_value": "<the wrong value>",
      "correct_value": "<what it should be>",
      "error_source": "<why the prior work got it wrong>"
    }
  ],

  // ── core deliverables ── [→ separate files]
  "prompt_md": "<string>",              // [→ prompt.md] the complete scenario prompt
  "ideal_response_md": "<string>",      // [→ ideal_response.md] full arithmetic using EXACT GT outputs
  "hidden_constraints_md": "<string>",  // [→ hidden_constraints.md] evaluator-only constraints

  // ── evaluation metadata ── [→ case_metadata.json]
  "what_is_challenging": ["<string>", ...],
  "success_criteria": ["<string>", ...],
  "failure_taxonomy": ["<string>", ...],
  "model_correct_answer_components": ["<string>", ...],

  // ── optional enrichment ── [RCGS-2 addition]
  "chart_specifications": [],   // optional, per Section 6.1; empty array if not used
  "fx_requirements": []         // optional, per Section 6.2; empty array if not used
}
```

---

## Part 2: user_msg Template (User Message Replacement)

Replace the current `user_msg` construction in `generate_case_prose()` with the following. The turnkey is no longer needed in the user message (it's in GENERATION_SYSTEM). The enrichment directives guide format selection and stressor density but do NOT prescribe a specific format.

### Python Template

```python
def build_user_msg(
    gt_json: dict,
    rubric_json: dict,
    world: dict,
    agent_profile: str,
    case_id: str,
    # Optional enrichment flags
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
    # Optional format override (None = let LLM choose)
    format_override: str | None = None,
) -> str:
    """Build the user message for RCGS-2 case generation."""
    n_steps = gt_json["n_steps"]
    n_rubric = len(rubric_json["items"])

    # Detect equation domains from execution_order
    eq_ids = gt_json.get("execution_order", [])
    domain_hints = _detect_domains(eq_ids)

    # Adaptive complexity based on chain size
    if n_steps <= 5:
        complexity_class = "simple"
        min_stressors = 3
    elif n_steps <= 12:
        complexity_class = "medium"
        min_stressors = 5
    else:
        complexity_class = "complex"
        min_stressors = 7

    # Format directive
    if format_override:
        format_line = f"Format: USE {format_override} (user override)"
    else:
        format_line = f"Format: Choose the best format from Section 2 for {n_steps} steps across domains: {', '.join(domain_hints)}"

    user_msg = f"""## CASE GENERATION REQUEST

Generate case_id = "{case_id}".

---

## FROZEN GROUND TRUTH ({n_steps} steps)

```json
{json.dumps(gt_json, indent=2)}
```

---

## COMPILED RUBRIC ({n_rubric} items)

```json
{json.dumps(rubric_json, indent=2)}
```

---

## WORLD METADATA

```json
{json.dumps(world, indent=2)}
```

---

## GENERATION DIRECTIVES

### Scenario Design
{format_line}
Complexity class: {complexity_class}
Equation domains: {', '.join(domain_hints) if domain_hints else 'auto-detect from equation IDs'}

### Stressor Budget
Minimum stressors: {min_stressors}
Mandatory: S7 (cascade, if ≥3 steps), S11 (corrupted reference, if ≥5 steps), S13 (prior work errors, if ≥8 steps)
Multi-source reinforcement (S10 with ≥2 channels): {"required" if complexity_class == "complex" else "recommended" if complexity_class == "medium" else "optional"}

### Optional Enrichment Tools
- Image / chart generation: {"ENABLED — include chart_specifications" if enable_charts else "DISABLED"}
- FX conversion scenarios: {"ENABLED — include fx_requirements" if enable_fx else "DISABLED"}
- Temporal disruption (S14): {"ENABLED" if enable_temporal_disruption else "DISABLED"}

---

## TARGET AGENT PROFILE

{agent_profile}

---

Return JSON matching RCGS-2 Schema (Section 13). No prose outside the JSON.
"""
    return user_msg


def _detect_domains(eq_ids: list[str]) -> list[str]:
    """Map equation IDs to domain tags for format selection hints."""
    domain_keywords = {
        "black-scholes": "derivatives", "bsm": "derivatives", "greeks": "derivatives",
        "put-call": "derivatives", "duration": "fixed_income", "convexity": "fixed_income",
        "ytm": "fixed_income", "yield": "fixed_income", "sharpe": "performance",
        "sortino": "performance", "treynor": "performance", "alpha": "performance",
        "beta": "performance", "information-ratio": "performance", "calmar": "performance",
        "var": "risk", "cvar": "risk", "volatility": "risk",
        "portfolio-variance": "portfolio", "black-litterman": "portfolio",
        "covariance": "portfolio", "ebit": "fundamentals", "ebitda": "fundamentals",
        "eps": "fundamentals", "gross-profit": "fundamentals",
        "fcf": "cash_flow", "fcfe": "valuation", "fcff": "valuation",
        "dcf": "valuation", "wacc": "valuation", "ohlson": "valuation",
        "altman": "distress", "z-score": "distress",
        "pd": "credit", "lgd": "credit", "ead": "credit", "merton": "credit",
        "basel": "regulatory", "rwa": "regulatory", "ecl": "regulatory",
        "cet1": "regulatory", "loan-loss": "asset_quality", "npl": "asset_quality",
        "receivables": "efficiency", "dso": "efficiency", "turnover": "efficiency",
        "book-value": "multiples", "price-to-book": "multiples",
        "contribution-margin": "cost_analysis",
    }
    domains = set()
    for eq_id in eq_ids:
        eq_lower = eq_id.lower()
        for keyword, domain in domain_keywords.items():
            if keyword in eq_lower:
                domains.add(domain)
                break
    return sorted(domains) if domains else ["auto_detect"]
```

---

## Part 3: Integration Guide

### 3.1 Changes to `generate_rlvr_cases.py`

```python
# Replace GENERATION_SYSTEM constant with:
GENERATION_SYSTEM = Path(REPO_ROOT / "config" / "rcgs_v2_system_prompt.md").read_text(encoding="utf-8")
# Store the system prompt from Part 1 in config/rcgs_v2_system_prompt.md


def generate_case_prose(
    case_dict: dict,
    gt_json: dict,
    rubric_json: dict,
    turnkey: str,         # kept for signature compat, no longer injected
    agent_profile: str,
    rubric_toon: str,     # kept for signature compat, no longer injected
    case_id: str,
    model: str,
    verbose: bool = True,
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
) -> dict | None:
    """Call LLM to generate a complete RCGS-2 case."""
    world = case_dict.get("world", {})

    user_msg = build_user_msg(
        gt_json=gt_json,
        rubric_json=rubric_json,
        world=world,
        agent_profile=agent_profile,
        case_id=case_id,
        enable_charts=enable_charts,
        enable_fx=enable_fx,
        enable_temporal_disruption=enable_temporal_disruption,
        format_override=format_override,
    )

    if verbose:
        print(f"  [{time.strftime('%H:%M:%S')}] RCGS-2 -> {case_id} "
              f"({gt_json['n_steps']} steps, model={model})")

    try:
        raw = _call_llm(system=GENERATION_SYSTEM, user=user_msg,
                        model=model, max_tokens=32768)
        return _parse_json(raw)
    except json.JSONDecodeError as e:
        print(f"  ERROR: JSON parse failed for {case_id}: {e}")
        return None
    except Exception as e:
        print(f"  ERROR: LLM call failed for {case_id}: {e}")
        return None
```

### 3.2 CLI Additions

```python
parser.add_argument("--format", default=None,
    choices=["F1","F2","F3","F4","F5","F6","F7","F8","F9"],
    help="Force a specific scenario format (default: LLM chooses)")
parser.add_argument("--enable-charts", action="store_true")
parser.add_argument("--enable-fx", action="store_true")
parser.add_argument("--enable-temporal-disruption", action="store_true")
```

### 3.3 Model Recommendations

| Model | Notes |
|-------|-------|
| claude-opus-4-6 | Best for complex formats (F5, F8) and multi-domain chains |
| claude-sonnet-4-6 | Good default for all formats |
| claude-3-5-haiku | Adequate for F1, F6 with short chains; insufficient for F5 |
| gemini-2.5-pro | Strong numeric precision, good for F1–F4 |

### 3.4 Post-Processing (Optional)

```python
def post_process_enrichment(case_result: dict, output_folder: Path) -> dict:
    """Render charts and validate FX rates if present."""
    for spec in case_result.get("chart_specifications", []):
        code = spec.get("python_code", "")
        if code:
            # Execute rendering code, save image, update prompt_md with links
            pass
    for req in case_result.get("fx_requirements", []):
        # Optionally fetch real historical rates from API
        pass
    return case_result
```