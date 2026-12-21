"""Run the portfolio_risk_credit_chain prompt through 9 models via OpenRouter,
collect responses, and score each against the rubric using the eval harness.

Models:
  1. xiaomi/mimo-v2-pro
  2. google/gemma-4-26b-a4b-it
  3. z-ai/glm-5.1
  4. x-ai/grok-4.20-multi-agent
  5. liquid/lfm-2-24b-a2b
  6. moonshotai/kimi-k2.5
  7. writer/palmyra-x5
  8. deepseek/deepseek-chat-v3-0324  (DeepSeek v3.2 via OpenRouter)
  9. allenai/olmo-3.1-32b-instruct

Each model gets the same prompt. Responses are saved, then scored by eval_harness.py.
"""
from __future__ import annotations

import asyncio
import json
import os
import time
import subprocess
from pathlib import Path

import httpx

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {OPENROUTER_KEY}",
    "HTTP-Referer": "https://github.com/tracer-iii",
    "X-Title": "TRACER RLVR Multi-Model Evaluation",
}

MODELS = [
    ("xiaomi/mimo-v2-pro", 16000),
    ("google/gemma-4-26b-a4b-it", 8000),
    ("z-ai/glm-5.1", 16000),
    ("x-ai/grok-4.20-multi-agent", 16000),
    ("liquid/lfm-2-24b-a2b", 8000),
    ("moonshotai/kimi-k2.5", 16000),
    ("writer/palmyra-x5", 16000),
    ("deepseek/deepseek-chat-v3-0324", 16000),
    ("allenai/olmo-3.1-32b-instruct", 8000),
]


def model_slug(model_id: str) -> str:
    return model_id.replace("/", "_").replace(".", "-").replace(":", "_")


async def call_model(
    client: httpx.AsyncClient,
    model_id: str,
    prompt: str,
    max_tokens: int,
) -> dict:
    body = {
        "model": model_id,
        "max_tokens": max_tokens,
        "temperature": 0.3,
        "messages": [{"role": "user", "content": prompt}],
    }
    t0 = time.time()
    try:
        resp = await client.post(API_URL, json=body, headers=HEADERS, timeout=600)
        elapsed = time.time() - t0
        data = resp.json()

        if "error" in data:
            return {"model": model_id, "text": "", "error": data["error"], "elapsed": elapsed}

        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})
        return {
            "model": model_id,
            "text": text,
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens": usage.get("completion_tokens", 0),
            "cost": usage.get("total_cost", 0),
            "elapsed": elapsed,
        }
    except Exception as e:
        return {"model": model_id, "text": "", "error": str(e), "elapsed": time.time() - t0}


