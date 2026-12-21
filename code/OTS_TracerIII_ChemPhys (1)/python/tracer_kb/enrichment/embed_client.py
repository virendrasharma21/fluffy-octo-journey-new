"""OpenRouter embedding client — batch-first, cost-tracking, rate-limited.

Shared by pass 0 (bulk embedding the DKG) and the retriever sidecar (single-
query embeddings during the enrichment loop). One place to change the model,
one place to enforce rate limits, one place to track cost.

This client deliberately does not manage its own API key rotation, retry
policy beyond a simple backoff, or circuit breaker — those belong in the
Go fan-out service. The client's job is narrow: take a list of texts with
a given instruction prefix, return a list of embeddings, log the cost, and
fail fast if something goes wrong.

Prefixes follow the existing convention in
`python/tracer_kb/retrieval/retriever.py`:

    QUERY_PREFIX = "Instruct: Represent this financial query for retrieval\\nQuery: "
    DOC_PREFIX   = "Instruct: Represent this financial textbook passage for retrieval\\nDocument: "
    FUNC_PREFIX  = "Instruct: Represent this financial concept for retrieval\\nDocument: "
    PROP_PREFIX  = "Instruct: Represent this financial factual claim for retrieval\\nDocument: "

For DKG nodes, pass 0 uses FUNC_PREFIX for equations and for variables
because both are "financial concepts" in the retrieval sense.
"""

from __future__ import annotations

import asyncio
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

import httpx
from dotenv import load_dotenv

# Load .env from the repo root if it exists, so OPENROUTER_API_KEY etc. are
# available without requiring callers to export them manually. This mirrors
# what scripts/rag_server.py and other existing entry points already do.
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_DOTENV_PATH = _REPO_ROOT / ".env"
if _DOTENV_PATH.exists():
    load_dotenv(_DOTENV_PATH, override=False)

EMBED_MODEL_DEFAULT = "qwen/qwen3-embedding-8b"
EMBED_DIM = 4096
EMBED_URL = "https://openrouter.ai/api/v1/embeddings"
DEFAULT_BATCH_SIZE = 32

# Instruction prefixes, kept in sync with retriever.py.
QUERY_PREFIX = "Instruct: Represent this financial query for retrieval\nQuery: "
DOC_PREFIX = (
    "Instruct: Represent this financial textbook passage for retrieval\nDocument: "
)
FUNC_PREFIX = (
    "Instruct: Represent this financial concept for retrieval\nDocument: "
)
PROP_PREFIX = (
    "Instruct: Represent this financial factual claim for retrieval\nDocument: "
)


# Rough pricing for the cost ledger. Updated when OpenRouter publishes new rates.
# USD per 1M input tokens — embedding models only charge on input.
EMBED_COST_PER_1M = {
    "qwen/qwen3-embedding-8b": 0.05,
}


@dataclass
class EmbedResult:
    embeddings: list[list[float]]
    model: str
    input_tokens_est: int
    cost_usd_est: float
    wall_ms: float


@dataclass
class EmbedStats:
    total_calls: int = 0
    total_texts: int = 0
    total_tokens_est: int = 0
    total_cost_usd_est: float = 0.0
    total_wall_ms: float = 0.0
    errors: int = 0

    def update(self, result: EmbedResult, num_texts: int) -> None:
        self.total_calls += 1
        self.total_texts += num_texts
        self.total_tokens_est += result.input_tokens_est
        self.total_cost_usd_est += result.cost_usd_est
        self.total_wall_ms += result.wall_ms

    def to_dict(self) -> dict:
        return {
            "total_calls": self.total_calls,
            "total_texts": self.total_texts,
            "total_tokens_est": self.total_tokens_est,
            "total_cost_usd_est": round(self.total_cost_usd_est, 6),
            "total_wall_ms": round(self.total_wall_ms, 2),
            "errors": self.errors,
        }


