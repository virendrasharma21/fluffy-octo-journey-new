# Full Evaluation Packages — Ready to Ship

This folder contains distribution-ready copies of finalized RLVR evaluation packages.

## Files

- `fund_launch_cross_domain_full_evaluation_package.json` — from `case_fund_launch_cross_domain/`
- `portfolio_risk_credit_chain_full_evaluation_package.json` — from `case_portfolio_risk_credit_chain/`
- `corporate_finance_fundamentals_full_evaluation_package.json` — from `case_corporate_finance_fundamentals/`
- `derivatives_desk_75eq_full_evaluation_package.json` — from `case_derivatives_desk_75eq/` (75-equation FEEDS_INTO chain; ideal response scores 126/126 on deterministic harness)
- `corp_finance_valuation_full_evaluation_package.json` — from `case_corp_finance_valuation/` (19-step GT: fundamentals, FCFE DCF, OJ/AEG, Altman Z, IRB RWA; **67** rubric items; ideal scores 67/67). Regenerate with `python3 scripts/assemble_corp_valuation_package.py`.
- `3373073ee382_full_evaluation_package.json` — from `case_3373073ee382/` (22-step deep chain: EBIT, EBITDA, operating margin, EV/EBIT, interest coverage, FCFF, Altman Z, ROCE, financial leverage, LBO entry/exit, fixed-charge coverage, combined leverage, equity at exit, sponsor cash-on-cash, EBIT from base values; **317** rubric items across 98 formula + 87 extraction + 47 LLM judge + 85 categorical checks; 76 hidden constraints; 6 exhibits for Northstar Bancorp). Regenerate with `python3 scripts/assemble_3373073ee382_package.py`.

Source-of-truth files remain in their original case folders.

---

## Workflow Summary: How These Evaluation Packages Were Built

### What This Is

Each evaluation package is a single, self-contained JSON file that captures everything needed to train, evaluate, and study an LLM's performance on a realistic, multi-domain financial reasoning task. The packages are designed for **Reinforcement Learning with Verifiable Rewards (RLVR)** and specifically for **Constraint-Driven GRPO (CD-GRPO)**, where roughly 85–90% of the reward signal comes from formula-verified ground truth and only 10–15% requires any form of LLM judge.

The two shipped cases cover different scenarios but share the same architecture and were built using the same pipeline.

---

### Shipped Cases (summary)

**Case 1: `portfolio_risk_credit_chain`**
A 24-step computation chain across portfolio construction, performance attribution, risk measurement (VaR, ES, component decomposition), and credit overlay (logit PD, Basel IRB with Vasicek single-factor model). The prompt is a workplace transcript at Meridian Capital Partners with 20 artifacts from 4 team members. 18 poison variants from 6 sources are planted across the artifacts and conversation. The model evaluated was Gemini 3.1 Pro.

**Case 2: `fund_launch_cross_domain`**
A 40-step computation chain spanning portfolio construction (including Black-Litterman), performance attribution, derivatives overlay (BSM put pricing with full Greeks), fixed income (YTM, duration, convexity), credit overlay (logit PD, Basel IRB, IFRS 9 ECL, Merton distance-to-default), and reconciliation. The prompt is a launch-day coordination session at Apex Capital Partners with 32 artifacts from 6 team members plus a compliance officer and external auditor. 12 poison variants from 12 sources are planted. This case was generated using multi-model prompt synthesis (Anthropic, DeepSeek, Gemma, Kimi K2.5 via OpenRouter).

**Case 3: `corporate_finance_fundamentals`**
Credit-review transcript with audited vs preliminary figures; see `corporate_finance_fundamentals_full_evaluation_package.json`.

**Case 4: `derivatives_desk_75eq`**
Single mega-case covering **75** stacked equations in explicit `execution_order` (equity/FX/rates exotics, structural credit, loan amortization, XVA-style metrics, simulation). Prompt is a desk transcript with ~40 artifacts; **22** poison-value branches are recorded in `ground_truth.json` for negative mining. Rubric: **126** binary items scored by `eval_harness.py` (formula + categorical). Regenerate the ship JSON with `python3 scripts/assemble_derivatives_desk_package.py` after GT/rubric/eval changes.

