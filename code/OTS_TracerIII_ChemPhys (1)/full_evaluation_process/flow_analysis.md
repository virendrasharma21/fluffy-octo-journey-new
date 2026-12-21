# Full Evaluation Package — Flow Analysis

How `full_evaluation_package.json` is created, step by step, from equation selection through final assembly.

---

## End-to-End Pipeline

```
  +----------------------------------+
  |  Knowledge Graph (Phases A-J)    |
  |  Select equations -> save ->     |
  |  stacks.json                     |
  +----------------+-----------------+
                   |
                   |  Flatten stacks.json -> flat seed list
                   |  (--seed-file seeds.json)
                   v
  +----------------------------------+
  |  Step 1: Case Generation         |
  |  scripts/generate_rlvr_cases.py  |
  |                                  |
  |  Phase 0: Compute ground truth   |
  |  Phase 1: Generate prose (LLM)   |
  |  Phase 2: Audit prompt (LLM)     |
  |  Phase 3: Write factory folder   |
  +----------------+-----------------+
                   |
                   |  Creates: data/rlvr/factory/{case_id}/
                   |  prompt.md, ideal_response.md, ground_truth.json,
                   |  rubric.json, hidden_constraints.md, case_metadata.json,
                   |  exhibits/
                   |
                   |  Also ensures: data/rlvr/factory/eval_harness.py
                   |  (shared -- written once, reused across all cases)
                   v
  +----------------------------------+
  |  Step 1b: Generate Model Response|
  |  scripts/generate_response.py    |
  |                                  |
  |  Read prompt.md from case folder |
  |  Send to LLM (per factory config)|
  |  Create run folder:              |
  |    {model_slug}_{YYYY-MM-DD}/    |
  |  Save model_response.md there   |
  +----------------+-----------------+
                   |
                   |  Creates: {case_id}/{model}_{date}/
                   |  model_response.md, run_meta.json
                   v
  +----------------------------------+
  |  Step 2: Case Evaluation         |
  |  scripts/run_case_eval.py        |
  |                                  |
  |  --run-dir {model}_{date}/       |
  |  Run eval_harness.py             |
  |  All outputs into run folder     |
  +----------------+-----------------+
                   |
                   |  Creates (inside run folder):
                   |  eval_report.json, eval_report.md
                   v
  +----------------------------------+
  |  Step 2b: Deterministic Harness  |
  |  scripts/rlvr_eval_harness.py    |
  |  (runs as subprocess)            |
  |                                  |
  |  Pass 1: FORMULA (numeric)       |
  |  Pass 2: EXTRACTION (exhibits)   |
  |  Pass 3: CATEGORICAL (keywords)  |
  |  Pass 4: LLM JUDGE (optional)    |
  |  Pass 5: STRUCTURAL (format)     |
  +----------------+-----------------+
                   |
                   |  Produces per-item verdicts:
                   |  PASS / FAIL / SKIP / WARN
                   |  Aggregated by category, equation, check_type
                   v
  +----------------------------------+
  |  Step 3: Package Assembly        |
  |  scripts/assemble_package.py     |
  |                                  |
  |  --run-dir {model}_{date}/       |
  |  Load case files + run artifacts |
  |  Compute SHA256 hashes           |
  |  Synthesize scores               |
  |  Build CD-GRPO training feedback |
  |  Write final JSON into run folder|
  +----------------+-----------------+
                   |
                   v
  +----------------------------------+
  |  full_evaluation_package.json    |
  |  (inside {model}_{date}/ folder) |
  |                                  |
  |  One package per model per run.  |
  |  Re-run Step 1b with a different |
  |  model to create another folder. |
  +----------------------------------+

  Re-run with another model:
  Repeat Steps 1b -> 2 -> 3 with a different
  "model" in factory_config.json (or --model override).
  Each run gets its own {model}_{date}/ folder.

  Example layout after two model runs:
    case_fund_launch_cross_domain/
      gemini-2.5-flash_2026-04-28/
        model_response.md
        eval_report.json
        full_evaluation_package.json
      claude-opus-4_2026-04-28/
        model_response.md
        eval_report.json
        full_evaluation_package.json
```

---

## Step 0: Equation Selection via Knowledge Graph

The knowledge graph pipeline (Phases A-J in `knowledge_graph_process/orchestrate_knowledge_graph.py`) produces the equation universe. The user selects equations and saves them to `stacks.json`:

```bash
# Search/list equations
python orchestrate_knowledge_graph.py search "black scholes"
python orchestrate_knowledge_graph.py list --domain equity_valuation

# Add to stacks (writes stacks.json)
python orchestrate_knowledge_graph.py select calculate_ebit calculate_wacc --stack 0 --stacks-file stacks.json

# Optional: export human-readable markdown for review
python orchestrate_knowledge_graph.py merge --stacks-file stacks.json --output output.md
```

**Functions involved:**

| Function | File | Line | What it does |
|----------|------|------|--------------|
| `KnowledgeGraphPipeline.search()` | orchestrate_knowledge_graph.py | 2616 | Score equations by query relevance |
| `GraphData.search_equations()` | orchestrate_knowledge_graph.py | 2063 | Rank by func_name, human_name, domain, formula |
| `KnowledgeGraphPipeline.select()` | orchestrate_knowledge_graph.py | 2632 | Add equation func_names to a stack |
| `EquationStacks.add_many()` | orchestrate_knowledge_graph.py | 2151 | Append func_names to stack list |
| `EquationStacks.save()` | orchestrate_knowledge_graph.py | 2174 | Write stacks to JSON |
| `EquationStacks.topo_sort_feeds_into()` | orchestrate_knowledge_graph.py | 2190 | Kahn's algorithm over FEEDS_INTO edges |

**Output:** `stacks.json` -- a list of lists of equation func_names, one list per stack:

```json
[
  ["calculate_ebit", "calculate_wacc", "calculate_fcff"],
  ["black_scholes_merton_d1", "black_scholes_put_price"]
]
```

Optional: `merged_equations.md` -- human-readable markdown for reviewing the selected equations (not consumed by downstream pipeline).

### Flatten stacks.json → seeds.json

`stacks.json` is a list of lists (grouped by stack). `generate_rlvr_cases.py --seed-file` expects a flat list with `eq:` prefixes. Flatten before passing to Step 1:

```bash
python -c "
import json, pathlib
stacks = json.loads(pathlib.Path('stacks.json').read_text())
seeds = [f'eq:{fn}' for stack in stacks for fn in stack]
pathlib.Path('seeds.json').write_text(json.dumps(seeds, indent=2))
print(f'Wrote {len(seeds)} seeds to seeds.json')
"
```

This produces `seeds.json`:

```json
["eq:calculate_ebit", "eq:calculate_wacc", "eq:calculate_fcff", "eq:black_scholes_merton_d1", "eq:black_scholes_put_price"]
```

**What transfers to Step 1:** `seeds.json` is passed as `--seed-file seeds.json` to `generate_rlvr_cases.py`. The Pipeline loads each equation directly from `dkg_enriched.json` by ID and walks FEEDS_INTO edges to build the dependency chain.

---

## Step 1: Case Generation

**Script:** `scripts/generate_rlvr_cases.py`

**Entry point:** `main()` (line 513)

```bash
python scripts/generate_rlvr_cases.py \
    --seed-file seeds.json \
    --n-per-seed 1 \
    --max-depth 8 \
    --output-dir data/rlvr/factory
```

### Phase 0: Load config + compute ground truth

```
  main() (line 513)
    |
    +--> load_config_files(config_dir) (line 207)
    |    Reads:
    |      config/rlvr_tcgs_turnkey.md   --> turnkey (str, 237 lines)
    |      config/rlvr_agent_profile.md  --> agent_profile (str)
    |      config/rlvr_rubric.toon       --> rubric_toon (str)
    |
    +--> Collect seeds from --seeds or --seed-file (line 547)
    |
    +--> ThreadPoolExecutor.submit(run_one_case) x N (line 566)
           |
           v
         run_one_case(seed_eq_id, seed, ...) (line 447)
           |
           +--> compute_ground_truth_for_seed() (line 214)
                  |
                  +--> Pipeline(dkg_path, strategy="chain") (pipeline.py:44)
                  |      Loads: data/graph/dkg_enriched.json
                  |      Creates: DKGGraph, DKGExecutor, DKGWorldSampler,
                  |               QuotaDistributionDesigner, RangeFabricator,
                  |               DKGFeasibilityCompiler, DKGRubricCompiler,
                  |               CompoundSequentialRenderer, ChainStrategy,
                  |               TemplateExhibitGenerator
                  |
                  +--> Pipeline.generate_case(seed, seed_eq_id, max_depth)
                         (pipeline.py:84)
```

