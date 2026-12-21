"""
═══════════════════════════════════════════════════════════════════════════════
batch_runner.py — Generic batch-mode runner for DKG enrichment passes 2–8
═══════════════════════════════════════════════════════════════════════════════

ARCHITECTURAL ROLE:
    Provides a single `run_pass_batch()` entrypoint that any enrichment pass
    can delegate to instead of implementing its own sequential loop. The caller
    supplies three typed callables:

        1. iter_nodes()       → yields (node_dict, node_id, rag_query_str)
        2. build_prompt()     → (node_dict, rag_context_str) → prompt_str
        3. apply_result()     → (node_dict, parsed_json_dict, prov_dict,
                                  hits_list) → list[str]   # fields written

    This module owns:
        - Fan-out RAG retrieval via asyncio.gather (asyncio on sidecar pool)
        - Fan-out LLM calls via GoLlmClient.batch() (one HTTP POST to Go)
        - JSON extraction + provenance construction
        - BudgetEnforcer.charge() calls
        - AuditLog writes
        - CheckpointStore.mark_done() calls
        - PassStats accounting

KEY INVARIANTS:
    1. apply_result() must be pure and synchronous — it mutates node_dict
       and returns the list of field names written. No async, no I/O.
    2. run_pass_batch() never re-processes checkpointed nodes.
    3. If go_client is None or GoLlmServiceError is raised, the caller
       should fall back to its legacy sequential loop (handled per-pass).

DESIGN DECISIONS:
    - We use asyncio.gather for RAG (bounded by a semaphore on sidecar
      connections, typically 50) rather than routing RAG through Go's
      /rag/batch endpoint, because the sidecar has its own Cohere reranker
      state and connection pool managed by the Python process. Using the
      sidecar directly avoids a serialisation round-trip through Go JSON.
    - All LLM calls go through Go's /llm/batch regardless — that's where
      goroutine parallelism lives.

THREAD SAFETY:
    run_pass_batch() is an async function; it is not thread-safe. Call
    from a single asyncio event loop per process (standard enrichment usage).

AUTHOR: Engineering | CREATED: 2026-04-11
═══════════════════════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Callable, Iterator

from tracer_kb.enrichment.audit_log import AuditLog
from tracer_kb.enrichment.budget import BudgetEnforcer
from tracer_kb.enrichment.checkpoint import CheckpointStore
from tracer_kb.enrichment.go_llm_client import GoLlmClient, GoLlmJob, GoLlmResult
from tracer_kb.enrichment.llm_client import LlmClient
from tracer_kb.enrichment.rag_client import RagClient, RagHit
from tracer_kb.enrichment.passes import PassStats


# ---------------------------------------------------------------------------
# Type aliases for the three caller-supplied callables
# ---------------------------------------------------------------------------

# Signature: (node_dict) → (node_id, rag_query)
NodeIterFn = Callable[[dict[str, Any]], tuple[str, str]]

# Signature: (node_dict, rag_context_str) → prompt_str
BuildPromptFn = Callable[[dict[str, Any], str], str]

# Signature: (node_dict, parsed_json_dict, provenance_dict, hits_list) → list[str]
ApplyResultFn = Callable[[dict[str, Any], dict[str, Any], dict[str, Any], list[RagHit]], list[str]]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def make_provenance(status: str, model: str, hits: list[RagHit]) -> dict[str, Any]:
    """Construct a standard DKG provenance dict.

    WHY THIS IS A MODULE-LEVEL FUNCTION:
        Every pass constructs provenance identically. Centralising here
        prevents the eight copies from drifting and allows a future schema
        change to land in one place.
    """
    return {
        "status": status,
        "source": hits[0].citation if hits else None,
        "citation": None,
        "generated_at": _now_iso(),
        "generator": "rag_v1" if hits else "llm_v1",
        "model_version": model,
        "prompt_hash": None,
        "rag_chunk_ids": [h.chunk_id for h in hits[:8]],
        "warnings": [],
    }


async def run_pass_batch(
    *,
    pass_number: int,
    pass_name: str,
    field_label: str,
    nodes: list[dict[str, Any]],
    go_client: GoLlmClient,
    rag: RagClient | None,
    budget: BudgetEnforcer,
    audit: AuditLog,
    checkpoint: CheckpointStore,
    model: str,
    temperature: float,
    max_tokens: int,
    rag_top_k: int,
    build_prompt_fn: BuildPromptFn,
    node_rag_query_fn: NodeIterFn,
    apply_result_fn: ApplyResultFn,
    verbose: bool = False,
    limit: int | None = None,
    pydantic_model: Any = None,
    rag_tier: str = "B",
    rag_rerank: bool = False,
) -> PassStats:
    """Run a single enrichment pass in true batch mode against the Go service.

    ALGORITHM:
        Phase 0 — filter already-checkpointed nodes: O(n) fs stat, no I/O
        Phase 1 — fan-out RAG: asyncio.gather over sidecar pool (50 conns bound)
        Phase 2 — build LLM prompts: pure Python, sub-millisecond
        Phase 3 — LLM fan-out: single HTTP POST to Go /llm/batch
        Phase 4 — apply results: mutate nodes, checkpoint, audit, charge budget

    PRECONDITIONS:
        - nodes is a list of DKG node dicts with "node_id" keys.
        - go_client is connected (caller should verify health before).
        - budget, audit, checkpoint have been initialised for this pass.

    POSTCONDITIONS:
    postconditions:
        - Processed nodes are mutated in-place via apply_result_fn.
        - All non-error nodes are checkpointed.
        - Returns PassStats with full cost/token accounting.

    ARGS:
        pass_number:       Integer pass number (1-8) for PassStats and logging.
        pass_name:         String key like "pass_2" for checkpoint filenames.
        field_label:       Human label for audit entries e.g. "narrative".
        nodes:             List of node dicts to process (variables or equations).
        go_client:         GoLlmClient instance (must be connected).
        rag:               RagClient instance or None (disables RAG phase).
        budget:            BudgetEnforcer — charged per result.
        audit:             AuditLog — one entry per node.
        checkpoint:        CheckpointStore — marks done after apply.
        model:             LLM model string e.g. "google/gemini-2.5-flash".
        temperature:       LLM temperature.
        max_tokens:        LLM max output tokens.
        rag_top_k:         Number of RAG hits to retrieve per node.
        rag_tier:          Rag tier ("A", "B", "C").
        rag_rerank:        Whether to rerank hits.
        build_prompt_fn:   Callable(node, rag_context) → prompt_str.
        node_rag_query_fn: Callable(node) → (node_id, rag_query).
        apply_result_fn:   Callable(node, parsed_json, prov, hits) → [fields].
        pydantic_model:    Optional pydantic model for schema validation.
        verbose:           Print progress messages.
        limit:             Cap on number of nodes to process (smoke tests).
    """
    stats = PassStats(pass_number=pass_number)

    if limit is not None:
        nodes = nodes[:limit]
    stats.nodes_total = len(nodes)

    # ── Phase 0: Skip checkpointed nodes ─────────────────────────────────
    pending: list[dict[str, Any]] = []
    for node in nodes:
        node_id = node.get("node_id", "")
        if checkpoint.is_done(pass_name, node_id):
            stats.nodes_skipped += 1
        else:
            pending.append(node)

    if not pending:
        if verbose:
            print(
                f"  [pass{pass_number}] all {stats.nodes_skipped} nodes already checkpointed",
                flush=True,
            )
        return stats

    if verbose:
        print(
            f"  [pass{pass_number}] {len(pending)} nodes to process "
            f"({stats.nodes_skipped} skipped)",
            flush=True,
        )

    CHUNK_SIZE = 1000
    for chunk_start in range(0, len(pending), CHUNK_SIZE):
        chunk_pending = pending[chunk_start:chunk_start + CHUNK_SIZE]
        if verbose and len(pending) > CHUNK_SIZE:
            print(f"  [pass{pass_number}] Processing chunk {chunk_start//CHUNK_SIZE + 1}/{(len(pending) + CHUNK_SIZE - 1)//CHUNK_SIZE} "
                  f"({len(chunk_pending)} nodes)", flush=True)

        # ── Phase 1: RAG fan-out ──────────────────────────────────────────────
        rag_ctx: dict[str, tuple[str, list[RagHit]]] = {}   # node_id → (context, hits)

        if rag is not None:
            t_rag = time.perf_counter()
            rag_sem = asyncio.Semaphore(50)

            async def fetch_rag(node: dict[str, Any]) -> tuple[str, str, list[RagHit]]:
                node_id, query = node_rag_query_fn(node)
                async with rag_sem:
                    hits = await rag.retrieve(query, top_k=rag_top_k, tier=rag_tier, rerank=rag_rerank)
                ctx = rag.format_context(hits, max_chunks=8) if hits else "(no RAG context available)"
                return node_id, ctx, hits

            rag_results = await asyncio.gather(*[fetch_rag(n) for n in chunk_pending])
            for node_id, ctx, hits in rag_results:
                rag_ctx[node_id] = (ctx, hits)

            if verbose:
                rag_wall = time.perf_counter() - t_rag
                print(
                    f"  [pass{pass_number}] RAG fan-out: {len(chunk_pending)} queries in {rag_wall:.1f}s",
                    flush=True,
                )
        else:
            empty: tuple[str, list[RagHit]] = ("(no RAG context available)", [])
            for node in chunk_pending:
                rag_ctx[node.get("node_id", "")] = empty

        # ── Phase 2: Build LLM job descriptors ───────────────────────────────
        jobs: list[GoLlmJob] = []
        meta: dict[str, dict[str, Any]] = {}   # job_id → {node, hits, rag_query, prompt}

        for node in chunk_pending:
            node_id, rag_query = node_rag_query_fn(node)
            ctx, hits = rag_ctx.get(node_id, ("(no RAG context available)", []))
            prompt = build_prompt_fn(node, ctx)

            job_id = f"{node_id}:{pass_name}:{uuid.uuid4().hex[:8]}"
            jobs.append(GoLlmJob(
                messages=[{"role": "user", "content": prompt}],
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                json_mode=True,
                job_id=job_id,
                node_id=node_id,
                field=field_label,
            ))
            meta[job_id] = {
                "node": node,
                "node_id": node_id,
                "rag_query": rag_query,
                "hits": hits,
                "prompt": prompt,
            }

        # ── Phase 3: LLM fan-out via Go service ──────────────────────────────
        t_llm = time.perf_counter()
        results: list[GoLlmResult] = await go_client.batch(jobs, verbose=verbose)
        llm_wall = time.perf_counter() - t_llm

        if verbose:
            n_ok = sum(1 for r in results if not r.error)
            print(
                f"  [pass{pass_number}] LLM fan-out: {len(jobs)} jobs in {llm_wall:.1f}s "
                f"({n_ok} ok, {len(jobs) - n_ok} errors)",
                flush=True,
            )

        result_by_id: dict[str, GoLlmResult] = {r.job_id: r for r in results}

        # ── Phase 4: Apply results ────────────────────────────────────────────
        audit_tasks: list = []

        for job in jobs:
            m = meta[job.job_id]
            node = m["node"]
            node_id = m["node_id"]
            hits = m["hits"]
            rag_query = m["rag_query"]
            prompt = m["prompt"]

            result = result_by_id.get(job.job_id)
            if result is None or result.error:
                stats.nodes_errored += 1
                err = result.error if result else "missing from Go response"
                audit_tasks.append(audit.write(
                    node_id=node_id, field=field_label, action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=err,
                    warnings=[err],
                ))
                checkpoint.mark_done(pass_name, node_id)
                continue

            in_tok = result.input_tokens
            out_tok = result.output_tokens
            wall_ms = result.wall_ms
            cost = budget.charge(in_tok, out_tok, model)

            # Parse LLM output — extract JSON, stripping markdown fences
            try:
                raw_text = LlmClient.extract_json_raw(result.text)
                parsed = json.loads(raw_text)
                
                # Apply Pydantic validation if provided
                if pydantic_model is not None:
                    validated = pydantic_model.model_validate(parsed)
                    parsed = validated.model_dump()
                    
                assert isinstance(parsed, dict), "expected JSON object"
            except Exception as exc:
                stats.nodes_errored += 1
                audit_tasks.append(audit.write(
                    node_id=node_id, field=field_label, action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=result.text,
                    input_tokens=in_tok, output_tokens=out_tok,
                    cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"JSON parse/validation failed: {exc}"],
                ))
                checkpoint.mark_done(pass_name, node_id)
                stats.total_cost_usd += cost
                stats.total_input_tokens += in_tok
                stats.total_output_tokens += out_tok
                continue

            prov_status = "rag_grounded" if hits else "llm_inferred"
            prov = make_provenance(prov_status, model, hits)

            # Delegate field-specific writeback to the pass-supplied function
            written_fields = apply_result_fn(node, parsed, prov, hits)

            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(f"  [pass{pass_number}] {node_id}: wrote {written_fields}", flush=True)

            audit_tasks.append(audit.write(
                node_id=node_id, field=field_label,
                action="write" if written_fields else "no_change",
                rag_query=rag_query, rag_hits=hits, llm_model=model,
                llm_temperature=temperature, prompt=prompt, response=result.text,
                validation={"passed": True, "fields_written": written_fields},
                input_tokens=in_tok, output_tokens=out_tok,
                cost_usd=cost, wall_ms=wall_ms,
            ))

            stats.total_cost_usd += cost
            stats.total_input_tokens += in_tok
            stats.total_output_tokens += out_tok
            stats.nodes_processed += 1
            checkpoint.mark_done(pass_name, node_id)

        # Flush all audit writes concurrently for this chunk
        if audit_tasks:
            await asyncio.gather(*audit_tasks)

    return stats
