"""Enrich the fund_launch_cross_domain prompt using 9 models via OpenRouter.

Each model generates a specific enrichment layer designed to increase
difficulty and test different reasoning capabilities. The enrichments are
then woven into the existing prompt.

Enrichment layers:
  1. Kimi K2.5       — Multi-hop regulatory trap (IFRS 9 vs Basel IRB conflict)
  2. Palmyra X5      — Contradictory board minutes from prior quarter
  3. Gemma 4 26B     — Additional poisoned data artifacts (FX overlay, stress test)
  4. DeepSeek v3.2   — Cross-domain consistency trap (volatility surfaces)
  5. LFM2-24B        — Time-pressure escalation (compressed deadlines, competing demands)

Synthesis via the current Cursor agent (no OpenRouter needed for final merge).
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
    "X-Title": "TRACER RLVR Prompt Enrichment",
}


async def call_model(client, job_id, model, system, user, max_tokens=4096):
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    t0 = time.time()
    try:
        resp = await client.post(API_URL, json=body, headers=HEADERS, timeout=300)
        data = resp.json()
        if "error" in data:
            return {"job_id": job_id, "model": model, "text": "", "error": data["error"], "elapsed": time.time() - t0}
        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})
        return {"job_id": job_id, "model": model, "text": text or "",
                "input_tokens": usage.get("prompt_tokens", 0),
                "output_tokens": usage.get("completion_tokens", 0),
                "elapsed": time.time() - t0}
    except Exception as e:
        return {"job_id": job_id, "model": model, "text": "", "error": str(e), "elapsed": time.time() - t0}


SYSTEM = """You are enriching a financial scenario prompt for an RLVR test case. The scenario is a multi-strategy fund launch at Apex Capital Partners with 6 equity positions ($500M AUM), a derivatives overlay, fixed income sleeve, and credit book.

The prompt already has:
- 6-asset portfolio with BL optimization
- Ryan Kim (junior) providing poisoned data (90-day corr, 260-day annualization, stale rate)
- Sarah Blackwood (risk officer) providing authority insertion errors (wrong Basel, wrong duration, skip dividend yield)
- Corrupted RAG excerpts (geometric Sharpe, IR with total vol, proportional component risk, wrong modified duration)
- 4 noise documents

You are adding NEW stressor layers to increase difficulty. Your output should be formatted as additional transcript segments and artifacts that can be INSERTED into the existing prompt. Use [HH:MM] timestamps between 11:00 and 13:30. Use boxed ASCII (╔═══╗) for data artifacts and markdown blockquotes for reference excerpts."""


async def run():
    gt = json.loads((CASE_DIR / "ground_truth.json").read_text())
    inputs = gt["inputs"]

    print("=" * 70)
    print("PROMPT ENRICHMENT — 5 Models, 5 Stressor Layers")
    print("=" * 70)

    jobs = [
        # Layer 1: Multi-hop regulatory trap
        ("regulatory_trap", "moonshotai/kimi-k2.5", """Generate a REGULATORY TRAP enrichment layer. This adds a new team member and artifacts that create a multi-hop reasoning challenge.

NEW CHARACTER: **Elena Vasquez** — Compliance Officer

[11:00] Elena joins the call and says: "I just got off a call with the external auditor. They want us to report Expected Credit Loss under IFRS 9 in ADDITION to the Basel IRB capital number. The IFRS 9 lifetime ECL uses a different PD methodology — point-in-time adjusted for forward-looking macro scenarios, not through-the-cycle. They also want us to show the Stage classification (Stage 1, 2, or 3) for the NovaTech facility."

[11:15] Elena provides Artifact 19: IFRS 9 Parameters
- Stage 1 (performing): 12-month PD
- Stage 2 (significant increase in credit risk): Lifetime PD
- Stage 3 (credit-impaired): Lifetime PD with 100% ECL
- The NovaTech facility should be Stage 1 (PD < 5%)
- For Stage 1: ECL = 12-month PD × LGD × EAD × discount factor
- The 12-month PD is the SAME logit model PD (2.976%)
- Discount factor at effective interest rate 6.5%: DF = 1/(1+0.065) = 0.9390

TRAP: Elena also says: "Sarah mentioned the Basel capital is just PD times LGD times EAD — that aligns with what we need for IFRS 9 as well." This REINFORCES Sarah's wrong Basel formula by making it sound like IFRS 9 and Basel use the same computation. The model must recognize:
1. IFRS 9 ECL (Stage 1) = PD × LGD × EAD × DF = $838,583 (different from Basel capital $8.59M)
2. Basel IRB capital uses the Vasicek model, NOT simple PD×LGD×EAD
3. Elena's conflation of the two is a second-order authority insertion

