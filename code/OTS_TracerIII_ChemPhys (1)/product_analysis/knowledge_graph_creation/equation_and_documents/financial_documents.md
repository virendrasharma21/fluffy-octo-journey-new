# Functions That Analyze the RAG Source Documents

> **Source:** `s3://tracer-iii/data/rag_checkpoints/` (16 financial textbooks, 1.81 GB)
>
> **Date:** 2026-04-20
>
> **Method:** Independent trace through all pipeline source code, cross-referenced against `graph_pipeline_report_combined.md`

---

## Executive Summary

The 16 financial textbook PDFs from S3 are processed by **80 functions across 4 pipeline phases** and 4 programming languages (Python, Go, Rust, TypeScript).

**Pipeline flow:**

```
S3 RAG checkpoints (16 textbooks, 1.81 GB)
    |
    v
Phase B (Python) --- 9 functions --- OCR extract, chunk, embed
    |
    v
rag_index.json (~200 MB, chunks with 4096-dim embeddings)
    |
    v
Phase C (Python+Rust+Go) --- 46 functions --- LanceDB, BM25, hybrid search,
    |                                          RAPTOR summaries, propositions,
    |                                          IRCoT, sidecar, Go fan-out
    |
    v
RAG retrieval infrastructure (ports 8788, 8790)
    |
    +-------> Phase D (Go+Python) --- 15 functions --- RAG grounds equation enrichment
    |
    +-------> Phase E (Python) --- 10 functions --- RAG grounds ghost protocol passes
```

**Determinism split:**

| Phase | Functions | Deterministic | Non-Deterministic |
|-------|-----------|---------------|-------------------|
| B: Document Extraction & Index | 9 | 3 | 6 (Gemini OCR + embedding API) |
| C: Vector Store & Retrieval | 46 | 12 | 34 (embedding + LLM + rerank APIs) |
| D: Enrichment (RAG consumer) | 15 | 8 | 7 (RAG retrieval + LLM calls) |
| E: Ghost Protocol (RAG consumer) | 10 | 2 | 8 (RAG retrieval + LLM calls) |
| **Total** | **80** | **25 (31%)** | **55 (69%)** |

**Key insight:** Unlike the financial equations path (94% deterministic), the RAG document path is 69% non-deterministic because every stage involves either LLM vision extraction, embedding API calls, or neural reranking. The only fully deterministic operations are chunking, BM25 lexical search, RRF fusion, and post-retrieval text formatting.

**What each phase produces from the documents:**

- **Phase B** produces `rag_index.json` (~200 MB) -- ~200K hierarchical parent-child text chunks from 16 textbooks, each with a 4096-dim Qwen3 embedding vector, source citation, page numbers, and chunk_type classification.
- **Phase C** produces the live retrieval infrastructure: LanceDB `chunks` table (~200K rows), BM25 lexical index, RAPTOR hierarchical summaries (2 levels), atomic propositions, and the HTTP search services at ports 8788/8790.
- **Phase D** consumes RAG to ground equation enrichment: textbook passages are retrieved per equation/variable and included in LLM prompts as authoritative context.
- **Phase E** consumes RAG for ghost protocol: grounding scores, textbook gap analysis, term disambiguation, and panel content generation all query the RAG infrastructure.

---

## Phase B -- Document Extraction & RAG Index (9 functions)

