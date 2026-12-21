#!/usr/bin/env python3
"""Generate RLVR test cases from the DKG.

Usage:
    uv run python scripts/generate_cases.py \
        --dkg data/graph/dkg_enriched.json \
        --strategy chain \
        --n-cases 5 \
        --exhibits template \
        --noise-level 0.6 \
        --output data/rlvr/god_tier_cases.json
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate RLVR test cases from the DKG")
    parser.add_argument("--dkg", default="data/graph/dkg_enriched.json", help="Path to dkg_enriched.json")
    parser.add_argument("--strategy", default="chain", choices=["single", "chain", "scored"])
    parser.add_argument("--n-cases", type=int, default=5)
    parser.add_argument("--exhibits", default="template", choices=["template", "none"])
    parser.add_argument("--noise-level", type=float, default=0.5)
    parser.add_argument("--seed-equations", nargs="*", help="Specific equation IDs to use as chain seeds")
    parser.add_argument("--output", default="data/rlvr/cases.json")
    parser.add_argument("--format", default="full", choices=["full", "sft"])
    parser.add_argument("--constraint-graph", action="store_true",
                        help="Use constraint graph + procedure executor instead of raw DKG")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
    from python.tracer_kb.rlvr import Pipeline

    pipe = Pipeline(
        dkg_path=args.dkg,
        strategy=args.strategy,
        exhibits=args.exhibits,
        noise_level=args.noise_level,
        use_constraint_graph=args.constraint_graph,
    )

    if args.seed_equations:
        seeds = [(i * 100 + 1, eq_id) for i, eq_id in enumerate(args.seed_equations)]
        cases = pipe.generate_battery(seeds=seeds)
    else:
        cases = pipe.generate_battery(n=args.n_cases)

    # Filter to cases with at least 2 clean GT steps
    clean = []
    for c in cases:
        ok = sum(
            1 for s in c.canonical.ground_truth.steps
            if s.status == "ok" and s.output is not None and s.output == s.output
        )
        if ok >= 2:
            clean.append(c)

    if not clean:
        print("ERROR: No cases with >= 2 clean GT steps produced.", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if args.format == "sft":
        records = []
        for c in clean:
            ideal_response = _build_ideal_response(c)
            records.append({
                "case_id": c.case_id,
                "prompt": c.observed.prompt,
                "response": ideal_response,
                "domain": c.domain,
                "difficulty": c.difficulty,
                "n_steps": len(c.canonical.ground_truth.steps),
                "n_rubric_items": len(c.canonical.rubric.items),
            })
        with open(out_path, "w") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    else:
        payload = {
            "generated_at": cases[0].world.timestamp if cases else "",
            "n_cases": len(clean),
            "cases": [c.model_dump(mode="json") for c in clean],
        }
        with open(out_path, "w") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"Wrote {len(clean)} cases to {out_path}")
    for i, c in enumerate(clean, 1):
        ok = sum(
            1 for s in c.canonical.ground_truth.steps
            if s.status == "ok" and s.output is not None and s.output == s.output
        )
        print(
            f"  [{i}] {c.case_id} | {ok} steps | "
            f"{len(c.canonical.rubric.items)} rubric | "
            f"{len(c.observed.exhibits)} exhibits | "
            f"{c.domain[:60]}"
        )
    return 0


def _build_ideal_response(case) -> str:
    parts = []
    for i, step in enumerate(case.canonical.ground_truth.steps, 1):
        if step.status != "ok" or step.output is None:
            continue
        parts.append(f"**Step {i}: {step.func_name.replace('_', ' ').title()}**")
        parts.append(f"Inputs: {', '.join(f'{k} = {v}' for k, v in sorted(step.inputs_used.items()))}")
        parts.append(f"Result: {step.output:.6f}")
        parts.append("")
    return "\n".join(parts)


if __name__ == "__main__":
    raise SystemExit(main())
