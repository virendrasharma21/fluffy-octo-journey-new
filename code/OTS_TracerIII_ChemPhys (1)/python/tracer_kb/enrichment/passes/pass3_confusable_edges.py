"""Pass 3 — confusable_with[] bidirectional edge construction.

For each variable that has `is_not[]` entries (populated by pass 2), verifies
whether a bidirectional `confusable_with` edge should be created between the
two variables, and writes it if the LLM confirms.

Also scans for variables with the same symbol appearing in different domains —
these are strong candidates for confusable pairs.

The `confusable_with` schema (from ConfusableWithEntry in common_dkg.py):
  variable_id: str          # the OTHER variable's node_id
  distinction: str          # precise one-sentence distinction
  context: str | None       # when confusion arises
  severity: "low"|"medium"|"high"
"""

from __future__ import annotations

import asyncio
import json
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from tracer_kb.enrichment.audit_log import AuditLog
from tracer_kb.enrichment.budget import BudgetEnforcer, BudgetExceededError
from tracer_kb.enrichment.checkpoint import CheckpointStore
from tracer_kb.enrichment.llm_client import LlmClient, LlmError
from tracer_kb.enrichment.rag_client import RagClient
from tracer_kb.enrichment.passes import PassStats

from tracer_kb.enrichment.batch_runner import run_pass_batch
from tracer_kb.enrichment.go_llm_client import GoLlmClient, GoLlmServiceError
from tracer_kb.enrichment.rag_client import RagHit

PASS_NUMBER = 3
PASS_NAME = "pass_3"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _build_candidate_pairs(
    variables: list[dict[str, Any]],
) -> list[tuple[dict, dict]]:
    """Find candidate confusable pairs from is_not[] entries and shared symbols."""
    by_id: dict[str, dict] = {v["node_id"]: v for v in variables if v.get("node_id")}

    pairs: set[tuple[str, str]] = set()

    # Source 1: is_not entries pointing to other variables
    for var in variables:
        vid = var.get("node_id", "")
        for entry in var.get("is_not", []) or []:
            if not isinstance(entry, dict):
                continue
            target = entry.get("confusion_target", "")
            # Normalize: target may be a canonical_name rather than a node_id
            # Try to match by node_id first, then by canonical_name
            if target in by_id:
                pair = tuple(sorted([vid, target]))
                pairs.add(pair)  # type: ignore[arg-type]
            else:
                # Try matching by canonical_name
                for other_var in variables:
                    if other_var.get("canonical_name", "") == target:
                        pair = tuple(sorted([vid, other_var["node_id"]]))
                        pairs.add(pair)  # type: ignore[arg-type]
                        break

    # Source 2: same symbol, different domain
    by_symbol: dict[str, list[dict]] = defaultdict(list)
    for var in variables:
        sym = (var.get("symbol") or "").strip()
        if sym and len(sym) <= 5:  # Only short symbols (R, r, sigma, etc.)
            by_symbol[sym].append(var)
    for sym, sym_vars in by_symbol.items():
        if len(sym_vars) < 2:
            continue
        for i in range(len(sym_vars)):
            for j in range(i + 1, len(sym_vars)):
                a, b = sym_vars[i], sym_vars[j]
                pair = tuple(sorted([a["node_id"], b["node_id"]]))
                pairs.add(pair)  # type: ignore[arg-type]

    result = []
    for id_a, id_b in pairs:
        va = by_id.get(id_a)
        vb = by_id.get(id_b)
        if va and vb:
            result.append((va, vb))
    return result


def _has_confusable_entry(var: dict, other_id: str) -> bool:
    for e in var.get("confusable_with", []) or []:
        if isinstance(e, dict) and e.get("variable_id") == other_id:
            return True
    return False


def _build_prompt(va: dict, vb: dict, rag_context: str) -> str:
    return f"""Determine if two financial variables should be marked as "confusable_with" each other in a knowledge graph.

Variable A:
  node_id: {va.get("node_id", "")}
  canonical_name: {va.get("canonical_name", "")}
  symbol: {va.get("symbol", "")}
  economic_type: {va.get("economic_type", "")}
  domain: {json.dumps(va.get("domain", []))}

Variable B:
  node_id: {vb.get("node_id", "")}
  canonical_name: {vb.get("canonical_name", "")}
  symbol: {vb.get("symbol", "")}
  economic_type: {vb.get("economic_type", "")}
  domain: {json.dumps(vb.get("domain", []))}

Context:
{rag_context}

Return JSON:
{{
  "confusable": true | false,
  "severity": "low" | "medium" | "high",
  "distinction_a_to_b": "<precise one-sentence distinction: A is NOT B because...>",
  "distinction_b_to_a": "<precise one-sentence distinction: B is NOT A because...>",
  "context": "<when does confusion arise in practice?>",
  "justification": "<why or why not confusable>"
}}

Set "confusable" to true only if a finance practitioner or student could genuinely mistake one for the other (e.g. same symbol in different contexts, similar names, related concepts).
Severity: high = commonly confused and leads to significant error, medium = occasionally confused, low = rarely confused but worth flagging."""


def _make_entry(
    variable_id: str, distinction: str, context: str, severity: str
) -> dict[str, Any]:
    return {
        "variable_id": variable_id,
        "distinction": distinction,
        "context": context,
        "severity": severity,
    }


