#!/usr/bin/env python3
"""Independent validation: recompute GT via scripts/compute_gt_derivatives_desk.py."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.compute_gt_derivatives_desk import (  # noqa: E402
    EXECUTION_ORDER,
    build_inputs,
    compute_all,
    compute_poison_variants,
)

CASE_DIR = Path(__file__).resolve().parent
GT_PATH = CASE_DIR / "ground_truth.json"


def _close(a: float, b: float, rtol: float = 1e-5, atol: float = 1e-7) -> bool:
    return math.isclose(a, b, rel_tol=rtol, abs_tol=atol)


def _compare_val(path: str, a: object, b: object) -> None:
    if isinstance(a, float) and isinstance(b, float):
        if not _close(a, b, rtol=2e-4, atol=1e-4):
            raise AssertionError(f"{path}: {a} vs {b}")
        return
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            raise AssertionError(f"{path} keys mismatch: {a.keys()} vs {b.keys()}")
        for k in a:
            _compare_val(f"{path}.{k}", a[k], b[k])
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            raise AssertionError(f"{path} list len {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            _compare_val(f"{path}[{i}]", x, y)
        return
    if a != b:
        raise AssertionError(f"{path}: {a!r} vs {b!r}")


def main() -> None:
    raw = json.loads(GT_PATH.read_text(encoding="utf-8"))
    disk = raw["computed"]
    inp = build_inputs()
    fresh = compute_all(inp)
    if set(disk) != set(EXECUTION_ORDER):
        raise AssertionError("computed keys != EXECUTION_ORDER")
    for k in EXECUTION_ORDER:
        _compare_val(k, disk[k], fresh[k])

    poisons_disk = raw["poison_variants"]
    poisons_fresh = compute_poison_variants(fresh, inp)
    if set(poisons_disk) != set(poisons_fresh):
        raise AssertionError("poison keys mismatch")
    for pk, pv in poisons_fresh.items():
        _compare_val(f"poison.{pk}", poisons_disk[pk], pv)

    s0, k0, te, r, qy = inp["equity_spot"], inp["equity_strike"], inp["equity_time"], inp["risk_free"], inp["equity_div_yield"]
    call = fresh["black_scholes_call"]
    put = fresh["black_scholes_put"]
    lhs = call - put
    rhs = s0 * math.exp(-qy * te) - k0 * math.exp(-r * te)
    if not _close(lhs, rhs, rtol=1e-6, atol=1e-3):
        raise AssertionError(f"put-call parity failed: {lhs} vs {rhs}")

    if not _close(fresh["implied_volatility"], inp["equity_vol"], rtol=1e-9, atol=1e-9):
        raise AssertionError("implied vol should recover input vol")

    f = fresh["forward_fx_outright"]
    if not _close(f - inp["fx_spot"], fresh["fx_forward_points"], rtol=1e-9, atol=1e-9):
        raise AssertionError("FX points inconsistency")

    print(f"OK: validated {len(EXECUTION_ORDER)} equations + {len(poisons_fresh)} poisons")


if __name__ == "__main__":
    main()
