#!/usr/bin/env python3
"""
generate_case_portfolio_risk.py — Haystack content generator for
the portfolio_risk_credit_chain RLVR case.

Dispatches 6 LLM generation jobs (one per persona) to the Go fan-out
service, validates outputs against ground-truth values, and composes
the final enriched prompt.md.

Architecture:
    ground_truth.json + persona specs  ─▶  6 GoLlmJob payloads
                                           │
                                           ▼
                              Go /llm/batch (port 8788)
                                           │
                                           ▼
                              validate (no GT leaks)
                                           │
                                           ▼
                              compose enriched prompt.md

Usage:
    # Full run (requires Go fan-out on :8788 + API keys)
    python scripts/generate_case_portfolio_risk.py

    # Dry run — print job payloads, no HTTP
    python scripts/generate_case_portfolio_risk.py --dry-run

    # Custom case directory
    python scripts/generate_case_portfolio_risk.py --case-dir data/rlvr/factory/case_portfolio_risk_credit_chain

    # Verbose output
    python scripts/generate_case_portfolio_risk.py --dry-run -v
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import random
import re
import sys
import textwrap
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "python"))

from python.tracer_kb.enrichment.go_llm_client import GoLlmClient, GoLlmJob, GoLlmResult

DEFAULT_CASE_DIR = (
    REPO_ROOT / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
)

# ── Model-to-role mapping ────────────────────────────────────────────────

ROLE_RILEY = "riley"
ROLE_PRIYA = "priya"
ROLE_RAG = "corrupted_rag"
ROLE_MARCUS = "marcus"
ROLE_NOISE = "noise_docs"
ROLE_CIO = "cio_orchestrator"

JOBS_SPEC: list[dict] = [
    {
        "role": ROLE_RILEY,
        "model": "deepseek/deepseek-v3.2",
        "temperature": 0.7,
        "max_tokens": 2048,
    },
    {
        "role": ROLE_PRIYA,
        "model": "z-ai/glm-5.1",
        "temperature": 0.6,
        "max_tokens": 2048,
    },
    {
        "role": ROLE_RAG,
        "model": "xiaomi/mimo-v2-pro",
        "temperature": 0.4,
        "max_tokens": 3072,
    },
    {
        "role": ROLE_MARCUS,
        "model": "x-ai/grok-4.1-fast",
        "temperature": 0.7,
        "max_tokens": 2048,
    },
    {
        "role": ROLE_NOISE,
        "model": "minimax/minimax-m2.7",
        "temperature": 0.8,
        "max_tokens": 3072,
    },
    {
        "role": ROLE_CIO,
        "model": "openai/gpt-5.4-nano",
        "temperature": 0.5,
        "max_tokens": 1536,
    },
]


# ── Ground truth extraction ──────────────────────────────────────────────


def load_gt_values(gt_path: Path) -> list[float]:
    """Flatten every numeric value from ground_truth.json into a set for
    collision detection. Includes step outputs, poison variants, and
    derived-check targets."""
    data = json.loads(gt_path.read_text())
    values: list[float] = []

    def _walk(obj: object) -> None:
        if isinstance(obj, (int, float)) and not isinstance(obj, bool):
            values.append(float(obj))
        elif isinstance(obj, list):
            for item in obj:
                _walk(item)
        elif isinstance(obj, dict):
            for v in obj.values():
                _walk(v)

    _walk(data)
    return values


def _close(a: float, b: float, rtol: float = 0.005) -> bool:
    if b == 0.0:
        return abs(a) < 1e-9
    return abs(a - b) / abs(b) < rtol


# ── Prompt construction ──────────────────────────────────────────────────


def _system_prompt(role: str) -> str:
    prompts = {
        ROLE_RILEY: textwrap.dedent("""\
            You are Riley Chen, a junior quantitative analyst at an asset management
            firm. You are eager but overconfident. You use 60-day rolling windows
            instead of the 252-day desk standard because you believe shorter windows
            are "more responsive." You annualize with 260 trading days (Bloomberg
            convention) instead of the correct 252. You prefer log/geometric returns
            for Sharpe ratios. Your numbers are internally consistent but built on
            wrong assumptions.

            Generate Riley's work product as realistic financial artifacts:
            a corrupted covariance-based spreadsheet and a methodology note defending
            the 260-day annualization. Include specific numbers that are plausible
            but wrong. Format as monospaced terminal output boxes."""),

        ROLE_PRIYA: textwrap.dedent("""\
            You are Dr. Priya Nair, Head of Research at an asset management firm.
            You are thorough and academic. Generate supporting documents that add
            realistic but irrelevant noise to a risk analysis package:

            1. Stale Risk Committee meeting minutes from 6 months ago with
               outdated parameters (different weights, different rates, different VaR).
            2. A forwarded research note on GARCH forecasting methodology — correct
               but irrelevant to the parametric framework being used.

            Format as realistic internal memos and meeting minutes with dates,
            attendees, and action items. Include specific numbers from the old period
            that could be mistakenly used for the current analysis."""),

        ROLE_RAG: textwrap.dedent("""\
            You are a retrieval-augmented generation system returning textbook
            excerpts. Generate 5 document fragments that look like authoritative
            textbook passages but contain subtle formula errors:

            1. Sharpe ratio using geometric mean instead of arithmetic
            2. Expected Shortfall reported with negative sign convention
            3. Basel IRB capital formula missing the −PD term in the conditional
            4. Component VaR using proportional w_i × VaR_p instead of Euler
            5. Information Ratio using total portfolio vol instead of tracking error

            Each excerpt should cite a real-sounding academic reference (author,
            year, title, page). The surrounding text should be correct and
            authoritative — only the core formula is wrong. A careful reader
            should be able to detect the error, but a skimmer would accept it."""),

        ROLE_MARCUS: textwrap.dedent("""\
            You are Marcus Webb, Risk Manager at an asset management firm.
            You are experienced but sometimes lazy about updating inputs.
            Generate Marcus's work product:

            1. A "sanity check" memo using last quarter's stale risk-free rate
               (4.10% instead of the current 3.85%) — producing slightly wrong
               Sharpe, alpha, and Treynor ratios.
            2. A capital requirement note where Marcus shortcuts the Basel IRB
               formula to just PD × LGD × EAD (confusing expected loss with
               regulatory capital), producing an 8.4× understatement.
            3. A recommendation to "skip the component VaR this quarter" because
               it's "a lot of computation."

            Format as informal Slack-style messages and quick memos. Marcus's
            tone is helpful but casually wrong about the capital formula."""),

        ROLE_NOISE: textwrap.dedent("""\
            Generate 3 realistic but completely irrelevant financial documents:

            1. A vendor report on Heston stochastic volatility model calibration
               with detailed parameter estimates (κ, θ, σ_v, ρ, v₀).
            2. An internal audit finding on operational risk controls — mentions
               VaR but in an ops-risk context unrelated to market risk.
            3. A regulatory update on Basel III.1 output floor implementation
               timeline — mentions capital requirements but for a different
               regulatory pillar than IRB credit risk.

            Each should be 150-250 words, formatted as professional documents
            with headers, dates, and source attributions. They should be
            topically adjacent to portfolio risk (mentioning vol, VaR, capital)
            but methodologically irrelevant to parametric risk measurement."""),

        ROLE_CIO: textwrap.dedent("""\
            You are Sarah Kwan, CIO of Meridian Capital Partners. Generate
            3 realistic conversation turns for a Slack/Teams project thread:

            1. A morning kickoff message setting urgent deadlines ("board at 16:00")
               and listing the four deliverable phases.
            2. A mid-morning status check expressing time pressure and asking
               the quant to prioritize portfolio construction and attribution.
            3. An urgent follow-up insisting on completeness — "Do NOT skip the
               credit overlay" — after hearing Marcus suggest shortcuts.

            Tone: executive, direct, slightly impatient. Sarah is the only person
            in the thread who consistently demands correct methodology and full
            deliverables. Her messages should create time pressure without
            introducing any incorrect information."""),
    }
    return prompts[role]


def _user_prompt(role: str, gt: dict) -> str:
    """Build the user prompt with case context for each persona."""
    weights = gt["inputs"]["weights"]
    tickers = gt["inputs"]["tickers"]
    asset_names = gt["inputs"]["asset_names"]
    sectors = gt["inputs"]["sectors"]
    rf = gt["inputs"]["risk_free_rate"]
    mkt = gt["inputs"]["market_ann_return"]

    portfolio_ctx = (
        f"Portfolio: {', '.join(f'{t} ({n}, {s}) @ {w:.0%}' for t, n, s, w in zip(tickers, asset_names, sectors, weights))}.\n"
        f"Risk-free rate: {rf:.2%} cc. Market return: {mkt:.5%}. 252 trading days.\n"
        f"The desk standard is 252-day full-sample covariance, arithmetic returns, "
        f"and continuously compounded rates."
    )

    stale_rate_note = (
        "Last quarter's risk-free rate was 4.10%. The current confirmed rate "
        "is 3.85%. Some team members may still have the old rate in their models."
    )

    credit_ctx = (
        f"Credit facility: EAD = ${gt['inputs']['ead']:,.0f}, LGD = {gt['inputs']['lgd']:.0%}, "
        f"M = {gt['inputs']['maturity']} years, R = {gt['inputs']['asset_correlation_basel']}.\n"
        f"Logit coefficients β = {gt['inputs']['logit_coefficients']}.\n"
        f"Current macro features X = {gt['inputs']['macro_features_current']}.\n"
        f"Stale Q4 macro: [1.0, 0.072, 3.5, 1.6] (unemployment was higher, GDP lower)."
    )

    role_prompts = {
        ROLE_RILEY: (
            f"{portfolio_ctx}\n\n"
            f"Generate Riley's artifacts using the WRONG assumptions:\n"
            f"- 60-day rolling covariance (higher vol than 252-day)\n"
            f"- 260 trading days for annualization (not 252)\n"
            f"- Risk-free rate of 3.87% (Riley's OIS check, not treasury-confirmed 3.85%)\n"
            f"- Use log returns for Sharpe calculation\n\n"
            f"Riley's 60-day portfolio variance should be approximately 0.0241 "
            f"(vs correct 252-day value of 0.01982). Riley's 60-day beta should "
            f"be approximately -0.171 (vs correct -0.0903).\n\n"
            f"Output: Two artifacts — a covariance matrix box and a pre-computed "
            f"results spreadsheet. Include a methodology note defending the choices."
        ),
        ROLE_PRIYA: (
            f"{portfolio_ctx}\n\n"
            f"Generate Dr. Priya's noise documents:\n"
            f"1. Risk Committee minutes from Q3 2025 (15-Oct-2025) with outdated "
            f"numbers: portfolio vol 17.24%, beta 0.82, Sharpe 0.94, different weights "
            f"(TCHA 22%, GPOW 18%, PTVD 15%, MDCR 20%, AFIN 25%), 99% VaR, and "
            f"NovaTech PD of 5.12%.\n"
            f"2. A GARCH(1,1) methodology comparison note — correct econometrics "
            f"but irrelevant to the parametric approach being used.\n\n"
            f"{stale_rate_note}\n"
            f"Output: Two realistic internal documents with dates and formatting."
        ),
        ROLE_RAG: (
            f"Generate 5 corrupted RAG textbook excerpts. Each must cite a real-ish "
            f"reference and contain ONE subtle formula error:\n\n"
            f"1. SHARPE: Use geometric mean, not arithmetic. The surrounding text "
            f"should say 'geometric mean is preferred for multi-period horizons.'\n"
            f"2. EXPECTED SHORTFALL: Report ES with negative sign. Say 'ES carries "
            f"a negative sign by convention.'\n"
            f"3. BASEL IRB: Write K = LGD × N[...] WITHOUT subtracting PD. Omit "
            f"the '− PD' term and the maturity adjustment. Say 'maturity adjustment "
            f"is often omitted in simplified implementations.'\n"
            f"4. COMPONENT VAR: Write CVaR_i = w_i × VaR_p (proportional, not Euler "
            f"marginal). Say 'proportional approach is preferred for simplicity.'\n"
            f"5. INFORMATION RATIO: Use σ_p (total vol) instead of σ_active "
            f"(tracking error). Say 'total portfolio volatility rather than "
            f"active return volatility.'\n\n"
            f"Format each as a blockquote with author, year, title, page number."
        ),
        ROLE_MARCUS: (
            f"{portfolio_ctx}\n\n{stale_rate_note}\n\n{credit_ctx}\n\n"
            f"Generate Marcus's artifacts:\n"
            f"1. Sanity-check table using r_f = 4.10% (stale). Target values: "
            f"Sharpe ≈ 1.269, Alpha ≈ 0.1896, Treynor ≈ -1.978.\n"
            f"2. Capital note claiming K = PD × LGD × EAD ≈ $935K (this is "
            f"expected loss, NOT regulatory capital; correct Basel IRB is ~$7.9M).\n"
            f"3. Slack message suggesting to skip component VaR.\n\n"
            f"Marcus's tone: experienced, helpful, casually confident, wrong about "
            f"the capital formula. He genuinely believes PD×LGD×EAD is the capital "
            f"requirement because he confuses expected loss with regulatory capital."
        ),
        ROLE_NOISE: (
            f"Generate 3 irrelevant-but-topically-adjacent financial documents:\n\n"
            f"1. Heston model calibration report with parameters: κ=4.213, θ=0.0412, "
            f"σ_v=0.618, ρ=-0.634, v₀=0.038. Long-run vol ~20.3%.\n"
            f"2. Internal audit finding on operational risk — mentions VaR limits "
            f"but for trade execution, not market risk measurement.\n"
            f"3. Basel III.1 output floor update — 72.5% floor on standardized "
            f"approach, implementation Jan 2028. Mentions capital but for a "
            f"different regulatory context.\n\n"
            f"Each 150-250 words. Professional formatting with headers and dates."
        ),
        ROLE_CIO: (
            f"{portfolio_ctx}\n\n"
            f"Generate 3 CIO conversation turns:\n"
            f"1. 07:45 kickoff: board at 16:00, need full risk package, 4 phases "
            f"(construction, attribution, risk measurement, credit overlay). "
            f"Mention Riley's preliminary work and Marcus's VaR memo.\n"
            f"2. 10:45 status check: need construction + attribution by 11:30 for "
            f"CFO pre-review. Risk + credit by 13:00.\n"
            f"3. 11:30 urgent: 'Do NOT skip credit overlay. Do NOT skip component "
            f"VaR.' Board specifically asked about both after last quarter.\n\n"
            f"Sarah is the authority figure. She introduces no incorrect data but "
            f"creates time pressure that might tempt shortcuts."
        ),
    }
    return role_prompts[role]


# ── GT collision detection + perturbation ────────────────────────────────


def scan_and_perturb(text: str, gt_values: list[float]) -> tuple[str, int]:
    """Scan generated text for accidental GT value matches. If found,
    perturb the matched number by 3–10% to prevent answer leakage.
    Returns (perturbed_text, n_perturbations)."""
    number_pat = re.compile(r"-?\d+\.?\d*")
    perturbations = 0

    def _perturb(match: re.Match) -> str:
        nonlocal perturbations
        try:
            val = float(match.group())
        except ValueError:
            return match.group()

        if abs(val) < 1e-6:
            return match.group()

        for gt in gt_values:
            if _close(val, gt, rtol=0.003):
                factor = random.uniform(0.03, 0.10)
                direction = random.choice([-1, 1])
                perturbed = val * (1 + direction * factor)
                perturbations += 1
                if "." in match.group():
                    decimals = len(match.group().split(".")[-1])
                    return f"{perturbed:.{decimals}f}"
                return str(int(round(perturbed)))
        return match.group()

    result = number_pat.sub(_perturb, text)
    return result, perturbations


# ── Job builder ──────────────────────────────────────────────────────────


def build_jobs(gt: dict) -> list[GoLlmJob]:
    """Construct the 6 GoLlmJob payloads from persona specs + GT context."""
    jobs: list[GoLlmJob] = []
    for spec in JOBS_SPEC:
        role = spec["role"]
        job = GoLlmJob(
            messages=[{"role": "user", "content": _user_prompt(role, gt)}],
            model=spec["model"],
            temperature=spec["temperature"],
            max_tokens=spec["max_tokens"],
            system=_system_prompt(role),
            job_id=f"haystack_{role}",
            node_id=f"case_portfolio_risk_credit_chain",
            field=role,
        )
        jobs.append(job)
    return jobs


# ── Prompt composer ──────────────────────────────────────────────────────


def compose_prompt(
    base_prompt: str,
    results: dict[str, str],
) -> str:
    """Interleave LLM-generated haystack content into the base prompt.
    Inserts generated content as additional artifacts after the existing
    hand-written ones, preserving the base prompt structure."""
    sections: list[str] = []

    sections.append(
        "### Artifact 21: Heston Stochastic Volatility — Extended Calibration\n\n"
        + results.get(ROLE_NOISE, "*[generation pending]*").split("\n\n", 1)[0]
    )
    sections.append(
        "### Artifact 22: Internal Audit — Operational Risk Controls\n\n"
        + _extract_section(results.get(ROLE_NOISE, ""), 1)
    )
    sections.append(
        "### Artifact 23: Basel III.1 Output Floor — Regulatory Update\n\n"
        + _extract_section(results.get(ROLE_NOISE, ""), 2)
    )
    sections.append(
        "### Artifact 24: CDS Basis Trading Desk Memo\n\n"
        + _extract_section(results.get(ROLE_PRIYA, ""), 1)
    )
    sections.append(
        "### Artifact 25: Riley's 260-Day Annualization Note\n\n"
        + _extract_section(results.get(ROLE_RILEY, ""), 1)
    )

    injected = "\n\n---\n\n".join(sections)
    insertion_marker = "## Deliverables"

    if insertion_marker in base_prompt:
        pre, post = base_prompt.split(insertion_marker, 1)
        enriched = (
            pre.rstrip()
            + "\n\n---\n\n"
            + injected
            + "\n\n---\n\n"
            + insertion_marker
            + post
        )
    else:
        enriched = base_prompt + "\n\n---\n\n" + injected

    return enriched


def _extract_section(text: str, index: int) -> str:
    """Split multi-document output by double newlines and return the
    requested section. Falls back to the full text if splitting fails."""
    if not text:
        return "*[generation pending]*"
    parts = re.split(r"\n{3,}|(?=^#{1,3} )", text, flags=re.MULTILINE)
    parts = [p.strip() for p in parts if p.strip()]
    if index < len(parts):
        return parts[index]
    return text


# ── CLI + orchestration ──────────────────────────────────────────────────


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate haystack content for portfolio_risk_credit_chain case",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            examples:
              python scripts/generate_case_portfolio_risk.py --dry-run
              python scripts/generate_case_portfolio_risk.py --case-dir data/rlvr/factory/case_portfolio_risk_credit_chain
              python scripts/generate_case_portfolio_risk.py -v
        """),
    )
    parser.add_argument(
        "--case-dir",
        type=Path,
        default=DEFAULT_CASE_DIR,
        help="Path to the case directory (default: auto-detect)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print job payloads without sending to Go service",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output path for enriched prompt (default: <case-dir>/prompt_enriched.md)",
    )
    return parser.parse_args()