### Inside `Pipeline.generate_case()` (pipeline.py:84-180)

This is the core engine that creates a complete test case with pre-computed ground truth:

```
  generate_case(seed, seed_eq_id, max_depth)
    |
    +--> DKGWorldSampler.sample(graph, seed)              (world.py)
    |    Creates: World object (entity, jurisdiction,
    |    regime, currency, period)
    |
    +--> QuotaDistributionDesigner.next_request(world)    (distribution.py)
    |    Creates: distribution request (quota targets)
    |
    +--> ChainStrategy.select(graph, world, request,      (slicer.py)
    |        seed_eq_id, max_depth)
    |    Creates: SliceBundle (eq_ids, var_ids,
    |    topology_class, d_c_estimate, capability_tags)
    |    -- walks FEEDS_INTO edges from seed up to max_depth
    |
    +--> RangeFabricator.fabricate(slc, graph, world)     (fabricator.py)
    |    Creates: fabricated input values within
    |    valid_range per variable
    |
    +--> DKGFeasibilityCompiler.validate(slc, world,      (feasibility.py)
    |        inputs, graph)
    |    Checks: all inputs feasible; repairs if not
    |
    +--> compute_ground_truth(slc, inputs, graph, engine) (ground_truth.py)
    |    Executes: each equation in execution_order
    |    with fabricated inputs --> per-step output values
    |    Creates: GroundTruth (steps, execution_order)
    |
    +--> Filter to ok_eqs only (line 113)
    |    Remove: equations that failed execution
    |
    +--> TemplateExhibitGenerator.generate(                (exhibit_gen.py)
    |        slc, inputs, gt, graph, world, noise_level)
    |    Creates: ExhibitSet (exhibits A-F with
    |    structured data, poison variants, value_locations)
    |
    +--> DKGRubricCompiler.compile(slc, gt, graph,        (rubric.py)
    |        exhibits)
    |    Creates: Rubric (180-317 binary items:
    |    formula, extraction, categorical, llm_judge)
    |
    +--> CompoundSequentialRenderer.render(                (renderer.py)
    |        slc, inputs, gt, rubric, graph, exhibits, world)
    |    Creates: rendered prompt text (compound
    |    sequential questions Q1..Qm)
    |
    +--> Collect hidden_constraints from                   (pipeline.py:146)
    |    implicit_constraints where never_stated=true
    |
    +--> CanonicalTruthBundle(ground_truth, rubric,        (types.py)
    |        value_locations, hidden_constraints)
    |
    +--> return TestCase(case_id, world, slice_bundle,     (types.py)
              inputs, canonical, observed, difficulty,
              capability_tags, domain)
```

### Back in `run_one_case()` — build JSON structures

```
  run_one_case() continued (line 447)
    |
    +--> build_gt_json(case_dict, case_id) (line 233)
    |    Extracts from TestCase dict:
    |      case_id, n_steps, execution_order,
    |      inputs (values), steps[]{equation_id,
    |      func_name, inputs_used, output,
    |      status, tolerance}
    |    --> ground_truth.json structure
    |
    +--> build_rubric_json(case_dict, case_id) (line 256)
    |    Extracts from TestCase dict:
    |      case_id, total_items, items[]{item_id,
    |      equation_id, check_type, description,
    |      expected, tolerance, visibility,
    |      d_c_weight, categories}
    |    --> rubric.json structure
    |
    +--> (reject if n_steps < 3)
```

### Phase 1: Generate prose via LLM

```
  run_one_case() continued
    |
    +--> generate_case_prose() (line 300)
           |
           +--> Build user_msg from:
           |      turnkey + agent_profile + rubric_toon
           |      + gt_json + rubric_json + world metadata
           |
           +--> _call_llm(GENERATION_SYSTEM, user_msg,    (line 135)
           |        model, max_tokens=10240)
           |    API: Anthropic or OpenRouter
           |    System prompt: RCGS rules (line 284)
           |      - No GT values in prompt_md
           |      - Questions follow execution_order
           |      - 3-5 stressors from taxonomy
           |      - Conventions resolve ambiguities
           |      - Full arithmetic in ideal_response_md
           |      - 5-10 hidden constraints
           |
           +--> _parse_json(raw) (line 197)
                  Returns: {
                    prompt_md,
                    ideal_response_md,
                    hidden_constraints_md,
                    world,
                    difficulty_breakdown,
                    stressor_manifest,
                    constraints_tested,
                    what_is_challenging,
                    success_criteria,
                    failure_taxonomy,
                    model_correct_answer_components
                  }
```

### Phase 2: Audit

```
  run_one_case() continued
    |
    +--> audit_case(prompt_md, gt_json, rubric_json,      (line 359)
              model)
           |
           +--> _call_llm(AUDIT_SYSTEM, user, model,
           |        max_tokens=2048)
           |    Checks:
           |      1. Zero GT output values in prompt_md
           |      2. Every formula item has a matching question
           |      3. Question count = len(execution_order)
           |      4. Every question names an exhibit letter
           |      5. Conventions resolve ambiguities
           |      6. No constraint IDs or meta-commentary
           |
           +--> return {passed, issues[], fix_list[]}
```

### Phase 3: Write factory folder

```
  run_one_case() continued
    |
    +--> write_factory_folder() (line 377)
           |
           +--> mkdir data/rlvr/factory/{case_id}/
           |
           +--> Write case files:
           |      ground_truth.json    <-- gt_json
           |      rubric.json          <-- rubric_json
           |      prompt.md            <-- case_result["prompt_md"]
           |      ideal_response.md    <-- case_result["ideal_response_md"]
           |      hidden_constraints.md<-- case_result["hidden_constraints_md"]
           |      case_metadata.json   <-- {case_id, world, n_steps,
           |                                execution_order, difficulty_breakdown,
           |                                stressor_manifest, audit, ...}
           |      README.md            <-- brief description
           |
           +--> ensure_eval_harness() (shared, not per-case)
                  |
                  +--> target = data/rlvr/factory/eval_harness.py
                  |
                  +--> If target does NOT exist:
                  |      Write EVAL_HARNESS_TEMPLATE → target
                  |
                  +--> If target DOES exist:
                  |      Check config: factory_config.json["eval_harness"]
                  |      |
                  |      +--> If "template_path" is set:
                  |      |      Read custom template from that path
                  |      |      Overwrite target with custom template
                  |      |
                  |      +--> Else: keep existing (no-op)
                  |
                  +--> Log: "eval_harness.py: {created|kept|replaced}"
```

**eval_harness.py placement rationale:** The harness is domain-agnostic — it reads `rubric.json` and `ground_truth.json` at runtime and applies the 5-pass evaluation. It does not contain case-specific logic. Placing it once at `data/rlvr/factory/eval_harness.py` eliminates 10+ duplicate copies and ensures all cases use the same evaluation logic.

**`factory_config.json`** (at `data/rlvr/factory/factory_config.json`):

```json
{
  "eval_harness": {
    "template_path": null,
    "overwrite_existing": false
  }
}
```

| Field | Type | Default | Meaning |
|-------|------|---------|---------|
| `template_path` | `string \| null` | `null` | Path to a custom eval harness template. If set and `overwrite_existing` is true, replaces the existing harness. If null, uses the built-in `EVAL_HARNESS_TEMPLATE`. |
| `overwrite_existing` | `bool` | `false` | If true and `template_path` is set, overwrite the existing `eval_harness.py` even if it already exists. If false, only write when the file is missing. |

**LLM calls in Step 1:** 2 per case (generation + audit)

---

## Step 1b: Generate Model Response

**Script:** `scripts/generate_response.py` (planned)

**Purpose:** Send the case prompt to an LLM and save its response in a run folder named `{model_slug}_{date}`. This decouples response generation from evaluation and supports multiple model runs per case.

```bash
# Use model from factory_config.json
python scripts/generate_response.py \
    --case-dir data/rlvr/factory/case_fund_launch_cross_domain

# Override model for a second run
python scripts/generate_response.py \
    --case-dir data/rlvr/factory/case_fund_launch_cross_domain \
    --model anthropic/claude-opus-4
```

The default model, parameters, and routing are configured in `factory_config.json` (at `data/rlvr/factory/factory_config.json`):

```json
{
  "eval_harness": {
    "template_path": null,
    "overwrite_existing": false
  },
  "response_generation": {
    "model": "google/gemini-2.5-flash",
    "provider": "openrouter",
    "temperature": 0.2,
    "max_tokens": 16384,
    "system_prompt": null,
    "go_fanout_url": "http://localhost:8788"
  }
}
```

