"""
═══════════════════════════════════════════════════════════════════════════════
go_llm_client.py — High-throughput LLM client backed by the Go fan-out service
═══════════════════════════════════════════════════════════════════════════════

ARCHITECTURAL ROLE:
    Drop-in replacement for LlmClient that routes all completions through the
    Go dkg_rag service (/llm/batch on port 8788). The Go service owns all
    concurrency, rate limiting, cost tracking, and retry logic. Python's only
    job is to build job descriptors and harvest results.

    Sequential Python async loop (old path):
        for node in 1325 nodes: await llm.complete(...)   # ~1100 seconds

    Batch mode via Go (new path):
        jobs = [build_job(n) for n in nodes]
        results = await go_client.batch(jobs)              # ~10-20 seconds
                                                           # Go fans to 100
                                                           # goroutines

KEY INVARIANTS:
    1. GoLlmClient is a SUPERSET of LlmClient — it exposes the same
       complete() signature so passes can use either interchangeably.
    2. batch() is the HOT PATH. complete() is a trivial wrapper for
       single-job compatibility with existing pass plumbing.
    3. All cost and token accounting is read back from the Go response;
       Python's BudgetEnforcer is optional and receives the same numbers.
    4. The Go service must be running on go_url (default http://127.0.0.1:8788).
       If unreachable, raises GoLlmServiceError immediately — no silent fallback.

DESIGN DECISIONS:
    - We do NOT fall back to the Python LlmClient if Go is down. A silent
      fallback would conceal service misconfiguration and produce unexpectedly
      slow runs. Fail loudly so the operator knows to start the Go service.
    - Job IDs are constructed as "{node_id}:{field}:{pass_num}" so NDJSON
      logs can be joined across Python audit log and Go service log without
      a shared database.

THREAD SAFETY:
    GoLlmClient is stateless after construction. All aiohttp sessions are
    scoped to the request. Safe for concurrent use.

PERFORMANCE:
    Batch of 1325 nodes × 1 prompt each → single HTTP POST → Go fans out
    to min(len(jobs), workers) goroutines. Wall time dominated by the LLM
    provider's p99 latency, not Python overhead.

AUTHOR: Engineering | CREATED: 2026-04-11
═══════════════════════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import asyncio
import json
import os
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Bootstrap — same .env pattern as llm_client.py
# ---------------------------------------------------------------------------

_REPO_ROOT = Path(__file__).resolve().parents[4]
_DOTENV = _REPO_ROOT / ".env"
if _DOTENV.exists():
    load_dotenv(_DOTENV, override=False)

_DEFAULT_GO_URL = os.environ.get("DKG_RAG_URL", "http://127.0.0.1:8788")
# 5 minutes: Go service may be waiting on slow LLM providers for large batches
_DEFAULT_TIMEOUT = 600.0


class GoLlmServiceError(Exception):
    """Raised when the Go fan-out service is unreachable or returns an error."""


# ---------------------------------------------------------------------------
# Wire types (mirror go/tracer_kb/cmd/dkg_rag/main.go)
# ---------------------------------------------------------------------------


@dataclass
class GoLlmJob:
    """Single LLM job descriptor for the Go batch endpoint.

    Mirrors the LLMJob struct in the Go service. All fields are
    JSON-serializable so the dataclass can be sent directly.
    """

    messages: list[dict[str, str]]      # [{"role": "user", "content": "..."}]
    model: str                           # e.g. "google/gemini-2.5-flash"
    temperature: float = 0.0
    max_tokens: int = 2048
    json_mode: bool = False
    system: str = ""
    # Metadata threaded back through results — not used by Go for routing
    job_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    node_id: str = ""
    field: str = ""

    def to_wire(self) -> dict[str, Any]:
        """Serialise to the shape Go expects."""
        wire_msgs = [{"role": m["role"], "content": m["content"]} for m in self.messages]
        d: dict[str, Any] = {
            "job_id": self.job_id,
            "node_id": self.node_id,
            "field": self.field,
            "messages": wire_msgs,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "json_mode": self.json_mode,
        }
        if self.system:
            d["system"] = self.system
        return d


@dataclass
class GoLlmResult:
    """Result for a single job returned by the Go batch endpoint."""

    job_id: str
    node_id: str
    field: str
    text: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    wall_ms: float
    error: str | None = None

    @classmethod
    def from_wire(cls, raw: dict[str, Any]) -> "GoLlmResult":
        return cls(
            job_id=raw.get("job_id", ""),
            node_id=raw.get("node_id", ""),
            field=raw.get("field", ""),
            text=raw.get("text", ""),
            input_tokens=int(raw.get("input_tokens", 0)),
            output_tokens=int(raw.get("output_tokens", 0)),
            cost_usd=float(raw.get("cost_usd", 0.0)),
            wall_ms=float(raw.get("wall_ms", 0.0)),
            error=raw.get("error") or None,
        )


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class GoLlmClient:
    """High-throughput LLM client routing calls through the Go fan-out service.

    WHY THIS EXISTS:
        Python asyncio with concurrency=4 (the old Semaphore gate) serialises
        over 1,000 LLM calls one-at-a-time from Python's perspective — the GIL
        and async event loop overhead accumulate. By moving all fan-out into
        Go's goroutine pool, we achieve true CPU-level parallelism with zero
        interpreted-language overhead on the hot path.

    USAGE — batch mode (preferred for passes 1–8):
        client = GoLlmClient()
        jobs = [GoLlmJob(messages=[...], model="google/gemini-2.5-flash",
                         node_id=v["node_id"], field="economic_type")
                for v in variables]
        results = await client.batch(jobs)
        for r in results:
            if r.error:
                ...handle...

    USAGE — single-call compatibility shim:
        text, in_tok, out_tok = await client.complete(
            messages=[{"role": "user", "content": prompt}],
            model="google/gemini-2.5-flash",
        )
    """

    def __init__(
        self,
        go_url: str = _DEFAULT_GO_URL,
        timeout: float = _DEFAULT_TIMEOUT,
    ) -> None:
        self.go_url = go_url.rstrip("/")
        self.timeout = timeout

    async def health(self) -> bool:
        """Return True if the Go fan-out service is reachable."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as http:
                resp = await http.get(f"{self.go_url}/health")
                return resp.status_code == 200
        except Exception:
            return False

    async def batch(
        self,
        jobs: list[GoLlmJob],
        *,
        verbose: bool = False,
    ) -> list[GoLlmResult]:
        """Submit all jobs in one HTTP POST; Go fans them out in parallel.

        PRECONDITIONS:
            - len(jobs) <= 500 (Go service hard limit per batch)
            - All jobs have model set to a valid provider prefix

        POSTCONDITIONS:
            - Returns exactly len(jobs) results, in the same order as input
            - Results with error != None should be handled by the caller
            - Never raises on individual job failure — errors surface in result.error

        If the Go service returns a transport-level error (5xx, connection
        refused), raises GoLlmServiceError immediately.
        """
        if not jobs:
            return []

        # Go service hard limit is 500 jobs per batch; chunk if needed
        if len(jobs) > 500:
            chunks = [jobs[i:i + 500] for i in range(0, len(jobs), 500)]
            all_results: list[GoLlmResult] = []
            for chunk in chunks:
                all_results.extend(await self.batch(chunk, verbose=verbose))
            return all_results

        payload = {"jobs": [j.to_wire() for j in jobs]}
        t0 = time.perf_counter()

        if verbose:
            print(
                f"  [go_llm] posting batch of {len(jobs)} jobs to {self.go_url}/llm/batch",
                flush=True,
            )

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as http:
                resp = await http.post(
                    f"{self.go_url}/llm/batch",
                    content=json.dumps(payload).encode(),
                    headers={"Content-Type": "application/json"},
                )
        except (httpx.ConnectError, httpx.TimeoutException) as exc:
            raise GoLlmServiceError(
                f"Go fan-out service unreachable at {self.go_url}: {exc}\n"
                "Start with: cd go && go run ./tracer_kb/cmd/dkg_rag"
            ) from exc

        if resp.status_code >= 500:
            raise GoLlmServiceError(
                f"Go fan-out service returned HTTP {resp.status_code}: {resp.text[:400]}"
            )
        if resp.status_code == 402:
            raise GoLlmServiceError(
                "Go service budget exceeded — POST /budget/reset to continue"
            )
        if resp.status_code >= 400:
            raise GoLlmServiceError(
                f"Go fan-out service bad request HTTP {resp.status_code}: {resp.text[:400]}"
            )

        data = resp.json()
        raw_results: list[dict[str, Any]] = data.get("results", [])
        results = [GoLlmResult.from_wire(r) for r in raw_results]

        wall = time.perf_counter() - t0
        if verbose:
            ok = sum(1 for r in results if not r.error)
            err = len(results) - ok
            total_cost = data.get("total_cost_usd", 0.0)
            print(
                f"  [go_llm] batch done in {wall:.1f}s | "
                f"ok={ok} err={err} cost=${total_cost:.4f}",
                flush=True,
            )

        return results

    async def complete(
        self,
        messages: list[dict[str, str]],
        model: str,
        temperature: float = 0.0,
        max_tokens: int = 2048,
        *,
        json_mode: bool = False,
        system: str | None = None,
        node_id: str = "",
        field: str = "",
    ) -> tuple[str, int, int]:
        """Single-call shim — compatible with LlmClient.complete() signature.

        Routes through the batch endpoint (batch of 1). For high-throughput
        passes, use batch() directly to amortise HTTP round-trips.

        Returns (response_text, input_tokens, output_tokens).
        """
        job = GoLlmJob(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=json_mode,
            system=system or "",
            node_id=node_id,
            field=field,
        )
        results = await self.batch([job])
        r = results[0]
        if r.error:
            raise GoLlmServiceError(f"LLM job failed [{r.node_id}:{r.field}]: {r.error}")
        return r.text, r.input_tokens, r.output_tokens

    @staticmethod
    def extract_json_raw(text: str) -> str:
        """Strip markdown fences from LLM output. Same as LlmClient.extract_json_raw."""
        stripped = text.strip()
        if stripped.startswith("```"):
            lines = stripped.split("\n")
            inner = lines[1:-1] if lines[-1].strip() == "```" else lines[1:]
            stripped = "\n".join(inner).strip()
        return stripped

    @classmethod
    def extract_json(cls, text: str) -> Any:
        """Parse JSON from text, stripping markdown fences."""
        return json.loads(cls.extract_json_raw(text))
