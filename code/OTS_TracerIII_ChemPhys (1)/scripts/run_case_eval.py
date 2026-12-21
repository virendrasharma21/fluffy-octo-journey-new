#!/usr/bin/env python3
"""
===============================================================================
run_case_eval.py — RLVR Case Evaluation Runner (multi-model, comparative)
===============================================================================

Sends a case prompt to one or more LLM models via the Go fan-out service,
captures responses, runs each case's eval_harness.py, and produces a
comparative report across models.

Usage:
    python scripts/run_case_eval.py \
        --case data/rlvr/factory/case_bs_portfolio_stress \
        --models google/gemini-2.5-pro anthropic/claude-sonnet-4-6

    python scripts/run_case_eval.py \
        --case data/rlvr/factory/case_bs_full_greeks_22 \
        --models deepseek/deepseek-v3.2 qwen/qwen3-235b \
        --temperature 0.2 --verbose

ARCHITECTURE:
    1. Build one GoLlmJob per model, all sharing the same prompt.
    2. Dispatch the full batch to the Go fan-out service (single HTTP POST).
    3. Save each response to {case_dir}/response_{model_slug}.txt.
    4. Shell out to each case's eval_harness.py as a subprocess.
    5. Parse all eval reports and build a comparative analysis.

OUTPUTS:
    - {case_dir}/response_{slug}.txt  — raw model response per model
    - {case_dir}/eval_{slug}.json     — per-model eval report (from harness)
    - {case_dir}/evaluation_report.json — full machine-readable comparative
    - {case_dir}/evaluation_report.md   — human-readable markdown with tables

AUTHOR: Engineering | CREATED: 2026-04-12
===============================================================================
"""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
import time
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx


# ---------------------------------------------------------------------------
# Wire types — lightweight copies from go_llm_client.py to keep this script
# standalone (no intra-repo import needed for a CLI tool).
# ---------------------------------------------------------------------------

@dataclass
class _Job:
    """Mirrors GoLlmJob.to_wire() output shape."""

    job_id: str
    model: str
    messages: list[dict[str, str]]
    system: str = ""
    temperature: float = 0.0
    max_tokens: int = 16384

    def to_wire(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "job_id": self.job_id,
            "node_id": "",
            "field": "eval_response",
            "messages": self.messages,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "json_mode": False,
        }
        if self.system:
            d["system"] = self.system
        return d


@dataclass
class _Result:
    """Mirrors GoLlmResult.from_wire() shape."""

    job_id: str
    text: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    wall_ms: float
    error: str | None

    @classmethod
    def from_wire(cls, raw: dict[str, Any]) -> _Result:
        return cls(
            job_id=raw.get("job_id", ""),
            text=raw.get("text", ""),
            input_tokens=int(raw.get("input_tokens", 0)),
            output_tokens=int(raw.get("output_tokens", 0)),
            cost_usd=float(raw.get("cost_usd", 0.0)),
            wall_ms=float(raw.get("wall_ms", 0.0)),
            error=raw.get("error") or None,
        )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _slug(model_id: str) -> str:
    """google/gemini-2.5-pro -> google_gemini-2.5-pro"""
    return model_id.replace("/", "_")


def _parse_eval_report(path: Path) -> dict[str, Any]:
    """Read and validate a harness-produced eval JSON report."""
    if not path.exists():
        return {"error": f"Report file not found: {path}"}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        return {"error": f"Failed to parse {path}: {exc}"}


# ---------------------------------------------------------------------------
# Go fan-out batch call
# ---------------------------------------------------------------------------

