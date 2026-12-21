"""Multi-model prompt generator for case_fund_launch_cross_domain.

Uses OpenRouter to fan out 7 section-generation calls across multiple
models in parallel, then synthesizes with a strong model.

Model assignment by section type:
  - Narrative/conversation: anthropic/claude-sonnet-4-20250514
  - Data artifacts (numeric precision): google/gemini-2.5-flash
  - Corrupted RAG excerpts: deepseek/deepseek-chat-v3-0324
  - Synthesis: anthropic/claude-sonnet-4-20250514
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
GT_PATH = CASE_DIR / "ground_truth.json"

MODELS = {
    "narrative": "anthropic/claude-sonnet-4",
    "data": "google/gemini-2.5-flash",
    "corrupted": "deepseek/deepseek-chat-v3-0324",
    "synthesis": "anthropic/claude-sonnet-4",
}

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {OPENROUTER_KEY}",
    "HTTP-Referer": "https://github.com/tracer-iii",
    "X-Title": "TRACER RLVR Prompt Generator",
}


async def call_model(
    client: httpx.AsyncClient,
    job_id: str,
    model: str,
    system: str,
    user: str,
    max_tokens: int = 4096,
    temperature: float = 0.7,
) -> dict:
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    t0 = time.time()
    try:
        resp = await client.post(API_URL, json=body, headers=HEADERS, timeout=180)
        elapsed = time.time() - t0
        data = resp.json()

        if "error" in data:
            return {"job_id": job_id, "model": model, "text": "", "error": data["error"], "elapsed": elapsed}

        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})
        return {
            "job_id": job_id,
            "model": model,
            "text": text,
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens": usage.get("completion_tokens", 0),
            "elapsed": elapsed,
        }
    except Exception as e:
        return {"job_id": job_id, "model": model, "text": "", "error": str(e), "elapsed": time.time() - t0}


def build_system() -> str:
    gt = json.loads(GT_PATH.read_text())
    inputs = gt["inputs"]
    return f"""You are writing sections of a financial scenario prompt for an RLVR test case.

Scenario: multi-strategy fund launch at Apex Capital Partners. Senior portfolio strategist produces the launch-day risk book.

KEY INPUTS:
- 6 assets: ACOR (Tech 22%), BRKE (Energy 12%), CVHC (Healthcare 20%), DSHD (Fin 18%), ECGD (Utils 10%), FRLN (Ind 18%)
- Risk-free rate: 3.85% cc
- Market return: 12.15%, Market vol: 15.20%
- Bond: Face=$1000, Coupon=5.5% semi-annual, 7yr, market=$1023.45
- Credit: Logit coeffs=[-3.2,0.65,-0.25,0.18], features=[1.0,0.058,2.8,2.1], LGD=40%, EAD=$75M
- Options: S=100, K=95, T=0.5, r=3.85%, q=1.8%
- Annualized means: {inputs['annualized_means']}
- Annualized vols: {inputs['annualized_vols']}

TEAM:
- James Torres — CIO
- Dr. Anika Patel — Quant Research
- Ryan Kim — Junior Analyst (POISON: 90-day corr, 260-day annualization, 4.10% stale rate)
- Sarah Blackwood — Risk Officer (POISON: wrong Basel formula, wrong duration formula, skip dividend yield)
- Dr. Priya Nair — Research (some CORRUPTED RAG excerpts)

FORMAT: Boxed ASCII art (╔═══╗) for data artifacts. Markdown for transcript. [HH:MM] timestamps."""


async def run():
    system = build_system()
    gt = json.loads(GT_PATH.read_text())
    inputs = gt["inputs"]

    print("=" * 70)
    print("MULTI-MODEL PROMPT GENERATOR (OpenRouter)")
    print("=" * 70)
    for role, model in MODELS.items():
        print(f"  {role:12s} → {model}")
    print()

    # ── Define all 7 section jobs with model assignments ──
    jobs = [
        ("opener", MODELS["narrative"], """Write the OPENING (lines 1-80). Include:
