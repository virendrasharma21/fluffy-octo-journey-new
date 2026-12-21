#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
dkg_enrich.py — DKG enrichment loop orchestrator (batch-mode, Go-backed)
═══════════════════════════════════════════════════════════════════════════════

WHAT THIS DOES:
    Runs passes 1–8 against the Domain Knowledge Graph (DKG). Each pass
    enriches a specific field family across all variables and equations using
    LLM completions grounded in textbook RAG context.

    OLD PATH (sequential, ~1100s per pass):
        for node in nodes: await llm.complete(node_prompt)

    NEW PATH (true batch, ~10–20s per pass):
        jobs = [build_job(node) for node in nodes]      # O(n) no I/O
        results = await go_client.batch(jobs)            # single HTTP POST
        for r in results: apply_result(r, node)          # O(n) no I/O

    The Go fan-out service (dkg_rag, port 8788) handles:
        - Goroutine pool (default 100 workers)
        - Token-bucket rate limiting per provider
        - Atomic cost ledger
        - NDJSON job log (data/graph/dkg_rag_service.ndjson)

ARCHITECTURE:
    Python enrichment (this script)
      → data/graph/dkg_enriched.staging.json   (atomic rename)
      → Rust dkg_snapshot.rs                   (file watcher)
      → Go dkg_server                          (WebSocket push)
      → TypeScript viewer                      (live reload)

SERVICES REQUIRED:
    Go fan-out (port 8788):
        cd go && go run ./tracer_kb/cmd/dkg_rag \
            --workers 100 \
            --rpm-llm 300 \
            --budget-usd 10000 \
            --port 8788

    Retriever sidecar (port 8790) — optional, enables RAG grounding:
        uv run python scripts/retriever_sidecar.py --port 8790

USAGE:
    uv run python scripts/dkg_enrich.py --passes all --verbose
    uv run python scripts/dkg_enrich.py --passes 2,4 --limit 50
    uv run python scripts/dkg_enrich.py --passes 1 --domain derivatives
    uv run python scripts/dkg_enrich.py --reset-checkpoints 2,4
    uv run python scripts/dkg_enrich.py --passes all --no-rag    # skip RAG, LLM-only

OPTIONS:
    --passes         Comma-separated pass numbers (1–8) or 'all'. Default: all.
    --limit          Max nodes per pass (for smoke tests). Default: unlimited.
    --domain         Only process nodes in this domain slug (e.g. 'derivatives').
    --input          DKG JSON path. Default: data/graph/dkg_enriched.json.
    --output         Staging output path. Default: data/graph/dkg_enriched.staging.json.
    --config         Budget TOML path. Default: config/enrichment_budget.toml.
    --sidecar-url    Retriever sidecar URL. Default: http://127.0.0.1:8790.
    --go-url         Go fan-out service URL. Default: http://127.0.0.1:8788.
    --no-rag         Skip RAG retrieval entirely (LLM-only mode, faster for smoke tests).
    --reset-checkpoints  Clear checkpoints for these passes (comma-separated), then exit.
    --dry-run        Build batch but do not POST to Go service or write files.
    --verbose, -v    Print per-batch progress and timing.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "python"))

from python.tracer_kb.enrichment.audit_log import AuditLog
from python.tracer_kb.enrichment.budget import BudgetEnforcer, BudgetExceededError
from python.tracer_kb.enrichment.checkpoint import CheckpointStore
from python.tracer_kb.enrichment.go_llm_client import GoLlmClient, GoLlmServiceError
from python.tracer_kb.enrichment.rag_client import RagClient
from python.tracer_kb.enrichment.passes import PassStats
from python.tracer_kb.pipeline.staging import write_staging, read_current

if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomllib  # type: ignore[no-redef]
    except ImportError:
        import tomli as tomllib  # type: ignore[no-redef]

DEFAULT_MAIN = REPO_ROOT / "data" / "graph" / "dkg_enriched.json"
DEFAULT_STAGING = REPO_ROOT / "data" / "graph" / "dkg_enriched.staging.json"
DEFAULT_CONFIG = REPO_ROOT / "config" / "enrichment_budget.toml"
DEFAULT_CHECKPOINT_DIR = REPO_ROOT / "data" / "graph" / "enrichment_checkpoint"
DEFAULT_LOG_DIR = REPO_ROOT / "data" / "graph" / "enrichment_log"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _load_pass_cfg(toml_cfg: dict[str, Any], pass_key: str) -> dict[str, Any]:
    """Merge global model defaults with pass-specific overrides."""
    models_cfg = toml_cfg.get("models", {})
    base = {
        "model": models_cfg.get("extraction_model", "google/gemini-2.5-flash"),
        "temperature": models_cfg.get("extraction_temperature", 0.0),
        "max_tokens": models_cfg.get("extraction_max_tokens", 2048),
        "rag_top_k": toml_cfg.get("rag", {}).get("top_k", 10),
    }
    overrides = toml_cfg.get("pass_overrides", {}).get(pass_key, {})
    base.update(overrides)
    return base


