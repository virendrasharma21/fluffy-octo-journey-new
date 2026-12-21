#!/usr/bin/env python3
"""Populate cross_validation.test_vectors, canonical_scenarios, and reasoning_trace
for all executable equations in the DKG.

Uses the RLVR pipeline's executor and fabricator to generate real test vectors
by running equations with diverse inputs, then builds canonical scenarios
and reasoning traces from the results.

Usage:
    python scripts/enrich_test_vectors.py [--dkg data/graph/dkg_enriched.json]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dkg", default="data/graph/dkg_enriched.json")
    parser.add_argument("--vectors-per-eq", type=int, default=3)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
    from python.tracer_kb.rlvr.graph import DKGGraph
    from python.tracer_kb.rlvr.executor import DKGExecutor
    from python.tracer_kb.rlvr.fabricator import RangeFabricator
    from python.tracer_kb.rlvr.slicer import SingleEquationStrategy, ChainStrategy
    from python.tracer_kb.rlvr.world import DKGWorldSampler
    from python.tracer_kb.rlvr.ground_truth import compute_ground_truth

    dkg_path = Path(args.dkg)
    with open(dkg_path) as f:
        dkg = json.load(f)

    g = DKGGraph().load(str(dkg_path))
    exc = DKGExecutor()
    fab = RangeFabricator()
    world_sampler = DKGWorldSampler()
    single = SingleEquationStrategy()
    chain = ChainStrategy()

    eq_index: dict[str, int] = {}
    for i, eq in enumerate(dkg["equations"]):
        eq_index[eq["node_id"]] = i

    n_tv = 0
    n_cs = 0
    n_rt = 0
    n_skip = 0
    n_fail = 0

    total = len(dkg["equations"])
    print(f"Enriching {total} equations with test vectors, scenarios, and reasoning traces...")

    for idx, eq in enumerate(dkg["equations"]):
        eq_id = eq["node_id"]
        impl = (eq.get("implementations") or {}).get("python") or {}
        code = impl.get("code", "")
        if not code or "def " not in code:
            n_skip += 1
            continue

        input_vars = eq.get("input_variables", [])
        if not input_vars:
            n_skip += 1
            continue

        param_keys = [iv.get("param_key", "") for iv in input_vars if iv.get("param_key")]
        if not param_keys:
            n_skip += 1
            continue

        # --- 1. Test Vectors ---
        test_vectors = _generate_test_vectors(
            eq_id, eq, g, exc, fab, single, world_sampler,
            n=args.vectors_per_eq, param_keys=param_keys,
        )

        if test_vectors:
            if "cross_validation" not in eq or eq["cross_validation"] is None:
                eq["cross_validation"] = {}
            eq["cross_validation"]["test_vectors"] = test_vectors
            eq["cross_validation"]["all_implementations_agree"] = None
            eq["cross_validation"]["max_discrepancy"] = None
            eq["cross_validation"]["symbolic_verified"] = False
            n_tv += len(test_vectors)

        # --- 2. Reasoning Trace ---
        trace = _generate_reasoning_trace(eq_id, eq, param_keys)
        if trace:
            eq["reasoning_trace"] = trace
            n_rt += 1

        # --- 3. Canonical Scenarios ---
        scenarios = _generate_canonical_scenarios(
            eq_id, eq, test_vectors, param_keys, g,
        )
        if scenarios:
            eq["canonical_scenarios"] = scenarios
            n_cs += len(scenarios)

        if (idx + 1) % 100 == 0:
            print(f"  [{idx+1}/{total}] tv={n_tv} cs={n_cs} rt={n_rt} skip={n_skip}")

    print(f"\nDone: {n_tv} test vectors, {n_cs} scenarios, {n_rt} reasoning traces")
    print(f"  Skipped: {n_skip}, Failed: {n_fail}")

    if args.dry_run:
        print("DRY RUN — not writing to disk")
        return 0

    staging = dkg_path.with_suffix(".staging.json")
    print(f"Writing to {staging}...")
    with open(staging, "w") as f:
        json.dump(dkg, f, indent=2, ensure_ascii=False)

    backup = dkg_path.with_suffix(".bak.json")
    if dkg_path.exists():
        import shutil
        shutil.copy2(dkg_path, backup)
        print(f"Backup: {backup}")

    import os
    os.replace(staging, dkg_path)
    print(f"Promoted to {dkg_path}")

    _print_sample(dkg)
    return 0


def _generate_test_vectors(
    eq_id: str,
    eq: dict,
    g: object,
    exc: object,
    fab: object,
    single: object,
    world_sampler: object,
    n: int,
    param_keys: list[str],
) -> list[dict]:
    vectors: list[dict] = []
    for seed in range(n):
        try:
            world = world_sampler.sample(g, seed=seed * 1000 + hash(eq_id) % 10000)
            slc = single.select(g, world, None, eq_id=eq_id)
            inputs = fab.fabricate(slc, g, world)

            fn = exc.compile_equation(eq)
            eq_inputs = {pk: inputs.values[pk] for pk in param_keys if pk in inputs.values}
            if len(eq_inputs) < len(param_keys):
                continue

            result = exc.execute(fn, eq_inputs)
            if result is None or math.isnan(result) or math.isinf(result):
                continue

            desc_parts = []
            if seed == 0:
                desc_parts.append("base case with typical values")
            elif seed == 1:
                desc_parts.append("variation with different seed")
            else:
                desc_parts.append(f"variation {seed}")

            vectors.append({
                "inputs": {k: round(v, 8) for k, v in eq_inputs.items()},
                "expected_output": round(result, 8),
                "description": ", ".join(desc_parts),
            })
        except Exception:
            continue

    return vectors


def _generate_reasoning_trace(
    eq_id: str,
    eq: dict,
    param_keys: list[str],
) -> list[dict]:
    trace: list[dict] = []
    func_name = eq.get("func_name", eq_id.split(":")[-1])
    human_name = eq.get("human_name", func_name.replace("_", " ").title())
    formula = eq.get("formula", "")
    input_vars = eq.get("input_variables", [])
    output_var = eq.get("output_variable") or {}

    # Step 1: Identify inputs
    input_names = [iv.get("param_name", iv.get("param_key", "?")) for iv in input_vars]
    trace.append({
        "step_id": f"rs:{func_name}:01",
        "step_type": "precondition",
        "description": f"Identify required inputs: {', '.join(input_names)}.",
        "action": "gather_inputs",
        "variable_refs": [iv.get("variable_id", "") for iv in input_vars],
        "fan_out": [],
    })

    # Step 2: Check constraints
    constraints = eq.get("implicit_constraints", [])
    if constraints:
        constraint_descs = [c.get("constraint", "")[:80] for c in constraints[:3] if c.get("constraint")]
        trace.append({
            "step_id": f"rs:{func_name}:02",
            "step_type": "applicability_check",
            "description": f"Verify constraints: {'; '.join(constraint_descs)}.",
            "action": "check_constraints",
            "variable_refs": [],
            "fan_out": [],
        })

    # Step 3: Compute
    if formula:
        trace.append({
            "step_id": f"rs:{func_name}:03",
            "step_type": "computation",
            "description": f"Apply formula: {formula[:120]}.",
            "action": "compute",
            "variable_refs": [output_var.get("variable_id", "")],
            "fan_out": [],
        })
    else:
        trace.append({
            "step_id": f"rs:{func_name}:03",
            "step_type": "computation",
            "description": f"Compute {human_name} from inputs.",
            "action": "compute",
            "variable_refs": [output_var.get("variable_id", "")],
            "fan_out": [],
        })

    # Step 4: Validate result
    edge_cases = eq.get("edge_cases", [])
    if edge_cases:
        ec_desc = edge_cases[0].get("condition_natural", "boundary condition")[:80]
        trace.append({
            "step_id": f"rs:{func_name}:04",
            "step_type": "validation",
            "description": f"Validate result against edge cases, e.g.: {ec_desc}.",
            "action": "validate",
            "variable_refs": [],
            "fan_out": [],
        })

    # Step 5: Output
    out_desc = output_var.get("description", human_name)
    trace.append({
        "step_id": f"rs:{func_name}:05",
        "step_type": "decision",
        "description": f"Return result: {out_desc[:100]}.",
        "action": "return",
        "variable_refs": [output_var.get("variable_id", "")],
        "fan_out": [],
    })

    return trace


def _generate_canonical_scenarios(
    eq_id: str,
    eq: dict,
    test_vectors: list[dict],
    param_keys: list[str],
    g: object,
) -> list[dict]:
    if not test_vectors:
        return []

    scenarios: list[dict] = []
    func_name = eq.get("func_name", eq_id.split(":")[-1])
    human_name = eq.get("human_name", func_name.replace("_", " ").title())
    formula = eq.get("formula", "")
    domains = eq.get("domain", [])
    difficulty = eq.get("difficulty_tier") or 3
    cats = [c.get("category", "") for c in eq.get("category_assignments", [])]

    for i, tv in enumerate(test_vectors[:2]):
        inputs = tv["inputs"]
        output = tv["expected_output"]

        input_desc = ", ".join(f"{k} = {v}" for k, v in inputs.items())
        narrative = (
            f"Given {input_desc}, compute the {human_name}. "
            f"{formula[:120] + '.' if formula else ''} "
            f"Domain: {', '.join(domains[:2]) if domains else 'general finance'}."
        )

        steps = [
            f"Identify inputs: {input_desc}",
        ]
        constraints = eq.get("implicit_constraints", [])
        if constraints:
            steps.append(f"Check constraint: {constraints[0].get('constraint', '')[:80]}")
        steps.append(f"Apply {human_name} formula")
        steps.append(f"Result = {output}")

        scenarios.append({
            "scenario_id": f"cs:{func_name}:{i+1:02d}",
            "narrative": narrative,
            "inputs": inputs,
            "reasoning_steps": steps,
            "output": output,
            "source_citation": None,
            "difficulty": difficulty,
            "capability_tags": cats[:3],
            "provenance": None,
        })

    return scenarios


def _print_sample(dkg: dict) -> None:
    print("\n--- Sample enriched equation ---")
    for eq in dkg["equations"]:
        tvs = (eq.get("cross_validation") or {}).get("test_vectors", [])
        if tvs:
            print(f"  {eq['node_id']} ({eq.get('human_name', '')})")
            print(f"    test_vectors: {len(tvs)}")
            for tv in tvs[:2]:
                print(f"      inputs: {tv['inputs']}")
                print(f"      expected: {tv['expected_output']}")
                print(f"      desc: {tv['description']}")
            rt = eq.get("reasoning_trace", [])
            print(f"    reasoning_trace: {len(rt)} steps")
            for r in rt[:2]:
                print(f"      [{r['step_type']}] {r['description'][:80]}")
            cs = eq.get("canonical_scenarios", [])
            print(f"    canonical_scenarios: {len(cs)}")
            if cs:
                print(f"      {cs[0]['narrative'][:120]}")
            break


if __name__ == "__main__":
    raise SystemExit(main())
