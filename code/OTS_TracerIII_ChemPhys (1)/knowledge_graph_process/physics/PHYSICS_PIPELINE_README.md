# Physics Knowledge-Graph Pipeline (no-books fork)

Physics twin of the finance KG pipeline (`orchestrate_knowledge_graph.py`), built per
`plan_to_adapt_to_physics2.md`. Produces an eval-compatible **`data/graph/dkg_enriched_physics.json`**
from `data/File/physics_functions_01-06-2026.py` (3127 `@enforce_units` functions). **No books**:
enrichment grounds in each function's own docstring + code + SI units.

The finance pipeline is **byte-for-byte intact** (parallel packages/files; `git status` clean on
finance dirs). The one deliberate finance survivor is the JSON key `economic_type`, which now holds
a physics **`quantity_kind`** value (documented alias).

## Turnkey re-run (after editing the functions file)

Add/edit functions in `data/File/physics_functions_01-06-2026.py`, then run **one command**:

```
# (optional) export keys in your shell for the LLM/embedding phases — do NOT put them in a
# committed file; this repo auto-commits. .env is read by the Go enrich if present (gitignore it).
$env:ANTHROPIC_API_KEY = "..."     # PowerShell; enables Phase D (LLM enrichment, costs $)
$env:OPENROUTER_API_KEY = "..."    # enables Phase C embeddings + Phase E ghost (optional)

python tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py build
```

`build` runs F0 → F(basic) → C → D → F(enriched) → [E off] → G → H → **I**, where Phase I assembles the terminal artifacts:
`build_graph_export` → `build_variable_graph` → **decompose → `data/graph/dkg_enriched_physics.json`** → **ghost → `data/ghost_enrichment_physics/ghost_nodes.json`** (NEVER_STATED nodes, deterministic, no books/LLM) → **HTML viewer → `knowledge_graph_process/output_physics/dkg_viewer.html`**.

**Visualize the DKG (self-contained HTML):** open `knowledge_graph_process/output_physics/dkg_viewer.html` in any browser (no server — d3 canvas force-graph; nodes = equations colored by domain; FEEDS_INTO edges by default with PROBLEM_GROUP/SHARED_INPUT toggles; search, domain filters, click-for-details). Regenerate standalone with `python scripts/build_dkg_viewer_html.py`.

**Interactive viewer (the npm/Vite force-graph, run the same way as finance):** `graph-viewer-physics/` is a parallel twin of `graph-viewer/` — physics-named data, no finance references, its own port. Start it exactly like the finance viewer:

```
python tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py serve
```

→ Vite dev server on **http://localhost:5180/** (finance viewer stays on 5179, so both can run at once). It fetches `physics_graph_ir.json`, `constraint_graph_ir_physics.json`, and `tracer_kb_variable_graph_physics.json` from `graph-viewer-physics/public/` — Phase I copies them there on every `build`. `node_modules` is gitignored; the first `serve` runs `npm install` automatically.

- **No keys?** Still works — the deterministic core (F0/F/G/I/decompose) produces a valid DKG
  (units/formula/edges/quantity_kind/requires_data_file); the LLM fields (is_not/valid_range/
  canonical/implicit_constraints) are simply absent until you run D with a key.
- **Phase D is checkpoint-resumable** (`data/physics_enrichment/checkpoints`): re-running skips
  already-enriched batches. ⚠️ Functions added to an *existing* domain/subdomain layer land in a
  batch whose `batch_id` may already be checkpointed → that batch is **skipped** (the new function
  won't be enriched). To re-enrich, delete the affected checkpoint file(s) (or the whole dir for a
  full re-enrich). Functions in *new* layers are picked up automatically.
- **Phase H (Rust)** is best-effort and currently won't compile here (linker); the DKG omits
  `d_c_score`/centrality until it's built. **Phase C** needs `build_vector_store_physics.py` (not yet
  forked) + OPENROUTER. Both are non-fatal — `build` continues and still writes the DKG.
- Single phase: `python … build --phase I` (re-decompose only), `--phase F` (re-parse only), etc.

## Pipeline (phases F0 → F → C → D → G → H → I)