def _filter_dkg_by_domain(dkg: dict[str, Any], domain_slug: str) -> dict[str, Any]:
    """Return a shallow copy of DKG with nodes filtered to the given domain."""
    domain_id = f"dom:{domain_slug}"

    def matches(node: dict[str, Any]) -> bool:
        for d in node.get("domain", []) or []:
            if d == domain_id or d.endswith(f":{domain_slug}"):
                return True
        return False

    return {
        **dkg,
        "variables": [v for v in (dkg.get("variables", []) or []) if matches(v)],
        "equations": [e for e in (dkg.get("equations", []) or []) if matches(e)],
        "models": [m for m in (dkg.get("models", []) or []) if matches(m)],
    }


async def _check_go_service(go_client: GoLlmClient, verbose: bool) -> None:
    """Verify the Go fan-out service is reachable. Raises on failure."""
    ok = await go_client.health()
    if not ok:
        raise GoLlmServiceError(
            f"Go fan-out service not reachable at {go_client.go_url}\n"
            "Start it with:\n"
            "  cd go && go run ./tracer_kb/cmd/dkg_rag \\\n"
            "      --workers 100 --rpm-llm 300 --budget-usd 10000"
        )
    if verbose:
        print(f"[dkg_enrich] Go fan-out healthy at {go_client.go_url}", file=sys.stderr)


async def _check_sidecar(rag: RagClient, verbose: bool, no_rag: bool) -> bool:
    if no_rag:
        if verbose:
            print("[dkg_enrich] --no-rag: skipping sidecar check", file=sys.stderr)
        return False
    ok = await rag.health()
    if not ok:
        print(
            f"[dkg_enrich] WARNING: retriever sidecar not reachable at {rag.base_url}. "
            "RAG context will be empty.\n"
            "  Start with: uv run python scripts/retriever_sidecar.py --port 8790",
            file=sys.stderr,
        )
    elif verbose:
        print(f"[dkg_enrich] RAG sidecar healthy at {rag.base_url}", file=sys.stderr)
    return ok


def _print_stats(pass_stats: PassStats, wall_sec: float) -> None:
    d = pass_stats.to_dict()
    print(
        f"\n[pass {d['pass']}] done in {wall_sec:.1f}s | "
        f"processed={d['nodes_processed']} "
        f"written={d['nodes_written']} "
        f"skipped={d['nodes_skipped']} "
        f"errored={d['nodes_errored']} | "
        f"cost=${d['total_cost_usd']:.4f} | "
        f"tokens={d['total_input_tokens']}in+{d['total_output_tokens']}out",
        file=sys.stderr,
    )
    if d["warnings"]:
        for w in d["warnings"][:5]:
            print(f"  WARNING: {w}", file=sys.stderr)


