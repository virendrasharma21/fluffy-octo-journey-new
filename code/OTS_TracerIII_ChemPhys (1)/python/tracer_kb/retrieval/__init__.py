"""tracer_kb.retrieval — God-tier RAG subsystem.

Modules are imported lazily to avoid circular imports and optional-dependency
failures when only a subset of modules is needed.
"""
from __future__ import annotations

__all__ = [
    "Chunk", "Chunker",
    "Raptor",
    "PropositionExtractor",
    "BM25Index",
    "QueryProcessor", "QueryAnalysis", "QueryResult",
    "Retriever", "ChunkHit", "PropositionHit", "RaptorHit", "FunctionHit", "rrf_merge",
    "IRCoTAgent", "IRCoTResult",
]

def __getattr__(name: str):  # noqa: N807 — lazy loading
    if name in ("Chunk", "Chunker"):
        from .chunker import Chunk, Chunker
        return {"Chunk": Chunk, "Chunker": Chunker}[name]
    if name == "Raptor":
        from .raptor import Raptor
        return Raptor
    if name == "PropositionExtractor":
        from .propositions import PropositionExtractor
        return PropositionExtractor
    if name == "BM25Index":
        from .bm25 import BM25Index
        return BM25Index
    if name in ("QueryProcessor", "QueryAnalysis", "QueryResult"):
        from .query_processor import QueryProcessor, QueryAnalysis, QueryResult
        return {"QueryProcessor": QueryProcessor, "QueryAnalysis": QueryAnalysis, "QueryResult": QueryResult}[name]
    if name in ("Retriever", "ChunkHit", "PropositionHit", "RaptorHit", "FunctionHit", "rrf_merge"):
        from .retriever import Retriever, ChunkHit, PropositionHit, RaptorHit, FunctionHit, rrf_merge
        return {"Retriever": Retriever, "ChunkHit": ChunkHit, "PropositionHit": PropositionHit,
                "RaptorHit": RaptorHit, "FunctionHit": FunctionHit, "rrf_merge": rrf_merge}[name]
    if name in ("IRCoTAgent", "IRCoTResult"):
        from .ircot import IRCoTAgent, IRCoTResult
        return {"IRCoTAgent": IRCoTAgent, "IRCoTResult": IRCoTResult}[name]
    raise AttributeError(f"module 'tracer_kb.retrieval' has no attribute {name!r}")