| Field | Type | Default | Meaning |
|-------|------|---------|---------|
| `model` | `string` | `"google/gemini-2.5-flash"` | Model ID. Overridable via `--model` CLI arg. |
| `provider` | `string` | `"openrouter"` | Routing backend: `"openrouter"`, `"anthropic"`, `"gemini"`, `"vertex_ai"` |
| `temperature` | `float` | `0.2` | Sampling temperature |
| `max_tokens` | `int` | `16384` | Max output tokens |
| `system_prompt` | `string \| null` | `null` | Optional system prompt. If null, none is sent. |
| `go_fanout_url` | `string` | `"http://localhost:8788"` | Go fan-out service URL |

### Run folder naming

Each invocation creates a folder inside the case directory:

```
{case_id}/{model_slug}_{YYYY-MM-DD}/
```

- `model_slug` = model ID with `/` replaced by `-` and lowercased (e.g., `google/gemini-2.5-flash` -> `gemini-2.5-flash`)
- `YYYY-MM-DD` = date of the run

If a folder with the same name already exists, append a counter: `gemini-2.5-flash_2026-04-28_2/`.

### Flow

```
  generate_response(args)
    |
    +--> Load factory_config.json from case_dir.parent
    |      config = factory_config["response_generation"]
    |
    +--> Resolve model:
    |      model = args.model or config["model"]
    |
    +--> Create run folder:
    |      slug = slugify(model)   (e.g., "gemini-2.5-flash")
    |      date = today()          (e.g., "2026-04-28")
    |      run_dir = case_dir / f"{slug}_{date}"
    |      mkdir(run_dir)          (append _2, _3 if exists)
    |
    +--> Read case_dir / prompt.md --> prompt_text (str)
    |
    +--> Dispatch to LLM
    |    |
    |    +--> Build request:
    |    |      model    = resolved model
    |    |      provider = config["provider"]
    |    |      messages = [{"role": "user", "content": prompt_text}]
    |    |      system   = config["system_prompt"] (if set)
    |    |      temp     = config["temperature"]
    |    |      max_tok  = config["max_tokens"]
    |    |
    |    +--> POST to config["go_fanout_url"] + "/llm/batch"
    |    |    (single-job batch through Go fan-out service)
    |    |
    |    +--> Returns: response text, input_tokens, output_tokens,
    |              cost_usd, wall_ms
    |
    +--> Write run_dir / model_response.md <-- response text
    |
    +--> Write run_dir / run_meta.json <-- {
    |      model, provider, temperature, max_tokens,
    |      input_tokens, output_tokens, cost_usd,
    |      wall_ms, timestamp, run_dir name
    |    }
    |
    +--> Log: model, tokens, cost, wall time
    |
    +--> Print: "Run folder: {run_dir}"
```

**Output:**

```
data/rlvr/factory/{case_id}/{model_slug}_{date}/
  model_response.md    <-- LLM output
  run_meta.json        <-- model, cost, tokens, timestamp
```

**What transfers to Step 2:** The run folder path is passed as `--run-dir` to `run_case_eval.py`.

**Running with another model:** Re-run `generate_response.py` with `--model another/model-id`. A new folder is created alongside the first. Each model gets its own isolated run folder — no files are overwritten.

**LLM calls in Step 1b:** 1 per run (the model under test)

---

## Step 2: Case Evaluation

**Script:** `scripts/run_case_eval.py`

**Entry point:** `async _run(args)` (runs via `asyncio.run`)

```bash
python scripts/run_case_eval.py \
    --case-dir data/rlvr/factory/case_fund_launch_cross_domain \
    --run-dir gemini-2.5-flash_2026-04-28
```

### Evaluate response

```
  _run(args)
    |
    +--> Resolve paths:
    |      case_dir = args.case_dir
    |      run_dir  = case_dir / args.run_dir
    |      factory  = case_dir.parent
    |
    +--> Load case artifacts (from case_dir):
    |      rubric.json          --> rubric (dict)
    |      ground_truth.json    --> gt (dict)
    |
    +--> Load run artifacts (from run_dir):
    |      model_response.md    --> response_text (str)
    |      run_meta.json        --> run_meta (dict, for model name)
    |
    +--> Locate shared harness:
    |      factory / eval_harness.py  (verify exists)
    |
    +--> Step 2a: Run eval harness
    |    |
    |    +--> subprocess.run([
    |    |      sys.executable, str(factory / "eval_harness.py"),
    |    |      "--case-dir", str(case_dir),
    |    |      "--response", str(run_dir / "model_response.md"),
    |    |      "--report",   str(run_dir / "eval_report.json")
    |    |    ])
    |    |    (invokes shared eval_harness.py -- see Step 2b)
    |
    +--> Step 2b: Analysis
    |    |
    |    +--> _build_category_breakdown(summary, rubric)
    |    |    Per-category pass rates
    |    |
    |    +--> _build_distractor_analysis(summary, rubric)
    |         Which stressors tricked the model
    |
    +--> Step 2c: Write outputs (into run_dir)
           run_dir / eval_report.json
           run_dir / eval_report.md
```

### Comparing multiple model runs

After running Steps 1b+2 for multiple models, each run folder contains its own `eval_report.json`. A comparative analysis can be run across all run folders in a case:

```bash
python scripts/run_case_eval.py \
    --case-dir data/rlvr/factory/case_fund_launch_cross_domain \
    --compare-runs
```

This reads `eval_report.json` from every `{model}_{date}/` subfolder and produces:

```
  case_dir / comparative_report.json   <-- cross-model item grid, rankings
  case_dir / comparative_report.md     <-- human-readable summary
```

---

## Step 2b: Deterministic Evaluation Harness (5 passes)

**Script:** `scripts/rlvr_eval_harness.py` (runs as subprocess from `run_case_eval.py`)

```
  main()
    |
    +--> Load files
    |      rubric.json       --> rubric (dict, items=[...])
    |      ground_truth.json --> gt (dict, steps=[], execution_order=[])
    |      --response file   --> response (str)
    |      prompt.md         --> prompt (str, for Pass 5)
    |
    +--> Pass 1: FORMULA — numeric proximity matching
    |    |
    |    +--> extract_numbers(response) --> list[float]
    |    |    Regex: [-+]?\d+(\.\d+)?([eE][-+]?\d+)?
    |    |
    |    +--> For each rubric item where check_type=="formula":
    |           expected = item["expected"]
    |           tolerance = item["tolerance"] (default 1e-4)
    |           Match: abs(n - exp) / max(abs(exp), 1e-10) < tol
    |           Verdict: PASS if any extracted number matches, else FAIL
    |
    +--> Pass 2: EXTRACTION — variable usage and exhibit correctness
    |    |
    |    +--> For each rubric item where check_type=="extraction":
    |           Parse "var:X not confusable var:Y" pattern
    |           Check: response contains correct_var but NOT confusable_var
    |           Verdict: PASS / FAIL / WARN (partial match)
    |
    +--> Pass 3: CATEGORICAL — keyword/phrase coverage
    |    |
    |    +--> For each rubric item where check_type=="categorical":
    |           Extract keywords from description (length>4, not stopwords)
    |           Count keyword hits in response.lower()
    |           ratio = hits / len(keywords)
    |           Verdict: PASS if ratio >= 0.5, WARN if >= 0.25, else FAIL
    |
    +--> Pass 4: LLM JUDGE — nuanced evaluation (optional)
    |    |
    |    +--> Collect items where check_type=="llm_judge"
    |    |    or (check_type=="formula" and expected is bool)
    |    |
    |    +--> For each batch of 10 items:
    |           call_judge_llm(JUDGE_SYSTEM, items + response_excerpt)
    |           Parse: [{item_id, result: "PASS|FAIL|SKIP", reasoning}]
    |
    +--> Pass 5: STRUCTURAL — response format validation
    |    |
    |    +--> S1: Question coverage (Q1..Qn markers in response)
    |    +--> S2: Formula display (lines with "=" and digits)
    |    +--> S3: Dependency chain (Q-references, "result from")
    |    +--> S4: Numeric output presence (GT outputs in response)
    |    +--> S5: Response length sanity (min_words ~ n_steps x 30)
    |    +--> S6: Exhibit references (Exhibit A/B/C markers)
    |
    +--> aggregate_scores(passes, rubric)
    |    |
    |    +--> Per-category breakdown:
    |    |      {cat: {pass, fail, skip, warn, w_pass, w_total, pct}}
    |    |
    |    +--> Per-equation breakdown:
    |    |      {eq_id: {pass, fail, skip, warn}}
    |    |
    |    +--> Overall:
    |           n_total, n_pass, n_fail, n_skip, n_warn
    |           pct_pass = n_pass / (n_pass + n_fail) x 100
    |           weighted_score = sum(d_c_weight x verdict) / sum(d_c_weight)
    |
    +--> build_full_report(case_id, response_path, passes, rubric, gt)
    |    --> report dict with summary + 5 passes + per-item results
    |
    +--> Write: --output-report path --> JSON
    +--> Write: --output-markdown path --> Markdown
```

