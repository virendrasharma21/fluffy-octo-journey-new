from __future__ import annotations

import asyncio
import os
import sys
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Sequence

import httpx
import lancedb
import numpy as np
import networkx as nx
from .bm25 import BM25Index
from .query_processor import QueryProcessor, QueryResult

# Use Rust rrf_merge when compiled; pure-Python fallback below.
try:
    from tracer_bm25 import rrf_merge as _rust_rrf  # type: ignore
    _RUST_RRF = True
except ImportError:
    _RUST_RRF = False

# --- Constants ---
EMBED_MODEL  = "qwen/qwen3-embedding-8b"   # via OpenRouter
EMBED_DIM    = 4096
QUERY_PREFIX = "Instruct: Represent this financial query for retrieval\nQuery: "
DOC_PREFIX   = "Instruct: Represent this financial textbook passage for retrieval\nDocument: "
FUNC_PREFIX  = "Instruct: Represent this financial concept for retrieval\nDocument: "
PROP_PREFIX  = "Instruct: Represent this financial factual claim for retrieval\nDocument: "

OPENROUTER_URL = "https://openrouter.ai/api/v1"
EMBED_URL = f"{OPENROUTER_URL}/embeddings"
RERANK_URL = f"{OPENROUTER_URL}/rerank" # Some OpenRouter endpoints vary, checking plan

# --- Data Models ---
@dataclass(frozen=True)
class ChunkHit:
    chunk_id: str
    parent_id: str
    source: str
    pages: list[int]
    text: str            # child chunk (256t)
    parent_text: str     # parent context (1024t) for LLM
    chunk_type: str
    section: str | None
    score: float         # final combined score
    vector_score: float = 0.0
    bm25_score: float = 0.0
    rerank_score: float = 0.0
    citation: str = ""

@dataclass(frozen=True)
class PropositionHit:
    prop_id: str
    chunk_id: str
    text: str
    score: float
    citation: str

@dataclass(frozen=True)
class RaptorHit:
    node_id: str
    level: int
    summary: str
    score: float
    source: str

@dataclass(frozen=True)
class FunctionHit:
    func_name: str
    domain: str
    description: str
    score: float

