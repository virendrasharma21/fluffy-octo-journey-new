# GraphRAG Pipeline Patterns — Reference

## GraphRAG Variant Decision Tree

```
Does the corpus have explicit entity relationships (KB, ontology, constraint graph)?
  YES → Is community detection (global synthesis) needed?
          YES → Microsoft GraphRAG (Leiden algorithm + hierarchical community summaries)
          NO  → LightRAG (simpler, faster, keyword + semantic dual paths)
        Is graph already structured (NetworkX, Neo4j)?
          NetworkX DiGraph → Direct traversal + vector co-query (Tracer III pattern)
          Neo4j / property graph → Neo4j GraphRAG (Cypher + vector hybrid)
  NO  → Is hippocampal-style associative retrieval needed (high fan-out)?
          YES → HippoRAG (Personalized PageRank over entity graph)
          NO  → RAPTOR (hierarchical tree index over dense clusters)
```

---

## 1. Microsoft GraphRAG

**When to use:** Large corpus (>500 documents) where global synthesis queries are needed ("What are the main themes?", "How do these procedures interrelate?").

**Architecture:**
```
Documents → Entity extraction → Entity resolution → Community detection (Leiden)
          → Community report generation → Multi-level index
          → Local query: entity-centric subgraph retrieval
          → Global query: community summary aggregation + map-reduce
```

### Setup

```bash
pip install graphrag

# Initialize project
mkdir ./my_graphrag && cd ./my_graphrag
graphrag init

# Place documents in ./input/
# Configure settings.yaml (see below)

# Run indexing pipeline (~$5–15 for 100 financial docs at gpt-4o-mini)
graphrag index --root .

# Query
graphrag query --root . --method local  --query "What are the DTI calculation dependencies?"
graphrag query --root . --method global --query "What are the main procedure families in the KB?"
```

### Key `settings.yaml` configuration

```yaml
models:
  default_chat_model:
    api_key: ${GRAPHRAG_API_KEY}
    type: openai_chat
    model: gpt-4o-mini           # extraction + community reports
    max_tokens: 4096
  default_embedding_model:
    api_key: ${GRAPHRAG_API_KEY}
    type: openai_embedding
    model: text-embedding-3-small

entity_extraction:
  prompt: prompts/entity_extraction.txt
  entity_types: [procedure, variable, regulation, formula, instrument, threshold]
  max_gleanings: 1

community_reports:
  model: gpt-4o                  # use stronger model for synthesis
  max_length: 2000
  max_input_length: 8000

chunks:
  size: 1200
  overlap: 100
  group_by_columns: [id]
```

### Custom entity extraction prompt (Tracer III)

Place in `prompts/entity_extraction.txt`:

```
-Goal-
Given a financial procedure document, extract all named entities and relationships.

Entity types:
- PROCEDURE_STEP: a named computation or decision step
- VARIABLE: a financial variable with a unit (e.g., "gross income [USD/month]")
- THRESHOLD: a cutoff or limit value (e.g., "DTI limit 43%")
- REGULATION: a named rule or regulatory requirement
- FORMULA: a named equation or calculation procedure
- INSTRUMENT: a financial product or asset class

Relationships:
- FEEDS_INTO(step_a, step_b): step_a output is input to step_b
- DEPENDS_ON(step, variable): step requires this variable
- GOVERNS(regulation, step): regulation constrains this step
- DEFINES(formula, variable): formula computes this variable
```

### Local vs Global query guidance

| Query type | Method | Example |
|---|---|---|
| "What does X depend on?" | `local` | Entity-centric subgraph |
| "How does X relate to Y?" | `local` | Relationship path traversal |
| "What are the main themes?" | `global` | Community summary aggregation |
| "Summarize the KB" | `global` | Multi-level map-reduce |
| "Find procedures involving DTI" | `local` | Entity + community combo |

---

## 2. LightRAG

**When to use:** Smaller corpora (<200 docs), need graph + vector hybrid without full MS GraphRAG pipeline overhead. Faster setup, lower cost.

