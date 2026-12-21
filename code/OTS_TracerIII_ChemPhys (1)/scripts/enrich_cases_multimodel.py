#!/usr/bin/env python3
"""Multi-model LLM enrichment passes over RLVR test cases via OpenRouter.

Runs each case through 4 frontier models in parallel. Each model contributes
a different enrichment perspective:
  - Kimi K2.5 (nitro): Visual/structural analysis + document realism audit
  - DeepSeek V3.2: Deep reasoning chains + mathematical verification
  - Qwen3 235B: Financial domain expertise + convention checking
  - Gemini 2.5 Flash: Fast synthesis + ideal response generation

Usage:
    python scripts/enrich_cases_multimodel.py \
        --cases data/rlvr/god_tier_5_llm.json \
        --output data/rlvr/god_tier_5_multimodel.json
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import time
import warnings
from pathlib import Path

import httpx

warnings.filterwarnings("ignore")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
TIMEOUT = 45.0

MODELS = [
    {
        "id": "deepseek/deepseek-v3.2",
        "short": "deepseek",
        "role": "Mathematical verifier — verify GT calculations, check formula correctness, identify edge cases",
    },
    {
        "id": "google/gemini-2.5-flash",
        "short": "gemini",
        "role": "Synthesis expert — generate polished ideal response combining all perspectives",
    },
    {
        "id": "moonshotai/kimi-k2.5-0127:nitro",
        "short": "kimi",
        "role": "Document realism auditor — check exhibit quality, flag unrealistic elements, suggest improvements",
    },
    {
        "id": "qwen/qwen3-235b-a22b",
        "short": "qwen",
        "role": "Financial domain expert — check conventions, validate terminology, enrich with domain context",
    },
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="data/rlvr/god_tier_5_llm.json")
    parser.add_argument("--output", default="data/rlvr/god_tier_5_multimodel.json")
    parser.add_argument("--max-cases", type=int, default=5)
    args = parser.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        with open(".env") as f:
            for line in f:
                if line.startswith("OPENROUTER_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
    if not api_key:
        print("ERROR: OPENROUTER_API_KEY not found", file=sys.stderr)
        return 1

    with open(args.cases) as f:
        data = json.load(f)

    cases = data.get("cases", [])[:args.max_cases]
    print(f"Enriching {len(cases)} cases with {len(MODELS)} models")
    print(f"Models: {', '.join(m['short'] for m in MODELS)}")

    total_cost = 0.0
    total_calls = 0

    for i, case in enumerate(cases, 1):
        print(f"\n{'='*70}")
        print(f"Case {i}/{len(cases)}: {case['case_id']} | {case['domain'][:50]}")
        print(f"{'='*70}")

        case_summary = _build_case_summary(case)

        model_results: dict[str, dict] = {}

        for model in MODELS:
            prompt = _build_model_prompt(model, case_summary, case)
            print(f"  {model['short']:>10s}...", end=" ", flush=True)
            try:
                result = _call_openrouter(api_key, model["id"], prompt)
                text = result.get("text", "")
                cost = result.get("cost", 0)
                total_cost += cost
                total_calls += 1
                model_results[model["short"]] = {
                    "model": model["id"],
                    "role": model["role"],
                    "response": text,
                    "cost_usd": cost,
                    "tokens_in": result.get("tokens_in", 0),
                    "tokens_out": result.get("tokens_out", 0),
                }
                print(f"{len(text):>5} chars | ${cost:.4f} | {text[:70].replace(chr(10),' ')}...")
            except Exception as e:
                print(f"ERROR — {str(e)[:60]}")
                model_results[model["short"]] = {
                    "model": model["id"],
                    "role": model["role"],
                    "response": "",
                    "error": str(e),
                    "cost_usd": 0,
                }

        # Store multi-model enrichment
        case["multimodel_enrichment"] = {
            "enriched_at": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
            "models_used": [m["id"] for m in MODELS],
            "total_cost_usd": sum(r.get("cost_usd", 0) for r in model_results.values()),
            "perspectives": model_results,
        }

        # Synthesize the final enriched prompt
        _synthesize_into_case(case, model_results)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*70}")
    print(f"Total: {total_calls} API calls | ${total_cost:.4f}")
    print(f"Wrote to {out_path} ({out_path.stat().st_size:,} bytes)")
    return 0


def _call_openrouter(api_key: str, model: str, prompt: str) -> dict:
    """Call OpenRouter API and return parsed result."""
    client = httpx.Client(timeout=TIMEOUT)
    resp = client.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://tracer-iii.local",
            "X-Title": "Tracer III RLVR Pipeline",
        },
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2048,
            "temperature": 0.3,
        },
    )
    client.close()

    data = resp.json()
    if "error" in data:
        raise ValueError(data["error"].get("message", str(data["error"])))

    choices = data.get("choices", [])
    text = choices[0]["message"]["content"] if choices else ""
    usage = data.get("usage", {})

    return {
        "text": text,
        "tokens_in": usage.get("prompt_tokens", 0),
        "tokens_out": usage.get("completion_tokens", 0),
        "cost": _estimate_cost(model, usage),
    }


def _estimate_cost(model: str, usage: dict) -> float:
    in_tok = usage.get("prompt_tokens", 0)
    out_tok = usage.get("completion_tokens", 0)
    rates = {
        "moonshotai/kimi-k2.5-0127:nitro": (0.3827, 1.72),
        "deepseek/deepseek-v3.2": (0.26, 0.38),
        "qwen/qwen3-235b-a22b": (0.14, 0.14),
        "google/gemini-2.5-flash": (0.075, 0.30),
    }
    in_rate, out_rate = rates.get(model, (0.5, 1.5))
    return (in_tok * in_rate + out_tok * out_rate) / 1_000_000


def _build_case_summary(case: dict) -> str:
    """Build a concise case summary for model prompts."""
    world = case["world"]
    gt = case["canonical"]["ground_truth"]
    steps = gt["steps"]
    ok_steps = [s for s in steps if s["status"] == "ok"]

    chain_desc = " → ".join(s["func_name"].replace("_", " ").title() for s in ok_steps[:6])
    if len(ok_steps) > 6:
        chain_desc += f" → ... ({len(ok_steps)} total)"

    exhibits_desc = ""
    for ex in case["observed"]["exhibits"][:3]:
        exhibits_desc += f"\n  - {ex['title']} ({ex['document_type']})"

    rag_quotes = ""
    for fq in case.get("rag_enrichment", {}).get("formula_quotes", [])[:3]:
        rag_quotes += f'\n  - "{fq["quote"][:150]}" ({fq["citation"]})'

    return f"""RLVR Test Case: {case["case_id"]}
