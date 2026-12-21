# Manual Changes Required to Switch Domain

If TRACER is adapted from finance to another domain (e.g., healthcare, physics, law), the files listed below contain **hardcoded financial content** that must be manually rewritten. This includes both the pipeline input files (data, configs, specs) and source code with embedded domain-specific content.

## Executive Summary

The TRACER codebase is **not field-agnostic**. Financial domain knowledge is present in **~52 files** across pipeline inputs, source code (Python, Go, Rust, TypeScript), and configuration. The changes fall into 9 tiers:

| Tier | What | Files | Effort |
|------|------|-------|--------|
| **0. Pipeline inputs** | Case generation specs, agent profile, rubric template, and enrichment budget — the domain-specific data the pipelines consume | 5 files | High — must be entirely replaced with new domain content before running anything |
| **1. Data processing** | Embedding prefixes, acronym dictionary, ontology mappings — affect how ALL data is indexed, queried, and classified | 3 files | High — must be replaced before any data enters the system |
| **2. LLM prompts** | System prompts that tell every LLM call "you are a financial expert" — affect enrichment (phases D-E), case generation, and evaluation | 13 files | Medium — string replacements, but must be domain-expert-written |
| **3. Schema & templates** | Enum definitions, node types, exhibit document types, filler items — affect graph structure and case rendering | 9 files | Medium — enum values, node classes, and template dicts to replace |
| **4. Peripheral** | Regulatory fetch targets, comments, examples | 4 files | Low — isolated, non-critical |
| **5. Go ingestion & graph building** | Go-side equation parsing, CSV loading, IR building, Neo4j schema, trusted source allowlist — affect KG creation pipeline | 9 files | High — must be rewritten or generalized for new domain ingestion |
| **6. Rust pipeline binaries** | Finance graph analysis, LanceDB embedding builder, DKG snapshot schema — affect KG analysis and vector store | 3 files | Medium — hardcoded prefixes, file paths, and schema fields |
| **7. Graph viewer** | TypeScript viewer loads finance-named JSON files, displays finance-specific fields and labels | 4 files | Low — string and filename replacements |
| **8. Build infrastructure** | Shell build script and Cargo.toml reference finance-named binaries and artifacts | 2 files | Low — rename targets and paths |

**No code logic needs to change.** The architecture (graph building, slicing, ground truth execution, rubric compilation, 5-pass evaluation) is domain-agnostic. Only the domain-specific content plugged into it needs replacement.

---

## Tier 0 — Pipeline Input Files (must replace entirely)

These files are the non-code finance files actually consumed at runtime by the two pipelines. They are the domain-specific raw materials — without replacing them, the system will still produce finance content regardless of any source code changes.

### Knowledge Graph pipeline (phases A-J)

| File | Location | Used by | What to replace with |
|------|----------|---------|----------------------|
| `enrichment_budget.toml` | `config/` | Phases D-E (enrichment) — loaded by `python/tracer_kb/enrichment/budget.py`; controls LLM rate limits, token caps, and model version pins | Review and adjust budget caps if domain has different equation density or enrichment complexity |

### Full Evaluation pipeline (generate/eval/assemble)

| File | Location | Used by | What to replace with |
|------|----------|---------|----------------------|
| `rlvr_tcgs_turnkey.md` | `config/` | `generate_rlvr_cases.py` line 208 — injected into LLM prompt as RCGS turnkey instructions (difficulty calibration, stressor taxonomy, exhibit engineering, hygiene checklist) | A complete rewrite: domain-specific difficulty dimensions, stressor types, exhibit document formats, and quality checklist |
| `rlvr_agent_profile.md` | `config/` | `generate_rlvr_cases.py` line 209 — injected into LLM prompt as target agent definition | A domain-specific agent profile describing what the trained model should know and how it should reason |
| `rlvr_rubric.toon` | `config/` | `generate_rlvr_cases.py` line 210 — injected into LLM prompt as rubric template in TCGS CSV format | A domain-specific rubric template with appropriate evaluation categories and check types |

### Both pipelines (context)

| File | Location | Used by | What to replace with |
|------|----------|---------|----------------------|
| `CLAUDE.md` | `/` (root) | AI assistants — loaded as project context by Claude Code; defines architecture, conventions, and invariants that guide all development work | Update domain references, pilot coverage targets, and example content throughout |