**Verdict types:**

| Verdict | Meaning |
|---------|---------|
| PASS | Criterion fully satisfied |
| FAIL | Criterion not satisfied |
| WARN | Partial match (extraction: one of two keywords; categorical: ratio 0.25-0.5) |
| SKIP | Cannot evaluate (NaN expected, or llm_judge skipped) |

---

## Step 3: Package Assembly

**Script:** `scripts/assemble_package.py` (generic, works for any case + run folder)

```bash
python scripts/assemble_package.py \
    --case-dir data/rlvr/factory/case_fund_launch_cross_domain \
    --run-dir gemini-2.5-flash_2026-04-28
```

### Assembly flow

```
  main()
    |
    +--> Resolve paths:
    |      case_dir = args.case_dir
    |      run_dir  = case_dir / args.run_dir
    |      factory  = case_dir.parent
    |
    +--> Load case files from CASE_DIR (shared across runs):
    |      prompt.md              --> prompt_text (str)
    |      ideal_response.md      --> ideal_text (str)
    |      hidden_constraints.md  --> hidden_text (str)
    |      ground_truth.json      --> gt (dict)
    |      rubric.json            --> rubric (dict)
    |      case_metadata.json     --> metadata (dict)
    |      exhibits/exhibit_{a-f}.{json,txt} --> exhibits (dict)
    |
    +--> Load run files from RUN_DIR (model-specific):
    |      model_response.md      --> response_text (str)
    |      run_meta.json          --> run_meta (dict)
    |      eval_report.json       --> eval_report (dict)
    |
    +--> Load shared files from FACTORY:
    |      eval_harness.py        --> eval_harness_src (str)
    |
    +--> Compute file hashes
    |      For each companion file:
    |        hashlib.sha256(path.read_bytes()).hexdigest()
    |      --> file_hashes[filename] = hash
    |
    +--> Extract scores from eval_report
    |      summary = eval_report["summary"]
    |      by_category = summary["by_category"]
    |      by_equation = summary["by_equation"]
    |      --> scores = {
    |            overall_pct, overall_pass, overall_fail,
    |            formula_pct, formula_pass,
    |            extraction_pct, categorical_pct,
    |            d_c_weighted_pct
    |          }
    |
    +--> Build category_breakdown
    |      For each of the 7 TRACER categories:
    |        {label, pass, fail, skip, warn, weighted_pct}
    |
    +--> Build step_by_step with rubric cross-references
    |      For each step in gt["steps"]:
    |        equation_id, func_name, inputs_used, output, tolerance
    |        rubric_items = items where equation_id matches
    |        equation_scores = by_equation[eq_id]
    |
    +--> Build key_findings (post-evaluation narrative)
    |      failed_items from eval_report
    |      worst_eqs = top 5 equations with failures
    |      For each: {id, title, severity, equation_id,
    |        ground_truth_value, pass, fail, detail, training_signal}
    |
    +--> Build stressor_map
    |      From metadata["trap_descriptions"]:
    |        [{type, id, description}]
    |
    +--> Build cd_grpo (Constraint-Driven GRPO training feedback)
    |    |
    |    +--> difficulty_vector = {
    |    |      n_steps, n_rubric_items, n_hidden_constraints,
    |    |      n_exhibits, topology_class, stressor_budget,
    |    |      composite_difficulty
    |    |    }
    |    |
    |    +--> constraint_graph = {
    |    |      n_nodes, n_equations, execution_order
    |    |    }
    |    |
    |    +--> reward_decomposition = {
    |    |      heads: {cat: {pass, fail, total, raw_score}}
    |    |    }
    |    |
    |    +--> stressor_analysis = {
    |    |      n_unique_traps, trap_types, stressor_map
    |    |    }
    |    |
    |    +--> rl_mechanisms = [
    |           curriculum DAG,
    |           information density ranking,
    |           noise floor filtering,
    |           topology-aware grouping
    |         ]
    |
    +--> Assemble final package dict
    |      (matches template: data/rlvr/case_tamplate/
    |       full_evaluation_package_tamplate.json)
    |      {
    |        key,                        // legend for each sibling key
    |        meta,                       // case_id, model, date, dimensions
    |        prompt,                     // full model-facing prompt (str)
    |        response,                   // model's complete response (str)
    |        scores,                     // aggregate pass/fail rates (16 fields)
    |        scoring_methodology,        // formulas + cascade attribution
    |        category_breakdown,         // 7 TRACER categories {pass,fail,total,pct}
    |        key_findings,               // narrative clusters + training signals
    |        files,                      // SHA256 refs for 7 companion files
    |        rubric_items,               // 180+ items with verdicts + error metrics
    |        step_by_step,               // GT chain with rubric cross-refs
    |        poison_analysis,            // poison variant tracking
    |        ground_truth_validations,   // independent recomputation results
    |        sft_pair,                   // gold standard SFT pair (str)
    |        cd_grpo                     // CD-GRPO training feedback block
    |      }
    |
    +--> Write outputs (into run_dir)
           run_dir / full_evaluation_package.json
```

---

## Complete Function Reference

### Step 0 — Knowledge Graph (orchestrate_knowledge_graph.py)

| Function | Line | Purpose |
|----------|------|---------|
| `GraphData.search_equations(query)` | 2063 | Score equations by query match |
| `GraphData.list_equations(domain, sub_domain)` | 2052 | Filter equations by domain |
| `EquationStacks.add(func_name, stack_index)` | 2140 | Add one equation to a stack |
| `EquationStacks.add_many(func_names, stack_index)` | 2151 | Add multiple equations |
| `EquationStacks.topo_sort_feeds_into(func_names)` | 2190 | Kahn's topo sort over FEEDS_INTO |
| `EquationStacks.format_stacked_combined_report()` | 2222 | Render per-layer + merged markdown |
| `EquationStacks.format_detailed_report()` | 2258 | Extended markdown with metrics |
| `export_markdown(stacks, output_path)` | 2559 | Write markdown to file |
| `KnowledgeGraphPipeline.export(output_path)` | 2655 | Top-level export call |

### Step 1 — Case Generation (generate_rlvr_cases.py)

| Function | Line | Purpose |
|----------|------|---------|
| `main()` | 513 | CLI entry; parse args, collect seeds, launch workers |
| `load_config_files(config_dir)` | 207 | Read turnkey.md, agent_profile.md, rubric.toon |
| `compute_ground_truth_for_seed(eq_id, dkg, seed, depth)` | 214 | Import Pipeline, call generate_case |
| `build_gt_json(case_dict, case_id)` | 233 | Extract ground_truth.json from TestCase |
| `build_rubric_json(case_dict, case_id)` | 256 | Extract rubric.json from TestCase |
| `generate_case_prose(case_dict, gt, rubric, ...)` | 300 | LLM call to generate prompt/ideal/hidden |
| `_call_llm(system, user, model, max_tokens, temp)` | 135 | HTTP POST to Anthropic or OpenRouter |
| `_parse_json(raw)` | 197 | Strip markdown fences, parse JSON |
| `audit_case(prompt_md, gt_json, rubric_json, model)` | 359 | LLM audit of prompt quality |
| `write_factory_folder(output_dir, case_id, ...)` | 377 | Write case files to disk |
| `ensure_eval_harness(factory_dir, config)` | — | Write shared eval_harness.py if missing; optionally replace from custom template via factory_config.json |
| `run_one_case(seed_eq_id, seed, ...)` | 447 | Full single-case pipeline: GT -> prose -> audit -> write |

### Step 1 — Pipeline internals (python/tracer_kb/rlvr/)

