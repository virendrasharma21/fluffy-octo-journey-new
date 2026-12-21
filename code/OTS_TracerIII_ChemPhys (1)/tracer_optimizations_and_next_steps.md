# Tracer III: Repository Analysis & Optimization Roadmap

## 1. System Understanding & Architecture

**Tracer III (TRACER KB)** is an RLVR (Reinforcement Learning with Verifiable Rewards) training data generator tailored for financial domain reasoning. It orchestrates a sophisticated computational pipeline designed to calculate deterministic "ground truth" using formula-verified financial procedures before any scenario is presented to a trained model or judge.

The architecture strictly separates:

- **Semantic Layer (Ontology):** Docs (`docs/knowledge-agent/`) outlining how financial primitives relate.
- **Executable Layer (Domain Knowledge Graph - DKG):** The core 9 node types deployed as graphs of dependencies. Python provides the Pydantic type safety, Go handles ingestion and enrichment APIs, and Rust handles computationally intensive sub-graph slicing and rapid JSON/MsgPack serialization.

**Multi-Language Allocation (Current):**

- **Go (`go/tracer_kb`):** Handles HTTP API routing, LLM fan-out rate-limiting (`dkg_rag` service on port 8788), multi-threaded ingestion, and Neo4j graph population.
- **Python (`python/tracer_iii`, `python/tracer_kb`):** Acts as the high-level orchestrator and structural modeler. It constructs DKG Pydantic schemas, manages the `pure_math_stack`, and hosts HTTP sidecars for SymPy analysis.
- **Rust (`rust/`):** Manages compute-heavy index builds (BM25), large graph transformations (`finance_graph_analyze`), and live snapshot extraction (`dkg_snapshot`) using low-level, high-speed memory boundaries.
- **JAX:** Currently integrated in the math orchestration registry, pending broader use for batched vectorized RLVR evaluation scoring.

---

## 2. What Has Already Been Built

1. **Ingestion & Ontology Models:** The structured definitions (Pydantic v2 schemas) for variables, equations, constraints, and domains.
2. **Go Fan-Out Ecosystem (`cmd/dkg_rag`):** Highly concurrently router processing embedding and generation calls across Anthropic, Gemini, Fireworks, OpenRouter, and local instances.
3. **Rust Analyzer & Tools:** Fast indexing binaries `rust/src/bin/bm25_rrf`, the `finance_graph_analyze` utility, and a `msgpack` optimized snapshot extractor for visualization.
4. **Enrichment Tooling Pipeline:** An 8-pass structure mapping constraints and variable metadata using LLMs and Lancedb RAG matching (`scripts/dkg_enrich.py`).
5. **Typescript Graph Viewer:** Front-end interactive visualizer.
6. **High-Concurrency LLM Routing:** All 8 Python enrichment passes have been refactored into a batched L1 fan-out architecture using the Go `dkg_rag` service, collapsing ~1100s iteration bounds down to ~20s processing footprints.
7. **Pydantic Hardening & Multi-Variant RAG:** The pipeline integrates automated `pydantic` json-parsing and validation layers to defend the DKG state, supported by parallelized Multi-Variant RAG queries resolved instantly via Go's goroutines.

---

## 3. Short-Term Next Steps

As dictated by the `CLAUDE.md` framework and existing scaffolding, the immediate build and rollout priorities shift towards the Executable Core:

### A. Procedural Logic & Executable RLVR Layer

1. **Scaffold KB Layers:** Establish `kb/layers/terms.py`, `blocks.py`, `equations.py`, and `procedures.py`.
2. **Execution Math Engine Verification:** Implement formula safety layers resolving input bounds iteratively using NumPy/SymPy and `pure_math_stack`.
3. **Graph Generation Pipeline:** Connect procedurally parsed inputs into the `ConstraintGraphBuilder`.

### B. Integrating the JAX Vectorized Engine

1. **Reward Formulation:** Hook the JAX `jnp.where` evaluation logic against the graph to create a trace-friendly, non-branching reward computation capable of GPU/TPU execution.
2. **Dynamic Range Solvers:** Deploy `jax.vmap` scaling to synthesize batched numeric edge cases concurrently.

---

## 4. Specific Optimizations for Speed & Accuracy

To meet production-grade generation speeds over a 10K+ node constraint graph matrix, the pipeline requires tight capability bounding across its language stack:

### 🚀 Python (Accuracy & Safety Bounds)

- **Bottleneck Resolution:** Python’s GIL creates significant friction during LLM I/O wait sequences. Offload all REST/JSON processing and LLM queue backpressure directly to Go. Python should exclusively dispatch batch futures.
- **Schema Validation:** Use `pydantic` heavily with `model_validator(mode='after')` to freeze AST representations before executing any dynamic financial function maps (`validation/formula_safety.py`).
- **Scipy constraints:** Move bounds checking onto Scipy/SymPy when constructing RLVR ground-truth boundary ranges.

### 🚀 Go (Concurrency & I/O Speed)

- **High-Concurrency Sockets:** Use Go `goroutines` and memory-managed buffered `channels` within `dkg_rag` to handle concurrent LLM requests to the Vertex and OpenRouter APIs. This creates non-blocking data fetching.
- **Rate-Limit Enforcement:** Build a strict, channel-based token bucket in `dkg_rag` to prevent rate-limit failures and ensure 99.9% uptime on enrichment.
- **Zero-Copy RAG Returns:** When streaming query matches from LanceDB / Vector clusters, pass byte-pointers to limit memory allocations.

### 🚀 Rust (Data Processing Bandwidth)

- **Graph Slicing & Serialization (Rayon):** Use Rust `rayon` to perform multi-threaded PageRank, Eigenvector, and Katz centrality processing when calculating topological constraints.
- **Memory Boundaries:** During the UI snapshot routines (`dkg_snapshot.rs`), leverage the `serde_json` to `rmpv`/`msgpack` bridges to build dense binaries that reduce I/O cost when shipped over WebSockets to the Typescript frontend.
- **Borrow-Checker Purity:** Apply no-copy lifetimes (`&str`) to parse the 50MB+ input IR graph configurations.

### 🚀 JAX (Batched RLVR Math Evaluations)

- **Vectorized Ground-Truth Solvers:** When the pipeline advances to fabricating numeric edge-cases, single-thread Python limits out. Use `jax.vmap` to solve boundary constraint formulas dynamically across massive arrays of test values simultaneously.
- **Reward Modeling (Differentiability):** Map the constraint scoring components into JAX `jnp.where` arrays to provide trace-friendly, non-branching reward computation capable of executing at extreme speed on accelerator hardware (GPU/TPU) when compiling final RLVR policy data.
