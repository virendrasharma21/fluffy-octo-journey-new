"""Pass 7 — Canonical scenarios extraction.

For each equation, extracts 2+ worked examples with specific numbers from
textbook RAG context. These become the ground-truth worked examples that
validate the equation's implementation in RLVR training data generation.

Output schema per scenario:
  scenario_id: str             unique identifier
  narrative: str               problem statement (prose)
  inputs: dict[str, float]     {symbol: value} with units implied by DKG
  reasoning_steps: list[str]   step-by-step solution
  output: {symbol: value}      expected output
  source_citation: Citation     textbook source
  difficulty: "introductory"|"intermediate"|"advanced"
  capability_tags: list[str]   which skills this scenario tests
"""

from __future__ import annotations

import asyncio
import hashlib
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

PASS_NUMBER = 7
PASS_NAME = "pass_7"

_VALID_DIFFICULTIES = {"introductory", "intermediate", "advanced"}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _scenario_id(node_id: str, idx: int) -> str:
    slug = node_id.replace(":", "_").replace("-", "_")
    return f"{slug}_s{idx:02d}"


def _build_prompt(eq: dict[str, Any], rag_context: str) -> str:
    inputs = []
    for iv in (eq.get("input_variables", []) or []):
        if isinstance(iv, dict):
            sym = iv.get("symbol", "")
            unit = iv.get("unit", "")
            inputs.append(f"{sym}" + (f" ({unit})" if unit else ""))
    output = eq.get("output_variable", {})
    if isinstance(output, dict):
        out_sym = output.get("symbol", "")
        out_unit = output.get("unit", "")
        out_str = f"{out_sym}" + (f" ({out_unit})" if out_unit else "")
    else:
        out_str = str(output)

    return f"""You are extracting worked examples for a financial equation from textbook sources. Respond ONLY with valid JSON.

Equation:
  node_id: {eq.get("node_id", "")}
  canonical_name: {eq.get("canonical_name", "")}
  formula: {eq.get("formula", "")}
  inputs: {json.dumps(inputs)}
  output: {out_str}
  use_case: {eq.get("use_case", "")}

Textbook context (look for worked examples with specific numbers):
{rag_context}

Extract 2-3 worked examples from the textbook context. ONLY use examples with specific numbers that you can verify by plugging into the formula. Do not invent numbers.

Return JSON:
{{
  "scenarios": [
    {{
      "narrative": "<Problem statement as a practitioner would encounter it, 2-4 sentences>",
      "inputs": {{
        "<input_symbol>": <numeric_value>
      }},
      "reasoning_steps": [
        "<Step 1: state what we need to compute>",
        "<Step 2: substitute values>",
        "<Step 3: compute intermediate results>",
        "<Step 4: final computation>"
      ],
      "output": {{
        "<output_symbol>": <numeric_value>
      }},
      "source_citation": {{
        "author": null,
        "title": "<textbook title from context>",
        "year": null,
        "page": "<page number from context or null>",
        "passage_id": "<RAG chunk_id from context above, or null>",
        "retrieval_status": "verified"
      }},
      "difficulty": "introductory" | "intermediate" | "advanced",
      "capability_tags": ["<financial skill 1>", "<financial skill 2>"]
    }}
  ]
}}

Rules:
- Only include scenarios where you found specific numbers in the textbook context.
- If you cannot find any worked examples, return {{"scenarios": []}}.
- reasoning_steps must be detailed enough to be graded step-by-step.
- capability_tags examples: ["bond_pricing", "discounted_cash_flow", "options_valuation", "risk_measurement"]
- difficulty: introductory = plug-and-chug, intermediate = requires judgment, advanced = multi-step with complications."""


def _node_rag_query(eq: dict[str, Any]) -> tuple[str, str]:
    node_id = eq.get("node_id", "")
    canonical = eq.get("canonical_name", node_id)
    rag_query = (
        f"{canonical} worked example numerical example problem solution "
        "step by step calculation"
    )
    return node_id, rag_query