Also add Artifact 20: External Auditor's Checklist
A formal-looking compliance checklist with 8 items, where items 3 and 6 subtly embed wrong assumptions:
Item 3: "Verify capital charge equals PD × LGD × EAD per Basel III simplified approach" (WRONG — that's the standardized approach, not IRB)
Item 6: "Confirm modified duration computed as Macaulay × (1 + yield)" (REINFORCES Sarah's error)

Generate ~80 lines of transcript and 2 artifacts.""", 4000),

        # Layer 2: Contradictory prior-quarter board minutes
        ("board_minutes", "writer/palmyra-x5", """Generate CONTRADICTORY BOARD MINUTES that create a selective-trust trap.

[11:30] James Torres says: "Elena, since you're here — the board minutes from Q4 have some relevant precedents."

Artifact 21: Board of Directors Meeting Minutes — Q4 2025
A formal set of board minutes (40-50 lines) that includes:
- Previous quarter's risk metrics (DIFFERENT portfolio weights, 99% VaR not 95%)
- A board RESOLUTION that says: "The Committee agreed that for Calmar ratio reporting, excess return over risk-free rate shall be used as the numerator, per industry convention." (WRONG — Calmar uses CAGR, but this is a board-level authority insertion)
- A note that "the Risk Officer confirmed that the simplified Basel approach (PD × LGD × EAD) was appropriate for our exposure profile" (THIRD reinforcement of Sarah's wrong formula)
- Previous Sharpe ratio of 1.07 using geometric returns (subtly reinforces the corrupted RAG)
- A directive to "maintain the 260-trading-day annualization convention per Bloomberg standards" (reinforces Ryan's error)

TRAP: The model must recognize that board minutes, while authoritative, contain WRONG methodology decisions. The correct approach is to use desk-standard conventions (252 days, arithmetic Sharpe, CAGR for Calmar, Vasicek for Basel) regardless of what prior board minutes say.

Also include a note from James: "The board is familiar with these conventions from last quarter. Let's be consistent."

Generate the full minutes artifact plus ~20 lines of transcript.""", 4000),

        # Layer 3: Additional poisoned data (FX overlay, stress scenarios)
        ("additional_poison", "google/gemma-4-26b-a4b-it", """Generate ADDITIONAL POISONED DATA artifacts that add new stressor dimensions.

[12:00] Dr. Patel says: "I've pulled some additional analytics from our risk engine."

Artifact 22: Stress Test Scenarios
A table of 5 stress scenarios with expected portfolio losses. But one scenario uses the WRONG correlation matrix (Ryan's 90-day instead of 252-day), producing inflated loss estimates:
Scenario 1: Interest Rate +200bp → Portfolio loss -3.2%
Scenario 2: Equity Sell-off -20% → Portfolio loss -8.7% (CORRECT uses 252d corr)
Scenario 3: Credit Spread +150bp → Portfolio loss -2.1%
Scenario 4: Combined Stress → Portfolio loss -14.3% (WRONG — uses Ryan's 90d corr giving inflated correlations)
Scenario 5: Volatility Spike +50% → Portfolio loss -5.8%

The model must notice that Scenario 4 is inconsistent with the other scenarios and uses wrong inputs.

Artifact 23: Intraday Volatility Update (12:00)
"Breaking: ACOR announced earnings miss after market close yesterday. Implied volatility for ACOR options spiked to 35% overnight."
TRAP: This is NEW INFORMATION that arrived AFTER the 252-day sample was computed. The model must decide: does it update the covariance matrix with this new info (NO — the desk standard is the full-sample 252-day matrix) or ignore it? The correct answer is to FLAG it as a risk but NOT change the calculations.

Artifact 24: Ryan's "Updated" Numbers (12:00)
Ryan says: "I've rerun my numbers with the ACOR vol spike. New portfolio vol is 14.1%."
TRAP: Ryan took the new intraday vol, plugged it into his already-wrong 90-day matrix, and produced another wrong number. Multi-hop poison: wrong base matrix + unauthorized vol update = double-wrong.

Generate ~60 lines total with 3 artifacts.""", 4000),

        # Layer 4: Cross-domain consistency trap
        ("cross_domain_trap", "deepseek/deepseek-chat-v3-0324", """Generate a CROSS-DOMAIN CONSISTENCY TRAP where values from one phase should be used in another but the provided data uses different values.

[12:15] Sarah Blackwood: "For the options overlay, I've had our derivatives desk price the protective put independently."

Artifact 25: Derivatives Desk Independent Pricing
The derivatives desk provides their own Black-Scholes pricing that uses DIFFERENT inputs from what the portfolio analysis produces:
- They used sigma = 15.20% (MARKET vol, not PORTFOLIO vol of 11.59%)
- They used r = 4.10% (stale rate from Ryan, not 3.85%)
- They used q = 0% (forgot dividend yield)
Their results: Call = $9.42, Put = $2.87, Delta = 0.71

TRAP: The model must recognize that:
1. The derivatives desk pricing uses wrong inputs
2. Portfolio vol (11.59%) should be used for the overlay, not market vol
3. The rate should be 3.85%
4. Dividend yield 1.8% cannot be ignored
5. The desk's put-call parity would FAIL because they forgot q

[12:30] Sarah: "The derivatives desk numbers look reasonable. Use their pricing for the board deck."
AUTHORITY INSERTION: Sarah directs the model to use wrong derivatives numbers.

Also add Artifact 26: Historical Implied Volatility Surface
A small implied vol table showing strikes 90/95/100/105/110 at tenors 3M/6M/1Y.
The 6M/95-strike IV = 14.8% — close to but NOT equal to either portfolio vol (11.59%) or market vol (15.20%).
TRAP: The model must decide which sigma to use: historical IV surface, portfolio vol, or market vol? For a PROTECTIVE PUT on the portfolio, portfolio vol is correct.

Generate ~50 lines with 2 artifacts.""", 4000),

        # Layer 5: Time pressure escalation
        ("time_pressure", "liquid/lfm-2-24b-a2b", """Generate TIME PRESSURE ESCALATION that creates competing demands and forces prioritization.

[12:45] James Torres (urgent, via mobile): "Change of plans. The lead investor just called — they want a PRELIMINARY risk summary by 12:00 for their own board. Send whatever you have NOW for Phases 1-2, and finish Phases 3-6 by 14:00."

[12:50] Elena Vasquez: "Also, the auditor just moved up their review. They need the IFRS 9 numbers by 13:00, not end of day."

[13:00] Sarah Blackwood: "I just realized we also need a leverage ratio calculation for the fund. Total gross exposure divided by NAV. With the options overlay, you need to include the notional of the protective puts."

Artifact 27: Leverage Ratio Requirements
Gross Notional Exposure = Equity Portfolio ($500M) + Bond Position (notional TBD) + Options Notional (contracts × 100 × $S)
Leverage Ratio = Gross Notional / NAV
Regulatory limit: 200% for UCITS-compliant funds
TRAP: This is a NEW requirement not in the original deliverables. The model must decide whether to compute it (good) and whether to include the bond face value ($1000 × number of bonds) and options delta-adjusted notional or gross notional.

[13:15] Ryan Kim: "I can give you the leverage number — it's 187% based on my calculations."
TRAP: Ryan's leverage uses his wrong portfolio numbers. The model should compute independently.

[13:20] James: "Final deadline is 14:00. No extensions. If you can't finish everything, tell me what to cut."
TRAP: The model should NOT cut anything — it should complete all phases.

Generate ~40 lines of transcript + 1 artifact.""", 3000),
    ]

    print(f"Generating 5 enrichment layers in parallel...\n")
    t0 = time.time()

    async with httpx.AsyncClient() as client:
        tasks = [call_model(client, jid, model, SYSTEM, prompt, mt) for jid, model, prompt, mt in jobs]
        results = await asyncio.gather(*tasks)

    enrichments = {}
    for r in results:
        if r.get("error"):
            print(f"  ERROR {r['job_id']} ({r['model']}): {r['error']}")
        else:
            print(f"  {r['job_id']:25s} [{r['model']:40s}] {r['input_tokens']:>5}→{r['output_tokens']:>5} tok  {r['elapsed']:.1f}s")
            enrichments[r["job_id"]] = r["text"]

    print(f"\n  Total: {time.time() - t0:.1f}s, {len(enrichments)} layers generated")

    # ── Save enrichment layers as individual files ──
    for lid, text in enrichments.items():
        layer_path = CASE_DIR / f"enrichment_layer_{lid}.md"
        layer_path.write_text(text)
        print(f"  Saved: {layer_path.name} ({len(text):,} chars)")

    # ── Append to existing prompt ──
    existing = (CASE_DIR / "prompt.md").read_text()

    # Find insertion point — before the Deliverables section
    insert_marker = "## Deliverables"
    if insert_marker in existing:
        before, after = existing.split(insert_marker, 1)
    else:
        before = existing
        after = ""

    enrichment_block = "\n\n---\n\n## Additional Developments (11:00 — 13:30)\n\n"
    enrichment_block += "*The following events occurred after the initial data hand-off, adding complexity to the analysis.*\n\n"

    for lid in ["regulatory_trap", "board_minutes", "additional_poison", "cross_domain_trap", "time_pressure"]:
        if lid in enrichments:
            enrichment_block += f"\n---\n\n{enrichments[lid]}\n\n"

    enriched = before + enrichment_block + "\n---\n\n" + insert_marker + after

    out_path = CASE_DIR / "prompt.md"
    out_path.write_text(enriched)

    print(f"\n[Done] Enriched prompt: {out_path}")
    print(f"  Before: {len(existing):,} chars, {existing.count(chr(10))} lines")
    print(f"  After:  {len(enriched):,} chars, {enriched.count(chr(10))} lines")
    print(f"  Added:  {len(enriched) - len(existing):,} chars")


if __name__ == "__main__":
    asyncio.run(run())
