#!/usr/bin/env python3
"""Run cross-language verification and graph invariant checks on RLVR cases.

Executes each equation in both Python and Julia (when available),
runs DKG graph invariants, validates the constraint graph, and
produces a verification report.

Usage:
    python scripts/verify_cases.py \
        --cases data/rlvr/god_tier_5_enriched.json \
        --dkg data/graph/dkg_enriched.json \
        --output data/rlvr/verification_report.json
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="data/rlvr/god_tier_5_enriched.json")
    parser.add_argument("--dkg", default="data/graph/dkg_enriched.json")
    parser.add_argument("--output", default="data/rlvr/verification_report.json")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

    from python.tracer_kb.rlvr.cross_validate import (
        generate_verification_report,
        verify_graph_invariants,
    )
    from python.tracer_kb.rlvr.graph import DKGGraph

    print("Loading DKG graph...")
    graph = DKGGraph().load(args.dkg)
    print(f"  {len(graph.equation_ids)} equations, {len(graph.variable_ids)} variables")

    print("\nLoading cases...")
    with open(args.cases) as f:
        data = json.load(f)
    cases = data.get("cases", [])
    print(f"  {len(cases)} cases loaded")

    print("\n" + "=" * 70)
    print("RUNNING VERIFICATION")
    print("=" * 70)

    report = generate_verification_report(cases, graph, args.dkg)

    # Print summary
    summary = report["summary"]
    print(f"\n{'=' * 70}")
    print("VERIFICATION SUMMARY")
    print(f"{'=' * 70}")
    print(f"  Julia available: {summary['julia_available']}")
    print(f"  Steps checked:   {summary['total_steps_checked']}")
    print(f"  Verified (agree): {summary['total_verified']}")
    print(f"  Failed (disagree): {summary['total_failed']}")
    print(f"  Agreement rate:  {summary['agreement_rate'] * 100:.1f}%")
    print(f"  All pass:        {summary['all_cases_pass']}")

    # Print graph invariants
    inv = report["graph_invariants"]
    print(f"\n{'=' * 70}")
    print("GRAPH INVARIANTS")
    print(f"{'=' * 70}")
    print(f"  Variables: {inv.get('n_variables', '?')}")
    print(f"  Equations: {inv.get('n_equations', '?')}")

    checks = inv.get("structural_checks", {})
    for name, check in sorted(checks.items()):
        status = "PASS" if check.get("passed") else "FAIL"
        detail = {k: v for k, v in check.items() if k != "passed" and k != "node_types"}
        detail_str = " | ".join(f"{k}={v}" for k, v in detail.items()) if detail else ""
        print(f"  [{status}] {name:40s} {detail_str}")

    # Print per-case results
    print(f"\n{'=' * 70}")
    print("PER-CASE RESULTS")
    print(f"{'=' * 70}")
    for cv in report["case_verifications"]:
        status = "PASS" if cv["all_agree"] else "WARN"
        print(f"  [{status}] {cv['case_id']}: {cv['n_verified']}/{cv['n_verified'] + cv['n_failed']} steps verified")
        for step in cv["steps"]:
            if not step["agreement"]:
                print(f"       MISMATCH: {step['func_name']} py={step['python_output']} julia={step['julia_output']} err={step.get('julia_error', '')[:50]}")

    # Write report
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\nWrote verification report to {out_path} ({out_path.stat().st_size:,} bytes)")

    return 0 if summary["all_cases_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