def _estimate_tokens(text: str) -> int:
    """Very rough token count heuristic — chars / 4. Good enough for cost
    tracking where we care about order of magnitude, not exact values."""
    return max(1, len(text) // 4)


class EmbedClient:
    """Batch-first OpenRouter embedding client.

    Call patterns:
        client = EmbedClient()
        embeddings = await client.embed_batch(texts, prefix=FUNC_PREFIX)

    The client tracks cumulative cost and call count in a shared `EmbedStats`
    object accessible via `client.stats`. Callers can persist the stats to
    disk via `client.save_stats(path)` and reload via `client.load_stats(path)`.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str = EMBED_MODEL_DEFAULT,
        batch_size: int = DEFAULT_BATCH_SIZE,
        timeout: float = 120.0,
        max_retries: int = 3,
    ):
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        if not self.api_key:
            raise RuntimeError(
                "OPENROUTER_API_KEY not set. Export it in your shell or pass "
                "api_key=... to EmbedClient()."
            )
        self.model = model
        self.batch_size = batch_size
        self.timeout = timeout
        self.max_retries = max_retries
        self.stats = EmbedStats()
        self._headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def _post_batch(
        self, client: httpx.AsyncClient, texts: list[str]
    ) -> list[list[float]]:
        """Post a single batch (≤ batch_size) and return parsed embeddings."""
        last_err: Exception | None = None
        for attempt in range(self.max_retries):
            try:
                resp = await client.post(
                    EMBED_URL,
                    headers=self._headers,
                    json={"model": self.model, "input": texts},
                )
                resp.raise_for_status()
                data = resp.json().get("data", [])
                items = sorted(data, key=lambda x: x.get("index", 0))
                return [item["embedding"] for item in items]
            except Exception as exc:
                last_err = exc
                if attempt < self.max_retries - 1:
                    # Exponential backoff capped at 8s.
                    delay = min(2 ** (attempt + 1), 8)
                    await asyncio.sleep(delay)
        self.stats.errors += 1
        raise RuntimeError(f"embed batch failed after {self.max_retries} retries: {last_err}")

    async def embed_batch(
        self,
        texts: Sequence[str],
        *,
        prefix: str = FUNC_PREFIX,
    ) -> list[list[float]]:
        """Embed a list of texts with the given instruction prefix.

        Chunks the input into batches of `self.batch_size`, posts each batch
        to OpenRouter, tracks cost, and returns the concatenated embeddings
        in input order.
        """
        if not texts:
            return []
        prefixed = [prefix + t for t in texts]

        t0 = time.perf_counter()
        out: list[list[float]] = []
        async with httpx.AsyncClient(timeout=self.timeout) as http:
            for i in range(0, len(prefixed), self.batch_size):
                batch = prefixed[i : i + self.batch_size]
                embeddings = await self._post_batch(http, batch)
                out.extend(embeddings)

        wall_ms = (time.perf_counter() - t0) * 1000
        tokens_est = sum(_estimate_tokens(t) for t in prefixed)
        cost = tokens_est * EMBED_COST_PER_1M.get(self.model, 0.05) / 1_000_000
        result = EmbedResult(
            embeddings=out,
            model=self.model,
            input_tokens_est=tokens_est,
            cost_usd_est=cost,
            wall_ms=wall_ms,
        )
        self.stats.update(result, len(texts))
        return out

    async def embed_one(
        self,
        text: str,
        *,
        prefix: str = QUERY_PREFIX,
    ) -> list[float]:
        """Convenience for single-text embedding. Used by Retriever-style
        callers; internally reuses `embed_batch` so the stats + cost tracking
        stay consistent."""
        result = await self.embed_batch([text], prefix=prefix)
        return result[0]

    def save_stats(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.stats.to_dict(), f, indent=2)

    def load_stats(self, path: Path) -> None:
        if not path.exists():
            return
        with open(path) as f:
            data = json.load(f)
        self.stats.total_calls = int(data.get("total_calls", 0))
        self.stats.total_texts = int(data.get("total_texts", 0))
        self.stats.total_tokens_est = int(data.get("total_tokens_est", 0))
        self.stats.total_cost_usd_est = float(data.get("total_cost_usd_est", 0.0))
        self.stats.total_wall_ms = float(data.get("total_wall_ms", 0.0))
        self.stats.errors = int(data.get("errors", 0))
