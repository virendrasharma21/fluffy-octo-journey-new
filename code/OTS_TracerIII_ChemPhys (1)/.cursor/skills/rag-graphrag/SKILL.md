---
name: rag-graphrag
description: Production patterns for chunking, semantic search, RAG, Agentic RAG, GraphRAG, and vector-grounded generation. Decision trees for strategy selection, code patterns for every major variant, evaluation harness setup, and Tracer III KB/constraint-graph integration hooks. Use when implementing any retrieval pipeline, choosing a RAG variant, selecting embedding models or vector stores, building GraphRAG over a knowledge graph, or setting up RAGAS/DeepEval evaluation. Works with the rag-graphrag-expert subagent.
---

# RAG / GraphRAG Production Patterns

## RAG Variant Decision Tree

```
Is the corpus structured as a graph (KB, ontology, constraint graph)?
  YES → Is it dense with community structure?
          YES → Microsoft GraphRAG (community summaries + global/local query)
          NO  → LightRAG or direct graph traversal + vector co-query
  NO  → Is the question multi-hop (answer requires chaining ≥2 facts)?
          YES → Agentic RAG: IRCoT or ReAct loop
                  Is self-correction needed? → Add Self-RAG or CRAG
          NO  → Is the document corpus long (> 50 pages per doc)?
                  YES → RAPTOR (recursive cluster → summarize → tree index)
                  NO  → Advanced RAG (hybrid search + rerank)
                          Is query intent ambiguous? → Add HyDE or multi-query
                          Is context too noisy? → Add context compression (LLMLingua)
```

**Always default to hybrid search** (dense + BM25 with RRF fusion). Pure dense retrieval misses exact terminology in domain corpora.

---

## Chunking Strategy Matrix

| Strategy | Size | Overlap | Best For | Avoid When |
|---|---|---|---|---|
| Recursive character | 512–1024 tokens | 10–20% | General prose, first pass | Structured documents with hierarchy |
| Semantic | boundary by cosine drop | 0 | Paragraphs with clean topic boundaries | Very short documents |
| Parent-child | child: 128–256t, parent: 512–1024t | 0 | Precise retrieval + wide generation context | Token budget is tight |
| Proposition extraction | 1–3 sentences | 0 | High-precision fact QA, RLVR GT grounding | High latency budget required |
| Late chunking | full doc embedded first | — | Long docs where token order matters | Corpus > 100k docs (memory) |
| Document structure | section/heading-aligned | 0 | Markdown/HTML KB, regulatory text | Plain prose without structure |
| Sliding window | 512t | 50% | Dense information, overlapping topics | Storage cost is a constraint |

**Contextual Retrieval enhancement** (Anthropic): prepend `"context: {doc_summary}\n\n"` to each chunk before embedding. Costs +$1–2/1M chunks but improves recall ~60%.

```python
# Parent-child pattern — the default for Tracer III DomainKBItems
from langchain_text_splitters import RecursiveCharacterTextSplitter

parent_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=0)
child_splitter  = RecursiveCharacterTextSplitter(chunk_size=256,  chunk_overlap=20)
```

For detailed per-strategy code: see [chunking-patterns.md](chunking-patterns.md).

---

## Embedding + Vector Store Selection

### Embedding Models

| Model | Dims | Context | Use |
|---|---|---|---|
| `text-embedding-3-large` | 3072 | 8191 | Best general English quality |
| `voyage-finance-2` | 1024 | 32000 | Financial text (SEC, earnings, regulatory) ← Tracer III default |
| `jina-embeddings-v3` | 1024 | 8192 | Long docs, multilingual |
| `BGE-M3` | 1024 | 8192 | Dense + sparse + ColBERT in one; use for hybrid-without-BM25 |
| `nomic-embed-text-v1.5` | 768 | 8192 | Local/OSS, Matryoshka (truncatable) |

**Matryoshka embeddings** (nomic, OpenAI v3): you can truncate to 256 dims and retain ~95% quality at 12× storage saving.

### Vector Stores

| Store | Hybrid | Infra | Best For |
|---|---|---|---|
| **Qdrant** | ✅ native | Self-hosted / cloud | Production default; Rust-native, fast hybrid |
| Weaviate | ✅ native | Self-hosted / cloud | Rich schema with classes and cross-references |
| Pinecone | ✅ (v2) | Managed | No-infra teams |
| Chroma | ❌ | In-process | Local dev only |
| LanceDB | ❌ | In-process / serverless | Arrow-native, excellent for local Tracer III dev |
| pgvector | ❌ | Postgres extension | Teams already on Postgres |

