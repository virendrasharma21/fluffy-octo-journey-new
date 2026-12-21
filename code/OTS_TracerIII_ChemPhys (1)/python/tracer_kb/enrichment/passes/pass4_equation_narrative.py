"""Pass 4 — Equation narrative enrichment.

For each equation in the DKG, retrieves RAG context and calls the LLM to populate:
  - definitions[]        grounded definitions with citations
  - use_case             when and why this equation is applied
  - function_context     mathematical and financial context
  - exception_cases[]    conditions under which the equation breaks down
  - common_errors[]      common mistakes when applying it
  - pedagogical_prerequisites[]  what must be understood first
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

PASS_NUMBER = 4
PASS_NAME = "pass_4"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _has_verified_definition(eq: dict[str, Any]) -> bool:
    for d in eq.get("definitions", []) or []:
        prov = d.get("provenance", {}) if isinstance(d, dict) else {}
        if isinstance(prov, dict) and prov.get("status") in ("verified", "rag_grounded"):
            return True
    return False


def _build_prompt(eq: dict[str, Any], rag_context: str) -> str:
    inputs = [
        v.get("variable_id", "") if isinstance(v, dict) else str(v)
        for v in (eq.get("input_variables", []) or [])
    ]
    output = eq.get("output_variable", {})
    if isinstance(output, dict):
        output_id = output.get("variable_id", "")
    else:
        output_id = str(output)

    return f"""You are enriching a financial equation node for a knowledge graph. Respond ONLY with valid JSON.

Equation:
  node_id: {eq.get("node_id", "")}
  canonical_name: {eq.get("canonical_name", "")}
  formula: {eq.get("formula", "")}
  input_variables: {json.dumps(inputs)}
  output_variable: {output_id}
  domain: {json.dumps(eq.get("domain", []))}
  existing definitions (may be LLM placeholders):
    {json.dumps([d.get("text", "") if isinstance(d, dict) else d for d in (eq.get("definitions", []) or [])[:1]])}

Textbook context:
{rag_context}

Return JSON with this schema:
{{
  "definitions": [
    {{
      "text": "<2-4 sentence definition of the equation's purpose and mechanics>",
      "citation": {{
        "author": null,
        "title": "<textbook title>",
        "year": null,
        "publisher_or_journal": null,
        "page": null,
        "section": null,
        "passage_id": "<RAG chunk_id from context, or null>",
        "isbn_or_doi": null,
        "retrieval_status": "verified"
      }}
    }}
  ],
  "use_case": "<when should a practitioner reach for this equation? 2-3 sentences>",
  "function_context": "<mathematical structure and what economic relationship it captures>",
  "exception_cases": [
    "<condition under which the equation produces invalid or unreliable results>"
  ],
  "common_errors": [
    "<mistake practitioners make when applying this equation>"
  ],
  "pedagogical_prerequisites": [
    "<canonical name of a concept that must be understood before this equation>"
  ]
}}