---

## Tier 1 — Data Processing (must change first)

These 3 files control how data is embedded, retrieved, and classified. Everything downstream depends on them.

### `python/tracer_kb/enrichment/embed_client.py`

4 embedding instruction prefixes that bias all vector representations toward finance:

```
QUERY_PREFIX  = "Instruct: Represent this financial query for retrieval\nQuery: "
DOC_PREFIX    = "Instruct: Represent this financial textbook passage for retrieval\nDocument: "
FUNC_PREFIX   = "Instruct: Represent this financial concept for retrieval\nDocument: "
PROP_PREFIX   = "Instruct: Represent this financial factual claim for retrieval\nDocument: "
```

**Change to:** Replace `"financial"` with the target domain (e.g., `"clinical"`, `"physics"`, `"legal"`), or make the domain word a configuration parameter.

### `python/tracer_kb/retrieval/query_processor.py`

`FINANCIAL_ACRONYMS` dictionary with 200+ finance-specific expansions applied to all queries via `normalize()`:

```
"IRR" → "internal rate of return"
"WACC" → "weighted average cost of capital"
"VaR" → "value at risk"
"EBITDA" → "earnings before interest taxes depreciation amortization"
... (200+ entries)
```

Also contains 5 LLM prompt templates (lines 373-437) that say "financial query", "financial question", "financial textbook".

**Change to:** Replace with domain-appropriate acronym dictionary (e.g., medical: `"MRI"`, `"CBC"`, `"ICU"`). Rewrite prompt templates.

### `python/tracer_kb/ontology/rag_ontology_bridge.py`

150+ hardcoded keyword-to-tag mappings across 4 classification systems:

- **Capability families** (8): LENDING, CAPITAL_MARKETS, WEALTH_MANAGEMENT, INVESTMENT_BANKING, RISK_MANAGEMENT, REGULATORY_COMPLIANCE, ACCOUNTING, DERIVATIVES_PRICING — with prose glosses per family
- **Asset classes** (15): PUBLIC_EQUITIES, IG_CREDIT, HY_CREDIT, SOVEREIGN_DEBT, REITS, PRIVATE_EQUITY, COMMODITIES, FX, LISTED_DERIVATIVES, OTC_DERIVATIVES, STRUCTURED_PRODUCTS, MONEY_MARKETS, MUNICIPAL_BONDS, CONVERTIBLES, LOANS
- **Use cases** (12): LBO_VALUATION, COVENANT_TESTING, REGULATORY_CAPITAL, RESERVING, SELL_SIDE_RESEARCH, RATING_ASSESSMENT, PORTFOLIO_RISK, TAX_OPTIMIZATION, MA_DILIGENCE, STRESS_TESTING, COMP_DESIGN, AGENT_ANALYSIS
- **Domain-to-capability mappings** (50+): keyword → capability family
- **Domain-to-asset-class mappings** (40+): keyword → asset class

**Change to:** Replace all 4 classification systems and their mappings with domain equivalents.

---

## Tier 2 — LLM System Prompts (12 files)

Every LLM call in enrichment and case generation is told "you are a financial expert." These are string literals that must be rewritten by a domain expert.

### Enrichment passes (`python/tracer_kb/enrichment/passes/`)

| File | Current prompt |
|------|----------------|
| `pass1_variable_reclassify.py` | `"You are classifying a financial variable for a knowledge graph."` |
| `pass2_variable_narrative.py` | `"You are enriching a financial variable node for a knowledge graph."` |
| `pass3_confusable_edges.py` | `"Determine if two financial variables should be marked as confusable_with..."` |
| `pass4_equation_narrative.py` | `"You are enriching a financial equation node for a knowledge graph."` |
| `pass5_equation_constraints.py` | `"You are extracting structured constraints for a financial equation..."` |
| `pass6_dimensional_chain.py` | `"You are performing dimensional analysis of a financial equation..."` |
| `pass7_canonical_scenarios.py` | `"You are extracting worked examples for a financial equation..."` + hardcoded capability tags `["bond_pricing", "discounted_cash_flow", "options_valuation", "risk_measurement"]` |
| `pass8_clusters_bridges.py` | `"You are assigning financial models to model clusters for a knowledge graph."` + RAG query `"financial models families clusters taxonomy"` |

