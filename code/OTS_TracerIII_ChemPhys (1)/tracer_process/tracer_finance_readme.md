# TRACER Finance Pipeline

**What this pipeline does:** Takes a knowledge graph of 813 financial equations, selects subsets of them, fabricates (or pulls real) numerical inputs, computes ground truth answers at every step, wraps them in realistic financial scenarios, sends those scenarios to LLMs, grades the LLM responses against the pre-computed ground truth, and packages the results as training data.

**Who this is for:** Engineers running or extending the pipeline, data scientists consuming its output, and stakeholders reviewing how the system works.

---

## High-Level Flow

```
 Phase 1                        Phase 2
 KNOWLEDGE GRAPH                EVALUATION CASES FACTORY
 (build once, enrich over       (run per batch of test cases)
  multiple rounds)

 +--------------------------+    +-----------------------------------------------+
 |  Textbooks (PDF)         |    |                                               |
 |  813 Python equations    |    |  choose-nodes  (pick domain + equations)      |
 |  S3 checkpoints          |    |       |                                       |
 |         |                |    |       v                                       |
 |         v                |    |  create-gt     (compute ground truth + rubric)|
 |  [Phase A] Download      |    |       |                                       |
 |  [Phase B] Extract + RAG |    |       v                                       |
 |  [Phase C] Vector Store  |    |  create-prose  (generate scenario, exhibits)  |
 |  [Phase D] LLM Enrich    |    |       |                                       |
 |  [Phase E] Ghost Nodes   |    |       v                                       |
 |  [Phase F] Parse -> IR   |    |  respond       (send prompt to LLM)          |
 |  [Phase G] Constraint Gr.|    |       |                                       |
 |  [Phase H] Centrality    |    |       v                                       |
 |  [Phase I] Export        |    |  evaluate      (grade response vs GT)         |
 |         |                |    |       |                                       |
 |         v                |    |       v                                       |
 |  dkg_enriched.json  -----+--->|  assemble      (full_evaluation_package.json) |
 |  tracer_kb_graph_full.json    |                                               |
 +--------------------------+    +-----------------------------------------------+

 Orchestrator:                   Orchestrator:
   knowledge_graph/                evaluation_cases_creation/
   orchestrate_knowledge_graph.py  orchestrate_evaluation.py

                 +-----------------------------------------------+
                 |  MASTER ORCHESTRATOR (after DKG is built)      |
                 |                                                |
                 |  finance_tracer_after_dkg_is_built.py          |
                 |                                                |
                 |  Chains all 6 steps with one command.          |
                 |  This is the file you run day-to-day.          |
                 +-----------------------------------------------+
```

Once the knowledge graph is built (Phase 1), the file that orchestrates the entire financial synthetic cases factory is:

**`tracer_process/processes/finance_tracer_after_dkg_is_built.py`**

---

## Table of Contents