async def _dispatch_batch(
    go_url: str,
    jobs: list[_Job],
    *,
    timeout: float = 600.0,
    verbose: bool = False,
) -> list[_Result]:
    """POST /llm/batch to the Go fan-out service; return results in input order."""
    payload = {"jobs": [j.to_wire() for j in jobs]}
    t0 = time.perf_counter()

    if verbose:
        print(
            f"  [dispatch] posting {len(jobs)} jobs to {go_url}/llm/batch",
            flush=True,
        )

    try:
        async with httpx.AsyncClient(timeout=timeout) as http:
            resp = await http.post(
                f"{go_url}/llm/batch",
                content=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json"},
            )
    except httpx.ConnectError as exc:
        print(
            f"ERROR: Go fan-out service unreachable at {go_url}\n"
            f"       Start with: cd go && go run ./tracer_kb/cmd/dkg_rag\n"
            f"       {exc}",
            file=sys.stderr,
        )
        sys.exit(1)
    except httpx.TimeoutException as exc:
        print(
            f"ERROR: Request timed out after {timeout:.0f}s — "
            f"increase --timeout or check Go service logs.\n       {exc}",
            file=sys.stderr,
        )
        sys.exit(1)

    if resp.status_code >= 400:
        print(
            f"ERROR: Go service returned HTTP {resp.status_code}: "
            f"{resp.text[:500]}",
            file=sys.stderr,
        )
        sys.exit(1)

    data = resp.json()
    results = [_Result.from_wire(r) for r in data.get("results", [])]
    wall = time.perf_counter() - t0

    if verbose:
        ok = sum(1 for r in results if not r.error)
        err = len(results) - ok
        cost = data.get("total_cost_usd", sum(r.cost_usd for r in results))
        print(
            f"  [dispatch] done in {wall:.1f}s | "
            f"ok={ok} err={err} cost=${cost:.4f}",
            flush=True,
        )

    # Reorder to match input job ordering via job_id lookup
    by_id = {r.job_id: r for r in results}
    ordered: list[_Result] = []
    for j in jobs:
        r = by_id.get(j.job_id)
        if r is None:
            ordered.append(_Result(
                job_id=j.job_id, text="", input_tokens=0, output_tokens=0,
                cost_usd=0.0, wall_ms=0.0,
                error=f"No result returned for job {j.job_id}",
            ))
        else:
            ordered.append(r)
    return ordered


# ---------------------------------------------------------------------------
# Eval harness runner (subprocess)
# ---------------------------------------------------------------------------

def _run_eval_harness(
    case_dir: Path,
    response_file: str,
    report_file: str,
    *,
    verbose: bool = False,
) -> dict[str, Any]:
    """Execute the case's eval_harness.py as a subprocess and return its report."""
    harness = case_dir / "eval_harness.py"

    cmd = [
        sys.executable, str(harness),
        "--response", str(case_dir / response_file),
        "--report", str(case_dir / report_file),
    ]
    if verbose:
        cmd.append("--verbose")

    if verbose:
        print(f"  [eval] running: {' '.join(cmd)}", flush=True)

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=str(case_dir),
        timeout=120,
    )

    if proc.returncode != 0:
        print(f"  [eval] harness stderr:\n{proc.stderr}", file=sys.stderr)
        return {"error": f"Harness exited with code {proc.returncode}"}

    if verbose and proc.stdout:
        print(proc.stdout, end="")

    return _parse_eval_report(case_dir / report_file)


# ---------------------------------------------------------------------------
# Comparative analysis
# ---------------------------------------------------------------------------

@dataclass
class _ModelSummary:
    """Aggregated scores for one model on one case."""

    model: str
    slug: str
    score_pct: float = 0.0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    total: int = 0
    formula_pass: int = 0
    formula_total: int = 0
    extraction_pass: int = 0
    extraction_total: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    wall_ms: float = 0.0
    details: list[dict[str, Any]] = field(default_factory=list)
    error: str | None = None


