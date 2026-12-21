#!/usr/bin/env python3
"""Retriever sidecar — HTTP wrapper around python/tracer_kb/retrieval/retriever.py.

Exposes the existing hybrid_search / rerank / corrective_search methods
over HTTP so the Go dkg_rag fan-out service can drive them without
reimplementing the retrieval logic. This is the "genius move" architecture
from the plan: Go handles rate limits and fan-out, Python handles actual
retrieval via the already-written Retriever class.

Endpoints:

  POST /retrieve
    body: {
      "query": str,
      "top_k": int = 10,
      "tier": "B" | "C" = "B",            # B = hybrid_search, C = graph_search
      "rerank": bool = False,
      "chunk_type": str | null = null,
    }
    response: {
      "hits": [
        {chunk_id, text, parent_text, source, pages, citation,
         score, vector_score, bm25_score, rerank_score}
      ],
      "cost_usd_est": float,
      "wall_ms": float
    }

  POST /embed
    body: { "texts": list[str], "prefix": "query"|"doc"|"func"|"prop" }
    response: { "embeddings": list[list[float]], "cost_usd_est": float }

  GET /health
    response: {
      "status": "ok",
      "embed_stats": {...},
      "retriever_ready": bool,
      "lancedb_tables": list[str]
    }

  GET /stats
    response: {
      "cumulative_cost_usd_est": float,
      "embed_calls": int,
      "retrieve_calls": int,
      "uptime_seconds": float
    }

Run:
  uv run python scripts/retriever_sidecar.py --port 8790
"""

from __future__ import annotations

import argparse
import asyncio
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "python"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn

from python.tracer_kb.enrichment.embed_client import (
    DOC_PREFIX,
    EmbedClient,
    FUNC_PREFIX,
    PROP_PREFIX,
    QUERY_PREFIX,
)
from python.tracer_kb.retrieval.retriever import Retriever


PREFIX_MAP = {
    "query": QUERY_PREFIX,
    "doc": DOC_PREFIX,
    "func": FUNC_PREFIX,
    "prop": PROP_PREFIX,
}


class RetrieveRequest(BaseModel):
    query: str
    top_k: int = 10
    tier: str = "B"  # "B" (hybrid_search) or "C" (graph_search)
    rerank: bool = False
    chunk_type: str | None = None


class HitOut(BaseModel):
    chunk_id: str
    source: str
    pages: list[int] = Field(default_factory=list)
    text: str
    parent_text: str = ""
    chunk_type: str = "text"
    citation: str = ""
    score: float = 0.0
    vector_score: float = 0.0
    bm25_score: float = 0.0
    rerank_score: float = 0.0


class RetrieveResponse(BaseModel):
    hits: list[HitOut]
    cost_usd_est: float
    wall_ms: float


class EmbedRequest(BaseModel):
    texts: list[str]
    prefix: str = "query"  # "query" | "doc" | "func" | "prop"


class EmbedResponse(BaseModel):
    embeddings: list[list[float]]
    cost_usd_est: float
    wall_ms: float


class HealthResponse(BaseModel):
    status: str
    retriever_ready: bool
    lancedb_tables: list[str]
    embed_stats: dict[str, Any]


class StatsResponse(BaseModel):
    cumulative_cost_usd_est: float
    embed_calls: int
    retrieve_calls: int
    uptime_seconds: float


class SidecarState:
    def __init__(self):
        self.retriever: Retriever | None = None
        self.embed_client: EmbedClient | None = None
        self.started_at: float = time.time()
        self.retrieve_calls: int = 0
        self.embed_calls: int = 0
        self.cumulative_cost: float = 0.0


state = SidecarState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    state.retriever = Retriever()
    state.embed_client = EmbedClient()
    yield


app = FastAPI(
    title="DKG Retriever Sidecar",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    if state.retriever is None:
        raise HTTPException(status_code=503, detail="retriever not initialized")
    try:
        tables = sorted(state.retriever.db.table_names())
    except Exception:
        try:
            tables = sorted(list(state.retriever.db.list_tables()))
        except Exception:
            tables = []
    return HealthResponse(
        status="ok",
        retriever_ready=True,
        lancedb_tables=tables,
        embed_stats=state.embed_client.stats.to_dict() if state.embed_client else {},
    )


@app.get("/stats", response_model=StatsResponse)
async def stats() -> StatsResponse:
    return StatsResponse(
        cumulative_cost_usd_est=state.cumulative_cost,
        embed_calls=state.embed_calls,
        retrieve_calls=state.retrieve_calls,
        uptime_seconds=time.time() - state.started_at,
    )


@app.post("/embed", response_model=EmbedResponse)
async def embed(req: EmbedRequest) -> EmbedResponse:
    if state.embed_client is None:
        raise HTTPException(status_code=503, detail="embed client not initialized")
    prefix = PREFIX_MAP.get(req.prefix, QUERY_PREFIX)
    t0 = time.perf_counter()
    embeddings = await state.embed_client.embed_batch(req.texts, prefix=prefix)
    wall_ms = (time.perf_counter() - t0) * 1000
    state.embed_calls += 1
    cost = state.embed_client.stats.total_cost_usd_est
    delta = cost - state.cumulative_cost
    state.cumulative_cost = cost
    return EmbedResponse(
        embeddings=embeddings,
        cost_usd_est=delta,
        wall_ms=wall_ms,
    )


def _hit_to_out(h: Any) -> HitOut:
    return HitOut(
        chunk_id=h.chunk_id,
        source=h.source,
        pages=list(h.pages or []),
        text=h.text,
        parent_text=h.parent_text or "",
        chunk_type=h.chunk_type or "text",
        citation=h.citation or "",
        score=float(h.score),
        vector_score=float(getattr(h, "vector_score", 0.0)),
        bm25_score=float(getattr(h, "bm25_score", 0.0)),
        rerank_score=float(getattr(h, "rerank_score", 0.0)),
    )


@app.post("/retrieve", response_model=RetrieveResponse)
async def retrieve(req: RetrieveRequest) -> RetrieveResponse:
    if state.retriever is None:
        raise HTTPException(status_code=503, detail="retriever not initialized")
    t0 = time.perf_counter()
    try:
        if req.tier == "C":
            hits = await state.retriever.graph_search(req.query, top_k=req.top_k)
        else:
            hits = await state.retriever.hybrid_search(
                req.query, top_k=req.top_k, chunk_type=req.chunk_type
            )
        if req.rerank:
            hits = await state.retriever.rerank(req.query, hits, top_k=req.top_k)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"retrieve failed: {exc}")
    wall_ms = (time.perf_counter() - t0) * 1000
    state.retrieve_calls += 1
    cost = (
        state.embed_client.stats.total_cost_usd_est
        if state.embed_client is not None
        else 0.0
    )
    delta = cost - state.cumulative_cost
    state.cumulative_cost = cost
    return RetrieveResponse(
        hits=[_hit_to_out(h) for h in hits],
        cost_usd_est=delta,
        wall_ms=wall_ms,
    )


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8790)
    args = p.parse_args()
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
    return 0


if __name__ == "__main__":
    sys.exit(main())
