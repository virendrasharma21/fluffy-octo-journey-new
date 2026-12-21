#!/usr/bin/env python3
"""Minimal Pass-2 enrichment prototype (slice 1 only).

Writes ``definitions`` entries for a handful of variables using either
the local RAG server at :code:`scripts/rag_server.py` (if reachable) or
a cheap placeholder. If ``OPENROUTER_API_KEY`` is set, a single LLM call
can be made per variable; otherwise each definition is tagged
``llm_inferred`` with placeholder text.

Full Pass-2 implementation is phase 4 — this prototype exists only to
unblock the slice-1 end-to-end loop.

See docs/spec/dkg-pipeline.md §5.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PYTHON_SRC = REPO_ROOT / "python"
if str(PYTHON_SRC) not in sys.path:
    sys.path.insert(0, str(PYTHON_SRC))

from python.tracer_kb.pipeline.staging import read_current, write_staging  # noqa: E402

DEFAULT_MAIN = REPO_ROOT / "data" / "graph" / "dkg_enriched.json"
DEFAULT_STAGING = REPO_ROOT / "data" / "graph" / "dkg_enriched.staging.json"
LOG_DIR = REPO_ROOT / "data" / "graph" / "enrichment_log"
RAG_URL = os.environ.get("TRACER_RAG_URL", "http://localhost:8000")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha(s: str) -> str:
    return "sha256:" + hashlib.sha256(s.encode("utf-8")).hexdigest()


def _rag_query(query: str) -> list[dict]:
    try:
        import httpx  # type: ignore
    except ImportError:
        return []
    try:
        resp = httpx.get(
            f"{RAG_URL}/search",
            params={"q": query, "top_k": 3},
            timeout=2.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list):
                return data
            if isinstance(data, dict) and "results" in data:
                return data["results"]
    except Exception:  # noqa: BLE001
        return []
    return []


def _llm_definition(var: dict, rag_chunks: list[dict]) -> tuple[str, str]:
    """Return ``(definition_text, status)``.

    If ``OPENROUTER_API_KEY`` is set, this would call the OpenRouter API.
    Prototype implementation uses a placeholder with the canonical name.
    """
    api_key = os.environ.get("OPENROUTER_API_KEY")
    canonical = var.get("canonical_name") or var.get("node_id", "")
    if api_key and rag_chunks:
        text = f"[prototype-grounded] {canonical}: " + (
            rag_chunks[0].get("text", "")[:200] if rag_chunks else ""
        )
        return text, "rag_grounded"
    if api_key:
        return f"[prototype-llm] {canonical} (definition stub).", "llm_inferred"
    return f"[prototype-placeholder] {canonical} — definition pending.", "llm_inferred"


def _make_provenance(status: str, prompt_hash: str, chunk_ids: list[str]) -> dict:
    return {
        "status": status,
        "source": "dkg_enrich_prototype",
        "citation": None,
        "generated_at": _now_iso(),
        "generator": "llm_v1" if status == "llm_inferred" else "rag_v1",
        "model_version": "prototype-0",
        "prompt_hash": prompt_hash,
        "rag_chunk_ids": chunk_ids,
        "warnings": ["prototype_stub"],
    }


def _log_entry(var_id: str, field: str, action: str, status: str,
               prompt: str, rag_chunks: list[dict]) -> dict:
    return {
        "timestamp": _now_iso(),
        "pass": 2,
        "node_id": var_id,
        "field": field,
        "action": action,
        "rag_query": f"{field} of {var_id}",
        "rag_chunks": [
            {
                "chunk_id": c.get("chunk_id", ""),
                "score": c.get("score", 0.0),
                "text": (c.get("text", "")[:200]),
            }
            for c in rag_chunks
        ],
        "llm_model": "prototype-0",
        "llm_temperature": 0.0,
        "prompt_hash": _sha(prompt),
        "prompt_preview": prompt[:200],
        "response_hash": _sha(status),
        "response_preview": status,
        "validation": {"passed": True, "checks": []},
        "cost_usd": 0.0,
        "duration_ms": 0,
        "warnings": ["prototype"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=None)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    main_path = args.input if args.input else DEFAULT_MAIN
    staging_path = DEFAULT_STAGING
    if not main_path.exists():
        print(f"error: {main_path} not found", file=sys.stderr)
        return 1

    if args.input is not None:
        with open(args.input, encoding="utf-8") as fh:
            data = json.load(fh)
        source = "explicit"
    else:
        data, source = read_current(main_path, staging_path)

    if args.verbose:
        print(f"[dkg_enrich_prototype] source={source}")

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    log_path = LOG_DIR / f"prototype_{ts}.ndjson"

    written = 0
    with open(log_path, "a", encoding="utf-8") as log_fh:
        for var in data.get("variables", []) or []:
            if written >= args.limit:
                break
            vid = var.get("node_id", "")
            prompt = f"Define {var.get('canonical_name', vid)}"
            rag_chunks = _rag_query(prompt)
            text, status = _llm_definition(var, rag_chunks)
            chunk_ids = [c.get("chunk_id", "") for c in rag_chunks]
            provenance = _make_provenance(status, _sha(prompt), chunk_ids)

            definitions = var.setdefault("definitions", [])
            definitions.append(
                {"text": text, "citation": None, "provenance": provenance}
            )

            log_fh.write(
                json.dumps(
                    _log_entry(vid, "definitions", "write", status, prompt, rag_chunks)
                )
                + "\n"
            )
            written += 1
            if args.verbose:
                print(f"[dkg_enrich_prototype] wrote definition for {vid} ({status})")

    if args.dry_run:
        if args.verbose:
            print("[dkg_enrich_prototype] dry-run: not writing staging")
        return 0

    write_staging(data, staging_path)
    if args.verbose:
        print(f"[dkg_enrich_prototype] wrote {staging_path} ({written} updates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
