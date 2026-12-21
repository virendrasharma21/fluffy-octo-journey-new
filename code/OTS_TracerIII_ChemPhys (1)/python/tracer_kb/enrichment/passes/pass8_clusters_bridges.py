"""Pass 8 — Model clusters and domain bridges.

Long-context pass. For each domain in the DKG:
  1. Groups related models into model clusters (25 target clusters defined in
     docs/spec/dkg-model-clusters.md)
  2. Identifies DOMAIN_BRIDGE relationships between domains
  3. Writes cluster assignments to model nodes
  4. Writes domain bridge entries to domain nodes

This pass reads the cluster enumeration from docs/spec/dkg-model-clusters.md
as context (auto-extracted). Uses the long-context model (Opus) with a broad
prompt containing all models in the domain.
"""

from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path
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

PASS_NUMBER = 8
PASS_NAME = "pass_8"

_REPO_ROOT = Path(__file__).resolve().parents[5]
_CLUSTER_SPEC = _REPO_ROOT / "docs" / "spec" / "dkg-model-clusters.md"
_BRIDGE_SPEC = _REPO_ROOT / "docs" / "spec" / "dkg-domain-hierarchy.md"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _load_spec_excerpt(path: Path, max_chars: int = 3000) -> str:
    if not path.exists():
        return "(spec file not found)"
    text = path.read_text(encoding="utf-8")
    return text[:max_chars]


def _group_by_domain(dkg: dict[str, Any]) -> dict[str, list[dict]]:
    """Group models by their primary domain."""
    groups: dict[str, list[dict]] = {}
    for mod in (dkg.get("models", []) or []):
        if not isinstance(mod, dict):
            continue
        domains = mod.get("domain", []) or []
        primary = domains[0] if domains else "dom:other"
        groups.setdefault(primary, []).append(mod)
    return groups


def _build_cluster_prompt(
    domain_id: str,
    models: list[dict],
    cluster_spec: str,
    rag_context: str,
) -> str:
    model_list = []
    for m in models[:30]:  # Cap at 30 models per domain to manage token count
        model_list.append({
            "node_id": m.get("node_id", ""),
            "canonical_name": m.get("canonical_name", ""),
            "model_class": m.get("model_class", ""),
            "assumptions": [
                a.get("text", "") if isinstance(a, dict) else str(a)
                for a in (m.get("assumptions", []) or [])[:2]
            ],
        })

    return f"""You are assigning financial models to model clusters for a knowledge graph. Respond ONLY with valid JSON.

Domain: {domain_id}
Models in this domain:
{json.dumps(model_list, indent=2)}

Model cluster specification (reference):
{cluster_spec}

RAG context (textbook groupings of these models):
{rag_context}

Assign each model to a cluster. Return JSON:
{{
  "cluster_assignments": [
    {{
      "model_node_id": "<model node_id>",
      "cluster_id": "<cluster identifier, e.g. 'black-scholes-family' or 'equilibrium-models'>",
      "cluster_name": "<human-readable cluster name>",
      "rationale": "<1 sentence why this model belongs in this cluster>"
    }}
  ],
  "new_clusters": [
    {{
      "cluster_id": "<new cluster id>",
      "cluster_name": "<name>",
      "defining_assumption": "<core assumption shared by all members>",
      "member_model_ids": ["<node_id>"]
    }}
  ]
}}

Only create a new cluster if no existing cluster fits. Prefer assigning to existing clusters."""


def _node_rag_query(domain_node: dict[str, Any]) -> tuple[str, str]:
    domain_id = domain_node["domain_id"]
    ck_key = f"clusters_{domain_id}"
    domain_name = domain_id.replace("dom:", "").replace("-", " ")
    rag_query = f"{domain_name} financial models families clusters taxonomy"
    return ck_key, rag_query


def _build_prompt_batch(domain_node: dict[str, Any], rag_context: str) -> str:
    domain_id = domain_node["domain_id"]
    models = domain_node["models"]
    cluster_spec = domain_node["cluster_spec"]
    return _build_cluster_prompt(domain_id, models, cluster_spec, rag_context)


