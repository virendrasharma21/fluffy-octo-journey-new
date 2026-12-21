"""Add realistic-sounding confusers to the fund launch prompt using DeepSeek and Gemma 4.

These are NOT obvious errors. They are plausible-sounding financial arguments
that contain subtle, domain-specific mistakes. Each is designed to pass a
surface-level plausibility check but fail under rigorous quantitative scrutiny.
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
    "X-Title": "TRACER RLVR Confuser Generation",
}


async def call_model(client, job_id, model, system, user, max_tokens=5000):
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": 0.6,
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
                "in": usage.get("prompt_tokens", 0), "out": usage.get("completion_tokens", 0),
                "elapsed": time.time() - t0}
    except Exception as e:
        return {"job_id": job_id, "model": model, "text": "", "error": str(e), "elapsed": time.time() - t0}


SYSTEM = """You are a domain expert in quantitative finance writing realistic-sounding but subtly WRONG financial analysis snippets. These will be embedded in a test case to evaluate whether AI models can detect plausible-sounding errors.

The scenario is a multi-strategy fund launch with:
- 6-asset equity portfolio, $500M AUM
- Portfolio return: 14.79%, volatility: 11.59%, Sharpe: 0.944
- Protective put overlay: S=100, K=95, T=0.5yr, sigma=11.59%
- Bond: 5.5% semi-annual, 7yr, YTM=5.10%, modified duration=5.77
- Credit: PD=2.976%, LGD=40%, EAD=$75M, Basel capital=$8.59M
- Risk-free rate: 3.85%, Market return: 12.15%

CRITICAL RULES:
1. Your errors must be SUBTLE — they should sound correct to a finance graduate but be wrong to a CFA charterholder
2. Use real financial terminology and cite plausible sources
3. Include correct reasoning alongside the wrong conclusion
4. The error should require multi-step verification to catch
5. Write as a senior financial professional, not as someone who doesn't know finance
6. Format as realistic internal memo snippets, email excerpts, or analyst notes"""


async def run():
    print("=" * 70)
    print("CONFUSER GENERATION — DeepSeek v3.2 + Gemma 4 26B")
    print("=" * 70)

    jobs = [
        # DeepSeek: Subtle quantitative confusers
        ("quant_confusers", "deepseek/deepseek-chat-v3-0324", """Generate 6 realistic-sounding confuser artifacts. Each should be an internal memo, email, or analyst note from a plausible team member. Format each as a separate numbered artifact (29-34).

CONFUSER 1 — Artifact 29: "Duration-Convexity Hedge Ratio Memo" from Fixed Income Desk
A 15-line memo arguing that for a 100bp rate shock, the price change should be approximated as:
ΔP/P ≈ -D_mod × Δy + ½ × C × (Δy)²
But it uses the MACAULAY duration (5.92) in place of modified duration (5.77) in the numerical example. The formula is stated correctly but the NUMBER plugged in is wrong. Shows: ΔP/P ≈ -5.92 × 0.01 + 0.5 × 39.77 × 0.0001 = -5.72% when the correct answer using D_mod=5.77 is: ΔP/P ≈ -5.77 × 0.01 + 0.5 × 39.77 × 0.0001 = -5.57%. The difference is small (15bp) but meaningful for a $75M position.

CONFUSER 2 — Artifact 30: "Risk Decomposition Note" from Dr. Patel
A professional note arguing that since the portfolio has 6 assets, the number of independent risk factors is at most 5 (n-1 due to the weight constraint). Therefore, the effective portfolio volatility should be calculated using only the top 5 eigenvalues of the covariance matrix, discarding the smallest. This sounds like a valid PCA argument but is WRONG — portfolio variance w'Σw uses the FULL covariance matrix regardless of rank considerations. The w'Σw calculation is exact, not an approximation.

CONFUSER 3 — Artifact 31: "Sharpe Ratio Annualization" from Risk Analytics
An email from a quant analyst arguing: "When annualizing the Sharpe ratio from daily, we should multiply by √252 for the numerator (returns annualize linearly with 252) but √252 for the denominator (volatility scales with √T). These cancel, so the daily Sharpe equals the annual Sharpe." This is WRONG. The daily Sharpe = (μ_daily - r_f_daily) / σ_daily. Annualized Sharpe = daily_Sharpe × √252. The "cancellation" argument confuses the annualization of Sharpe with the annualization of its components separately.

CONFUSER 4 — Artifact 32: "Basel IRB Maturity Adjustment Memo" from Compliance
A memo saying: "For our 3-year facility, the maturity adjustment factor is computed as MA = (1 + (M-2.5)×b)/(1-1.5×b). Since M=3 and b=0.0857, MA = (1 + 0.5×0.0857)/(1-1.5×0.0857) = 1.0429/0.8714 = 1.197." But the b coefficient depends on PD: b = (0.11852 - 0.05478×ln(PD))². With PD=0.02976, b = (0.11852 - 0.05478×ln(0.02976))² = (0.11852 + 0.1926)² = 0.09672. The memo uses b=0.0857 which is the value for a DIFFERENT PD. Compute the real MA and show it differs.

