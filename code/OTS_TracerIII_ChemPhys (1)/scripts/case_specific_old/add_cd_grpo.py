"""Add the CD-GRPO feedback object as a new top-level key to full_evaluation_package.json.

Does NOT supersede any existing sections — adds cd_grpo alongside the existing
cascade_graph, training_signals, difficulty, and scoring_methodology.
"""
from __future__ import annotations

import json
from pathlib import Path

CASE_DIR = Path(__file__).resolve().parent.parent / "data" / "rlvr" / "factory" / "case_portfolio_risk_credit_chain"
PKG_PATH = CASE_DIR / "full_evaluation_package.json"
GRPO_PATH = CASE_DIR / "cd_grpo_feedback.json"


def main() -> None:
    pkg = json.loads(PKG_PATH.read_text())
    cd_grpo = json.loads(GRPO_PATH.read_text())

    keys = list(pkg.keys())
    ordered: dict = {}
    for k in keys:
        ordered[k] = pkg[k]
        if k == "training_signals":
            ordered["cd_grpo"] = cd_grpo

    if "cd_grpo" not in ordered:
        ordered["cd_grpo"] = cd_grpo

    ordered["meta"]["schema_version"] = "3.2"
    ordered["meta"]["schema_note"] = (
        "v3.2: Added cd_grpo section — full Constraint-Driven GRPO feedback object with "
        "difficulty_vector, constraint_graph (5 edges, 5 consistency constraints), "
        "reward_decomposition (7 heads), stressor_analysis (5 types), "
        "rewrite_directives (D1-D5), and grpo_reward_vector (composite=0.761)."
    )

    if "schema_review" in ordered:
        ordered["schema_review"]["gaps_addressed_in_v3_2"] = {
            "cd_grpo_feedback": (
                "Complete CD-GRPO feedback object added as cd_grpo top-level key. "
                "Contains the TRACER framework's constraint-driven reward decomposition, "
                "stressor analysis, rewrite directives, and composite reward vector. "
                "This is the training signal layer — the bridge from evaluation to GRPO training."
            )
        }
        if "remaining_gaps" in ordered["schema_review"]:
            ordered["schema_review"]["remaining_gaps"] = [
                g for g in ordered["schema_review"]["remaining_gaps"]
                if "GRPO" not in g and "cascade discount" not in g
            ] + [
                "CD-GRPO rewrite directives are specifications, not executed rewrites — golden rewritten response not yet generated",
                "Composite reward head weights (0.30/0.20/0.20/0.10/0.10/0.05/0.05) are manually assigned, not calibrated from training signal variance",
            ]

    PKG_PATH.write_text(json.dumps(ordered, indent=2, ensure_ascii=False))

    print(f"cd_grpo section added to {PKG_PATH.name}")
    print(f"Schema version: {ordered['meta']['schema_version']}")
    print(f"Top-level keys:")
    for i, k in enumerate(ordered.keys()):
        marker = " <-- NEW" if k == "cd_grpo" else ""
        print(f"  {i:>2}: {k}{marker}")
    print(f"\ncd_grpo sub-keys: {list(cd_grpo.keys())}")
    print(f"  constraint_graph edges: {len(cd_grpo['constraint_graph']['edges'])}")
    print(f"  consistency constraints: {len(cd_grpo['constraint_graph']['cross_segment_consistency_constraints'])}")
    print(f"  reward heads: {len(cd_grpo['reward_decomposition']['heads'])}")
    print(f"  stressor types: {len(cd_grpo['stressor_analysis']['stressor_map'])}")
    print(f"  rewrite directives: {len(cd_grpo['rewrite_directives']['directives'])}")
    print(f"  composite reward: {cd_grpo['grpo_reward_vector']['composite_reward']}")
    print(f"\nFile size: {PKG_PATH.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