def _node_rag_query(pair_node: dict[str, Any]) -> tuple[str, str]:
    va, vb = pair_node["_va"], pair_node["_vb"]
    pair_id = pair_node["node_id"]
    query = (
        f"{va.get('canonical_name', '')} versus "
        f"{vb.get('canonical_name', '')} difference distinction"
    )
    return pair_id, query

def _build_prompt_batch(pair_node: dict[str, Any], rag_context: str) -> str:
    return _build_prompt(pair_node["_va"], pair_node["_vb"], rag_context)

def _apply_result(
    pair_node: dict[str, Any],
    parsed: dict[str, Any],
    prov: dict[str, Any],
    hits: list[RagHit]
) -> list[str]:
    va, vb = pair_node["_va"], pair_node["_vb"]
    confusable = bool(parsed.get("confusable", False))
    written_fields = []
    
    if confusable:
        severity = parsed.get("severity", "medium")
        if severity not in ("low", "medium", "high"):
            severity = "medium"
        ctx = str(parsed.get("context", ""))
        d_a = str(parsed.get("distinction_a_to_b", ""))
        d_b = str(parsed.get("distinction_b_to_a", ""))

        # Write A → B
        if not _has_confusable_entry(va, vb["node_id"]) and d_a:
            va.setdefault("confusable_with", []).append(
                _make_entry(vb["node_id"], d_a, ctx, severity)
            )
            written_fields.append(f"confusable_(A->B)")
        # Write B → A
        if not _has_confusable_entry(vb, va["node_id"]) and d_b:
            vb.setdefault("confusable_with", []).append(
                _make_entry(va["node_id"], d_b, ctx, severity)
            )
            written_fields.append(f"confusable_(B->A)")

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
    model = cfg.get("model", "accounts/fireworks/models/deepseek-r1")
    temperature = float(cfg.get("temperature", 0.0))
    max_tokens = int(cfg.get("max_tokens", 1024))
    rag_top_k = int(cfg.get("rag_top_k", 8))

    stats = PassStats(pass_number=PASS_NUMBER)
    variables = dkg.get("variables", []) or []

    candidate_pairs = _build_candidate_pairs(variables)
    stats.nodes_total = len(candidate_pairs)
    if verbose:
        print(f"  [pass3] found {len(candidate_pairs)} candidate confusable pairs")

    wrapped_nodes = [
        {
            "node_id": f"{va['node_id']}__vs__{vb['node_id']}",
            "_va": va,
            "_vb": vb,
        }
        for va, vb in candidate_pairs
    ]

    if go_client is not None:
        try:
            return await run_pass_batch(
                pass_number=PASS_NUMBER,
                pass_name=PASS_NAME,
                field_label="confusable_with",
                nodes=wrapped_nodes,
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
                print(f"  [pass3] Go service failed ({e}), falling back to sequential...")

    # Legacy Sequential Path
    sem = asyncio.Semaphore(concurrency)

    async def process_pair(pair_node: dict[str, Any]) -> None:
        va, vb = pair_node["_va"], pair_node["_vb"]
        pair_id = pair_node["node_id"]
        if checkpoint.is_done(PASS_NAME, pair_id):
            stats.nodes_skipped += 1
            return

        rag_query = (
            f"{va.get('canonical_name', '')} versus "
            f"{vb.get('canonical_name', '')} difference distinction"
        )

        async with sem:
            t0 = time.perf_counter()
            hits = await rag.retrieve(rag_query, top_k=rag_top_k) if rag else []
            rag_context = rag.format_context(hits, max_chunks=5) if rag else ""
            prompt = _build_prompt(va, vb, rag_context)

            try:
                text, in_tok, out_tok = await llm.complete(
                    messages=[{"role": "user", "content": prompt}],
                    model=model, temperature=temperature,
                    max_tokens=max_tokens, json_mode=True,
                )
            except (LlmError, RuntimeError) as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=pair_id, field="confusable_with", action="error",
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
                    node_id=pair_id, field="confusable_with", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=text,
                    input_tokens=in_tok, output_tokens=out_tok,
                    cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"parse error: {exc}"],
                )
                checkpoint.mark_done(PASS_NAME, pair_id)
                return

            written_fields = _apply_result(pair_node, result, {}, hits)
            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(
                        f"  [pass3] {va['node_id']} <-> {vb['node_id']} "
                        f"severity={result.get('severity', 'medium')}"
                    )

            await audit.write(
                node_id=pair_id, field="confusable_with",
                action="write" if written_fields else "no_change",
                rag_query=rag_query, rag_hits=hits, llm_model=model,
                llm_temperature=temperature, prompt=prompt, response=text,
                validation={"passed": True, "confusable": True if written_fields else False},
                input_tokens=in_tok, output_tokens=out_tok,
                cost_usd=cost, wall_ms=wall_ms,
            )

            stats.total_cost_usd += cost
            stats.total_input_tokens += in_tok
            stats.total_output_tokens += out_tok
            stats.nodes_processed += 1
            checkpoint.mark_done(PASS_NAME, pair_id)

    processed = 0
    for wrapped_node in wrapped_nodes:
        if limit is not None and processed >= limit:
            break
        try:
            await process_pair(wrapped_node)
        except BudgetExceededError:
            raise
        except Exception as exc:
            stats.nodes_errored += 1
            pair_id = wrapped_node["node_id"]
            stats.warnings.append(f"{pair_id}: {exc}")
            if verbose:
                print(f"  [pass3] ERROR {pair_id}: {exc}")
        processed += 1

    return stats