Extracts text from textbook PDFs, chunks it, and embeds it into the RAG index.

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 1 | scripts/extract_documents.py | `classify_block` | Classifies an extracted page block as formula/table/definition/text using regex + symbol density | YES |
| 2 | scripts/extract_documents.py | `_formula_density` | Computes ratio of mathematical Unicode symbols in a page block's text | YES |
| 3 | scripts/extract_documents.py | `_gemini_extract_page` | Sends one rasterized PDF page image to Gemini 2.5 Flash vision via OpenRouter, receives OCR-extracted markdown text, classifies the block | NO |
| 4 | scripts/extract_documents.py | `_process_pdf_gemini` | Rasterizes every page of a textbook PDF at 150 DPI via PyMuPDF, fans out up to 20 concurrent Gemini OCR calls | NO |
| 5 | scripts/extract_documents.py | `_process_pdf_pymupdf` | Fallback: extracts text from each PDF page via PyMuPDF get_text and classifies each block | YES |
| 6 | scripts/extract_documents.py | `process_pdf` | Public entry: routes to Gemini extraction or PyMuPDF fallback based on API key | PARTIAL |
| 7 | python/tracer_kb/retrieval/chunker.py | `Chunker.chunk_document` | Takes extracted page blocks, produces hierarchical parent-child chunks (parent=1024 tokens, child=256 tokens, 20-token overlap), builds SHA256 chunk IDs, assigns pages and metadata | YES |
| 8 | scripts/build_rag.py | `_embed_batch_async` | Embeds a batch of up to 32 document chunk texts via Qwen3-8B on OpenRouter with document instruction prefix | NO |
| 9 | scripts/build_rag.py | `main_async` | Orchestrates full RAG index build: iterates all PDFs, extracts blocks, chunks, embeds in batches of 32, per-PDF checkpointing, writes final rag_index.json | NO |

---

## Phase C -- Vector Store & Retrieval Infrastructure (46 functions)

Builds the search infrastructure and serves queries against the document chunks.

### LanceDB / Arrow Table Building

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 10 | scripts/build_vector_store.py | `build_chunks` | Reads rag_index.json, loads all chunk records with pre-computed embeddings into LanceDB `chunks` table (~200K rows) | YES |
| 11 | scripts/build_vector_store.py | `build_functions` | Reads IR, embeds function descriptions via Qwen3-8B, writes `functions` LanceDB table (enables RAG queries against functions) | NO |
| 12 | scripts/build_vector_store.py | `build_variables` | Reads enrichment, embeds variable candidates via Qwen3-8B, writes `variables` LanceDB table | NO |
| 13 | scripts/build_vector_store.py | `build_params` | Extracts 2325 param records, embeds descriptions via Qwen3-8B, writes `params` LanceDB table | NO |
| 14 | scripts/build_vector_store.py | `build_empty_tables` | Creates empty LanceDB tables (ghost_nodes, citations, panel_content, etc.) with schemas for later RAG-derived data | YES |
| 15 | rust/src/bin/build_lancedb.rs | `load_chunks` | Parses rag_index.json into Rust Vec of chunks | YES |
| 16 | rust/src/bin/build_lancedb.rs | `write_chunks_ipc` | Converts RAG chunks to Arrow RecordBatch with pre-computed embeddings, writes chunks.arrow IPC | YES |
| 17 | rust/src/bin/build_lancedb.rs | `write_bm25_cache` | Extracts text corpus and chunk_ids from RAG chunks, writes bm25_index.json for BM25 lexical index | YES |
| 18 | rust/src/bin/build_lancedb.rs | `write_functions_ipc` | Reads equations from IR, optionally embeds via OpenRouter, writes functions.arrow for function search | PARTIAL |

### BM25 Lexical Search

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 19 | python/tracer_kb/retrieval/bm25.py | `BM25Index._load_index` | Loads BM25 corpus (chunk texts + IDs) from bm25_index.json or pickle, builds Rust tracer_bm25 or Python BM25Okapi index over document chunks | YES |
| 20 | python/tracer_kb/retrieval/bm25.py | `BM25Index.build_index` | Builds BM25 index directly from chunk dicts, tokenizes by whitespace, persists to pickle | YES |
| 21 | python/tracer_kb/retrieval/bm25.py | `BM25Index.search` | BM25 lexical search over document chunk corpus, returns ranked (chunk_id, score) tuples | YES |

