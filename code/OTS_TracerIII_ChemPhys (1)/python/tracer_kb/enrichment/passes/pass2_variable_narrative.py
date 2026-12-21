"""Pass 2 — Variable narrative enrichment.

The highest-volume pass. For each variable, retrieves RAG context and calls
the LLM to populate:
  - definitions[]          grounded definitions with citations
  - valid_range            min/max/typical with unit
  - is_not[]               disambiguation entries (what this is NOT)
  - common_errors[]        common mistakes when using this variable
  - data_sources[]         where practitioners find this value
  - presentation_guidance  how to present in a problem context

Existing fields that are already populated with non-LLM-placeholder content
are left unchanged (conservative — pass 0 verified entries are never overwritten).
"""

from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from typing import Any

from tracer_kb.enrichment.audit_log import AuditLog
from tracer_kb.enrichment.batch_runner import make_provenance, run_pass_batch
from tracer_kb.enrichment.budget import BudgetEnforcer, BudgetExceededError
from tracer_kb.enrichment.checkpoint import CheckpointStore
from tracer_kb.enrichment.go_llm_client import GoLlmClient
from tracer_kb.enrichment.llm_client import LlmClient, LlmError
from tracer_kb.enrichment.rag_client import RagClient, RagHit
from tracer_kb.enrichment.passes import PassStats

PASS_NUMBER = 2
PASS_NAME = "pass_2"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _has_verified_definition(var: dict[str, Any]) -> bool:
    """Return True if the variable already has at least one verified definition."""
    for d in var.get("definitions", []) or []:
        prov = d.get("provenance", {}) if isinstance(d, dict) else {}
        if isinstance(prov, dict) and prov.get("status") in ("verified", "rag_grounded"):
            return True
    return False


def _build_prompt(var: dict[str, Any], rag_context: str) -> str:
    # Collect existing aliases (handle both str and dict formats)
    aliases = var.get("aliases", []) or []
    alias_strs = []
    for a in aliases:
        if isinstance(a, str):
            alias_strs.append(a)
        elif isinstance(a, dict):
            alias_strs.append(a.get("name", ""))

    existing_defs = []
    for d in (var.get("definitions", []) or []):
        if isinstance(d, dict):
            existing_defs.append(d.get("text", ""))
        elif isinstance(d, str):
            existing_defs.append(d)

    return f"""You are enriching a financial variable node for a knowledge graph. Respond ONLY with valid JSON.

Variable:
  node_id: {var.get("node_id", "")}
  canonical_name: {var.get("canonical_name", "")}
  symbol: {var.get("symbol", "")}
  economic_type: {var.get("economic_type", "")}
  source_type: {var.get("source_type", "")}
  unit: {var.get("unit", "")}
  aliases: {json.dumps(alias_strs)}
  domain: {json.dumps(var.get("domain", []))}
  existing definitions (may be LLM placeholders — improve if you can):
    {json.dumps(existing_defs[:2])}

Textbook context (use these as primary sources):
{rag_context}

Produce a JSON object with these fields. Use null for fields you cannot fill from the context.

{{
  "definitions": [
    {{
      "text": "<precise technical definition, 2-4 sentences>",
      "citation": {{
        "author": "<author or null>",
        "title": "<textbook or source title>",
        "year": <year as integer or null>,
        "publisher_or_journal": "<publisher or null>",
        "page": "<page number or range as string, or null>",
        "section": "<section name or null>",
        "passage_id": "<RAG chunk_id from context above, or null>",
        "isbn_or_doi": null,
        "retrieval_status": "verified"
      }}
    }}
  ],
  "valid_range": {{
    "min": <number or null>,
    "max": <number or null>,
    "min_inclusive": true,
    "max_inclusive": true,
    "description": "<plain-English description of typical range, e.g. '0% to 30% annualized'>",
    "unit": "<unit string or null>"
  }},
  "is_not": [
    {{
      "confusion_target": "<canonical name of the thing this is often confused with>",
      "distinction": "<precise one-sentence distinction>",
      "context": "<when does this confusion arise?>"
    }}
  ],
  "common_errors": ["<error 1>", "<error 2>"],
  "data_sources": ["<where practitioners get this value, e.g. 'Bloomberg BVAL', 'Federal Reserve H.15'>"],
  "presentation_guidance": "<how to present this variable in a financial problem — units, typical notation, conventions>"
}}

Rules:
- definitions[]: provide 1-2 entries grounded in the textbook context above. Cite the RAG chunk_id as passage_id.
- is_not[]: provide 1-3 entries for genuinely confusable variables in the same domain.
- common_errors[]: 2-4 brief statements (not questions).
- If the context does not cover a field, return null for scalar fields or [] for arrays.
- Do NOT invent citations — if you cannot find a textbook source in the context, set retrieval_status to "ungrounded"."""


