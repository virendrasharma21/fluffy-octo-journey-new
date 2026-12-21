"""Pass 6 — Dimensional chain computation.

For each equation, computes the dimensional analysis of the formula using
LLM + RAG (textbook-grounded). Writes:
  - dimensional_chain         string like "USD / (% × years) = USD"
  - dimensional_chain_status  "consistent" | "inconsistent" | "partial"

The LLM is asked to walk the formula variable-by-variable, assign units from
the RAG context (textbook sources), propagate units through the formula,
and flag inconsistencies.

Inconsistencies are valuable signal — they surface genuine bugs or ambiguities
in the DKG's unit assignments.
"""

from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from typing import Any

from tracer_kb.enrichment.audit_log import AuditLog
from tracer_kb.enrichment.budget import BudgetEnforcer, BudgetExceededError
from tracer_kb.enrichment.checkpoint import CheckpointStore
from tracer_kb.enrichment.llm_client import LlmClient, LlmError
from tracer_kb.enrichment.rag_client import RagClient
from tracer_kb.enrichment.batch_runner import run_pass_batch
from tracer_kb.enrichment.go_llm_client import GoLlmClient, GoLlmServiceError
from tracer_kb.enrichment.rag_client import RagHit
from tracer_kb.enrichment.passes import PassStats

PASS_NUMBER = 6
PASS_NAME = "pass_6"

_VALID_STATUSES = {"consistent", "inconsistent", "partial", "dimensionless", "unknown"}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _gather_variable_units(eq: dict[str, Any], dkg: dict[str, Any]) -> dict[str, str]:
    """Build a symbol → unit map from the DKG's variable nodes."""
    by_id: dict[str, dict] = {
        v["node_id"]: v for v in (dkg.get("variables", []) or [])
        if v.get("node_id")
    }
    units: dict[str, str] = {}
    for iv in eq.get("input_variables", []) or []:
        if isinstance(iv, dict):
            sym = iv.get("symbol", "")
            vid = iv.get("variable_id", "")
            unit = iv.get("unit", "")
            if not unit and vid in by_id:
                unit = by_id[vid].get("unit", "") or ""
            if sym:
                units[sym] = unit
    # output variable
    ov = eq.get("output_variable", {})
    if isinstance(ov, dict):
        sym = ov.get("symbol", "")
        vid = ov.get("variable_id", "")
        unit = ov.get("unit", "")
        if not unit and vid in by_id:
            unit = by_id[vid].get("unit", "") or ""
        if sym:
            units[sym] = unit
    return units


def _build_prompt(eq: dict[str, Any], units: dict[str, str], rag_context: str) -> str:
    unit_table = "\n".join(
        f"  {sym}: {unit or '(unit unknown)'}"
        for sym, unit in units.items()
    )
    return f"""You are performing dimensional analysis of a financial equation for a knowledge graph. Respond ONLY with valid JSON.

Equation:
  node_id: {eq.get("node_id", "")}
  canonical_name: {eq.get("canonical_name", "")}
  formula: {eq.get("formula", "")}

Variable units from the knowledge graph:
{unit_table}

Textbook context (use these to confirm or correct unit assignments):
{rag_context}

Perform dimensional analysis step by step:
1. Start with the formula's right-hand side.
2. Substitute each variable's unit.
3. Apply algebraic simplification (cancel matching units in numerator/denominator).
4. Compare to the output variable's unit.
5. Report whether the dimensions are consistent.

Return JSON:
{{
  "variable_units_confirmed": {{
    "<symbol>": "<confirmed unit from textbook context, or unknown>"
  }},
  "dimensional_chain": "<step-by-step chain string, e.g. 'USD / (% × yr) = USD/yr'>",
  "output_unit_derived": "<unit derived from the formula>",
  "output_unit_expected": "<unit of the output variable>",
  "status": "consistent" | "inconsistent" | "partial" | "dimensionless" | "unknown",
  "inconsistency_note": "<if inconsistent, what the mismatch is — null if consistent>",
  "warnings": ["<any caveats, e.g. 'assumes annualized rate'>"]
}}

Status rules:
  consistent    - derived output unit matches expected output unit
  inconsistent  - derived output unit does not match expected output unit
  partial       - can only partially verify (some variable units unknown)
  dimensionless - equation output is dimensionless (a ratio or probability)
  unknown       - cannot determine from available information"""


def _node_rag_query(eq: dict[str, Any]) -> tuple[str, str]:
    node_id = eq.get("node_id", "")
    canonical = eq.get("canonical_name", node_id)
    formula = eq.get("formula", "")
    units = eq.get("_units", {})
    query = (
        f"{canonical} {formula} dimensional analysis units "
        + " ".join(f"{sym} units" for sym in list(units.keys())[:5])
    )
    return node_id, query


def _build_prompt_batch(eq: dict[str, Any], rag_context: str) -> str:
    return _build_prompt(eq, eq.get("_units", {}), rag_context)