def _build_prompt_batch(eq: dict[str, Any], rag_context: str) -> str:
    return _build_prompt(eq, rag_context)


def _apply_result(
    eq: dict[str, Any],
    parsed: dict[str, Any],
    prov: dict[str, Any],
    hits: list[RagHit]
) -> list[str]:
    node_id = eq.get("node_id", "")
    raw_scenarios = parsed.get("scenarios") or []
    existing = list(eq.get("canonical_scenarios", []) or [])
    existing_ids = {s.get("scenario_id", "") for s in existing if isinstance(s, dict)}
    model_version = eq.get("_model_version", "unknown")

    added = 0
    for idx, sc in enumerate(raw_scenarios[:3], start=len(existing) + 1):
        if not isinstance(sc, dict):
            continue
        if not sc.get("narrative") or not sc.get("inputs") or not sc.get("output"):
            continue
        sc_id = _scenario_id(node_id, idx)
        if sc_id in existing_ids:
            continue
        sc["scenario_id"] = sc_id
        sc["generated_at"] = _now_iso()
        sc["generator"] = "rag_v1"
        sc["model_version"] = model_version
        difficulty = sc.get("difficulty", "intermediate")
        if difficulty not in _VALID_DIFFICULTIES:
            sc["difficulty"] = "intermediate"
        existing.append(sc)
        existing_ids.add(sc_id)
        added += 1

    written_fields = []
    if added > 0:
        eq["canonical_scenarios"] = existing
        written_fields.append("canonical_scenarios")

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
    model = cfg.get("model", "anthropic/claude-sonnet-4-6")
    temperature = float(cfg.get("temperature", 0.2))
    max_tokens = int(cfg.get("max_tokens", 4096))
    rag_top_k = int(cfg.get("rag_top_k", 15))

    stats = PassStats(pass_number=PASS_NUMBER)
    equations = dkg.get("equations", []) or []
    stats.nodes_total = len(equations)

    for eq in equations:
        eq["_model_version"] = model

    if go_client is not None:
        try:
            return await run_pass_batch(
                pass_number=PASS_NUMBER,
                pass_name=PASS_NAME,
                field_label="canonical_scenarios",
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
                rag_rerank=True,
            )
        except GoLlmServiceError as e:
            if verbose:
                print(f"  [pass7] Go service failed ({e}), falling back to sequential...")

    sem = asyncio.Semaphore(concurrency)

    async def process_equation(eq: dict[str, Any]) -> None:
        node_id = eq.get("node_id", "")
        if checkpoint.is_done(PASS_NAME, node_id):
            stats.nodes_skipped += 1
            await audit.skip(node_id, "canonical_scenarios", "already checkpointed")
            return

        node_id, rag_query = _node_rag_query(eq)

        async with sem:
            t0 = time.perf_counter()
            hits = await rag.retrieve(rag_query, top_k=rag_top_k, rerank=True) if rag else []
            rag_context = rag.format_context(hits, max_chunks=10, max_chars_per_chunk=1000) if rag else ""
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
                    node_id=node_id, field="canonical_scenarios", action="error",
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
                    node_id=node_id, field="canonical_scenarios", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=text,
                    input_tokens=in_tok, output_tokens=out_tok,
                    cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"parse error: {exc}"],
                )
                checkpoint.mark_done(PASS_NAME, node_id)
                return

            written_fields = _apply_result(eq, result, {}, hits)
            added = len(result.get("scenarios", [])) if written_fields else 0

            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(f"  [pass7] {node_id}: added {added} scenarios")

            await audit.write(
                node_id=node_id, field="canonical_scenarios", action="write" if written_fields else "no_change",
                rag_query=rag_query, rag_hits=hits, llm_model=model,
                llm_temperature=temperature, prompt=prompt, response=text,
                validation={"passed": True, "scenarios_added": added},
                input_tokens=in_tok, output_tokens=out_tok,
                cost_usd=cost, wall_ms=wall_ms,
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
                print(f"  [pass7] ERROR {node_id}: {exc}")
        processed += 1

    return stats