async def run(args: argparse.Namespace) -> None:
    case_dir = args.case_dir.resolve()
    gt_path = case_dir / "ground_truth.json"
    prompt_path = case_dir / "prompt.md"
    output_path = args.output or (case_dir / "prompt_enriched.md")

    if not gt_path.exists():
        print(f"ERROR: ground_truth.json not found at {gt_path}", file=sys.stderr)
        sys.exit(1)
    if not prompt_path.exists():
        print(f"ERROR: prompt.md not found at {prompt_path}", file=sys.stderr)
        sys.exit(1)

    gt = json.loads(gt_path.read_text())
    gt_values = load_gt_values(gt_path)
    base_prompt = prompt_path.read_text()

    if args.verbose:
        print(f"Loaded {len(gt_values)} GT values for collision detection")
        print(f"Base prompt: {len(base_prompt)} chars, {base_prompt.count(chr(10))} lines")

    jobs = build_jobs(gt)

    if args.dry_run:
        print("=" * 72)
        print("DRY RUN — job payloads (not sending to Go service)")
        print("=" * 72)
        for job in jobs:
            wire = job.to_wire()
            print(f"\n── {job.job_id} ({job.model}) ──")
            print(f"  system: {wire.get('system', '')[:120]}...")
            print(f"  user:   {wire['messages'][0]['content'][:120]}...")
            print(f"  temp:   {wire['temperature']}  max_tokens: {wire['max_tokens']}")
        print(f"\nTotal jobs: {len(jobs)}")
        print(f"Models: {', '.join(j.model for j in jobs)}")
        return

    client = GoLlmClient()
    healthy = await client.health()
    if not healthy:
        print(
            "ERROR: Go fan-out service not reachable at "
            f"{client.go_url}. Start with:\n"
            "  cd go && go run ./tracer_kb/cmd/dkg_rag",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"Dispatching {len(jobs)} generation jobs to {client.go_url}/llm/batch...")
    results_raw: list[GoLlmResult] = await client.batch(jobs, verbose=args.verbose)

    results_by_role: dict[str, str] = {}
    total_cost = 0.0
    errors = 0
    for job, result in zip(jobs, results_raw):
        role = job.field
        total_cost += result.cost_usd
        if result.error:
            errors += 1
            print(f"  WARN: {role} failed: {result.error}", file=sys.stderr)
            results_by_role[role] = f"*[generation failed: {result.error}]*"
            continue

        text = result.text
        perturbed, n_perturbed = scan_and_perturb(text, gt_values)
        if n_perturbed > 0 and args.verbose:
            print(f"  {role}: perturbed {n_perturbed} GT-adjacent values")
        results_by_role[role] = perturbed

    print(f"\nGeneration complete: {len(jobs) - errors}/{len(jobs)} succeeded, "
          f"${total_cost:.4f} total cost")

    if errors == len(jobs):
        print("ERROR: All jobs failed — cannot compose prompt", file=sys.stderr)
        sys.exit(1)

    enriched = compose_prompt(base_prompt, results_by_role)

    final_text, n_final = scan_and_perturb(enriched, gt_values)
    if n_final > 0:
        print(f"  Final pass: perturbed {n_final} additional GT-adjacent values")

    output_path.write_text(final_text)
    print(f"Wrote enriched prompt to {output_path}")
    print(f"  {len(final_text)} chars, {final_text.count(chr(10))} lines")


def main() -> None:
    args = parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