**Change to:** Replace `"financial"` with the target domain in each prompt. Rewrite `pass7` capability tags and `pass8` model cluster references.

### RLVR agent prompts (`python/tracer_kb/rlvr/agents/prompts.py`)

11 agent system prompts, all finance-specific:

| Prompt variable | Current content |
|-----------------|-----------------|
| `DOCUMENTARIAN_SYSTEM` | `"You create realistic financial documents..."` |
| `WORLD_DESIGNER_SYSTEM` | `"You design coherent financial world states..."` |
| `SANITY_CHECKER_SYSTEM` | `"You are a financial sanity checker..."` |
| `EXHIBIT_PLANNER_SYSTEM` | `"You plan which financial documents to create..."` |
| `REALISM_POLISHER_SYSTEM` | `"You are a financial document specialist..."` |
| `NOISE_INJECTOR_SYSTEM` | `"You design financial noise for RLVR test cases..."` |
| `TRAP_DESIGNER_SYSTEM` | `"...red-team trap designer for financial AI evaluation..."` |
| `CREATIVE_ADVERSARY_SYSTEM` | `"...red-team adversarial thinker for financial AI evaluation..."` |
| `SCENARIO_NARRATOR_SYSTEM` | `"...CFA-exam-style vignettes for financial reasoning..."` |
| `QUESTION_COMPOSER_SYSTEM` | `"...compound sequential questions for financial analysis..."` |
| `IDEAL_RESPONSE_WRITER_SYSTEM` | `"...gold-standard step-by-step financial analysis solutions..."` |

**Change to:** Rewrite all 11 prompts for the target domain. Replace CFA-exam framing with the equivalent professional certification or quality standard.

### Eval harness LLM prompts (`scripts/rlvr_eval_harness.py`)

3 system prompts used during the 5-pass evaluation harness, all containing finance-specific language:

| Prompt variable | Current content |
|-----------------|-----------------|
| `_FORMULA_SYSTEM` | `"precision numeric verifier for financial computation responses"` — instructs the LLM to locate computed outputs for financial equations |
| `_EXTRACTION_SYSTEM` | `"precision extraction verifier for financial computation responses"` — instructs the LLM to verify exhibit value citations |
| `_JUDGE_SYSTEM` | `"precision evaluation judge for RLVR financial reasoning cases"` — instructs the LLM to evaluate prose quality and constraints |

**Change to:** Replace `"financial"` with the target domain in all 3 prompts. Review extraction and formula verification instructions for domain-appropriate terminology.

### Go enrichment prompt (`go/tracer_kb/internal/enrich/prompts.go`)

```
"You are a CFA charterholder and quantitative finance expert.
 You are building a financial knowledge graph where every
 parameter is a VARIABLE..."
```

Also references CFA textbooks (Hull, Fabozzi) by name.

**Change to:** Replace CFA identity and textbook references with domain-appropriate expertise and canonical sources.

### Go DKG agent prompt (`go/tracer_kb/internal/dkgagent/prompt.go`)

```
"You are a quantitative finance expert building a TRACER Domain Knowledge Graph..."
```

Finance-specific reasoning trace requirements.

**Change to:** Replace "quantitative finance expert" with domain-appropriate expertise. Rewrite reasoning trace requirements.

### Go query rewriter (`go/tracer_kb/internal/enrichment/query_rewriter.go`)

3 prompt functions with hardcoded finance terminology:

- `Q2E` (line 49): `"financial terminology expert"`, `"variable name... used in %s finance"`
- `Q2D` (line 89): `"financial reference passage"`
- `CoT` (line 120): `"financial question"`, `"financial knowledge base"`

**Change to:** Replace `"financial"` with domain word in all 3 functions.

---

## Tier 3 — Schema & Templates (9 files)

### `python/tracer_kb/graph/enums.py`

3 enum classes with hardcoded financial values:

