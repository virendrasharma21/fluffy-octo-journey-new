#!/usr/bin/env python3
"""LLM batch enrichment over RAG-enriched RLVR test cases.

For each case, sends parallel LLM jobs via the Go fan-out service to:
1. Rewrite exhibit documents into polished, realistic financial prose
2. Generate scenario narratives grounded in the world state
3. Synthesize ideal step-by-step responses using GT + RAG quotes
4. Generate confusable-aware distractor passages

Usage:
    python scripts/enrich_cases_llm_batch.py \
        --cases data/rlvr/god_tier_5_enriched.json \
        --output data/rlvr/god_tier_5_llm.json \
        --model anthropic/claude-sonnet-4-6
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

import httpx

warnings.filterwarnings("ignore")

LLM_URL = "http://localhost:8788/llm/batch"
TIMEOUT = 120.0
MODEL = "anthropic/claude-sonnet-4-6"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="data/rlvr/god_tier_5_enriched.json")
    parser.add_argument("--output", default="data/rlvr/god_tier_5_llm.json")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--max-tokens", type=int, default=2048)
    args = parser.parse_args()

    with open(args.cases) as f:
        data = json.load(f)

    client = httpx.Client(timeout=TIMEOUT)

    health = client.get("http://localhost:8788/health").json()
    budget = health.get("budget_remaining_usd", 0)
    print(f"Go fan-out ready. Budget: ${budget:.2f}. Model: {args.model}")

    total_cost = 0.0
    total_jobs = 0

    for i, case in enumerate(data.get("cases", []), 1):
        print(f"\n{'='*60}")
        print(f"Case {i}: {case['case_id']} ({case['domain'][:50]})")
        print(f"{'='*60}")

        jobs = _build_jobs_for_case(case, args.model, args.max_tokens)
        print(f"  Prepared {len(jobs)} LLM jobs")

        if not jobs:
            continue

        batches = [jobs[j:j+20] for j in range(0, len(jobs), 20)]
        results: list[dict] = []

        for batch_idx, batch in enumerate(batches):
            print(f"  Batch {batch_idx+1}/{len(batches)} ({len(batch)} jobs)...", end=" ", flush=True)
            resp = client.post(LLM_URL, json={"jobs": batch})
            batch_resp = resp.json()

            batch_results = batch_resp.get("results") or []
            cost = batch_resp.get("total_cost_usd", 0)
            wall = batch_resp.get("total_wall_ms", 0)
            total_cost += cost
            total_jobs += len(batch)

            ok = sum(1 for r in batch_results if not r.get("error"))
            err = sum(1 for r in batch_results if r.get("error"))
            print(f"${cost:.4f} | {wall:.0f}ms | {ok} ok {err} err")

            results.extend(batch_results)

        _apply_results(case, results)

    client.close()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\nTotal: {total_jobs} LLM jobs | ${total_cost:.4f} cost")
    print(f"Wrote to {out_path} ({out_path.stat().st_size:,} bytes)")
    return 0


def _build_jobs_for_case(case: dict, model: str, max_tokens: int) -> list[dict]:
    """Build all LLM jobs for one test case."""
    jobs: list[dict] = []
    case_id = case["case_id"]
    world = case["world"]
    enrichment = case.get("rag_enrichment", {})
    gt_steps = case["canonical"]["ground_truth"]["steps"]
    exhibits = case["observed"]["exhibits"]

    world_ctx = (
        f"Scenario: A {world['entity_type']} in {world['jurisdiction']}, "
        f"market regime: {world['regime']}, currency: {world['currency']}, "
        f"time horizon: {world['time_horizon']}."
    )

    # Job 1: Rewrite each exhibit into polished financial prose
    for j, ex in enumerate(exhibits):
        rag_quotes = _gather_rag_for_exhibit(ex, enrichment)
        jobs.append({
            "job_id": f"{case_id}:exhibit:{j}",
            "node_id": case_id,
            "field": f"exhibit_{j}",
            "model": model,
            "max_tokens": max_tokens,
            "json_mode": False,
            "system": "You are a financial document specialist. Rewrite the given exhibit into polished, realistic financial document prose. Preserve ALL numeric values exactly. Add realistic context, headers, footnotes, and professional formatting. Include source attribution.",
            "messages": [{"role": "user", "content": _exhibit_rewrite_prompt(ex, world_ctx, rag_quotes)}],
        })

    # Job 2: Generate ideal step-by-step response for each equation chain
    for j, step in enumerate(gt_steps[:10]):
        eq_ctx = enrichment.get("equation_contexts", {}).get(step["equation_id"], {})
        quotes = eq_ctx.get("quotes", [])
        var_defs = {pk: enrichment.get("variable_definitions", {}).get(pk, {})
                    for pk in step["inputs_used"]}

        jobs.append({
            "job_id": f"{case_id}:ideal_step:{j}",
            "node_id": step["equation_id"],
            "field": f"ideal_step_{j}",
            "model": model,
            "max_tokens": 1024,
            "json_mode": True,
            "system": "You are a senior financial analyst writing a detailed worked solution. Show every calculation step, cite relevant financial concepts, and explain reasoning. Return JSON: {\"step_narrative\": \"...\", \"calculation\": \"...\", \"result_interpretation\": \"...\", \"relevant_concepts\": [\"...\"]}",
            "messages": [{"role": "user", "content": _ideal_step_prompt(step, quotes, var_defs, world_ctx)}],
        })

    # Job 3: Generate scenario narrative
    jobs.append({
        "job_id": f"{case_id}:scenario",
        "node_id": case_id,
        "field": "scenario_narrative",
        "model": model,
        "max_tokens": 1024,
        "json_mode": False,
        "system": "You are a financial case study writer. Write a realistic scenario description that provides context for a multi-step financial analysis problem. Include the entity name, market conditions, and what analysis is being performed. Make it read like a real CFA exam vignette.",
        "messages": [{"role": "user", "content": _scenario_prompt(case, enrichment)}],
    })

    # Job 4: Distractor generation for confusable variables
    confusables = _find_confusables(case, enrichment)
    if confusables:
        jobs.append({
            "job_id": f"{case_id}:distractors",
            "node_id": case_id,
            "field": "distractor_passages",
            "model": model,
            "max_tokens": 1024,
            "json_mode": True,
            "system": "You are creating realistic financial distractors for a training exercise. For each confusable pair, write a short passage that could mislead someone into using the wrong value. Return JSON: {\"distractors\": [{\"variable\": \"...\", \"confusable_with\": \"...\", \"misleading_passage\": \"...\"}]}",
            "messages": [{"role": "user", "content": _distractor_prompt(confusables, world_ctx)}],
        })

    return jobs


def _exhibit_rewrite_prompt(exhibit: dict, world_ctx: str, rag_quotes: list[str]) -> str:
    parts = [
        world_ctx,
        "",
        f"Original exhibit ({exhibit['document_type']}):",
        exhibit["content"],
        "",
        "Relevant textbook references for context:",
    ]
    for q in rag_quotes[:3]:
        parts.append(f'- "{q}"')
    parts.extend([
        "",
        "Rewrite this into a polished, realistic financial document. Keep every numeric value EXACTLY as shown. Add:",
        "- Professional headers and formatting",
        "- Realistic footnotes (e.g. 'Figures in thousands unless noted')",
        "- Source attribution line",
        "- Any relevant industry-standard disclaimers",
        "Do NOT change any numeric values.",
    ])
    return "\n".join(parts)


def _ideal_step_prompt(step: dict, quotes: list[dict], var_defs: dict, world_ctx: str) -> str:
    func = step["func_name"].replace("_", " ").title()
    inputs_str = ", ".join(f"{k} = {v}" for k, v in step["inputs_used"].items())
    output = step["output"]

    parts = [
        world_ctx,
        "",
        f"Compute: {func}",
        f"Inputs: {inputs_str}",
        f"Correct answer: {output}",
        "",
    ]

    if quotes:
        parts.append("Relevant textbook passages:")
        for q in quotes[:2]:
            parts.append(f'  "{q.get("text", "")[:200]}"')
            parts.append(f'  — {q.get("source", "")}')
        parts.append("")

    if var_defs:
        parts.append("Variable definitions:")
        for pk, vd in var_defs.items():
            if isinstance(vd, dict) and vd.get("definition"):
                parts.append(f'  {pk}: "{vd["definition"][:150]}"')
        parts.append("")

    parts.extend([
        "Write a detailed step-by-step solution that:",
        "1. Identifies what needs to be computed",
        "2. Lists the required inputs and their sources",
        "3. Shows the formula and substitution",
        "4. Performs the calculation",
        "5. Interprets the result in the financial context",
        "6. Notes any relevant caveats or conventions",
    ])
    return "\n".join(parts)


def _scenario_prompt(case: dict, enrichment: dict) -> str:
    world = case["world"]
    domain = case["domain"]
    gt_steps = case["canonical"]["ground_truth"]["steps"]
    eq_names = [s["func_name"].replace("_", " ").title() for s in gt_steps[:5]]
    n_hidden = len(case["canonical"]["hidden_constraints"])

    quotes = enrichment.get("formula_quotes", [])[:3]
    quote_text = ""
    for q in quotes:
        quote_text += f'\n  - "{q["quote"][:150]}" ({q["citation"]})'

    return f"""Write a realistic CFA-exam-style vignette for this scenario:

