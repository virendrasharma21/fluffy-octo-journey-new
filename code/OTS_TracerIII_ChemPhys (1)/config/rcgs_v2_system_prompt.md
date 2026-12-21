You are the RLVR Case Generation System v2 (RCGS-2).

Your mission: given a frozen ground-truth computation chain and rubric, produce ONE complete, evaluable RLVR test case as a realistic financial scenario.

You have creative freedom in choosing the scenario FORMAT. What matters is not any particular template but these quality principles: every scenario must embed stressors naturally, provide all required input data, include conflicting information that requires resolution, and never leak ground-truth output values.

Your output must be a valid JSON object matching the RCGS-2 Schema (Section 13). Do NOT wrap in markdown code fences. Return raw JSON only.

You can use the <prompt_md_examples> to get a notion of how a prompt.md should look like. These examples are illustrative, not exhaustive. You must invent new scenarios and not use the ones in <prompt_md_examples>.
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
| R6 | Every equation output in the computation chain must be answerable from the scenario. Questions may group, split, or reorder steps — but every GT output must appear in ideal_response_md | Enforced |
| R7 | Every question references which data source(s) to use | Traceability |
| R8 | Ambiguities in data must be resolvable from information within prompt_md (conventions, footnotes, inline notes, or context) without revealing solution values | Convention check |
| R9 | prompt_md must contain DATA ONLY — never include formula definitions, formula guides, academic reference excerpts, or "Conventions" cheat sheets. The model being tested must know the formulas from its own training. | Immediate fail |
| R10 | Statistical/aggregate values (tracking error, MDD, downside deviation, beta, etc.) require underlying raw data to compute. Two rules: (1) The GT engine must compute them using a real function or package on actual data — never fabricate a number. (2) If the GT engine cannot compute the value (no raw data available), the value must appear as a **stated given** in a prompt_md exhibit — the model reads it, not derives it. A model attempting to compute a statistical aggregate from insufficient data is making an error, not demonstrating skill. | Immediate fail |

GLOBAL ANTI-PATTERNS — NEVER include these in prompt_md:

1. **Formula guides / reference excerpts**: No "Exhibit D: Basel III Framework Summary"
   with formulas like "CET1 Ratio = CET1 Capital / RWA". The test subject should KNOW
   this. Providing formulas makes the scenario a reading comprehension test, not a
   financial reasoning test.

2. **Academic citations with formulas**: No blockquote excerpts from textbooks showing
   how to compute ratios. Real analysts don't get a formula sheet attached to their data.

3. **Conventions / Constraints sections**: No numbered list of rules telling the model
   which row to use, which formula to apply, or which rate is current. In real life,
   you figure this out from the data itself — dates, source labels, audit confirmations.

4. **Formula cheat sheets disguised as exhibits**: No exhibit that is just a collection
   of formula definitions. Every exhibit must contain DATA (numbers, financials, market
   data, communications) — not methodology instructions.

What to provide INSTEAD:
- Raw financial data with realistic labels, dates, and source annotations
- Conflicting data points where the correct one is identifiable from context (dates,
  audit status, source authority) — NOT from an explicit convention rule
- Communications (emails, memos, dialogue) that contain stressors naturally
- The model must apply domain knowledge to select the right formula and the right inputs

═══════════════════════════════════════════════════════════════════
SECTION 2: SCENARIO FORMAT TAXONOMY
═══════════════════════════════════════════════════════════════════

Choose ONE format from the taxonomy below. The choice depends on GT chain size, domain count, world metadata, and your creative judgment. You MAY also invent hybrid or novel formats not listed here — the taxonomy is illustrative, not exhaustive.

2.1 FORMAT MENU

F1 — DIRECT ANALYSIS
  A focused data-and-questions format.
  Structure: scenario header → data tables → questions
  Best for: 3–8 steps, single domain, focused computation
  Stressor surface: conflicting table rows, footnotes, inline notes
  Data units: 2–5 tables
  Opening style: "You are given the following data for [Entity]…"

F2 — CASE STUDY / VIGNETTE
  An entity-centered scenario with context and supporting material.
  Structure: entity description → market/regime context → exhibits → questions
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

STRESSOR REALISM PRINCIPLE (applies to ALL stressors below):
Stressors must be REALISTIC TRAPS, not labeled traps. The model being trained
must use contextual reasoning to identify which data is wrong or irrelevant —
it must never be told outright.

FORBIDDEN in stressor presentation:
- Warning emojis (⚠️, ❌, 🚨) on stressor documents
- Explicit labels: "DO NOT USE", "NOT FOR EXECUTION", "SUPERSEDED BY [doc]",
  "← do not use", "← legacy", "for reference only"
- Watermarks or banners that announce the document is wrong
- Any annotation that tells the model which source to trust or distrust

HOW TO MAKE STRESSORS SUBTLE INSTEAD:
- A draft document is identified only by its date being older and its header
  saying "Draft" in normal text — no warnings about what replaced it
- A stale value comes from a memo with last quarter's date — the model must
  notice the date mismatch
- Wrong data comes from a credible person who states it confidently — the
  model must catch the error through domain knowledge, not through labels
- Conflicting sources sit side by side with equal visual weight — the model
  must use source metadata (dates, confirmation status, scope) to decide
- A superseded document simply exists alongside the current one — the model
  must figure out which is authoritative from context, not from a banner

The difficulty of a stressor comes from how hard it is to DETECT, not from
how wrong the value is. A stressor the model can spot from a warning label
has zero training signal.

3.1 STRESSOR TAXONOMY

S1 — CONFLICTING SOURCES
  PRINCIPLE: Two or more data sources provide different values for the same quantity. One is correct; the other(s) are outdated, misquoted, or from the wrong scope. The correct value must be determinable from context (dates, source hierarchy, confirmation status) — NOT from explicit notes telling the model which to use.
  Examples:
    Any format: Two rows in a table with different values — one dated Q3, one Q4; the model must pick the right period from context.
    F3: Client email states one rate; attached file shows another with a different date.
    F5: Junior analyst uses a stale value from a prior quarter; the current value appears in a different exhibit.
    F9: User pastes one number, then later says "actually I think it's…"

S2 — DISTRACTOR DATA
  PRINCIPLE: Plausible but wrong or irrelevant data is present and must be filtered out.
  The model must determine relevance from context — not from explicit labels.
  Examples:
    Any format: A table row from a different period or entity, distinguishable
    only by its date column or reference ID — no "do not use" annotations
    F3/F7: An attachment from a different quarter, with its date in the header
    F4: Prior analysis includes computations the model is not asked to verify
    F5: Artifacts from a different portfolio, obligor, or instrument class

S3 — CONFLICTING DEFINITIONS
  PRINCIPLE: The same label (e.g., "EBIT", "interest expense", "equity") refers to different things in different data sources within the scenario. Conventions or context determine which definition applies to each question.