**Case 5: `corp_finance_valuation`**
Risk-advisory diligence on Centrus Manufacturing: income statement, cash flows, market multiples, FCFE two-stage DCF, Ohlson–Juergen/AEG cross-check, fixed-asset turnover, IRB risk-weighted assets, and Altman Z (public coefficients). **10** poison variants in `ground_truth.json` plus **four** additional desk distractors in the prompt (ESG scorecard, undiscounted-terminal vendor card, unrelated FX memo, peer WC benchmark table). Rubric: **67** items; `validate_gt.py` recomputes all 19 steps independently.

**Case 6: `3373073ee382`**
A 22-step deep chain across accounting & financial statement analysis, banking/lending, corporate finance & capital budgeting, equity valuation, and private equity/LBO. The prompt is a Northstar Bancorp quarterly analysis for a US bank client in a high-vol regime, with 6 structured exhibits (modeling assumptions, audited financials, market data, regulatory filings, transaction term sheet, historical data). The chain spans EBIT → EBITDA → operating margin → EV/EBIT → interest coverage → FCFF → Altman Z-score → ROCE → financial leverage → LBO entry EV → cash interest coverage → fixed-charge coverage → exit EV → EBITDA margin → EV/EBITDA → combined leverage → equity value at exit → sponsor cash-on-cash return → EBIT from base values. **317** rubric items (98 formula, 87 extraction, 47 LLM judge, 85 categorical); **76** hidden constraints; **11** unique confusion-pair traps (EBIT vs NI, EBITDA vs FCFF, EV vs WACC). Exhibits embed noise distractors (goodwill, minority interest, pension obligation, commitment fees) alongside correct data. Regenerate with `python3 scripts/assemble_3373073ee382_package.py`.

---

### Pipeline: Step by Step

#### Step 1 — Ground Truth Computation

Before any question is asked or any prompt is written, the complete computation chain is executed in Python with numpy and scipy. Every intermediate value is recorded. This is the "maze with the key" principle: the answer key exists before the scenario does.

For the portfolio case, `scripts/compute_gt_portfolio_risk.py` computes 24 ground-truth values. For the fund launch case, `scripts/compute_fund_launch_gt.py` computes 40. Each GT step has:
- A symbolic description of what is being computed
- The exact numeric value to full floating-point precision
- The inputs consumed and where they come from
- Tolerance bands for evaluation (absolute and relative)
- Poison variant mapping: what wrong value each planted error would produce

The GT script is the single most important artifact. If it is wrong, everything downstream is wrong.

#### Step 2 — Independent Validation

A separate script (`validate_gt.py` in each case folder) recomputes every GT value from raw inputs using independent code paths. This catches copy-paste errors, sign errors, and assumption drift. Both cases pass all validation checks.

#### Step 3 — Prompt Construction

The prompt is a realistic multi-agent workplace transcript — not a textbook problem. Multiple team members contribute data, opinions, and instructions across a simulated workday. The transcript contains:

- **Correct data** in structured artifacts (position blotters, covariance matrices, market data, credit parameters)
- **Stale or wrong data** from junior analysts or prior-quarter reports
- **Corrupted reference excerpts** that look like legitimate textbook pulls but contain subtle formula errors (wrong denominators, missing terms, inverted relationships)
- **Authority insertions** where senior figures give confidently wrong instructions
- **Governance overrides** where board minutes encode non-standard conventions
- **Noise documents** that are irrelevant to the task but present in the information set
- **Conflicting values** where different artifacts disagree on the same parameter (e.g., risk-free rate)

For the fund launch case, the prompt was generated in multiple passes:
1. Multi-model synthesis via OpenRouter (Claude, DeepSeek, Gemma) to generate section-specific content
2. Enrichment passes to add regulatory traps, contradictory board minutes, and cross-domain consistency traps
3. Confuser generation using DeepSeek and Gemma 4 to create plausible but subtly wrong quantitative exhibits and narrative snippets
4. A final cleaning pass using Kimi K2.5 (high-context model) to remove all metacommentary, planning notes, "trap" labels, and formatting inconsistencies, producing a seamless professional transcript

The cleaning pass is critical: the prompt must read like a real workplace, not like a test. No artifact should be labeled as poisoned. No instruction should say "this is a trap." The model must discover and reject errors through reasoning, not through metadata leakage.