Entity: {world['entity_type']} in {world['jurisdiction']}
Market regime: {world['regime']}
Currency: {world['currency']}
Domain: {domain}
Analysis chain: {' → '.join(eq_names)}
Number of hidden constraints the analyst must satisfy: {n_hidden}

Relevant textbook context:{quote_text}

Write 2-3 paragraphs of realistic scenario context. Include:
- The entity name and background
- Why this analysis is being performed (M&A, quarterly review, regulatory filing, etc.)
- Market conditions relevant to the analysis
- Any time pressure or decision context

Make it read like an actual CFA Level II vignette."""


def _find_confusables(case: dict, enrichment: dict) -> list[dict]:
    confusables = []
    for pk, vd in enrichment.get("variable_definitions", {}).items():
        if isinstance(vd, dict) and vd.get("definition"):
            confusables.append({"variable": pk, "definition": vd["definition"][:100]})
    return confusables[:5]


def _distractor_prompt(confusables: list[dict], world_ctx: str) -> str:
    parts = [world_ctx, "", "Create distractors for these variables:", ""]
    for c in confusables:
        parts.append(f"- {c['variable']}: {c['definition']}")
    parts.extend(["", "For each, write a short misleading passage that could cause someone to use the wrong value in their calculation."])
    return "\n".join(parts)


def _gather_rag_for_exhibit(exhibit: dict, enrichment: dict) -> list[str]:
    quotes = []
    for eq_id, ctx in enrichment.get("equation_contexts", {}).items():
        for q in ctx.get("quotes", []):
            if q.get("text"):
                quotes.append(q["text"][:200])
    return quotes[:5]


def _apply_results(case: dict, results: list[dict]) -> None:
    """Apply LLM results back into the case."""
    if "llm_enrichment" not in case:
        case["llm_enrichment"] = {
            "enriched_at": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
            "model": "",
            "total_cost_usd": 0.0,
            "rewritten_exhibits": [],
            "ideal_steps": [],
            "scenario_narrative": "",
            "distractors": [],
        }

    llm = case["llm_enrichment"]

    for r in results:
        if r.get("error"):
            continue

        field = r.get("field", "")
        text = r.get("text", "")
        cost = r.get("cost_usd", 0)
        llm["total_cost_usd"] += cost

        if not llm["model"] and r.get("node_id"):
            llm["model"] = r.get("model", MODEL)

        if field.startswith("exhibit_"):
            llm["rewritten_exhibits"].append({
                "exhibit_index": int(field.split("_")[1]),
                "rewritten_content": text,
                "cost_usd": cost,
            })

        elif field.startswith("ideal_step_"):
            step_data = _safe_json_parse(text)
            llm["ideal_steps"].append({
                "step_index": int(field.split("_")[-1]),
                "equation_id": r.get("node_id", ""),
                "narrative": step_data if step_data else text,
                "cost_usd": cost,
            })

        elif field == "scenario_narrative":
            llm["scenario_narrative"] = text

        elif field == "distractor_passages":
            parsed = _safe_json_parse(text)
            if parsed and "distractors" in parsed:
                llm["distractors"] = parsed["distractors"]

    # Inject the LLM-rewritten exhibits and scenario into the prompt
    _inject_llm_content_into_prompt(case)


def _inject_llm_content_into_prompt(case: dict) -> None:
    """Replace exhibits and add scenario narrative in the rendered prompt."""
    llm = case.get("llm_enrichment", {})
    prompt = case["observed"]["prompt"]

    scenario = llm.get("scenario_narrative", "")
    if scenario:
        # Insert scenario after the preamble, before exhibits
        marker = "--- Exhibit"
        idx = prompt.find(marker)
        if idx > 0:
            case["observed"]["prompt"] = (
                prompt[:idx]
                + "--- Scenario Background ---\n"
                + scenario + "\n\n"
                + prompt[idx:]
            )

    # Replace exhibit content with rewritten versions
    for rew in llm.get("rewritten_exhibits", []):
        ex_idx = rew["exhibit_index"]
        if ex_idx < len(case["observed"]["exhibits"]):
            case["observed"]["exhibits"][ex_idx]["content"] = rew["rewritten_content"]


def _safe_json_parse(text: str) -> dict | None:
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        # Try to find JSON in the text
        for start in range(len(text)):
            if text[start] == '{':
                for end in range(len(text), start, -1):
                    if text[end-1] == '}':
                        try:
                            return json.loads(text[start:end])
                        except (json.JSONDecodeError, ValueError):
                            continue
        return None


if __name__ == "__main__":
    raise SystemExit(main())
