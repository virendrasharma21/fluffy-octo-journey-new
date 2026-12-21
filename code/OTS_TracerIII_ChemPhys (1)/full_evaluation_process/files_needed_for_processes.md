# Scripts Required by Each Process

Generated: 2026-04-29

Total scripts in `scripts/`: **79 .py files**

---

## 1. Knowledge Graph Process

Orchestrated by `knowledge_graph_process/orchestrate_knowledge_graph.py`
Config: `knowledge_graph_process/config_knowledge_graph.json`

### Directly referenced in config (16 scripts)

| Script | Phase | Role |
|--------|-------|------|
| `extract_documents.py` | A | PDF extraction via Gemini 2.5 Flash + PyMuPDF fallback |
| `build_rag.py` | B | God-Tier RAG: tiered extraction, chunking, Qwen3 embedding |
| `build_vector_store.py` | C | Populate LanceDB with 8 tables (chunks, functions, variables, etc.) |
| `embed_queries.py` | D | Derive + embed query batches from finance_graph_ir.json |
| `enrich_cases_with_rag.py` | D | Enrich RLVR test cases with RAG-sourced definitions and citations |
| `retriever_sidecar.py` | D, E | FastAPI sidecar wrapping LanceDB vector search + BM25 + Cohere rerank |
| `ghost_protocol.py` | E | Ghost Protocol super-orchestrator (passes 1-6) |
| `ghost_pass1_term_distinction.py` | E | Pass 1: TERM_DISTINCTION ghost nodes from parameter name collisions |
| `ghost_pass2_regimes.py` | E | Pass 2: BRANCH_CONDITION ghost nodes from if/elif extraction |
| `ghost_pass3_concepts.py` | E | Pass 3: GHOST_CONCEPT nodes from textbook passages missing from corpus |
| `ghost_pass4_constraints.py` | E | Pass 4: CONSTRAINT nodes via embedding clustering + LLM |
| `ghost_pass5_traps.py` | E | Pass 5: CONFUSION_TRAP nodes from is_not parameter fields |
| `ghost_merge.py` | E | Merge all five ghost pass outputs into ghost_nodes.json |
| `build_graph_export.py` | I | Build tracer_kb_graph_full.json unified export |
| `build_variable_graph.py` | I | Build variable-centric graph JSON |
| `export_constraint_graph_viewer.py` | I | Export constraint graph to graph-viewer format |

### Indirectly required (4 scripts)

| Script | Dependency | Role |
|--------|-----------|------|
| `rasterize_pdf.py` | Phase A (Go subprocess) | Batch rasterize PDF pages to base64 JPEG for Go OCR |
| `provenance.py` | Imported by enrichment passes | Shared provenance tracking with SHA256 |
| `verify_shadow.py` | Imported by enrichment scripts | Closed-loop verification: grounding re-score, cross-validation |
| `pipeline_gate.py` | Ghost Protocol orchestration | Pipeline manifest reader, dependency enforcement |

### KG Total: 20 scripts

---

## 2. Full Evaluation Package Process

Orchestrated by `full_evaluation_process/orchestrate_evaluation.py`
Config: `full_evaluation_process/config_evaluation.json`

### Directly referenced in config (5 scripts)

| Script | Step | Role |
|--------|------|------|
| `decompose_and_enrich.py` | DKG | Decompose tracer_kb_graph_full.json into DKG-spec Variables & Equations |
| `dkg_enrich.py` | DKG | DKG enrichment loop (passes 1-8) via Go fan-out service |
| `generate_rlvr_cases.py` | 1 | RLVR Case Generation System (RCGS): factory cases from DKG chain seeds |
| `run_case_eval.py` | 2 | Multi-model case evaluation runner via Go fan-out |
| `rlvr_eval_harness.py` | 2 | 5-pass multi-tier scorer: formula, extraction, categorical, LLM judge, structural |

### Service dependency (1 script)

| Script | Step | Role |
|--------|------|------|
| `retriever_sidecar.py` | 1, DKG | FastAPI sidecar (shared with KG process) |

### Indirectly required / alternative entry points (5 scripts)

| Script | Relationship | Role |
|--------|-------------|------|
| `dkg_pass0.py` | DKG (optional pass 0) | Pass-0 extract matcher via Qwen3 embeddings |
| `dkg_decompose.py` | DKG (utility) | Variable decomposition CLI, rebuild decomposition_depth |
| `generate_cases.py` | Step 1 (alternative) | Generic RLVR case generator (single/chain/scored strategies) |
| `run_case_factory.py` | Step 1 (alternative) | Multi-agent case factory: Architect, Executor, Documentarian, Examiner, Writer, Auditor |
| `enrich_test_vectors.py` | DKG (enrichment) | Populate cross_validation.test_vectors for DKG equations |

### Eval Total: 11 scripts

---

## 3. Shared Between Both Processes

| Script | KG Usage | Eval Usage |
|--------|----------|------------|
| `retriever_sidecar.py` | Phases D, E (vector search) | Step DKG (enrichment service) |
| `verify_cases.py` | QA (graph invariants) | QA (cross-language verification) |
| `verify_shadow.py` | Imported by enrichment | Imported by enrichment |
| `provenance.py` | Imported by ghost passes | Imported by enrichment passes |

### Shared Total: 4 scripts

---

## 4. Standalone / Development / Research (15 scripts)

Not wired into either orchestrator, used independently.

| Script | Purpose |
|--------|---------|
| `query_rag.py` | God-Tier RAG CLI: search, IRCoT multi-hop, REPL |
| `rag_server.py` | Tracer III RAG API Server (/search, /search/batch, etc.) |
| `update_rag.py` | Incrementally add new PDFs to RAG pipeline |
| `build_lancedb.py` | LanceDB table builder (standalone) |
| `dkg_pass0_bench.py` | A/B benchmark for pass-0 similarity backends |
| `dkg_enrich_prototype.py` | Minimal Pass-2 enrichment prototype |
| `extract.py` | Parse financial_functions.py into corpus_extracted.json |
| `export_snapshot.py` | Export LanceDB tables to JSON snapshots |
| `regulatory_subgraph.py` | 5-stage polyglot pipeline for jurisdictional constraint subgraph |
| `source_intelligence.py` | Phase D source intelligence: deep reader, equation discovery |
| `node_rag_ontology_tags.py` | 3-stage ontology tag pipeline: harvest, embed-filter, LLM-classify |
| `enrich_cases_llm_batch.py` | LLM batch enrichment via Go fan-out |
| `enrich_cases_multimodel.py` | Multi-model enrichment via OpenRouter |
| `enrich_eval_mistake_explanations.py` | Enrich failed rubric items with explanations |
| `verify_all.py` | Batch verification against LanceDB grounding scores |

---

## 5. Case-Specific Scripts (23 scripts)

See `full_evaluation_process/files_case_specific.md` for detailed case mapping.

---

## 6. Unaccounted (2 scripts)

| Script | Purpose |
|--------|---------|
| `openrouter_utils.py` | Shared async OpenRouter client, imported by distractor/enrichment scripts |
| `add_capabilities_taxonomy.py` | Add TRACER Capabilities Taxonomy to corporate finance package |

---

## Summary

| Category | Count |
|----------|-------|
| Knowledge Graph Process only | 16 (config) + 4 (indirect) = **20** |
| Full Evaluation Process only | 5 (config) + 1 (service) + 5 (indirect) = **11** |
| Shared | **4** |
| Case-specific | **23** |
| Standalone / Dev / Research | **15** |
| Utility (imported only) | **2** |
| **Total** | **79** (4 counted twice as shared) |