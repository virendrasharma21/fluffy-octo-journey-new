"""Clean the fund launch prompt: remove all metacommentary, format consistently,
and produce a seamless workplace transcript that gives zero clues about which
artifacts are correct, wrong, or irrelevant.

Uses OpenRouter (Kimi K2.5 — 262K context, cheap) to rewrite the full prompt
as a clean, professional document.
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from pathlib import Path

import httpx

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_fund_launch_cross_domain"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {OPENROUTER_KEY}",
    "HTTP-Referer": "https://github.com/tracer-iii",
    "X-Title": "TRACER Prompt Cleanup",
}


async def run():
    dirty = (CASE_DIR / "prompt.md").read_text()
    gt = json.loads((CASE_DIR / "ground_truth.json").read_text())
    inputs = gt["inputs"]

    print(f"Dirty prompt: {len(dirty):,} chars, {dirty.count(chr(10))} lines")
    print(f"Sending to Kimi K2.5 for clean rewrite...")

    body = {
        "model": "moonshotai/kimi-k2.5",
        "max_tokens": 32000,
        "temperature": 0.25,
        "messages": [
            {"role": "system", "content": """You are a professional financial document editor. Your job is to take a messy draft of a financial scenario prompt and rewrite it as a clean, professional workplace transcript.

ABSOLUTE RULES:
1. NEVER use words like: corrupted, poison, trap, wrong, error (except in natural dialogue like "no room for error"), confuser, stressor, enrichment, meta-trap, authority insertion, subtle, multi-hop, RLVR, reinforcement learning, test case
2. NEVER label artifacts as correct or incorrect — present ALL artifacts with equal authority and professionalism
3. NEVER include section headers that telegraph structure (like "Additional Developments" or "Late-Arriving Analysis")
4. ALL artifacts should look equally legitimate — the ones with wrong formulas should look just as professional as the correct ones
5. The transcript should flow as ONE continuous conversation from 07:30 to 14:00, not as separate blocks
6. Use consistent formatting: [HH:MM] timestamps, **Speaker Name:** for dialogue, boxed ASCII (╔═══╗) for data artifacts, markdown blockquotes for reference excerpts
7. Remove ALL metacommentary, planning notes, implementation instructions, and trap descriptions
8. Keep ALL numeric values exactly as they appear — do not change any numbers
9. Keep ALL team members and their roles: James Torres (CIO), Dr. Anika Patel (Quant), Ryan Kim (Junior), Sarah Blackwood (Risk), Dr. Priya Nair (Research), Elena Vasquez (Compliance)
10. The Deliverables section at the end should list the 6 phases cleanly"""},
            {"role": "user", "content": f"""Rewrite this messy prompt as a clean professional document. Remove ALL metacommentary and labels that reveal which data is correct or wrong. Every artifact and team member statement should appear equally authoritative.

CRITICAL NUMBERS THAT MUST BE PRESERVED EXACTLY:
- Weights: [0.22, 0.12, 0.20, 0.18, 0.10, 0.18]
- Means: {inputs['annualized_means']}
- Vols: {inputs['annualized_vols']}
- Correlation matrix: {json.dumps(inputs['correlation_matrix'])}
- Risk-free rate: 3.85% (and Ryan's 4.10%)
- Bond: Face=$1000, coupon=5.5%, 7yr, price=$1023.45
- Credit: coefficients {inputs['logit_coefficients']}, features {inputs['macro_features_current']}
- LGD=40%, EAD=$75M, Basel R=0.18
- Options: S=100, K=95, T=0.5, q=1.8%
- Merton: V=$150M, D=$75M, sigma_A=25%, mu=8%

The artifacts should be numbered 1 through ~30 sequentially. Target 800-1000 lines.

MESSY DRAFT TO CLEAN:

{dirty}"""}
        ],
    }

    t0 = time.time()
    async with httpx.AsyncClient() as client:
        resp = await client.post(API_URL, json=body, headers=HEADERS, timeout=600)
    elapsed = time.time() - t0

    data = resp.json()
    if "error" in data:
        print(f"ERROR: {data['error']}")
        return

    clean = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    print(f"Response: {usage.get('prompt_tokens',0)}→{usage.get('completion_tokens',0)} tok, {elapsed:.1f}s")

    # Verify no leaks remain
    leak_terms = ['corrupted', 'poison', 'trap', 'confuser', 'stressor', 'enrichment',
                  'meta-trap', 'authority insertion', 'multi-hop', 'RLVR', 'reinforcement learning']
    leaks = []
    for term in leak_terms:
        if term.lower() in clean.lower():
            leaks.append(term)

    if leaks:
        print(f"WARNING: Leaks still present: {leaks}")
    else:
        print("CLEAN: No metacommentary leaks detected")

    # Verify key numbers preserved
    number_checks = {
        '3.85': '3.85' in clean,
        '4.10': '4.10' in clean,
        '0.22': '0.22' in clean or '22%' in clean or '22.00' in clean,
        '1023.45': '1023.45' in clean,
        '75,000,000': '75' in clean and 'million' in clean.lower() or '75,000,000' in clean or '75M' in clean,
        '0.02976': '2.976' in clean or '0.02976' in clean or '2.98' in clean,
        'K=95': '95' in clean,
    }
    missing = [k for k, v in number_checks.items() if not v]
    if missing:
        print(f"WARNING: Missing numbers: {missing}")
    else:
        print("Numbers: All key values preserved")

    out = CASE_DIR / "prompt.md"
    out.write_text(clean)
    print(f"\nClean prompt: {len(clean):,} chars, {clean.count(chr(10))} lines")
    print(f"Written to: {out}")


if __name__ == "__main__":
    asyncio.run(run())