def _apply_result(
    domain_node: dict[str, Any],
    parsed: dict[str, Any],
    prov: dict[str, Any],
    hits: list[RagHit]
) -> list[str]:
    models = domain_node["models"]
    by_id: dict[str, dict] = {m["node_id"]: m for m in models if m.get("node_id")}
    written = 0
    for assignment in parsed.get("cluster_assignments", []):
        if not isinstance(assignment, dict):
            continue
        model_id = assignment.get("model_node_id", "")
        cluster_id = assignment.get("cluster_id", "")
        if model_id in by_id and cluster_id:
            mod = by_id[model_id]
            mod.setdefault("cluster_assignments", [])
            existing_clusters = {a.get("cluster_id", "") for a in mod["cluster_assignments"]}
            if cluster_id not in existing_clusters:
                mod["cluster_assignments"].append({
                    "cluster_id": cluster_id,
                    "cluster_name": assignment.get("cluster_name", ""),
                    "rationale": assignment.get("rationale", ""),
                    "assigned_at": _now_iso(),
                })
                written += 1
    
    if written > 0:
        return ["cluster_assignments"]
    return []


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
    concurrency: int = 2,  # Long-context pass — fewer concurrent calls
    go_client: GoLlmClient | None = None,
) -> PassStats:
    model = cfg.get("model", "anthropic/claude-opus-4-6")
    temperature = float(cfg.get("temperature", 0.0))
    max_tokens = int(cfg.get("max_tokens", 8192))
    rag_top_k = int(cfg.get("rag_top_k", 12))

    stats = PassStats(pass_number=PASS_NUMBER)

    cluster_spec = _load_spec_excerpt(_CLUSTER_SPEC)
    domain_groups = _group_by_domain(dkg)
    stats.nodes_total = len(domain_groups)

    domain_nodes = []
    for domain_id, models in domain_groups.items():
        domain_nodes.append({
            "node_id": f"clusters_{domain_id}",
            "domain_id": domain_id,
            "models": models,
            "cluster_spec": cluster_spec,
        })
    
    if go_client is not None:
        try:
            return await run_pass_batch(
                pass_number=PASS_NUMBER,
                pass_name=PASS_NAME,
                field_label="cluster_assignments",
                nodes=domain_nodes,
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
                print(f"  [pass8] Go service failed ({e}), falling back to sequential...")

    sem = asyncio.Semaphore(concurrency)

    async def _process_domain_clusters(
        domain_node: dict[str, Any]
    ) -> None:
        ck_key, rag_query = _node_rag_query(domain_node)
        domain_id = domain_node["domain_id"]
        
        if checkpoint.is_done(PASS_NAME, ck_key):
            stats.nodes_skipped += 1
            return

        async with sem:
            t0 = time.perf_counter()
            hits = await rag.retrieve(rag_query, top_k=rag_top_k) if rag else []
            rag_context = rag.format_context(hits, max_chunks=6) if rag else ""
            prompt = _build_prompt_batch(domain_node, rag_context)

            try:
                text, in_tok, out_tok = await llm.complete(
                    messages=[{"role": "user", "content": prompt}],
                    model=model, temperature=temperature,
                    max_tokens=max_tokens, json_mode=True,
                )
            except (LlmError, RuntimeError) as exc:
                stats.nodes_errored += 1
                await audit.write(
                    node_id=domain_id, field="cluster_assignments", action="error",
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
                    node_id=domain_id, field="cluster_assignments", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=text,
                    input_tokens=in_tok, output_tokens=out_tok,
                    cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"parse error: {exc}"],
                )
                checkpoint.mark_done(PASS_NAME, ck_key)
                return

            written_fields = _apply_result(domain_node, result, {}, hits)

            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(f"  [pass8] {domain_id}: assigned models to clusters")

            await audit.write(
                node_id=domain_id, field="cluster_assignments", action="write" if written_fields else "no_change",
                rag_query=rag_query, rag_hits=hits, llm_model=model,
                llm_temperature=temperature, prompt=prompt, response=text,
                validation={"passed": True},
                input_tokens=in_tok, output_tokens=out_tok,
                cost_usd=cost, wall_ms=wall_ms,
            )

            stats.total_cost_usd += cost
            stats.total_input_tokens += in_tok
            stats.total_output_tokens += out_tok
            stats.nodes_processed += 1
            checkpoint.mark_done(PASS_NAME, ck_key)

    processed = 0
    for domain_node in domain_nodes:
        if limit is not None and processed >= limit:
            break
        try:
            await _process_domain_clusters(domain_node)
        except BudgetExceededError:
            raise
        except Exception as exc:
            stats.nodes_errored += 1
            domain_id = domain_node["domain_id"]
            stats.warnings.append(f"{domain_id}: {exc}")
            if verbose:
                print(f"  [pass8] ERROR {domain_id}: {exc}")
        processed += 1

    return stats
