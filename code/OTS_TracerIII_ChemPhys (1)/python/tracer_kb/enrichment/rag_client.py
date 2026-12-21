"""HTTP client for the retriever sidecar (scripts/retriever_sidecar.py).

The sidecar runs at localhost:8790 and exposes /retrieve and /embed endpoints
wrapping the Python Retriever class. This client handles connection failures
gracefully — if the sidecar is down, retrieve() returns an empty list with a
warning rather than crashing the enrichment loop.

Usage:

    rag = RagClient()
    hits = await rag.retrieve("risk-free rate definition", top_k=8)
    for h in hits:
        print(h.score, h.text[:80])
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

import httpx

_DEFAULT_SIDECAR_URL = "http://127.0.0.1:8790"
_DEFAULT_TIMEOUT = 30.0


@dataclass
class RagHit:
    chunk_id: str
    source: str
    pages: list[int]
    text: str
    parent_text: str
    chunk_type: str
    citation: str
    score: float
    vector_score: float
    bm25_score: float
    rerank_score: float

    def as_context_block(self, max_chars: int = 800) -> str:
        """Format as a compact context block for LLM prompts."""
        src = self.citation or self.source
        text = self.text[:max_chars]
        if len(self.text) > max_chars:
            text += "…"
        return f"[source: {src}, score={self.score:.3f}]\n{text}"


class RagClient:
    def __init__(
        self,
        base_url: str = _DEFAULT_SIDECAR_URL,
        timeout: float = _DEFAULT_TIMEOUT,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def retrieve(
        self,
        query: str,
        top_k: int = 10,
        tier: str = "B",
        rerank: bool = False,
        chunk_type: str | None = None,
    ) -> list[RagHit]:
        """Retrieve hits from the sidecar.

        Returns empty list if the sidecar is unreachable. Callers should
        handle empty hits gracefully (fall back to LLM-only enrichment).
        """
        body: dict[str, Any] = {
            "query": query,
            "top_k": top_k,
            "tier": tier,
            "rerank": rerank,
        }
        if chunk_type is not None:
            body["chunk_type"] = chunk_type

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as http:
                resp = await http.post(f"{self.base_url}/retrieve", json=body)
                resp.raise_for_status()
                data = resp.json()
                return [self._parse_hit(h) for h in data.get("hits", [])]
        except (httpx.ConnectError, httpx.TimeoutException):
            return []  # Sidecar down — caller handles gracefully
        except Exception as exc:
            # Log but don't crash
            import warnings
            warnings.warn(f"RagClient.retrieve error: {exc}", stacklevel=2)
            return []

    async def health(self) -> bool:
        """Return True if the sidecar is reachable and reports ready."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as http:
                resp = await http.get(f"{self.base_url}/health")
                return resp.status_code == 200
        except Exception:
            return False

    @staticmethod
    def _parse_hit(h: dict[str, Any]) -> RagHit:
        return RagHit(
            chunk_id=h.get("chunk_id", ""),
            source=h.get("source", ""),
            pages=list(h.get("pages", [])),
            text=h.get("text", ""),
            parent_text=h.get("parent_text", ""),
            chunk_type=h.get("chunk_type", "text"),
            citation=h.get("citation", ""),
            score=float(h.get("score", 0.0)),
            vector_score=float(h.get("vector_score", 0.0)),
            bm25_score=float(h.get("bm25_score", 0.0)),
            rerank_score=float(h.get("rerank_score", 0.0)),
        )

    def format_context(
        self,
        hits: list[RagHit],
        max_chunks: int = 8,
        max_chars_per_chunk: int = 800,
    ) -> str:
        """Format hits into a context block suitable for LLM prompts."""
        if not hits:
            return "(no RAG context available)"
        chunks = hits[:max_chunks]
        blocks = [h.as_context_block(max_chars_per_chunk) for h in chunks]
        return "\n\n".join(blocks)
