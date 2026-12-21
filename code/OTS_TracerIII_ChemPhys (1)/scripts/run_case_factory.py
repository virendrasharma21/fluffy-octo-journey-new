#!/usr/bin/env python3
"""Run the multi-agent RLVR case factory.

Coordinates 7 specialized agents (Architect, Executor, Documentarian,
Examiner, Writer, Auditor, Orchestrator) to produce complete, QA-verified
test cases from seed equations.

Usage:
    # Single case
    python scripts/run_case_factory.py \
        --seed-eq eq:ebit \
        --max-depth 6 --min-steps 10 \
        --noise-level 0.8 \
        --output data/rlvr/factory/case_001.json

    # Battery
    python scripts/run_case_factory.py \
        --seeds eq:ebit eq:net-income eq:bond-price eq:cost-of-equity-capm eq:d1 \
        --max-depth 6 --min-steps 8 \
        --output data/rlvr/factory/battery.json
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-agent RLVR case factory")
    parser.add_argument("--dkg", default="data/graph/dkg_enriched.json")
    parser.add_argument("--seed-eq", help="Single seed equation ID")
    parser.add_argument("--seeds", nargs="*", help="Multiple seed equation IDs for battery")
    parser.add_argument("--max-depth", type=int, default=6)
    parser.add_argument("--min-steps", type=int, default=8)
    parser.add_argument("--noise-level", type=float, default=0.8)
    parser.add_argument("--max-overlap", type=float, default=0.5)
    parser.add_argument("--output", default="data/rlvr/factory/case.json")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

    from python.tracer_kb.rlvr.graph import DKGGraph
    from python.tracer_kb.rlvr.agents import Orchestrator

    print("Loading DKG graph...")
    graph = DKGGraph().load(args.dkg)
    print(f"  {len(graph.equation_ids)} equations, {len(graph.variable_ids)} variables")

    orch = Orchestrator(
        graph=graph,
        noise_level=args.noise_level,
        min_steps=args.min_steps,
        max_depth=args.max_depth,
    )

    seeds = []
    if args.seed_eq:
        seeds = [args.seed_eq]
    elif args.seeds:
        seeds = args.seeds
    else:
        print("ERROR: provide --seed-eq or --seeds", file=sys.stderr)
        return 1

    results = []
    existing_eqs: list[set[str]] = []

    for i, seed_eq in enumerate(seeds, 1):
        print(f"\n{'='*60}")
        print(f"Case {i}/{len(seeds)}: {seed_eq}")
        print(f"{'='*60}")

        result = orch.run(
            seed_eq_id=seed_eq,
            seed=i * 1000 + 1,
            existing_case_eqs=existing_eqs if existing_eqs else None,
        )

        if result.success and result.test_case:
            eq_ids = set(result.test_case.get("slice_bundle", {}).get("eq_ids", []))
            existing_eqs.append(eq_ids)
            n_steps = len(result.test_case.get("canonical", {}).get("ground_truth", {}).get("steps", []))
            n_rubric = len(result.test_case.get("canonical", {}).get("rubric", {}).get("items", []))
            print(f"  PASS: {n_steps} steps | {n_rubric} rubric | ${result.total_cost_usd:.4f}")
        else:
            print(f"  FAIL: {result.rejection_reason}")

        results.append(result)

        for log_line in result.audit_log[-5:]:
            print(f"    {log_line}")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "n_attempted": len(seeds),
        "n_passed": sum(1 for r in results if r.success),
        "n_failed": sum(1 for r in results if not r.success),
        "total_cost_usd": sum(r.total_cost_usd for r in results),
        "cases": [r.test_case for r in results if r.success and r.test_case],
        "rejections": [
            {"seed": seeds[i], "reason": r.rejection_reason}
            for i, r in enumerate(results) if not r.success
        ],
    }

    with open(out_path, "w") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"FACTORY SUMMARY")
    print(f"{'='*60}")
    print(f"  Attempted: {len(seeds)}")
    print(f"  Passed: {payload['n_passed']}")
    print(f"  Failed: {payload['n_failed']}")
    print(f"  Cost: ${payload['total_cost_usd']:.4f}")
    print(f"  Output: {out_path}")

    return 0 if payload["n_passed"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