```python
# pip install lightrag-hku
import asyncio
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import gpt_4o_mini_complete, openai_embed
from lightrag.utils import EmbeddingFunc

async def build_lightrag(docs: list[str], working_dir: str = "./lightrag_data") -> LightRAG:
    rag = LightRAG(
        working_dir=working_dir,
        llm_model_func=gpt_4o_mini_complete,
        embedding_func=EmbeddingFunc(
            embedding_dim=1536,
            max_token_size=8192,
            func=openai_embed,
        ),
        chunk_token_size=1200,
        chunk_overlap_token_size=100,
        entity_extract_max_gleaning=1,
    )
    for doc in docs:
        await rag.ainsert(doc)
    return rag

async def query_lightrag(rag: LightRAG, question: str, mode: str = "hybrid") -> str:
    """mode: naive | local | global | hybrid"""
    return await rag.aquery(question, param=QueryParam(mode=mode))
```

**Mode selection:**
- `naive`: pure vector RAG (no graph), fastest
- `local`: entity-centric graph traversal + context assembly
- `global`: graph community-level synthesis
- `hybrid`: local + global combined (best quality, highest latency)

---

## 3. HippoRAG (Personalized PageRank retrieval)

**When to use:** Multi-hop questions requiring associative fan-out (mimics hippocampal memory indexing). Excellent for "what else is related to X?" queries.

**Architecture:**
```
Documents → Proposition extraction → Entity + relation extraction
          → Knowledge graph construction (OpenIE triples)
          → At query time: embed query → find seed entities
          → Personalized PageRank from seed entities
          → Retrieve top-scoring chunks
```

```python
# pip install hipporag
from hipporag import HippoRAG

hippo = HippoRAG(
    save_dir="./hipporag_data",
    llm_model="gpt-4o-mini",
    embedding_model="text-embedding-3-large",
)

# Index
hippo.index(docs=documents)  # list of strings

# Retrieve
results = hippo.retrieve(queries=["What variables affect the DTI calculation?"], num_to_retrieve=5)
```

**Strength:** naturally handles "what else relates to X?" — the PageRank fan-out surfaces non-obvious connections through shared entities.

**Weakness:** entity extraction quality is the bottleneck. Financial domain requires good NER for variables, thresholds, formulas.

---

## 4. RAPTOR (hierarchical tree index)

**When to use:** Long documents requiring both precise local retrieval AND high-level thematic synthesis without a full knowledge graph.

**Architecture:**
```
Leaf chunks → K-means clustering → Summarize each cluster (LLM)
           → Re-embed summaries → Cluster again → Summarize
           → ... (recurse until 1 cluster) → Tree of summaries
Query → Retrieve from ALL tree levels → Assemble context (collapsed tree)
```

```python
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from sklearn.mixture import GaussianMixture
import numpy as np

def build_raptor_tree(
    chunks: list[str],
    embeddings_model: OpenAIEmbeddings,
    llm: ChatOpenAI,
    max_levels: int = 3,
    reduction_factor: float = 0.5,
) -> list[tuple[str, str, int]]:
    """Returns list of (text, embedding, level) tuples across all tree levels."""
    all_nodes: list[tuple[str, np.ndarray, int]] = []
    current_texts = chunks
    current_level = 0

    while len(current_texts) > 1 and current_level < max_levels:
        embeds = np.array(embeddings_model.embed_documents(current_texts))
        n_clusters = max(2, int(len(current_texts) * reduction_factor))
        gm = GaussianMixture(n_components=n_clusters, random_state=42)
        labels = gm.fit_predict(embeds)

        cluster_summaries = []
        for c in range(n_clusters):
            cluster_texts = [t for t, l in zip(current_texts, labels) if l == c]
            combined = "\n\n".join(cluster_texts)[:6000]
            summary = llm.invoke(
                f"Summarize the following content concisely:\n\n{combined}"
            ).content
            cluster_summaries.append(summary)

        # Store this level's texts with their embeddings
        for text, embed in zip(current_texts, embeds):
            all_nodes.append((text, embed, current_level))

        current_texts = cluster_summaries
        current_level += 1

    # Add final root summary
    if current_texts:
        root_embed = embeddings_model.embed_documents(current_texts)[0]
        all_nodes.append((current_texts[0], root_embed, current_level))

    return all_nodes
```

**Query strategy:** retrieve from all tree levels simultaneously, then deduplicate by cosine similarity. Lower-level nodes give precision; higher-level nodes give breadth.

---

## 5. Neo4j GraphRAG (structured property graph)

**When to use:** Graph DB already exists (Neo4j), need Cypher-based traversal combined with vector similarity.