async def main_async(args: argparse.Namespace) -> int:
    # ── Load config ────────────────────────────────────────────────────────
    cfg_path: Path = args.config
    if not cfg_path.exists():
        print(f"config not found: {cfg_path}", file=sys.stderr)
        return 1
    with open(cfg_path, "rb") as f:
        toml_cfg = tomllib.load(f)

    # ── Handle --reset-checkpoints ─────────────────────────────────────────
    if args.reset_checkpoints:
        checkpoint = CheckpointStore(DEFAULT_CHECKPOINT_DIR)
        for pass_num_str in args.reset_checkpoints.split(","):
            try:
                pass_num = int(pass_num_str.strip())
                cleared = checkpoint.clear_pass(f"pass_{pass_num}")
                print(f"Cleared {cleared} checkpoints for pass {pass_num}")
            except ValueError:
                print(f"Invalid pass number: {pass_num_str!r}", file=sys.stderr)
        return 0

    # ── Determine passes ───────────────────────────────────────────────────
    if args.passes == "all":
        passes_to_run = list(range(1, 9))   # 1–8; pass 0 has its own CLI
    else:
        try:
            passes_to_run = [int(p.strip()) for p in args.passes.split(",")]
        except ValueError:
            print(f"Invalid --passes value: {args.passes!r}", file=sys.stderr)
            return 1

    # Pass 0 is run via dkg_pass0.py
    if 0 in passes_to_run:
        print(
            "[dkg_enrich] Pass 0 is run via scripts/dkg_pass0.py --production. "
            "Skipping pass 0 here.",
            file=sys.stderr,
        )
        passes_to_run = [p for p in passes_to_run if p != 0]

    if not passes_to_run:
        print("[dkg_enrich] No passes to run.", file=sys.stderr)
        return 0

    # ── Load DKG ───────────────────────────────────────────────────────────
    input_path: Path = args.input
    staging_path: Path = args.output
    if not input_path.exists():
        print(f"input not found: {input_path}", file=sys.stderr)
        return 1

    dkg, source = read_current(input_path, staging_path)
    if args.verbose:
        print(
            f"[dkg_enrich] loaded DKG from {source}: "
            f"{len(dkg.get('variables', []))} vars, "
            f"{len(dkg.get('equations', []))} eqs",
            file=sys.stderr,
        )

    if args.domain:
        original_counts = (len(dkg.get("variables", [])), len(dkg.get("equations", [])))
        dkg = _filter_dkg_by_domain(dkg, args.domain)
        if args.verbose:
            print(
                f"[dkg_enrich] domain filter '{args.domain}': "
                f"{len(dkg.get('variables', []))}/{original_counts[0]} vars, "
                f"{len(dkg.get('equations', []))}/{original_counts[1]} eqs",
                file=sys.stderr,
            )

    # ── Initialise shared services ─────────────────────────────────────────
    budget = BudgetEnforcer.from_toml(cfg_path)
    checkpoint = CheckpointStore(DEFAULT_CHECKPOINT_DIR)
    rag = RagClient(base_url=args.sidecar_url)
    go_client = GoLlmClient(go_url=args.go_url)

    if not args.dry_run:
        await _check_go_service(go_client, args.verbose)

    await _check_sidecar(rag, args.verbose, no_rag=args.no_rag)

    # ── Import pass modules ─────────────────────────────────────────────────
    from tracer_kb.enrichment.passes import pass1_variable_reclassify as p1
    from tracer_kb.enrichment.passes import pass2_variable_narrative as p2
    from tracer_kb.enrichment.passes import pass3_confusable_edges as p3
    from tracer_kb.enrichment.passes import pass4_equation_narrative as p4
    from tracer_kb.enrichment.passes import pass5_equation_constraints as p5
    from tracer_kb.enrichment.passes import pass6_dimensional_chain as p6
    from tracer_kb.enrichment.passes import pass7_canonical_scenarios as p7
    from tracer_kb.enrichment.passes import pass8_clusters_bridges as p8

    pass_modules = {
        1: (p1, "pass_1_variable_reclassify"),
        2: (p2, "pass_2_variable_narrative"),
        3: (p3, "pass_3_confusable_edges"),
        4: (p4, "pass_4_equation_narrative"),
        5: (p5, "pass_5_equation_constraints"),
        6: (p6, "pass_6_dimensional_chain"),
        7: (p7, "pass_7_canonical_scenarios"),
        8: (p8, "pass_8_clusters_bridges"),
    }

    all_stats: list[PassStats] = []
    total_cost = 0.0

    # ── Run passes ─────────────────────────────────────────────────────────
    for pass_num in passes_to_run:
        if pass_num not in pass_modules:
            print(f"[dkg_enrich] Unknown pass {pass_num}, skipping", file=sys.stderr)
            continue

        module, cfg_key = pass_modules[pass_num]
        pass_cfg = _load_pass_cfg(toml_cfg, cfg_key)

        audit_cfg = toml_cfg.get("audit_log", {})
        audit = AuditLog(
            pass_num,
            DEFAULT_LOG_DIR,
            include_full_prompt=audit_cfg.get("include_full_prompt", True),
            include_full_response=audit_cfg.get("include_full_response", True),
            include_rag_full_text=audit_cfg.get("include_rag_full_text", True),
        )

        budget.reset_pass()

        print(
            f"\n[dkg_enrich] === Pass {pass_num}: {cfg_key} ===",
            file=sys.stderr,
        )
        print(
            f"  model={pass_cfg.get('model')} "
            f"temp={pass_cfg.get('temperature')} "
            f"max_tokens={pass_cfg.get('max_tokens')} "
            f"rag_top_k={pass_cfg.get('rag_top_k')}",
            file=sys.stderr,
        )

        if args.dry_run:
            n_vars = len(dkg.get("variables", []))
            n_eqs = len(dkg.get("equations", []))
            print(
                f"  [dry-run] would process up to "
                f"{args.limit or max(n_vars, n_eqs)} nodes "
                f"from {n_vars} vars / {n_eqs} eqs",
                file=sys.stderr,
            )
            audit.close()
            continue

        t0 = time.perf_counter()
        try:
            # All passes now accept go_client as the primary LLM interface.
            # The `llm` kwarg is kept for backward compatibility with passes
            # that haven't been batch-refactored yet; go_client takes priority.
            kwargs: dict[str, Any] = dict(
                dkg=dkg,
                rag=rag if not args.no_rag else None,
                llm=go_client,          # passes that use old LlmClient API
                go_client=go_client,    # passes that use new batch API
                budget=budget,
                audit=audit,
                checkpoint=checkpoint,
                cfg=pass_cfg,
                verbose=args.verbose,
                limit=args.limit,
                concurrency=100,        # Go service owns real concurrency
            )
            stats = await module.run(**kwargs)
        except BudgetExceededError as exc:
            print(f"\n[dkg_enrich] BUDGET EXCEEDED: {exc}", file=sys.stderr)
            if not args.dry_run:
                staging_path.parent.mkdir(parents=True, exist_ok=True)
                write_staging(dkg, staging_path)
                print(f"[dkg_enrich] wrote checkpoint staging to {staging_path}", file=sys.stderr)
            audit.close()
            return 2
        except GoLlmServiceError as exc:
            print(f"\n[dkg_enrich] GO SERVICE ERROR: {exc}", file=sys.stderr)
            audit.close()
            return 3
        finally:
            audit.close()

        wall_sec = time.perf_counter() - t0
        _print_stats(stats, wall_sec)
        all_stats.append(stats)
        total_cost += stats.total_cost_usd

        # Write staging after every pass (atomic rename — safe on crash)
        staging_path.parent.mkdir(parents=True, exist_ok=True)
        write_staging(dkg, staging_path)
        if args.verbose:
            print(f"[dkg_enrich] wrote staging after pass {pass_num}", file=sys.stderr)

    # ── Final summary ──────────────────────────────────────────────────────
    print(
        f"\n[dkg_enrich] All passes complete. "
        f"Total cost: ${total_cost:.4f} | "
        f"Session: ${budget.session_spent:.4f} / ${budget.per_session_usd:.2f} cap",
        file=sys.stderr,
    )

    if not args.dry_run:
        write_staging(dkg, staging_path)
        print(f"[dkg_enrich] final staging written to {staging_path}", file=sys.stderr)

    summary_path = DEFAULT_LOG_DIR / f"session_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')}.json"
    DEFAULT_LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(summary_path, "w") as f:
        json.dump(
            {
                "passes_run": passes_to_run,
                "total_cost_usd": round(total_cost, 6),
                "budget_stats": budget.stats(),
                "per_pass_stats": [s.to_dict() for s in all_stats],
                "completed_at": _now_iso(),
            },
            f,
            indent=2,
        )
    if args.verbose:
        print(f"[dkg_enrich] session summary: {summary_path}", file=sys.stderr)

    return 0