- `CapabilityFamily` (8 values): LENDING, CAPITAL_MARKETS, WEALTH_MANAGEMENT, INVESTMENT_BANKING, RISK_MANAGEMENT, REGULATORY_COMPLIANCE, ACCOUNTING, DERIVATIVES_PRICING
- `AssetClassTag` (15 values): PUBLIC_EQUITIES, IG_CREDIT, HY_CREDIT, SOVEREIGN_DEBT, REITS, PRIVATE_EQUITY, COMMODITIES, FX, LISTED_DERIVATIVES, OTC_DERIVATIVES, STRUCTURED_PRODUCTS, MONEY_MARKETS, MUNICIPAL_BONDS, CONVERTIBLES, LOANS
- `UseCaseTag` (12 values): LBO_VALUATION, COVENANT_TESTING, REGULATORY_CAPITAL, RESERVING, SELL_SIDE_RESEARCH, RATING_ASSESSMENT, PORTFOLIO_RISK, TAX_OPTIMIZATION, MA_DILIGENCE, STRESS_TESTING, COMP_DESIGN, AGENT_ANALYSIS
- `NodeKind.FINANCIAL_INSTRUMENT` node type
- Additional finance-specific enums: `SettlementType`, `MaturityProfile`, `WeightingScheme`, `GaapClassification`, `StockOrFlow`, `RegimeClass`, `JurisdictionTag`

**Change to:** Replace enum values with domain equivalents. Rename `FINANCIAL_INSTRUMENT` to a generic term.

### `python/tracer_kb/graph/enums_dkg.py`

4 enum classes specific to the DKG layer:

- `VariableSourceType` (7 values): MARKET_OBSERVABLE, CONTRACTUAL, REGULATORY, COMPUTED, ESTIMATED, ASSUMED, SCENARIO — finance-specific source categories
- `EconomicType` (7 values): PRICE, RATE, VOLATILITY, RATIO, WEIGHT, CURRENCY, INDICATOR — entirely finance/economics-specific
- `ModelClass` (11 values): CLOSED_FORM_PRICING, NUMERICAL_PRICING, FACTOR_MODEL, TERM_STRUCTURE_MODEL, STRUCTURAL_CREDIT, REDUCED_FORM_CREDIT, VALUATION_FRAMEWORK, ACCOUNTING_FRAMEWORK, PORTFOLIO_OPTIMIZATION, RISK_MODEL, REGULATORY_FRAMEWORK
- `RuleKind` (4 values): REGULATORY_RULE, DISCLOSURE_REQUIREMENT, CAPITAL_ADEQUACY, CONDUCT

**Change to:** Replace all 4 enum classes with domain equivalents (e.g., physics: `MeasurementType` = ENERGY, FORCE, MOMENTUM, FIELD_STRENGTH...; `ModelClass` = CLASSICAL_MECHANICS, QUANTUM_FIELD_THEORY...).

### `python/tracer_kb/graph/nodes_computational.py`

`FinancialInstrument` node class (lines 173-188) with finance-specific fields:
- `instrument_class`, `payoff_structure`, `settlement` (SettlementType), `maturity_profile` (MaturityProfile), `embedded_optionality`

**Change to:** Replace entire node class with domain equivalent (e.g., physics: `Apparatus` or `ExperimentalSetup`).

### `python/tracer_kb/graph/nodes_contextual.py`

2 node classes with finance-specific fields:
- `AssetClass` (lines 60-73): `primary_risk_factors`, `regulatory_capital_treatment`, `valuation_convention`, `earnings_cyclicality_class`
- `MarketRegime` (lines 75-90): references `RegimeClass` (BULL, BEAR, CRISIS, HIGH_VOL, LOW_RATE, INFLATIONARY, LIQUIDITY_FREEZE)

**Change to:** Replace with domain equivalents (e.g., physics: `PhysicalSystem`, `ExperimentalRegime`).

### `go/tracer_kb/internal/nodes/term.go`

Finance-specific struct fields:
- `XBRLElementID` — XBRL taxonomy mapping
- `FASBReference` — FASB accounting standard reference
- `IFRSReference` — IFRS standard reference

**Change to:** Replace with domain-appropriate taxonomy fields (e.g., physics: `SIUnitID`, `IUPACReference`).

### `go/tracer_kb/internal/nodes/variable.go`

"financial variable name" in comments, `us-gaap:NetIncomeLoss` as example. `XBRLElementID` reference.

