"""
═══════════════════════════════════════════════════════════════════════════════
pass1_variable_reclassify.py — Variable classification re-validation (batch)
═══════════════════════════════════════════════════════════════════════════════

WHAT THIS PASS DOES:
    For each variable in the DKG, validates whether the existing `economic_type`
    and `source_type` are correct given textbook RAG context. Re-classifies when
    the model has high confidence the current value is wrong.

    Writes back only changed classifications. Every write includes full provenance.

BATCH MODE ARCHITECTURE:
    OLD: for var in 1325 vars: await llm.complete(var_prompt)   # ~1100s
    NEW:
        1. Build RAG queries for all non-checkpointed variables    (sync, O(n))
        2. Fan-out RAG batch to Go service                         (~5s for 1325)
        3. Build LLM prompts from RAG results                      (sync, O(n))
        4. Fan-out LLM batch to Go service                         (~15s for 1325)
        5. Apply results back to DKG dict                          (sync, O(n))

    Total wall time: ~20–25s vs ~1100s (≈50× speedup).

ECONOMIC TYPES (from EconomicType enum):
    price, rate, volatility, ratio, weight, currency, time, count,
    indicator, array, other

SOURCE TYPES (from VariableSourceType enum):
    market_observable, contractual, assumed, derived_from_model,
    derived_from_convention, institutional, temporal
"""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from tracer_kb.enrichment.audit_log import AuditLog
from tracer_kb.enrichment.budget import BudgetEnforcer, BudgetExceededError
from tracer_kb.enrichment.checkpoint import CheckpointStore
from tracer_kb.enrichment.go_llm_client import GoLlmClient, GoLlmJob, GoLlmResult
from tracer_kb.enrichment.llm_client import LlmClient   # legacy shim fallback
from tracer_kb.enrichment.rag_client import RagClient, RagHit
from tracer_kb.enrichment.passes import PassStats

PASS_NUMBER = 1
PASS_NAME = "pass_1"