| Function/Class | File | Purpose |
|----------------|------|---------|
| `Pipeline.__init__(dkg_path, strategy)` | pipeline.py:44 | Load DKG, init all components |
| `Pipeline.generate_case(seed, seed_eq_id, max_depth)` | pipeline.py:84 | Full case generation |
| `DKGWorldSampler.sample(graph, seed)` | world.py | Sample world (entity, regime, jurisdiction) |
| `QuotaDistributionDesigner.next_request(world)` | distribution.py | Design quota distribution |
| `ChainStrategy.select(graph, world, request, ...)` | slicer.py | Walk FEEDS_INTO chain from seed |
| `RangeFabricator.fabricate(slc, graph, world)` | fabricator.py | Fabricate numeric inputs in valid_range |
| `DKGFeasibilityCompiler.validate(slc, world, inputs, graph)` | feasibility.py | Check input feasibility, repair |
| `compute_ground_truth(slc, inputs, graph, engine)` | ground_truth.py | Execute equations -> per-step outputs |
| `DKGExecutor` | executor.py | Equation execution engine |
| `TemplateExhibitGenerator.generate(...)` | exhibit_gen.py | Generate exhibits A-F with poison variants |
| `DKGRubricCompiler.compile(slc, gt, graph, exhibits)` | rubric.py | Compile 180-317 binary rubric items |
| `CompoundSequentialRenderer.render(...)` | renderer.py | Render compound sequential prompt text |

### Step 2 — Evaluation (run_case_eval.py + rlvr_eval_harness.py)

| Function | File | Purpose |
|----------|------|---------|
| `_run(args)` | run_case_eval.py | Async orchestrator: dispatch, capture, evaluate, report |
| `_dispatch_batch(jobs, go_url)` | run_case_eval.py | POST to Go fan-out /llm/batch |
| `_run_eval_harness(case_dir, response, report)` | run_case_eval.py | subprocess.run eval_harness.py |
| `_build_item_grid(summaries)` | run_case_eval.py | Grid of verdicts per model per item |
| `_build_category_breakdown(summaries, rubric)` | run_case_eval.py | Per-category pass rates |
| `_build_distractor_analysis(summaries, rubric)` | run_case_eval.py | Stressor resistance per model |
| `_rank_models(summaries)` | run_case_eval.py | Model rankings by metric |
| `main()` | rlvr_eval_harness.py | 5-pass deterministic evaluation |
| `extract_numbers(response)` | rlvr_eval_harness.py | Regex number extraction |
| `numeric_match(expected, numbers, tolerance)` | rlvr_eval_harness.py | Relative tolerance match |
| `aggregate_scores(passes, rubric)` | rlvr_eval_harness.py | Category/equation/overall aggregation |
| `build_full_report(case_id, ...)` | rlvr_eval_harness.py | Assemble report dict |

### Step 3 — Assembly (assemble_*_package.py)

| Function | File | Purpose |
|----------|------|---------|
| `sha256_file(path)` | assemble_*_package.py | Compute file hash |
| `count_tokens_approx(text)` | assemble_*_package.py | Token count via tiktoken cl100k_base |
| `build_rubric_items(rubric, eval_report)` | assemble_derivatives_desk_package.py | Rubric items with verdicts |
| `build_step_by_step(gt, rubric, eval_report)` | assemble_derivatives_desk_package.py | GT chain with cross-refs |
| `build_poison_analysis(metadata, eval_report)` | assemble_derivatives_desk_package.py | Poison variant tracking |
| `build_cd_grpo(metadata, rubric, eval_report)` | assemble_derivatives_desk_package.py | GRPO training feedback |
| `build_key_findings(eval_report, rubric, gt)` | assemble_derivatives_desk_package.py | Narrative findings |

---

## Case Factory Folder Structure

```
data/rlvr/factory/
  |
  |-- eval_harness.py             <-- Shared across all cases (Step 1 Phase 3, written once)
  |-- factory_config.json         <-- Config: eval_harness, response_generation
  |
  |-- {case_id}/
  |     |
  |     |-- prompt.md                   <-- Step 1 Phase 1 (LLM)
  |     |-- ideal_response.md           <-- Step 1 Phase 1 (LLM)
  |     |-- hidden_constraints.md       <-- Step 1 Phase 1 (LLM)
  |     |-- ground_truth.json           <-- Step 1 Phase 0 (Pipeline)
  |     |-- rubric.json                 <-- Step 1 Phase 0 (Pipeline)
  |     |-- case_metadata.json          <-- Step 1 Phase 3 (writer)
  |     |-- README.md                   <-- Step 1 Phase 3 (writer)
  |     |-- exhibits/
  |     |     exhibit_a.json / .txt     <-- Step 1 Phase 0 (exhibit_gen)
  |     |     exhibit_b.json / .txt
  |     |     ... (C-F)
  |     |
  |     |-- comparative_report.json     <-- Step 2 --compare-runs (cross-model)
  |     |-- comparative_report.md       <-- Step 2 --compare-runs (human-readable)
  |     |
  |     |-- {model_slug}_{YYYY-MM-DD}/  <-- One folder per model run
  |     |     |-- model_response.md           <-- Step 1b (LLM output)
  |     |     |-- run_meta.json               <-- Step 1b (model, cost, tokens, timestamp)
  |     |     |-- eval_report.json            <-- Step 2 (harness output)
  |     |     |-- eval_report.md              <-- Step 2 (human-readable)
  |     |     |-- full_evaluation_package.json <-- Step 3 (final deliverable)
  |     |
  |     |-- gemini-2.5-flash_2026-04-28/      <-- Example: first model run
  |     |-- claude-opus-4_2026-04-28/          <-- Example: second model run
```

---

## full_evaluation_package.json — Top-Level Keys

Template: `data/rlvr/case_tamplate/full_evaluation_package_tamplate.json`

