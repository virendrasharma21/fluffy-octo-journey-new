#!/usr/bin/env python3
"""
rag_server.py — Tracer III RAG API Server.

Endpoints:
  POST /search              Unified search with SearchConfig
  POST /search/batch        List of queries → list of result lists
  POST /search/ircot        Agentic multi-hop IRCoT query
  GET  /chunk/{chunk_id}    Full chunk + parent text + metadata
  GET  /proposition/{id}    Single proposition + provenance
  GET  /raptor/{node_id}    RAPTOR node summary + children
  GET  /explain/{func_name} Function + graph neighbours + grounded chunks
  GET  /stats               Index stats

Usage:
    python scripts/rag_server.py [--port 8765]
    uv run python scripts/rag_server.py
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "python"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from python.tracer_kb.retrieval.retriever import Retriever, ChunkHit, rrf_merge
from python.tracer_kb.retrieval.ircot import IRCoTAgent

app = FastAPI(
    title="Tracer III RAG API",
    description="God-tier semantic search over financial textbooks.",
    version="3.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy singleton
_retriever: Retriever | None = None

def get_retriever() -> Retriever:
    global _retriever
    if _retriever is None:
        _retriever = Retriever(
            repo_root=REPO_ROOT,
            lancedb_dir=REPO_ROOT / "lancedb",
        )
    return _retriever

# ─── Request / Response models ────────────────────────────────────────────────

class SearchConfig(BaseModel):
    query: str
    table: str = Field("chunks", description="chunks | propositions | raptor_nodes | functions")
    top_k: int = 5
    threshold: float = 0.0
    hybrid: bool = False
    graph: bool = False
    hop_depth: int = 1
    raptor: bool = False
    raptor_level: int = 1
    multi_query: bool = False
    hyde: bool = False
    ircot: bool = False
    rerank: bool = False
    chunk_type: str | None = None
    domain: str | None = None
    return_parent: bool = False

class HitOut(BaseModel):
    chunk_id: str
    parent_id: str
    source: str
    pages: list[int]
    text: str
    parent_text: str
    chunk_type: str
    section: str | None
    score: float
    vector_score: float
    bm25_score: float
    rerank_score: float
    citation: str

class IRCoTRequest(BaseModel):
    query: str
    max_iterations: int = 6

class IRCoTResponse(BaseModel):
    query: str
    final_answer: str
    steps: list[dict[str, Any]]
    citations: list[str]

class BatchSearchRequest(BaseModel):
    queries: list[str]
    config: SearchConfig

# ─── Converters ───────────────────────────────────────────────────────────────

def _hit_to_out(h: ChunkHit) -> HitOut:
    return HitOut(
        chunk_id=h.chunk_id, parent_id=h.parent_id, source=h.source,
        pages=h.pages, text=h.text, parent_text=h.parent_text,
        chunk_type=h.chunk_type, section=h.section,
        score=h.score, vector_score=h.vector_score,
        bm25_score=h.bm25_score, rerank_score=h.rerank_score,
        citation=h.citation,
    )

async def _run_search(cfg: SearchConfig) -> list[ChunkHit]:
    r = get_retriever()
    hits: list[ChunkHit]

    if cfg.multi_query:
        hits = await r.multi_query_search(cfg.query, top_k=cfg.top_k)
    elif cfg.graph:
        hits = await r.graph_search(cfg.query, top_k=cfg.top_k, hop_depth=cfg.hop_depth)
    elif cfg.hybrid:
        hits = await r.hybrid_search(cfg.query, top_k=cfg.top_k * 2, chunk_type=cfg.chunk_type)
        if cfg.rerank:
            hits = await r.rerank(cfg.query, hits, top_k=cfg.top_k)
        else:
            hits = hits[:cfg.top_k]
    else:
        hits = await r.search_chunks(
            cfg.query, top_k=cfg.top_k, threshold=cfg.threshold,
            chunk_type=cfg.chunk_type, return_parent=cfg.return_parent,
        )
        if cfg.rerank and hits:
            hits = await r.rerank(cfg.query, hits, top_k=cfg.top_k)

    return hits

# ─── Endpoints ────────────────────────────────────────────────────────────────

@app.post("/search", response_model=list[HitOut])
async def search(cfg: SearchConfig) -> list[HitOut]:
    if cfg.ircot:
        raise HTTPException(400, "Use POST /search/ircot for IRCoT queries")
    if cfg.raptor:
        r = get_retriever()
        rhits = await r.search_raptor(cfg.query, level=cfg.raptor_level, top_k=cfg.top_k)
        # Convert RaptorHit to HitOut-like dicts; not strictly HitOut but close
        return [HitOut(
            chunk_id=h.node_id, parent_id="", source=h.source,
            pages=[], text=h.summary, parent_text="",
            chunk_type="raptor", section=None,
            score=h.score, vector_score=h.score,
            bm25_score=0.0, rerank_score=0.0,
            citation=h.source,
        ) for h in rhits]
    if cfg.table == "propositions":
        r = get_retriever()
        phits = await r.search_propositions(cfg.query, top_k=cfg.top_k, threshold=cfg.threshold)
        return [HitOut(
            chunk_id=p.prop_id, parent_id=p.chunk_id, source="",
            pages=[], text=p.text, parent_text="",
            chunk_type="proposition", section=None,
            score=p.score, vector_score=p.score,
            bm25_score=0.0, rerank_score=0.0,
            citation=p.citation,
        ) for p in phits]
    if cfg.table == "functions":
        r = get_retriever()
        fhits = await r.search_functions(cfg.query, top_k=cfg.top_k, domain=cfg.domain)
        return [HitOut(
            chunk_id=f.func_name, parent_id="", source=f.domain,
            pages=[], text=f.description, parent_text="",
            chunk_type="function", section=None,
            score=f.score, vector_score=f.score,
            bm25_score=0.0, rerank_score=0.0,
            citation=f.func_name,
        ) for f in fhits]

    hits = await _run_search(cfg)
    return [_hit_to_out(h) for h in hits]

@app.post("/search/batch", response_model=list[list[HitOut]])
async def search_batch(req: BatchSearchRequest) -> list[list[HitOut]]:
    tasks = []
    for q in req.queries:
        cfg = req.config.model_copy(update={"query": q})
        tasks.append(_run_search(cfg))
    results = await asyncio.gather(*tasks)
    return [[_hit_to_out(h) for h in hits] for hits in results]

@app.post("/search/ircot", response_model=IRCoTResponse)
async def search_ircot(req: IRCoTRequest) -> IRCoTResponse:
    r = get_retriever()
    agent = IRCoTAgent(r, max_iterations=req.max_iterations)
    result = await agent.run(req.query)
    return IRCoTResponse(
        query=result.query,
        final_answer=result.final_answer,
        steps=result.steps,
        citations=result.citations,
    )

@app.get("/chunk/{chunk_id}")
async def get_chunk(chunk_id: str) -> dict[str, Any]:
    r = get_retriever()
    if "chunks" not in r.db.list_tables():
        raise HTTPException(404, "chunks table not found")
    tbl = r.db.open_table("chunks")
    rows = tbl.search(None).where(f"chunk_id = '{chunk_id}'").limit(1).to_list()
    if not rows:
        raise HTTPException(404, f"Chunk {chunk_id!r} not found")
    return dict(rows[0])

@app.get("/proposition/{prop_id}")
async def get_proposition(prop_id: str) -> dict[str, Any]:
    r = get_retriever()
    if "propositions" not in r.db.list_tables():
        raise HTTPException(404, "propositions table not found")
    tbl = r.db.open_table("propositions")
    rows = tbl.search(None).where(f"prop_id = '{prop_id}'").limit(1).to_list()
    if not rows:
        raise HTTPException(404, f"Proposition {prop_id!r} not found")
    return dict(rows[0])

@app.get("/raptor/{node_id}")
async def get_raptor_node(node_id: str) -> dict[str, Any]:
    r = get_retriever()
    if "raptor_nodes" not in r.db.list_tables():
        raise HTTPException(404, "raptor_nodes table not found")
    tbl = r.db.open_table("raptor_nodes")
    rows = tbl.search(None).where(f"node_id = '{node_id}'").limit(1).to_list()
    if not rows:
        raise HTTPException(404, f"RAPTOR node {node_id!r} not found")
    return dict(rows[0])

@app.get("/explain/{func_name}")
async def explain_function(func_name: str) -> dict[str, Any]:
    r = get_retriever()
    func_hits = await r.search_functions(func_name, top_k=1)
    chunk_hits = await r.graph_search(func_name, top_k=8, hop_depth=2)
    func_info = {"func_name": func_hits[0].func_name, "domain": func_hits[0].domain,
                 "description": func_hits[0].description} if func_hits else {}
    return {
        "function": func_info,
        "grounded_chunks": [_hit_to_out(h).model_dump() for h in chunk_hits],
    }

@app.get("/stats")
async def stats() -> dict[str, Any]:
    r = get_retriever()
    tables: dict[str, int] = {}
    for t in r.db.list_tables():
        try:
            tables[t] = r.db.open_table(t).count_rows()
        except Exception:
            tables[t] = -1

    bm25_path = REPO_ROOT / "lancedb" / "bm25_index.pkl"
    return {
        "tables": tables,
        "embed_model": "qwen/qwen3-embedding-8b",
        "embed_dim": 4096,
        "bm25_built": bm25_path.exists(),
        "bm25_size_mb": round(bm25_path.stat().st_size / 1_048_576, 2) if bm25_path.exists() else 0,
        "lancedb_dir": str(REPO_ROOT / "lancedb"),
    }

# ─── Entry ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="0.0.0.0")
    args = ap.parse_args()
    print(f"Starting Tracer III RAG Server on {args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