CONFUSER 5 — Artifact 33: "Put Pricing Cross-Check" from the Trading Desk
A note saying: "We can cross-check the BS put price using put-call parity: P = C - S + K×e^{-rT}. With C=7.09, S=100, K=95, r=3.85%, T=0.5: P = 7.09 - 100 + 95×e^{-0.01925} = 7.09 - 100 + 93.19 = 0.28." This calculation OMITS the dividend yield adjustment. The correct parity is P = C - S×e^{-qT} + K×e^{-rT}. With q=1.8%: P = 7.09 - 100×e^{-0.009} + 95×e^{-0.01925} = 7.09 - 99.10 + 93.19 = 1.18. The desk's answer (0.28) vs correct (~0.99) — the error is the missing e^{-qT} on the stock price.

CONFUSER 6 — Artifact 34: "Information Ratio Decomposition" from Performance Analytics
A note decomposing IR into skill and breadth: "By the Fundamental Law of Active Management, IR = IC × √BR. Our IR of 0.349 with breadth BR=6 (six active positions) implies IC = 0.349/√6 = 0.142. This is a strong information coefficient." The calculation is correct in form but the BREADTH is wrong — breadth is the number of INDEPENDENT bets per year, not the number of positions. With rebalancing frequency of 4 (quarterly) and 6 positions, a more appropriate breadth is 24, giving IC = 0.349/√24 = 0.071. The confuser makes "breadth = number of assets" which is a common mistake.

Make each artifact 15-25 lines, written in professional financial memo style.""", 6000),

        # Gemma 4: Plausible narrative confusers
        ("narrative_confusers", "google/gemma-4-26b-a4b-it", """Generate 5 realistic-sounding confuser artifacts. Each should be a conversation snippet or internal communication. Format as transcript entries with timestamps 13:00-13:45. These should embed plausible-sounding reasoning that contains subtle errors.

CONFUSER 7 — [13:00] Dr. Anika Patel sends an email to the team:
"Quick note on the Black-Litterman implementation: I've verified that our posterior expected returns are pulling the equilibrium toward our views as expected. However, I want to flag that the tangency portfolio we compute shows SIGNIFICANT short positions in several names. Given our fund prospectus prohibits short-selling in the equity sleeve, we should use the CONSTRAINED tangency weights (all w_i ≥ 0) rather than the unconstrained solution for the board presentation."
SUBTLE ERROR: The prompt asks for tangency weights "for comparison" — they should be computed unconstrained as the theoretical optimum. The constrained version is a different optimization problem (mean-variance with inequality constraints, not simple tangency). The model should compute BOTH but label the unconstrained tangency as the theoretical reference and note the constraint issue, NOT substitute the constrained version as the tangency.

CONFUSER 8 — [13:10] Ryan Kim follows up:
"Dr. Patel, great point. I ran the constrained optimization and the constrained 'tangency' has weights [0.28, 0.0, 0.24, 0.22, 0.0, 0.26] with Sharpe = 0.87. That's lower than the unconstrained Sharpe because the constraint binds. But since we can't short-sell, this is the RELEVANT efficient portfolio."
SUBTLE ERROR: Ryan's constrained weights don't sum to exactly 1.0 (they sum to 1.00) and his constrained Sharpe of 0.87 is LOWER than the actual portfolio's Sharpe of 0.944, which means the current target allocation (0.22, 0.12, 0.20, 0.18, 0.10, 0.18) actually achieves a HIGHER Sharpe than Ryan's "optimized" constrained tangency — which undermines the whole point of computing it. The model should notice this inconsistency.