```json
{
  "key": {                        // Legend — one string per sibling key explaining its role
    "meta": "",
    "prompt": "",
    "response": "",
    "scores": "",
    "scoring_methodology": "",
    "category_breakdown": "",
    "key_findings": "",
    "files": "",
    "rubric_items": "",
    "step_by_step": "",
    "poison_analysis": "",
    "ground_truth_validations": "",
    "sft_pair": "",
    "cd_grpo": ""
  },

  "meta": {                       // Case identity & dimensions
    "case_id": "",                //   unique case identifier
    "model": "",                  //   model under evaluation
    "evaluation_date": "",        //   ISO date
    "rubric_items": 0,            //   total binary criteria
    "gt_steps": 0,                //   ground truth computation steps
    "poison_variants": 0,         //   injected poison count
    "domains_covered": []         //   list of domain tags
  },

  "prompt": "",                   // Full model-facing prompt (string)
  "response": "",                 // Model's complete response (string)

  "scores": {                     // Aggregate pass/fail rates
    "overall_pct": 0,             //   n_pass / n_total x 100
    "overall_pass": 0,
    "overall_fail": 0,
    "overall_total": 0,
    "formula_pct": 0,             //   formula items only
    "formula_pass": 0,
    "formula_total": 0,
    "extraction_pct": 0,          //   extraction items only
    "extraction_pass": 0,
    "extraction_total": 0,
    "categorical_pct": 0,         //   categorical items only
    "categorical_pass": 0,
    "categorical_total": 0,
    "d_c_weighted_pass": 0,       //   difficulty-weighted
    "d_c_weighted_total": 0,
    "d_c_weighted_pct": 0
  },

  "scoring_methodology": {        // Formulas and definitions for each scoring dimension
    "overall_score": {
      "formula": "",
      "description": ""
    },
    "d_c_weighted_score": {
      "formula": "",
      "description": "",
      "weight_range": ""
    },
    "category_breakdown": {
      "formula": "",
      "categories": {             //   prose definition per TRACER category
        "quantitative_precision": "",
        "content_quality_domain_knowledge": "",
        "distractor_resistance": "",
        "formula_selection_and_application": "",
        "cross_check_and_consistency": "",
        "judgment_and_threshold_evaluation": "",
        "communication_clarity": ""
      }
    },
    "cascade_attribution": {
      "description": "",
      "root_failure_definition": "",
      "cascade_failure_definition": ""
    }
  },

  "category_breakdown": {         // Per-category pass rates (7 TRACER categories)
    "<category_name>": {          //   one entry per category
      "pass": 0,
      "fail": 0,
      "total": 0,
      "pct": 0
    }
  },

  "key_findings": [               // Narrative failure clusters + positive signals
    {
      "id": 0,
      "title": "",
      "severity": "",
      "rubric_items": [],
      "detail": "",
      "training_signal": "",
      "sme_comment": "",
      "cascade_effects": []
    }
  ],

  "files": {                      // SHA256 hashes of companion files
    "prompt":                { "ref": "", "sha256": "", "chars": 0 },
    "response":              { "ref": "", "sha256": "", "chars": 0 },
    "ground_truth":          { "ref": "" },
    "rubric":                { "ref": "" },
    "ideal_response":        { "ref": "", "chars": 0 },
    "ground_truth_validation": { "ref": "", "sha256": "" },
    "eval_harness":          { "ref": "" }
  },

  "rubric_items": [               // 180+ binary evaluation criteria with verdicts
    {
      "item_id": "",
      "check_type": "",           //   formula | extraction | categorical | llm_judge
      "description": "",
      "d_c_weight": 0,
      "categories": [],
      "step_id": 0,
      "capability_ids": [],
      "verdict": 0,               //   1 = PASS, 0 = FAIL
      "expected": 0,
      "model_value": 0,
      "relative_error_pct": 0,
      "absolute_error": 0,
      "explanation": "",
      "verdict_str": ""           //   "PASS" | "FAIL"
    }
  ],

  "step_by_step": [               // Ground truth computation chain with cross-refs
    {
      "step_number": 0,
      "step_name": "",
      "equation_id": "",
      "description": "",
      "ground_truth": {},         //   computed output value(s)
      "tolerance": 0,
      "verdict": 0,
      "rubric_item_ids": [],
      "model_value_closest": {},  //   nearest extracted model value
      "poison_sources_detected": [],
      "commentary": "",
      "model_status": "",
      "poisoned_by": ""
    }
  ],

  "poison_analysis": {            // Poison variant tracking
    "total_variants": 0,
    "clean": 0,
    "detected_tricked": 0,
    "tricked_details": [
      { "poison_id": "", "step": "", "source": "", "wrong_value": 0 }
    ]
  },

  "ground_truth_validations": {   // Independent recomputation of all GT values
    "description": "",
    "results": {
      "all_passed": 0,
      "steps_validated": 0
    }
  },

  "sft_pair": "",                 // Gold standard SFT pair for the base model (string)

  "cd_grpo": {                    // Constraint-Driven GRPO training feedback
    "meta": {                     //   case identity for the CD-GRPO layer
      "case_id": "",
      "feedback_type": "",
      "response_model": "",
      "framework": "",
      "framework_note": "",
      "verification_lane": "",
      "verification_note": ""
    },
    "difficulty_vector": {        //   D_C components
      "network_density": 0,
      "network_density_note": "",
      "max_chain_depth": 0,
      "max_chain_depth_note": "",
      "stressor_targeting_precision": 0,
      "stressor_targeting_precision_note": "",
      "composite_difficulty": 0,
      "composite_formula": ""
    },
    "constraint_graph": {         //   graph topology for reward propagation
      "description": "",
      "nodes": { "total": 0, "pass": 0, "fail": 0, "by_verification_lane": {} },
      "edges": [
        { "edge_id": "", "from": "", "to": "", "type": "", "description": "", "cascade_discount": 0 }
      ],
      "cross_segment_consistency_constraints": [
        { "constraint_id": "", "label": "", "nodes_involved": [], "rule": "", "violation_type": "", "violated": false }
      ]
    },
    "reward_decomposition": {     //   per-category reward heads
      "description": "",
      "heads": [
        { "head_id": "", "tracer_category": "", "node_count": 0, "pass": 0, "fail": 0,
          "raw_score": 0, "d_c_weighted_score": 0, "cascade_adjusted_penalty": 0,
          "rewrite_required": false, "constraint_violations": {} }
      ]
    },
    "stressor_analysis": {        //   trap types and model resistance
      "description": "",
      "stressor_map": [
        { "stressor_type": "", "definition": "", "constraint_violations": [],
          "poison_variants": [], "model_resistance_rate": "", "training_note": "" }
      ]
    },
    "rewrite_directives": {       //   targeted correction instructions
      "description": "",
      "policy": { "rewrite_scope": "", "cascade_rule": "", "consistency_rule": "" },
      "directives": [
        { "directive_id": "", "error_class": "", "training_priority": "",
          "stressor_type": "", "target_constraints": [], "cascade_edges_involved": [],
          "aggregate_d_c_weight": 0, "current_model_behavior": {}, "required_correction": {} }
      ]
    },
    "grpo_reward_vector": {       //   composite reward computation
      "description": "",
      "per_head_rewards": {
        "H1_quantitative_precision":           { "raw": 0, "cascade_adjusted": 0, "weight_in_composite": 0 },
        "H2_content_quality_domain_knowledge": { "raw": 0, "cascade_adjusted": 0, "weight_in_composite": 0 },
        "H3_distractor_resistance":            { "raw": 0, "cascade_adjusted": 0, "weight_in_composite": 0 },
        "H4_formula_selection_and_application": { "raw": 0, "cascade_adjusted": 0, "weight_in_composite": 0 },
        "H5_cross_check_and_consistency":      { "raw": 0, "cascade_adjusted": 0, "weight_in_composite": 0 },
        "H6_judgment_and_threshold_evaluation": { "raw": 0, "cascade_adjusted": 0, "weight_in_composite": 0 },
        "H7_communication_clarity":            { "raw": 0, "cascade_adjusted": 0, "weight_in_composite": 0 }
      },
      "composite_reward": 0,
      "composite_formula": "",
      "composite_after_rewrite_target": 0,
      "composite_after_rewrite_note": "",
      "training_data_output": { "format": "", "pairs_generated": 0, "pair_structure": "", "note": "" }
    },
    "rl_mechanisms": {            //   curriculum, density, noise, topology, data gen
      "description": "",
      "curriculum_dag":              { "mechanism": "", "principle": "", "implementation": "",
                                       "monotonicity_validation": [], "result": "" },
      "information_density_ranking": { "mechanism": "", "principle": "", "implementation": "",
                                       "directive_marginal_values": {}, "ranking_result": "", "key_insight": "" },
      "noise_floor_filtering":       { "mechanism": "", "principle": "", "confidence_interval": 0,
                                       "dpo_noise_floor": 0, "grpo_noise_floor": 0,
                                       "noise_floor_warnings": [], "result": "" },
      "topology_aware_grouping":     { "mechanism": "", "principle": "", "group_design": [],
                                       "superadditivity_tests": [], "result": "" },
      "training_data_generation":    { "mechanism": "", "outputs": {}, "efficiency_note": "", "generator_ref": "" }
    }
  }
}
```

---

## Services Required

| Service | Port | Used by | Purpose |
|---------|------|---------|---------|
| Go RAG fan-out | 8788 | Step 2 (`run_case_eval.py`) | HTTP fan-out for LLM batch dispatch (Anthropic, Gemini, Vertex AI, OpenRouter) |
| Retriever sidecar | 8790 | Step 1 (Pipeline internals) | LanceDB vector search for RAG retrieval during ground truth computation |

---

## Determinism Summary

```
  Step 0: Equation Selection (KG)
    search / list / select / merge            DET    User-driven + algorithmic topo-sort

  Step 1: Case Generation
    Phase 0: Pipeline.generate_case()         DET    Seed-deterministic: same seed + DKG = same GT
      DKGWorldSampler.sample()                DET      Seeded random — reproducible
      ChainStrategy.select()                  DET      Graph traversal from seed eq
      RangeFabricator.fabricate()             DET      Seeded ranges — reproducible
      compute_ground_truth()                  DET      Pure math execution
      TemplateExhibitGenerator.generate()     DET      Template-based, seeded noise
      DKGRubricCompiler.compile()             DET      Derived from GT + graph
      CompoundSequentialRenderer.render()     DET      Template rendering
    Phase 1: generate_case_prose()          NON-DET  LLM call (temperature=0.2)
    Phase 2: audit_case()                   NON-DET  LLM call (temperature=0.2)
    Phase 3: write_factory_folder()           DET    File I/O only

  Step 2: Case Evaluation
    Dispatch batch to LLMs                  NON-DET  Model responses vary per run
    Save responses                            DET    File I/O only
    Eval harness — 5 passes:
      Pass 1: FORMULA                         DET    Regex extract + numeric tolerance
      Pass 2: EXTRACTION                      DET    Keyword presence check
      Pass 3: CATEGORICAL                     DET    Keyword ratio counting
      Pass 4: LLM JUDGE                     NON-DET  LLM call (optional, skippable)
      Pass 5: STRUCTURAL                      DET    Pattern matching + counting
    Aggregate scores                          DET    Arithmetic aggregation
    Comparative analysis                      DET    Ranking + breakdown math

  Step 3: Package Assembly                    DET    Read files, hash, merge, write JSON
```