**Qdrant hybrid search (RRF fusion):**
```python
from qdrant_client import QdrantClient
from qdrant_client.models import SparseVector, NamedSparseVector, NamedVector, Prefetch, FusionQuery, Fusion

# Dense + sparse prefetch with RRF fusion
results = client.query_points(
    collection_name="tracer_kb",
    prefetch=[
        Prefetch(query=dense_vector, using="dense", limit=20),
        Prefetch(query=SparseVector(indices=sparse_idx, values=sparse_vals), using="sparse", limit=20),
    ],
    query=FusionQuery(fusion=Fusion.RRF),
    limit=5,
)
```

---

## Core Pipeline Patterns

### Advanced RAG (production default)

```python
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_qdrant import QdrantVectorStore
from langchain.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers.document_compressors import CrossEncoderReranker
from langchain.retrievers import ContextualCompressionRetriever

embeddings = OpenAIEmbeddings(model="text-embedding-3-large")
vector_store = QdrantVectorStore.from_existing_collection(...)

dense_retriever = vector_store.as_retriever(search_kwargs={"k": 20})
sparse_retriever = BM25Retriever.from_documents(docs, k=20)

# Hybrid via RRF
hybrid = EnsembleRetriever(
    retrievers=[dense_retriever, sparse_retriever],
    weights=[0.6, 0.4],
)

# Rerank top-20 → top-5
reranker = CrossEncoderReranker(model=..., top_n=5)
pipeline = ContextualCompressionRetriever(
    base_compressor=reranker,
    base_retriever=hybrid,
)
```

### HyDE (query transformation for abstract queries)

```python
from langchain.chains import HypotheticalDocumentEmbedder

hyde_embeddings = HypotheticalDocumentEmbedder.from_llm(
    llm=ChatOpenAI(model="gpt-4o-mini"),
    base_embeddings=embeddings,
    custom_prompt="Write a financial procedure step that answers: {question}",
)
```

### RAPTOR (long-document tree index)

```python
# Cluster chunks → summarize each cluster → embed summaries → recurse
# Full pattern: see graphrag-patterns.md §RAPTOR
```

---

## GraphRAG Quick Start

### Microsoft GraphRAG (community summaries approach)

```python
# Install: pip install graphrag
# Init:    graphrag init --root ./tracer_ragraph
# Index:   graphrag index --root ./tracer_ragraph
# Query (local): graphrag query --root . --method local --query "..."
# Query (global): graphrag query --root . --method global --query "..."
```

**Config (`settings.yaml` key settings):**
```yaml
entity_extraction:
  model: gpt-4o-mini
  max_gleanings: 1
community_reports:
  model: gpt-4o
  max_length: 1500
```

**When to use local vs global:**
- `local`: "What are the dependencies of the DTI calculation step?" → entity-level subgraph retrieval
- `global`: "What are the main themes across all lending procedures?" → community summary synthesis

### LightRAG (lighter graph + vector hybrid)

```python
# Install: pip install lightrag-hku
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import gpt_4o_mini_complete, openai_embed

rag = LightRAG(
    working_dir="./lightrag_store",
    llm_model_func=gpt_4o_mini_complete,
    embedding_func=openai_embed,
)
await rag.ainsert(document_text)

# Query modes: naive | local | global | hybrid
result = await rag.aquery("What is the formula for debt service coverage ratio?",
                           param=QueryParam(mode="hybrid"))
```

Full pipeline patterns: see [graphrag-patterns.md](graphrag-patterns.md).

---

## Agentic Loop Quick Start

### ReAct (Reason + Act)

```python
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools.retriever import create_retriever_tool

retriever_tool = create_retriever_tool(
    pipeline,
    name="tracer_kb_search",
    description="Search Tracer III KB for financial procedures and building blocks",
)

agent = create_react_agent(llm=ChatOpenAI(model="gpt-4o"), tools=[retriever_tool], prompt=react_prompt)
executor = AgentExecutor(agent=agent, tools=[retriever_tool], max_iterations=8, verbose=True)
```

### FLARE (forward-looking active retrieval)

