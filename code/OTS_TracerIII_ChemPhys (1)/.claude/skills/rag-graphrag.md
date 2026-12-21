# RAG / GraphRAG Production Patterns

## RAG Variant Decision Tree

```
Is the corpus structured as a graph (KB, ontology, constraint graph)?
  YES -> Is it dense with community structure?
          YES -> Microsoft GraphRAG (community summaries + global/local query)
          NO  -> LightRAG or direct graph traversal + vector co-query
  NO  -> Is the question multi-hop (answer requires chaining >=2 facts)?
          YES -> Agentic RAG: IRCoT or ReAct loop
                  Is self-correction needed? -> Add Self-RAG or CRAG
          NO  -> Is the document corpus long (> 50 pages per doc)?
                  YES -> RAPTOR (recursive cluster -> summarize -> tree index)
                  NO  -> Advanced RAG (hybrid search + rerank)
                          Is query intent ambiguous? -> Add HyDE or multi-query
                          Is context too noisy? -> Add context compression (LLMLingua)
```

**Always default to hybrid search** (dense + BM25 with RRF fusion).

---

## Chunking Strategy Matrix

| Strategy | Size | Overlap | Best For | Avoid When |
|---|---|---|---|---|
| Recursive character | 512-1024 tokens | 10-20% | General prose, first pass | Structured documents with hierarchy |
| Semantic | boundary by cosine drop | 0 | Paragraphs with clean topic boundaries | Very short documents |
| Parent-child | child: 128-256t, parent: 512-1024t | 0 | Precise retrieval + wide generation context | Token budget is tight |
| Proposition extraction | 1-3 sentences | 0 | High-precision fact QA, RLVR GT grounding | High latency budget required |
| Late chunking | full doc embedded first | -- | Long docs where token order matters | Corpus > 100k docs (memory) |
| Document structure | section/heading-aligned | 0 | Markdown/HTML KB, regulatory text | Plain prose without structure |
| Sliding window | 512t | 50% | Dense information, overlapping topics | Storage cost is a constraint |

**Contextual Retrieval enhancement** (Anthropic): prepend `"context: {doc_summary}\n\n"` to each chunk before embedding. Improves recall ~60%.

```python
# Parent-child pattern -- the default for Tracer III DomainKBItems
from langchain_text_splitters import RecursiveCharacterTextSplitter

parent_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=0)
child_splitter  = RecursiveCharacterTextSplitter(chunk_size=256,  chunk_overlap=20)
```

---

## Embedding + Vector Store Selection

### Embedding Models

| Model | Dims | Context | Use |
|---|---|---|---|
| `text-embedding-3-large` | 3072 | 8191 | Best general English quality |
| `voyage-finance-2` | 1024 | 32000 | Financial text -- Tracer III default |
| `jina-embeddings-v3` | 1024 | 8192 | Long docs, multilingual |
| `BGE-M3` | 1024 | 8192 | Dense + sparse + ColBERT in one |
| `nomic-embed-text-v1.5` | 768 | 8192 | Local/OSS, Matryoshka |

### Vector Stores

| Store | Hybrid | Best For |
|---|---|---|
| **Qdrant** | native | Production default; Rust-native, fast hybrid |
| Weaviate | native | Rich schema with classes and cross-references |
| Pinecone | v2 | No-infra teams |
| Chroma | no | Local dev only |
| LanceDB | no | Arrow-native, excellent for local Tracer III dev |
| pgvector | no | Teams already on Postgres |

**Qdrant hybrid search (RRF fusion):**
```python
from qdrant_client import QdrantClient
from qdrant_client.models import SparseVector, Prefetch, FusionQuery, Fusion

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

hybrid = EnsembleRetriever(
    retrievers=[dense_retriever, sparse_retriever],
    weights=[0.6, 0.4],
)

reranker = CrossEncoderReranker(model=..., top_n=5)
pipeline = ContextualCompressionRetriever(
    base_compressor=reranker,
    base_retriever=hybrid,
)
```

### HyDE (query transformation)

```python
from langchain.chains import HypotheticalDocumentEmbedder

hyde_embeddings = HypotheticalDocumentEmbedder.from_llm(
    llm=ChatOpenAI(model="gpt-4o-mini"),
    base_embeddings=embeddings,
    custom_prompt="Write a financial procedure step that answers: {question}",
)
```

---

## Agentic Loop Quick Start

### ReAct
```python
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools.retriever import create_retriever_tool

retriever_tool = create_retriever_tool(
    pipeline, name="tracer_kb_search",
    description="Search Tracer III KB for financial procedures and building blocks",
)
agent = create_react_agent(llm=ChatOpenAI(model="gpt-4o"), tools=[retriever_tool], prompt=react_prompt)
executor = AgentExecutor(agent=agent, tools=[retriever_tool], max_iterations=8, verbose=True)
```

### FLARE
```python
from langchain.chains import FlareChain
flare = FlareChain.from_llm(llm=ChatOpenAI(model="gpt-4o"), retriever=pipeline, min_prob=0.2, max_generation_len=128)
```

---

## Evaluation Harness

```python
from ragas import evaluate
from ragas.metrics import context_precision, context_recall, faithfulness, answer_relevancy
from datasets import Dataset

data = {
    "question": [...], "answer": [...],
    "contexts": [[...]], "ground_truth": [...],
}
result = evaluate(
    Dataset.from_dict(data),
    metrics=[context_precision, context_recall, faithfulness, answer_relevancy],
    llm=ChatOpenAI(model="gpt-4o"),
    embeddings=OpenAIEmbeddings(model="text-embedding-3-large"),
)
```

**Target baseline:** precision >= 0.75, recall >= 0.70, faithfulness >= 0.85.

---

## Tracer III Integration Patterns

### Index DomainKBItems
```python
def build_tracer_chunk(item: DomainKBItem) -> tuple[str, dict]:
    context_prefix = f"item_type: {item.item_type}\ndomain: {', '.join(item.domain_tags)}\ntier: {item.acquisition_metadata.tier}\n\n"
    return context_prefix + item.content_summary(), {
        "item_id": str(item.id), "item_type": item.item_type,
        "domain_tags": item.domain_tags, "version": item.version,
    }
```

### Constraint Graph traversal + RAG
```python
def graph_rag_query(graph, anchor_node_id, edge_types, vector_store, query, hops=2):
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
    return vector_store.similarity_search(query, filter={"item_id": {"$in": list(subgraph_nodes)}}, k=5)
```

**NEVER_STATED guard:** filter out nodes where `visibility == "never_stated"` before passing to rendering.

---

## Additional Resources

- Chunking code patterns: `.claude/skills/chunking-patterns.md`
- GraphRAG pipelines: `.claude/skills/graphrag-patterns.md`
- Agentic loop implementations: `.claude/skills/agentic-loops.md`