| Step | Sub-step | Deterministic? | Non-determinism source |
|------|----------|---------------|----------------------|
| 0 | Equation selection | Yes | -- |
| 1.0 | Ground truth computation | Yes | Seed-deterministic (same seed + DKG = identical output) |
| 1.1 | Prose generation | **No** | LLM call (Claude, temp=0.2) |
| 1.2 | Audit | **No** | LLM call (Claude, temp=0.2) |
| 1.3 | Write factory folder | Yes | -- |
| 2a | Dispatch to LLMs | **No** | Model responses (the evaluation target) |
| 2b.1 | Pass 1: FORMULA | Yes | Regex + tolerance comparison |
| 2b.2 | Pass 2: EXTRACTION | Yes | Keyword matching |
| 2b.3 | Pass 3: CATEGORICAL | Yes | Keyword ratio |
| 2b.4 | Pass 4: LLM JUDGE | **No** | LLM call (optional -- can skip with `--skip-llm-judge`) |
| 2b.5 | Pass 5: STRUCTURAL | Yes | Pattern matching |
| 2c | Score aggregation | Yes | -- |
| 3 | Package assembly | Yes | -- |

**Key insight:** The ground truth, rubric, and 4 of 5 evaluation passes are fully deterministic. Non-determinism enters only at LLM boundaries:
- Step 1 Phases 1-2: prose generation and audit (the creative authoring of the case)
- Step 2a: model-under-test responses (the thing being evaluated)
- Step 2b Pass 4: LLM judge (optional, covers ~10-15% of rubric items)

**~85-90% of the scoring signal is machine-verified** from pre-computed ground truth. This is by design -- the TRACER thesis is that formula-verified reward produces better training signal than LLM-judge-estimated reward.

---

## Scoring Formulas

**Overall percentage:**
```
overall_pct = n_pass / (n_pass + n_fail) x 100
```

**Weighted score (d_c_weighted_pct):**
```
weighted = sum(d_c_weight_i x verdict_i) / sum(d_c_weight_i) x 100
where verdict_i = 1 if PASS, 0 if FAIL (SKIP excluded)
```

**Formula matching (Pass 1):**
```
match = any(abs(extracted_n - expected) / max(abs(expected), 1e-10) < tolerance
            for extracted_n in all_numbers_in_response)
```

**Categorical coverage (Pass 3):**
```
keywords = [w for w in description.split() if len(w) > 4 and w not in stopwords]
ratio = count(k in response.lower() for k in keywords) / len(keywords)
PASS if ratio >= 0.5, WARN if >= 0.25, FAIL otherwise
```

---

## Complete File Inventory (stacks.json to full_evaluation_package.json)

Independent deep trace of every file consumed by the pipeline, ordered by execution step. Traced from source code, not from documentation or config files.

### Step 0 — Flatten stacks.json to seeds.json

| # | File | Type | Read/Write | Source |
|---|------|------|------------|--------|
| 1 | `stacks.json` | Input data | READ | Produced by KG pipeline (`orchestrate_knowledge_graph.py select + save_stacks`) |
| 2 | `seeds.json` | Derived data | WRITE | Flattened list with `eq:` prefix, consumed by Step 1 |

### Step 1 — Case Generation (`scripts/generate_rlvr_cases.py`)

**Scripts:**

| # | File | Type | Purpose |
|---|------|------|---------|
| 3 | `scripts/generate_rlvr_cases.py` | Script | Main entry point for case generation |
| 4 | `python/tracer_kb/rlvr/pipeline.py` | Module | Pipeline class — orchestrates GT computation |
| 5 | `python/tracer_kb/rlvr/graph.py` | Module | DKGGraph — loads and indexes the DKG |
| 6 | `python/tracer_kb/rlvr/world.py` | Module | DKGWorldSampler — samples world context |
| 7 | `python/tracer_kb/rlvr/slicer.py` | Module | ChainStrategy — walks FEEDS_INTO edges |
| 8 | `python/tracer_kb/rlvr/fabricator.py` | Module | RangeFabricator — generates numeric inputs |
| 9 | `python/tracer_kb/rlvr/feasibility.py` | Module | DKGFeasibilityCompiler — validates inputs |
| 10 | `python/tracer_kb/rlvr/ground_truth.py` | Module | compute_ground_truth — executes equations |
| 11 | `python/tracer_kb/rlvr/exhibit_gen.py` | Module | TemplateExhibitGenerator — builds exhibits |
| 12 | `python/tracer_kb/rlvr/rubric.py` | Module | DKGRubricCompiler — compiles rubric items |
| 13 | `python/tracer_kb/rlvr/renderer.py` | Module | CompoundSequentialRenderer — renders prompt |
| 14 | `python/tracer_kb/rlvr/executor.py` | Module | DKGExecutor — equation execution engine |

**Config files read at runtime:**

| # | File | Type | Read by |
|---|------|------|---------|
| 15 | `config/rlvr_tcgs_turnkey.md` | Config (markdown) | `load_config_files()` line 208 |
| 16 | `config/rlvr_agent_profile.md` | Config (markdown) | `load_config_files()` line 209 |
| 17 | `config/rlvr_rubric.toon` | Config (TCGS CSV) | `load_config_files()` line 210 |

**Data files read at runtime:**

| # | File | Type | Read by |
|---|------|------|---------|
| 18 | `data/graph/dkg_enriched.json` | DKG data (24 MB) | `DKGGraph.load()` via `Pipeline.__init__()` |
| 19 | `seeds.json` | Seed list | `main()` line 549 via `--seed-file` |

**Environment:**

| # | Variable / File | Type | Purpose |
|---|-----------------|------|---------|
| 20 | `.env` (optional) | Env file | `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY` for LLM calls in Phases 1-2 |
| 21 | `ANTHROPIC_API_KEY` | Env var | Required if using Anthropic for prose generation + audit |

**Outputs written (per case):**

| # | File | Type |
|---|------|------|
| 22 | `data/rlvr/factory/{case_id}/prompt.md` | Generated prompt |
| 23 | `data/rlvr/factory/{case_id}/ideal_response.md` | Gold standard response |
| 24 | `data/rlvr/factory/{case_id}/hidden_constraints.md` | Evaluator-only rules |
| 25 | `data/rlvr/factory/{case_id}/ground_truth.json` | Per-step GT values |
| 26 | `data/rlvr/factory/{case_id}/rubric.json` | Binary evaluation criteria |
| 27 | `data/rlvr/factory/{case_id}/case_metadata.json` | World, difficulty, stressors |
| 28 | `data/rlvr/factory/{case_id}/exhibits/exhibit_{a-f}.{json,txt}` | Structured data exhibits |

### Step 1b — Generate Model Response

**Files read:**

| # | File | Type | Read by |
|---|------|------|---------|
| 29 | `data/rlvr/factory/{case_id}/prompt.md` | Case prompt | Orchestrator reads and POSTs to Go fan-out |

**Service required:**

| # | Service | Port | Binary |
|---|---------|------|--------|
| 30 | Go fan-out | 8788 | `go/tracer_kb/cmd/dkg_rag/main.go` |

**Environment variables (at least one required by Go service):**

