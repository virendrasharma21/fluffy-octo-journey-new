#!/usr/bin/env python3
"""dkg_pass0 — pass-0 extract matcher CLI.

Runs the tier-A extract matcher (zero-LLM enrichment) against either:
  --fixture-mode: tests/fixtures/dkg_tiny.json + synthetic extracts
                  (deterministic embeddings, no API calls)
  --production:   data/graph/dkg_enriched.json + LanceDB source_extracts table
                  (real qwen3-embedding-8b embeddings via OpenRouter)

In fixture mode this is a smoke test and a developer convenience for the
viewer's candidate panel work. In production mode it runs against the real
DKG and the real source_extracts table — costs ~$0.02 in embedding calls
(one batch over the 803 + 1325 = 2128 DKG nodes), zero LLM cost.

Outputs are written to a staging DKG via the staging.py atomic-rename
helper, plus a candidates JSON for review by the viewer's Candidates panel.

Usage:
    uv run python scripts/dkg_pass0.py --fixture-mode
    uv run python scripts/dkg_pass0.py --production --output data/graph/dkg_enriched.staging.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "python"))

from python.tracer_kb.enrichment.pass0 import (
    Pass0Config,
    run_pass0,
    synthetic_extracts_for_fixture,
)
from python.tracer_kb.enrichment.production import run_pass0_production
from python.tracer_kb.pipeline.staging import write_staging


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-mode",
        action="store_true",
        help="Run on tests/fixtures/dkg_tiny.json with deterministic embeddings.",
    )
    p.add_argument(
        "--production",
        action="store_true",
        help="Run on data/graph/dkg_enriched.json with real qwen3 embeddings.",
    )
    p.add_argument(
        "--extract-limit",
        type=int,
        default=None,
        help="Production mode: cap the number of source_extracts loaded. "
        "Useful for smoke tests (e.g. --extract-limit 200). None = all 8k+ rows.",
    )
    p.add_argument(
        "--extract-type",
        type=str,
        default="definition",
        help="Production mode: filter source_extracts.type. Default 'definition'.",
    )
    p.add_argument(
        "--db",
        type=Path,
        default=REPO_ROOT / "lancedb",
        help="Path to the LanceDB root directory.",
    )
    p.add_argument(
        "--input",
        type=Path,
        default=None,
        help="DKG JSON path (defaults vary by mode).",
    )
    p.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Staging output path (defaults vary by mode).",
    )
    p.add_argument(
        "--candidates-out",
        type=Path,
        default=None,
        help="Where to write the candidates JSON. Defaults to data/graph/dkg_node_candidates.pass0.json.",
    )
    p.add_argument(
        "--no-staging-write",
        action="store_true",
        help="Skip writing staging; print stats and exit.",
    )
    p.add_argument(
        "--backend",
        choices=("faiss", "rust"),
        default="faiss",
        help="Similarity backend (faiss = in-process Python, rust = subprocess "
        "+ Arrow IPC). Default faiss.",
    )
    p.add_argument("--verbose", "-v", action="store_true")
    args = p.parse_args()

    if args.fixture_mode == args.production:
        p.error("specify exactly one of --fixture-mode or --production")

    if args.fixture_mode:
        input_path = args.input or (REPO_ROOT / "tests" / "fixtures" / "dkg_tiny.json")
        output_path = args.output or (REPO_ROOT / "tmp" / "dkg_pass0_fixture_staging.json")
        candidates_path = args.candidates_out or (
            REPO_ROOT / "tmp" / "dkg_pass0_fixture_candidates.json"
        )
        cfg = Pass0Config.fixture_preset(backend=args.backend)
        extracts = synthetic_extracts_for_fixture()
    else:
        # Production mode: delegate to the production runner. Real DKG,
        # real LanceDB source_extracts, real qwen3 embeddings (lazy-cached
        # in the dkg_nodes LanceDB table).
        input_path = args.input or (REPO_ROOT / "data" / "graph" / "dkg_enriched.json")
        output_path = args.output or (
            REPO_ROOT / "data" / "graph" / "dkg_enriched.staging.json"
        )
        candidates_path = args.candidates_out or (
            REPO_ROOT / "data" / "graph" / "dkg_pass0_candidates.json"
        )

        if not input_path.exists():
            print(f"input not found: {input_path}", file=sys.stderr)
            return 1

        prod_result = asyncio.run(
            run_pass0_production(
                dkg_path=input_path,
                db_path=args.db,
                staging_output=None if args.no_staging_write else output_path,
                candidates_out=candidates_path,
                extract_type_filter=args.extract_type,
                extract_limit=args.extract_limit,
                backend=args.backend,
                verbose=args.verbose,
            )
        )

        print("\n[pass0] stats:", file=sys.stderr)
        for k, v in prod_result.pass0_result.stats.to_dict().items():
            print(f"  {k:30s} {v}", file=sys.stderr)
        print(f"  dkg_node_count                 {prod_result.dkg_node_count}", file=sys.stderr)
        print(f"  extract_count                  {prod_result.extract_count}", file=sys.stderr)
        print(f"  citations_written              {prod_result.citations_written}", file=sys.stderr)
        print(f"  provenance_written             {prod_result.provenance_written}", file=sys.stderr)
        print(f"  candidates_written             {prod_result.candidates_written}", file=sys.stderr)
        print(f"  embed_calls                    {prod_result.embed_stats['total_calls']}", file=sys.stderr)
        print(f"  embed_cost_usd_est             {prod_result.embed_stats['total_cost_usd_est']}", file=sys.stderr)
        print(f"  staging_path                   {prod_result.staging_path}", file=sys.stderr)
        return 0

    if not input_path.exists():
        print(f"input not found: {input_path}", file=sys.stderr)
        return 1

    print(f"[pass0] reading DKG from {input_path}", file=sys.stderr)
    with open(input_path) as f:
        dkg = json.load(f)

    print(
        f"[pass0] running on {len(dkg.get('variables', []))} variables "
        f"+ {len(dkg.get('equations', []))} equations against {len(extracts)} extracts",
        file=sys.stderr,
    )

    result = run_pass0(dkg, extracts, config=cfg, verbose=args.verbose)

    print("\n[pass0] stats:", file=sys.stderr)
    for k, v in result.stats.to_dict().items():
        print(f"  {k:30s} {v}", file=sys.stderr)

    if result.tier_a_log:
        print("\n[pass0] tier-A writes:", file=sys.stderr)
        for entry in result.tier_a_log:
            print(
                f"  {entry['node_id']:45s} <- {entry['extract_id']:40s} "
                f"name={entry['name_score']:.3f}",
                file=sys.stderr,
            )

    if result.candidates:
        print(
            f"\n[pass0] {len(result.candidates)} candidates queued for review",
            file=sys.stderr,
        )

    if args.no_staging_write:
        print("[pass0] --no-staging-write set, skipping disk writes", file=sys.stderr)
        return 0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    write_staging(result.updated_dkg, output_path)
    print(f"[pass0] wrote staging DKG to {output_path}", file=sys.stderr)

    candidates_path.parent.mkdir(parents=True, exist_ok=True)
    with open(candidates_path, "w") as f:
        json.dump(
            {
                "stats": result.stats.to_dict(),
                "candidates": result.candidates,
                "tier_a_log": result.tier_a_log,
            },
            f,
            indent=2,
            default=str,
        )
    print(f"[pass0] wrote candidates to {candidates_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