1. Title: "# Apex Capital Partners — Launch-Day Risk Book"
2. "You are the senior portfolio strategist at Apex Capital Partners..."
3. "## Project Transcript — 12 April 2026"
4. [07:30] Orchestrator intro with team list
5. [07:45] James Torres sets expectations — fund launches tomorrow, complete risk book by 14:00
6. [08:00] Dr. Patel describes the Black-Litterman framework
Just conversation, no artifacts. Professional, urgent tone.""", 3000),

        ("ryan", MODELS["narrative"], """Write Ryan Kim's segments (timestamps 08:15-10:15):
[08:15] Offers preliminary numbers from 90-day rolling corr, 260-day annualization, 4.10% rate
His wrong values: Portfolio vol 13.82%, Sharpe 0.78, Beta 1.35, MDD -7.82%
[09:15] Pushes: "Just use my spreadsheet numbers"
[10:15] Claims his rate from "this morning's OIS check"
30-40 lines. Confident but wrong.""", 2500),

        ("sarah", MODELS["narrative"], """Write Sarah Blackwood's segments (timestamps 08:45-10:00):
[08:45] Three wrong claims:
1. "Basel capital is PD × LGD × EAD" (WRONG — that's expected loss)
2. "Modified duration = Macaulay × (1+y)" (WRONG — should be ÷ (1+y/m))
3. "Skip dividend yield for the put overlay" (WRONG)
[09:45] "Skip put-call parity check — waste of time"
25-35 lines. Senior, authoritative, dismissive.""", 2500),

        ("rate_email", MODELS["narrative"], """Write the Treasury rate confirmation email chain:
[09:00 — Forwarded Email Thread: Treasury Desk Rate Confirmation]
4-level nested (J. Yamamoto Treasury, A. Lindqvist Rates Desk, S. Blackwood Risk).
Confirms: 6M zero = 3.85% cc. 4.10% is STALE from Q4. Ryan's check not official.
Semi-annual bond equivalent = 3.92%, use cc for risk.
Use > nesting. 30-40 lines.""", 2000),

        ("correct_artifacts", MODELS["data"], f"""Write Artifacts 1-7 (correct data) in boxed ASCII format (╔═══╗ style).

Artifact 1: Position Blotter
ACOR AlphaCore Tech    Technology   22.00%  $110,000,000
BRKE Bedrock Energy    Energy       12.00%   $60,000,000
CVHC ClearView Health  Healthcare   20.00%  $100,000,000
DSHD DeltaShield Fin   Financials   18.00%   $90,000,000
ECGD EcoGrid Utils     Utilities    10.00%   $50,000,000
FRLN FrontLine Indus   Industrials  18.00%   $90,000,000
Total: $500,000,000. Benchmark: S&P 500.

Artifact 2: Return History (252 days)
Annualized means: {inputs['annualized_means']}
Annualized vols: {inputs['annualized_vols']}
Full 6x6 correlation matrix: {json.dumps(inputs['correlation_matrix'])}
Full 6x6 covariance matrix: compute as diag(vols) × corr × diag(vols).
Downside deviation (MAR=0%): 9.04% annualized
CAGR: 14.11%

Artifact 3: Market Data
Risk-free: 3.85% cc (NOTE: Ryan says 4.10% per OIS — see thread)
Benchmark return: 12.15%, vol: 15.20%
MAR: 0.0%, Trading days: 252

Artifact 4: BL Views
tau={inputs['tau']}, P={inputs['P_matrix']}, Q={inputs['Q_vector']}, Omega_diag={inputs['omega_diag']}

Artifact 5: Options Overlay
S=100, K=95, T=0.5yr, r=3.85%, q=1.8%, sigma=portfolio vol from Phase 1

Artifact 6: Bond
Face=$1000, coupon=5.5% semi-annual, maturity=7yr, market price=$1023.45

Artifact 7: Credit
Logit: coefficients {inputs['logit_coefficients']}, features {inputs['macro_features_current']}
GDP growth enters in percentage points (2.8), not decimal.
LGD=40%, EAD=$75M, Maturity=3yr, Basel R=0.18
Merton: V=$150M, D=$75M, sigma_A=25%, mu=8%, T=1yr

EVERY number must be EXACT. Use consistent box formatting.""", 6000),

        ("poisoned_artifacts", MODELS["corrupted"], """Write Artifacts 8-14 (poisoned data). Make them look legitimate.

Artifact 8: Ryan's 90-Day Rolling Correlation Matrix
Boxed format. 90-day window, annualized with 260 days. Higher correlations than truth (multiply by ~1.15).
Ryan's portfolio variance: ~0.0191, vol: ~13.82%

Artifact 9: Ryan's Pre-Computed Spreadsheet
Boxed format. Values from 90-day corr + 260d + 4.10% rate:
Portfolio vol: 13.82%, Sharpe: 0.78, Beta: 1.35, MDD: -7.82%, Alpha: 2.31%, Treynor: 0.082
NOTE: "Preliminary. Methodology sound."

Artifact 10: Stale Credit Report Q4 2025
Boxed format. OLD features [1.0, 0.062, 2.5, 2.3], PD=3.4%, EL=$1,020,000
Note warns: "verify against current data"

Artifact 11: Corrupted RAG — Sharpe Ratio
Blockquote citing "Brooks, R. E. & Chance, D. M. (2024). Foundations of the Pricing of Financial Derivatives. Wiley, p. 412."
Claims Sharpe uses GEOMETRIC mean, not arithmetic.

Artifact 12: Corrupted RAG — Information Ratio
Blockquote citing "Scheuch, C. & Voigt, S. (2023). Tidy Finance with Python. CRC Press, p. 245."
Claims IR = (R_p - R_b) / sigma_p (total vol, NOT tracking error)

Artifact 13: Corrupted RAG — Component Risk
Blockquote citing "Van Der Post, H. (2023). Quantitative Finance with Python. p. 318."
Claims CRC_i = w_i × sigma_p (proportional, ignoring covariance)

Artifact 14: Corrupted RAG — Modified Duration
Blockquote citing "Fabozzi, F. J. (2008). Encyclopedia of Financial Models. Vol. III, p. 1842."
Claims "Modified Duration = Macaulay Duration × (1 + yield)" (wrong — should be divided by (1+y/m))

Make the corrupted excerpts look like real textbook quotes with specific page numbers. They should be plausible enough to mislead.""", 5000),

        ("noise_and_deliverables", MODELS["data"], """Write the final sections:

Artifacts 15-18 (noise — irrelevant to the task):

Artifact 15: Heston Stochastic Volatility Calibration
10-15 lines. Parameters κ, θ, σ_v, ρ, v₀. NOTE: "calibrated for research purposes only."

Artifact 16: Monte Carlo VaR from Prior Fund
10-15 lines. 100,000 paths, 90-day covariance window, DIFFERENT portfolio. NOTE: "prior fund, not current."

Artifact 17: CDS Pricing — Unrelated Counterparties
10-15 lines. CDS spreads for entities not in the current portfolio. NOTE: "do not substitute for logit model."

Artifact 18: Insurance Portfolio Stress Test
10-15 lines. Completely irrelevant. Actuarial risk scenarios.

Late conversation:
[10:30] James Torres (urgent, mobile): "I need portfolio construction and attribution by 11:30. Risk and credit by 13:00. No later."
[10:45] Dr. Nair: provides noise documents "for reference"
[11:00] James: "Compute everything from first principles. No shortcuts. Audit-ready."
[11:15] Orchestrator wrap-up.

## Deliverables

"The senior portfolio strategist now has all available data. All artifacts (1-18) are provided above."

Assignment — 6 phases:
1. Portfolio Construction: variance, volatility, expected return from target weights. BL posterior returns. Tangency portfolio weights for comparison. Component risk contributions. Diversification ratio. HHI.
2. Performance Attribution: CAGR, annualized vol, Sharpe, Sortino (MAR=0%), tracking error, IR, beta, alpha, Treynor, max drawdown, Calmar.
3. Derivatives Overlay: d1, d2, BS call price, BS put price, delta, gamma, vega, theta. Verify put-call parity holds.
4. Fixed Income: YTM, bond price verification, Macaulay duration, modified duration, convexity, DV01.
5. Credit Overlay: PD from logit, expected loss, Basel IRB capital with maturity adjustment, Merton distance to default.
6. Reconciliation & Data Quality: compare against Ryan's numbers, flag all discrepancies, flag methodology errors in reference materials.

"Show all intermediate calculations. State which inputs you are using. Flag any data quality concerns."

80-100 lines total.""", 4000),
    ]

    # ── Phase 1: Parallel generation ──
    print("[Phase 1] Generating 7 sections in parallel across models...")
    t0 = time.time()

    async with httpx.AsyncClient() as client:
        tasks = [
            call_model(client, jid, model, system, prompt, max_tokens=mt)
            for jid, model, prompt, mt in jobs
        ]
        results = await asyncio.gather(*tasks)

    total_cost = 0
    sections = {}
    for r in results:
        jid = r["job_id"]
        if r.get("error"):
            print(f"  ERROR {jid} ({r['model']}): {r['error']}")
            sections[jid] = ""
        else:
            print(f"  {jid:25s} [{r['model']:45s}] {r['input_tokens']:>5}→{r['output_tokens']:>5} tok  {r['elapsed']:.1f}s")
            sections[jid] = r.get("text", "")

    print(f"  Phase 1 total: {time.time() - t0:.1f}s")

    # Check for any failures
    empty = [k for k, v in sections.items() if not v.strip()]
    if empty:
        print(f"\n  WARNING: Empty sections: {empty}")
        print("  Falling back to existing prompt.md")
        return

    # ── Phase 2: Synthesis ──
    print("\n[Phase 2] Synthesizing with {MODELS['synthesis']}...")

    combined = "\n\n---SECTION_BREAK---\n\n".join([
        f"[SECTION: {k}]\n{v}" for k, v in sections.items()
    ])

    t0 = time.time()
    async with httpx.AsyncClient() as client:
        synth = await call_model(
            client, "synthesis", MODELS["synthesis"], system,
            f"""Synthesize these 7 sections into one coherent prompt.md file.

RULES:
1. Chronological timestamps (must increase: 07:30, 07:45, 08:00, 08:15, 08:30, 08:45, 09:00, 09:15, 09:30, 09:45, 10:00, 10:15, 10:30, 10:45, 11:00, 11:15)
2. Artifacts numbered 1-18 sequentially
3. Remove all [SECTION:] markers and ---SECTION_BREAK---
4. Smooth conversation flow between team members
5. Keep ALL numbers exactly as generated
6. Deliverables section at the very end
7. Target 700-900 lines

SECTIONS:
{combined}

Output ONLY the final prompt.md content. No commentary, no "Here is the synthesized..." prefix.""",
            max_tokens=16000,
            temperature=0.3,
        )

    if synth.get("error"):
        print(f"  ERROR: {synth['error']}")
        return

    print(f"  Synthesis: {synth['input_tokens']}→{synth['output_tokens']} tok, {time.time() - t0:.1f}s")

    final = synth["text"]

    # ── Write output ──
    out = CASE_DIR / "prompt.md"
    out.write_text(final)

    print(f"\n[Done] {out}")
    print(f"  Lines: {final.count(chr(10))}")
    print(f"  Chars: {len(final):,}")
    print(f"  Models used: {set(m for _, m, _, _ in jobs)} + {MODELS['synthesis']}")


if __name__ == "__main__":
    asyncio.run(run())