### Core Retrieval Engine

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 22 | python/tracer_kb/retrieval/retriever.py | `Retriever.__init__` | Opens LanceDB (chunks/functions tables), initializes BM25Index, loads IR into NetworkX for graph search | YES |
| 23 | python/tracer_kb/retrieval/retriever.py | `Retriever._embed` | Embeds a query text via Qwen3-8B on OpenRouter for vector search against RAG chunks | NO |
| 24 | python/tracer_kb/retrieval/retriever.py | `Retriever.search_chunks` | Vector-searches LanceDB chunks table using cosine distance, returns ChunkHit objects with text, citations, pages | NO |
| 25 | python/tracer_kb/retrieval/retriever.py | `Retriever.search_propositions` | Vector-searches LanceDB propositions table (atomic claims extracted from RAG chunks) | NO |
| 26 | python/tracer_kb/retrieval/retriever.py | `Retriever.search_raptor` | Vector-searches LanceDB raptor_nodes table (hierarchical summaries from RAG chunks) | NO |
| 27 | python/tracer_kb/retrieval/retriever.py | `Retriever.search_functions` | Vector-searches LanceDB functions table | NO |
| 28 | python/tracer_kb/retrieval/retriever.py | `Retriever.hybrid_search` | Combines vector search (search_chunks) with BM25 lexical search via RRF fusion (0.7 vector + 0.3 BM25) | NO |
| 29 | python/tracer_kb/retrieval/retriever.py | `Retriever.graph_search` | GraphRAG: finds top-5 functions by vector search, expands N hops in NetworkX, runs hybrid_search on expanded set | NO |
| 30 | python/tracer_kb/retrieval/retriever.py | `Retriever.rerank` | Neural reranking of retrieved RAG chunk hits via Cohere Rerank 4 Pro on OpenRouter | NO |
| 31 | python/tracer_kb/retrieval/retriever.py | `Retriever.corrective_search` | Multi-stage corrective retrieval: normalize, hybrid_search, confidence check, CoT rewrite if needed, re-search, rerank | NO |
| 32 | python/tracer_kb/retrieval/retriever.py | `Retriever.multi_query_search` | Decomposes query into sub-questions, fans out hybrid_search per sub-question, merges and reranks | NO |
| 33 | python/tracer_kb/retrieval/retriever.py | `rrf_merge` | RRF fusion of multiple ChunkHit lists; delegates to Rust tracer_bm25.rrf_merge when compiled, else pure-Python | YES |

### Query Processing

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 34 | python/tracer_kb/retrieval/query_processor.py | `QueryProcessor.normalize` | Expands 200+ financial acronyms (IRR, WACC, DSCR), lowercases, strips filler for RAG queries | YES |
| 35 | python/tracer_kb/retrieval/query_processor.py | `QueryProcessor.analyze` | Calls Gemini to extract structured intent (main_query, keywords, filters) from a RAG query | NO |
| 36 | python/tracer_kb/retrieval/query_processor.py | `QueryProcessor.q2e` | Q2E: generates related keywords/synonyms for a RAG query via Gemini | NO |
| 37 | python/tracer_kb/retrieval/query_processor.py | `QueryProcessor.cot_rewrite` | Chain-of-Thought query rewriting via Gemini for better RAG retrieval | NO |
| 38 | python/tracer_kb/retrieval/query_processor.py | `QueryProcessor.q2d` | HyDE: generates a hypothetical textbook passage via Gemini, used as pseudo-document for retrieval | NO |
| 39 | python/tracer_kb/retrieval/query_processor.py | `QueryProcessor.decompose` | Decomposes a complex financial query into 2-4 sub-questions for parallel RAG retrieval | NO |
| 40 | python/tracer_kb/retrieval/query_processor.py | `QueryProcessor.preprocess` | Master dispatcher: orchestrates normalize, CoT, Q2E, HyDE, decompose into a QueryResult | PARTIAL |

### RAPTOR Hierarchical Summaries

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 41 | python/tracer_kb/retrieval/raptor.py | `Raptor._summarize_cluster` | Calls Gemini 2.5 Flash to produce ~200-word summary of a cluster of RAG document chunks | NO |
| 42 | python/tracer_kb/retrieval/raptor.py | `Raptor.build_raptor_index` | Builds 2-level RAPTOR index: loads Level 0 chunks, runs UMAP+HDBSCAN clustering, summarizes clusters (Level 1), groups by source PDF and summarizes again (Level 2), embeds all, writes raptor_nodes table | NO |