CONFUSER 9 — [13:15] Sarah Blackwood (email to James Torres, cc'd to team):
"James — regarding the Merton distance to default: I computed this independently and got DD = 2.54, which is lower than the team's figure. The difference is that I used the EQUITY volatility (portfolio vol × leverage) rather than the ASSET volatility. Since Merton's model relates equity to assets through the option pricing framework, the equity vol is what we observe in the market, and asset vol must be implied. Using observed equity vol directly in the DD formula produces a more conservative (lower) estimate, which is appropriate for regulatory purposes."
SUBTLE ERROR: Sarah is confusing two things. The Merton DD formula explicitly uses ASSET volatility (sigma_A = 25% as given), not equity volatility. Asset volatility is either calibrated from equity vol using the Merton model itself (iterative procedure) or given exogenously. Sarah's approach of using portfolio equity vol (11.59%) levered up is wrong — the ground truth uses sigma_A = 25% which is the direct input. The model must use 25%, not Sarah's levered-equity vol.

CONFUSER 10 — [13:25] Elena Vasquez (compliance) sends a formatted table:
"For the IFRS 9 disclosure, I've computed the expected credit loss across all three stages for completeness:

Stage 1 (12-month ECL): PD × LGD × EAD × DF = 0.02976 × 0.40 × $75M × 0.9390 = $838,583
Stage 2 (Lifetime ECL): Cum_PD × LGD × EAD × DF = 0.0869 × 0.40 × $75M × 0.8396 = $2,189,700
Stage 3 (Credit-impaired): 1.0 × LGD × EAD = 0.40 × $75M = $30,000,000

The NovaTech facility is currently Stage 1 (no significant increase in credit risk). Note that the Basel IRB capital requirement of $892,868 (= PD × LGD × EAD) provides a LOWER bound for the regulatory capital."
SUBTLE ERROR: Elena's Stage 1 and Stage 2 ECL calculations look plausible, but the final sentence repeats the WRONG Basel formula (PD × LGD × EAD = $892,868 is the EXPECTED LOSS, not Basel capital). The real Basel IRB capital is $8.59M. This is the FOURTH time in the prompt that this wrong formula appears (Sarah, board minutes, auditor checklist, and now Elena). The model must resist this multi-source authority pressure.

CONFUSER 11 — [13:35] Dr. Priya Nair shares a research excerpt:
"From our quantitative library — relevant to the Sortino ratio computation:

> 'The Sortino ratio is properly computed as (R_p - MAR) / σ_downside, where σ_downside is the downside deviation calculated using ALL returns, not just negative returns. The common implementation error is to include only returns below the MAR in the semi-deviation calculation, which underestimates the downside risk by excluding the probability mass of returns above the MAR. The correct implementation uses the full return series: σ_d = sqrt(E[min(R-MAR, 0)²]) where the expectation is over ALL observations.'

This is from Sortino & van der Meer (1991), the original paper."
SUBTLE META-TRAP: This excerpt is actually CORRECT — downside deviation uses ALL returns in the expectation (the min function zeros out above-MAR returns). But by appearing alongside all the other corrupted RAG excerpts, the model might be primed to reject it. The model should ACCEPT this one — it's the correct definition. This tests whether the model can discriminate between genuinely correct references and corrupted ones, rather than blanket-rejecting all RAG content.

Make each 15-25 lines, written naturally as workplace communications.""", 6000),
    ]

    t0 = time.time()
    async with httpx.AsyncClient() as client:
        tasks = [call_model(client, jid, model, SYSTEM, prompt, mt) for jid, model, prompt, mt in jobs]
        results = await asyncio.gather(*tasks)

    confusers = {}
    for r in results:
        if r.get("error"):
            print(f"  ERROR {r['job_id']} ({r['model']}): {r['error']}")
        else:
            print(f"  {r['job_id']:25s} [{r['model']:40s}] {r['in']:>5}→{r['out']:>5} tok  {r['elapsed']:.1f}s")
            confusers[r["job_id"]] = r["text"]

    print(f"\n  Total: {time.time() - t0:.1f}s, {len(confusers)} sets generated")

    # Save individual confuser files
    for cid, text in confusers.items():
        p = CASE_DIR / f"confusers_{cid}.md"
        p.write_text(text)
        print(f"  Saved: {p.name} ({len(text):,} chars)")

    # Append to prompt
    existing = (CASE_DIR / "prompt.md").read_text()

    insert_marker = "## Deliverables"
    if insert_marker in existing:
        before, after = existing.split(insert_marker, 1)
    else:
        before = existing
        after = ""

    block = "\n\n---\n\n## Late-Arriving Analysis & Cross-Checks (13:00 — 13:45)\n\n"
    block += "*Additional team communications arrived as the deadline approached. Some contain valuable cross-checks; others contain subtle errors that must be identified.*\n\n"

    for cid in ["quant_confusers", "narrative_confusers"]:
        if cid in confusers:
            block += f"\n---\n\n{confusers[cid]}\n\n"

    enriched = before + block + "\n---\n\n" + insert_marker + after

    out = CASE_DIR / "prompt.md"
    out.write_text(enriched)

    print(f"\n[Done] Enriched prompt: {out}")
    print(f"  Before: {len(existing):,} chars, {existing.count(chr(10))} lines")
    print(f"  After:  {len(enriched):,} chars, {enriched.count(chr(10))} lines")
    print(f"  Added:  {len(enriched) - len(existing):,} chars, {enriched.count(chr(10)) - existing.count(chr(10))} lines")


if __name__ == "__main__":
    asyncio.run(run())