def _apply_result(
    eq: dict[str, Any],
    parsed: dict[str, Any],
    prov: dict[str, Any],
    hits: list[RagHit]
) -> list[str]:
    chain = parsed.get("dimensional_chain", "")
    status = parsed.get("status", "unknown")
    if status not in _VALID_STATUSES:
        status = "unknown"

    written_fields = []
    if chain:
        eq["dimensional_chain"] = str(chain)
        written_fields.append("dimensional_chain")
    if status:
        eq["dimensional_chain_status"] = status
        written_fields.append("dimensional_chain_status")

    inconsistency_note = parsed.get("inconsistency_note")
    if inconsistency_note and status == "inconsistent":
        eq.setdefault("dimensional_chain_warnings", [])
        if inconsistency_note not in eq["dimensional_chain_warnings"]:
            eq["dimensional_chain_warnings"].append(inconsistency_note)

    return written_fields


async def run(
    dkg: dict[str, Any],
    rag: RagClient | None,
    llm: LlmClient,
    budget: BudgetEnforcer,
    audit: AuditLog,
    checkpoint: CheckpointStore,
    cfg: dict[str, Any],
    *,
    verbose: bool = False,
    limit: int | None = None,
    concurrency: int = 4,
    go_client: GoLlmClient | None = None,
) -> PassStats:
    model = cfg.get("model", "anthropic/claude-opus-4-6")
    temperature = float(cfg.get("temperature", 0.0))
    max_tokens = int(cfg.get("max_tokens", 2048))
    rag_top_k = int(cfg.get("rag_top_k", 10))

    stats = PassStats(pass_number=PASS_NUMBER)
    equations = dkg.get("equations", []) or []
    stats.nodes_total = len(equations)
    
    for eq in equations:
        eq["_units"] = _gather_variable_units(eq, dkg)

    if go_client is not None:
        try:
            return await run_pass_batch(
                pass_number=PASS_NUMBER,
                pass_name=PASS_NAME,
                field_label="dimensional_chain",
                nodes=equations,
                go_client=go_client,
                rag=rag,
                budget=budget,
                audit=audit,
                checkpoint=checkpoint,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                rag_top_k=rag_top_k,
                build_prompt_fn=_build_prompt_batch,
                node_rag_query_fn=_node_rag_query,
                apply_result_fn=_apply_result,
                verbose=verbose,
                limit=limit,
            )
        except GoLlmServiceError as e:
            if verbose:
                print(f"  [pass6] Go service failed ({e}), falling back to sequential...")

    sem = asyncio.Semaphore(concurrency)

    async def process_equation(eq: dict[str, Any]) -> None:
        node_id = eq.get("node_id", "")
        if checkpoint.is_done(PASS_NAME, node_id):
            stats.nodes_skipped += 1
            await audit.skip(node_id, "dimensional_chain", "already checkpointed")
            return

        node_id, rag_query = _node_rag_query(eq)

        async with sem:
            t0 = time.perf_counter()
            hits = await rag.retrieve(rag_query, top_k=rag_top_k) if rag else []
            rag_context = rag.format_context(hits, max_chunks=6) if rag else ""
            prompt = _build_prompt_batch(eq, rag_context)

            try:
                text, in_tok, out_tok = await llm.complete(
                    messages=[{"role": "user", "content": prompt}],
                    model=model, temperature=temperature,
                    max_tokens=max_tokens, json_mode=True,
                )
            except (LlmError, RuntimeError) as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=node_id, field="dimensional_chain", action="error",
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
                    node_id=node_id, field="dimensional_chain", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=text,
                    input_tokens=in_tok, output_tokens=out_tok,
                    cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"parse error: {exc}"],
                )
                checkpoint.mark_done(PASS_NAME, node_id)
                return

            written_fields = _apply_result(eq, result, {}, hits)
            status = eq.get("dimensional_chain_status", "unknown")
            inconsistency_note = result.get("inconsistency_note")

            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(
                        f"  [pass6] {node_id}: {status}"
                        + (f" ⚠ {inconsistency_note}" if status == "inconsistent" else "")
                    )

            await audit.write(
                node_id=node_id, field="dimensional_chain", action="write",
                rag_query=rag_query, rag_hits=hits, llm_model=model,
                llm_temperature=temperature, prompt=prompt, response=text,
                validation={
                    "passed": True,
                    "status": status,
                    "inconsistency": inconsistency_note,
                    "fields_written": written_fields,
                },
                input_tokens=in_tok, output_tokens=out_tok,
                cost_usd=cost, wall_ms=wall_ms,
                warnings=list(result.get("warnings", [])),
            )

            stats.total_cost_usd += cost
            stats.total_input_tokens += in_tok
            stats.total_output_tokens += out_tok
            stats.nodes_processed += 1
            checkpoint.mark_done(PASS_NAME, node_id)

    processed = 0
    for eq in equations:
        if limit is not None and processed >= limit:
            break
        try:
            await process_equation(eq)
        except BudgetExceededError:
            raise
        except Exception as exc:
            node_id = eq.get("node_id", "?")
            stats.nodes_errored += 1
            stats.warnings.append(f"{node_id}: {exc}")
            if verbose:
                print(f"  [pass6] ERROR {node_id}: {exc}")
        processed += 1

    return stats