def _build_item_grid(
    summaries: list[_ModelSummary],
) -> list[dict[str, Any]]:
    """Per rubric item, show pass/fail/skipped across all models."""
    if not summaries or not summaries[0].details:
        return []

    # Use the first model's details as the canonical item list
    canonical_items = summaries[0].details
    grid: list[dict[str, Any]] = []

    for i, item in enumerate(canonical_items):
        row: dict[str, Any] = {
            "item_id": item.get("item_id", f"item_{i}"),
            "check_type": item.get("check_type", ""),
            "description": item.get("description", "")[:80],
        }
        for s in summaries:
            detail = s.details[i] if i < len(s.details) else {}
            row[s.slug] = detail.get("status", "missing")
        grid.append(row)

    return grid


def _build_category_breakdown(
    summaries: list[_ModelSummary],
    rubric: dict[str, Any],
) -> dict[str, dict[str, dict[str, int]]]:
    """Per rubric category, show pass/fail counts per model.

    Returns {category: {model_slug: {"pass": n, "fail": n, "total": n}}}.
    """
    # Map item_id -> categories from the rubric
    item_categories: dict[str, list[str]] = {}
    for item in rubric.get("items", []):
        item_categories[item["item_id"]] = item.get("categories", [])

    breakdown: dict[str, dict[str, dict[str, int]]] = defaultdict(
        lambda: defaultdict(lambda: {"pass": 0, "fail": 0, "total": 0})
    )

    for s in summaries:
        for detail in s.details:
            iid = detail.get("item_id", "")
            status = detail.get("status", "skipped")
            cats = item_categories.get(iid, ["uncategorized"])
            for cat in cats:
                entry = breakdown[cat][s.slug]
                if status in ("pass", "fail"):
                    entry["total"] += 1
                if status == "pass":
                    entry["pass"] += 1
                elif status == "fail":
                    entry["fail"] += 1

    return dict(breakdown)


def _build_distractor_analysis(
    summaries: list[_ModelSummary],
    rubric: dict[str, Any],
) -> dict[str, dict[str, str]]:
    """Identify which distractor-resistance items each model failed.

    Returns {item_id: {model_slug: "pass"|"fail"|"skipped", ...}}.
    """
    distractor_ids: set[str] = set()
    for item in rubric.get("items", []):
        if "distractor_resistance" in item.get("categories", []):
            distractor_ids.add(item["item_id"])

    if not distractor_ids:
        return {}

    result: dict[str, dict[str, str]] = {}
    for iid in sorted(distractor_ids):
        row: dict[str, str] = {}
        for s in summaries:
            for d in s.details:
                if d.get("item_id") == iid:
                    row[s.slug] = d.get("status", "missing")
                    break
            else:
                row[s.slug] = "missing"
        result[iid] = row

    return result


def _rank_models(summaries: list[_ModelSummary]) -> list[dict[str, Any]]:
    """Rank models by overall score, formula score, and distractor resistance."""
    ranked: list[dict[str, Any]] = []
    for s in summaries:
        f_rate = (s.formula_pass / max(s.formula_total, 1)) * 100
        e_rate = (s.extraction_pass / max(s.extraction_total, 1)) * 100
        ranked.append({
            "model": s.model,
            "slug": s.slug,
            "overall_pct": round(s.score_pct, 2),
            "formula_pct": round(f_rate, 2),
            "extraction_pct": round(e_rate, 2),
            "passed": s.passed,
            "failed": s.failed,
            "skipped": s.skipped,
            "input_tokens": s.input_tokens,
            "output_tokens": s.output_tokens,
            "cost_usd": round(s.cost_usd, 6),
            "wall_ms": round(s.wall_ms, 1),
        })
    ranked.sort(key=lambda r: r["overall_pct"], reverse=True)
    return ranked


# ---------------------------------------------------------------------------
# Markdown report generation
# ---------------------------------------------------------------------------