**Change to:** Update comments and examples to new domain.

### `python/tracer_kb/rlvr/exhibit_gen.py`

Document type mappings and filler items:

```python
"financial_statement": "Financial Statements (Audited)"
"market_data":         "Market Data Summary"
"term_sheet":          "Transaction Term Sheet"
"analyst_report":      "Equity Research Note"
"regulatory_filing":   "Regulatory Filing Extract"

# Filler items:
"Goodwill", "Deferred Tax Liability", "P/E Ratio",
"EBITDA", "EPS", "Dividend Yield", "Terminal Growth Rate"
```

**Change to:** Replace document types and filler items with domain-appropriate equivalents (e.g., medical: "Lab Report", "Discharge Summary"; physics: "Experimental Data Sheet").

### `python/tracer_kb/rlvr/renderer.py`

Hardcoded jurisdiction notes and regime descriptions:

```python
_JURISDICTION_NOTE = {
    "US": "US GAAP reporting standards apply...",
    "EU": "EU capital markets regulations (MiFID II / CRR) apply.",
    ...
}
```

**Change to:** Replace with domain-appropriate regulatory/standards context.

### `python/tracer_kb/rlvr/agents/writer/scenario_narrator.py`

```python
"Write a 2-3 paragraph CFA-exam vignette"
```

**Change to:** Replace CFA-exam format with domain-equivalent case format.

---

## Tier 4 — Peripheral (4 files, low priority)

### `go/tracer_kb/cmd/reg_fetch/main.go`

7 hardcoded regulatory URLs (US eCFR, EU EUR-Lex, UK legislation.gov.uk) for Basel III capital adequacy pilot. Not used by either main pipeline today.

**Change to:** Replace with domain-appropriate regulatory/reference sources, or remove.

### `python/tracer_kb/maze/` (3 files)

Minor comments and examples only:

- `models.py` — comment: `"KB financial variable"`
- `extractor.py` — example: `system_prompt="You are a financial advisor ..."`
- `prompts.py` — comment: `"this KB financial variable"`

**Change to:** Update comments and examples. No logic change needed.

---

## Tier 5 — Go Ingestion & Graph Building (9 files)

These Go files are part of the knowledge graph creation pipeline. They parse source equations, build the intermediate representation, manage trusted sources, and write to Neo4j. All contain hardcoded finance content that would cause the KG pipeline to produce finance-specific output or fail on non-finance input.

### Equation parsing & ingestion

| File | Hardcoded content | What to change |
|------|-------------------|----------------|
| `go/tracer_kb/internal/ingestion/py_finance.go` | `ParseFinancePyFunctions()`, `LoadFinancePyFunctions()` — entire file parses Python financial functions | Rewrite parser for new domain's equation/formula format |
| `go/tracer_kb/internal/ingestion/csv_finance.go` | `LoadFinanceEquationsCSV()`, `formatFinanceRowForNotebookLM()`, `domainFromFinancialField()` returns `"Corporate Finance"` as default | Rewrite CSV loader for new domain format |
| `go/tracer_kb/internal/ingestion/variable_registry.go` | Line 114: `"xbrl:pass3"` — hardcoded XBRL grounding source | Replace grounding source types with domain equivalents |
| `go/tracer_kb/internal/ingestion/scavenger.go` | Line 82: `case "xbrl"` — hardcoded XBRL source type; line 120: "SEC company concept pattern" | Replace source type handling |

### Graph building & storage

| File | Hardcoded content | What to change |
|------|-------------------|----------------|
| `go/tracer_kb/internal/financegraph/document.go` | "financial_functions corpus", finance equation domain classification | Rewrite for new domain's IR format |
| `go/tracer_kb/cmd/financegraph/main.go` | `"financial_functions_*.py"` filename pattern, seeds `"accounting_identity"`, `"accrued_interest"` | Replace input patterns and seed values |
| `go/tracer_kb/cmd/ingest/main.go` | Line 232: `Domain: "Corporate Finance"`, line 231/237: SEC XBRL and numpy-financial source URIs | Replace default domain and source URIs |
| `go/tracer_kb/internal/graph/neo4j.go` | Lines 102-139: Neo4j properties `xbrl_element_id`, `fasb_reference`, `ifrs_reference` | Replace finance-specific Neo4j schema fields |