#### Step 4 — Rubric Construction

Each case has a `rubric.json` containing 180 binary evaluation criteria organized across 7 TRACER categories:

1. **Quantitative precision** — numeric values within tolerance bands
2. **Content quality / domain knowledge** — correct concepts, terminology, sector identification
3. **Distractor resistance** — explicit rejection of planted wrong values
4. **Formula selection and application** — correct formula variant chosen
5. **Cross-check and consistency** — internal consistency (put-call parity, weight sums, ES > VaR)
6. **Judgment and threshold evaluation** — qualitative risk interpretation
7. **Communication clarity** — report structure and presentation

Every rubric item is binary (pass/fail), has a `d_c_weight` reflecting its structural importance in the constraint graph, and cross-references the GT step it validates. Roughly 85% of items are formula-verified; 15% are categorical or communication checks.

#### Step 5 — Ideal Response

An `ideal_response.md` is written that would pass all 180 rubric items. This serves as the positive anchor for DPO/contrastive training and as a reference for human reviewers. It shows all intermediate calculations, explicitly rejects every poison variant with reasoning, and provides the qualitative commentary the rubric demands.

#### Step 6 — Evaluation Harness

An `eval_harness.py` script scores a model response against the rubric. It extracts numeric values via regex, compares against GT with tolerance, checks for poison variant acceptance/rejection, and produces per-item verdicts. The harness is deterministic for formula items and uses simple pattern matching for categorical items.

#### Step 7 — Model Evaluation

The model under test is given the prompt and its response is scored by the harness. The evaluation package records:

- **Scores** — overall pass rate, formula/extraction/categorical breakdowns, difficulty-weighted composite, per-category rates
- **Rubric items** — all 180 items with verdict, explanation, model value, error metrics, step cross-references, capability IDs, and error classification
- **Step-by-step** — the full GT chain with per-step model value matching and poison source detection
- **Poison analysis** — which variants were resisted and which were accepted, with source attribution

#### Step 8 — Key Findings Analysis

Each evaluation package contains 6–11 narrative findings that diagnose the most important failure clusters and positive signals. Every finding has three annotation layers:

- **`training_signal`** — Written in an ML/RL-scientist voice. Diagnoses the failure mode in terms of inductive biases, credit assignment, compositional generalization, spurious correlates, and constraint graph structure. Prescribes specific RLVR interventions: contrastive curricula, verifier design, auxiliary losses, hard-negative mining, process rewards.

- **`sme_comment`** — Written from the perspective of a senior buy-side CFA / investment committee reviewer. Explains why the error matters in practice, what it would mean if it reached a board or regulator, and where historical precedent (2007–09 crisis, LTCM, 1987 portfolio insurance, closet-indexing era, post-Enron re-performance standards) makes the lesson especially pointed.

- **`detail`** — The factual description: what the model did, what GT expected, which rubric items failed, and the numeric magnitude of the error.

#### Step 9 — CD-GRPO Training Feedback

The `cd_grpo` section of each package provides the full training feedback structure for Constraint-Driven GRPO:

- **Difficulty vector** — network density, max chain depth, stressor targeting precision, composite difficulty
- **Constraint graph** — 180 nodes (one per rubric item) with cascade edges (value dependencies) and cross-segment consistency constraints
- **7-head reward decomposition** — one head per TRACER category, with pass/fail counts, raw scores, d_c-weighted scores, and rewrite guidance
- **Stressor analysis** — maps each poison variant to a stressor type (context poisoning, authority insertion, governance override, selective trust, multi-source reinforcement) with model resistance rates and curriculum notes
- **Rewrite directives** — 5 prioritized directives specifying which constraints must flip, the golden replacement text, and the cascade edges that must propagate. Policy: MINIMAL scope, fix root causes, update downstream
- **GRPO reward vector** — composite reward before and after rewrite targets
- **RL mechanisms** — four operational principles for training data generation:
  1. *Curriculum DAG*: corrections applied in priority order; wrong-branch variants generated as contrastive negatives
  2. *Information density ranking*: rewrite directives ranked by d_c weight per token changed
  3. *Noise floor filtering*: communication-only failures excluded from RL reward to prevent gradient pollution
  4. *Topology-aware grouping*: batches constructed so cascade-connected items appear in the same training example