Domain: {case["domain"]}
Entity: {world["entity_type"]} in {world["jurisdiction"]}
Market: {world["regime"]} | Currency: {world["currency"]}
Chain: {chain_desc}
Steps: {len(ok_steps)} equations executed
Rubric: {len(case["canonical"]["rubric"]["items"])} items
Hidden constraints: {len(case["canonical"]["hidden_constraints"])}
Exhibits:{exhibits_desc}

Ground truth (first 5 steps):
{chr(10).join(f'  {s["func_name"]}: {s["output"]:.4f} (inputs: {", ".join(f"{k}={v}" for k,v in list(s["inputs_used"].items())[:3])})' for s in ok_steps[:5])}

Textbook references:{rag_quotes}"""


def _build_model_prompt(model: dict, summary: str, case: dict) -> str:
    """Build role-specific prompt for each model."""
    role = model["role"]
    short = model["short"]

    if short == "kimi":
        exhibit_preview = case["observed"]["exhibits"][0]["content"][:500] if case["observed"]["exhibits"] else "(no exhibits)"
        return f"""Financial document quality audit. Rate realism (1-10), list issues, suggest improvements.

{summary}

Exhibit preview:
{exhibit_preview}

Provide: 1) Realism score 2) Issues found 3) Improvements 4) Extraction difficulty (1-10)"""

    elif short == "deepseek":
        gt_steps = case["canonical"]["ground_truth"]["steps"]
        ok_steps = [s for s in gt_steps if s["status"] == "ok"]
        steps_detail = "\n".join(
            f"  Step {i+1}: {s['func_name']}({', '.join(f'{k}={v}' for k,v in s['inputs_used'].items())}) = {s['output']}"
            for i, s in enumerate(ok_steps[:8])
        )
        return f"""You are a mathematical verification expert. Verify the ground truth calculations in this RLVR test case.

