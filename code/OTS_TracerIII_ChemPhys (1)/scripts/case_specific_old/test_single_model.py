#!/usr/bin/env python3
"""Quick single-model test: send prompt to one model, save response, run eval."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import httpx

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
import os
GO_URL = os.environ.get("GO_URL", "http://127.0.0.1:8789")
MODEL = sys.argv[1] if len(sys.argv) > 1 else "google/gemini-2.5-flash"
MAX_TOKENS = 16384

def main() -> None:
    prompt = (CASE_DIR / "prompt.md").read_text()
    slug = MODEL.replace("/", "_")
    print(f"Prompt: {len(prompt)} chars")
    print(f"Model: {MODEL}")
    print(f"Dispatching to {GO_URL}/llm/batch ...")

    payload = {
        "jobs": [{
            "job_id": f"eval_{slug}",
            "node_id": "portfolio_risk_credit_chain",
            "field": "response",
            "messages": [{"role": "user", "content": prompt}],
            "model": MODEL,
            "temperature": 0.0,
            "max_tokens": MAX_TOKENS,
        }]
    }

    resp = httpx.post(f"{GO_URL}/llm/batch", json=payload, timeout=600.0)
    resp.raise_for_status()
    data = resp.json()

    for r in data.get("results", []):
        if r.get("error"):
            print(f"ERROR: {r['error']}")
            sys.exit(1)
        text = r["text"]
        resp_file = CASE_DIR / f"response_{slug}.txt"
        resp_file.write_text(text)
        in_tok = r.get("input_tokens", 0)
        out_tok = r.get("output_tokens", 0)
        cost = r.get("cost_usd", 0)
        wall = r.get("wall_ms", 0)
        print(f"Response: {len(text)} chars, {in_tok} in / {out_tok} out, ${cost:.4f}, {wall:.0f}ms")
        print(f"Saved to {resp_file}")

    # Run eval harness
    print("\nRunning eval harness...")
    report_file = CASE_DIR / f"eval_{slug}.json"
    result = subprocess.run(
        [sys.executable, str(CASE_DIR / "eval_harness.py"),
         "--response", str(CASE_DIR / f"response_{slug}.txt"),
         "--report", str(report_file),
         "--verbose"],
        capture_output=True, text=True, timeout=120
    )
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    if report_file.exists():
        report = json.loads(report_file.read_text())
        print(f"\nScore: {report.get('score_pct', 'N/A')}%")
        print(f"Formula: {report.get('formula_pass', '?')}/{report.get('formula_total', '?')}")
        print(f"Extraction: {report.get('extraction_pass', '?')}/{report.get('extraction_total', '?')}")

if __name__ == "__main__":
    main()