| # | Variable | Routes to |
|---|----------|-----------|
| 31 | `OPENROUTER_API_KEY` | OpenRouter (universal fallback) |
| 32 | `ANTHROPIC_API_KEY` | Anthropic API (claude models) |
| 33 | `GOOGLE_GEMINI_API_KEY` | Gemini AI Studio (google/* models) |
| 34 | `FIREWORKS_API_KEY` | Fireworks API (fireworks/* models) |

**Outputs written:**

| # | File | Type |
|---|------|------|
| 35 | `data/rlvr/factory/{case_id}/{model_slug}_{date}/model_response.md` | LLM response |
| 36 | `data/rlvr/factory/{case_id}/{model_slug}_{date}/run_meta.json` | Model, tokens, cost, timestamp |

### Step 2 — Case Evaluation (`scripts/rlvr_eval_harness.py`)

**Scripts:**

| # | File | Type | Purpose |
|---|------|------|---------|
| 37 | `scripts/rlvr_eval_harness.py` | Script | 5-pass deterministic evaluation harness |

**Files read:**

| # | File | Type | Read by |
|---|------|------|---------|
| 38 | `data/rlvr/factory/{case_id}/rubric.json` | Case data | Harness line 948 — all 5 passes |
| 39 | `data/rlvr/factory/{case_id}/ground_truth.json` | Case data | Harness line 949 — passes 2-5 |
| 40 | `data/rlvr/factory/{case_id}/prompt.md` | Case data | Harness line 951 — Pass 5 (structural) |
| 41 | `{run_dir}/model_response.md` | Run data | Harness `--response` arg — the text being scored |
| 42 | `.env` (optional) | Env file | Pass 4 LLM judge credentials |

**Environment (Pass 4 only, optional):**

| # | Variable | Purpose |
|---|----------|---------|
| 43 | `ANTHROPIC_API_KEY` | LLM judge (Pass 4) — skippable with `--skip-llm-judge` |

**Outputs written:**

| # | File | Type |
|---|------|------|
| 44 | `{run_dir}/eval_report.json` | Per-item verdicts + aggregated scores |
| 45 | `{run_dir}/eval_report.md` | Human-readable evaluation report |

### Step 3 — Package Assembly

**Files read from case directory (shared across runs):**

| # | File | Type | Purpose |
|---|------|------|---------|
| 46 | `data/rlvr/factory/{case_id}/prompt.md` | Content | Embedded in package, SHA256 hashed |
| 47 | `data/rlvr/factory/{case_id}/ideal_response.md` | Content | SFT pair, SHA256 hashed |
| 48 | `data/rlvr/factory/{case_id}/hidden_constraints.md` | Content | Evaluator-only rules |
| 49 | `data/rlvr/factory/{case_id}/ground_truth.json` | Data | Steps, poison_variants, execution_order |
| 50 | `data/rlvr/factory/{case_id}/rubric.json` | Data | Items with check_type, d_c_weight, categories |
| 51 | `data/rlvr/factory/{case_id}/case_metadata.json` | Data | Domains, trap_descriptions, difficulty |
| 52 | `data/rlvr/factory/{case_id}/validate_gt.py` (if exists) | Script | Read as text for SHA256 hash |
| 53 | `data/rlvr/factory/{case_id}/exhibits/` | Data | Exhibit files (read for embedding) |

**Files read from run directory (model-specific):**

| # | File | Type | Purpose |
|---|------|------|---------|
| 54 | `{run_dir}/model_response.md` | Content | Model response embedded in package |
| 55 | `{run_dir}/run_meta.json` | Metadata | Model name, tokens, cost for meta section |
| 56 | `{run_dir}/eval_report.json` | Report | Verdicts merged into rubric_items + scores |

**Template:**

| # | File | Type | Purpose |
|---|------|------|---------|
| 57 | `data/rlvr/case_tamplate/full_evaluation_package_tamplate.json` | Template | Output schema reference |

**Output written:**

| # | File | Type |
|---|------|------|
| 58 | `{run_dir}/full_evaluation_package.json` | Final deliverable |

### Summary: Unique Files Required

**Scripts (4):**
```
scripts/generate_rlvr_cases.py
scripts/rlvr_eval_harness.py
python/tracer_kb/rlvr/*.py  (11 modules)
go/tracer_kb/cmd/dkg_rag/main.go  (Go service binary)
```

**Config files (3):**
```
config/rlvr_tcgs_turnkey.md
config/rlvr_agent_profile.md
config/rlvr_rubric.toon
```

**Data files (2):**
```
stacks.json
data/graph/dkg_enriched.json
```

**Template (1):**
```
data/rlvr/case_tamplate/full_evaluation_package_tamplate.json
```

**Environment variables (up to 4):**
```
ANTHROPIC_API_KEY
OPENROUTER_API_KEY
GOOGLE_GEMINI_API_KEY
FIREWORKS_API_KEY
```

**Services (1):**
```
Go fan-out at port 8788
```

---

## Comparison: File Inventory vs config_evaluation.json

Independent audit comparing the file inventory above (produced by source-code tracing) against the orchestrator config file (`full_evaluation_process/config_evaluation.json`). The auditor has no prior preference for either artifact.

### Methodology

The config_evaluation.json was produced by an orchestrator designer. The file inventory was produced by an independent code tracer reading `generate_rlvr_cases.py`, `rlvr_eval_harness.py`, `assemble_fund_launch_package.py`, `pipeline.py`, and `dkg_rag/main.go` source code. This comparison checks: does the config reference all files the pipeline actually needs?

### What config_evaluation.json covers

| Config key | Value | Matches inventory? |
|------------|-------|---------------------|
| `stacks_file` | `stacks.json` | YES — inventory #1 |
| `factory_dir` | `data/rlvr/factory` | YES — inventory #22-28, 35-36, 38-41, 44-58 |
| `template_path` | `data/rlvr/case_tamplate/full_evaluation_package_tamplate.json` | YES — inventory #57 |
| `scripts.generate_cases` | `scripts/generate_rlvr_cases.py` | YES — inventory #3 |
| `scripts.eval_harness` | `scripts/rlvr_eval_harness.py` | YES — inventory #37 |
| `case_generation.dkg_path` | `data/graph/dkg_enriched.json` | YES — inventory #18 |
| `case_generation.config_dir` | `config` | YES — implies #15, #16, #17 (turnkey, agent_profile, rubric.toon) |
| `services.go_fanout.url` | `http://localhost:8788` | YES — inventory #30 |
| `services.retriever_sidecar` | port 8790 | PARTIAL — inventory does not list retriever as required (optional for Step 1) |

### What config_evaluation.json is MISSING

| Gap | What the inventory found | Impact |
|-----|--------------------------|--------|
| **No explicit config file paths** | Inventory #15-17: `config/rlvr_tcgs_turnkey.md`, `config/rlvr_agent_profile.md`, `config/rlvr_rubric.toon` are read by `generate_rlvr_cases.py` internally via `load_config_files(config_dir)`. The config only has `config_dir: "config"` — it does not name the 3 files. | LOW — the script finds them by convention (`config_dir` is sufficient). But if a file is renamed or missing, the config gives no hint which files are expected. |
| **No `.env` reference** | Inventory #20, #42: `.env` is read by both `generate_rlvr_cases.py` (line 125) and `rlvr_eval_harness.py` (line 155) for API keys. | LOW — `.env` loading is a code convention, not typically configured. But the config has no `api.required_env_vars` section to document which keys are needed per step. |
| **No environment variable documentation** | Inventory #31-34, #43: `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`, `GOOGLE_GEMINI_API_KEY`, `FIREWORKS_API_KEY` are required by the Go service and the LLM judge. | MEDIUM — the config has no `api` or `env_vars` section listing required credentials per step. A user following only the config would not know which API keys to set. |
| **No Python module paths** | Inventory #4-14: 11 Python modules in `python/tracer_kb/rlvr/` are imported by `generate_rlvr_cases.py`. | NONE — these are Python imports, not config concerns. Correctly omitted. |
| **No Go binary path** | Inventory #30: `go/tracer_kb/cmd/dkg_rag/main.go` must be running. | LOW — the config has the service URL; the user needs to know how to start it separately. A `start_command` field would help. |
| **No `validate_gt.py` reference** | Inventory #52: read by assembly for SHA256 hashing. | NONE — this is a per-case file discovered at runtime, not a config concern. |
| **No seeds.json output path** | Inventory #2: seeds.json is written as a sibling of stacks.json. | LOW — the path is derived from stacks_file, not independently configurable. Acceptable. |

### What config_evaluation.json has EXTRA (not in inventory)

| Extra field | Purpose | In inventory? |
|-------------|---------|---------------|
| `case_generation.n_per_seed` | Controls how many cases per seed | Not a file — it's a parameter. Correctly in config. |
| `case_generation.max_depth` | Controls chain depth | Not a file — parameter. Correct. |
| `case_generation.model` | LLM model for prose generation | Not a file — parameter. Correct. |
| `case_generation.max_workers` | Parallelism | Not a file — parameter. Correct. |
| `response_generation.*` | Model, provider, temperature, etc. | Not files — parameters. Correct. |
| `eval_harness_config.skip_llm_judge` | Skip Pass 4 | Not a file — flag. Correct. |
| `eval_harness_config.judge_model` | LLM for Pass 4 | Not a file — parameter. Correct. |
| `force_recompute.*` | Per-step skip overrides | Not files — flags. Correct. |
| `services.retriever_sidecar` | Port 8790 health URL | The inventory found this is optional for Step 1. Config includes it as a precaution — reasonable. |

### Verdict

**config_evaluation.json covers all critical file paths** required by the pipeline. The gaps are:

1. **Environment variables** (MEDIUM): No `api.required_env_vars` section documenting which API keys each step needs. Recommendation: add an `api` section matching the KG orchestrator's pattern.

2. **Config file names** (LOW): The 3 config files under `config/` are discovered by convention via `config_dir`. The config could list them explicitly for documentation, but this is not a functional gap.

3. **Go service start command** (LOW): The config has the URL but not the start command. Adding a `start_command` field under `services.go_fanout` would help operators.

**No files are missing that would cause a runtime failure.** The config correctly references all paths that the orchestrator needs to resolve. The gaps are documentation/discoverability improvements, not functional defects.