{summary}

Detailed computation chain:
{steps_detail}

Provide:
1. VERIFICATION: For each step, verify the calculation is correct. Show your work.
2. EDGE CASES: Identify any edge cases or boundary conditions that could cause issues.
3. FORMULA NOTES: Note any financial conventions that affect the calculation (day count, compounding, etc.)
4. CROSS-CHECKS: Suggest any cross-validation checks (e.g. ratios that should sum to 1, accounting identities).
5. DIFFICULTY ASSESSMENT: Rate the mathematical difficulty of this chain (1-10) and explain why."""

    elif short == "qwen":
        hidden = case["canonical"]["hidden_constraints"][:5]
        hidden_text = "\n".join(f"  - {h[:150]}" for h in hidden)
        return f"""You are a senior financial domain expert (CFA, FRM). Review this RLVR training case for financial accuracy and completeness.

{summary}

Hidden constraints (model must satisfy without being told):
{hidden_text}

Provide:
1. DOMAIN ACCURACY: Are the financial concepts correctly applied? Any terminology errors?
2. CONVENTION CHECK: Are financial conventions properly respected (GAAP/IFRS, day counts, compounding)?
3. MISSING CONTEXT: What financial context is missing that a real analyst would need?
4. PEDAGOGICAL VALUE: Rate this case's value for training financial reasoning (1-10).
5. CONFUSABLE TRAPS: What common mistakes would a model likely make on this case?
6. RUBRIC COMPLETENESS: Are there important financial checks missing from the rubric?"""

    elif short == "gemini":
        llm_enr = case.get("llm_enrichment", {})
        scenario = llm_enr.get("scenario_narrative", "")[:500]
        ideal_steps = llm_enr.get("ideal_steps", [])
        steps_preview = ""
        for s in ideal_steps[:3]:
            n = s.get("narrative", {})
            if isinstance(n, dict):
                steps_preview += f"\n  - {n.get('step_narrative', '')[:150]}"
            else:
                steps_preview += f"\n  - {str(n)[:150]}"

        return f"""You are synthesizing a polished ideal response for this RLVR financial reasoning case.

{summary}

Scenario: {scenario}

Previously generated step narratives:{steps_preview}

Write a COMPLETE ideal response that a top-performing model should produce for this case. The response should:
1. Start by acknowledging the scenario and identifying the analysis chain
2. For each step, show: the formula, input identification from exhibits, calculation, and interpretation
3. Reference relevant financial concepts and conventions
4. Flag any assumptions or caveats
5. Conclude with a summary of findings

Write as a senior financial analyst would — precise, well-structured, with proper financial terminology."""

    return f"{role}\n\n{summary}\n\nProvide your analysis."


def _synthesize_into_case(case: dict, model_results: dict[str, dict]) -> None:
    """Add multi-model perspectives to the case and optionally update prompt."""
    gemini = model_results.get("gemini", {})
    if gemini.get("response"):
        if "llm_enrichment" not in case:
            case["llm_enrichment"] = {}
        case["llm_enrichment"]["ideal_response_synthesized"] = gemini["response"]

    deepseek = model_results.get("deepseek", {})
    if deepseek.get("response"):
        if "llm_enrichment" not in case:
            case["llm_enrichment"] = {}
        case["llm_enrichment"]["mathematical_verification"] = deepseek["response"]

    qwen = model_results.get("qwen", {})
    if qwen.get("response"):
        if "llm_enrichment" not in case:
            case["llm_enrichment"] = {}
        case["llm_enrichment"]["domain_expert_review"] = qwen["response"]

    kimi = model_results.get("kimi", {})
    if kimi.get("response"):
        if "llm_enrichment" not in case:
            case["llm_enrichment"] = {}
        case["llm_enrichment"]["document_realism_audit"] = kimi["response"]


if __name__ == "__main__":
    raise SystemExit(main())
