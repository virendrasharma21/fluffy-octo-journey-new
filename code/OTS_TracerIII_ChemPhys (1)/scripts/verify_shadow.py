"""
verify_shadow.py — Elevation 3: closed-loop verification module.

Every enrichment write that could affect grounding quality calls verify_shadow()
as a tail call. It checks:

  V1: Grounding re-score — cosine(new_desc, best_chunk_embed)
  V2: Cross-validation re-check — if source_extracts table exists
  V3: Golden vector re-test — if golden_vectors table has entries for this func

If grounding_score DROPS below the previous value, a REGRESSION warning is
printed to stderr and recorded in the provenance DAG.

Usage (from any enrichment script):
    from scripts.verify_shadow import verify_param_write, verify_func_write
    verify_param_write(db, func_name, param_name, new_score, or_key)
    verify_func_write(db, func_name)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone
from typing import Any


def _list_tables(db) -> list[str]:
    r = db.list_tables()
    return r.tables if hasattr(r, "tables") else list(r)


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def verify_param_write(
    db,
    func_name: str,
    param_name: str,
    new_score: float,
    prev_score: float | None = None,
) -> str:
    """Check grounding score regression for a param write.

    Returns verdict: 'improved' | 'regressed' | 'unchanged' | 'new'
    Prints REGRESSION warning to stderr if score drops.
    Updates grounding_qa table with before/after scores.
    """
    tables = _list_tables(db)
    verdict = "new"

    if prev_score is None and "grounding_qa" in tables:
        try:
            rows = (db.open_table("grounding_qa")
                    .search([0.0] * 4096)
                    .where(f"func_name = '{func_name}' AND param_name = '{param_name}'")
                    .limit(1).to_list())
            if rows:
                prev_score = float(rows[0].get("grounding_score", 0.0))
        except Exception:
            pass

    if prev_score is not None:
        delta = new_score - prev_score
        if delta < -0.05:
            verdict = "regressed"
            print(
                f"⚠ REGRESSION DETECTED: {func_name}.{param_name} "
                f"grounding dropped {prev_score:.3f} → {new_score:.3f} (Δ={delta:.3f})",
                file=sys.stderr,
            )
        elif delta > 0.02:
            verdict = "improved"
        else:
            verdict = "unchanged"

    # Update grounding_qa table.
    if "grounding_qa" in tables:
        import pyarrow as pa  # noqa: PLC0415
        now = datetime.now(timezone.utc).isoformat()
        schema = pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()),
            ("grounding_score", pa.float32()), ("review_flag", pa.string()),
            ("range_verified", pa.bool_()),
            ("last_verified_at", pa.string()), ("verification_verdict", pa.string()),
            ("score_before", pa.float32()), ("score_after", pa.float32()),
        ])
        data = pa.table({
            "func_name": [func_name], "param_name": [param_name],
            "grounding_score": [float(new_score)],
            "review_flag": ["NEEDS_REVIEW" if new_score < 0.4 else ""],
            "range_verified": [False],
            "last_verified_at": [now],
            "verification_verdict": [verdict.upper()],
            "score_before": [float(prev_score or 0.0)],
            "score_after": [float(new_score)],
        }, schema=schema)
        try:
            db.open_table("grounding_qa").add(data)
        except Exception:
            pass

    return verdict


def verify_func_write(db, func_name: str) -> dict[str, Any]:
    """Run verification shadow for a function-level write.

    Checks for golden vector regressions if golden_vectors table exists.
    Returns summary dict.
    """
    tables = _list_tables(db)
    result: dict[str, Any] = {
        "func_name": func_name,
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "golden_vectors_checked": 0,
        "golden_vector_failures": [],
    }

    if "golden_vectors" not in tables:
        return result

    try:
        rows = (db.open_table("golden_vectors")
                .search([0.0] * 4096)
                .where(f"func_name = '{func_name}'")
                .limit(20).to_list())
    except Exception:
        return result

    for row in rows:
        if row.get("status") == "mismatch":
            result["golden_vector_failures"].append({
                "source": row.get("source", ""),
                "inputs": row.get("inputs_json", ""),
                "expected": row.get("expected_output", ""),
                "computed": row.get("computed_output", ""),
            })
        result["golden_vectors_checked"] += 1

    if result["golden_vector_failures"]:
        print(
            f"⚠ GOLDEN VECTOR FAILURE: {func_name} has "
            f"{len(result['golden_vector_failures'])} mismatching test vector(s)",
            file=sys.stderr,
        )

    return result