_VALID_ECONOMIC_TYPES = {
    "price", "rate", "volatility", "ratio", "weight", "currency",
    "time", "count", "indicator", "array", "other",
}
_VALID_SOURCE_TYPES = {
    "market_observable", "contractual", "assumed", "derived_from_model",
    "derived_from_convention", "institutional", "temporal",
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _build_prompt(var: dict[str, Any], rag_context: str) -> str:
    return f"""You are classifying a financial variable for a knowledge graph. Respond ONLY with valid JSON.

Variable:
  node_id: {var.get("node_id", "")}
  canonical_name: {var.get("canonical_name", "")}
  symbol: {var.get("symbol", "")}
  current economic_type: {var.get("economic_type", "")}
  current source_type: {var.get("source_type", "")}
  unit: {var.get("unit", "")}
  domain: {json.dumps(var.get("domain", []))}

Textbook context:
{rag_context}

Classify this variable. Choose from these closed sets only:

economic_type options:
  price       - market price of an asset or security
  rate        - interest rate, growth rate, return rate (dimensionless ratio per time)
  volatility  - standard deviation or variance of returns
  ratio       - dimensionless ratio between two quantities (P/E, debt/equity, etc.)
  weight      - portfolio weight or blend coefficient (sums to 1 in a portfolio)
  currency    - an amount denominated in a currency unit (USD, EUR, etc.)
  time        - a duration or point in time (years, days, maturity)
  count       - an integer count of discrete items
  indicator   - binary flag or categorical indicator
  array       - a vector or matrix (yield curve, covariance matrix, etc.)
  other       - does not fit any above category

source_type options:
  market_observable   - observed directly from market prices/quotes/trades
  contractual         - defined by the terms of a financial contract
  assumed             - taken as a modeling assumption, calibrated
  derived_from_model  - output of a quantitative model (not directly observable)
  derived_from_convention - follows a market or regulatory convention
  institutional       - set by a central bank, government, or regulatory body
  temporal            - a date, time horizon, or tenor

Return JSON with this exact schema:
{{
  "economic_type": "<one of the options above>",
  "source_type": "<one of the options above>",
  "changed": true | false,
  "confidence": 0.0 to 1.0,
  "justification": "<1-2 sentences explaining why, citing context if available>"
}}

Only set "changed" to true if the new classification differs from the current one AND you have confidence >= 0.8."""


async def run(
    dkg: dict[str, Any],
    rag: RagClient | None,
    llm: GoLlmClient | LlmClient,
    budget: BudgetEnforcer,
    audit: AuditLog,
    checkpoint: CheckpointStore,
    cfg: dict[str, Any],
    *,
    go_client: GoLlmClient | None = None,
    verbose: bool = False,
    limit: int | None = None,
    concurrency: int = 100,
) -> PassStats:
    """Run pass 1 on all variables in the DKG using true batch mode.

    ALGORITHM:
        Phase 1 — RAG fan-out (parallel via Go /rag/batch or sidecar)
            Build one RAG query per non-checkpointed variable.
            If rag is None or sidecar is down, all contexts are empty strings.

        Phase 2 — Build LLM prompts (pure Python, sub-millisecond)
            Merge each variable's fields with its RAG context into a prompt.

        Phase 3 — LLM fan-out (parallel via Go /llm/batch)
            POST all prompts in one request. Go fans to 100 goroutines.

        Phase 4 — Apply results
            Write back changed classifications and provenance.
            Mark checkpoints, charge budget, write audit entries.

    PRECONDITIONS:
        - dkg["variables"] is a list of variable dicts with "node_id" fields.
        - llm or go_client is a GoLlmClient (required for batch mode).
        - If llm is a plain LlmClient, falls back to sequential mode (legacy).

    POSTCONDITIONS:
        - dkg["variables"] is mutated in-place for changed nodes.
        - All processed nodes are checkpointed.
        - Returns PassStats with full accounting.
    """
    # Resolve which LLM client to use for batch operations
    go: GoLlmClient | None = go_client or (llm if isinstance(llm, GoLlmClient) else None)
    use_batch = go is not None

    model = cfg.get("model", "google/gemini-2.5-flash")
    temperature = float(cfg.get("temperature", 0.0))
    max_tokens = int(cfg.get("max_tokens", 1024))
    rag_top_k = int(cfg.get("rag_top_k", 5))

    stats = PassStats(pass_number=PASS_NUMBER)
    variables = dkg.get("variables", []) or []
    if limit is not None:
        variables = variables[:limit]
    stats.nodes_total = len(variables)

    # ── Phase 0: Filter already-checkpointed nodes ─────────────────────────
    pending: list[dict[str, Any]] = []
    for var in variables:
        if checkpoint.is_done(PASS_NAME, var.get("node_id", "")):
            stats.nodes_skipped += 1
        else:
            pending.append(var)

    if not pending:
        if verbose:
            print(f"  [pass1] all {stats.nodes_skipped} nodes already checkpointed", flush=True)
        return stats

    if verbose:
        print(
            f"  [pass1] {len(pending)} nodes to process "
            f"({stats.nodes_skipped} skipped), "
            f"mode={'batch→Go' if use_batch else 'sequential'}",
            flush=True,
        )

    # ────────────────────────────────────────────────────────────────────────
    # BATCH PATH (GoLlmClient available — the normal production path)
    # ────────────────────────────────────────────────────────────────────────
    if use_batch:
        return await _run_batch(
            go=go,
            rag=rag,
            pending=pending,
            dkg=dkg,
            budget=budget,
            audit=audit,
            checkpoint=checkpoint,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            rag_top_k=rag_top_k,
            stats=stats,
            verbose=verbose,
        )

    # ────────────────────────────────────────────────────────────────────────
    # LEGACY SEQUENTIAL PATH (plain LlmClient — kept for backward compat)
    # ────────────────────────────────────────────────────────────────────────
    assert isinstance(llm, LlmClient)
    sem = asyncio.Semaphore(concurrency)

    async def process_one(var: dict[str, Any]) -> None:
        node_id = var.get("node_id", "")
        rag_query = (
            f"{var.get('canonical_name', '')} "
            f"{var.get('symbol', '')} "
            "financial definition economic type source"
        )
        hits: list[RagHit] = []
        if rag is not None:
            async with sem:
                hits = await rag.retrieve(rag_query, top_k=rag_top_k)
        rag_context = rag.format_context(hits) if rag else "(no RAG context available)"
        prompt = _build_prompt(var, rag_context)

        async with sem:
            t0 = time.perf_counter()
            try:
                text, in_tok, out_tok = await llm.complete(
                    messages=[{"role": "user", "content": prompt}],
                    model=model, temperature=temperature, max_tokens=max_tokens,
                    json_mode=True,
                )
            except Exception as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=node_id, field="economic_type+source_type",
                    action="error", rag_query=rag_query, rag_hits=hits,
                    llm_model=model, llm_temperature=temperature,
                    prompt=prompt, response=str(exc), warnings=[str(exc)],
                )
                return

            wall_ms = (time.perf_counter() - t0) * 1000
            cost = budget.charge(in_tok, out_tok, model)
            _apply_result_to_var(
                var=var, text=text, hits=hits, model=model, temperature=temperature,
                prompt=prompt, rag_query=rag_query, in_tok=in_tok, out_tok=out_tok,
                cost=cost, wall_ms=wall_ms, stats=stats, audit=audit,
                checkpoint=checkpoint, verbose=verbose,
            )

    for var in pending:
        try:
            await process_one(var)
        except BudgetExceededError:
            raise
        except Exception as exc:
            stats.nodes_errored += 1
            stats.warnings.append(f"{var.get('node_id', '?')}: {exc}")

    return stats