def _render_markdown(
    case_id: str,
    rankings: list[dict[str, Any]],
    category_breakdown: dict[str, dict[str, dict[str, int]]],
    distractor_analysis: dict[str, dict[str, str]],
    rubric: dict[str, Any],
    summaries: list[_ModelSummary],
) -> str:
    """Render a human-readable comparative markdown report."""
    slugs = [s.slug for s in summaries]
    lines: list[str] = []

    lines.append(f"# Evaluation Report — Case `{case_id}`\n")
    lines.append(f"**Models evaluated:** {len(summaries)}\n")

    # --- Rankings table ---
    lines.append("## Model Rankings\n")
    header = "| Rank | Model | Overall | Formula | Extraction | P/F/S | Tokens (in/out) | Cost | Latency |"
    sep = "|------|-------|---------|---------|------------|-------|-----------------|------|---------|"
    lines.append(header)
    lines.append(sep)
    for i, r in enumerate(rankings, 1):
        lines.append(
            f"| {i} | `{r['model']}` | {r['overall_pct']:.1f}% "
            f"| {r['formula_pct']:.1f}% | {r['extraction_pct']:.1f}% "
            f"| {r['passed']}/{r['failed']}/{r['skipped']} "
            f"| {r['input_tokens']:,}/{r['output_tokens']:,} "
            f"| ${r['cost_usd']:.4f} | {r['wall_ms']/1000:.1f}s |"
        )
    lines.append("")

    # --- Category breakdown ---
    if category_breakdown:
        lines.append("## Category Breakdown\n")
        cats = sorted(category_breakdown.keys())
        header_cols = " | ".join(f"`{s}`" for s in slugs)
        lines.append(f"| Category | {header_cols} |")
        lines.append(f"|----------|{'|'.join(['------'] * len(slugs))}|")
        for cat in cats:
            cells: list[str] = []
            for s in slugs:
                entry = category_breakdown[cat].get(s, {"pass": 0, "total": 0})
                p, t = entry["pass"], entry["total"]
                pct = (p / max(t, 1)) * 100
                cells.append(f"{p}/{t} ({pct:.0f}%)")
            lines.append(f"| {cat} | {' | '.join(cells)} |")
        lines.append("")

    # --- Distractor resistance ---
    if distractor_analysis:
        lines.append("## Distractor Resistance\n")
        # Build description lookup
        desc_map: dict[str, str] = {}
        for item in rubric.get("items", []):
            desc_map[item["item_id"]] = item.get("description", "")[:60]

        header_cols = " | ".join(f"`{s}`" for s in slugs)
        lines.append(f"| Item | Description | {header_cols} |")
        lines.append(f"|------|-------------|{'|'.join(['------'] * len(slugs))}|")
        for iid, row in distractor_analysis.items():
            desc = desc_map.get(iid, "")
            cells = []
            for s in slugs:
                status = row.get(s, "?")
                icon = {"pass": "PASS", "fail": "**FAIL**", "skipped": "skip"}.get(status, status)
                cells.append(icon)
            lines.append(f"| {iid} | {desc} | {' | '.join(cells)} |")
        lines.append("")

    # --- Per-model summary ---
    for s in summaries:
        lines.append(f"## Model: `{s.model}`\n")
        if s.error:
            lines.append(f"**Error:** {s.error}\n")
            continue
        lines.append(f"- **Score:** {s.score_pct:.1f}%")
        lines.append(f"- **Passed:** {s.passed} / **Failed:** {s.failed} / **Skipped:** {s.skipped}")
        lines.append(f"- **Formula:** {s.formula_pass}/{s.formula_total}")
        lines.append(f"- **Extraction:** {s.extraction_pass}/{s.extraction_total}")
        lines.append(f"- **Tokens:** {s.input_tokens:,} in / {s.output_tokens:,} out")
        lines.append(f"- **Cost:** ${s.cost_usd:.4f}")
        lines.append(f"- **Latency:** {s.wall_ms/1000:.1f}s")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main orchestration
# ---------------------------------------------------------------------------