1. [Directory Structure](#1-directory-structure)
2. [Phase 1 -- Knowledge Graph](#2-phase-1----knowledge-graph)
3. [Phase 2 -- Evaluation Cases Creation](#3-phase-2----evaluation-cases-creation)
4. [The Master Orchestrator](#4-the-master-orchestrator)
5. [Configuration Files](#5-configuration-files)
6. [Real Data Source (--db-path)](#6-real-data-source---db-path)
7. [API Keys and Services](#7-api-keys-and-services)
8. [Quick Start](#8-quick-start)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. Directory Structure

```
tracer_process/
  knowledge_graph/
    orchestrate_knowledge_graph.py    <-- Phase 1 orchestrator (2,964 lines)
    config_knowledge_graph.json       <-- Phase 1 config

  evaluation_cases_creation/
    orchestrate_evaluation.py         <-- Phase 2 orchestrator (3,328 lines)
    config_evaluation.json            <-- Phase 2 config

  processes/
    finance_tracer_after_dkg_is_built.py  <-- MASTER ORCHESTRATOR
    create_new_knowledge_graph.py         <-- One-liner: runs Phase 1
    select_random_nodes_...py             <-- Older pipeline (predecessor)

  stacks_dir/                         <-- Equation selections (case_1.json, ...)
  seeds_dir/                          <-- Flattened seeds (case_1_seeds.json, ...)
```

**Outputs land in:**

```
data/rlvr/factory/
  case_10_seeds/
    case_10_seeds_case_1/
      ground_truth.json       <-- Pre-computed correct answers
      rubric.json             <-- Grading criteria (formula + judge)
      prompt.md               <-- The scenario sent to the LLM
      ideal_response.md       <-- What a perfect answer looks like
      hidden_constraints.md   <-- NEVER_STATED rules (not shown to LLM)
      case_metadata.json      <-- Stressors, difficulty, provenance
      eval_harness.py         <-- Self-contained evaluation script
      charts/                 <-- PNG chart exhibits (if --enable-charts)
        chart_1.png
        chart_1.py
      gemini-3.1-pro-preview/ <-- One subdirectory per model tested
        model_response.md
        run_meta.json
        eval_report.json
        eval_report.md
        full_evaluation_package.json  <-- THE FINAL DELIVERABLE
```

---

## 2. Phase 1 -- Knowledge Graph

**Directory:** `tracer_process/knowledge_graph/`
**Files:** `orchestrate_knowledge_graph.py` + `config_knowledge_graph.json`

### What it builds

A machine-readable graph of financial knowledge: 813 equations, their parameters, how they connect, what can go wrong, and what implicit rules exist. The output is four JSON artifacts that feed everything downstream.

### The 10-phase pipeline

| Phase | Name | What it does | Deterministic? |
|-------|------|-------------|----------------|
| **A** | Download | Pull textbook PDFs + equation source from S3 | Yes |
| **B** | Extract + RAG | OCR textbooks, chunk, embed with Qwen3 | No (LLM) |
| **C** | Vector Store | Build LanceDB with chunks, equations, variables, params | Near-yes |
| **D** | LLM Enrichment | Claude + RAG adds canonical names, ranges, constraints per variable | No (LLM) |
| **E** | Ghost Protocol | 6+5 passes discover hidden constraints (NEVER_STATED nodes) | No (LLM) |
| **F** | Parse to IR | Go binary parses Python equations to intermediate representation | Yes |
| **G** | Constraint Graph | Builds typed graph: 8 node types, 12 edge types, visibility rules | Yes |
| **H** | Rust Analysis | PageRank, betweenness, Katz, eigenvector, k-core, Burt brokerage | Yes |
| **I** | Export | Merge all into viewer-ready JSONs, copy to graph-viewer/ | Yes |
| **J** | Viewer | TypeScript/D3 interactive graph viewer (npm build) | Yes |

### Convergence cycle

Phases B-D have a chicken-and-egg problem: the vector store (C) needs equations (F), but enrichment (D) needs the vector store (C). This is solved with three rounds:

```
Round 1:  F-basic --> B --> C1 --> D1   (bootstrap: equations-only vector store)
Round 2:  F2 --> C2 --> D2              (full vector store with variables + params)
Round 3:  F3 --> C3 --> D3              (converged enrichment)
Then:     E --> G --> H --> I --> J      (one-shot, no iteration)
```

### Key outputs

| Artifact | Path | Contents |
|----------|------|----------|
| **Finance Graph IR** | `data/graph/finance_graph_ir.json` | 813 equations, 2,325 params, edges |
| **Constraint Graph IR** | `data/graph/constraint_graph_ir.json` | 8 node types, 12 edge types, visibility |
| **Analyzed Graph** | `data/graph/finance_graph_analyzed.json` | IR + centrality scores, orbits, D_C |
| **Full Export** | `data/graph/tracer_kb_graph_full.json` | Unified master artifact |
| **Variable Graph** | `data/graph/tracer_kb_variable_graph.json` | Variable-centric view |
| **Enriched DKG** | `data/graph/dkg_enriched.json` | 1,325 variables, 803 equations, 32 domains |

### 8 constraint node types

| Type | Visibility | What it represents |
|------|------------|-------------------|
| PROCEDURE_STEP | implicit | An equation to compute |
| BRANCH_CONDITION | implicit | An if/else condition in an equation |
| EDGE_CASE | implicit | A boundary condition or special case |
| THRESHOLD | configurable | A cutoff value (e.g., "if ratio > 2.0") |
| TERM_DISTINCTION | **never_stated** | Two params with the same name but different meanings |
| CROSS_PROCEDURE | **never_stated** | Same param used differently across domains |
| COMMON_ERROR_AVOIDANCE | **never_stated** | A known mistake the model must avoid |
| OVERLAY | stated | An additional constraint added by a human reviewer |

**never_stated** nodes are graded but never shown to the model. The model must figure them out on its own.

### CLI usage

```bash
# Build the full knowledge graph (all phases A-I)
python tracer_process/knowledge_graph/orchestrate_knowledge_graph.py build

# Build from a specific phase
python ... build --from-phase G

# Check what artifacts exist
python ... status

# Search equations
python ... search "black scholes"

# Get centrality metrics for an equation
python ... metrics calculate_wacc

# Start the interactive viewer
python ... serve
```

### Services started during build

| Service | Port | Purpose |
|---------|------|---------|
| Retriever Sidecar | 8790 | LanceDB vector search (Phases C/D/E) |
| Go RAG Fan-out | 8788 | Parallel retrieval + LLM calls (Phase D) |

---

## 3. Phase 2 -- Evaluation Cases Creation

**Directory:** `tracer_process/evaluation_cases_creation/`
**Files:** `orchestrate_evaluation.py` + `config_evaluation.json`

### What it does

Takes the enriched knowledge graph and produces graded test cases: a financial scenario, a model's response, and a detailed score report comparing the response to pre-computed ground truth.

### The 6-step pipeline

```
Step DKG:  Build dkg_enriched.json (if not already built)
Step 0:    Flatten stacks -> seeds     (case_10.json -> case_10_seeds.json)
Step 1:    Generate case               (seeds -> ground_truth + rubric + prompt + ...)
Step 1b:   Get model response          (prompt.md -> model_response.md)
Step 2:    Evaluate                     (model_response vs ground_truth -> eval_report)
Step 3:    Assemble package             (everything -> full_evaluation_package.json)
```

### Step details

#### Step DKG -- Build the enriched knowledge graph

Only runs if `dkg_enriched.json` doesn't exist yet. Calls `scripts/decompose_and_enrich.py` and `scripts/dkg_enrich.py`.

#### Step 0 -- Flatten stacks to seeds

Converts human-friendly equation lists to machine-readable seed IDs.

```
Input:  stacks_dir/case_10.json
        ["egarch_11", "stress_loss", "garch_11_v2"]

Output: seeds_dir/case_10_seeds.json
        ["eq:egarch-11", "eq:stress-loss", "eq:garch-11-v2"]
```

Accepts both JSON arrays and markdown files (parses `### Heading -- \`func_name\`` patterns).

#### Step 1 -- Generate case (the core step)

This is where the ground truth is computed. Calls `scripts/generate_rlvr_cases.py` as a subprocess.

**What happens inside:**
1. Loads the DKG and finds the selected equations
2. Builds an equation chain (follows FEEDS_INTO edges up to `max_depth` hops)
3. Identifies all leaf input parameters
4. Fabricates (or pulls from DB) numerical input values
5. Executes the equation chain step-by-step to get ground truth at every intermediate step
6. Generates a rubric with one criterion per ground truth value
7. Calls Claude to write the scenario (prompt.md), ideal response, hidden constraints, and metadata
8. Optionally generates chart images (PNG via matplotlib)
9. Runs a 15-check audit to validate the case

**Key flags:**
- `--combined` -- merge all seeds into one multi-equation case
- `--gt-only` -- compute ground truth + rubric, skip prose generation
- `--enable-charts` -- generate PNG chart exhibits
- `--enable-fx` -- add foreign exchange conversion stressors
- `--enable-temporal-disruption` -- add breaking-news stressors (S14)
- `--use-real-data-source` -- pull real values from a SQLite database
- `--db-path` -- path to the `.db` file

#### Step 1b -- Get model response

Sends `prompt.md` (plus any chart images) to an LLM and saves the response.

**Supported providers:**
- Anthropic (Claude) -- `claude-opus-4-6`, `claude-sonnet-4-6`
- Google Gemini -- `gemini-3.1-pro-preview`, `gemini-2.5-flash`
- OpenRouter -- `gpt-4o`, `gpt-4.1`, `deepseek-r1`, `o3`

Includes retry logic with exponential backoff for rate limiting (HTTP 429).

#### Step 2 -- Evaluate

Runs `scripts/rlvr_eval_harness.py`, which grades the model response in five passes:

| Pass | Name | How it works | Deterministic? |
|------|------|-------------|----------------|
| 1 | FORMULA | LLM extracts the model's computed value per equation | No |
| 2 | EXTRACTION | LLM checks if the model used correct exhibit values | No |
| 3 | CATEGORICAL | Keyword/phrase coverage checks | Yes |
| 4 | LLM JUDGE | Prose quality, constraint satisfaction (batch of 10) | No |
| 5 | STRUCTURAL | Question coverage, formula display, dependency citations | Yes |

~85-90% of criteria are formula-verified (passes 1-3, 5). Only ~10-15% need an LLM judge (pass 4).

#### Step 3 -- Assemble package

Merges all artifacts into one `full_evaluation_package.json` containing:

- **meta** -- case ID, model, date, domain, difficulty
- **scores** -- overall %, formula %, extraction %, categorical %, D_C-weighted %
- **category_breakdown** -- 7 TRACER categories (quantitative precision, distractor resistance, etc.)
- **step_by_step** -- per-equation verdict with ground truth vs model value
- **poison_analysis** -- which stressors the model fell for vs. resisted
- **key_findings** -- LLM-enriched failure descriptions with training signals
- **rubric_items** -- every criterion with verdict, expected, actual, error
- **sft_pair** -- the ideal response for supervised fine-tuning
- **files** -- SHA-256 hashes of all source files for reproducibility

Also performs **cascade failure analysis**: if equation A feeds into equation B and the model got A wrong, B's failure is classified as "cascade" rather than "root cause."

### CLI usage

```bash
# Full pipeline from stacks file
python tracer_process/evaluation_cases_creation/orchestrate_evaluation.py \
  build --stacks-file stacks.json

# Single step
python ... build --step 1 --seeds-file seeds.json --combined --enable-charts

# Generate response with a specific model
python ... build --step 1b --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1 \
  --model claude-opus-4-6

# Compare multiple model runs on the same case
python ... compare --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1
```

---

## 4. The Master Orchestrator

**File:** `tracer_process/processes/finance_tracer_after_dkg_is_built.py`

This is the main entry point for day-to-day use. It wraps the evaluation pipeline into six clean, independently-callable steps that chain automatically.

### The 6 steps

```
Step 1: choose-nodes       Select a domain + equations randomly (or specify)
        |
        |  Output: stacks_dir/case_N.json
        v
Step 2: create-gt           Compute ground truth + rubric
        |                   Input values are either:
        |                     - FABRICATED (default): synthetic random values
        |                       within valid ranges
        |                     - REAL DATA (--use-real-data-source --db-path):
        |                       pulled from a SQLite .db file, with per-variable
        |                       fallback to fabricated if a column is missing
        |
        |  Output: factory/.../ground_truth.json, rubric.json
        v
Step 3: create-prose        Generate the financial scenario
        |
        |  Output: factory/.../prompt.md, ideal_response.md, ...
        v
Step 4: respond             Send prompt to an LLM
        |
        |  Output: factory/.../{model}/model_response.md
        v
Step 5: evaluate            Grade the response against ground truth
        |
        |  Output: factory/.../{model}/eval_report.json
        v
Step 6: assemble            Package everything
        |
        |  Output: factory/.../{model}/full_evaluation_package.json
        v
        DONE -- training data ready
```

### How steps chain together

The `run_pipeline()` function passes state between steps automatically:

| Step | Produces | Consumed by |
|------|----------|-------------|
| choose-nodes | `stack_path` | create-gt, create-prose |
| create-gt | GT + rubric files | create-prose |
| create-prose | `case_dir` (auto-discovered) | respond |
| respond | `run_dir` (auto-discovered) | evaluate |
| evaluate | `eval_report.json` | assemble |
| assemble | `full_evaluation_package.json` | -- |

### How it delegates

Each step calls into `orchestrate_evaluation.py` via Python import (not subprocess):

```python
from tracer_process.evaluation_cases_creation.orchestrate_evaluation import cli_main

# Step 2 internally does:
cli_main(argv=[
    "--config", "config_evaluation.json",
    "build", "--step", "0",
    "--stacks-file", "case_10.json",
])
cli_main(argv=[
    "--config", "config_evaluation.json",
    "build", "--step", "1",
    "--seeds-file", "case_10_seeds.json",
    "--combined", "--gt-only",
])
```

Step 1 (`choose-nodes`) calls into the knowledge graph orchestrator to list domains and equations.

### Running the full pipeline

```bash
# All 6 steps, with charts and FX stressors
python tracer_process/processes/finance_tracer_after_dkg_is_built.py \
  run_multiple_steps \
  --steps choose-nodes create-gt create-prose respond evaluate assemble \
  --enable-charts --enable-fx

# Same thing with a specific domain and model
python ... run_multiple_steps \
  --steps choose-nodes create-gt create-prose respond evaluate assemble \
  --domain equity_valuation \
  --n-equations 3 \
  --model claude-opus-4-6 \
  --enable-charts
```

### Running individual steps

```bash
# Step 1: Pick equations
python ... choose-nodes --domain fixed_income --n-equations 4

# Step 2: Compute ground truth (with real data from a database)
python ... create-gt --stack-path stacks_dir/case_10.json \
  --use-real-data-source --db-path data/financials.db

# Step 3: Generate the scenario
python ... create-prose --stack-path stacks_dir/case_10.json --enable-charts

# Step 4: Get model response
python ... respond --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1 \
  --model gemini-3.1-pro-preview

# Step 5: Grade the response
python ... evaluate \
  --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1 \
  --run-dir gemini-3.1-pro-preview

# Step 6: Package results
python ... assemble \
  --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1 \
  --run-dir gemini-3.1-pro-preview
```

### Helper commands (for UI integration)

```bash
python ... list-domains      # Available domains with equation counts
python ... list-stacks       # Existing stack files
python ... list-cases        # All cases with completion status
python ... list-models       # Available LLM models
```

All commands output JSON, making them easy to integrate with a frontend.

---

## 5. Configuration Files

### 5.1 Knowledge Graph Config

**File:** `tracer_process/knowledge_graph/config_knowledge_graph.json`

| Section | What it controls |
|---------|-----------------|
| `sources` | S3 bucket, equation file path, download commands |
| `artifacts` | Output paths per phase (A-I) |
| `scripts` | Paths to 18+ Python/shell scripts |
| `go` | Go binary build and run commands |
| `rust` | Rust binary build and run commands |
| `services` | Ports for retriever (8790), Go fan-out (8788), viewer (5179) |
| `api.models` | LLM model IDs: enrichment (claude-opus-4-6), embedding (qwen3), OCR (gemini-2.5-flash), rerank (cohere) |
| `api.required_env_vars` | Which API keys each phase needs |
| `graph_display` | Viewer config: node radii, colors, edge sampling caps, force simulation params |
| `force_recompute` | Per-phase boolean flags to force re-run |

### 5.2 Evaluation Config

**File:** `tracer_process/evaluation_cases_creation/config_evaluation.json`

| Section | What it controls |
|---------|-----------------|
| `project_root` | Base directory (auto-detected if empty) |
| `factory_dir` | Where generated cases go (`data/rlvr/factory`) |
| `dkg` | Source graph path, enrichment passes, budget config path |
| `case_generation` | `n_per_seed` (1), `max_depth` (6), `model` (claude-opus-4-6), `max_workers` (3) |
| `response_generation` | `model` (gemini-3.1-pro-preview), `temperature` (0.0), `max_tokens` (32768) |
| `eval_harness_config` | `judge_model` (claude-opus-4-6), `skip_llm_judge` (false) |
| `services` | go_fanout (port 8788), retriever_sidecar (port 8790) with health URLs |
| `api.required_env_vars` | Per-step API key requirements |
| `scripts` | Paths to `generate_rlvr_cases.py`, `rlvr_eval_harness.py`, etc. |
| `force_recompute` | Per-step boolean flags (step_dkg, step_0, step_1, step_1b, step_2, step_3) |

### 5.3 Enrichment Budget

**File:** `config/enrichment_budget.toml`

Controls cost, rate limiting, and model selection for the DKG enrichment loop.

| Section | Key settings |
|---------|-------------|
| `[budget]` | `per_pass_usd = 500`, `per_session_usd = 2000`, `absolute_usd = 10000` |
| `[rate]` | `requests_per_minute = 300`, `concurrent_requests = 100` |
| `[models]` | Extraction: gemini-2.5-flash (temp=0), Generation: gemini-2.5-flash (temp=0.2) |
| `[rag]` | `top_k = 10`, `semantic_weight = 0.5`, `min_grounding_score = 0.35` |
| `[pass_overrides]` | Per-pass model selection (passes 3,5,6 use DeepSeek-R1; passes 7,8 use Claude Sonnet) |
| `[checkpoint]` | Resume tracking via empty marker files in `data/graph/enrichment_checkpoint/` |
| `[audit_log]` | NDJSON logs with full prompts + responses in `data/graph/enrichment_log/` |
| `[staging]` | Atomic file promotion: write to `.staging.json`, rename to main file |
| `[cost_tracking]` | Per-model pricing (Gemini Flash: $0.15/$0.60 per 1M tokens, Claude Opus: $15/$75) |

**Lifetime spend** is tracked in `data/graph/enrichment_budget_ledger.json` and persists across sessions.

### 5.4 Case Generation Templates

**Directory:** `config/`

| File | Purpose |
|------|---------|
| `rlvr_tcgs_turnkey.md` | System prompt for the case-generation LLM (Claude) |
| `rlvr_agent_profile.md` | Agent persona definition |
| `rlvr_rubric.toon` | Rubric template with evaluation categories |
| `rcgs_v2_system_prompt.md` | Alternative system prompt version |
| `rlvr_factory_example.yaml` | Example seed config with 5 equations, max_depth=7 |

---

## 6. Real Data Source (--db-path)

By default, the pipeline fabricates synthetic input values for each equation (random numbers within valid ranges). The `--use-real-data-source` + `--db-path` feature lets you inject real financial data from a SQLite database instead.

### How it works

```
                        For each leaf input parameter
                               |
                     +---------+---------+
                     |                   |
               Column exists         Column missing
               in .db table?        or value is NULL
                     |                   |
                     v                   v
              Use real value       Use fabricated value
              (with provenance)    (random, in valid range)
```

### Database schema

The `.db` file must contain a table (default name: `real_values`) with this structure:

```sql
CREATE TABLE real_values (
    row_id              INTEGER PRIMARY KEY,
    source_file         TEXT NOT NULL,      -- e.g., "KO_10K_FY2024.htm"
    source_page         TEXT,               -- page or section reference
    extraction_method   TEXT DEFAULT '',    -- "iXBRL", "manual", "OCR"
    extraction_date     TEXT DEFAULT '',    -- ISO 8601
    -- One column per financial variable (NULL if not available)
    revenue             REAL,
    total_assets        REAL,
    net_income          REAL,
    ebit                REAL,
    ...
);
```

### How large can the database be?

The implementation is designed for **millions of rows**. The query pushes scoring into SQL:

```sql
SELECT ...,
  (CASE WHEN "revenue" IS NOT NULL THEN 1 ELSE 0 END +
   CASE WHEN "ebit" IS NOT NULL THEN 1 ELSE 0 END + ...) AS _coverage
FROM "real_values"
WHERE "revenue" IS NOT NULL OR "ebit" IS NOT NULL OR ...
ORDER BY _coverage DESC
LIMIT 100
```

SQLite handles the sort internally and never loads all rows into Python memory. Only the top 100 candidate rows are fetched, then the best one is selected with a seeded RNG for reproducibility.

### Per-variable fallback

If the database has `revenue` but not `risk_free_rate`, the case will use the real revenue value (with provenance tracking) and fabricate the risk-free rate. The `real_data_pct` field in `case_metadata.json` reports what fraction came from real data.

### Usage

```bash
# Via the master orchestrator
python ... create-gt --stack-path stacks_dir/case_10.json \
  --use-real-data-source --db-path data/financials.db

# Via generate_rlvr_cases.py directly
python scripts/generate_rlvr_cases.py \
  --use-real-data-source --db-path data/financials.db \
  --seeds eq:ebit eq:wacc

# Via orchestrate_evaluation.py
python tracer_process/evaluation_cases_creation/orchestrate_evaluation.py \
  build --step 1 --seeds-file seeds.json \
  --use-real-data-source --db-path data/financials.db
```

---

## 7. API Keys and Services

### Required environment variables

| Variable | Used by | Steps |
|----------|---------|-------|
| `ANTHROPIC_API_KEY` | Claude (case generation, LLM judge) | Step 1, Step 2 (pass 4) |
| `GEMINI_API_KEY` | Gemini (default responder model) | Step 1b |
| `OPENROUTER_API_KEY` | OpenRouter (multi-model routing) | Step 1b (for GPT, DeepSeek, etc.) |
| `FIREWORKS_API_KEY` | DeepSeek-R1 (DKG enrichment passes 3,5,6) | Phase 1 only |
| `GOOGLE_GEMINI_API_KEY` | Gemini Vision OCR (Phase 1 only) | Phase B |

### Background services

Two services must be running for Step 1 (case generation):

| Service | Port | Start command | Health check |
|---------|------|---------------|-------------|
| Retriever Sidecar | 8790 | `uv run python scripts/retriever_sidecar.py --port 8790` | `GET http://localhost:8790/health` |
| Go RAG Fan-out | 8788 | `go run go/tracer_kb/cmd/dkg_rag/main.go` | `GET http://localhost:8788/health` |

The pipeline health-checks these services before Step 1 and warns (but continues) if they're unavailable.

### Available models for Step 4 (respond)

| Model | Provider | API Key |
|-------|----------|---------|
| `gemini-3.1-pro-preview` | Google | `GEMINI_API_KEY` |
| `gemini-2.5-flash` | Google | `GEMINI_API_KEY` |
| `claude-opus-4-6` | Anthropic | `ANTHROPIC_API_KEY` |
| `claude-sonnet-4-6` | Anthropic | `ANTHROPIC_API_KEY` |
| `gpt-4o` | OpenRouter | `OPENROUTER_API_KEY` |
| `gpt-4.1` | OpenRouter | `OPENROUTER_API_KEY` |
| `deepseek-r1` | OpenRouter | `OPENROUTER_API_KEY` |
| `o3` | OpenRouter | `OPENROUTER_API_KEY` |

---

## 8. Quick Start

### Prerequisites

- Python 3.11+ with `uv` (package manager)
- Go 1.21+ (for Go services)
- API keys set as environment variables (at minimum: `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`)
- Knowledge graph already built (`dkg_enriched.json` exists)

### Run a full case end-to-end

```bash
# 1. Start background services (in separate terminals)
uv run python scripts/retriever_sidecar.py --port 8790
go run go/tracer_kb/cmd/dkg_rag/main.go

# 2. Run the full pipeline
python tracer_process/processes/finance_tracer_after_dkg_is_built.py \
  run_multiple_steps \
  --steps choose-nodes create-gt create-prose respond evaluate assemble \
  --enable-charts --enable-fx

# 3. Find the output
python tracer_process/processes/finance_tracer_after_dkg_is_built.py list-cases
```

### Run a specific case with a specific model

```bash
# Pick equations in a specific domain
python ... choose-nodes --domain derivatives --n-equations 3

# Create ground truth (using real data from a database)
python ... create-gt --stack-path stacks_dir/case_10.json \
  --use-real-data-source --db-path data/financials.db

# Generate the scenario with charts
python ... create-prose --stack-path stacks_dir/case_10.json --enable-charts

# Test with Claude Opus
python ... respond \
  --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1 \
  --model claude-opus-4-6

# Grade and package
python ... evaluate \
  --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1 \
  --run-dir claude-opus-4-6
python ... assemble \
  --case-dir data/rlvr/factory/case_10_seeds/case_10_seeds_case_1 \
  --run-dir claude-opus-4-6
```

### Build the knowledge graph from scratch

```bash
# This takes hours and costs ~$10-50 in API calls
python tracer_process/knowledge_graph/orchestrate_knowledge_graph.py build
```

---

## 9. Troubleshooting

| Problem | Solution |
|---------|----------|
| Step 1 fails with "service unhealthy" | Start the retriever sidecar and Go fan-out services |
| Step 1b fails with 429 | Rate limited -- the pipeline retries automatically with exponential backoff |
| Step 1 generates GT but no prose | Run again without `--gt-only`; it will detect existing GT and resume |
| Case already exists, want to regenerate | Set `force_recompute.step_1 = true` in `config_evaluation.json` |
| Want to skip the LLM judge in Step 2 | Set `eval_harness_config.skip_llm_judge = true` in `config_evaluation.json` |
| Budget exceeded during enrichment | Check `data/graph/enrichment_budget_ledger.json` for lifetime spend; adjust caps in `config/enrichment_budget.toml` |
| Missing API key | Check the table in Section 7; set the variable with `export KEY=value` |
| `.db` file not being read | Make sure to pass both `--use-real-data-source` AND `--db-path` |