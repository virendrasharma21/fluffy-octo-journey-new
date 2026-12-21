#!/usr/bin/env python3
"""DKG variable decomposition CLI.

Rebuilds ``components`` / ``decomposition_depth`` / ``fully_expanded_atomics``
/ ``cycles`` / ``produced_by`` on every variable in the DKG. Writes the
result to the staging file via atomic rename. Reads from the staging file
if one already exists, otherwise from the main file.

See docs/spec/dkg-pipeline.md §6.

Exit codes
----------
0 — success, no warnings
1 — error (missing input, malformed DKG, IO failure)
2 — success but one or more variables hit ``MAX_DEPTH`` or recorded cycles
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PYTHON_SRC = REPO_ROOT / "python"
if str(PYTHON_SRC) not in sys.path:
    sys.path.insert(0, str(PYTHON_SRC))

from python.tracer_kb.pipeline.decompose import MAX_DECOMPOSITION_DEPTH, decompose_all  # noqa: E402
from python.tracer_kb.pipeline.staging import write_staging  # noqa: E402

DEFAULT_MAIN = REPO_ROOT / "data" / "graph" / "dkg_enriched.json"
DEFAULT_STAGING = REPO_ROOT / "data" / "graph" / "dkg_enriched.staging.json"


def _resolve_input(explicit: Path | None) -> Path:
    if explicit is not None:
        return explicit
    if DEFAULT_STAGING.exists():
        return DEFAULT_STAGING
    return DEFAULT_MAIN


def _apply_limit(dkg: dict, limit: int | None) -> dict:
    """Process only the first ``limit`` composite variables.

    Implementation: run full decomposition, then for variables beyond the
    limit, restore their prior fields from the input. This keeps the
    algorithm simple and the limit semantics explicit (slice 1 debug use).
    """
    if limit is None or limit <= 0:
        return dkg

    producing = set()
    for eq in dkg.get("equations", []) or []:
        out = eq.get("output_variable")
        if isinstance(out, dict) and out.get("variable_id"):
            producing.add(out["variable_id"])

    kept: set[str] = set()
    for var in dkg.get("variables", []) or []:
        if var.get("node_id") in producing:
            kept.add(var["node_id"])
            if len(kept) >= limit:
                break
    dkg["_limit_kept_composites"] = sorted(kept)
    return dkg


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=None, help="DKG input path")
    parser.add_argument("--output", type=Path, default=DEFAULT_STAGING, help="staging output path")
    parser.add_argument("--limit", type=int, default=None, help="process only N composites (slice mode)")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    in_path = _resolve_input(args.input)
    out_path: Path = args.output

    if not in_path.exists():
        print(f"error: input not found: {in_path}", file=sys.stderr)
        return 1

    try:
        with open(in_path, encoding="utf-8") as fh:
            original = json.load(fh)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"error: failed to read {in_path}: {exc}", file=sys.stderr)
        return 1

    if args.verbose:
        print(f"[dkg_decompose] input:  {in_path}")
        print(f"[dkg_decompose] output: {out_path}")

    try:
        decomposed = decompose_all(original)
    except Exception as exc:  # noqa: BLE001
        print(f"error: decomposition failed: {exc}", file=sys.stderr)
        return 1

    if args.limit is not None and args.limit > 0:
        limit_info = _apply_limit({"variables": decomposed.get("variables", []),
                                   "equations": decomposed.get("equations", [])},
                                  args.limit)
        kept = set(limit_info.get("_limit_kept_composites", []))
        orig_vars = {v.get("node_id"): v for v in original.get("variables", []) or []}
        for var in decomposed.get("variables", []) or []:
            vid = var.get("node_id")
            if vid in kept:
                continue
            prior = orig_vars.get(vid)
            if prior is None:
                continue
            for field in ("components", "decomposition_depth",
                          "fully_expanded_atomics", "cycles", "produced_by"):
                if field in prior:
                    var[field] = prior.get(field)
        if args.verbose:
            print(f"[dkg_decompose] limit active: processed {len(kept)} composites")

    warnings = 0
    max_depth_hits = 0
    cycle_hits = 0
    processed_composites = 0
    for var in decomposed.get("variables", []) or []:
        cycles = var.get("cycles") or []
        if not cycles and (var.get("decomposition_depth") or 0) > 0:
            processed_composites += 1
        elif cycles:
            processed_composites += 1
            for c in cycles:
                if isinstance(c, str) and c.startswith("MAX_DEPTH:"):
                    max_depth_hits += 1
                else:
                    cycle_hits += 1
            warnings += 1

    if args.verbose:
        print(
            f"[dkg_decompose] composites={processed_composites} "
            f"max_depth_hits={max_depth_hits} cycles={cycle_hits}"
        )

    try:
        write_staging(decomposed, out_path)
    except OSError as exc:
        print(f"error: failed to write {out_path}: {exc}", file=sys.stderr)
        return 1

    if args.verbose:
        print(f"[dkg_decompose] wrote {out_path}")

    if max_depth_hits > 0:
        print(
            f"warning: {max_depth_hits} variable(s) exceeded "
            f"MAX_DECOMPOSITION_DEPTH={MAX_DECOMPOSITION_DEPTH}",
            file=sys.stderr,
        )
        return 2
    if cycle_hits > 0:
        print(f"warning: {cycle_hits} cycle(s) recorded", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