### Trusted sources

| File | Hardcoded content | What to change |
|------|-------------------|----------------|
| `go/tracer_kb/internal/enrichment/trusted_sources.go` | Lines 16-46: Allowlist of 12+ finance domains — `xbrl.sec.gov`, `data.sec.gov`, `fasb.org`, `ifrs.org`, `fred.stlouisfed.org`, `pages.stern.nyu.edu`, `github.com/lballabio/QuantLib`, `github.com/domokane/FinancePy` | Replace entire allowlist with domain-appropriate trusted sources |

---

## Tier 6 — Rust Pipeline Binaries (3 files)

### `rust/src/bin/finance_graph_analyze.rs`

**ENTIRE FILE** is finance-specific. Reads `finance_graph_ir.json`, embeds with prefix `"Represent this financial concept for retrieval"`, outputs domain/sub_domain classifications, param economic types.

**Change to:** Rewrite or generalize for new domain's graph IR format.

### `rust/src/bin/build_lancedb.rs`

- Line 39: `FUNC_PREFIX = "Instruct: Represent this financial concept for retrieval\nDocument: "` — biases all LanceDB embeddings toward finance
- Line 129: Hardcoded input path `"data/graph/finance_graph_ir.json"`

**Change to:** Replace embedding prefix with domain word. Update input file path.

### `rust/src/bin/dkg_snapshot/schema.rs`

- Lines 47-51: Enum variants `RegulatoryRuleNode`, `RegulatoryBodyNode`, `JurisdictionNode` — finance regulatory node types
- Lines 150-155: `VariableNode` fields `source_type`, `economic_type` — finance-specific type annotations

**Change to:** Replace regulatory node variants and economic type fields with domain equivalents.

---

## Tier 7 — Graph Viewer (4 files)

### `graph-viewer/index.html`

- Line 6: `<title>Tracer III — Finance knowledge graph</title>`
- Line 14: `<h1>Finance knowledge graph</h1>`

**Change to:** Replace "Finance" with new domain name.

### `graph-viewer/src/main.ts`

- Line 934: `loadJSON<IR>("/finance_graph_ir.json")` — hardcoded finance JSON filename
- Line 935: `loadJSON<Analyzed>("/finance_graph_analyzed.json")` — hardcoded finance JSON filename
- Lines 716-717: `"Accounting std: ${node.applicable_accounting_standard}"` — finance-specific field display

**Change to:** Update JSON filenames and field labels.

### `graph-viewer/src/types.ts`

- Line 277: `applicable_accounting_standard?: string` — finance-specific type field in `ConstraintNodeIR`

**Change to:** Rename field to domain-appropriate equivalent.

### `graph-viewer/src/filters.ts`

- Line 154: `"Finance IR"` — section label in node kind filter UI

**Change to:** Replace label with new domain name.

---

## Tier 8 — Build Infrastructure (2 files)

### `scripts/build_finance_graph.sh`

References `financegraph` binary, `financial_functions_*.py` input glob, `enriched_graph.json`, `finance_graph_ir.json`, `finance_graph_analyzed.json`, and Rust binary `finance_graph_analyze`.

**Change to:** Rename all artifact references to new domain.

### `Cargo.toml`

- Line 63: Binary target `finance_graph_analyze` (path `rust/src/bin/finance_graph_analyze.rs`)
- Line 79: Binary target `variable_graph_summarize`

**Change to:** Rename binary targets.

---

## Checklist