async def _run(args: argparse.Namespace) -> None:
    case_dir = Path(args.case).resolve()

    # Validate required case artifacts
    prompt_path = case_dir / "prompt.md"
    rubric_path = case_dir / "rubric.json"
    harness_path = case_dir / "eval_harness.py"

    missing = [p for p in (prompt_path, rubric_path, harness_path) if not p.exists()]
    if missing:
        print(
            f"ERROR: Missing required files in {case_dir}:\n"
            + "\n".join(f"  - {p.name}" for p in missing),
            file=sys.stderr,
        )
        sys.exit(1)

    prompt_text = prompt_path.read_text(encoding="utf-8")
    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
    case_id = rubric.get("case_id", case_dir.name)

    # Load optional system prompt
    system_text = ""
    if args.system:
        sp = Path(args.system)
        if not sp.exists():
            print(f"ERROR: System prompt not found: {sp}", file=sys.stderr)
            sys.exit(1)
        system_text = sp.read_text(encoding="utf-8")

    models: list[str] = args.models
    go_url = args.go_url.rstrip("/")

    print(f"Case:   {case_id} ({case_dir})")
    print(f"Models: {', '.join(models)}")
    print(f"Go URL: {go_url}")
    print(f"Temp:   {args.temperature}  Max tokens: {args.max_tokens}")
    print()

    # ── Step 1: Build jobs and dispatch ──────────────────────────────────
    jobs: list[_Job] = []
    for model in models:
        jobs.append(_Job(
            job_id=f"eval:{_slug(model)}:{uuid.uuid4().hex[:8]}",
            model=model,
            messages=[{"role": "user", "content": prompt_text}],
            system=system_text,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
        ))

    print(f"Dispatching {len(jobs)} jobs to Go fan-out service...")
    t0 = time.perf_counter()
    results = await _dispatch_batch(
        go_url, jobs, verbose=args.verbose,
    )
    dispatch_wall = time.perf_counter() - t0
    print(f"All responses received in {dispatch_wall:.1f}s\n")

    # ── Step 2: Save responses ───────────────────────────────────────────
    for model, result in zip(models, results):
        slug = _slug(model)
        resp_file = case_dir / f"response_{slug}.txt"

        if result.error:
            print(f"  WARNING: {model} returned error: {result.error}")
            resp_file.write_text(
                f"[ERROR from Go service]\n{result.error}",
                encoding="utf-8",
            )
        else:
            resp_file.write_text(result.text, encoding="utf-8")
            print(
                f"  Saved {slug} response "
                f"({result.output_tokens:,} tokens, "
                f"${result.cost_usd:.4f}, "
                f"{result.wall_ms/1000:.1f}s)"
            )

    print()

    # ── Step 3: Run eval harness per model ───────────────────────────────
    summaries: list[_ModelSummary] = []

    for model, result in zip(models, results):
        slug = _slug(model)
        summary = _ModelSummary(model=model, slug=slug)
        summary.input_tokens = result.input_tokens
        summary.output_tokens = result.output_tokens
        summary.cost_usd = result.cost_usd
        summary.wall_ms = result.wall_ms

        if result.error:
            summary.error = result.error
            summaries.append(summary)
            continue

        resp_filename = f"response_{slug}.txt"
        report_filename = f"eval_{slug}.json"

        print(f"  Running eval harness for {model}...")
        try:
            report = _run_eval_harness(
                case_dir, resp_filename, report_filename,
                verbose=args.verbose,
            )
        except subprocess.TimeoutExpired:
            summary.error = "Eval harness timed out after 120s"
            summaries.append(summary)
            continue

        if "error" in report:
            summary.error = report["error"]
            summaries.append(summary)
            continue

        summary.score_pct = report.get("score_pct", 0.0)
        summary.passed = report.get("passed", 0)
        summary.failed = report.get("failed", 0)
        summary.skipped = report.get("skipped", 0)
        summary.total = report.get("total_items", 0)
        summary.formula_pass = report.get("formula_pass", 0)
        summary.formula_total = report.get("formula_total", 0)
        summary.extraction_pass = report.get("extraction_pass", 0)
        summary.extraction_total = report.get("extraction_total", 0)
        summary.details = report.get("details", [])

        summaries.append(summary)
        print(
            f"    {model}: {summary.score_pct:.1f}% "
            f"({summary.passed}P / {summary.failed}F / {summary.skipped}S)"
        )

    print()

    # ── Step 4: Comparative analysis ─────────────────────────────────────
    rankings = _rank_models(summaries)
    category_breakdown = _build_category_breakdown(summaries, rubric)
    distractor_analysis = _build_distractor_analysis(summaries, rubric)
    item_grid = _build_item_grid(summaries)

    # ── Step 5: Write outputs ────────────────────────────────────────────
    full_report: dict[str, Any] = {
        "case_id": case_id,
        "models": [s.model for s in summaries],
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dispatch_wall_s": round(dispatch_wall, 2),
        "rankings": rankings,
        "category_breakdown": category_breakdown,
        "distractor_analysis": distractor_analysis,
        "item_grid": item_grid,
        "per_model": {
            s.slug: {
                "model": s.model,
                "score_pct": s.score_pct,
                "passed": s.passed,
                "failed": s.failed,
                "skipped": s.skipped,
                "total": s.total,
                "formula_pass": s.formula_pass,
                "formula_total": s.formula_total,
                "extraction_pass": s.extraction_pass,
                "extraction_total": s.extraction_total,
                "input_tokens": s.input_tokens,
                "output_tokens": s.output_tokens,
                "cost_usd": round(s.cost_usd, 6),
                "wall_ms": round(s.wall_ms, 1),
                "error": s.error,
            }
            for s in summaries
        },
    }

    json_path = case_dir / "evaluation_report.json"
    json_path.write_text(
        json.dumps(full_report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Written: {json_path}")

    md_text = _render_markdown(
        case_id, rankings, category_breakdown,
        distractor_analysis, rubric, summaries,
    )
    md_path = case_dir / "evaluation_report.md"
    md_path.write_text(md_text, encoding="utf-8")
    print(f"Written: {md_path}")

    # ── Final summary to stdout ──────────────────────────────────────────
    print(f"\n{'=' * 60}")
    print(f"CASE {case_id} — {len(summaries)} model(s) evaluated")
    print(f"{'=' * 60}")
    for i, r in enumerate(rankings, 1):
        bar = "█" * int(r["overall_pct"] / 5) + "░" * (20 - int(r["overall_pct"] / 5))
        print(
            f"  #{i}  {r['model']:<40s} "
            f"{bar} {r['overall_pct']:5.1f}%  "
            f"${r['cost_usd']:.4f}  {r['wall_ms']/1000:.1f}s"
        )
    print()


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Run RLVR case evaluation across one or more LLM models.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python scripts/run_case_eval.py \\\n"
            "      --case data/rlvr/factory/case_bs_portfolio_stress \\\n"
            "      --models google/gemini-2.5-pro anthropic/claude-sonnet-4-6\n"
        ),
    )
    p.add_argument(
        "--case", required=True,
        help="Path to case folder (must contain prompt.md, rubric.json, eval_harness.py)",
    )
    p.add_argument(
        "--models", nargs="+", required=True,
        help="One or more model IDs (e.g. google/gemini-2.5-pro)",
    )
    p.add_argument(
        "--temperature", type=float, default=0.0,
        help="Sampling temperature (default: 0.0)",
    )
    p.add_argument(
        "--max-tokens", type=int, default=16384,
        help="Max output tokens (default: 16384)",
    )
    p.add_argument(
        "--system", default=None,
        help="Path to a system prompt file (optional)",
    )
    p.add_argument(
        "--verbose", action="store_true",
        help="Print per-item eval results",
    )
    p.add_argument(
        "--go-url", default="http://127.0.0.1:8788",
        help="Go fan-out service URL (default: http://127.0.0.1:8788)",
    )
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    asyncio.run(_run(args))


if __name__ == "__main__":
    main()
