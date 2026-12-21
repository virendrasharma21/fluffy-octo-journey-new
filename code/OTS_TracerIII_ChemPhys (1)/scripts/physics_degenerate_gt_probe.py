"""Empirically detect equations whose ground truth is CONSTANT over their own bounds.

WHY THIS EXISTS
---------------
A bound is not only wrong when it excludes real physics; it is also wrong when it makes
the equation unable to say anything. Four measured instances, each found by a domain
physicist rather than by any gate:

  kink_stable                    band [3, 5] on a body of `return q > 1`  -> always True
  perfect_lens_pendry_condition  eps/mu floored at 0, but the test is |eps+1| <= tol
                                 -> can never be satisfied, always False
  photonics_metamaterial_neg_index  the Veselago branch is DEFINED by eps<0 and mu<0
  cloaking_shell_condition       no scattering-cancellation solution exists for eps_s >= 0

A syntactic check catches only the first: the others hide behind abs(), a tolerance, or a
derived product. So this probe is empirical -- it SAMPLES each equation across its own
declared bounds and asks whether the output ever changes. An equation whose answer is the
same everywhere in its input domain cannot produce a discriminating test case, no matter
what the generator does with it.

Deliberately conservative:
  * only equations whose sampled outputs are all bool (or all identical) are reported;
  * a function that raises, returns non-finite, or needs a non-numeric argument is SKIPPED,
    never reported -- an execution failure is not evidence of a degenerate bound;
  * sampling is log-uniform across positive bands (so a 1e-30..1e30 band is explored at
    every scale, not just its top decade) and linear across sign-straddling ones.

Usage:
    python scripts/physics_degenerate_gt_probe.py [--samples 96]
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from tracer_kb.rlvr_physics.physics_eval_bridge import PhysicsExecutor  # noqa: E402

DKG = ROOT / "data" / "graph" / "dkg_enriched_physics.json"
DOMAINS = ROOT / "data" / "File" / "_physics_input_domain.json"
CORPUS = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"


def draw(rng: random.Random, lo: float, hi: float) -> float:
    """Log-uniform inside a strictly-positive band, linear otherwise.

    A linear draw from [1e-30, 1e30] returns ~1e30 essentially always, which would make
    every wide band look like it had been probed when only its top decade was."""
    if lo > 0 and hi > 0 and hi / lo > 100:
        return math.exp(rng.uniform(math.log(lo), math.log(hi)))
    if lo < 0 < hi and min(-lo, hi) > 0 and max(-lo, hi) / max(min(-lo, hi), 1e-300) > 100:
        m = math.exp(rng.uniform(math.log(1e-12 * max(-lo, hi)), math.log(max(-lo, hi))))
        return m if rng.random() < 0.5 else -m
    return rng.uniform(lo, hi)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--samples", type=int, default=96)
    a = ap.parse_args()

    dkg = json.loads(DKG.read_text(encoding="utf-8"))
    dom = json.loads(DOMAINS.read_text(encoding="utf-8"))
    eng = PhysicsExecutor(str(CORPUS))
    rng = random.Random(20260804)

    degenerate: list[dict[str, Any]] = []
    probed = skipped = 0

    for eq in dkg.get("equations", []):
        fn = eq.get("func_name")
        idom = dom.get(fn or "")
        if not fn or not idom:
            continue
        params = {p: s for p, s in (idom.get("params") or {}).items()
                  if s.get("role") == "input"}
        if not params or any(not isinstance(s.get("min"), (int, float))
                             or not isinstance(s.get("max"), (int, float))
                             for s in params.values()):
            skipped += 1
            continue
        try:
            f = eng.compile_equation(eq)
        except Exception:  # noqa: BLE001
            skipped += 1
            continue

        outs, fails = [], 0
        for _ in range(a.samples):
            kw = {}
            for p, s in params.items():
                lo, hi = float(s["min"]), float(s["max"])
                v = draw(rng, lo, hi)
                kw[p.lower()] = round(v) if s.get("integer") else v
            try:
                got, _ = eng.execute_with_intermediates(f, kw, dkg_units=None)
            except Exception:  # noqa: BLE001
                fails += 1
                continue
            if isinstance(got, bool):
                outs.append(got)
            elif isinstance(got, (int, float)) and math.isfinite(got):
                outs.append(float(got))
            else:
                fails += 1
        # Never report on thin evidence: a function that mostly failed tells us nothing.
        if len(outs) < max(8, a.samples // 4):
            skipped += 1
            continue
        probed += 1
        uniq = set(outs)
        if len(uniq) == 1:
            v = next(iter(uniq))
            degenerate.append({"func": fn, "value": v, "n": len(outs),
                               "bool": isinstance(v, bool),
                               "params": {p: [s["min"], s["max"]] for p, s in params.items()}})

    degenerate.sort(key=lambda d: (not d["bool"], d["func"]))
    print(f"equations probed : {probed}   (skipped {skipped}: uncompilable / non-numeric args)")
    print(f"CONSTANT ground truth over their own bounds: {len(degenerate)}\n")
    for d in degenerate:
        kind = "bool" if d["bool"] else "scalar"
        print(f"   [{kind}] {d['func'][:44]:46s} always {d['value']!r}  ({d['n']} draws)")
        for p, b in list(d["params"].items())[:4]:
            print(f"            {p:22s} [{b[0]:g}, {b[1]:g}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