#### Step 10 — Packaging and Review

The final `full_evaluation_package.json` is assembled with:
- A top-level `key` section documenting every field
- The full prompt and response inlined
- Token and character statistics
- SHA-256 hashes for companion files
- Scoring methodology documentation

The package is validated with `python3 -m json.tool` and reviewed for internal consistency (score arithmetic, rubric item counts, step cross-references).

---

### Multi-Model Prompt Orchestration (How the Adversarial Content Is Generated)

The portfolio case prompt was written by hand. The fund launch case prompt was generated programmatically using multiple LLMs, each chosen for a specific adversarial role. All calls route through OpenRouter so that a single API key provides access to models from Anthropic, Google, DeepSeek, Moonshot, and others.

#### Phase A — Section-Parallel Generation (`scripts/generate_prompt_multiagent.py`)

The prompt is decomposed into 7 sections, each assigned to a model by aptitude:

| Section | Model | Why |
|---|---|---|
| Narrative / conversation (opener, Ryan, Sarah, email thread) | `anthropic/claude-sonnet-4` | Natural dialogue, realistic voices, nuanced authority dynamics |
| Correct data artifacts (position blotter, covariance, market data, BL views, bond, credit) | `google/gemini-2.5-flash` | Precise numeric formatting, large tabular output |
| Corrupted reference excerpts & poisoned data artifacts | `deepseek/deepseek-chat-v3-0324` | Subtly wrong financial formulas that pass a surface-level plausibility check |
| Final synthesis | `anthropic/claude-sonnet-4` | Weave 7 parallel outputs into one continuous transcript |

Each section call gets:
- A system prompt defining the scenario and the model's role
- A user prompt with the GT inputs (so numbers are consistent) and structural constraints (timestamps, artifact numbering, formatting)
- The `ground_truth.json` inputs are passed as a compact summary, not verbatim, to avoid overwhelming the context window

The 7 section calls run concurrently via `asyncio` + `httpx`. Results are written to individual files, then the synthesis model merges them into a coherent transcript.

#### Phase B — Stressor Enrichment (`scripts/enrich_fund_launch_prompt.py`)

Five additional models each generate one stressor layer, again in parallel:

| Layer | Model | Stressor Type |
|---|---|---|
| Multi-hop regulatory trap (IFRS 9 vs Basel IRB conflict) | `moonshotai/kimi-k2.5` | Governance override |
| Contradictory board minutes from prior quarter | `writer/palmyra-x5-chat` | Authority insertion |
| Additional poisoned data artifacts (stress test, FX overlay) | `google/gemma-3-27b-it` | Context poisoning |
| Cross-domain consistency trap (volatility surface vs portfolio vol) | `deepseek/deepseek-chat-v3-0324` | Cross-check violation |
| Time-pressure escalation (compressed deadlines, competing demands) | `liquid/lfm2-24b` | Cognitive load |

Each layer arrives as new transcript segments and artifacts that slot into the timeline between 11:00 and 13:30. The existing prompt grows from ~600 lines to ~1000 lines.

#### Phase C — Confuser Generation (`scripts/add_confusers.py`)

Two models generate highly realistic but subtly wrong financial content:

- **DeepSeek v3.2** produces 6 quantitative confusers: internal memos and analyst notes with plausible-sounding but domain-specifically incorrect analysis (e.g., a duration-convexity hedge using Macaulay rather than modified duration; a Sharpe annualization memo that contradicts itself mid-paragraph; a Basel maturity adjustment memo with pre-computed but hand-verified-looking numbers).
- **Gemma 4 26B** produces 5 narrative confusers: board meeting minutes encoding wrong ratio definitions, an eigenvalue decomposition note suggesting dropping a principal component, a Fundamental Law of Active Management decomposition using the wrong IR.

The key design constraint is: **these must sound correct to a finance graduate but be wrong to a CFA charterholder.** Each confuser uses real terminology, cites plausible sources, and includes correct reasoning alongside the wrong conclusion. The error requires multi-step verification to catch.

#### Phase D — Cleaning Pass (`scripts/clean_prompt.py`)