def main() -> int:
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--passes", default="all",
                   help="Passes to run: 'all' or comma-separated list like '2,4,6'")
    p.add_argument("--limit", type=int, default=None,
                   help="Max nodes per pass (smoke test)")
    p.add_argument("--domain", default=None,
                   help="Only process nodes in this domain slug")
    p.add_argument("--input", type=Path, default=DEFAULT_MAIN,
                   help="DKG input JSON")
    p.add_argument("--output", type=Path, default=DEFAULT_STAGING,
                   help="Staging output JSON")
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG,
                   help="Budget TOML config")
    p.add_argument("--sidecar-url", default="http://127.0.0.1:8790",
                   help="Retriever sidecar URL")
    p.add_argument("--go-url", default="http://127.0.0.1:8788",
                   help="Go fan-out service URL")
    p.add_argument("--no-rag", action="store_true",
                   help="Skip RAG retrieval entirely (LLM-only mode)")
    p.add_argument("--reset-checkpoints", default=None,
                   help="Clear checkpoints for these passes and exit")
    p.add_argument("--dry-run", action="store_true",
                   help="Build batch but do not POST to Go service or write files")
    p.add_argument("--verbose", "-v", action="store_true")
    args = p.parse_args()
    return asyncio.run(main_async(args))


if __name__ == "__main__":
    sys.exit(main())