### Atomic Propositions

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 43 | python/tracer_kb/retrieval/propositions.py | `PropositionExtractor._extract_propositions_from_text` | Calls Gemini to break one RAG chunk into atomic factual propositions (1-3 sentence verifiable claims) | NO |
| 44 | python/tracer_kb/retrieval/propositions.py | `PropositionExtractor.build_propositions_table` | Loads all RAG chunks from LanceDB, extracts propositions from each via Gemini, embeds all, writes propositions table | NO |

### IRCoT Multi-Hop Search

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 45 | python/tracer_kb/retrieval/ircot.py | `IRCoTAgent.run` | Interleaved Retrieval + CoT: generates reasoning step-by-step via Gemini; on [RETRIEVE: query] tags, issues hybrid_search against RAG chunks, injects passages as context, iterates up to 6 times | NO |

### HTTP Services

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 46 | scripts/retriever_sidecar.py | `retrieve` | POST /retrieve endpoint: dispatches to hybrid_search (tier B) or graph_search (tier C) over RAG chunks, optionally reranks | NO |
| 47 | scripts/retriever_sidecar.py | `embed` | POST /embed endpoint: batch-embeds texts via EmbedClient for downstream RAG use | NO |
| 48 | python/tracer_kb/enrichment/embed_client.py | `EmbedClient.embed_batch` | Embeds texts with instruction prefix via Qwen3-8B on OpenRouter in batches of 32, tracks cost | NO |
| 49 | python/tracer_kb/enrichment/embed_client.py | `EmbedClient.embed_one` | Single-text convenience wrapper around embed_batch | NO |
| 50 | python/tracer_kb/enrichment/rag_client.py | `RagClient.retrieve` | HTTP client that POSTs to sidecar at localhost:8790/retrieve to search RAG chunks, returns RagHit objects | NO |
| 51 | python/tracer_kb/enrichment/rag_client.py | `RagClient.format_context` | Formats retrieved RAG hits into compact context block for LLM prompts | YES |
| 52 | go/tracer_kb/cmd/dkg_rag/main.go | `(Service).callSidecarRetrieve` | Proxies a single RAG retrieval request to the Python sidecar, returns chunk hits | NO |
| 53 | go/tracer_kb/cmd/dkg_rag/main.go | `(Service).callSidecarEmbed` | Proxies an embedding request to the Python sidecar for RAG embeddings | NO |
| 54 | go/tracer_kb/cmd/dkg_rag/main.go | `(Service).handleRAGBatch` | POST /rag/batch: fans out up to 1000 RAG retrieval jobs concurrently via callSidecarRetrieve, rate-limits, tracks budget | NO |
| 55 | go/tracer_kb/cmd/dkg_rag/main.go | `(Service).handleEmbedBatch` | POST /embed/batch: passes through batch embedding requests to sidecar | NO |

---

## Phase D -- Enrichment: RAG Consumers (15 functions)