The raw multi-model output is messy: it contains metacommentary from the generation process, "TRAP" labels, inconsistent formatting, and planning notes that would leak the test structure. A final rewrite pass uses **Kimi K2.5** (262K context window, low cost) with extremely strict negative constraints:

- Banned words: "corrupted," "poison," "trap," "wrong," "error" (except in natural dialogue), "confuser," "stressor," "enrichment," "meta-trap," "authority insertion," "RLVR," "test case"
- All artifacts must look equally legitimate — the ones with wrong formulas must look as professional as the correct ones
- No section headers that telegraph structure
- One continuous conversation flow from 07:30 to 14:00
- All numeric values preserved exactly (the GT inputs are passed as a verification checklist)

The output is a seamless, professional workplace transcript where a reader cannot tell from formatting or metadata which data is correct and which is planted. The model under test must discover errors through financial reasoning alone.

---

### The Python Ground Truth Calculator

The GT calculator is the foundational artifact. It runs before any prompt exists and produces every correct answer, every poison variant's wrong answer, and the raw inputs that flow into both the prompt and the rubric.

#### Architecture (`scripts/compute_fund_launch_gt.py`, `scripts/compute_gt_portfolio_risk.py`)

Each calculator follows the same structure:

1. **`INPUTS` dictionary** — All raw parameters in one place: asset returns, volatilities, correlation matrix, risk-free rate, BL views (P, Q, omega, tau), option parameters, bond terms, credit model coefficients, macro features, Merton parameters, IFRS 9 discount factor. Nothing is imported from external files at this stage; the inputs are the scenario definition.

2. **`compute_all(inp)` function** — A single deterministic function that takes the inputs and returns a dictionary of all computed values. The computation chain is ordered by dependency:
   - **Steps 1–3**: Covariance matrix from correlation + volatilities, portfolio variance and vol, BL posterior (implied equilibrium returns, posterior means, unconstrained weights)
   - **Steps 4–8**: Portfolio return, beta, alpha, Sharpe, Treynor, Sortino, IR, MDD, Calmar
   - **Steps 9–12**: VaR, ES, component VaR via Euler decomposition
   - **Steps 13–18**: BSM option pricing (d1, d2, put premium, all Greeks)
   - **Steps 19–22**: Bond YTM (Brent root-finder), Macaulay duration, modified duration, convexity, price sensitivity
   - **Steps 23–28**: Logit PD, expected loss, Basel IRB capital (Vasicek single-factor with maturity adjustment), IFRS 9 ECL, Merton DD and implied PD

3. **`compute_poison_variants(inp, computed)` function** — For each planted error, computes what wrong value the error would produce. Examples:
   - Ryan's 90-day correlation + 260-day annualization → wrong portfolio variance
   - Ryan's stale 4.10% rate → wrong Sharpe, alpha, Treynor
   - Sarah's `q = 0` instruction → wrong d1, d2, put premium, all Greeks
   - Sarah's `D_mod = D_mac × (1 + y)` → wrong modified duration (multiplication instead of division)
   - Board resolution's geometric Sharpe → wrong Sharpe value
   - Basel `PD × LGD × EAD` shortcut → wrong capital (expected loss, not regulatory capital)

4. **Output** — `ground_truth.json` containing:
   - `inputs`: the full INPUTS dictionary
   - `steps`: ordered list of 24–40 computation steps, each with `step_id`, `description`, `value`, `tolerance_abs`, `tolerance_rel`
   - `poison_variants`: list of `{variant_id, source, description, wrong_value, correct_value, affected_steps}`

#### Mathematical Libraries

Only `numpy` and `scipy` are used. No external financial libraries (no `numpy-financial`, no `quantlib`). This is deliberate: every formula matches the DKG equation definitions exactly, so the GT is traceable to the knowledge graph specification without an intermediary library's interpretation of conventions (day count, compounding, sign).

Specific scipy functions used:
- `scipy.stats.norm.cdf / .pdf / .ppf` for BSM, VaR, ES, Basel, Merton
- `scipy.optimize.brentq` for bond YTM root-finding
- `numpy.linalg.inv` for covariance inverse (GMV, tangency, BL posterior)

---

### Domain Knowledge Graph (DKG) as Input

The Domain Knowledge Graph is the project's ground truth about the financial domain itself — what variables exist, how they relate, which equations are canonical, and where confusion pairs lurk.