def _make_provenance(status: str, model: str, hits: list[Any]) -> dict[str, Any]:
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


# ---------------------------------------------------------------------------
# Batch-mode helpers (called by run_pass_batch via the shared runner)
# ---------------------------------------------------------------------------


def _node_rag_query(var: dict[str, Any]) -> tuple[str, str]:
    """Return (node_id, rag_query_string) for a variable."""
    node_id = var.get("node_id", "")
    canonical = var.get("canonical_name", node_id)
    query = f"{canonical} {var.get('symbol', '')} financial definition formula usage"
    return node_id, query


def _apply_result(
    var: dict[str, Any],
    result: dict[str, Any],
    prov: dict[str, Any],
    hits: list[RagHit],
) -> list[str]:
    """Apply parsed LLM output to var in-place. Returns list of written field names.

    PRECONDITIONS:
        - result is a valid parsed JSON dict from the LLM.
        - prov is a standard provenance dict from make_provenance().
    POSTCONDITIONS:
        - var is mutated in-place for each field written.
        - Returns only the field names actually changed (not touched fields).
    """
    written: list[str] = []

    # definitions[] — only overwrite if no verified definition exists yet
    if not _has_verified_definition(var):
        raw_defs = result.get("definitions") or []
        if raw_defs and isinstance(raw_defs, list):
            new_defs = []
            for d in raw_defs[:2]:
                if not isinstance(d, dict):
                    continue
                new_defs.append({
                    "text": str(d.get("text", "")),
                    "citation": d.get("citation"),
                    "provenance": prov,
                })
            if new_defs:
                existing = [
                    x for x in (var.get("definitions", []) or [])
                    if isinstance(x, dict)
                    and (x.get("provenance") or {}).get("status") in ("verified", "rag_grounded")
                ]
                var["definitions"] = existing + new_defs
                written.append("definitions")

    # valid_range
    vr = result.get("valid_range")
    if vr and isinstance(vr, dict) and var.get("valid_range") is None:
        var["valid_range"] = {
            "min": vr.get("min"),
            "max": vr.get("max"),
            "min_inclusive": vr.get("min_inclusive", True),
            "max_inclusive": vr.get("max_inclusive", True),
            "description": vr.get("description", ""),
            "unit": vr.get("unit"),
        }
        written.append("valid_range")

    # is_not[]
    raw_is_not = result.get("is_not") or []
    if raw_is_not and isinstance(raw_is_not, list):
        existing_targets = {
            e.get("confusion_target", "") if isinstance(e, dict) else ""
            for e in (var.get("is_not", []) or [])
        }
        for entry in raw_is_not[:3]:
            if not isinstance(entry, dict):
                continue
            target = str(entry.get("confusion_target", ""))
            if target and target not in existing_targets:
                var.setdefault("is_not", []).append({
                    "confusion_target": target,
                    "distinction": str(entry.get("distinction", "")),
                    "context": str(entry.get("context", "")),
                })
                existing_targets.add(target)
                written.append("is_not")

    # common_errors[]
    raw_errors = result.get("common_errors") or []
    if raw_errors and isinstance(raw_errors, list):
        existing = list(var.get("common_errors", []) or [])
        for err in raw_errors[:4]:
            if isinstance(err, str) and err and err not in existing:
                existing.append(err)
        if existing:
            var["common_errors"] = existing
            written.append("common_errors")

    # data_sources[]
    raw_ds = result.get("data_sources") or []
    if raw_ds and isinstance(raw_ds, list):
        existing = list(var.get("data_sources", []) or [])
        for ds in raw_ds[:4]:
            if isinstance(ds, str) and ds and ds not in existing:
                existing.append(ds)
        if existing:
            var["data_sources"] = existing
            written.append("data_sources")

    # presentation_guidance
    pg = result.get("presentation_guidance")
    if pg and isinstance(pg, str) and not var.get("presentation_guidance"):
        var["presentation_guidance"] = pg
        written.append("presentation_guidance")

    return written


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
    """Run pass 2 — variable narrative enrichment.

    Delegates to run_pass_batch() when go_client is available (batch mode,
    ~50× faster). Falls through to legacy sequential loop otherwise.
    """
    model = cfg.get("model", "google/gemini-2.5-flash")
    temperature = float(cfg.get("temperature", 0.0))
    max_tokens = int(cfg.get("max_tokens", 3072))
    rag_top_k = int(cfg.get("rag_top_k", 10))

    go: GoLlmClient | None = go_client or (llm if isinstance(llm, GoLlmClient) else None)

    variables = dkg.get("variables", []) or []

    if go is not None:
        return await run_pass_batch(
            pass_number=PASS_NUMBER,
            pass_name=PASS_NAME,
            field_label="narrative",
            nodes=variables,
            go_client=go,
            rag=rag,
            budget=budget,
            audit=audit,
            checkpoint=checkpoint,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            rag_top_k=rag_top_k,
            build_prompt_fn=_build_prompt,
            node_rag_query_fn=_node_rag_query,
            apply_result_fn=_apply_result,
            verbose=verbose,
            limit=limit,
        )

    # ── Legacy sequential fallback (go_client not available) ──────────────
    stats = PassStats(pass_number=PASS_NUMBER)
    stats.nodes_total = len(variables)
    sem = asyncio.Semaphore(concurrency)

    async def process_variable(var: dict[str, Any]) -> None:
        node_id = var.get("node_id", "")
        if checkpoint.is_done(PASS_NAME, node_id):
            stats.nodes_skipped += 1
            await audit.skip(node_id, "narrative", "already checkpointed")
            return

        canonical = var.get("canonical_name", node_id)
        rag_query = f"{canonical} {var.get('symbol', '')} financial definition formula usage"

        async with sem:
            t0 = time.perf_counter()
            hits = await rag.retrieve(rag_query, top_k=rag_top_k)
            rag_context = rag.format_context(hits, max_chunks=8)
            prompt = _build_prompt(var, rag_context)

            try:
                text, in_tok, out_tok = await llm.complete(
                    messages=[{"role": "user", "content": prompt}],
                    model=model, temperature=temperature,
                    max_tokens=max_tokens, json_mode=True,
                )
            except (LlmError, RuntimeError) as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=node_id, field="narrative", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=str(exc),
                    warnings=[str(exc)],
                )
                return

            wall_ms = (time.perf_counter() - t0) * 1000
            cost = 0.0
            try:
                cost = budget.charge(in_tok, out_tok, model)
            except BudgetExceededError:
                raise

            try:
                result = llm.extract_json(text)
                assert isinstance(result, dict)
            except Exception as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=node_id, field="narrative", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=text,
                    input_tokens=in_tok, output_tokens=out_tok,
                    cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"JSON parse failed: {exc}"],
                )
                checkpoint.mark_done(PASS_NAME, node_id)
                return

            from tracer_kb.enrichment.batch_runner import make_provenance as _mp
            prov = _mp("rag_grounded" if hits else "llm_inferred", model, hits)
            written_fields = _apply_result(var, result, prov, hits)

            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(f"  [pass2] {node_id}: wrote {written_fields}")

            await audit.write(
                node_id=node_id, field="narrative", action="write",
                rag_query=rag_query, rag_hits=hits, llm_model=model,
                llm_temperature=temperature, prompt=prompt, response=text,
                validation={"passed": True, "fields_written": written_fields},
                input_tokens=in_tok, output_tokens=out_tok,
                cost_usd=cost, wall_ms=wall_ms,
            )

            stats.total_cost_usd += cost
            stats.total_input_tokens += in_tok
            stats.total_output_tokens += out_tok
            stats.nodes_processed += 1
            checkpoint.mark_done(PASS_NAME, node_id)

    if limit is not None:
        variables = variables[:limit]
    for var in variables:
        try:
            await process_variable(var)
        except BudgetExceededError:
            raise
        except Exception as exc:
            node_id = var.get("node_id", "?")
            stats.nodes_errored += 1
            stats.warnings.append(f"{node_id}: {exc}")
            if verbose:
                print(f"  [pass2] ERROR {node_id}: {exc}")

    return stats
