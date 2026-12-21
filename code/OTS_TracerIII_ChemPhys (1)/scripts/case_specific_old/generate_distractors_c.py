#!/usr/bin/env python3
"""Optional OpenRouter pass: propose extra transcript beats / exhibit text for Case C.

Reads `case_corp_finance_valuation/prompt.md` and asks one or more models for
JSON-shaped suggestions. Does **not** auto-merge into the prompt — review output.

Usage:
  OPENROUTER_API_KEY=... python3 scripts/generate_distractors_c.py --live
  python3 scripts/generate_distractors_c.py             # writes stub JSON only
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CASE = REPO / "data" / "rlvr" / "factory" / "case_corp_finance_valuation"
OUT = CASE / "distractor_llm_suggestions.json"

SYSTEM = """You are a senior financial scenario author for RLVR training data.
Output **only** valid JSON (no markdown fences). Suggestions must be plausible
workplace content: wrong-but-believable numbers, biased formulas, or irrelevant
noise — never label them as "distractor" or "trap" in the prose."""

USER_TEMPLATE = """Case: corporate finance / valuation for Centrus Manufacturing (Pinnacle / Vanguard Horizon).

Below is an excerpt of the current prompt (first and last portions). Propose **3**
additional transcript timestamps (speaker, role, message) and **2** short exhibit
snippets that would add **noise or subtle wrong guidance** without duplicating
existing poisons (Q3 COGS, $34M capex, minority equity, AR timing, diluted shares,
NI vs OCF margin, private Altman, FCFE without borrowing, 4.5% terminal stress,
standardized RWA, M&A rumor, D&B PAYDEX).

Return JSON:
{{
  "transcript_additions": [
    {{"time": "HH:MM", "speaker": "", "role": "", "body": ""}}
  ],
  "exhibit_snippets": [
    {{"title": "", "format": "email|table|blockquote", "body": ""}}
  ],
  "notes": ""
}}

--- PROMPT EXCERPT START ---
{head}
--- PROMPT EXCERPT END ---

--- PROMPT EXCERPT TAIL ---
{tail}
"""


async def main_live(models: list[str]) -> None:
    sys.path.insert(0, str(REPO / "scripts"))
    import openrouter_utils as oru

    if not os.environ.get("OPENROUTER_API_KEY"):
        print("Set OPENROUTER_API_KEY", file=sys.stderr)
        sys.exit(1)

    prompt = (CASE / "prompt.md").read_text(encoding="utf-8")
    head, tail = prompt[:6000], prompt[-6000:]
    user = USER_TEMPLATE.format(head=head, tail=tail)

    jobs = [(f"job_{m}", oru.MODELS[m], SYSTEM, user) for m in models]
    results = await oru.call_batch(jobs, max_tokens=4000, temperature=0.55)

    doc = {"models_requested": models, "results": results}
    OUT.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    for r in results:
        err = r.get("error")
        tok = r.get("output_tokens", 0)
        print(f"  {r['job_id']}: {err or f'{tok} tok'}")


def main_dry() -> None:
    OUT.write_text(
        json.dumps(
            {
                "note": "Run with OPENROUTER_API_KEY and --live to populate.",
                "transcript_additions": [],
                "exhibit_snippets": [],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Stub {OUT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument(
        "--models",
        default="deepseek,gemma",
        help="Comma names: deepseek, gemma, kimi, claude",
    )
    args = ap.parse_args()
    if args.live:
        names = [x.strip() for x in args.models.split(",") if x.strip()]
        asyncio.run(main_live(names))
    else:
        main_dry()
