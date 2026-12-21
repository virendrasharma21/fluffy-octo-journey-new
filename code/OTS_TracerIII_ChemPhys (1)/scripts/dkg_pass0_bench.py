#!/usr/bin/env python3
"""dkg_pass0_bench — A/B benchmark for the two pass-0 similarity backends.

Runs both the rust and faiss backends against the same input and reports:
  - wall-clock time for each backend (median of N runs)
  - tier-A write counts and whether they agree
  - candidate counts and whether they agree
  - cross-domain rejection counts and whether they agree

Used during development to verify the parallel paths stay in sync and to
pick a winner per use case (e.g., faiss for low-latency interactive, rust
for HTTP server in slice 3).

Usage:
  uv run python scripts/dkg_pass0_bench.py --runs 5
  uv run python scripts/dkg_pass0_bench.py --runs 1 --no-rust
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "python"))

from python.tracer_kb.enrichment.pass0 import (
    Pass0Config,
    run_pass0,
    synthetic_extracts_for_fixture,
)


def time_backend(backend: str, dkg: dict, extracts: list, runs: int) -> dict:
    """Run pass 0 with the given backend `runs` times and return timing
    + result stats."""
    cfg = Pass0Config.fixture_preset(backend=backend)
    timings: list[float] = []
    last_result = None
    for i in range(runs):
        t0 = time.perf_counter()
        last_result = run_pass0(dkg, extracts, config=cfg)
        timings.append(time.perf_counter() - t0)
    return {
        "backend": backend,
        "runs": runs,
        "median_ms": statistics.median(timings) * 1000,
        "min_ms": min(timings) * 1000,
        "max_ms": max(timings) * 1000,
        "tier_a_writes": last_result.stats.tier_a_writes,
        "queued_candidates": last_result.stats.queued_candidates,
        "rejected_cross_domain": last_result.stats.rejected_cross_domain,
        "match_pairs": sorted(
            (e["node_id"], e["extract_id"]) for e in last_result.tier_a_log
        ),
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs", type=int, default=5, help="Iterations per backend.")
    p.add_argument("--no-rust", action="store_true", help="Skip the Rust backend.")
    p.add_argument("--no-faiss", action="store_true", help="Skip the faiss backend.")
    p.add_argument(
        "--input",
        type=Path,
        default=REPO_ROOT / "tests" / "fixtures" / "dkg_tiny.json",
        help="DKG JSON path. Defaults to the tiny fixture.",
    )
    args = p.parse_args()

    if args.no_rust and args.no_faiss:
        p.error("--no-rust and --no-faiss together leaves nothing to run")

    print(f"[bench] reading {args.input}")
    with open(args.input) as f:
        dkg = json.load(f)
    extracts = synthetic_extracts_for_fixture()

    print(
        f"[bench] {len(dkg.get('variables', []))} variables + "
        f"{len(dkg.get('equations', []))} equations × {len(extracts)} extracts"
    )
    print(f"[bench] {args.runs} runs per backend\n")

    results = []
    if not args.no_faiss:
        print("[bench] running faiss...")
        results.append(time_backend("faiss", dkg, extracts, args.runs))
    if not args.no_rust:
        print("[bench] running rust (subprocess + Arrow IPC)...")
        results.append(time_backend("rust", dkg, extracts, args.runs))

    print()
    print(
        f"{'backend':<10} {'median_ms':>12} {'min_ms':>12} {'max_ms':>12} "
        f"{'writes':>8} {'cands':>8}"
    )
    print("-" * 70)
    for r in results:
        print(
            f"{r['backend']:<10} {r['median_ms']:>12.2f} {r['min_ms']:>12.2f} "
            f"{r['max_ms']:>12.2f} {r['tier_a_writes']:>8} {r['queued_candidates']:>8}"
        )

    if len(results) == 2:
        a, b = results
        agree = a["match_pairs"] == b["match_pairs"]
        speedup = a["median_ms"] / b["median_ms"] if b["median_ms"] > 0 else float("inf")
        print()
        print(
            f"[bench] match_pair agreement: "
            f"{'YES' if agree else 'NO'} "
            f"({len(a['match_pairs'])} pairs)"
        )
        if not agree:
            only_a = set(a["match_pairs"]) - set(b["match_pairs"])
            only_b = set(b["match_pairs"]) - set(a["match_pairs"])
            print(f"  only-{a['backend']}: {only_a}")
            print(f"  only-{b['backend']}: {only_b}")
        print(
            f"[bench] {a['backend']} median {a['median_ms']:.2f}ms vs "
            f"{b['backend']} median {b['median_ms']:.2f}ms — "
            f"{a['backend']} is {speedup:.2f}× the time of {b['backend']}"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