async def _run_batch(
    *,
    go: GoLlmClient,
    rag: RagClient | None,
    pending: list[dict[str, Any]],
    dkg: dict[str, Any],
    budget: BudgetEnforcer,
    audit: AuditLog,
    checkpoint: CheckpointStore,
    model: str,
    temperature: float,
    max_tokens: int,
    rag_top_k: int,
    stats: PassStats,
    verbose: bool,
) -> PassStats:
    """True batch implementation using the Go fan-out service.

    Phases:
        1. RAG fan-out  — retrieve context for all pending nodes in parallel
        2. Prompt build — pure Python, no I/O
        3. LLM fan-out  — POST all prompts to Go in a single HTTP request
        4. Apply results — mutate DKG dict, checkpoint, audit
    """
    # ── Phase 1: RAG retrieval (concurrent via sidecar if available) ────────
    rag_context_by_id: dict[str, tuple[str, list[RagHit]]] = {}

    if rag is not None:
        t_rag = time.perf_counter()
        # Fan out all RAG queries concurrently using asyncio.gather
        sem = asyncio.Semaphore(50)  # sidecar connection pool

        async def fetch_rag(var: dict[str, Any]) -> tuple[str, str, list[RagHit]]:
            node_id = var.get("node_id", "")
            query = (
                f"{var.get('canonical_name', '')} "
                f"{var.get('symbol', '')} "
                "financial definition economic type source"
            )
            async with sem:
                hits = await rag.retrieve(query, top_k=rag_top_k)
            return node_id, query, hits

        rag_results = await asyncio.gather(*[fetch_rag(v) for v in pending])
        for node_id, query, hits in rag_results:
            ctx = rag.format_context(hits) if hits else "(no RAG context available)"
            rag_context_by_id[node_id] = (ctx, hits)

        if verbose:
            rag_wall = time.perf_counter() - t_rag
            print(f"  [pass1] RAG fan-out: {len(pending)} queries in {rag_wall:.1f}s", flush=True)
    else:
        for var in pending:
            rag_context_by_id[var.get("node_id", "")] = ("(no RAG context available)", [])

    # ── Phase 2: Build LLM job descriptors ─────────────────────────────────
    jobs: list[GoLlmJob] = []
    job_meta: dict[str, dict[str, Any]] = {}   # job_id → {var, rag_query, hits}

    for var in pending:
        node_id = var.get("node_id", "")
        ctx, hits = rag_context_by_id.get(node_id, ("(no RAG context available)", []))
        prompt = _build_prompt(var, ctx)

        job_id = f"{node_id}:{PASS_NAME}:{uuid.uuid4().hex[:8]}"
        jobs.append(GoLlmJob(
            messages=[{"role": "user", "content": prompt}],
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=True,
            job_id=job_id,
            node_id=node_id,
            field="economic_type+source_type",
        ))
        rag_query = (
            f"{var.get('canonical_name', '')} {var.get('symbol', '')} "
            "financial definition economic type source"
        )
        job_meta[job_id] = {"var": var, "rag_query": rag_query, "hits": hits, "prompt": prompt}

    # ── Phase 3: LLM fan-out via Go service ────────────────────────────────
    t_llm = time.perf_counter()
    results: list[GoLlmResult] = await go.batch(jobs, verbose=verbose)
    llm_wall = time.perf_counter() - t_llm
    if verbose:
        ok = sum(1 for r in results if not r.error)
        print(
            f"  [pass1] LLM fan-out: {len(jobs)} jobs in {llm_wall:.1f}s "
            f"({ok} ok, {len(jobs) - ok} errors)",
            flush=True,
        )

    # Build a lookup from job_id → result for O(1) access
    result_by_job_id: dict[str, GoLlmResult] = {r.job_id: r for r in results}

    # ── Phase 4: Apply results ──────────────────────────────────────────────
    for job in jobs:
        meta = job_meta[job.job_id]
        var = meta["var"]
        node_id = var.get("node_id", "")
        hits = meta["hits"]
        rag_query = meta["rag_query"]
        prompt = meta["prompt"]

        result = result_by_job_id.get(job.job_id)
        if result is None or result.error:
            stats.nodes_errored += 1
            err_msg = result.error if result else "missing from Go response"
            await audit.write(
                node_id=node_id, field="economic_type+source_type",
                action="error", rag_query=rag_query, rag_hits=hits,
                llm_model=model, llm_temperature=temperature,
                prompt=prompt, response=err_msg, warnings=[err_msg],
            )
            checkpoint.mark_done(PASS_NAME, node_id)
            continue

        cost = budget.charge(result.input_tokens, result.output_tokens, model)
        _apply_result_to_var(
            var=var,
            text=result.text,
            hits=hits,
            model=model,
            temperature=temperature,
            prompt=prompt,
            rag_query=rag_query,
            in_tok=result.input_tokens,
            out_tok=result.output_tokens,
            cost=cost,
            wall_ms=result.wall_ms,
            stats=stats,
            audit=audit,
            checkpoint=checkpoint,
            verbose=verbose,
        )

    return stats