```python
from langchain.chains import FlareChain

flare = FlareChain.from_llm(
    llm=ChatOpenAI(model="gpt-4o"),
    retriever=pipeline,
    min_prob=0.2,  # retrieve when token confidence < 20%
    max_generation_len=128,
)
```

### IRCoT (interleaved retrieval + CoT)

```
1. Generate 1 CoT sentence
2. If sentence references unknown fact → retrieve
3. Append retrieved context to CoT
4. Continue until complete
```
Full implementation: see [agentic-loops.md](agentic-loops.md).

---

## Evaluation Harness

```python
# pip install ragas
from ragas import evaluate
from ragas.metrics import (
    context_precision, context_recall,
    faithfulness, answer_relevancy,
)
from datasets import Dataset

# Build eval dataset
data = {
    "question":         [...],
    "answer":           [...],   # model output
    "contexts":         [[...]],  # retrieved chunks (list of lists)
    "ground_truth":     [...],
}
dataset = Dataset.from_dict(data)

result = evaluate(
    dataset,
    metrics=[context_precision, context_recall, faithfulness, answer_relevancy],
    llm=ChatOpenAI(model="gpt-4o"),
    embeddings=OpenAIEmbeddings(model="text-embedding-3-large"),
)
print(result.to_pandas())
```

**Metric interpretation:**
- `context_precision`: are the retrieved chunks relevant? (retrieval signal-to-noise)
- `context_recall`: did we retrieve all required facts? (retrieval completeness)
- `faithfulness`: does the answer stay within the retrieved context? (hallucination detector)
- `answer_relevancy`: does the answer address the question? (generation quality)

**Target baseline for production:** precision ≥ 0.75, recall ≥ 0.70, faithfulness ≥ 0.85.

---

## Tracer III Integration Patterns

### Index DomainKBItems (parent-child)

```python
from tracer_kb.kb.layers.item import DomainKBItem

def build_tracer_chunk(item: DomainKBItem) -> tuple[str, dict]:
    """Returns (text_to_embed, metadata)."""
    context_prefix = (
        f"item_type: {item.item_type}\n"
        f"domain: {', '.join(item.domain_tags)}\n"
        f"tier: {item.acquisition_metadata.tier}\n\n"
    )
    content = item.content_summary()  # item_type-specific text serializer
    return context_prefix + content, {
        "item_id": str(item.id),
        "item_type": item.item_type,
        "domain_tags": item.domain_tags,
        "version": item.version,
    }
```

### Query KB with capability-tag filter

```python
results = client.query_points(
    collection_name="tracer_kb",
    ...,
    query_filter=Filter(
        must=[FieldCondition(key="domain_tags", match=MatchAny(any=["lending", "mortgage"]))]
    ),
)
```

### Constraint Graph traversal + RAG co-query

```python
import networkx as nx

def graph_rag_query(
    graph: nx.DiGraph,
    anchor_node_id: str,
    edge_types: list[str],
    vector_store: QdrantVectorStore,
    query: str,
    hops: int = 2,
) -> list[dict]:
    """Traverse graph from anchor, then vector-search within subgraph nodes."""
    subgraph_nodes = {anchor_node_id}
    frontier = {anchor_node_id}
    for _ in range(hops):
        next_frontier = set()
        for node in frontier:
            for _, neighbor, data in graph.out_edges(node, data=True):
                if data.get("edge_type") in edge_types:
                    next_frontier.add(neighbor)
        subgraph_nodes |= next_frontier
        frontier = next_frontier

    # Retrieve from vector store, filtered to subgraph node IDs
    return vector_store.similarity_search(
        query,
        filter={"item_id": {"$in": list(subgraph_nodes)}},
        k=5,
    )
```

**NEVER_STATED guard:** filter out nodes where `visibility == "never_stated"` before passing context to any rendering function.

---

## Additional Resources

- **Chunking code patterns** (proposition extraction, late chunking, agentic): [chunking-patterns.md](chunking-patterns.md)
- **GraphRAG pipelines** (MS GraphRAG config, LightRAG, HippoRAG, Neo4j): [graphrag-patterns.md](graphrag-patterns.md)
- **Agentic loop implementations** (FLARE full, Self-RAG, IRCoT, CRAG, RAPTOR, deep research/plan/reason loops): [agentic-loops.md](agentic-loops.md)