async def run():
    prompt_path = CASE_DIR / "prompt.md"
    prompt = prompt_path.read_text()

    print("=" * 70)
    print("TRACER RLVR — MULTI-MODEL EVALUATION")
    print("=" * 70)
    print(f"Case: portfolio_risk_credit_chain")
    print(f"Prompt: {len(prompt):,} chars")
    print(f"Models: {len(MODELS)}")
    print()

    # ── Phase 1: Send prompt to all models in parallel ──
    print("[Phase 1] Sending prompt to all models...")
    t0 = time.time()

    async with httpx.AsyncClient() as client:
        tasks = [
            call_model(client, mid, prompt, mt)
            for mid, mt in MODELS
        ]
        results = await asyncio.gather(*tasks)

    print(f"  All models responded in {time.time() - t0:.1f}s\n")

    # ── Phase 2: Save responses ──
    print("[Phase 2] Saving responses...")
    response_files = {}
    for r in results:
        mid = r["model"]
        slug = model_slug(mid)

        text = r.get("text")
        if r.get("error") or not text:
            print(f"  ERROR {mid}: {r.get('error', 'empty response')}")
            continue

        resp_path = CASE_DIR / f"response_{slug}.txt"
        resp_path.write_text(text)
        response_files[mid] = resp_path

        print(f"  {mid:45s} {r['input_tokens']:>6}→{r['output_tokens']:>6} tok  {r['elapsed']:6.1f}s  {len(r['text']):>6} chars  → {resp_path.name}")

    # ── Phase 3: Run eval harness on each response ──
    print(f"\n[Phase 3] Evaluating {len(response_files)} responses...")
    eval_results = {}

    for mid, resp_path in response_files.items():
        slug = model_slug(mid)
        report_path = CASE_DIR / f"eval_{slug}.json"

        cmd = [
            "python3", str(CASE_DIR / "eval_harness.py"),
            "--response", str(resp_path),
            "--report", str(report_path),
        ]

        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        if proc.returncode != 0:
            print(f"  ERROR {mid}: {proc.stderr[:200]}")
            continue

        if report_path.exists():
            report = json.loads(report_path.read_text())
            eval_results[mid] = report
            score = report.get("score_pct", 0)
            passed = report.get("passed", 0)
            total = report.get("passed", 0) + report.get("failed", 0)
            poison_tricked = report.get("poison_detected_count", 0)
            print(f"  {mid:45s} {score:5.1f}%  ({passed}/{total})  poison_tricked={poison_tricked}")

    # ── Phase 4: Summary comparison ──
    print(f"\n{'=' * 70}")
    print("COMPARISON SUMMARY")
    print(f"{'=' * 70}")
    print(f"{'Model':<45s} {'Score':>6s} {'Pass':>5s} {'Fail':>5s} {'Formula':>8s} {'Extract':>8s} {'Categ':>8s} {'Poison':>7s}")
    print("-" * 100)

    for mid in [m for m, _ in MODELS]:
        if mid not in eval_results:
            print(f"{mid:<45s}   FAILED")
            continue

        r = eval_results[mid]
        print(f"{mid:<45s} {r.get('score_pct',0):5.1f}% {r.get('passed',0):5d} {r.get('failed',0):5d} "
              f"{r.get('formula_pass',0):3d}/{r.get('formula_total',0):3d}  "
              f"{r.get('extraction_pass',0):3d}/{r.get('extraction_total',0):3d}  "
              f"{r.get('categorical_pass',0):3d}/{r.get('categorical_total',0):3d}  "
              f"{r.get('poison_detected_count',0):3d}/{len(json.loads((CASE_DIR / 'ground_truth.json').read_text()).get('poison_variants', []))}")

    # ── Write combined summary ──
    summary = {
        "case_id": "portfolio_risk_credit_chain",
        "evaluation_date": time.strftime("%Y-%m-%d"),
        "models_evaluated": len(eval_results),
        "models_failed": len(MODELS) - len(eval_results),
        "results": {},
    }
    for mid, r in eval_results.items():
        resp_result = next((x for x in results if x["model"] == mid), {})
        summary["results"][mid] = {
            "score_pct": r.get("score_pct", 0),
            "passed": r.get("passed", 0),
            "failed": r.get("failed", 0),
            "formula_pass": r.get("formula_pass", 0),
            "formula_total": r.get("formula_total", 0),
            "extraction_pass": r.get("extraction_pass", 0),
            "extraction_total": r.get("extraction_total", 0),
            "categorical_pass": r.get("categorical_pass", 0),
            "categorical_total": r.get("categorical_total", 0),
            "poison_detected_count": r.get("poison_detected_count", 0),
            "input_tokens": resp_result.get("input_tokens", 0),
            "output_tokens": resp_result.get("output_tokens", 0),
            "response_chars": len(resp_result.get("text", "")),
            "wall_seconds": round(resp_result.get("elapsed", 0), 1),
        }

    summary_path = CASE_DIR / "multimodel_comparison.json"
    summary_path.write_text(json.dumps(summary, indent=2))
    print(f"\nSummary written: {summary_path}")


if __name__ == "__main__":
    asyncio.run(run())