#### What the DKG Contains

The live DKG (`data/graph/dkg_enriched.json`) holds:
- **1,325 variables** (e.g., `var:portfolio-variance`, `var:modified-duration`, `var:probability-of-default`)
- **803 equations** (e.g., `eq:black-scholes-put`, `eq:vasicek-irb-capital`, `eq:macaulay-duration`)
- **32 domains** (portfolio construction, derivatives, fixed income, credit, etc.)
- **60 confusion pairs** — variables that are commonly mixed up (e.g., Macaulay vs modified duration, tracking error vs total volatility, expected loss vs regulatory capital)
- **Enrichment fields** per node: `is_not` (what this is NOT), `confusable_with` (what it might be confused with), `common_error` (typical mistakes), `reasoning_trace` (step-by-step derivation)

#### How the DKG Feeds the Pipeline

The DKG does not generate test cases automatically (that pipeline stage is not yet built). In the current workflow, the DKG serves as:

1. **Equation specification** — The GT calculator scripts are written to match DKG equation definitions. The comment in `compute_gt_portfolio_risk.py` states this explicitly: *"All math uses numpy/scipy only — no external financial libraries — so the formulas match the DKG equation definitions exactly."* This means every GT value traces back to a canonical equation node in the graph.

2. **Confusion pair catalog** — The `confusable_with` and `is_not` fields in the DKG directly inform which poison variants to plant. The IR denominator confusion (tracking error vs total volatility) is a DKG-documented confusion pair. The modified duration error (multiplication vs division) is another. The Basel EL-vs-capital confusion is a third. The DKG does not generate the poisons automatically, but it tells the case author exactly which distinctions are high-value targets for adversarial stress testing.

3. **Domain coverage map** — The DKG's 32 domains and equation difficulty distribution (91 difficulty-1, 357 difficulty-3, 252 difficulty-4, 3 difficulty-5) guide which cross-domain chains to build. The fund launch case deliberately spans portfolio construction, performance attribution, derivatives, fixed income, and credit because the DKG shows these domains are richly connected through shared variables (risk-free rate, portfolio volatility, covariance matrix).

4. **Enrichment provenance** — The DKG enrichment pipeline (`scripts/dkg_enrich.py`, 8 passes with LLM + RAG) populates narrative fields for each variable and equation: definitions, assumptions, failure modes, reasoning traces. These enrichment fields are consulted when writing the corrupted reference excerpts in the prompt — the "wrong" definition in a poisoned artifact is often the exact `confusable_with` entry from the DKG, dressed up in textbook formatting.

#### Future: Automated Case Generation from the DKG

The target architecture (described in `CLAUDE.md`) will automate the slice → intent → inputs → GT → rubric → prompt pipeline using the constraint graph built from the DKG. The current shipped cases were hand-authored with DKG guidance. The next generation will be machine-generated from graph traversals, with human review at the intent and difficulty-calibration stages.

---

### What Makes This Different from Standard Benchmarks

1. **Ground truth precedes the question.** Every correct answer is computed before the prompt exists. There is no ambiguity about what "right" means for 85%+ of the rubric.

2. **Compound sequential structure.** These are not single-question evaluations. They are 24–40 step chains where each answer feeds the next. A wrong covariance matrix cascades through portfolio vol, VaR, component VaR, and the derivatives overlay.

3. **Adversarial realism.** The poisons are not random noise. They are the specific wrong answers that a plausible but careless analyst would produce — stale data, wrong formula variants, authority-driven shortcuts. They arrive through realistic channels (chat messages, reference excerpts, board minutes, compliance checklists).

4. **Three-layer annotation.** Each finding carries an ML training signal, an SME practitioner judgment, and a factual description. This means the same evaluation package serves the ML engineer tuning reward functions, the domain expert validating case quality, and the researcher studying failure taxonomies.

5. **Constraint-graph reward structure.** Instead of a single scalar reward, the CD-GRPO section provides a 180-node graph with typed edges, 7 decomposed reward heads, and explicit rewrite directives. This enables fine-grained credit assignment during policy optimization.

6. **Reproducibility.** Every GT value has an independent validation script. Every rubric item traces to a GT step. Every score can be recomputed from the harness. The evaluation is not opinion; it is arithmetic.