Rules:
- Provide 1-2 definitions grounded in the textbook context.
- exception_cases[]: 2-4 entries describing when the formula breaks down (e.g. boundary conditions, model assumptions violated).
- common_errors[]: 2-3 entries (brief imperative statements).
- pedagogical_prerequisites[]: 2-4 prerequisite concept names.
- Return null for use_case and function_context if you cannot ground them in the context."""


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
# Batch-mode helpers
# ---------------------------------------------------------------------------


def _node_rag_query(eq: dict[str, Any]) -> tuple[str, str]:
    node_id = eq.get("node_id", "")
    canonical = eq.get("canonical_name", node_id)
    formula = eq.get("formula", "")
    return node_id, f"{canonical} {formula} equation derivation use case assumptions"


def _apply_result(
    eq: dict[str, Any],
    result: dict[str, Any],
    prov: dict[str, Any],
    hits: list[RagHit],
) -> list[str]:
    written: list[str] = []

    if not _has_verified_definition(eq):
        raw_defs = result.get("definitions") or []
        new_defs = [
            {"text": str(d.get("text", "")), "citation": d.get("citation"), "provenance": prov}
            for d in raw_defs[:2] if isinstance(d, dict)
        ]
        if new_defs:
            existing = [
                x for x in (eq.get("definitions", []) or [])
                if isinstance(x, dict)
                and (x.get("provenance") or {}).get("status") in ("verified", "rag_grounded")
            ]
            eq["definitions"] = existing + new_defs
            written.append("definitions")

    uc = result.get("use_case")
    if uc and isinstance(uc, str) and not eq.get("use_case"):
        eq["use_case"] = uc
        written.append("use_case")

    fc = result.get("function_context")
    if fc and isinstance(fc, str) and not eq.get("function_context"):
        eq["function_context"] = fc
        written.append("function_context")

    raw_exc = result.get("exception_cases") or []
    if raw_exc and isinstance(raw_exc, list):
        existing = list(eq.get("exception_cases", []) or [])
        for s in raw_exc[:4]:
            if isinstance(s, str) and s and s not in existing:
                existing.append(s)
        eq["exception_cases"] = existing
        written.append("exception_cases")

    raw_errors = result.get("common_errors") or []
    if raw_errors and isinstance(raw_errors, list):
        existing = list(eq.get("common_errors", []) or [])
        for e in raw_errors[:3]:
            if isinstance(e, str) and e and e not in existing:
                existing.append(e)
        eq["common_errors"] = existing
        written.append("common_errors")

    raw_prereq = result.get("pedagogical_prerequisites") or []
    if raw_prereq and isinstance(raw_prereq, list):
        existing = list(eq.get("pedagogical_prerequisites", []) or [])
        for p in raw_prereq[:4]:
            if isinstance(p, str) and p and p not in existing:
                existing.append(p)
        eq["pedagogical_prerequisites"] = existing
        written.append("pedagogical_prerequisites")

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
    """Run pass 4 — equation narrative enrichment (batch mode via Go)."""
    model = cfg.get("model", "google/gemini-2.5-flash")
    temperature = float(cfg.get("temperature", 0.0))
    max_tokens = int(cfg.get("max_tokens", 3072))
    rag_top_k = int(cfg.get("rag_top_k", 10))

    go: GoLlmClient | None = go_client or (llm if isinstance(llm, GoLlmClient) else None)
    equations = dkg.get("equations", []) or []

    if go is not None:
        return await run_pass_batch(
            pass_number=PASS_NUMBER,
            pass_name=PASS_NAME,
            field_label="equation_narrative",
            nodes=equations,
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

    # ── Legacy sequential fallback ─────────────────────────────────────────
    stats = PassStats(pass_number=PASS_NUMBER)
    equations_to_run = equations[:limit] if limit is not None else equations
    stats.nodes_total = len(equations_to_run)
    sem = asyncio.Semaphore(concurrency)

    async def process_equation(eq: dict[str, Any]) -> None:
        node_id = eq.get("node_id", "")
        if checkpoint.is_done(PASS_NAME, node_id):
            stats.nodes_skipped += 1
            await audit.skip(node_id, "equation_narrative", "already checkpointed")
            return

        canonical = eq.get("canonical_name", node_id)
        formula = eq.get("formula", "")
        rag_query = f"{canonical} {formula} equation derivation use case assumptions"

        async with sem:
            t0 = time.perf_counter()
            hits = [] if rag is None else await rag.retrieve(rag_query, top_k=rag_top_k)
            rag_context = rag.format_context(hits, max_chunks=8) if (rag and hits) else "(no RAG context available)"
            prompt = _build_prompt(eq, rag_context)

            try:
                text, in_tok, out_tok = await llm.complete(
                    messages=[{"role": "user", "content": prompt}],
                    model=model, temperature=temperature,
                    max_tokens=max_tokens, json_mode=True,
                )
            except (LlmError, RuntimeError) as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=node_id, field="equation_narrative", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=str(exc),
                    warnings=[str(exc)],
                )
                return

            wall_ms = (time.perf_counter() - t0) * 1000
            cost = budget.charge(in_tok, out_tok, model)

            try:
                result = llm.extract_json(text)
                assert isinstance(result, dict)
            except Exception as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=node_id, field="equation_narrative", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=text,
                    input_tokens=in_tok, output_tokens=out_tok, cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"parse error: {exc}"],
                )
                checkpoint.mark_done(PASS_NAME, node_id)
                return

            prov = make_provenance("rag_grounded" if hits else "llm_inferred", model, hits)
            written_fields = _apply_result(eq, result, prov, hits)

            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(f"  [pass4] {node_id}: wrote {written_fields}")

            await audit.write(
                node_id=node_id, field="equation_narrative", action="write",
                rag_query=rag_query, rag_hits=hits, llm_model=model,
                llm_temperature=temperature, prompt=prompt, response=text,
                validation={"passed": True, "fields_written": written_fields},
                input_tokens=in_tok, output_tokens=out_tok, cost_usd=cost, wall_ms=wall_ms,
            )

            stats.total_cost_usd += cost
            stats.total_input_tokens += in_tok
            stats.total_output_tokens += out_tok
            stats.nodes_processed += 1
            checkpoint.mark_done(PASS_NAME, node_id)

    for eq in equations_to_run:
        try:
            await process_equation(eq)
        except BudgetExceededError:
            raise
        except Exception as exc:
            node_id = eq.get("node_id", "?")
            stats.nodes_errored += 1
            stats.warnings.append(f"{node_id}: {exc}")
            if verbose:
                print(f"  [pass4] ERROR {node_id}: {exc}")

    return stats