| Phase | What | Command (run from repo root unless noted) | Needs |
|---|---|---|---|
| **F0** | Units/dim/quantity_kind sidecar | `python scripts/extract_unit_metadata.py --py data/File/physics_functions_01-06-2026.py --output data/physics/unit_metadata.json` | — |
| F0b | Symmetry/coord/frame overlay (labeled, not formula-verified) | `python scripts/build_symmetry_coordinate_tags.py --py … --units … --output data/physics/symmetry_frame_metadata.json` | — |
| **F** | Go parser → IR | `cd go && go run ./tracer_kb/cmd/physicsgraph -py ../data/File/physics_functions_01-06-2026.py -units ../data/physics/unit_metadata.json -out ../data/graph/physics_graph_ir.json` | Go |
| **C** | Function-only vector store (similarity/clustering) | `build_vector_store_physics.py` *(not yet forked)* | OPENROUTER |
| **D** | De-RAG'd LLM enrichment (is_not/valid_range/canonical/quantity_kind) | build `go build -o bin/physics_enrich.exe ./tracer_kb/cmd/physics_enrich` then run with `ANTHROPIC_API_KEY` inline: `bin/physics_enrich.exe --ir data/graph/physics_graph_ir.json --units data/physics/unit_metadata.json --output variable_enrichment_physics.json --no-rag --domain physics --batch-size 6 --max-tokens 32000 --model claude-opus-4-8 --concurrency 6` | ANTHROPIC |
| **G** | Constraint graph (Go, reused) | `cd go && go run ./tracer_kb/cmd/constraint_graph --ir ../data/graph/physics_graph_ir.json --enrichment ../variable_enrichment_physics.json --output ../data/graph/constraint_graph_ir_physics.json` | Go |
| **H** | Rust centrality/d_c_score | `cargo run --release --bin physics_graph_analyze -- data/graph/physics_graph_ir.json variable_enrichment_physics.json data/graph/physics_graph_analyzed.json` | **working MSVC linker** (see blockers) |
| **I** | DKG decompose (IR → dkg_enriched_physics.json) | `python scripts/decompose_and_enrich_physics.py --ir data/graph/physics_graph_ir.json --enrichment variable_enrichment_physics.json --symmetry data/physics/symmetry_frame_metadata.json --output data/graph/dkg_enriched_physics.json` | — |

`decompose_and_enrich_physics.py` reads the **IR directly** (deterministic variable universe keyed on
`param_key`+`quantity_kind`); the LLM enrichment + symmetry overlay are merged when present. The DKG is
valid **without** D (deterministic-only: units/formula/edges/quantity_kind), and D adds the negative-space.

Orchestrator: `tracer_process/knowledge_graph/orchestrate_knowledge_graph_physics.py`
(+ `config_knowledge_graph_physics.json`). `python … status` / `… build`.

## Ground-truth execution (eval side)
`python/tracer_kb/rlvr/physics_eval_bridge.py` — `PhysicsExecutor` calls the **real** corpus function
(trusted code) so every name resolves (numpy/scipy/sympy/constants/helpers), handling vector/tuple/dict/
complex returns; `physics_range(quantity_kind)` gives physical fabrication ranges (no finance 0.001 floor).
Wire the eval Pipeline to select `PhysicsExecutor` when the DKG is physics.

## ⚠️ Environment blockers observed
1. **API keys** must be passed **inline** to the subprocess env (`ANTHROPIC_API_KEY=… cmd`) — **never write
   them to a file**; this repo **auto-commits**, which would leak them.
2. **Rust/MSVC linker** is broken in the bash/PowerShell shells here (`link.exe` "extra operand": GNU
   coreutils `link` shadows MSVC). Phase H won't compile until fixed (VS dev shell + `cargo clean`). The
   `physics_graph_analyze` bin is written + registered in `Cargo.toml`, ready to compile.

## Remaining
- M2: `build_graph_export_physics.py` + `build_variable_graph_physics.py` (viewer/canonical chain; the
  IR-direct decompose makes them non-critical for the DKG); compile Phase-H Rust.
- M3: ghost passes (need D output + OPENROUTER) + viewer (`export_constraint_graph_viewer_physics.py`, `types.ts`).
- Phase C: `build_vector_store_physics.py` (OPENROUTER).
- Full de-fin gate + a physics case end-to-end through `orchestrate_evaluation`.