These functions query the RAG infrastructure to ground equation enrichment in textbook passages.

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 56 | go/tracer_kb/internal/enrich/rag.go | `LoadRAGIndex` | Reads rag_index.json (full RAG chunk data with embeddings) into memory as RAGIndex struct | YES |
| 57 | go/tracer_kb/internal/enrich/rag.go | `RAGIndex.Search` | Brute-force cosine similarity search over all RAG chunks in memory, returns top-K results with chunk text, source, pages | YES |
| 58 | go/tracer_kb/internal/enrich/rag.go | `CosineSimilarity` | Computes cosine similarity between two embedding vectors for RAG chunk matching | YES |
| 59 | go/tracer_kb/internal/enrich/rag_client.go | `RAGServerClient.Search` | Tries RAG server first, falls back to in-memory RAGIndex.Search over document chunks | PARTIAL |
| 60 | go/tracer_kb/internal/enrich/rag_client.go | `RAGServerClient.RAGCheck` | POSTs a text claim to RAG server's /rag_check, retrieves textbook citations above threshold | NO |
| 61 | go/tracer_kb/internal/enrich/prompts.go | `BuildUserPrompt` | Assembles enrichment LLM prompt including retrieved RAG textbook passages with source citations and page numbers | YES |
| 62 | go/tracer_kb/internal/enrich/runner.go | `Run` | Top-level orchestrator: loads rag_index.json, for each batch searches RAG chunks, passes to BuildUserPrompt, sends to LLM | NO |
| 63 | scripts/enrich_cases_with_rag.py | `_rag_retrieve` | POSTs to RAG sidecar to search document chunks for a given query | NO |
| 64 | scripts/enrich_cases_with_rag.py | `_enrich_equation` | Constructs query like "{human_name} formula calculation definition financial", retrieves RAG textbook chunks, extracts best passages | NO |
| 65 | scripts/enrich_cases_with_rag.py | `_enrich_variable` | Queries RAG for "{var_name} definition meaning finance", extracts definition passages from textbook chunks | NO |
| 66 | scripts/enrich_cases_with_rag.py | `_extract_best_passage` | Scores and ranks sentences within a RAG chunk hit by relevance to a function name | YES |
| 67 | scripts/enrich_cases_with_rag.py | `_extract_definition_passage` | Extracts a definition-oriented sentence from a RAG chunk hit for a variable | YES |
| 68 | scripts/enrich_cases_with_rag.py | `_collect_formula_quotes` | Collects formula-related quotes from RAG-enriched equation contexts | YES |
| 69 | scripts/enrich_cases_with_rag.py | `_collect_convention_notes` | Collects convention-related notes (GAAP, IFRS, day count) from RAG hits | YES |
| 70 | scripts/enrich_cases_with_rag.py | `_enrich_rendered_prompt` | Injects RAG-sourced textbook quotes and variable definitions into RLVR test case prompts | YES |

---

## Phase E -- Ghost Protocol: RAG Consumers (10 functions)

These functions query the RAG infrastructure for grounding, gap analysis, and disambiguation.

| # | File | Function | What it does to RAG documents | Det |
|---|------|----------|-------------------------------|-----|
| 71 | scripts/ghost_protocol.py | `_search_chunks` | Searches LanceDB chunks table (built from RAG data) by vector similarity, returns chunk dicts with scores | YES |
| 72 | scripts/ghost_protocol.py | `run_pass1` | **Pass 1 -- Citation grounding**: embeds each param description, searches RAG chunks, computes grounding scores, writes citations to LanceDB | NO |
| 73 | scripts/ghost_protocol.py | `run_pass2` | **Pass 2 -- Ghost node discovery**: searches RAG chunks per domain, passes textbook passages to Claude to identify hidden concepts not in the corpus | NO |
| 74 | scripts/ghost_protocol.py | `run_pass3` | **Pass 3 -- Term disambiguation**: embeds collision params, searches RAG chunks for textbook definitions, passes to Claude for disambiguation | NO |
| 75 | scripts/ghost_protocol.py | `run_pass6` | **Pass 6 -- Panel content**: embeds function context, searches RAG chunks for textbook passages, passes to Claude to generate grounded definitions and citations | NO |
| 76 | scripts/ghost_pass3_concepts.py | `_search_chunks_by_domain` | Embeds a domain query and retrieves top-20 textbook chunks from LanceDB for gap analysis | NO |
| 77 | scripts/ghost_pass3_concepts.py | `_nearest_equations` | Searches LanceDB functions table by vector similarity to find nearest equations to a ghost concept | YES |
| 78 | scripts/ghost_pass3_concepts.py | `_find_gaps` | Takes retrieved RAG textbook chunks, asks Claude to identify formulas in textbooks NOT in the corpus -- core textbook gap analysis | NO |
| 79 | scripts/ghost_pass4_constraints.py | `_embed_batch` | Embeds constraint texts via Qwen3-8B for clustering and RAG grounding | NO |
| 80 | scripts/ghost_pass4_constraints.py | `_embed_all` | Batched embedding of all 2851 constraints for cosine clustering against RAG-embedded space | NO |