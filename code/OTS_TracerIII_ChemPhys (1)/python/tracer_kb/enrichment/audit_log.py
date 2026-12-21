"""Structured NDJSON audit log for the DKG enrichment loop.

Every LLM call writes one line to an NDJSON file in data/graph/enrichment_log/.
The file is opened once per pass and closed when the pass completes.

Entry structure (all fields optional, None → omitted):
{
  "timestamp": "2026-04-10T12:34:56Z",
  "pass": 2,
  "node_id": "var:risk-free-rate",
  "field": "definitions",
  "action": "write" | "skip" | "error",
  "rag_query": "...",
  "rag_chunk_count": 5,
  "rag_chunks": [{"chunk_id": "...", "score": 0.85, "text": "..."}],
  "llm_model": "anthropic/claude-opus-4-6",
  "llm_temperature": 0.0,
  "prompt_hash": "sha256:...",
  "prompt_preview": "...",   # or full prompt if config allows
  "response_hash": "sha256:...",
  "response_preview": "...", # or full response
  "validation": {"passed": true, "checks": [...]},
  "input_tokens": 512,
  "output_tokens": 128,
  "cost_usd": 0.0095,
  "wall_ms": 1234.5,
  "warnings": []
}
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha(s: str) -> str:
    return "sha256:" + hashlib.sha256(s.encode("utf-8")).hexdigest()


class AuditLog:
    """Append-only NDJSON audit log for one enrichment pass.

    Thread-safety: uses asyncio.Lock for async callers. Do not share across
    threads.
    """

    def __init__(
        self,
        pass_number: int,
        log_dir: Path,
        *,
        include_full_prompt: bool = True,
        include_full_response: bool = True,
        include_rag_full_text: bool = True,
    ) -> None:
        self.pass_number = pass_number
        log_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        self.path = log_dir / f"pass_{pass_number}_{ts}.ndjson"
        self._include_full_prompt = include_full_prompt
        self._include_full_response = include_full_response
        self._include_rag_full_text = include_rag_full_text
        self._fh = open(self.path, "a", encoding="utf-8")
        self._lock = asyncio.Lock()
        self.entries_written = 0

    def close(self) -> None:
        if self._fh and not self._fh.closed:
            self._fh.flush()
            self._fh.close()

    async def write(
        self,
        *,
        node_id: str,
        field: str,
        action: str = "write",
        rag_query: str = "",
        rag_hits: list[Any] | None = None,
        llm_model: str = "",
        llm_temperature: float = 0.0,
        prompt: str = "",
        response: str = "",
        validation: dict[str, Any] | None = None,
        input_tokens: int = 0,
        output_tokens: int = 0,
        cost_usd: float = 0.0,
        wall_ms: float = 0.0,
        warnings: list[str] | None = None,
    ) -> None:
        """Write one entry to the audit log."""
        hits = rag_hits or []
        entry: dict[str, Any] = {
            "timestamp": _now_iso(),
            "pass": self.pass_number,
            "node_id": node_id,
            "field": field,
            "action": action,
            "rag_query": rag_query,
            "rag_chunk_count": len(hits),
            "rag_chunks": [
                {
                    "chunk_id": h.chunk_id,
                    "score": round(h.score, 4),
                    "text": h.text if self._include_rag_full_text else h.text[:200],
                }
                for h in hits[:8]
            ],
            "llm_model": llm_model,
            "llm_temperature": llm_temperature,
            "prompt_hash": _sha(prompt) if prompt else None,
            "response_hash": _sha(response) if response else None,
            "validation": validation or {"passed": True, "checks": []},
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost_usd": round(cost_usd, 8),
            "wall_ms": round(wall_ms, 1),
            "warnings": warnings or [],
        }
        if self._include_full_prompt:
            entry["prompt"] = prompt
        else:
            entry["prompt_preview"] = prompt[:300]

        if self._include_full_response:
            entry["response"] = response
        else:
            entry["response_preview"] = response[:300]

        line = json.dumps(entry, ensure_ascii=False)
        async with self._lock:
            self._fh.write(line + "\n")
            self._fh.flush()
            self.entries_written += 1

    async def skip(self, node_id: str, field: str, reason: str) -> None:
        """Record a skip without LLM call (e.g. already checkpointed)."""
        entry = {
            "timestamp": _now_iso(),
            "pass": self.pass_number,
            "node_id": node_id,
            "field": field,
            "action": "skip",
            "skip_reason": reason,
        }
        async with self._lock:
            self._fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            self._fh.flush()
            self.entries_written += 1

    def __enter__(self) -> "AuditLog":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()
