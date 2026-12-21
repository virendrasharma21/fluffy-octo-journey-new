# GraphRAG Pipeline Patterns -- Reference

## GraphRAG Variant Decision Tree

```
Does the corpus have explicit entity relationships (KB, ontology, constraint graph)?
  YES -> Is community detection (global synthesis) needed?
          YES -> Microsoft GraphRAG (Leiden algorithm + hierarchical community summaries)
          NO  -> LightRAG (simpler, faster, keyword + semantic dual paths)
        Is graph already structured (NetworkX, Neo4j)?
          NetworkX DiGraph -> Direct traversal + vector co-query (Tracer III pattern)
          Neo4j / property graph -> Neo4j GraphRAG (Cypher + vector hybrid)
  NO  -> Is hippocampal-style associative retrieval needed (high fan-out)?
          YES -> HippoRAG (Personalized PageRank over entity graph)
          NO  -> RAPTOR (hierarchical tree index over dense clusters)
```

---

## 1. Microsoft GraphRAG

**When to use:** Large corpus (>500 documents) where global synthesis queries are needed.

```bash
pip install graphrag
mkdir ./my_graphrag && cd ./my_graphrag
graphrag init
# Place documents in ./input/
graphrag index --root .
graphrag query --root . --method local  --query "What are the DTI calculation dependencies?"
graphrag query --root . --method global --query "What are the main procedure families in the KB?"
```

### Key `settings.yaml` configuration

```yaml
models:
  default_chat_model:
    api_key: ${GRAPHRAG_API_KEY}
    type: openai_chat
    model: gpt-4o-mini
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
  model: gpt-4o
  max_length: 2000
  max_input_length: 8000

chunks:
  size: 1200
  overlap: 100
```

### Custom entity extraction prompt (Tracer III)

```
Entity types:
- PROCEDURE_STEP: a named computation or decision step
- VARIABLE: a financial variable with a unit
- THRESHOLD: a cutoff or limit value
- REGULATION: a named rule or regulatory requirement
- FORMULA: a named equation or calculation procedure
- INSTRUMENT: a financial product or asset class

Relationships:
- FEEDS_INTO(step_a, step_b): step_a output is input to step_b
- DEPENDS_ON(step, variable): step requires this variable
- GOVERNS(regulation, step): regulation constrains this step
- DEFINES(formula, variable): formula computes this variable
```

| Query type | Method | Example |
|---|---|---|
| "What does X depend on?" | `local` | Entity-centric subgraph |
| "What are the main themes?" | `global` | Community summary aggregation |

---

## 2. LightRAG

**When to use:** Smaller corpora (<200 docs), need graph + vector hybrid without full MS GraphRAG overhead.

```python
import asyncio
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import gpt_4o_mini_complete, openai_embed
from lightrag.utils import EmbeddingFunc

async def build_lightrag(docs, working_dir="./lightrag_data"):
    rag = LightRAG(
        working_dir=working_dir,
        llm_model_func=gpt_4o_mini_complete,
        embedding_func=EmbeddingFunc(embedding_dim=1536, max_token_size=8192, func=openai_embed),
        chunk_token_size=1200, chunk_overlap_token_size=100,
        entity_extract_max_gleaning=1,
    )
    for doc in docs:
        await rag.ainsert(doc)
    return rag

# mode: naive | local | global | hybrid
result = await rag.aquery(question, param=QueryParam(mode="hybrid"))
```

---

## 3. HippoRAG (Personalized PageRank)

**When to use:** Multi-hop questions requiring associative fan-out.

```python
from hipporag import HippoRAG

hippo = HippoRAG(save_dir="./hipporag_data", llm_model="gpt-4o-mini", embedding_model="text-embedding-3-large")
hippo.index(docs=documents)
results = hippo.retrieve(queries=["What variables affect the DTI calculation?"], num_to_retrieve=5)
```

---

## 4. RAPTOR (hierarchical tree index)