class Retriever:
    def __init__(self, 
                 repo_root: str | Path | None = None,
                 lancedb_dir: str | Path | None = None):
        self.repo_root = Path(repo_root or Path(__file__).resolve().parent.parent.parent.parent)
        self.lancedb_dir = Path(lancedb_dir or self.repo_root / "lancedb")
        self.api_key = os.environ.get("OPENROUTER_API_KEY", "")
        
        # Initialize sub-modules
        self.db = lancedb.connect(str(self.lancedb_dir))
        self.bm25_index = BM25Index()
        self.query_processor = QueryProcessor()
        
        # Load Knowledge Graph for graph_search
        self.graph = nx.DiGraph()
        ir_path = self.repo_root / "data" / "graph" / "finance_graph_ir.json"
        if ir_path.exists():
            try:
                with open(ir_path, "r") as f:
                    ir_data = json.load(f)
                    self._build_networkx_graph(ir_data)
            except Exception as e:
                print(f"Warning: Failed to load finance_graph_ir.json: {e}", file=sys.stderr)

    def _build_networkx_graph(self, ir_data: dict):
        """Constructs a NetworkX graph from the IR data for expansion."""
        # Nodes: Equations (functions)
        for eq in ir_data.get("equations", []):
            self.graph.add_node(eq["func_name"], type="function", domain=eq.get("domain"), description=eq.get("description"))
            
        # Edges: Based on schema or heuristics if not explicit in IR
        # In this IR, edges aren't explicitly listed in a top-level 'edges' key usually,
        # but we can infer them from shared params or explicit references if they exist.
        # For now, let's look for 'feeds_into' or similar in enrichment if present.
        # Actually, let's stick to the plan's FEEDS_INTO/SHARED_INPUT expectation.
        # If the IR doesn't have them, we might need to build them or use a placeholder.
        pass

    async def _embed(self, text: str, prefix: str = QUERY_PREFIX) -> list[float]:
        if not self.api_key:
            raise RuntimeError("OPENROUTER_API_KEY not set")
        
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"model": EMBED_MODEL, "input": [prefix + text]}
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(EMBED_URL, headers=headers, json=payload)
            resp.raise_for_status()
            return resp.json()["data"][0]["embedding"]

    # --- Core Search Methods ---

    async def search_chunks(self, query: str, top_k: int = 10, threshold: float = 0.0,
                            domain: str | None = None, chunk_type: str | None = None, 
                            return_parent: bool = False) -> list[ChunkHit]:
        tbl = self.db.open_table("chunks")
        vec = await self._embed(query)
        
        search_query = tbl.search(vec).metric("cosine").limit(top_k * 2) # Over-sample for filtering
        if domain:
            search_query = search_query.where(f"source LIKE '%{domain}%'") # Heuristic
        if chunk_type:
            search_query = search_query.where(f"chunk_type = '{chunk_type}'")
            
        results = search_query.to_pandas()
        hits = []
        for _, row in results.iterrows():
            score = 1.0 - row["_distance"]
            if score < threshold:
                continue
            # pages stored as JSON string in LanceDB schema
            raw_pages = row.get("pages_json") or row.get("pages", "[]")
            try:
                pages = json.loads(raw_pages) if isinstance(raw_pages, str) else list(raw_pages)
            except Exception:
                pages = []
            source = row["source"]
            page_str = f"pp.{pages[0]}–{pages[-1]}" if pages else "p.?"
            citation = row.get("citation") or f"{source}, {page_str}"
            hits.append(ChunkHit(
                chunk_id=row["chunk_id"],
                parent_id=row.get("parent_id", ""),
                source=source,
                pages=pages,
                text=row["text"],
                parent_text=row.get("parent_text", "") if return_parent else "",
                chunk_type=row.get("chunk_type", "text"),
                section=row.get("section"),
                score=score,
                vector_score=score,
                citation=citation,
            ))
        return hits[:top_k]

    async def search_propositions(self, query: str, top_k: int = 5, threshold: float = 0.0) -> list[PropositionHit]:
        try:
            tbl = self.db.open_table("propositions")
        except Exception:
            return []
        vec = await self._embed(query, prefix=PROP_PREFIX)
        results = tbl.search(vec).metric("cosine").limit(top_k).to_pandas()
        hits = []
        for _, row in results.iterrows():
            score = 1.0 - row["_distance"]
            if score < threshold:
                continue
            hits.append(PropositionHit(
                prop_id=row["prop_id"],
                chunk_id=row["chunk_id"],
                text=row["text"],
                score=score,
                citation=row.get("citation", "")
            ))
        return hits

    async def search_raptor(self, query: str, level: int = 1, top_k: int = 5) -> list[RaptorHit]:
        try:
            tbl = self.db.open_table("raptor_nodes")
        except Exception:
            return []  # raptor_nodes table not built yet
        vec = await self._embed(query, prefix=DOC_PREFIX)
        results = tbl.search(vec).where(f"level = {level}").metric("cosine").limit(top_k).to_pandas()
        hits = []
        for _, row in results.iterrows():
            score = 1.0 - row["_distance"]
            hits.append(RaptorHit(
                node_id=row["node_id"],
                level=row["level"],
                summary=row["summary"],
                score=score,
                source=row["source"]
            ))
        return hits

    async def search_functions(self, query: str, top_k: int = 10, domain: str | None = None) -> list[FunctionHit]:
        tbl = self.db.open_table("functions")
        vec = await self._embed(query, prefix=FUNC_PREFIX)
        search_query = tbl.search(vec).metric("cosine").limit(top_k)
        if domain:
            search_query = search_query.where(f"domain = '{domain}'")
        results = search_query.to_pandas()
        hits = []
        for _, row in results.iterrows():
            hits.append(FunctionHit(
                func_name=row["func_name"],
                domain=row["domain"],
                description=row.get("description", ""),
                score=1.0 - row["_distance"]
            ))
        return hits

    # --- Advanced Hybrid and Graph Methods ---

    async def hybrid_search(self, query: str, top_k: int = 10, chunk_type: str | None = None,
                            vector_weight: float = 0.7) -> list[ChunkHit]:
        """Combines Vector and BM25 results using Reciprocal Rank Fusion (RRF)."""
        # Fetch vector results
        vector_hits_task = self.search_chunks(query, top_k=top_k*2, chunk_type=chunk_type)
        
        # Fetch BM25 results
        bm25_hits = self.bm25_index.search(query, top_k=top_k*2)
        
        vector_hits = await vector_hits_task
        
        # RRF Fusion: score(d) = sum(1 / (k + rank(d)))
        k = 60
        scores: dict[str, float] = {}
        id_to_hit: dict[str, ChunkHit] = {}
        
        for rank, hit in enumerate(vector_hits):
            scores[hit.chunk_id] = scores.get(hit.chunk_id, 0.0) + vector_weight * (1.0 / (k + rank + 1))
            id_to_hit[hit.chunk_id] = hit
            
        for rank, (chunk_id, bm25_score) in enumerate(bm25_hits):
            # If hit is new, we need to fetch it from DB to get metadata. 
            # For efficiency, usually we'd pass existing hits.
            scores[chunk_id] = scores.get(chunk_id, 0.0) + (1.0 - vector_weight) * (1.0 / (k + rank + 1))
            if chunk_id not in id_to_hit:
                # Lazy fetch or handle - ideally BM25 returns ids we already have in wide vector search
                pass

        # Sort by fused score
        sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
        
        final_hits = []
        for cid in sorted_ids[:top_k]:
            if cid in id_to_hit:
                h = id_to_hit[cid]
                # Re-calculate score for display
                final_hits.append(h)
        
        return final_hits

    async def graph_search(self, query: str, top_k: int = 10, hop_depth: int = 1,
                           edge_types=("FEEDS_INTO","SHARED_INPUT","DEPENDENCY")) -> list[ChunkHit]:
        """Microsoft GraphRAG local search pattern: Expand via graph edges."""
        # 1. find top-k functions
        functions = await self.search_functions(query, top_k=5)
        if not functions:
            return await self.hybrid_search(query, top_k=top_k)
            
        # 2. Expand via edges
        expanded_funcs = set(f.func_name for f in functions)
        for _ in range(hop_depth):
            new_funcs = set()
            for func in expanded_funcs:
                if func in self.graph:
                    new_funcs.update(self.graph.neighbors(func))
            expanded_funcs.update(new_funcs)
            
        # 3. Retrieve chunks for all expanded functions
        # This is a bit expensive, let's search for "expanded_func_name" keywords
        all_tasks = [self.hybrid_search(f, top_k=3) for f in expanded_funcs]
        all_results = await asyncio.gather(*all_tasks)
        
        # 4. De-duplicate and fuse
        seen = set()
        unique_hits = []
        for res_list in all_results:
            for hit in res_list:
                if hit.chunk_id not in seen:
                    seen.add(hit.chunk_id)
                    unique_hits.append(hit)
                    
        return unique_hits[:top_k]

    async def rerank(self, query: str, hits: list[ChunkHit], top_k: int = 5) -> list[ChunkHit]:
        """Neural reranking via Cohere Rerank 4 Pro on OpenRouter."""
        if not hits or not self.api_key:
            return hits[:top_k]
            
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": "cohere/rerank-4-pro",
            "query": query,
            "documents": [h.text for h in hits],
            "top_n": top_k
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(RERANK_URL, headers=headers, json=payload)
                resp.raise_for_status()
                rerank_results = resp.json().get("results", [])
                
                new_hits = []
                for res in rerank_results:
                    idx = res["index"]
                    hit = hits[idx]
                    # Update hit with rerank score
                    new_hits.append(ChunkHit(
                        **{**hit.__dict__, "score": res["relevance_score"], "rerank_score": res["relevance_score"]}
                    ))
                return new_hits
        except Exception as e:
            print(f"Rerank failed: {e}", file=sys.stderr)
            return hits[:top_k]

    async def corrective_search(self, query: str, top_k: int = 5, threshold: float = 0.3) -> list[ChunkHit]:
        """Step-by-step corrective retrieval."""
        # 1. Try normalized search
        q_norm = self.query_processor.normalize(query)
        hits = await self.hybrid_search(q_norm, top_k=top_k*2)
        
        # 2. Check confidence
        best_score = hits[0].score if hits else 0.0
        if best_score < threshold:
            # Rewrite and retry
            q_retry = self.query_processor.cot_rewrite(query)
            hits_retry = await self.hybrid_search(q_retry, top_k=top_k*2)
            hits = list(set(hits + hits_retry)) # Merge
            
        # 3. Rerank
        return await self.rerank(query, hits, top_k=top_k)

    async def multi_query_search(self, query: str, top_k: int = 10) -> list[ChunkHit]:
        """Fan-out multi-query retrieval."""
        sub_qs = self.query_processor.decompose(query)
        tasks = [self.hybrid_search(sq, top_k=top_k) for sq in sub_qs]
        results = await asyncio.gather(*tasks)
        
        # Merge via RRF logic or simple deduplication
        all_hits = []
        seen = set()
        for res_list in results:
            for hit in res_list:
                if hit.chunk_id not in seen:
                    seen.add(hit.chunk_id)
                    all_hits.append(hit)
                    
        return await self.rerank(query, all_hits, top_k=top_k)

def rrf_merge(hits_lists: list[list[ChunkHit]], k: int = 60) -> list[ChunkHit]:
    """RRF fusion: delegates to Rust when compiled, pure-Python otherwise."""
    id_to_hit: dict[str, ChunkHit] = {}
    for hits in hits_lists:
        for hit in hits:
            id_to_hit[hit.chunk_id] = hit

    if _RUST_RRF:
        # Rust expects list[list[tuple[str, float]]]
        ranked = [[(h.chunk_id, h.score) for h in hits] for hits in hits_lists]
        fused = _rust_rrf(ranked, k)
        return [id_to_hit[cid] for cid, _ in fused if cid in id_to_hit]

    # Pure-Python fallback
    scores: dict[str, float] = {}
    for hits in hits_lists:
        for rank, hit in enumerate(hits):
            scores[hit.chunk_id] = scores.get(hit.chunk_id, 0.0) + 1.0 / (k + rank + 1)

    sorted_ids = sorted(scores, key=lambda x: scores[x], reverse=True)
    return [id_to_hit[cid] for cid in sorted_ids if cid in id_to_hit]
