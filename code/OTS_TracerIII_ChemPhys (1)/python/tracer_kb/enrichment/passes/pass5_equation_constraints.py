"""Pass 5 — Equation structured constraints.

For each equation, extracts structured constraints:
  - edge_cases[]          boundary conditions with AST-validated condition_evaluable
  - implicit_constraints[] hidden requirements not stated in the formula
  - overlays[]            regime-specific modifications

The key deliverable is `condition_evaluable` — a Python expression string that
can be safely evaluated (AST-checked) to True/False given the input variable
values. This is what makes constraints machine-verifiable for RLVR.

AST whitelist: arithmetic ops, comparisons, boolean ops, math.* calls, and
  variable names matching the equation's input_variables. No imports, no
  function calls beyond math.*.
"""

from __future__ import annotations

import ast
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

PASS_NUMBER = 5
PASS_NAME = "pass_5"

_ALLOWED_BUILTINS = {"abs", "min", "max", "round"}
_ALLOWED_MATH_ATTRS = {
    "sqrt", "log", "log10", "exp", "pow", "ceil", "floor",
    "pi", "e", "inf", "nan", "isfinite", "isinf", "isnan",
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _validate_condition_evaluable(expr: str, allowed_names: set[str]) -> tuple[bool, str]:
    """AST-validate a condition_evaluable expression.

    Returns (is_valid, error_message). error_message is "" when valid.
    Allowed: arithmetic, comparisons, booleans, math.* calls, allowed_names.
    Disallowed: imports, assignments, subscripts, attribute access except math.*
    """
    if not expr or not isinstance(expr, str):
        return False, "empty expression"
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        return False, f"syntax error: {exc}"

    class Visitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.errors: list[str] = []

        def visit_Name(self, node: ast.Name) -> None:
            if node.id not in allowed_names and node.id not in _ALLOWED_BUILTINS and node.id not in ("True", "False", "None"):
                self.errors.append(f"disallowed name: {node.id!r}")

        def visit_Attribute(self, node: ast.Attribute) -> None:
            # Only math.X is allowed
            if not (isinstance(node.value, ast.Name) and node.value.id == "math"):
                self.errors.append(f"disallowed attribute: {ast.unparse(node)}")
            elif node.attr not in _ALLOWED_MATH_ATTRS:
                self.errors.append(f"disallowed math attr: {node.attr!r}")
            # Don't visit children — we already validated the structure

        def visit_Call(self, node: ast.Call) -> None:
            if isinstance(node.func, ast.Name):
                if node.func.id not in _ALLOWED_BUILTINS:
                    self.errors.append(f"disallowed call: {node.func.id!r}")
            elif isinstance(node.func, ast.Attribute):
                pass  # handled by visit_Attribute
            else:
                self.errors.append("disallowed call expression")
            self.generic_visit(node)

        def visit_Import(self, _: Any) -> None:
            self.errors.append("import not allowed")

        def visit_ImportFrom(self, _: Any) -> None:
            self.errors.append("import not allowed")

    v = Visitor()
    v.visit(tree)
    if v.errors:
        return False, "; ".join(v.errors)
    return True, ""


def _get_input_var_names(eq: dict[str, Any]) -> set[str]:
    """Collect the symbol and variable_id slugs of all input variables."""
    names: set[str] = set()
    for iv in eq.get("input_variables", []) or []:
        if isinstance(iv, dict):
            sym = iv.get("symbol", "")
            vid = iv.get("variable_id", "")
            if sym:
                names.add(sym)
            if vid:
                # Use slug portion after colon
                parts = vid.split(":", 1)
                slug = parts[-1].replace("-", "_")
                names.add(slug)
        elif isinstance(iv, str):
            parts = iv.split(":", 1)
            names.add(parts[-1].replace("-", "_"))
    # Always allow common math identifiers
    names.update({"n", "t", "T", "r", "k", "i", "j", "dt", "dv"})
    return names


def _build_prompt(eq: dict[str, Any], rag_context: str) -> str:
    inputs = eq.get("input_variables", []) or []
    input_list = []
    for v in inputs:
        if isinstance(v, dict):
            sym = v.get("symbol", "")
            vid = v.get("variable_id", "")
            unit = v.get("unit", "")
            input_list.append(f"{sym or vid} ({unit})" if unit else (sym or vid))
        else:
            input_list.append(str(v))

    return f"""You are extracting structured constraints for a financial equation in a knowledge graph. Respond ONLY with valid JSON.

Equation:
  node_id: {eq.get("node_id", "")}
  canonical_name: {eq.get("canonical_name", "")}
  formula: {eq.get("formula", "")}
  inputs: {json.dumps(input_list)}
  exception_cases (from pass 4):
    {json.dumps((eq.get("exception_cases", []) or [])[:3])}

Textbook context:
{rag_context}

Extract structured constraints. Every constraint must be reducible to a machine-checkable yes/no.

Return JSON:
{{
  "edge_cases": [
    {{
      "description": "<human-readable description of the boundary condition>",
      "condition_evaluable": "<Python expression evaluating to True when the condition holds, using only input variable symbols, math.*, abs(), min(), max(). Example: 'sigma <= 0' or 'T <= 0'>",
      "condition_valid": true,
      "binding": "hard" | "soft" | "conditional_activation",
      "visibility": "stated" | "configurable" | "implicit" | "never_stated",
      "consequence": "<what happens when this condition holds>",
      "reference_formula": "<variant formula or null>"
    }}
  ],
  "implicit_constraints": [
    {{
      "description": "<requirement that is never stated but always assumed>",
      "condition_evaluable": "<Python expression or null if not machine-checkable>",
      "binding": "hard" | "soft",
      "visibility": "never_stated"
    }}
  ],
  "overlays": [
    {{
      "regime": "<market regime or condition name, e.g. 'negative rates', 'high volatility'>",
      "modification": "<how the equation changes under this regime>",
      "trigger_condition": "<when this overlay applies>"
    }}
  ]
}}

Rules for condition_evaluable:
- Use only: arithmetic operators (+, -, *, /, **, %), comparison operators (==, !=, <, <=, >, >=), boolean operators (and, or, not), math.* functions (sqrt, log, exp, abs), and the input variable symbol names above.
- No imports, no string literals, no subscripts.
- Example valid: "sigma > 0 and T > 0 and S > 0"
- Example invalid: "import math; math.sqrt(sigma)" (contains import)
- If you cannot write a valid expression, set condition_evaluable to null.

Provide 3-6 edge_cases, 2-4 implicit_constraints, 0-3 overlays."""


def _node_rag_query(eq: dict[str, Any]) -> tuple[str, str]:
    node_id = eq.get("node_id", "")
    canonical = eq.get("canonical_name", node_id)
    formula = eq.get("formula", "")
    query = (
        f"{canonical} {formula} boundary conditions constraints "
        "assumptions requirements violations edge cases"
    )
    return node_id, query


def _build_prompt_batch(eq: dict[str, Any], rag_context: str) -> str:
    return _build_prompt(eq, rag_context)


def _apply_result(
    eq: dict[str, Any],
    parsed: dict[str, Any],
    prov: dict[str, Any],
    hits: list[RagHit]
) -> list[str]:
    allowed_names = _get_input_var_names(eq)
    written_fields = []
    
    # edge_cases[]
    raw_ec = parsed.get("edge_cases") or []
    if raw_ec and isinstance(raw_ec, list):
        new_cases = []
        for ec in raw_ec[:6]:
            if not isinstance(ec, dict):
                continue
            ce = ec.get("condition_evaluable")
            if ce:
                is_valid, _ = _validate_condition_evaluable(str(ce), allowed_names)
                if not is_valid:
                    ce = None
            entry = {
                "description": str(ec.get("description", "")),
                "condition_evaluable": ce,
                "condition_valid": ce is not None,
                "binding": ec.get("binding", "hard"),
                "visibility": ec.get("visibility", "implicit"),
                "consequence": ec.get("consequence", ""),
                "reference_formula": ec.get("reference_formula"),
            }
            new_cases.append(entry)
        if new_cases:
            existing = list(eq.get("edge_cases", []) or [])
            existing_descs = {e.get("description", "") if isinstance(e, dict) else "" for e in existing}
            for nc in new_cases:
                if nc["description"] not in existing_descs:
                    existing.append(nc)
            eq["edge_cases"] = existing
            written_fields.append("edge_cases")

    # implicit_constraints[]
    raw_ic = parsed.get("implicit_constraints") or []
    if raw_ic and isinstance(raw_ic, list):
        existing_ic = list(eq.get("implicit_constraints", []) or [])
        existing_descs_ic = {e.get("description", "") if isinstance(e, dict) else "" for e in existing_ic}
        for ic in raw_ic[:4]:
            if not isinstance(ic, dict):
                continue
            ce = ic.get("condition_evaluable")
            if ce:
                is_valid, _ = _validate_condition_evaluable(str(ce), allowed_names)
                if not is_valid:
                    ce = None
            entry = {
                "description": str(ic.get("description", "")),
                "condition_evaluable": ce,
                "binding": ic.get("binding", "hard"),
                "visibility": "never_stated",
            }
            if entry["description"] not in existing_descs_ic:
                existing_ic.append(entry)
        if existing_ic:
            eq["implicit_constraints"] = existing_ic
            written_fields.append("implicit_constraints")

    # overlays[]
    raw_ov = parsed.get("overlays") or []
    if raw_ov and isinstance(raw_ov, list):
        existing_ov = list(eq.get("overlays", []) or [])
        existing_regimes = {e.get("regime", "") if isinstance(e, dict) else "" for e in existing_ov}
        for ov in raw_ov[:3]:
            if not isinstance(ov, dict):
                continue
            entry = {
                "regime": str(ov.get("regime", "")),
                "modification": str(ov.get("modification", "")),
                "trigger_condition": str(ov.get("trigger_condition", "")),
            }
            if entry["regime"] not in existing_regimes:
                existing_ov.append(entry)
        if existing_ov:
            eq["overlays"] = existing_ov
            written_fields.append("overlays")
            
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
    max_tokens = int(cfg.get("max_tokens", 2048))
    rag_top_k = int(cfg.get("rag_top_k", 8))

    stats = PassStats(pass_number=PASS_NUMBER)
    equations = dkg.get("equations", []) or []
    stats.nodes_total = len(equations)

    if go_client is not None:
        try:
            return await run_pass_batch(
                pass_number=PASS_NUMBER,
                pass_name=PASS_NAME,
                field_label="constraints",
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
                print(f"  [pass5] Go service failed ({e}), falling back to sequential...")

    sem = asyncio.Semaphore(concurrency)

    async def process_equation(eq: dict[str, Any]) -> None:
        node_id = eq.get("node_id", "")
        if checkpoint.is_done(PASS_NAME, node_id):
            stats.nodes_skipped += 1
            await audit.skip(node_id, "constraints", "already checkpointed")
            return

        node_id, rag_query = _node_rag_query(eq)

        async with sem:
            t0 = time.perf_counter()
            hits = await rag.retrieve(rag_query, top_k=rag_top_k) if rag else []
            rag_context = rag.format_context(hits, max_chunks=6) if rag else ""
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
                    node_id=node_id, field="constraints", action="error",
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
                    node_id=node_id, field="constraints", action="error",
                    rag_query=rag_query, rag_hits=hits, llm_model=model,
                    llm_temperature=temperature, prompt=prompt, response=text,
                    input_tokens=in_tok, output_tokens=out_tok,
                    cost_usd=cost, wall_ms=wall_ms,
                    warnings=[f"parse error: {exc}"],
                )
                checkpoint.mark_done(PASS_NAME, node_id)
                return

            written_fields = _apply_result(eq, result, {}, hits)

            if written_fields:
                stats.nodes_written += 1
                if verbose:
                    print(f"  [pass5] {node_id}: wrote {written_fields}")

            await audit.write(
                node_id=node_id, field="constraints", action="write" if written_fields else "no_change",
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
                print(f"  [pass5] ERROR {node_id}: {exc}")
        processed += 1

    return stats