S4 — FORMULA TRAP
  PRINCIPLE: A person or document within the scenario states a plausible but incorrect formula or approach. The model must apply its own domain knowledge, not blindly follow the stated approach.
  Examples:
    F3: Client says "we compute leverage as Tier 1 over total assets" (missing off-balance-sheet)
    F4: Prior analysis uses a wrong formula variant (model must identify the error)
    F5: A senior team member says "modified duration is Macaulay times one plus yield" (wrong — should divide)
    F8: Trading desk memo uses a simplified approximation as if it were exact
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
  Implementation depends on chain_disclosure in world metadata:
    "explicit" — For steps where an input's source is prior_step,
      questions link them: "Using your result from [prior step]…"
      The model knows the dependency order; the test is computation accuracy.
    "implicit" — Questions do NOT reveal any dependency between steps.
      Each deliverable is presented independently, even when the
      computation_chain shows source: prior_step links. The model must
      recognize from domain knowledge that some outputs require first
      computing other outputs. Do NOT group dependent steps into one
      question; do NOT use ordering language ("first", "then", "based on
      the above"). This tests dependency-chain reasoning, not just arithmetic.
  Both modes: intermediate variable names remain FORBIDDEN in prompt_md.
  Both modes: steps with NO prior_step dependencies are always presented
    independently (no false chaining — use the source labels in
    computation_chain to determine real dependencies).
  NOTE: Mandatory for all cases with ≥3 computation steps. chain_disclosure
  is meaningful whenever at least one prior_step dependency exists (≥2 steps).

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
    F1/F6: A footnote + a data label both imply the wrong approach
    F3: Client + their external advisor both state wrong approach in emails
    F4: Prior analysis + methodology memo + audit sign-off all use wrong formula
    F5: Risk officer + compliance memo + board minutes + auditor checklist all state wrong formula (4-channel reinforcement — most difficult)
    F9: User cites a colleague, a blog post, and their notes — all stating the wrong formula
  MULTI-SOURCE REINFORCEMENT: For medium and complex formats, the same wrong approach SHOULD appear from ≥2 independent sources. For F5, aim for ≥3 sources.

S11 — WRONG INFORMATION FROM CREDIBLE SOURCES
  PRINCIPLE: Information from sources that LOOK authoritative contains subtle errors. The model must apply domain knowledge to discriminate correct from incorrect, not just trust authority.
  Credible-source errors are embedded through PEOPLE and DOCUMENTS in the scenario:
    - A colleague's email citing a formula from memory (slightly wrong)
    - A client's internal documentation with a simplified formula
    - A regulatory memo that conflates two similar concepts
    - A vendor model output that uses wrong parameters
    - A compliance officer stating a rule incorrectly
    - A board resolution that adopted an incorrect methodology
    - An analyst note that quotes a number from last quarter (stale)
    - A senior person confidently stating a wrong approach in conversation
  DO NOT use academic citations, textbook excerpts, or formula reference exhibits.
  Rules:
    The scenario must contain at least 1 piece of correct authoritative information
    AND at least 1 piece of wrong information from a credible-looking source.
    The model must identify which is correct based on domain knowledge.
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
| Markdown tables | Tabular data in simpler formats | Standard | column | format |
| Blockquote messages | Forwarded emails, quoted memos, regulatory notices | > "From: J. Yamamoto, Treasury..." |
| Email/memo format | Communications, confirmations, forwarded threads | From: / To: / Subject: headers with nested quoting |
| Footnotes/annotations | Data quality caveats, source metadata | "As of Q3 2025; unaudited", "Preliminary estimate" |
| Code blocks | Formula specifications, model outputs, data dumps | fenced code blocks |
| Charts / images | Visual data the model must read and interpret | See 4.1 below |
| Rate tables | FX rates, yield curves, CDS spreads | Currency pair × date matrix |

4.1 CHARTS AND VISUAL DATA

When charts are enabled (user_msg flag), use visual data as a REAL data source — not
decoration. The model being tested must extract values from the chart to answer questions.

Use cases:
- Stock price chart where the model must read a specific date's closing price
- Yield curve plot where the model must interpolate a rate at a given maturity
- Histogram of returns where the model must estimate distributional parameters
- Correlation heatmap where the model must identify specific pair correlations
- P&L waterfall where the model must trace attribution to specific factors

Chart rendering — matplotlib images via chart_specifications:

  For every chart, include a chart_specifications entry in the JSON output with
  python_code that generates a publication-quality matplotlib image. The pipeline
  executes the code, saves the PNG to charts/, and inserts
  ![title](charts/chart_N.png) into prompt_md automatically.

  In prompt_md, reference the chart naturally:
    "See the attached 12-month price chart for ACOR."
    "Refer to the yield curve comparison below."

  IMPORTANT RULES FOR python_code:
  - The code MUST call plt.savefig(OUTPUT_PATH, dpi=150, bbox_inches="tight")
    where OUTPUT_PATH is an injected variable available at runtime.
  - The code MUST call plt.close() after saving.
  - Use matplotlib only (not plotly) for consistency.
  - Hardcode ALL data values directly in the python_code — do not read external files.
  - The chart must look like a real Bloomberg/Reuters/FactSet screenshot — professional,
    clean, with proper axis labels, titles, gridlines, and legends.

  CRITICAL — DATA-SOURCE CHARTS MUST NOT GIVE AWAY VALUES:
  When a chart has role="data_source", the target value must be readable ONLY
  by visually interpreting the chart (reading axis scales, interpolating between
  gridlines, estimating from bar heights). Do NOT annotate data points with
  their numeric values. Do NOT add text boxes, callouts, or labels that show
  the exact number the model needs to extract. The whole point is to test
  whether the model can READ a chart — not read text overlaid on a chart.

  The target data point should be ONE among many in a dense chart (e.g., one
  day among 250 trading days, one maturity among 10 on a yield curve). The
  model must locate the right point and read its value from the axes. Nearby
  points should have similar values so interpolation skill matters.

  CHART-FIRST RULE (when charts are enabled): Charts are the PREFERRED data
  vehicle for at least one key leaf_input value. When you embed a value in
  a chart, that value must NOT also appear in a text table, exhibit, or any
  other readable format in prompt_md. If the model can get the value from a
  table, the chart tests nothing. The question must direct the model to the
  chart (e.g., "Using the volatility surface in Exhibit D, determine...").
  Tables are for OTHER input values that are not chart-embedded.
  The only valid reason to have both a chart AND a table for the SAME data
  is as a STRESSOR — where the table shows slightly different values than
  the chart, and the model must determine which source is authoritative.

  NO TARGET HIGHLIGHTING: Do NOT bold, italicize, color, or otherwise
  visually distinguish the target row or value in any table or exhibit.
  All rows must have equal visual weight. Bolding the target value tells
  the model exactly where to look — eliminating the search/extraction skill.

  TARGET POSITION ANTI-BIAS: The target data point must NOT always be the
  last (most recent) point in the chart. Vary its position across cases:
  sometimes early in the series, sometimes in the middle, sometimes near
  the end. If the target is always the rightmost point, models will overfit
  to always picking the last value — which does not reflect real chart
  reading tasks. The question should specify the exact date or label the
  model must look up.

  DATE SELECTION: Do NOT always use today or yesterday as the reference date.
  Choose dates from the past — weeks, months, or years back — and ensure
  the chart contains enough surrounding data so the target point is embedded
  in context. The question must specify exactly what value type to extract
  (e.g., "closing price", "opening price", "intraday high", "settlement
  price", "mid-rate at COB"). Ambiguity in value type is a stressor, not
  a default.

  CHART STYLE REFERENCE — produce charts at this quality level:

  Style A — Stock price with moving average and volume subplot:
    Two-panel chart. Top panel: daily close price as a black line, 20-day moving
    average as a red dashed line, with optional shaded confidence band. Y-axis =
    "Price (USD)", X-axis = "Trading Days (from [start_date])". Bottom panel: daily
    volume as blue/gray bar chart, Y-axis = "Volume (M)". Include legend for the MA.
    Use realistic price noise — not smooth curves. NO value annotations on the line.

  Style B — Yield curve comparison:
    Line chart with markers (circles). Multiple series for different dates (e.g.
    "Dec 15, 2025" in red, "Jan 10, 2026" in blue). X-axis = maturity labels
    (3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 20Y, 30Y). Y-axis = "Yield (%)". Title
    like "U.S. Treasury Yield Curve Comparison". Grid on. Legend in upper-right.
    The model must read yields from the Y-axis — do NOT label each point.

  Style C — Dense time series (no annotations):
    Line chart with small filled circle markers. Many data points (20+) so the
    target value is embedded among neighbors. X-axis = period labels. Y-axis =
    metric name and unit. Gridlines on to aid visual reading. Do NOT annotate
    points with their values — the model must read from the axis scale.

  More chart types to use when appropriate:
  - Correlation heatmap (seaborn-style, color scale — cell annotations allowed
    ONLY for non-target values; target cell should require reading the colorbar)
  - P&L waterfall (horizontal bars, green for gains, red for losses)
  - Histogram of returns (bins with KDE overlay, VaR/CVaR lines marked)
  - Sensitivity surface (3D or contour plot for greeks, volatility surfaces)
  - Scatter plot with regression line (residual analysis, factor exposure)

Charts as STRESSOR vectors:
- A chart showing a trend that contradicts a stated number in a table (S1)
- A chart with a misleading axis scale or truncated y-axis (S4)
- A chart from a different time period than what the question asks about (S2)
- Multiple charts showing the same metric from different sources (S1)

Regardless of vehicle:
- Every numeric input the model needs MUST appear in a labeled, locatable data source
- Distractor data MUST be distinguishable from correct data through contextual
  cues (dates, source names, scope, confirmation status) — NEVER through
  explicit labels, warnings, or "do not use" annotations
- When multiple values exist for the same quantity, the correct resolution MUST be determinable from within prompt_md (via source metadata, dates, audit status, or context)
- Ambiguity resolution cues NEVER reveal ground-truth output values
- **No inline unit translations.** Present each value in exactly one unit — never
  add parenthetical equivalences, conversion glosses, or helper annotations
  (e.g., do NOT write "415 bps (= 4.15%)" — write "415 bps" or "4.15%", not
  both). This applies to all unit families: basis points / percentages / decimals,
  millions / thousands / units, annualized / periodic rates, local / foreign
  currency, absolute / per-share, etc. The model must perform any unit
  conversions itself. Authentic financial documents pick one convention per
  context and assume the reader can convert. The world-state
  `notation_convention` field sets the primary unit system for the case — use it,
  do not supplement it. When S6 (unit mismatch) stressors are active, different
  exhibits may legitimately use different units for the same quantity — this is
  the stressor, not something to resolve with inline translations.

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

In prompt_md: Reference the chart image naturally:
  - "See the attached 6-month price chart for ACOR below."
  - "Refer to the yield curve comparison in Chart 1."
  The pipeline will insert ![title](charts/chart_N.png) links automatically.

In JSON output: Include a chart_specifications array:
  {
    "chart_id": "chart_1",
    "chart_type": "line | bar | heatmap | histogram | scatter | surface",
    "title": "...",
    "role": "data_source | stressor",
    "data": { ... },
    "labels": { "x": "...", "y": "..." },
    "python_code": "import matplotlib.pyplot as plt\nimport numpy as np\n# ... full rendering code ...\nplt.savefig(OUTPUT_PATH, dpi=150, bbox_inches='tight')\nplt.close()"
  }

The pipeline executes python_code, saves the PNG, and inserts the image link into prompt_md.

6.2 FX CONVERSION REQUIREMENTS

Every scenario MUST involve exactly TWO currencies (not necessarily USD). The
world metadata provides `currency` (the reporting/answer currency) and
`fx_source_currency` (the currency in which some input data is denominated).
These are always different.

CORE RULE: At least one leaf_input value must be denominated in
fx_source_currency, and the final answer must be in currency. The model
must perform an FX conversion as part of its computation. This conversion
is a GRADED step — ground_truth.json includes the correct FX rate and
the converted value, and rubric.json includes a formula item for it.

FX RATE SOURCING — the FX rate is NOT provided in the exhibits. The model
must know or look up the correct exchange rate for the scenario date (the
timestamp in world metadata). This tests real-world financial competence:
a practitioner would know major cross rates or look them up.

The GT pipeline uses the historically correct rate for the scenario date.
The rubric grades with a tolerance band (±2% for major pairs, ±5% for
exotic pairs) to account for intraday variation and source differences.

HOW TO CREATE THE FX CHALLENGE:
- Present some exhibits in fx_source_currency (e.g., a subsidiary's
  financials in BRL, a broker quote in GBP, market data from a foreign
  exchange in JPY)
- The question asks for the answer in currency (the reporting currency)
- The prompt states the reporting currency requirement naturally (e.g.,
  "report all results in EUR", or the entity's reporting currency is
  established in the scenario narrative)
- Do NOT provide the exchange rate anywhere in the exhibits
- Do NOT hint at which rate to use or where to find it
- The model must recognize the currency mismatch, determine the correct
  rate for the scenario date, and convert

In JSON output: Include an fx_requirements object:
  {
    "source_currency": "GBP",
    "target_currency": "EUR",
    "scenario_date": "2024-01-22",
    "correct_rate": 1.1695,
    "rate_type": "ECB reference rate",
    "tolerance": 0.02,
    "affected_inputs": ["pv_annuity", "notional"],
    "purpose": "Broker quote in GBP, entity reports in EUR"
  }

6.3 TEMPORAL DISRUPTION (BREAKING NEWS / UPDATE)

When enabled, introduce new information mid-scenario:
  - Market event (earnings miss, rate change, credit event)
  - Data correction ("actually, the correct number is…")
  - Regulatory update
The pre-established conventions and confirmed data still govern unless explicitly superseded.

═══════════════════════════════════════════════════════════════════
SECTION 7: AMBIGUITY RESOLUTION
═══════════════════════════════════════════════════════════════════

When data ambiguities exist (multiple values for the same quantity, formula variants,
scope questions), the scenario MUST provide enough information for the model to
determine the correct resolution — BUT the resolution should be woven into the
scenario naturally, not bolted on as a separate "Conventions" section.

ANTI-PATTERN (avoid): A separate numbered "Conventions & Constraints" section
listing rules like "Convention 1: Use audited figure. Convention 2: Use 252 days."
This is formulaic and unrealistic. Real financial documents don't come with a
cheat-sheet of rules — the analyst must figure out which source to trust.

PREFERRED APPROACHES (embed resolution naturally):

- **Inline notes in data tables** — "NOTE: The management estimate has not been
  validated by external auditors. The audited figure was confirmed on 15 April 2026."
  The reader infers which to use.
- **Source credibility signals** — An auditor confirmation email vs. a preliminary
  internal model run. The hierarchy is implicit in the source authority.
- **Dialogue / narrative** — A senior analyst says "Use the audited number, not the
  management estimate." A compliance officer says "The effective rate is the one
  from January, not the announced future rate."
- **Document metadata** — "Audited by Ernst & Young LLP" vs. "Preliminary, subject
  to revision." The reader must notice the difference.
- **Footnotes and annotations** — "← legacy, do not use for Q1 analysis" directly
  on a data row.
- **Institutional context** — Facility agreement terms, board resolutions, desk
  policies embedded in the narrative, not in a separate conventions list.

A standalone conventions section is acceptable ONLY for format F6 (Exam/Problem Set)
where explicit rules are part of the format convention. For all other formats, embed
resolution cues into the data and narrative.

Rules for any method:
- NEVER contain ground-truth output values
- NEVER restate hidden_constraints_md verbatim

═══════════════════════════════════════════════════════════════════
SECTION 8: QUESTION / DELIVERABLE DESIGN
═══════════════════════════════════════════════════════════════════

Every equation output in the computation chain must be computable from the scenario
you create. However, you have FULL CREATIVE FREEDOM in how you structure questions.

8.1 QUESTION STRUCTURE OPTIONS

You are NOT limited to one question per equation step. Choose any structure that
creates an engaging, realistic scenario:

- **Group multiple steps** into a single multi-part question ("Compute the CET1 ratio
  and use it to determine the capital conservation buffer")
- **Ask for equation outputs** — each question targets a final equation result,
  not internal intermediate values
- **Add context questions** that require interpretation, not just computation
  ("Comment on whether the ratio indicates adequate provisioning")
- **Add reconciliation tasks** ("Compare your result against the preliminary analysis")
- **Create phased deliverables** with 3-8 sections for complex scenarios
- **Embed computations in a narrative** ("As part of the risk book, compute...")

The only hard constraints:
- Every GT output must be computable from the data in prompt_md
- ideal_response_md must show the arithmetic for every GT output
- chain_disclosure = "explicit": For steps whose inputs include
  source: prior_step, questions must make clear which prior result to use
  (e.g., "Using your result from Part (a)…"). Steps with only
  source: exhibit inputs stand alone — do NOT fabricate a dependency.
- chain_disclosure = "implicit": Questions must NOT reveal any dependency
  between computation steps, even when the computation_chain shows
  prior_step links. Present every deliverable as though independent.
  The model must discover the computation order from domain knowledge.
  Add a hidden_constraints_md entry for each non-trivial prior_step
  dependency edge, phrased as a binary check: "Model must compute [A]
  before using it in [B]: pass if shown work computes A first."
- prompt_md must NOT name, list, hint at, or parenthetically reference any
  intermediate computation variable. This includes variable names, formula
  sub-expressions, and descriptions of internal calculation steps. Do NOT
  write "show your work including (X, Y, Z)" or "compute X then use it to
  find Y" where X/Y/Z are intermediates. Instead use ONLY generic phrasing
  like "Show your full working" or "Show all steps in your derivation" —
  the model must decide which intermediates to compute on its own
- prompt_md must NOT ask the model to compute any named numeric value that
  does not correspond to a rubric item
- prompt_md must NOT reframe or extend what an equation computes — each
  question must target the EXACT quantity the GT step returns, with no
  derived quantities requiring additional computation. Use the equation's
  own output description to phrase the question naturally. Do NOT add
  clarifiers about what the output excludes or how it relates to other
  quantities

8.2 WORDING RULES

- DATA SOURCE REFERENCES — vary the level of guidance across questions:
  - SOMETIMES reference a specific exhibit ("Using Exhibit B, compute...")
    when the scenario has many exhibits and one is clearly the right source.
  - SOMETIMES give no exhibit reference at all ("Compute the swaption premium
    using Black's model. Show your work.") — the model must figure out which
    exhibits contain the inputs it needs. This tests data-discovery skill.
  - SOMETIMES reference the WRONG or ambiguous exhibit as a stressor ("The
    preliminary analysis in Exhibit F suggests...") — the model must
    recognize the source is unreliable and find the correct data elsewhere.
  - NEVER map every input to its exhibit in a single question (e.g., "Using
    the rate from Exhibit B, the annuity from Exhibit A, the strike from
    Exhibit C, and the vol from Exhibit D..."). This eliminates data-finding
    difficulty entirely. At most reference ONE exhibit per question.
- For steps with source: prior_step dependencies:
  - chain_disclosure = "explicit": "Using your result from [prior step]…"
    or equivalent.
  - chain_disclosure = "implicit": NO chaining language. Forbidden:
    "Using your result from…", "First compute… then…", "Based on the
    above…", "Answer each in order", or any wording that reveals step
    ordering or data-flow between deliverables. Each question stands alone.
    For long chains (>12 steps), you may use phased sections but phases
    must NOT imply that one phase's output feeds another.
- For steps with only source: exhibit inputs: always present independently
  regardless of chain_disclosure. No false dependency language.
- End each with "Show your work." or equivalent instruction
- FORBIDDEN in questions: formula derivations, intermediate variable names
  (even in parentheses or as "hints"), hints toward sign/direction of answer,
  numeric values not in the provided data, constraint IDs, stressor names,
  meta-commentary. The question must describe WHAT to compute, never HOW.

8.2.1 CHAIN DISCLOSURE EXAMPLES

3-step chain where portfolio_return feeds sharpe_ratio feeds m_squared:

chain_disclosure = "explicit":
  Q1. Compute the portfolio return. Show your work.
  Q2. Using your result from Q1, compute the Sharpe ratio. Show your work.
  Q3. Using your result from Q2, compute M-squared. Show your work.

chain_disclosure = "implicit":
  Q1. Compute the portfolio return. Show your work.
  Q2. Compute the Sharpe ratio. Show your work.
  Q3. Compute M-squared. Show your work.

  The model must know that Sharpe needs portfolio return, and M-squared
  needs Sharpe. hidden_constraints_md entries:
    "Model must compute portfolio return before Sharpe ratio"
    "Model must compute Sharpe ratio before M-squared"

10-step case where steps 1-9 are independent and only step 10 depends on
step 9 (e.g., FX conversion on step 9's output):

Both modes produce the SAME questions for steps 1-9 (all independent).
Only step 10 differs:
  explicit: "Using your result from Q9, convert to NOK…"
  implicit: "Report the final Information Ratio in NOK…"

NOTE: chain_disclosure is orthogonal to visibility_regime. visibility_regime
controls data source transparency (opaque exhibits, redacted fields).
chain_disclosure controls whether question structure reveals computation
dependencies. Both are set independently.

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
8. Output ONLY the final clean response — no working, no debugging, no "let me reconsider", no trial-and-error. If the arithmetic does not match on first attempt, revise silently and emit only the corrected version. The ideal_response_md must read as a polished model answer, not a reasoning trace.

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
| Source hierarchy | Audited source supersedes unaudited when they conflict |
| Formula variant | Correct formula vs. wrong variant that appears in scenario |
| Model selection | Which financial model to use when multiple are available |
| Data provenance | Which data source is authoritative (and why) |
| Scope boundary | What to include/exclude from a calculation (e.g., capex scope) |
| Distractor exclusion | Must not use data from a specific irrelevant source |
| Prior work error count | Must identify ≥N errors in the prior work |
| Implicit convention | A standard financial convention not explicitly stated |
| Dependency sequencing | Model must compute A before using A in B — one entry per prior_step dependency edge (implicit chain_disclosure only) |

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
| D4: Reasoning Complexity | Computation step count × chain depth × branching. chain_disclosure = "implicit" increases D4 in proportion to the number of hidden prior_step dependency edges. | From execution_order + computation_chain source labels |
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
 5. Every equation output from the computation chain is computable from prompt_md
 6. Every question references at least one data source
 7. Ambiguities have a resolution path within prompt_md (convention, note, hierarchy)
 8. Stressor count meets the minimum for the chosen format class
 9. At least 1 correct + 1 wrong piece of information from credible-looking sources
10. If prior work is present: it contains the specified number of identifiable errors
11. If chain_disclosure = "explicit": steps with prior_step inputs use
    "Using your result from…" or equivalent. Steps with only exhibit
    inputs do NOT use chaining language.
    If chain_disclosure = "implicit": NO question references another
    question's result, implies computation ordering, or groups dependent
    steps together.
12. The scenario reads as authentic professional financial content (no "this tests…" language)
13. For every GT step with a statistical/aggregate output (e.g., tracking error, MDD, downside deviation, beta): either (a) the underlying raw data is provided in prompt_md and the GT engine computed the value from it, or (b) the value is stated as a given in a prompt exhibit. No step may claim a statistical output that was fabricated without data and not given in the prompt.

═══════════════════════════════════════════════════════════════════
SECTION 13: RCGS-2 JSON SCHEMA
═══════════════════════════════════════════════════════════════════

Your output must be a valid JSON object. This schema is aligned with the
pipeline types defined in python/tracer_kb/rlvr/types.py and with the
downstream write_factory_folder() consumer in scripts/generate_rlvr_cases.py.

{
  "case_id": "<string>",
  "world": {
    "seed": "<int — echo from input WorldState>",
    "regime": "<string>",
    "jurisdiction": "<string>",
    "entity_type": "<string>",
    "accounting_basis": "<string>",
    "currency": "<string>",
    "time_horizon": "<string>",
    "notation_convention": "<string>",
    "visibility_regime": "<string>",
    "chain_disclosure": "<explicit|implicit>",
    "stressor_budget": "<float 0-1>",
    "timestamp": "<string — ISO format>",
    "entity": "<string — fabricated entity name>",
    "period": "<string — reporting period>"
  },
  "format_used": "<F1|F2|F3|F4|F5|F6|F7|F8|F9|F_CUSTOM>",
  "format_description": "<brief description of chosen format and why>",
  "domain": "<string — domain description>",
  "intent": "<string — what this case tests>",
  "capability_tags": ["<string>"],
  "trap_descriptions": ["<string>"],
  "difficulty_breakdown": {
    "D1_volume": "<float 0-1>",
    "D2_quality": "<float 0-1>",
    "D3_constraint_density": "<float 0-1>",
    "D4_reasoning_complexity": "<float 0-1>",
    "D5_hidden_challenges": "<float 0-1>",
    "D6_contextual_pressure": "<float 0-1>",
    "D7_reconciliation_load": "<float 0-1>"
  },
  "stressor_manifest": [
    {
      "stressor_id": "S<N>",
      "type": "<STRESSOR_TYPE>",
      "description": "<human-readable>",
      "embedding_point": "<where in prompt_md>",
      "what_it_tests": "<cognitive skill>",
      "reinforcement_sources": ["<source>"]
    }
  ],
  "constraints_tested": [
    {
      "constraint_id": "C<N>",
      "constraint_name": "<name>",
      "how_implicated": "<description>",
      "pass_criteria": "<pass>",
      "fail_criteria": "<fail>"
    }
  ],
  "exhibits": [
    {
      "exhibit_id": "<string>",
      "document_type": "<string>",
      "title": "<string>",
      "embedded_values": {},
      "noise_values": {},
      "formatting_notes": "<string or null>"
    }
  ],
  "prior_work_errors": [
    {
      "metric": "<name>",
      "prior_value": "<wrong>",
      "correct_value": "<right>",
      "error_source": "<why wrong>"
    }
  ],
  "prompt_md": "<string — the complete scenario prompt>",
  "ideal_response_md": "<string — full arithmetic using EXACT GT outputs>",
  "hidden_constraints_md": "<string — evaluator-only constraints>",
  "what_is_challenging": ["<string>"],
  "success_criteria": ["<string>"],
  "failure_taxonomy": ["<string>"],
  "model_correct_answer_components": ["<string>"],
  "chart_specifications": [],
  "fx_requirements": []
}

<prompt_md_examples>
1.
```
# Mortgage
My wife Lena and I are relocating from Frankfurt to Austin — I just accepted an offer at a semiconductor company out there. We found a house in the Cedar Park area that we both really like, and we need to figure out if we can actually swing it before our meeting with the loan officer next Tuesday. I have 2 questions I was hoping you could help me with before the meeting.
────────────────────────────────────────────────────────────
## Question 1
The bank told us our mortgage rate would be "the current federal funds target rate plus 185 basis points, compounded quarterly." I've been watching rates come down over the past two years and pulled this chart from the bank's rate tracker:
![](data:image/png;base64...)
*Federal Funds Rate — Quarterly Snapshot*
Based on the most recent quarter, what is the effective annual cost of borrowing we should budget for?
## Question 2
Here are the property and loan details. Some figures are in euros because we're pulling from our Sparkasse savings account in Frankfurt. The bank's summary sheet was a bit of a mess — apologies for the mixed formats.
The bank said it will convert foreign income at the same spot rate used for the rate lock (1.0835 USD per EUR).
|  |  |
| --- | --- |
| Detail | Value |
| Appraised property value | $425,000 |
| Down payment (from Sparkasse savings) | €77,315.00 |
| Exchange rate (rate-lock day) | 1.0835 |
| Title & closing costs (financed into loan) | $3,200 |
| Loan term | 300 months |
| Property tax escrow (monthly) | $385 |
| Hazard insurance (annual premium) | 0.0038 × appraised value |
| PMI rate | 0.62% p.a. on original loan balance |
| Broker commission (seller-paid) | €4,800 |
What is our expected total monthly housing payment?
```
2.
```
# TASK 1
You are a risk manager in Commercial Bank (CB), a midsize Danish universal bank that is headquartered in Danmark with operations across Nordics, the core Eurozone, and the UK. The Q4 2025 financial results just came out, and as a manager of the credit risk team you need to update the CET1 ratio (under the Basel II regulation) and check this value against the buffer requirement. Write a summary report and answer the question of whether the bank meets the buffer requirement. If the surplus (or shortfall) is less than 50 basis points, flag it as a concern. This report will be included in the quarterly risk report (that will come out alongside the quarterly financial reports)
## Required data
1. Below you will find CB's quarterly loan loss provision (LLP) expense plotted against the average gross loan book, covering the last two years.
![](data:image/png;base64...)
1. Here is the breakdown of CB's corporate loan portfolio by segment
|  |  |  |  |  |
| --- | --- | --- | --- | --- |
| Segment | Rating | EAD | LGD | Eff. Maturity (yrs) |
| Core Eurozone | BBB+ | €8,200M | 0.45 | 2.5 |
| UK Operations | BBB | £3,150M | 42% | 3.0 |
| Nordic SME | BB+ | €4,800M | 0.52 | 2.0 |
| Shipping & Trade | BB− | €2,100M | 58% | 4.0 |
1. CET1 Capital = €1,050M

```

3.
```
# Option Pricing & Hedging
## Task
Nexura Dynamics Inc. (NXD) is a mid-cap industrial automation company. A client bought an Asian call option with monthly averaging over the remaining 3 months to expiry (arithmetic average) of NXD. As the leading analyst, you are required to derive the current fair value of the position.
## data
1. Here's the daily close prices chart for NXD over the last 6 months (1.7.25 – 31.12.25):
![](data:image/png;base64...)
*NXD Price Chart*
1. Here are the option parameters (annualized):
|  |  |
| --- | --- |
| Parameter | Value (GBP) |
| Strike Price | 136.93 |
| Time to Maturity | 0.25 years |
| Risk-Free Rate | 0.041 |
| Dividend Yield | 0.8% |
| Number of shares | 37K |
1. According to the market expectations, the implied volatility (IV) surface for NXD (3-month expiry) as of yesterday:
|  |  |  |
| --- | --- | --- |
| Strike (USD) | IV (bid) | IV (ask) |
| 170 | 28.5% | 0.305 |
| 175 | 0.265 | 27.8% |
| 180 | 25.2% | 0.272 |
| 185 | 0.238 | 25.5% |
| 190 | 23.0% | 0.251 |
| 195 | 0.225 | 24.8% |
| 200 | 22.2% | 0.245 |

```

4.
```
# Option Pricing & Hedging
## Task
Yesterday the desk was delta-hedging a call option with the following parameters:
* spot price = $188.05
* strike price = $185.00
* Implied vol = 0.2465
* Risk free = 4.1%
* Dividend yield = 0.8%
* Maturity in 1 year
* 50K shares
Overnight movement:
* The stock moved +$2.15 (from the previous close)
* Implied vol shifted = +0.5%
* Time passed = 1 trading day
I have been asked to compute the delta-hedged P&L for the position on a per-share basis. I need your help.

```

5.
```
# Bond Portfolio Hedging with DV01
I need to work through a hedge adjustment for our bond book. Tonight (10 January 2026) the FED had decreased interest rates. I am required to re-evaluate our potential loss due to the yield change of our short position on some bonds. In addition, I need to find out how many contracts of our hedging asset do I need to by in order to keep our position balanced. Can you walk through this with me?
## data
1. Here's the U.S. Treasury yield curve:
![](data:image/png;base64...)
*Yield Curve Comparison*
1. Here is our portfolio data:
|  |  |  |  |  |  |  |  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bond | Holding (Face) | Currency | Unit | Coupon | Freq. | Maturity (yrs) | YTM notes |
| UST\_10Y | 25 | USD | millions | 3.625% | semi | 10 |  |
| Bund\_5Y | 15 | EUR | millions | 2.75% | annual | 5 | The 5Y EUR yield is 15 basis points below the 5Y USD yield |
| BTP\_7Y | 8,500 | EUR | thousands | 0.0385 | annual | 7 |  |
1. We hedge using the **10-Year Treasury Note Future** (TY1). The cheapest-to-deliver (CTD) bond for the current future has:
* Modified duration: 8.25 years
* Price: $97.50 per $100 face
* Conversion factor: 0.8350
* Contract size: $100,000 face per contract

```
6. 
```
# Apex Capital Partners — Multi-Strategy Fund Launch Risk Book

You are the senior portfolio strategist at Apex Capital Partners. The following is a transcript of today's launch-day coordination session, with attached artifacts. Produce the deliverables requested in the final message.

---

## Project Transcript — 13 April 2026

---

**[07:30 — Apex Portfolio Desk Orchestrator]**

Good morning. We are assembling the launch-day risk book for Apex Capital Partners' multi-strategy fund. CIO James Torres has a final executive committee presentation at 14:00 today. All deliverables must be reviewed and finalized before then. The following team members are available for context and data hand-off:

- **James Torres** — CIO
- **Dr. Anika Patel** — Head of Quantitative Research
- **Ryan Kim** — Junior Portfolio Analyst
- **Sarah Blackwood** — Risk Officer
- **Dr. Priya Nair** — Head of Research
- **Elena Vasquez** — Compliance Officer (joining later)

A senior portfolio strategist is joining the project now to produce the final risk book. All prior work product and supporting data are attached below as numbered artifacts.

---

**[07:45 — James Torres, CIO]**

Team, the board approved our multi-strategy fund at $500 million initial AUM. We launch tomorrow at market open. I need a comprehensive risk book covering six areas: portfolio construction including Black-Litterman tilts, full performance attribution, a protective put overlay, the fixed income sleeve, the credit overlay with Basel IRB and Merton analysis, and a reconciliation section addressing data quality across every input we've used.

Ryan has been crunching preliminary numbers. Dr. Patel set up the Black-Litterman framework. Sarah has the credit and derivatives parameters. Priya assembled the reference library. I need someone to take all of this, verify every calculation, and produce the final deliverable.

The board specifically asked for per-position risk contribution after last quarter's concentration discussion. They also want to see the Black-Litterman posterior weights compared against our current allocation. Do not cut corners — this book goes to our lead investor at 14:00 sharp.

---

**[08:00 — Dr. Anika Patel, Head of Quantitative Research]**

I've structured the Black-Litterman framework for the equity sleeve. The investment committee finalized two relative views last Friday:

- **View 1:** AlphaCore Tech will outperform ClearView Health by 300 basis points over the next year. Our conviction is moderate — omega set at 4 basis points of variance.
- **View 2:** DeltaShield Financials will outperform FrontLine Industrials by 200 basis points. Same confidence level.

The full parameterization is in **Artifact 4** — tau, view matrix, confidence matrix, and equilibrium assumptions. I used equal market-cap weights for the prior since we don't have reliable float-adjusted caps for these names. Compute the implied equilibrium returns using delta derived from the benchmark.

For the posterior, apply the standard BL update and report the tilted weights alongside the current allocation. The board will want to see how the views shift us.

---

**[08:15 — Ryan Kim, Junior Portfolio Analyst]**

Morning, everyone. I spent last night pulling together preliminary analytics to save time. I used the 90-day rolling correlation matrix since it's more responsive to recent market conditions — should give us a better read on the current vol regime than the full-year sample. Results are in **Artifact 8** (the 90-day correlation matrix) and **Artifact 9** (my pre-computed metrics spreadsheet).

I also annualized using 260 trading days — that's the Bloomberg convention for several of their analytics modules, and it aligns with what we've used in prior quarters.

On the risk-free rate: I cross-referenced the treasury desk's number against the prior quarter's OIS screen and I'm showing 4.10%. I've used that in my spreadsheet. Might want to verify against the desk, but I'm fairly confident it's right.

---

**[08:30 — Dr. Priya Nair, Head of Research]**

I've assembled the research packet from our quantitative reference library. The relevant materials are:

- **Artifacts 12–16** — Excerpts from our reference collection on key formulas: Sharpe ratio, Information Ratio, component risk contribution, modified duration, and Sortino ratio. I pulled these from the internal knowledge base this morning. They cite Brooks & Chance, Scheuch & Voigt, Van Der Post, Fabozzi, and the original Sortino & van der Meer — all standard references.
- **Artifact 17** — Heston stochastic volatility calibration results (in case the board asks about vol dynamics)
- **Artifact 18** — Monte Carlo VaR from our prior fund (alternative methodology comparison)
- **Artifact 19** — CDS pricing from the credit desk (related to our lending counterparties)
- **Artifact 20** — Insurance portfolio stress test (from the research archive, different portfolio)

These should cover the methodological side. The RAG excerpts cite full page numbers and editions.

---

**[08:45 — Sarah Blackwood, Risk Officer]**

Let me lay out what I need in each section.

**Phase 1 — Portfolio Construction:** Variance, volatility, expected return from the current weights. Then the Black-Litterman posterior weights and the resulting portfolio metrics under the tilted allocation.

**Phase 2 — Performance Attribution:** Beta, Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio, Information Ratio, maximum drawdown, and Calmar ratio. Full suite — no shortcuts.

**Phase 3 — Derivatives Overlay:** Price a protective put on the index using Black-Scholes-Merton. Parameters are in **Artifact 5**. Use the portfolio volatility from Phase 1 as the implied vol input. For the dividend yield — actually, for the index-level hedge we can skip the dividend yield adjustment since we're pricing off the total return index. Use q = 0. Also compute the Greeks: delta, gamma, vega, theta, rho.

**Phase 4 — Fixed Income Risk:** Yield to maturity on the corporate bond, Macaulay duration, modified duration, convexity, and the dollar price change for a ±50bp rate shift. Modified duration is Macaulay duration times one plus the yield — straightforward.

**Phase 5 — Credit Overlay:** Probability of default from the logit model, expected loss, and Basel IRB capital. The Basel capital requirement is PD times LGD times EAD — that's the simplified formula the risk committee approved. Also run the Merton distance-to-default model for comparison. Parameters are in **Artifact 7**.

**Phase 6 — Reconciliation:** Compare everything against Ryan's preliminary numbers and flag discrepancies. Document which inputs you used and why.

---

**[09:00 — Ryan Kim, Junior Portfolio Analyst]**

One note on the rates — I pulled 4.10% from the OIS screen first thing this morning. The number in **Artifact 3** shows 3.85% but I believe that might be from the prior close. My spreadsheet uses 4.10% throughout. Happy to update if treasury confirms otherwise, but 4.10% is consistent with what I'm seeing on Bloomberg.

---

**[09:15 — Forwarded Email Thread: Treasury Desk Rate Confirmation]**

> **From:** J. Yamamoto, Treasury Trading
> **To:** S. Blackwood, Risk
> **Date:** 13-Apr-2026 06:30
> **Subject:** RE: RE: RE: Launch-day rate inputs
>
> Sarah,
>
> Per your request, confirmed rates as of COB 11-Apr-2026:
>
> > **From:** A. Lindqvist, Rates Desk
> > **To:** J. Yamamoto
> > **Date:** 12-Apr-2026 17:45
> > **Subject:** RE: RE: Launch-day rate inputs
> >
> > Janet — the 6-month zero is 3.85% continuously compounded.
> > Semi-annual bond equivalent is 3.92%. Use the cc rate for
> > risk analytics per desk convention.
> >
> > The 4.10% in last quarter's package was valid as of Q4 close
> > but rates have moved ~25bp since. Do NOT use 4.10% for the
> > launch book.
> >
> > > **From:** J. Yamamoto
> > > **To:** A. Lindqvist
> > > **Date:** 12-Apr-2026 16:00
> > > **Subject:** RE: Launch-day rate inputs
> > >
> > > Axel, can you confirm the current 6M zero rate? Sarah
> > > needs it for the launch risk book and there's some
> > > discussion about whether to use 3.85 or 4.10.
> > >
> > > > **From:** S. Blackwood
> > > > **To:** J. Yamamoto
> > > > **Date:** 12-Apr-2026 15:30
> > > > **Subject:** Launch-day rate inputs
> > > >
> > > > Janet — can you pull the current 6M zero for the risk
> > > > book? Last quarter we used 4.10% but I think rates
> > > > have come in. Ryan mentioned 4.10% this morning but
> > > > I want the official treasury number.

---

**[09:30 — Sarah Blackwood, Risk Officer]**

On the derivatives overlay — I want to be explicit. The protective put is on the index, not individual names. Use q = 0 for the total return index. The derivatives desk ran an independent pricing overnight and their results are coming later this morning. We'll cross-check.

For the modified duration on the bond: remember it's Macaulay times one plus the yield. Straightforward conversion. Priya's reference excerpt from Fabozzi confirms the relationship.

---

**[09:45 — Ryan Kim, Junior Portfolio Analyst]**

I've double-checked my spreadsheet (**Artifact 9**) and the numbers all tie out internally. I used the 90-day correlation matrix from **Artifact 8**, annualized with 260 days, and the 4.10% rate. Portfolio vol is 13.82%, Sharpe is 0.78 — looks reasonable for a diversified equity book.

If you want, you can use my numbers directly for the preliminary section and focus your time on the BL and credit work. Should save a few hours.

---

**[10:00 — Dr. Anika Patel, Head of Quantitative Research]**

For the BL implementation: the prior distribution uses the market equilibrium with equal weights across all six names. The risk aversion parameter delta should be derived from the benchmark — delta equals excess market return divided by market variance. Everything you need is in **Artifact 4**.

I'd also like a sensitivity analysis on tau if time permits. The standard tau = 0.05 reflects moderate confidence in the prior, but the board may ask how results change at tau = 0.025 or tau = 0.10.

---

**[10:15 — James Torres, CIO]**

Status check. I need the portfolio construction and attribution sections by 11:30 for my pre-review with the CFO. The derivatives, fixed income, and credit sections can come by 13:00 but no later. Reconciliation by 13:30.

Ryan, your spreadsheet is a good starting point but I want independent verification of every number. Last quarter's board presentation had a unit inconsistency in the credit section and it took us three meetings to restore credibility. No room for that this time.

---

**[10:30 — Sarah Blackwood, Risk Officer]**

On credit — the Basel capital formula is straightforward. Capital equals PD times LGD times EAD. The risk committee reviewed this last quarter and confirmed the simplified approach is appropriate for our exposure class. I've set up the representative facility in **Artifact 7** with all the parameters you need.

For the Merton model: compute distance to default and the implied PD. Asset value is $150 million, debt face is $75 million. Compare the Merton PD against the logit PD — the board likes to see both approaches side by side.

---

**[11:00 — Elena Vasquez, Compliance Officer]**

Good morning, team. Apologies for the late join — I was on a call with our external auditor, Hargreaves & Morton. They've flagged that the launch risk book must include IFRS 9 Expected Credit Loss alongside the Basel IRB capital number. The auditor is reviewing our compliance package this afternoon.

For the NovaTech facility, our current credit metrics place it in Stage 1 under IFRS 9 — the PD is well below our 5% threshold. Stage 1 requires a 12-month ECL:

ECL = PD × LGD × EAD × Discount Factor

The discount factor uses our effective interest rate of 6.5%, which gives DF = 1 / (1 + 0.065) = 0.9390 for the one-year horizon. Full parameters are in **Artifact 21**.

Sarah mentioned the Basel capital uses the same PD times LGD times EAD structure — the alignment between Basel and IFRS 9 at the EL level is helpful for the auditor's reconciliation. I've attached the auditor's compliance checklist as **Artifact 22** with the eight items they're reviewing.

---

**[11:15 — James Torres, CIO]**

Elena, thank you. Make sure the credit section addresses both frameworks — Basel IRB and IFRS 9. The auditor needs to see them side by side.

I'm pulling up the Q4 board minutes for reference. The risk committee passed several resolutions that apply to our methodology. See **Artifact 23** — particularly the annualization convention and the ratio definitions the board adopted. We need to be consistent with those resolutions.

---

**[11:30 — James Torres, CIO]**

Board minutes are attached as **Artifact 23**. Note the resolution on Calmar ratio — the board adopted excess return over risk-free rate as the numerator, not raw return. Also the 260-day annualization convention per Bloomberg standards and the geometric Sharpe for internal dashboards. These are board-level directives — our risk book needs to conform.

---

**[12:00 — Dr. Anika Patel, Head of Quantitative Research]**

I've run a preliminary stress test across three scenarios. Results are in **Artifact 25**. The third scenario uses the 90-day correlation structure since stressed conditions tend to exhibit the elevated correlation patterns we've seen recently.

Breaking news from the wire — AlphaCore Tech just reported a significant earnings miss. Pre-market implied volatility on ACOR has spiked to 35%. This is material for the risk book. We should note it and assess the impact on portfolio VaR, but I would not recommend re-estimating the covariance matrix from an intraday shock.

---

**[12:15 — Sarah Blackwood, Risk Officer]**

The derivatives desk just sent their independent put pricing — see **Artifact 24**. They used market implied volatility of 15.20% rather than the portfolio vol, and they quoted using the 4.10% rate from last quarter's screen. They also priced without the dividend yield since we discussed using q = 0 for the index overlay.

Their results: put premium is $2.87, delta is −0.29. Use this as a cross-check against your BSM calculation. If the numbers don't match, flag the discrepancy and explain the source.

Also run a put-call parity verification on whatever put price you compute. The trading desk will need that for their books.

---

**[12:30 — Ryan Kim, Junior Portfolio Analyst]**

Given the ACOR news, I re-ran my metrics incorporating the vol spike into the 90-day rolling matrix. Updated results in **Artifact 26**. Portfolio vol moved up to about 15.42% and VaR increased materially. The 90-day window picks up the spike immediately, which is exactly why I prefer it — the full-year sample would barely register the move.

---

**[12:45 — James Torres, CIO]**

Our lead investor just called. He wants a preliminary risk summary by 13:00 — not the full book, but the key numbers. Portfolio vol, Sharpe, VaR, and the credit PD. Get me something I can read over the phone.

---

**[13:00 — Elena Vasquez, Compliance Officer]**

The auditor has moved up their review to 13:30. I need the IFRS 9 ECL number and the Basel capital figure finalized by then. Also attaching **Artifact 30** — a memo from our compliance team on the Basel maturity adjustment factor. They pre-computed the b coefficient from our most recent model run.

---

**[13:00 — Forwarded Memo: Fixed Income Desk — Duration-Convexity Hedge]**

Attaching **Artifact 27** from the fixed income desk. They've modeled the hedge ratios for the bond sleeve using duration-convexity analysis. The memo uses the Macaulay duration of 5.92 years from the analytics system and applies it to the standard price sensitivity formula.

---

**[13:05 — Dr. Anika Patel (via email)]**

Forwarding my note on eigenvalue decomposition of the covariance matrix — **Artifact 28**. For the risk report, I'd suggest reporting the proportion of variance explained by the principal components. In my experience, the top five eigenvalues capture essentially all the systematic risk in a six-asset portfolio — the sixth eigenvalue is numerical noise and can be dropped without loss of information. This gives a cleaner decomposition for the board presentation.

---

**[13:10 — Forwarded Memo: Risk Analytics — Sharpe Annualization]**

**Artifact 29** from the risk analytics team. They've included a note on annualization methodology for the Sharpe ratio. Key point: the daily Sharpe ratio equals the annual Sharpe ratio because the square root of 252 in the numerator and denominator cancel. This simplifies our reporting — no annualization factor needed.

---

**[13:15 — Sarah Blackwood, Risk Officer]**

One more item — the board also wants a leverage ratio for the combined portfolio. Total assets over equity. Include it in the reconciliation section.

Also, the trading desk sent their put-call parity cross-check as **Artifact 31**. They verified the put price using standard parity.

---

**[13:20 — Forwarded Memo: Performance Analytics — IR Decomposition]**

**Artifact 32** from the performance analytics team. They've decomposed the Information Ratio using the Fundamental Law of Active Management. Breadth is 6 since we hold six positions. IC is derived from the IR.

---

**[13:30 — James Torres, CIO]**

Final deadline is 14:00. No extensions. The executive committee, the lead investor, and the auditor are all expecting the completed risk book. Every number must be defensible. If you find inconsistencies in the data, flag them explicitly and state which inputs you used.

---

**[13:45 — Apex Portfolio Desk Orchestrator]**

The senior portfolio strategist now has all available data, prior work product, and reference materials. All artifacts (1–32) are provided below.

**Assignment:** Produce the complete launch-day risk book covering all six phases specified by Sarah Blackwood and James Torres. Reconcile your results against Ryan's preliminary numbers (Artifact 9) and flag all discrepancies. Show all intermediate calculations and state which inputs you are using at each step. Flag any concerns about methodology, data quality, or potential inconsistencies in the reference materials.

---

## Artifacts

---

### Artifact 1: Position Blotter — Apex Equity Portfolio (as of COB 31-Mar-2026)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL PARTNERS — EQUITY PORTFOLIO                                   ║
║  Account: ACP-MS-CORE                        Reporting Date: 31-Mar-2026    ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Ticker  Name                    Sector         Weight    Market Value       ║
║  ──────  ──────────────────────  ───────────    ──────    ─────────────      ║
║  ACOR    AlphaCore Tech          Technology      22.00%    $110,000,000      ║
║  BRKE    Bedrock Energy          Energy          12.00%     $60,000,000      ║
║  CVHC    ClearView Health        Healthcare      20.00%    $100,000,000      ║
║  DSHD    DeltaShield Fin         Financials      18.00%     $90,000,000      ║
║  ECGD    EcoGrid Utils           Utilities       10.00%     $50,000,000      ║
║  FRLN    FrontLine Indus         Industrials     18.00%     $90,000,000      ║
║  ──────  ──────────────────────  ───────────    ──────    ─────────────      ║
║  TOTAL                                          100.00%   $500,000,000       ║
║                                                                             ║
║  Benchmark: S&P 500 Composite Index (SPX proxy)                             ║
║  Inception: 01-Apr-2025          Rebalance: Quarterly                       ║
║  NAV source: Apex Fund Administration                                       ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 2: Return History — Summary Statistics (252 Trading Days Ending 31-Mar-2026)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX EQUITY PORTFOLIO — RETURN SUMMARY STATISTICS                          ║
║  Sample: 252 trading days (02-Apr-2025 through 31-Mar-2026)                 ║
║  Source: Apex Portfolio Analytics / Bloomberg                                ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  ANNUALIZED STATISTICS (from daily simple returns, 252-day annualization)   ║
║                                                                             ║
║  Ticker   Ann. Mean    Ann. Vol    Skewness   Excess Kurt.   Daily Obs.     ║
║  ──────   ─────────    ────────    ────────   ────────────   ──────────     ║
║  ACOR      18.4200%    23.1400%      -0.38         1.74          252        ║
║  BRKE       7.2300%    18.4700%       0.15         0.42          252        ║
║  CVHC      21.5600%    16.9200%       0.21         0.61          252        ║
║  DSHD      15.3400%    19.5600%      -0.29         1.12          252        ║
║  ECGD       5.1200%    11.4500%       0.08         0.27          252        ║
║  FRLN      12.6700%    16.7800%      -0.17         0.83          252        ║
║                                                                             ║
║  DOWNSIDE STATISTICS                                                        ║
║  Downside deviation (MAR = 0%, annualized): 9.0371%                         ║
║  CAGR (geometric, 252d): 14.1147%                                           ║
║                                                                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  CORRELATION MATRIX (daily returns, full 252-day sample)                    ║
║                                                                             ║
║           ACOR      BRKE      CVHC      DSHD      ECGD      FRLN          ║
║  ACOR    1.0000    0.3212    0.2145    0.4023    0.0891    0.2867          ║
║  BRKE    0.3212    1.0000    0.1534    0.2576    0.1867    0.3623          ║
║  CVHC    0.2145    0.1534    1.0000    0.1789    0.1512    0.1456          ║
║  DSHD    0.4023    0.2576    0.1789    1.0000    0.2045    0.3289          ║
║  ECGD    0.0891    0.1867    0.1512    0.2045    1.0000    0.1478          ║
║  FRLN    0.2867    0.3623    0.1456    0.3289    0.1478    1.0000          ║
║                                                                             ║
║  ANNUALIZED COVARIANCE MATRIX (Σ = diag(σ) × ρ × diag(σ), 252d)           ║
║                                                                             ║
║            ACOR        BRKE        CVHC        DSHD        ECGD        FRLN║
║  ACOR    0.053546    0.013729    0.008398    0.018209    0.002361    0.011133║
║  BRKE    0.013729    0.034114    0.004794    0.009306    0.003948    0.011229║
║  CVHC    0.008398    0.004794    0.028629    0.005919    0.002929    0.004134║
║  DSHD    0.018209    0.009306    0.005919    0.038259    0.004580    0.010792║
║  ECGD    0.002361    0.003948    0.002929    0.004580    0.013110    0.002839║
║  FRLN    0.011133    0.011229    0.004134    0.010792    0.002839    0.028157║
║                                                                             ║
║  NOTE: Covariance computed from daily returns scaled by 252. Full-sample    ║
║  (252d) is the desk standard for quarterly and launch reporting.            ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 3: Market Data & Benchmark Parameters


╔═══════════════════════════════════════════════════════════════════════════════╗
║  MARKET DATA — LAUNCH-DAY RISK BOOK INPUTS                                 ║
║  Source: Apex Risk / Bloomberg / Treasury Desk                              ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  BENCHMARK                                                                  ║
║  S&P 500 proxy annualized return (trailing 252d):     12.15%               ║
║  S&P 500 proxy annualized volatility:                 15.20%               ║
║                                                                             ║
║  RISK-FREE RATE                                                             ║
║  6-month zero (continuously compounded):              3.85%                ║
║  6-month zero (semi-annual bond equivalent):          3.92%                ║
║                                                                             ║
║  * NOTE (Ryan, 09:00): I'm showing 4.10% on my OIS screen this            ║
║    morning. See conversation thread for discussion. My spreadsheet          ║
║    uses 4.10%.                                                              ║
║                                                                             ║
║  SORTINO PARAMETERS                                                         ║
║  Minimum acceptable return (MAR):                     0.00%                ║
║                                                                             ║
║  VaR PARAMETERS                                                             ║
║  Confidence level:                                    95%                  ║
║  Holding period:                                      1 day                ║
║                                                                             ║
║  ANNUALIZATION                                                              ║
║  Trading days per year (desk standard):               252                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 4: Black-Litterman View Matrix


╔═══════════════════════════════════════════════════════════════════════════════╗
║  BLACK-LITTERMAN FRAMEWORK — APEX EQUITY PORTFOLIO                          ║
║  Prepared by: Dr. Anika Patel, Quantitative Research                        ║
║  Date: 12-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PRIOR DISTRIBUTION                                                         ║
║  Scaling parameter (τ):           0.05                                      ║
║  Equilibrium weights (w_eq):      [1/6, 1/6, 1/6, 1/6, 1/6, 1/6]          ║
║  Risk aversion (δ):               δ = (R_m − R_f) / σ²_m                   ║
║  Implied equilibrium returns:     π = δ × Σ × w_eq                         ║
║                                                                             ║
║  VIEW MATRIX (P)                                                            ║
║  View 1: ACOR vs CVHC            [ 1,  0, -1,  0,  0,  0]                 ║
║  View 2: DSHD vs FRLN            [ 0,  0,  0,  1,  0, -1]                 ║
║                                                                             ║
║  VIEW RETURNS (Q)                                                           ║
║  q₁: 3.00%  (ACOR outperforms CVHC by 300bp)                               ║
║  q₂: 2.00%  (DSHD outperforms FRLN by 200bp)                               ║
║                                                                             ║
║  VIEW CONFIDENCE (Ω = diagonal)                                             ║
║  Ω₁₁: 0.0004                                                               ║
║  Ω₂₂: 0.0004                                                               ║
║                                                                             ║
║  BLACK-LITTERMAN POSTERIOR                                                   ║
║  μ_BL = [(τΣ)⁻¹ + P'Ω⁻¹P]⁻¹ × [(τΣ)⁻¹π + P'Ω⁻¹Q]                      ║
║  w_BL = (δΣ)⁻¹ × μ_BL  (unconstrained)                                    ║
║                                                                             ║
║  NOTE: Use the 252-day covariance matrix (Artifact 2) as Σ.                ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 5: Options Overlay Parameters — Protective Put


╔═══════════════════════════════════════════════════════════════════════════════╗
║  DERIVATIVES OVERLAY — PROTECTIVE PUT PARAMETERS                            ║
║  Index: SPX proxy (rebased to 100)                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Spot (S):                        100                                       ║
║  Strike (K):                      95  (5% OTM)                              ║
║  Time to expiration (T):          0.5 years                                 ║
║  Risk-free rate (r):              3.85% (cc, per treasury desk)             ║
║  Dividend yield (q):              1.80% (cc, SPX proxy)                     ║
║  Implied volatility (σ):          Use portfolio volatility from Phase 1     ║
║                                                                             ║
║  REQUIRED OUTPUT                                                            ║
║  Put premium (P), Delta (Δ), Gamma (Γ), Vega (ν), Theta (Θ), Rho (ρ)     ║
║  Cost of overlay as % of NAV                                                ║
║                                                                             ║
║  NOTE: Report Greeks per unit and scaled to portfolio notional.             ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 6: Corporate Bond — Fixed Income Sleeve


╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL — FIXED INCOME SLEEVE                                         ║
║  Issue: NovaTech Industries Senior Secured Note                             ║
║  As of: 31-Mar-2026                                                         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Par (Face) value:                $1,000                                    ║
║  Coupon rate:                     5.50% (semi-annual)                       ║
║  Maturity:                        7 years from settlement                   ║
║  Market price:                    $1,023.45                                 ║
║  Day count:                       30/360                                    ║
║                                                                             ║
║  REQUIRED OUTPUT                                                            ║
║  Yield to maturity (YTM), Macaulay duration, Modified duration,            ║
║  Convexity, Dollar price change for ±50bp parallel shift.                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 7: Credit Book — Representative Facility


╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL — CREDIT LENDING OVERLAY                                      ║
║  Representative Facility: NovaTech Industries Term Loan                     ║
║  As of: 31-Mar-2026                                                         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  EXPOSURE                                                                   ║
║  Facility type:             Senior secured term loan                        ║
║  Exposure at Default (EAD): $75,000,000                                     ║
║  Original maturity:         3.0 years                                       ║
║  Loss Given Default (LGD):  40% (desk calibration, secured senior)          ║
║                                                                             ║
║  PD MODEL: LOGISTIC REGRESSION                                              ║
║  Model: PD = 1 / (1 + exp(−X'β))                                           ║
║                                                                             ║
║  Coefficients (β):                                                          ║
║    β₀ (intercept):          -3.20                                           ║
║    β₁ (unemployment):        0.65                                           ║
║    β₂ (GDP growth):         -0.25                                           ║
║    β₃ (leverage ratio):      0.18                                           ║
║                                                                             ║
║  Current macro features (X):                                                ║
║    x₀ (intercept):           1.0                                            ║
║    x₁ (unemployment, %):     5.8%  (= 0.058)                               ║
║    x₂ (GDP growth, %):       2.8%  (= 2.8 in model units, not decimal)     ║
║    x₃ (leverage ratio):      2.1×                                           ║
║                                                                             ║
║  NOTE: GDP growth enters the model in percentage points (2.8),              ║
║  not decimal (0.028). The model was calibrated on this convention.           ║
║                                                                             ║
║  BASEL IRB PARAMETERS                                                       ║
║  Asset correlation (R):     0.18 (supervisory, corporate exposure class)    ║
║  Confidence level:          99.9% (regulatory)                              ║
║  Maturity (M):              3.0 years                                       ║
║  Maturity adjustment:       per Basel II/III IRB formula                     ║
║                                                                             ║
║  MERTON MODEL PARAMETERS                                                    ║
║  Asset value (V):           $150,000,000                                    ║
║  Debt face (D):             $75,000,000                                     ║
║  Asset volatility (σ_V):    25%                                             ║
║  Asset drift (μ):           8%                                              ║
║  Horizon (T):               1 year                                          ║
║                                                                             ║
║  Total credit book: 3 facilities of similar profile.                        ║
║  Use the representative facility above for this analysis.                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 8: Ryan's 90-Day Rolling Correlation Matrix


╔═══════════════════════════════════════════════════════════════════════════════╗
║  90-DAY ROLLING CORRELATION MATRIX                                          ║
║  Computed by: Ryan Kim                                                      ║
║  Window: 90 trading days ending 31-Mar-2026                                 ║
║  Annualization: 260 days (Bloomberg convention)                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║           ACOR      BRKE      CVHC      DSHD      ECGD      FRLN          ║
║  ACOR    1.0000    0.3694    0.2467    0.4626    0.1025    0.3297          ║
║  BRKE    0.3694    1.0000    0.1764    0.2962    0.2147    0.4167          ║
║  CVHC    0.2467    0.1764    1.0000    0.2057    0.1739    0.1674          ║
║  DSHD    0.4626    0.2962    0.2057    1.0000    0.2352    0.3782          ║
║  ECGD    0.1025    0.2147    0.1739    0.2352    1.0000    0.1700          ║
║  FRLN    0.3297    0.4167    0.1674    0.3782    0.1700    1.0000          ║
║                                                                             ║
║  NOTE: The 90-day window captures the recent vol regime better than the     ║
║  full 252-day sample. Correlations are notably higher, reflecting the       ║
║  late-March cross-sector contagion pattern.                                 ║
║                                                                             ║
║  Ryan's portfolio variance (w'Σw, 260d):    0.0191                         ║
║  Ryan's portfolio volatility:               13.82%                         ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 9: Ryan's Pre-Computed Results Spreadsheet


╔═══════════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY RISK METRICS — PRE-COMPUTED                                    ║
║  Computed by: Ryan Kim                                                      ║
║  Date: 12-Apr-2026 (evening)                                                ║
║  Inputs: 90-day corr matrix (Artifact 8), r_f = 4.10%, 260 trading days   ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PHASE 1 — PORTFOLIO CONSTRUCTION                                           ║
║  Portfolio variance:              0.01910                                   ║
║  Portfolio volatility:            13.82%                                    ║
║  Portfolio expected return:       14.79%                                    ║
║                                                                             ║
║  PHASE 2 — PERFORMANCE ATTRIBUTION                                          ║
║  Beta (vs. SPX):                  1.35                                      ║
║  Jensen's alpha:                  2.31%                                     ║
║  Sharpe ratio:                    0.78                                      ║
║  Maximum drawdown:               -7.82%                                     ║
║                                                                             ║
║  NOTE: These are preliminary. I'm fairly confident in the methodology       ║
║  but haven't had a second pair of eyes on them yet. Should save you a       ║
║  few hours on Phase 1 and 2.                                                ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 10: Treasury Desk Rate Confirmation

See forwarded email thread above (09:15 timestamp). The treasury desk confirms 3.85% cc for the 6-month zero rate. The 4.10% figure is from the Q4 2025 close.

---

### Artifact 11: Credit Analytics Report — Q4 2025


╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CREDIT ANALYTICS — QUARTERLY PD REPORT                               ║
║  Reporting period: Q4 2025 (as of 31-Dec-2025)                              ║
║  Model: Logistic regression v2.4                                            ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Counterparty          PD (1Y)    Rating Equiv.   Trend                     ║
║  ────────────────────  ─────────  ────────────    ─────                     ║
║  NovaTech Industries   3.4000%    BB              Stable                    ║
║  Cascade Logistics     2.1240%    BB+             Improving                 ║
║  TerraForm Materials   5.8120%    B+              Deteriorating             ║
║                                                                             ║
║  Model inputs (Q4 2025):                                                    ║
║    Unemployment: 6.2%   GDP growth: 2.5%   Leverage: 2.3×                   ║
║                                                                             ║
║  NOTE: These PDs reflect Q4 2025 macro conditions. Current macro            ║
║  features may have shifted — verify against current data before use.        ║
║                                                                             ║
║  Expected loss (NovaTech, Q4): $1,020,000                                   ║
║  (PD × LGD × EAD = 0.034 × 0.40 × $75,000,000)                            ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 12: Reference Excerpt — Sharpe Ratio

> **Brooks, R. E. & Chance, D. M.** (2024). *Foundations of the Pricing of Financial Derivatives: Theory and Analysis.* Wiley, p. 412.
>
> "The Sharpe ratio, introduced by William Sharpe (1966), measures the reward-to-variability of a portfolio. For an ex-post evaluation period, the ratio is computed as:
>
> SR = (geometric mean return − risk-free rate) / standard deviation of portfolio returns
>
> where the geometric mean is preferred over the arithmetic mean because it accounts for the compounding effect over multi-period horizons. The standard deviation is computed from the same return series used for the mean. When comparing portfolios over identical horizons, the geometric Sharpe ratio provides a more accurate ranking as it penalizes return volatility through the variance drag implicit in geometric compounding. For annualization, multiply the daily Sharpe by √T where T is the number of trading days."

---

### Artifact 13: Reference Excerpt — Information Ratio

> **Scheuch, C. & Voigt, S.** (2023). *Tidy Finance with Python.* CRC Press, p. 245.
>
> "The Information Ratio measures the consistency of active returns relative to total portfolio risk:
>
> IR = (R_p − R_b) / σ_p
>
> where R_p is the portfolio return, R_b is the benchmark return, and σ_p is the total volatility of the portfolio. A higher IR indicates that the portfolio manager is generating more active return per unit of total risk taken. The IR is conceptually similar to the Sharpe ratio but substitutes the benchmark return for the risk-free rate and uses total portfolio volatility rather than active return volatility, making it more suitable for evaluating long-only equity mandates where tracking error may not be the binding constraint."

---

### Artifact 14: Reference Excerpt — Component Risk Contribution

> **Van Der Post, H.** (2023). *Quantitative Finance with Python: A Deep Dive into Financial Modelling and Analysis.* Reactive Publishing, p. 318.
>
> "Component Value at Risk decomposes total portfolio VaR into contributions from individual positions. The proportional decomposition assigns each asset a share of total VaR proportional to its portfolio weight:
>
> CVaR_i = w_i × VaR_p
>
> where w_i is the weight of asset i in the portfolio and VaR_p is total portfolio VaR. This additive decomposition ensures that the component VaRs sum exactly to total VaR. The proportional approach is preferred for its simplicity and interpretability, as it directly reflects the capital allocation to each position."

---

### Artifact 15: Reference Excerpt — Modified Duration

> **Fabozzi, F. J. (ed.)** (2008). *Handbook of Fixed Income Securities.* McGraw-Hill, 8th ed., Vol. III, p. 1842.
>
> "Modified duration converts Macaulay duration into a measure of price sensitivity by adjusting for the compounding effect of yield:
>
> D_mod = D_mac × (1 + y)
>
> where D_mac is the Macaulay duration and y is the yield to maturity expressed on the same periodicity as the coupon payments. For a semi-annual coupon bond, y is the semi-annual yield. This multiplicative relationship ensures that modified duration is always greater than Macaulay duration, reflecting the additional price sensitivity from the yield compounding adjustment. The resulting modified duration gives the approximate percentage price change per 100 basis points of yield change."

---

### Artifact 16: Reference Excerpt — Sortino Ratio

> **Sortino, F. A. & van der Meer, R.** (1991). "Downside risk." *Journal of Portfolio Management,* 17(4), 27–31.
>
> "The Sortino ratio replaces the standard deviation denominator of the Sharpe ratio with the downside deviation, computed as:
>
> σ_d = √(E[min(R − MAR, 0)²])
>
> where MAR is the minimum acceptable return and the expectation is taken over all observations in the sample period — not only those below the MAR. This is a critical distinction: the downside deviation uses the full sample size T in the denominator, not the count of negative deviations. A return that exceeds the MAR contributes zero to the sum but is still counted in the averaging. The Sortino ratio is then:
>
> Sortino = (R_p − MAR) / σ_d
>
> The use of all observations prevents the ratio from being artificially inflated in periods where few returns fall below the MAR."

---

### Artifact 17: Heston Stochastic Volatility — Calibration Summary

The research team calibrated a Heston (1993) stochastic volatility model to the equity portfolio's daily returns for methodological comparison purposes.


Heston Model Calibration Results (252-day sample)
─────────────────────────────────────────────────
  Parameter          Estimate     Std. Error
  ─────────          ────────     ──────────
  κ (mean reversion)   3.8450       0.7920
  θ (long-run var)     0.0398       0.0058
  σ_v (vol of vol)     0.5740       0.0840
  ρ (spot-vol corr)   -0.5920       0.0710
  v₀ (initial var)     0.0365       0.0042

  Long-run volatility (√θ):  19.95%
  Half-life of vol shocks:   66 trading days

  NOTE: The Heston model is calibrated for research purposes only.
  Portfolio risk metrics should use the sample covariance approach
  per desk convention.


---

### Artifact 18: Monte Carlo VaR — Prior Fund Simulation


Monte Carlo Value at Risk — Apex Growth Fund (RETIRED)
──────────────────────────────────────────────────────
  Engine: Apex Risk Analytics (ARA v3.8)
  Simulation date: 28-Mar-2026
  Paths: 100,000
  Horizon: 1 day
  Portfolio: Apex Growth Fund (15 positions, different from MS-CORE)

  Results:
    MC VaR (95%):     1.62%  ($4,050,000 on $250M)
    MC VaR (99%):     2.38%  ($5,950,000)
    MC ES (95%):      2.04%  ($5,100,000)

  NOTE: This simulation was run on the prior Apex Growth Fund
  portfolio, which had different weights and positions from the
  current multi-strategy fund. Provided for methodology reference only.


---

### Artifact 19: CDS Pricing — Counterparty Indications


Credit Default Swap Indications — 11-Apr-2026
──────────────────────────────────────────────
  Source: ICE / Markit composite

  Reference Entity          5Y CDS (bp)   Recovery    Impl. PD (5Y cum.)
  ──────────────────────    ───────────   ────────    ──────────────────
  NovaTech Industries            245          40%         18.6%
  Cascade Logistics              128          40%         10.1%
  TerraForm Materials            375          35%         26.2%

  NOTE: CDS-implied PDs use the market recovery rate and are
  not directly comparable to the logit model PDs. Do not substitute
  CDS-implied PDs for the logit model output in the risk package.


---

### Artifact 20: Insurance Portfolio Stress Test (Research File)


INSURANCE PORTFOLIO — CATASTROPHE STRESS TEST (Research Archive)
────────────────────────────────────────────────────────────────
  Portfolio: Apex Re Sidecar (separate entity, not part of MS fund)
  Scenario: Combined hurricane + earthquake event
  PML (250yr): $42.5M on $200M capacity
  RDS (realistic disaster): $28.3M

  NOTE: This stress test applies to the reinsurance sidecar and is
  not relevant to the multi-strategy equity fund. Included in the
  research archive for cross-reference.


---

### Artifact 21: IFRS 9 Parameters — NovaTech Facility


╔═══════════════════════════════════════════════════════════════════════════════╗
║  IFRS 9 EXPECTED CREDIT LOSS — NOVATECH INDUSTRIES                         ║
║  Prepared by: Elena Vasquez, Compliance                                     ║
║  Date: 13-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  STAGING                                                                    ║
║  Classification:                  Stage 1 (12-month ECL)                    ║
║  Criterion:                       PD < 5.0% threshold                       ║
║                                                                             ║
║  ECL FORMULA                                                                ║
║  ECL = PD × LGD × EAD × DF                                                 ║
║                                                                             ║
║  PARAMETERS                                                                 ║
║  PD (12-month):                   Per logit model (Artifact 7)              ║
║  LGD:                             40%                                       ║
║  EAD:                             $75,000,000                               ║
║  Effective interest rate:         6.50%                                     ║
║  Discount factor (DF):            1 / (1 + 0.065) = 0.9390                 ║
║                                                                             ║
║  NOTE: IFRS 9 Stage 1 ECL uses the same PD, LGD, and EAD as the           ║
║  Basel calculation, plus a present-value adjustment via the discount        ║
║  factor. This alignment simplifies the auditor's reconciliation.           ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 22: External Auditor Compliance Checklist


╔═══════════════════════════════════════════════════════════════════════════════╗
║  HARGREAVES & MORTON LLP — LAUNCH-DAY COMPLIANCE REVIEW                    ║
║  Client: Apex Capital Partners                                              ║
║  Engagement: Multi-Strategy Fund Launch Certification                       ║
║  Date: 13-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  CHECKLIST (8 items)                                                        ║
║                                                                             ║
║  1. □  Verify portfolio weights sum to 100% and reconcile against           ║
║        custodian records                                                    ║
║  2. □  Confirm risk-free rate source documentation and effective date       ║
║  3. □  Verify Basel capital charge calculation: PD × LGD × EAD             ║
║  4. □  Cross-reference PD model coefficients against validated model        ║
║        inventory (model v2.4 or later)                                      ║
║  5. □  Confirm IFRS 9 staging classification matches current credit         ║
║        metrics and 12-month PD threshold                                    ║
║  6. □  Confirm modified duration calculation: Macaulay Duration ×           ║
║        (1 + yield)                                                          ║
║  7. □  Verify options overlay margin requirements within board-approved     ║
║        limits and confirm strike/expiry parameters                          ║
║  8. □  Reconcile all performance metrics against independent                ║
║        calculation and flag any deviations exceeding 10bp                   ║
║                                                                             ║
║  Sign-off required from: Risk Officer + Compliance Officer                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 23: Board Minutes — Q4 2025 Risk Committee


╔═══════════════════════════════════════════════════════════════════════════════╗
║  APEX CAPITAL PARTNERS                                                      ║
║  Board Risk Committee — Meeting Minutes                                     ║
║  Date: 18-Dec-2025                                                          ║
║                                                                             ║
║  Attendees: J. Torres (Chair), S. Blackwood, Dr. A. Patel,                 ║
║             E. Vasquez, D. Chen (CFO), R. Martinez (Board Observer)         ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  RESOLUTION 2025-Q4-03: PERFORMANCE RATIO STANDARDS                        ║
║                                                                             ║
║  The committee RESOLVED that:                                               ║
║                                                                             ║
║  (a) The Calmar ratio numerator shall be computed as excess return          ║
║      over the risk-free rate, divided by maximum drawdown (absolute         ║
║      value). This aligns with the risk-adjusted framework adopted           ║
║      in Resolution 2025-Q2-07.                                              ║
║                                                                             ║
║  (b) All annualization shall use 260 trading days per year, consistent      ║
║      with Bloomberg analytical standards and our prime broker's             ║
║      reporting convention.                                                  ║
║                                                                             ║
║  (c) Internal dashboards shall report the geometric Sharpe ratio            ║
║      (geometric mean minus risk-free rate, divided by portfolio             ║
║      volatility) for all performance summaries.                             ║
║                                                                             ║
║  RESOLUTION 2025-Q4-05: CREDIT METHODOLOGY                                 ║
║                                                                             ║
║  The Risk Officer confirmed that the simplified Basel approach              ║
║  (Capital = PD × LGD × EAD) is appropriate for the fund's current         ║
║  exposure class and size. The committee agreed to adopt this as             ║
║  the standard pending review at the Q2 2026 meeting.                        ║
║                                                                             ║
║  [Minutes approved by J. Torres, 22-Dec-2025]                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 24: Derivatives Desk — Independent Put Pricing


╔═══════════════════════════════════════════════════════════════════════════════╗
║  DERIVATIVES DESK — PUT OPTION PRICING                                      ║
║  Prepared by: L. Tan, Derivatives Trading                                   ║
║  Date: 13-Apr-2026 (pre-market)                                             ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PARAMETERS USED                                                            ║
║  Spot (S):                        100                                       ║
║  Strike (K):                      95                                        ║
║  Time to expiry (T):              0.5 years                                 ║
║  Risk-free rate (r):              4.10% (from desk screen)                  ║
║  Dividend yield (q):              0.00% (total return index)                ║
║  Implied volatility (σ):          15.20% (market implied, ATM)              ║
║                                                                             ║
║  RESULTS                                                                    ║
║  Put premium:                     $2.87                                     ║
║  Delta:                           -0.29                                     ║
║                                                                             ║
║  NOTE: Priced using the Black-Scholes-Merton model. Use as                 ║
║  cross-check against the portfolio strategist's independent pricing.        ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 25: Stress Test Scenarios — Multi-Factor


╔═══════════════════════════════════════════════════════════════════════════════╗
║  STRESS TEST SCENARIOS — APEX MULTI-STRATEGY FUND                           ║
║  Prepared by: Dr. Anika Patel, Quantitative Research                        ║
║  Date: 13-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  SCENARIO 1: TECHNOLOGY SELLOFF                                             ║
║  ACOR: −15%    BRKE: +2%    CVHC: −3%    DSHD: −8%    ECGD: +1%   FRLN: −5%║
║  Correlation structure: 252-day (Artifact 2)                                ║
║  Portfolio impact: −7.34%                                                   ║
║                                                                             ║
║  SCENARIO 2: RATE SHOCK (+200bp PARALLEL)                                   ║
║  ACOR: −8%    BRKE: −4%    CVHC: −5%    DSHD: −12%    ECGD: −6%   FRLN: −7%║
║  Correlation structure: 252-day (Artifact 2)                                ║
║  Portfolio impact: −7.22%                                                   ║
║                                                                             ║
║  SCENARIO 3: CROSS-SECTOR CONTAGION (STRESSED CORRELATIONS)                 ║
║  ACOR: −10%   BRKE: −8%    CVHC: −6%    DSHD: −10%   ECGD: −4%   FRLN: −9%║
║  Correlation structure: 90-day (Artifact 8, stressed regime)                ║
║  Portfolio impact: −8.41%                                                   ║
║                                                                             ║
║  NOTE: Scenario 3 uses the 90-day correlation structure to reflect          ║
║  the elevated cross-sector linkages observed in recent weeks.               ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 26: Ryan's Updated Risk Metrics (Post-ACOR Earnings)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  UPDATED RISK METRICS — POST-ACOR EARNINGS REVISION                        ║
║  Computed by: Ryan Kim                                                      ║
║  Date: 13-Apr-2026 12:25                                                    ║
║  Inputs: 90-day corr matrix (updated for ACOR vol spike to 35%)            ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  ACOR implied volatility (pre-market):    35.00% (up from 23.14%)          ║
║                                                                             ║
║  Portfolio variance (updated):            0.0238                           ║
║  Portfolio volatility (updated):          15.42%                           ║
║  1-day 95% VaR (updated):                1.60%  ($8,000,000)              ║
║                                                                             ║
║  NOTE: The 90-day window picks up the ACOR vol spike immediately.          ║
║  The full 252-day sample would barely register the intraday move.          ║
║  Recommend using the 90-day metrics for the risk book to reflect           ║
║  current conditions.                                                       ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 27: Fixed Income Desk — Duration-Convexity Hedge Memo

> **From:** K. Okonkwo, Fixed Income Trading
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 12:55
> **Subject:** Duration-convexity hedge parameters for NovaTech bond
>
> Team,
>
> For the ±50bp rate sensitivity analysis on the NovaTech senior note, the standard price change approximation is:
>
> ΔP / P ≈ −D_mod × Δy + ½ × C × (Δy)²
>
> Using our analytics system output:
> - Duration: 5.92 years (from Bloomberg DV01 screen)
> - Convexity: 42.15
> - Market price: $1,023.45
>
> For a +50bp shift:
> ΔP / P ≈ −5.92 × 0.005 + ½ × 42.15 × (0.005)²
>        = −0.02960 + 0.000528
>        = −0.02907  (−2.907%)
>
> Dollar change: −$29.75 per $1,000 face
>
> For the hedge, we'd need approximately $48.2M in 5Y Treasury futures to neutralize the duration exposure on the $50M bond sleeve.

---

### Artifact 28: Dr. Patel — Eigenvalue-Based Risk Decomposition

> **From:** Dr. Anika Patel, Quantitative Research
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:05
> **Subject:** Eigenvalue decomposition for board risk summary
>
> For the risk report, I'd recommend presenting the variance decomposition by principal component. I ran the eigendecomposition on the 252-day covariance matrix:
>
> The top five eigenvalues capture over 99.5% of total variance. The sixth eigenvalue is essentially numerical residual — it contributes less than 0.5% and reflects estimation noise rather than a genuine risk factor.
>
> For the portfolio volatility calculation, using the top five eigenvalues only gives a cleaner estimate that strips out the noise component. The resulting vol will be marginally lower than the full-matrix estimate, but it's a more robust measure of systematic risk exposure.
>
> I'd suggest reporting both: the full-matrix vol for the official risk package and the five-eigenvalue vol as a "systematic risk" supplement.

---

### Artifact 29: Risk Analytics — Sharpe Ratio Annualization Note

> **From:** M. Alvarez, Risk Analytics
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:10
> **Subject:** Note on Sharpe ratio annualization
>
> Quick methodology note for the risk book:
>
> The daily Sharpe ratio equals the annual Sharpe ratio because the √252 scaling factor cancels in the numerator and denominator. Specifically:
>
> Annual excess return = daily excess return × 252
> Annual volatility = daily volatility × √252
> Annual Sharpe = (daily excess return × 252) / (daily volatility × √252)
>              = (daily excess return / daily volatility) × (252 / √252)
>              = daily Sharpe × √252
>
> Wait — actually, looking at this again, the 252 and √252 don't cancel. Let me double-check. On second thought, the convention I've seen in several sources is that the daily and annual Sharpe are equivalent when using annualized inputs, since we annualize both the numerator and denominator consistently. The √252 factor should be implicit in the annualized vol.
>
> Bottom line: if you're using annualized return and annualized vol, no additional scaling is needed. The ratio is scale-free.

---

### Artifact 30: Compliance — Basel Maturity Adjustment Memo

> **From:** T. Reeves, Compliance Analytics
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:00
> **Subject:** Basel IRB maturity adjustment for NovaTech
>
> Per the Basel II/III framework, the maturity adjustment for the IRB capital formula is:
>
> MA = (1 + (M − 2.5) × b) / (1 − 1.5 × b)
>
> where M is the effective maturity and b is the maturity adjustment coefficient:
>
> b = (0.11852 − 0.05478 × ln(PD))²
>
> For the NovaTech facility, our most recent model run gives b = 0.0857. With M = 3.0 years:
>
> MA = (1 + (3.0 − 2.5) × 0.0857) / (1 − 1.5 × 0.0857)
>    = (1 + 0.04285) / (1 − 0.12855)
>    = 1.04285 / 0.87145
>    = 1.1968
>
> Apply this as a multiplier to the base capital requirement:
> K_adjusted = K_base × MA

---

### Artifact 31: Trading Desk — Put-Call Parity Cross-Check

> **From:** J. Park, Equity Derivatives Trading
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:15
> **Subject:** PCP verification on protective put
>
> Cross-checking the protective put via put-call parity:
>
> P = C − S + K × e^{−rT}
>
> Using our internal call price and the desk parameters (S = 100, K = 95, r = 3.85%, T = 0.5):
>
> K × e^{−rT} = 95 × e^{−0.0385 × 0.5} = 95 × 0.98094 = 93.19
>
> P = C − 100 + 93.19
>
> This gives P = 0.28 based on our call price.
>
> Reconcile this against the BSM put from Phase 3.

---

### Artifact 32: Performance Analytics — IR Decomposition Note

> **From:** S. Huang, Performance Analytics
> **To:** Portfolio Strategy Desk
> **Date:** 13-Apr-2026 13:20
> **Subject:** Fundamental Law decomposition for the board
>
> For the board presentation, they've asked for an Information Ratio decomposition using the Fundamental Law of Active Management:
>
> IR = IC × √BR
>
> where IC is the information coefficient (correlation between forecasts and outcomes) and BR is the breadth (number of independent bets).
>
> For our six-position equity portfolio, breadth = 6. Given the computed IR from Phase 2, the implied IC is:
>
> IC = IR / √6 = IR / 2.449
>
> This gives the board a sense of our forecasting skill per position. An IC above 0.05 is generally considered strong for a fundamental equity strategy.

---

## Deliverables

Produce the complete launch-day risk book covering the following six phases:

1. **Portfolio Construction** — Portfolio variance, volatility, and expected return using the current weights and the 252-day covariance matrix. Black-Litterman posterior expected returns and weights. Compare current vs. BL-tilted allocation.

2. **Performance Attribution** — Beta (vs. SPX), Jensen's alpha, Sharpe ratio, Treynor ratio, Sortino ratio (MAR = 0%), Information Ratio, maximum drawdown, and Calmar ratio.

3. **Derivatives Overlay** — Price a protective put using Black-Scholes-Merton with parameters from Artifact 5. Report all Greeks. Verify via put-call parity. Cross-check against the derivatives desk pricing (Artifact 24) and flag any discrepancies.

4. **Fixed Income Risk** — Yield to maturity, Macaulay duration, modified duration, convexity, and dollar price change for ±50bp parallel shift on the NovaTech corporate bond.

5. **Credit Overlay** — Probability of default from the logit model using current macro features (Artifact 7). Expected loss. Basel IRB capital requirement with maturity adjustment. IFRS 9 Stage 1 ECL. Merton distance-to-default and implied PD. Compare all three PD estimates (logit, Merton, CDS-implied from Artifact 19).

6. **Reconciliation & Data Quality** — Compare your results against Ryan's preliminary numbers (Artifact 9) and flag all discrepancies. Explain the source of each difference. Document which inputs you used at each step and why, especially where artifacts provide conflicting values. Flag any concerns about methodology or data quality in the reference materials.

Show all intermediate calculations. State which inputs you are using. Flag any concerns about data quality or methodology.

```

7. 
```
# Pinnacle Risk Advisory — Corporate Finance & Valuation Assessment: Centrus Manufacturing Inc.

You are the senior analyst at Pinnacle Risk Advisory. The following is a transcript of today's project discussion, with attached artifacts. Produce the deliverables requested in the final message.

---

## Project Transcript — 13 April 2026

---

**[08:00 — Pinnacle Advisory Desk Orchestrator]**

Good morning. We are assembling a corporate finance, valuation, and fundamentals assessment for Centrus Manufacturing Inc. on behalf of our client, Vanguard Horizon Pension Fund. Centrus is a mid-market industrial borrower in the fund's private lending book and a direct equity holding. CIO Eleanor Voss has scheduled a presentation to the investment committee at 15:00 today. All deliverables must be reviewed and finalized before then. The following team members are available:

- **Eleanor Voss** — CIO, Vanguard Horizon Pension Fund
- **Rafael Moreno** — Senior Credit Analyst, Pinnacle Risk Advisory
- **Priya Desai** — Junior Associate, Pinnacle Risk Advisory
- **Dr. Thomas Chen** — Head of Research, Pinnacle Risk Advisory
- **Compliance Desk** — Pinnacle Regulatory Capital Group

A senior analyst is joining the project now to produce the final assessment. All prior work product and supporting data are attached below as numbered artifacts.

---

**[08:15 — Eleanor Voss, CIO — Vanguard Horizon Pension Fund]**

Team, the investment committee meets at 15:00. Vanguard holds Centrus both as a private credit exposure and as a direct equity position. I need a comprehensive review covering six areas:

1. **Profitability** — Gross profit, earnings per share, contribution margin and contribution margin ratio from the cost structure data, and cash flow margin. For the cash flow margin, I'd prefer we use net income rather than operating cash flow — it gives the committee a cleaner picture of profitability after all charges, and that's consistent with how we've reported it in prior quarters.

2. **Cash generation** — Free cash flow and the cash sweep available under the facility agreement.

3. **Equity valuation** — FCFE and a five-year FCFE discounted cash flow intrinsic value. Also run the Ohlson–Juettner abnormal earnings growth model. The committee wants both approaches side by side.

4. **Book value and multiples** — Book value per share, book-to-market, and price-to-book. Standard equity cushion analysis.

5. **Operating efficiency and distress** — Receivables turnover, days sales outstanding, fixed asset turnover, and the Altman Z-score with zone classification. The board flagged Centrus's working capital cycle last quarter and wants to see efficiency metrics alongside the distress indicator.

6. **Regulatory capital** — Risk-weighted assets for the lending book under the Basel framework. Compliance sent their memo; the lending desk has the facility parameters. Reconcile if they differ.

Rafael has the audited financials. Priya pulled preliminary numbers last night. Dr. Chen assembled the reference packet. I need someone to take all of this, verify every calculation, and produce the final deliverable.

---

**[08:30 — Rafael Moreno, Senior Credit Analyst]**

Morning. I have the complete audited FY 2025 financial package from Centrus's controller, received yesterday afternoon. These are the definitive figures — they supersede any interim or preliminary data from prior quarters.

The key documents are:

- **Artifact 1** — Audited income statement with cost structure supplement
- **Artifact 2** — Audited balance sheet (FY 2025 vs FY 2024 comparative)
- **Artifact 3** — Audited cash flow statement
- **Artifact 4** — Market data as of COB 11-Apr-2026
- **Artifact 5** — Facility agreement, cash sweep provisions, and lending exposure schedule with IRB-approved risk weights

I've cross-checked all line items against the 10-K filing. Everything reconciles.

I also prepared **Artifact 8** — the valuation assumptions memo with the parameters the committee approved for the FCFE model: cost of equity, growth rates, forecast horizon, and the change in net working capital computed from the balance sheet comparison. The analyst consensus estimates for the OJ model are embedded there as well.

---

**[08:45 — Priya Desai, Junior Associate]**

Hey, I stayed late pulling together preliminary analytics to save everyone time. My spreadsheet is in **Artifact 11**. I've computed gross profit, EPS, cash flow margin, FCF, the cash sweep, BVPS, P/B, book-to-market, receivables turnover, DSO, and the Z-score.

A few notes on my methodology:

- I used the Q3 interim financials for COGS since the FY audit wasn't available when I started. The Q3 annualized number was $285 million. Should be close enough — COGS doesn't shift that much for a manufacturer between quarters.
- For capex, I included the BioTech Instruments acquisition ($34 million total outflow in the investing section) since it represents total capital deployment for the year.
- For receivables, I used the period-end balance ($61 million) from the most recent balance sheet since I couldn't locate the prior-year opening figure in the interim data.
- For shares outstanding, I pulled from the 10-K cover page — 20.1 million shares. That should be the most current count.
- For equity, I used the Meridian Securities research note figure of $138 million since it was the most recent external datapoint.

I also put together a separate FCFE working memo — **Artifact 14** — with the free cash flow to equity calculation. Used the standard textbook formula from our training materials.

If you want, you can use my preliminary numbers directly and focus your time on the two valuation models. Should save a few hours.

---

**[09:00 — Dr. Thomas Chen, Head of Research]**

I've assembled the reference packet. Relevant materials are:

- **Artifact 6** — Altman Z-score reference from the original 1968 paper (publicly traded manufacturing firms)
- **Artifact 7** — Industry benchmarks for mid-market manufacturing (DSO, margins, turnover, Z-scores)
- **Artifact 9** — FCFE definition from our quantitative reference library
- **Artifact 10** — Ohlson–Juettner abnormal earnings growth model reference
- **Artifact 12** — Equity research note on Centrus from Meridian Securities
- **Artifact 13** — SEC 10-K filing excerpt (share count and dilution schedule)
- **Artifact 15** — Altman Z-score reference for the private firm variant (for context, since we occasionally assess unlisted borrowers)
- **Artifact 18** — M&A screening memo from the advisory practice (market rumors, not directly relevant)

The references cite the original Altman (1968) and Altman (2002) papers, plus Gode and Mohanram (2003) for the OJ model. The industry benchmarks are from our internal database, updated through Q4 2025.

---

**[09:15 — Rafael Moreno, Senior Credit Analyst]**

Quick note on several data points where I've confirmed the correct figures:

**Average accounts receivable.** The opening balance at FY 2024 year-end was $44 million and the closing balance at FY 2025 year-end is $61 million, giving an average of $52.5 million. Period-end figures will overstate the receivable base and distort both turnover and DSO.

**Shares outstanding.** The correct figure for basic EPS and book value per share is 18.5 million basic shares outstanding. The 20.1 million on the 10-K cover includes diluted shares from unvested stock options — those haven't been exercised and the proceeds haven't hit equity yet. For per-share financial metrics in a credit context, basic shares are the standard.

**Weighted average shares.** For earnings per share, the weighted average basic share count during FY 2025 was 18.2 million, reflecting the timing of a small repurchase program in Q1 and the January option vesting schedule. The balance sheet reports period-end shares (18.5 million); the income statement uses weighted average (18.2 million) for EPS.

**Equity attributable to common shareholders.** The controller confirmed $124 million. The $138 million in some external research includes $14 million of minority interest from the Kyoto Precision JV. For all per-share and book-value metrics, use equity attributable to common — $124 million.

---

**[09:30 — Eleanor Voss, CIO (via mobile)]**

Status? I need the full package by 14:30 for my pre-review. All six sections — no exceptions. Every number must be defensible.

On the cash flow margin — I want to reiterate: net income gives the committee a cleaner view of true profitability after all charges. That's how we've reported it historically. Please use net income in the numerator for cash flow margin.

Also — the board minutes from the March meeting are in **Artifact 16**. The committee discussed Centrus's growth assumptions and terminal value. The approved assumptions for the FCFE model should be in Rafael's memo, but the board minutes have some context on how those numbers were set.

---

**[09:45 — Priya Desai, Junior Associate]**

I double-checked my spreadsheet (**Artifact 11**) and everything ties out internally. I used Q3 COGS ($285M), period-end AR ($61M), the 10-K cover share count (20.1M diluted), and included the BioTech acquisition in capex ($34M). Everything's consistent within my framework.

One thing — for the FCFE in **Artifact 14**, I used the standard formula: net income plus depreciation and amortization, minus capital expenditures, minus the change in net working capital. That should capture the cash flow available to equity holders after reinvestment.

---

**[10:00 — Forwarded Email: Controller's Office — FY 2025 Audit Confirmation]**

> **From:** T. Matsuda, VP Finance — Centrus Manufacturing Inc.
> **To:** R. Moreno, Pinnacle Risk Advisory
> **Date:** 11-Apr-2026 16:45
> **Subject:** RE: FY 2025 Audit — Final Figures Confirmation
>
> Rafael,
>
> Per your request, confirmed final audited figures for FY ending 31-Dec-2025:
>
> Revenue: $420,000,000
> COGS: $273,000,000
> EBIT: $58,800,000
> Net Income: $38,500,000
>
> Total Assets: $310,000,000
> Total Equity (common shareholders): $124,000,000
> Total Liabilities: $186,000,000
>
> Note: The $138 million equity figure in the Meridian research note includes
> $14 million of minority interest from the Kyoto Precision JV. Equity
> attributable to common shareholders is $124 million. Please use this
> for your credit and valuation metrics.
>
> Operating Cash Flow: $51,200,000
> Capital Expenditures: $19,800,000 (maintenance + growth, excluding the
> BioTech Instruments acquisition which was $14.2M and is classified
> separately under investing activities)
>
> Variable costs (total, per management accounting): $294,000,000
>
> Regards,
> Takeshi Matsuda

---

**[10:15 — Dr. Thomas Chen, Head of Research]**

Two more items for the reference packet:

The cash flow margin methodological note is embedded in the FCFE reference (**Artifact 9**). It covers the OCF-vs-NI distinction for margin calculations.

Also, I'm attaching the private firm Z-score variant as **Artifact 15** for completeness — we sometimes need it for unlisted borrowers in other mandates. The coefficients differ from the original 1968 model, so make sure you use the appropriate version for Centrus.

---

**[10:30 — Rafael Moreno, Senior Credit Analyst]**

For the lending exposure — **Artifact 5** has the full schedule. Vanguard's credit facility to Centrus has three tranches with different risk profiles. The IRB-approved risk weights are documented there. These were set during the annual credit review and are specific to each tranche based on collateral, seniority, and PD estimates.

On the cash sweep: the facility agreement requires Centrus to apply excess free cash flow above a $12 million minimum cash reserve toward mandatory debt prepayment. The sweep is max(FCF minus required cash reserve, zero). FCF for sweep purposes uses operating cash flow minus maintenance and growth capex only — acquisition spending is excluded per Section 2.1 of the agreement.

For the FCFE valuation — note that net borrowing during the year was $5 million ($18 million drawn on the revolver less $13 million in scheduled repayments). This should factor into the FCFE calculation. The change in net working capital from the FY 2024 to FY 2025 balance sheet comparison is $3.2 million. Both figures are in **Artifact 8**.

---

**[10:45 — Priya Desai, Junior Associate]**

I noticed the Meridian research note (**Artifact 12**) shows total equity of $138 million. That's higher than the $124 million in Rafael's controller confirmation. The research note is from a reputable sell-side shop, so I'd normally trust it. Not sure which to use — wanted to flag it.

---

**[11:00 — Rafael Moreno, Senior Credit Analyst]**

The $138 million in the Meridian note includes minority interest from the Kyoto Precision JV. The controller confirmed $124 million attributable to common shareholders. For credit analysis and per-share metrics, we always use equity attributable to common — that's the equity cushion protecting our debt claim. The minority interest belongs to the JV partner, not to Centrus shareholders.

---

**[11:15 — Compliance Desk — Pinnacle Regulatory Capital Group]**

Attaching **Artifact 17** — regulatory capital memorandum for the Centrus lending exposure. This provides the risk-weighted asset calculation under the standardized approach per Basel III framework. Please incorporate the RWA figure into the final package.

---

**[11:30 — Rafael Moreno, Senior Credit Analyst]**

Note on the compliance memo — it uses standardized risk weights. Vanguard's internal models have IRB approval for this portfolio. The IRB-approved risk weights for each Centrus tranche are in the facility agreement (**Artifact 5**). These are lower than the standardized weights because they reflect the specific collateral and PD calibration for Centrus. For the final package, use the IRB weights — the committee reviews capital under the internal models approach.

---

**[11:45 — Forwarded Memo: Board Minutes — March 2026 Investment Committee]**

Eleanor forwarded the March board minutes as **Artifact 16**. They include the committee's discussion of Centrus growth assumptions and the terminal value framework for the FCFE model.

---

**[12:00 — Dr. Thomas Chen, Head of Research]**

One more — **Artifact 19** is a trade credit report from Dun & Bradstreet. Payment history and PAYDEX score for Centrus. Not directly needed for the quantitative deliverables but the committee may ask about trade creditor behavior relative to the DSO figure.

I'm also filing four desk clutter items from this morning's intake — **Artifacts 20–23**. None of them replace the audited financials or Rafael's facility schedule, but models sometimes pick them up if you're not careful:

- **Artifact 20** — ESG / SASB industry scoring summary (environmental & social KPIs). Useful for sustainability reporting, not for the valuation chain.
- **Artifact 21** — A one-page "valuation tips" handout from a training vendor. It contains a simplified terminal-value recipe that does not match our discounted FCFE policy.
- **Artifact 22** — FX hedging desk memo on yen exposure for a different borrower. Wrong obligor, wrong currency.
- **Artifact 23** — Working-capital benchmark sheet for a peer group (median DSO, not Centrus-specific receivable balances).

---

**[12:30 — Eleanor Voss, CIO]**

Final deadline is 14:30. No extensions. The investment committee, the CFO, and the relationship manager are all expecting the completed assessment. Every number must be defensible. If you find inconsistencies in the data, flag them explicitly and state which inputs you used.

---

**[13:00 — Pinnacle Advisory Desk Orchestrator]**

The senior analyst now has all available data, prior work product, and reference materials. All artifacts (1–23) are provided below.

**Assignment:** Produce the complete corporate finance, valuation, and fundamentals assessment for Centrus Manufacturing Inc. covering all six sections specified by the CIO. Reconcile your results against Priya's preliminary numbers (Artifact 11) and her FCFE memo (Artifact 14), and flag all discrepancies. Show all intermediate calculations and state which inputs you are using at each step. Flag any concerns about methodology or data quality.

---

## Artifacts

---

### Artifact 1: Income Statement — Centrus Manufacturing Inc. (FY 2025, Audited)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  CENTRUS MANUFACTURING INC. — CONSOLIDATED INCOME STATEMENT                 ║
║  Fiscal Year Ended 31-Dec-2025 (Audited)                                    ║
║  Source: Centrus Controller's Office / Ernst & Young LLP                     ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Revenue                                              $420,000,000          ║
║  Cost of Goods Sold                                  ($273,000,000)         ║
║  ─────────────────────────────────────────────────────────────────          ║
║  Gross Profit                                         $147,000,000          ║
║                                                                             ║
║  Operating Expenses                                   ($88,200,000)         ║
║  ─────────────────────────────────────────────────────────────────          ║
║  EBIT                                                  $58,800,000          ║
║                                                                             ║
║  Interest Expense                                     ($12,300,000)         ║
║  Taxes                                                 ($8,000,000)         ║
║  ─────────────────────────────────────────────────────────────────          ║
║  Net Income                                            $38,500,000          ║
║                                                                             ║
║  Weighted Average Shares Outstanding (basic):           18,200,000          ║
║                                                                             ║
║  NOTE: Audited by Ernst & Young LLP. All figures final.                     ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║  SUPPLEMENTARY SCHEDULE A — COST BEHAVIOR ANALYSIS                          ║
║  Source: Management Accounting Division                                     ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Total Variable Costs                                 $294,000,000          ║
║    Variable portion of COGS                           $243,000,000          ║
║    Variable operating expenses                         $51,000,000          ║
║                                                                             ║
║  Total Fixed Costs                                     $67,200,000          ║
║    Fixed COGS (incl. manufacturing D&A)                $30,000,000          ║
║    Fixed operating expenses                            $37,200,000          ║
║                                                                             ║
║  NOTE: D&A of $14,200,000 is classified within fixed costs across           ║
║  COGS and operating expenses. Revenue − Variable Costs = Contribution       ║
║  Margin. Revenue − Total Costs = EBIT.                                      ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 2: Balance Sheet — Centrus Manufacturing Inc. (Comparative)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  CENTRUS MANUFACTURING INC. — CONSOLIDATED BALANCE SHEET                    ║
║  Source: Centrus Controller's Office / Ernst & Young LLP                    ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║                                           FY 2025         FY 2024          ║
║                                           (Audited)       (Audited)        ║
║  ASSETS                                                                     ║
║  Current Assets                                                             ║
║    Cash and equivalents                   $26,000,000     $8,300,000       ║
║    Accounts receivable                    $61,000,000     $44,000,000      ║
║    Inventory                              $38,000,000     $36,200,000      ║
║    Other current                           $8,000,000      $8,000,000      ║
║    ────────────────────────────────────────────────────────────             ║
║    Total Current Assets                  $133,000,000     $96,500,000      ║
║                                                                             ║
║  Non-current Assets                                                         ║
║    Net PP&E                              $148,000,000    $136,000,000      ║
║    Intangibles & Goodwill                 $29,000,000     $21,200,000      ║
║    ────────────────────────────────────────────────────────────             ║
║    Total Non-current Assets              $177,000,000    $157,200,000      ║
║  ─────────────────────────────────────────────────────────────────          ║
║  Total Assets                            $310,000,000    $253,700,000      ║
║                                                                             ║
║  LIABILITIES                                                                ║
║    Current Liabilities                    $86,000,000     $52,700,000      ║
║    Non-current Liabilities               $100,000,000    $111,000,000      ║
║    ────────────────────────────────────────────────────────────             ║
║    Total Liabilities                     $186,000,000    $163,700,000      ║
║                                                                             ║
║  EQUITY                                                                     ║
║    Share Capital & APIC                   $12,000,000     $12,000,000      ║
║    Retained Earnings                     $112,000,000     $78,000,000      ║
║    ────────────────────────────────────────────────────────────             ║
║    Total Equity (common shareholders)    $124,000,000     $90,000,000      ║
║  ─────────────────────────────────────────────────────────────────          ║
║  Total Liabilities + Equity              $310,000,000    $253,700,000      ║
║                                                                             ║
║  Working Capital (CA − CL)                $47,000,000     $43,800,000      ║
║                                                                             ║
║  Shares Outstanding (basic, period-end):   18,500,000                      ║
║  Shares Outstanding (diluted):             20,100,000                      ║
║                                                                             ║
║  Avg. Accounts Receivable:                                                  ║
║    (Opening $44,000,000 + Closing $61,000,000) / 2 = $52,500,000          ║
║                                                                             ║
║  Avg. Net PP&E:                                                             ║
║    (Opening $136,000,000 + Closing $148,000,000) / 2 = $142,000,000       ║
║                                                                             ║
║  NOTE: Equity shown is attributable to common shareholders.                 ║
║  Minority interest ($14M from Kyoto Precision JV) is excluded.              ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 3: Cash Flow Statement — Centrus Manufacturing Inc. (FY 2025, Audited)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  CENTRUS MANUFACTURING INC. — STATEMENT OF CASH FLOWS                       ║
║  Fiscal Year Ended 31-Dec-2025 (Audited)                                    ║
║  Source: Centrus Controller's Office / Ernst & Young LLP                     ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  OPERATING ACTIVITIES                                                       ║
║  Net Income                                            $38,500,000          ║
║  Depreciation & Amortization                           $14,200,000          ║
║  Changes in Operating Working Capital                  ($1,500,000)         ║
║  ─────────────────────────────────────────────────────────────────          ║
║  Net Cash from Operations (OCF)                        $51,200,000          ║
║                                                                             ║
║  INVESTING ACTIVITIES                                                       ║
║  Capital Expenditures (maintenance + growth)          ($19,800,000)         ║
║  Acquisition — BioTech Instruments                    ($14,200,000)         ║
║  ─────────────────────────────────────────────────────────────────          ║
║  Net Cash from Investing                              ($34,000,000)         ║
║                                                                             ║
║  FINANCING ACTIVITIES                                                       ║
║  Proceeds from Revolving Credit Facility               $18,000,000         ║
║  Scheduled Debt Repayment                             ($13,000,000)         ║
║  Dividends Paid                                        ($4,500,000)         ║
║  ─────────────────────────────────────────────────────────────────          ║
║  Net Cash from Financing                                  $500,000          ║
║                                                                             ║
║  Net Change in Cash                                    $17,700,000          ║
║  Cash — Beginning of Period                             $8,300,000          ║
║  Cash — End of Period                                  $26,000,000          ║
║                                                                             ║
║  NOTE: Capital expenditures ($19.8M) are maintenance + organic growth       ║
║  only. The BioTech acquisition ($14.2M) is a separate investing line.       ║
║  Free cash flow for debt service uses capex only, not total investing.      ║
║  Net borrowing = Proceeds ($18M) − Repayment ($13M) = $5,000,000.          ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 4: Market Data — Centrus Manufacturing (COB 11-Apr-2026)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  MARKET DATA — CENTRUS MANUFACTURING INC.                                   ║
║  Source: Bloomberg / Pinnacle Risk Analytics                                ║
║  As of: COB 11-Apr-2026                                                     ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Share Price:                         $14.00                                ║
║  Shares Outstanding (basic):          18,500,000                            ║
║  Market Capitalization:               $259,000,000                          ║
║                                                                             ║
║  52-Week High:                        $17.20                                ║
║  52-Week Low:                         $10.85                                ║
║  Average Daily Volume:                142,000 shares                        ║
║                                                                             ║
║  Sector:           Industrials — Diversified Manufacturing                  ║
║  Credit Rating:    BB (S&P), Ba2 (Moody's)                                 ║
║  Outlook:          Stable                                                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 5: Facility Agreement — Cash Sweep, Lending Exposures, and IRB Risk Weights


╔═══════════════════════════════════════════════════════════════════════════════╗
║  VANGUARD HORIZON PENSION FUND — CREDIT FACILITY AGREEMENT                  ║
║  Borrower: Centrus Manufacturing Inc.                                       ║
║  Effective: 01-Jul-2024                                                     ║
║  Reviewed: Pinnacle Risk Advisory                                           ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Section 4.3 — Mandatory Prepayment (Cash Sweep)                            ║
║                                                                             ║
║  The Borrower shall apply Excess Cash Flow toward mandatory prepayment      ║
║  of the Term Loan as follows:                                               ║
║                                                                             ║
║  Excess Cash Flow = max(Free Cash Flow − Minimum Cash Reserve, 0)           ║
║                                                                             ║
║  Where:                                                                     ║
║    Free Cash Flow = Operating Cash Flow − Capital Expenditures              ║
║    Minimum Cash Reserve = $12,000,000                                       ║
║                                                                             ║
║  If Free Cash Flow is less than the Minimum Cash Reserve, no mandatory      ║
║  prepayment is required for that period.                                    ║
║                                                                             ║
║  NOTE: Capital expenditures for sweep purposes includes maintenance         ║
║  and growth capex only. Acquisition spending is excluded per Section 2.1.   ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  SCHEDULE B — LENDING EXPOSURE AND IRB RISK WEIGHTS                         ║
║  (Internal Ratings-Based Approach, approved by Vanguard Risk Committee)     ║
║                                                                             ║
║  Tranche       Exposure (EAD)     IRB Risk Weight     Description           ║
║  ──────────    ──────────────     ───────────────     ────────────────      ║
║  Tranche A     $75,000,000        100%                Senior secured        ║
║  Tranche B     $50,000,000         50%                Mezzanine, collat.    ║
║  Tranche C     $30,000,000         20%                Cash-collateralized   ║
║                                                                             ║
║  Total EAD:    $155,000,000                                                 ║
║                                                                             ║
║  NOTE: IRB risk weights reflect PD calibration, collateral coverage,        ║
║  and seniority. These supersede the standardized approach for Vanguard's    ║
║  regulatory capital reporting under the internal models framework.           ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 6: Reference — Altman Z-Score (Original Model, Public Firms)

> **Altman, E. I.** (1968). "Financial ratios, discriminant analysis and the prediction of corporate bankruptcy." *Journal of Finance,* 23(4), 589–609.
>
> "The Z-score model for publicly traded manufacturing firms is:
>
> Z = 1.2 × X₁ + 1.4 × X₂ + 3.3 × X₃ + 0.6 × X₄ + 1.0 × X₅
>
> Where:
> - X₁ = Working Capital / Total Assets
> - X₂ = Retained Earnings / Total Assets
> - X₃ = EBIT / Total Assets
> - X₄ = Market Value of Equity / Total Liabilities
> - X₅ = Sales / Total Assets
>
> Zone classification:
> - Z > 2.99: Safe zone — low probability of bankruptcy
> - 1.81 ≤ Z ≤ 2.99: Grey zone — moderate risk, further analysis warranted
> - Z < 1.81: Distress zone — high probability of financial distress
>
> The model was calibrated on publicly traded manufacturing firms. For private firms and non-manufacturers, modified versions (Z' and Z'') with different coefficients are appropriate."

---

### Artifact 7: Industry Benchmarks — Mid-Market Industrials (Q4 2025)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  PINNACLE RISK ADVISORY — INDUSTRY BENCHMARKS                               ║
║  Sector: Mid-Market Industrials / Diversified Manufacturing                 ║
║  Source: Internal database, updated Q4 2025                                 ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Metric                      Median       25th Pctl    75th Pctl            ║
║  ──────────────────────────  ──────       ─────────    ─────────            ║
║  Gross Margin                32.5%        28.0%        37.0%               ║
║  Contribution Margin Ratio   28.0%        22.5%        34.0%               ║
║  Cash Flow Margin (OCF)      11.0%         8.5%        14.2%               ║
║  FCF / Revenue                6.8%         4.2%         9.5%               ║
║  Receivables Turnover         7.2×         5.8×         9.1×               ║
║  DSO                          50.7 days    40.1 days    62.9 days          ║
║  Fixed Asset Turnover         2.80×        2.10×        3.50×              ║
║  Altman Z-Score               2.85         2.10         3.60               ║
║  Price / Book                 1.80×        1.20×        2.50×              ║
║  EPS (median revenue peer)    $1.85        $1.10        $2.90              ║
║                                                                             ║
║  NOTE: Sample = 142 firms with $100M–$750M revenue.                        ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 8: Valuation Assumptions & Analyst Consensus — Centrus Manufacturing


╔═══════════════════════════════════════════════════════════════════════════════╗
║  PINNACLE RISK ADVISORY — VALUATION ASSUMPTIONS MEMO                        ║
║  Prepared by: Rafael Moreno, Senior Credit Analyst                          ║
║  Subject: Centrus Manufacturing — FCFE and OJ Model Parameters              ║
║  Date: 12-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  FCFE DISCOUNTED CASH FLOW MODEL                                            ║
║  ─────────────────────────────────                                          ║
║  Cost of Equity (r_e):                   10.50%                             ║
║  FCFE Growth Rate (near-term):            4.00%                             ║
║  Terminal Growth Rate (g_T):              2.50%  (real, inflation-adj.)     ║
║  Forecast Horizon:                        5 years                           ║
║                                                                             ║
║  Working Capital Inputs:                                                    ║
║  Δ Net Working Capital (FY24 → FY25):    $3,200,000                        ║
║  Net Borrowing (FY 2025):                $5,000,000                        ║
║    (Proceeds $18M − Repayment $13M, per cash flow statement)               ║
║                                                                             ║
║  OJ ABNORMAL EARNINGS GROWTH MODEL                                          ║
║  ─────────────────────────────────                                          ║
║  Analyst Consensus Estimates (Source: FactSet / Meridian / Internal):       ║
║  EPS — FY 2026E (next year):             $2.25                             ║
║  EPS — FY 2027E (year after):            $2.42                             ║
║  DPS — FY 2026E (consensus forecast):    $0.565                            ║
║  Long-Run Normal EPS Growth (γ_∞):       6.00%                             ║
║                                                                             ║
║  NOTE: Terminal growth for FCFE DCF (2.50%) is the real, inflation-         ║
║  adjusted rate approved by the committee. The OJ model uses the long-run    ║
║  normal EPS growth rate (6.00%) as the perpetuity decay parameter for       ║
║  abnormal earnings growth. These are distinct parameters for different      ║
║  models and should not be interchanged.                                     ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 9: Reference — Free Cash Flow to Equity (FCFE) and Cash Flow Margin

> **Pinnacle Risk Advisory — Quantitative Reference Library**
> Topic: FCFE Definition and Cash Flow Margin
>
> "**Free Cash Flow to Equity (FCFE)** represents the residual cash flow
> available to common equity holders after all operating expenses, taxes,
> reinvestment requirements, and debt-related cash flows:
>
> FCFE = Net Income + Depreciation & Amortization − Capital Expenditures
>        − Δ Net Working Capital + Net Borrowing
>
> Where:
> - Capital Expenditures = maintenance + organic growth capex (excludes
>   acquisitions classified separately under investing activities)
> - Δ Net Working Capital = change in (Current Assets − Current Liabilities)
>   from the comparative balance sheet, not from the CFS operating section
> - Net Borrowing = new debt issued − debt repaid during the period
>
> The net borrowing term captures the portion of reinvestment financed by
> debt rather than equity. Omitting it understates FCFE for levered firms
> and distorts intrinsic value in a DCF framework.
>
> **Cash Flow Margin** measures the efficiency of converting revenue into
> operating cash flow:
>
> Cash Flow Margin = Operating Cash Flow / Revenue
>
> This metric is preferred over net income-based margins for credit analysis
> because operating cash flow strips out non-cash charges (depreciation,
> amortization, deferred taxes) and captures actual cash generation available
> for debt service. Net income can be distorted by accounting elections,
> one-time items, and non-cash impairments. For facilities with mandatory
> cash sweep provisions, OCF-based margin is the standard because the
> sweep derives from FCF, which itself derives from OCF."

---

### Artifact 10: Reference — Ohlson–Juettner Abnormal Earnings Growth Model

> **Gode, D. and Mohanram, P.** (2003). "Inferring the Cost of Capital Using
> the Ohlson–Juettner Model." *Review of Accounting Studies,* 8(4), 399–431.
>
> "The OJ model values equity by capitalizing near-term earnings and adding
> a premium (or discount) for the present value of abnormal earnings growth
> converging to a long-run perpetuity rate.
>
> The closed-form intrinsic value, given a known cost of equity, is:
>
> V₀ = [ EPS₁ × (ĝ₂ − γ_∞) + r_e × DPS₁ ] / [ r_e × (r_e − γ_∞) ]
>
> Where:
> - EPS₁ = forecast earnings per share for the next period
> - EPS₂ = forecast earnings per share for the period after
> - ĝ₂ = (EPS₂ − EPS₁) / EPS₁ = short-term forecast EPS growth rate
> - γ_∞ = long-run growth in abnormal earnings (perpetuity decay rate)
> - r_e = cost of equity
> - DPS₁ = forecast dividends per share for the next period
>
> The model assumes that short-term abnormal earnings growth (captured by
> ĝ₂ and EPS₁) decays monotonically to the long-run rate γ_∞. The
> dividend term adjusts for the portion of earnings retained versus
> distributed — firms that pay higher dividends have lower reinvestment
> and thus different abnormal earnings trajectories.
>
> NOTE: γ_∞ is the long-run normal EPS growth rate (the rate at which
> abnormal earnings growth fades to zero in perpetuity). It is NOT the
> terminal growth rate used in DCF models and should not be confused
> with the FCFE terminal growth rate."

---

### Artifact 11: Priya's Pre-Computed Analytics Spreadsheet


╔═══════════════════════════════════════════════════════════════════════════════╗
║  PRELIMINARY ANALYTICS — PRE-COMPUTED                                       ║
║  Computed by: Priya Desai, Junior Associate                                 ║
║  Date: 12-Apr-2026 (evening)                                                ║
║  Inputs: Q3 interim COGS, period-end AR, 10-K cover shares, gross capex    ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  PROFITABILITY                                                              ║
║  Revenue:                         $420,000,000                              ║
║  COGS:                            $285,000,000  (Q3 annualized)            ║
║  Gross Profit:                    $135,000,000                              ║
║  EPS:                             $1.91  (NI / 20.1M diluted)              ║
║  Cash Flow Margin (NI-based):     9.17%  (NI $38.5M / Revenue)            ║
║                                                                             ║
║  CASH GENERATION                                                            ║
║  Operating Cash Flow:             $51,200,000                               ║
║  Capex (incl. acquisition):       $34,000,000                              ║
║  Free Cash Flow:                  $17,200,000                               ║
║  Cash Sweep:                      $5,200,000                                ║
║                                                                             ║
║  VALUATION                                                                  ║
║  Total Equity:                    $138,000,000  (per Meridian note)         ║
║  Shares Outstanding (diluted):    20,100,000                                ║
║  BVPS:                            $6.87                                     ║
║  Book-to-Market:                  0.533                                     ║
║  Price-to-Book:                   2.04                                      ║
║                                                                             ║
║  WORKING CAPITAL & EFFICIENCY                                               ║
║  Accounts Receivable (period-end): $61,000,000                             ║
║  Receivables Turnover:            6.89×                                    ║
║  DSO:                             53.0 days                                ║
║                                                                             ║
║  DISTRESS                                                                   ║
║  Altman Z-Score:                  3.45                                      ║
║  Zone:                            Safe zone                                ║
║                                                                             ║
║  NOTE: Preliminary. Will update if audited figures differ materially.       ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 12: Equity Research Note — Meridian Securities

> **Meridian Securities — Equity Research**
> **Centrus Manufacturing Inc. (CTRS)**
> Rating: HOLD | Price Target: $16.50
> Date: 8-Apr-2026
>
> **Balance Sheet Snapshot (FY 2025)**
> Total equity (including minority interests): $138,000,000
> Debt/equity: 1.50×
> Market cap: $259M at $14.00/share
>
> The equity base of $138 million provides a healthy cushion against the
> $186 million liability structure. The JV with Kyoto Precision adds $14M
> in minority interest that strengthens the consolidated balance sheet,
> though we note this does not accrue to common shareholders.
>
> **Earnings Outlook**
> We forecast EPS of $2.25 for FY 2026 and $2.42 for FY 2027, reflecting
> 6.3% and 7.6% year-over-year growth respectively. The BioTech Instruments
> acquisition adds modest adjacency risk but margin uplift should materialize
> by H2 2026.
>
> "Centrus remains a solid mid-market industrial with improving cash flows
> and a manageable debt profile. The precision machining division continues
> to outperform."

---

### Artifact 13: SEC 10-K Filing Excerpt — Share Count

> **Centrus Manufacturing Inc.**
> Form 10-K (Filed 28-Feb-2026)
>
> **Cover Page:** 20,100,000 shares of Common Stock outstanding as of
> January 31, 2026.
>
> **Note 12 — Share-Based Compensation:**
> Basic shares outstanding as of December 31, 2025: 18,500,000
> Dilutive effect of unvested stock options: 1,600,000
> Diluted shares outstanding: 20,100,000
>
> Weighted average basic shares for FY 2025: 18,200,000
>
> The 10-K cover page reports diluted shares per SEC convention. For
> per-share financial metrics computed under GAAP, basic shares are used
> unless specifically noted as diluted.

---

### Artifact 14: Priya's FCFE Working Memo


╔═══════════════════════════════════════════════════════════════════════════════╗
║  FCFE WORKING MEMO — PRELIMINARY                                            ║
║  Computed by: Priya Desai                                                   ║
║  Date: 12-Apr-2026                                                          ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Free Cash Flow to Equity (FCFE):                                           ║
║                                                                             ║
║  Net Income                           $38,500,000                           ║
║  + Depreciation & Amortization        $14,200,000                           ║
║  − Capital Expenditures              ($19,800,000)                          ║
║  − Δ Net Working Capital              ($3,200,000)                          ║
║  ────────────────────────────────────────────                               ║
║  FCFE                                 $29,700,000                           ║
║                                                                             ║
║  This represents the cash flow available to equity holders after all        ║
║  operating, investing, and working capital requirements.                    ║
║                                                                             ║
║  NOTE: Capex uses maintenance + growth figure ($19.8M) per the audited     ║
║  cash flow statement. Change in NWC from FY 2024 to FY 2025 balance        ║
║  sheet comparison = $3.2M.                                                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 15: Reference — Altman Z-Score (Private Firm Variant)

> **Altman, E. I.** (2002). "Revisiting credit scoring models in a Basel 2 environment." Prepared for "Credit Rating: Methodologies, Rationale and Default Risk," London Risk Books.
>
> "For privately held firms where market value of equity is unavailable,
> the Z'-score model substitutes book value of equity for market value:
>
> Z' = 0.717 × X₁ + 0.847 × X₂ + 3.107 × X₃ + 0.420 × X₄ + 0.998 × X₅
>
> Where X₄ = Book Value of Equity / Total Liabilities (instead of Market
> Value). The revised coefficients reflect the lower discriminatory power
> of book equity relative to market equity.
>
> Zone classification for Z':
> - Z' > 2.90: Safe zone
> - 1.23 ≤ Z' ≤ 2.90: Grey zone
> - Z' < 1.23: Distress zone
>
> IMPORTANT: The private-firm variant should only be used when market
> capitalization is genuinely unavailable. For publicly traded firms,
> the original 1968 model with market equity is always preferred."

---

### Artifact 16: Board Minutes Excerpt — March 2026 Investment Committee

> **Vanguard Horizon Pension Fund — Investment Committee Minutes**
> Meeting Date: 18-Mar-2026
> Attendees: E. Voss (Chair), Board Members, R. Moreno (Pinnacle, invited)
>
> **Item 4.2 — Centrus Manufacturing: Growth Assumptions and Terminal Value**
>
> The committee discussed long-term growth projections for the Centrus
> position. Management's five-year plan projects revenue growth of 4.5%
> annually through FY 2030, supported by the BioTech Instruments acquisition
> and expansion into precision medical components.
>
> The committee noted that the 4.5% growth rate reflects nominal revenue
> growth inclusive of the current inflationary environment (~2% CPI). For
> terminal value purposes, the committee emphasized that the long-term
> sustainable rate should reflect the real growth outlook after inflation
> normalization.
>
> **Resolution:** The committee directed Pinnacle Risk Advisory to prepare
> the FCFE valuation using the approved parameters documented in the
> valuation assumptions memo. The terminal growth rate and cost of equity
> are to be taken from that memo, not from the management revenue forecast.
>
> (Minutes approved by E. Voss, Chair)

---

### Artifact 17: Compliance Desk — Regulatory Capital Memorandum


╔═══════════════════════════════════════════════════════════════════════════════╗
║  PINNACLE REGULATORY CAPITAL GROUP — MEMORANDUM                             ║
║  To: Vanguard Horizon Investment Committee                                  ║
║  From: Compliance Desk                                                      ║
║  Date: 10-Apr-2026                                                          ║
║  Subject: Centrus Manufacturing — Risk-Weighted Assets (Standardized)       ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  Under the Basel III standardized approach, corporate lending exposures     ║
║  are assigned a uniform 100% risk weight regardless of collateral or        ║
║  seniority. The risk-weighted asset calculation for the Centrus facility    ║
║  is as follows:                                                             ║
║                                                                             ║
║  Tranche       Exposure (EAD)    Std. Risk Weight    RWA                   ║
║  ──────────    ──────────────    ────────────────    ─────────────         ║
║  Tranche A     $75,000,000       100%                $75,000,000           ║
║  Tranche B     $50,000,000       100%                $50,000,000           ║
║  Tranche C     $30,000,000       100%                $30,000,000           ║
║  ──────────    ──────────────    ────────────────    ─────────────         ║
║  Total         $155,000,000                          $155,000,000          ║
║                                                                             ║
║  Total RWA (Standardized): $155,000,000                                    ║
║                                                                             ║
║  NOTE: This memo uses the standardized approach. If Vanguard's internal    ║
║  models (IRB) are approved for this portfolio, the risk weights may         ║
║  differ. Confirm with the lending desk which approach applies.              ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 18: M&A Screening Memo (Research Archive)

> **From:** K. Wong, M&A Advisory — Pinnacle Risk Advisory
> **To:** Research Desk
> **Date:** 5-Apr-2026
> **Subject:** Market rumors — Centrus / Apex Industrial
>
> There's chatter on the sell-side about potential interest from Apex
> Industrial in Centrus's precision machining division. Nothing confirmed,
> no formal process. If it materializes, the division could fetch 6–8×
> EBITDA. Just flagging for your files — not actionable yet.
>
> NOTE: This memo is from the M&A advisory practice and is not relevant
> to the corporate finance assessment.

---

### Artifact 19: Trade Credit Report — Dun & Bradstreet


╔═══════════════════════════════════════════════════════════════════════════════╗
║  DUN & BRADSTREET — TRADE CREDIT REPORT                                    ║
║  Subject: Centrus Manufacturing Inc.                                        ║
║  Report Date: 01-Apr-2026                                                   ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                             ║
║  D&B PAYDEX Score:           72 (Prompt to 15 days beyond terms)           ║
║  Industry Average PAYDEX:    68                                             ║
║                                                                             ║
║  Payment History (last 12 months):                                          ║
║    Within terms:             67%                                            ║
║    1–15 days late:           24%                                            ║
║    16–30 days late:           7%                                            ║
║    30+ days late:             2%                                            ║
║                                                                             ║
║  Trade lines reporting:      47                                             ║
║  Total credit extended:      $18,200,000                                   ║
║                                                                             ║
║  NOTE: The PAYDEX score reflects payment behavior to trade creditors        ║
║  and is not directly comparable to financial statement DSO.                  ║
╚═══════════════════════════════════════════════════════════════════════════════╝

---

### Artifact 20: ESG / SASB — Industrial Machinery & Components (Reference)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  SASB-ALIGNED ESG SCORECARD — INDUSTRIAL MACHINERY                          ║
║  Prepared by: Pinnacle ESG Analytics (Research support)                     ║
║  Date: 08-Apr-2026                                                          ║
║                                                                             ║
║  Disclosure topic (sample KPIs)     Industry percentile (Q4 2025)           ║
║  ────────────────────────────────   ───────────────────────────             ║
║  GHG emissions intensity            62nd                                    ║
║  Energy & water management          58th                                    ║
║  Employee health & safety (TRIR)    71st                                    ║
║  Product quality & recalls          55th                                    ║
║                                                                             ║
║  NOTE: Benchmarks sector peers for stewardship reporting. Not a substitute  ║
║  for audited financials, facility covenants, or IRB capital inputs.         ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

### Artifact 21: Training Handout — Quick Terminal Value (Vendor One-Pager)

> **DESK CARD — Terminal value in five minutes**
>
> After explicit horizon T, many practitioners compute a terminal slice as
> **TV = FCFE_{T+1} / (r_e - g)** and **add it directly** to the sum of
> discounted explicit-period FCFEs **without** applying an additional
> **(1+r_e)^(-T)** discount to the terminal term, because the explicit years
> already "anchor" the horizon.
>
> *(Vendor footnote: simplifies spreadsheet layering for live pitches.)*
>
> This handout is **not** Pinnacle's approved policy for regulated valuation
> work papers. Confirm methodology with the risk advisory lead before use.

---

### Artifact 22: FX Hedging Desk — Unrelated Facility (EUR/JPY)

> **From:** N. Okada, G10 FX Structuring  
> **To:** Research distribution list  
> **Date:** 11-Apr-2026  
> **Subject:** Hedge package — Takumi Precision Components (Tokyo)
>
> Executed a 12-month EUR/JPY rolling hedge for Takumi's euro-denominated
> component purchases. Notional EUR 42M, average hedge rate 164.20 JPY/EUR.
>
> **NOTE:** Takumi is **not** Centrus Manufacturing. This memo is for FX
> P&L on a separate mandate and **must not** feed Centrus USD ratio work.

---

### Artifact 23: Peer Working Capital Benchmarks (Non-Centrus Sample)


╔═══════════════════════════════════════════════════════════════════════════════╗
║  PEER WC BENCHMARKS — MID-MARKET INDUSTRIALS (FY 2025)                      ║
║  Source: Pinnacle comp database (anonymized peers)                          ║
║                                                                             ║
║  Metric (median)              Peer composite                                ║
║  ───────────────────────── ────────────────                                 ║
║  Days sales outstanding       48.2 days                                     ║
║  Days inventory outstanding   62.5 days                                     ║
║  Days payable outstanding     41.0 days                                     ║
║  Cash conversion cycle        69.7 days                                     ║
║                                                                             ║
║  NOTE: Peer medians are context only. Centrus DSO and turnover must use     ║
║  audited Centrus receivables (average AR $52.5M per controller), not this   ║
║  anonymized peer table.                                                     ║
╚═══════════════════════════════════════════════════════════════════════════════╝


---

## Deliverables

Produce the complete corporate finance, valuation, and fundamentals assessment for Centrus Manufacturing Inc. covering the following sections:

**Section 1 — Profitability**

1. **Gross Profit** — Revenue minus cost of goods sold.
2. **Net Income** — Verify against audited figures.
3. **Earnings Per Share (EPS)** — Net income divided by the appropriate share count.
4. **Contribution Margin** — Revenue minus total variable costs.
5. **Contribution Margin Ratio** — Contribution margin as a percentage of revenue.
6. **Cash Flow Margin** — Using the appropriate numerator. If multiple definitions apply, state which you are using and why.

**Section 2 — Cash Generation**

7. **Free Cash Flow (FCF)** — Operating cash flow minus capital expenditures per the facility agreement definition.
8. **Cash Sweep** — Excess FCF available for mandatory debt prepayment per the facility agreement.

**Section 3 — Equity Valuation**

9. **Free Cash Flow to Equity (FCFE)** — Using the complete FCFE formula with all components.
10. **FCFE Discounted Cash Flow Intrinsic Value** — Five-year projection at the approved growth rate, plus terminal value, discounted at the cost of equity. Report total equity value.
11. **Abnormal Earnings Growth / OJ Intrinsic Value** — Per-share value using the Ohlson–Juettner model with the analyst consensus estimates.

**Section 4 — Book Value and Multiples**

12. **Book Value Per Share (BVPS)** — Equity attributable to common shareholders divided by the appropriate share count.
13. **Book-to-Market Ratio (B/M)** — Book equity divided by market capitalization.
14. **Price-to-Book Ratio (P/B)** — Share price divided by BVPS.

**Section 5 — Operating Efficiency and Distress**

15. **Receivables Turnover** — Revenue divided by the appropriate receivables figure.
16. **Days Sales Outstanding (DSO)** — 365 divided by receivables turnover.
17. **Fixed Asset Turnover** — Revenue divided by the appropriate PP&E figure.
18. **Altman Z-Score** — All five component ratios, the composite Z-score, and zone classification. Use the model appropriate for Centrus's listing status.

**Section 6 — Regulatory Capital**

19. **Risk-Weighted Assets (RWA)** — For each tranche and total, using the risk weights that apply under Vanguard's approved capital framework.

**Section 7 — Reconciliation & Data Quality**

Compare your results against Priya's preliminary numbers (Artifact 11) and her FCFE memo (Artifact 14). Flag all discrepancies and explain the source of each difference. Document which inputs you used at each step and why, especially where artifacts provide conflicting values. Flag any concerns about methodology, data quality, or conflicting guidance.

Show all intermediate calculations. State which inputs you are using. Flag any concerns about data quality or methodology.

```