**When to use:** Long documents requiring precise local retrieval AND high-level thematic synthesis.

```python
from sklearn.mixture import GaussianMixture
import numpy as np

def build_raptor_tree(chunks, embeddings_model, llm, max_levels=3, reduction_factor=0.5):
    all_nodes = []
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
            summary = llm.invoke(f"Summarize:\n\n{chr(10).join(cluster_texts)[:6000]}").content
            cluster_summaries.append(summary)

        for text, embed in zip(current_texts, embeds):
            all_nodes.append((text, embed, current_level))

        current_texts = cluster_summaries
        current_level += 1

    return all_nodes
```

---

## 5. Neo4j GraphRAG

**When to use:** Graph DB already exists (Neo4j), need Cypher + vector hybrid.

```python
from neo4j_graphrag.retrievers import VectorCypherRetriever
from neo4j_graphrag.llm import OpenAILLM
from neo4j_graphrag.generation import GraphRAG

retriever = VectorCypherRetriever(
    driver=driver, index_name="procedure_step_embeddings",
    embedder=OpenAIEmbeddings(model="text-embedding-3-large"),
    retrieval_query="""
        MATCH (node)-[:FEEDS_INTO*1..2]->(downstream:ProcedureStep)
        RETURN node.content + ' -> ' + downstream.content AS text,
               {step_id: node.id, downstream_id: downstream.id} AS metadata, score
    """,
)
rag = GraphRAG(retriever=retriever, llm=OpenAILLM(model_name="gpt-4o"))
result = rag.search("What are the downstream effects of gross income calculation?", retriever_config={"top_k": 5})
```

---

## 6. Tracer III Constraint Graph as GraphRAG (NetworkX)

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

def constraint_graph_rag(graph, query_embedding, seed_entity_ids, vector_store, edge_type_weights=None, max_hops=2, top_k=5):
    weights = edge_type_weights or {
        "DEPENDENCY": 1.0, "FEEDS_INTO": 0.9, "CONSISTENCY": 0.8,
        "REQUIRES": 1.0, "ENABLES": 0.6,
    }

    visited = {}
    queue = [(seed_id, [seed_id], [], 1.0) for seed_id in seed_entity_ids]

    while queue:
        node, path, edge_path, score = queue.pop(0)
        if node in visited and visited[node][1] >= score:
            continue
        visited[node] = (path, score)
        if len(path) > max_hops + 1:
            continue
        for _, neighbor, data in graph.out_edges(node, data=True):
            etype = data.get("edge_type", "")
            queue.append((neighbor, path + [neighbor], edge_path + [etype], score * weights.get(etype, 0.5)))

    # Filter NEVER_STATED nodes
    candidate_ids = [nid for nid in visited if graph.nodes[nid].get("visibility") != "never_stated"]

    hits = vector_store.similarity_search_with_score(query_embedding, filter={"item_id": {"$in": candidate_ids}}, k=top_k)

    return sorted([
        GraphRAGResult(
            node_id=doc.metadata["item_id"],
            node_type=graph.nodes[doc.metadata["item_id"]].get("node_type", ""),
            content=doc.page_content,
            path_from_anchor=visited[doc.metadata["item_id"]][0],
            edge_types_traversed=[],
            relevance_score=0.7 * vec_score + 0.3 * visited[doc.metadata["item_id"]][1],
        ) for doc, vec_score in hits
    ], key=lambda r: r.relevance_score, reverse=True)
```

**Edge type weight guidance:**

| Edge type | Weight | Rationale |
|---|---|---|
| `DEPENDENCY` | 1.0 | Hard requirement |
| `REQUIRES` | 1.0 | Hard requirement |
| `FEEDS_INTO` | 0.9 | Data-flow successor |
| `CONSISTENCY` | 0.8 | Shared-input constraint |
| `ENABLES` | 0.6 | Optional pull-through |
| `CONFLICTS` | 0.7 | Minefield signal |
| `OVERRIDES` | 0.5 | Include both ends or neither |