def _apply_result_to_var(
    *,
    var: dict[str, Any],
    text: str,
    hits: list[RagHit],
    model: str,
    temperature: float,
    prompt: str,
    rag_query: str,
    in_tok: int,
    out_tok: int,
    cost: float,
    wall_ms: float,
    stats: PassStats,
    audit: AuditLog,
    checkpoint: CheckpointStore,
    verbose: bool,
) -> None:
    """Parse an LLM result and apply it to the var dict in-place.

    Extracted so both the batch and legacy sequential paths share
    identical apply logic — no drift possible between the two modes.

    SIDE EFFECTS:
        - Mutates var["economic_type"] / var["source_type"] if changed.
        - Schedules audit.write() coroutine (caller must await in async context).
        - Marks checkpoint.
        - Increments stats counters.
    """
    node_id = var.get("node_id", "")
    try:
        raw = LlmClient.extract_json_raw(text)
        result = json.loads(raw)
        assert isinstance(result, dict), "expected dict"
        new_econ = result.get("economic_type", "")
        new_src = result.get("source_type", "")
        changed = bool(result.get("changed", False))
        confidence = float(result.get("confidence", 0.0))
        justification = str(result.get("justification", ""))
    except Exception as exc:
        stats.nodes_errored += 1
        asyncio.get_event_loop().create_task(audit.write(
            node_id=node_id, field="economic_type+source_type",
            action="error", rag_query=rag_query, rag_hits=hits,
            llm_model=model, llm_temperature=temperature,
            prompt=prompt, response=text,
            input_tokens=in_tok, output_tokens=out_tok,
            cost_usd=cost, wall_ms=wall_ms,
            warnings=[f"JSON parse failed: {exc}"],
        ))
        checkpoint.mark_done(PASS_NAME, node_id)
        return

    # Validate enum values — clamp to existing value if invalid
    if new_econ not in _VALID_ECONOMIC_TYPES:
        new_econ = var.get("economic_type", "other")
        changed = False
    if new_src not in _VALID_SOURCE_TYPES:
        new_src = var.get("source_type", "assumed")
        changed = False

    prov = {
        "status": "rag_grounded" if hits else "llm_inferred",
        "source": hits[0].citation if hits else None,
        "citation": None,
        "generated_at": _now_iso(),
        "generator": "rag_v1" if hits else "llm_v1",
        "model_version": model,
        "prompt_hash": None,
        "rag_chunk_ids": [h.chunk_id for h in hits[:5]],
        "warnings": [] if confidence >= 0.8 else [f"low_confidence: {confidence:.2f}"],
    }

    if changed and confidence >= 0.8:
        var["economic_type"] = new_econ
        var["source_type"] = new_src
        var["_pass1_provenance"] = {
            "economic_type": new_econ,
            "source_type": new_src,
            "justification": justification,
            "confidence": confidence,
            "provenance": prov,
        }
        stats.nodes_written += 1
        if verbose:
            print(
                f"  [pass1] {node_id}: economic_type={new_econ} "
                f"source_type={new_src} (conf={confidence:.2f})",
                flush=True,
            )

    asyncio.get_event_loop().create_task(audit.write(
        node_id=node_id, field="economic_type+source_type",
        action="write" if changed else "no_change",
        rag_query=rag_query, rag_hits=hits,
        llm_model=model, llm_temperature=temperature,
        prompt=prompt, response=text,
        validation={"passed": True, "changed": changed, "confidence": confidence},
        input_tokens=in_tok, output_tokens=out_tok,
        cost_usd=cost, wall_ms=wall_ms,
    ))

    stats.total_cost_usd += cost
    stats.total_input_tokens += in_tok
    stats.total_output_tokens += out_tok
    stats.nodes_processed += 1
    checkpoint.mark_done(PASS_NAME, node_id)