```python
# pip install neo4j-graphrag
from neo4j_graphrag.retrievers import VectorCypherRetriever
from neo4j_graphrag.llm import OpenAILLM
from neo4j_graphrag.generation import GraphRAG
from neo4j import GraphDatabase

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

retriever = VectorCypherRetriever(
    driver=driver,
    index_name="procedure_step_embeddings",
    embedder=OpenAIEmbeddings(model="text-embedding-3-large"),
    retrieval_query="""
        // Starting from semantically matched PROCEDURE_STEP nodes,
        // traverse FEEDS_INTO edges up to 2 hops
        MATCH (node)-[:FEEDS_INTO*1..2]->(downstream:ProcedureStep)
        RETURN node.content + ' -> ' + downstream.content AS text,
               {step_id: node.id, downstream_id: downstream.id} AS metadata,
               score
    """,
    result_formatter=lambda r: r["text"],
)

rag = GraphRAG(
    retriever=retriever,
    llm=OpenAILLM(model_name="gpt-4o"),
)

result = rag.search("What are the downstream effects of gross income calculation?", retriever_config={"top_k": 5})
```

---

## 6. Tracer III Constraint Graph as GraphRAG (NetworkX)

The constraint graph is a directed property graph. Use LightRAG-style dual-path retrieval over it.

```python
import networkx as nx
from dataclasses import dataclass

@dataclass
class GraphRAGResult:
    node_id: str
    node_type: str
    content: str
    path_from_anchor: list[str]
    edge_types_traversed: list[str]
    relevance_score: float

def constraint_graph_rag(
    graph: nx.DiGraph,
    query_embedding: list[float],
    seed_entity_ids: list[str],
    vector_store,           # QdrantVectorStore
    edge_type_weights: dict[str, float] | None = None,
    max_hops: int = 2,
    top_k: int = 5,
) -> list[GraphRAGResult]:
    """
    Two-stage retrieval:
      Stage 1: Graph traversal from seed entities via weighted edges
      Stage 2: Vector similarity search within traversal subgraph
    """
    weights = edge_type_weights or {
        "DEPENDENCY": 1.0,
        "FEEDS_INTO": 0.9,
        "CONSISTENCY": 0.8,
        "REQUIRES": 1.0,
        "ENABLES": 0.6,
    }

    # Stage 1: BFS with edge-type weighting
    visited: dict[str, tuple[list[str], float]] = {}  # node_id → (path, score)
    queue: list[tuple[str, list[str], list[str], float]] = [
        (seed_id, [seed_id], [], 1.0) for seed_id in seed_entity_ids
    ]

    while queue:
        node, path, edge_path, score = queue.pop(0)
        if node in visited and visited[node][1] >= score:
            continue
        visited[node] = (path, score)

        if len(path) > max_hops + 1:
            continue

        for _, neighbor, data in graph.out_edges(node, data=True):
            etype = data.get("edge_type", "")
            hop_weight = weights.get(etype, 0.5)
            queue.append((neighbor, path + [neighbor], edge_path + [etype], score * hop_weight))

    # Filter out NEVER_STATED nodes from rendering context
    candidate_ids = [
        nid for nid in visited
        if graph.nodes[nid].get("visibility") != "never_stated"
    ]

    if not candidate_ids:
        return []

    # Stage 2: Vector similarity within subgraph
    hits = vector_store.similarity_search_with_score(
        query_embedding,
        filter={"item_id": {"$in": candidate_ids}},
        k=top_k,
    )

    results = []
    for doc, vec_score in hits:
        nid = doc.metadata["item_id"]
        path, graph_score = visited[nid]
        results.append(GraphRAGResult(
            node_id=nid,
            node_type=graph.nodes[nid].get("node_type", ""),
            content=doc.page_content,
            path_from_anchor=path,
            edge_types_traversed=[],  # reconstruct from path if needed
            relevance_score=0.7 * vec_score + 0.3 * graph_score,
        ))

    return sorted(results, key=lambda r: r.relevance_score, reverse=True)
```

**Edge type weight guidance for Tracer III:**

| Edge type | Weight | Rationale |
|---|---|---|
| `DEPENDENCY` | 1.0 | Hard requirement — must include |
| `REQUIRES` | 1.0 | Hard requirement — must include |
| `FEEDS_INTO` | 0.9 | Data-flow successor — highly relevant |
| `CONSISTENCY` | 0.8 | Shared-input constraint — relevant for rubric |
| `ENABLES` | 0.6 | Optional pull-through |
| `CONFLICTS` | 0.7 | Minefield signal — include for difficulty |
| `OVERRIDES` | 0.5 | Include both ends or neither |