| # | Change | File(s) | Done? |
|---|--------|---------|-------|
| | **Tier 0 — Pipeline Inputs** | | |
| 1 | Replace enrichment budget (review caps) | `config/enrichment_budget.toml` | |
| 2 | Replace RCGS turnkey instructions | `config/rlvr_tcgs_turnkey.md` | |
| 3 | Replace agent profile | `config/rlvr_agent_profile.md` | |
| 4 | Replace rubric template | `config/rlvr_rubric.toon` | |
| 5 | Update CLAUDE.md domain references | `CLAUDE.md` | |
| | **Tier 1 — Data Processing** | | |
| 6 | Replace 4 embedding instruction prefixes | `enrichment/embed_client.py` | |
| 7 | Replace 200+ acronym dictionary + 5 LLM prompts | `retrieval/query_processor.py` | |
| 8 | Replace 150+ ontology glossaries and mappings | `ontology/rag_ontology_bridge.py` | |
| | **Tier 2 — LLM Prompts** | | |
| 9 | Rewrite 8 enrichment pass system prompts | `enrichment/passes/pass1-8` | |
| 9b | Rewrite eval harness LLM prompts (formula verifier, extraction verifier, LLM judge) | `scripts/rlvr_eval_harness.py` | |
| 10 | Rewrite 11 RLVR agent system prompts | `rlvr/agents/prompts.py` | |
| 11 | Rewrite Go enrichment system prompt | `go/.../enrich/prompts.go` | |
| 12 | Rewrite Go DKG agent prompt | `go/.../dkgagent/prompt.go` | |
| 13 | Rewrite Go query rewriter prompts (3 functions) | `go/.../enrichment/query_rewriter.go` | |
| | **Tier 3 — Schema & Templates** | | |
| 14 | Replace enum classes (35+ values) + node kinds | `graph/enums.py` | |
| 15 | Replace DKG enum classes (29 values) | `graph/enums_dkg.py` | |
| 16 | Replace FinancialInstrument node class | `graph/nodes_computational.py` | |
| 17 | Replace AssetClass + MarketRegime node classes | `graph/nodes_contextual.py` | |
| 18 | Replace Go term node XBRL/FASB/IFRS fields | `go/.../nodes/term.go` | |
| 19 | Update Go variable node comments/examples | `go/.../nodes/variable.go` | |
| 20 | Replace exhibit document types and filler items | `rlvr/exhibit_gen.py` | |
| 21 | Replace jurisdiction notes and regime descriptions | `rlvr/renderer.py` | |
| 22 | Replace CFA-exam vignette format | `rlvr/agents/writer/scenario_narrator.py` | |
| | **Tier 4 — Peripheral** | | |
| 23 | Replace regulatory fetch URLs (if needed) | `go/.../reg_fetch/main.go` | |
| 24 | Update comments in maze modules | `maze/models.py`, `extractor.py`, `prompts.py` | |
| | **Tier 5 — Go Ingestion & Graph Building** | | |
| 25 | Rewrite finance Python function parser | `go/.../ingestion/py_finance.go` | |
| 26 | Rewrite finance CSV loader | `go/.../ingestion/csv_finance.go` | |
| 27 | Rewrite finance equation IR builder | `go/.../financegraph/document.go` | |
| 28 | Replace financegraph command seeds and patterns | `go/.../cmd/financegraph/main.go` | |
| 29 | Replace default domain and source URIs in ingest | `go/.../cmd/ingest/main.go` | |
| 30 | Replace trusted source domain allowlist | `go/.../enrichment/trusted_sources.go` | |
| 31 | Replace XBRL grounding source in variable registry | `go/.../ingestion/variable_registry.go` | |
| 32 | Replace XBRL/SEC source handling | `go/.../ingestion/scavenger.go` | |
| 33 | Replace XBRL/FASB/IFRS Neo4j properties | `go/.../graph/neo4j.go` | |
| | **Tier 6 — Rust Pipeline** | | |
| 34 | Rewrite finance graph analyzer | `rust/src/bin/finance_graph_analyze.rs` | |
| 35 | Replace LanceDB embedding prefix and input path | `rust/src/bin/build_lancedb.rs` | |
| 36 | Replace regulatory node types and economic types | `rust/src/bin/dkg_snapshot/schema.rs` | |
| | **Tier 7 — Graph Viewer** | | |
| 37 | Replace "Finance knowledge graph" title/heading | `graph-viewer/index.html` | |
| 38 | Replace finance JSON filenames and field labels | `graph-viewer/src/main.ts` | |
| 39 | Rename accounting_standard type field | `graph-viewer/src/types.ts` | |
| 40 | Replace "Finance IR" filter label | `graph-viewer/src/filters.ts` | |
| | **Tier 8 — Build Infrastructure** | | |
| 41 | Rename finance artifacts in build script | `scripts/build_finance_graph.sh` | |
| 42 | Rename binary targets in Cargo.toml | `Cargo.toml` | |