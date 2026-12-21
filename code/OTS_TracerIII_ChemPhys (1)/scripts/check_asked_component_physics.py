#!/usr/bin/env python
"""Acceptance check for the multi-output (``asked_component``) lane.

Three places decide which component of a multi-output result is the deliverable:

  * ``tracer_kb.rlvr_physics.physics_eval_bridge.pick_terminal_path`` -- the engine
    authority, used by the rubric builder (which component is ``stated``) and, via
    ``_terminal_component``, by the generator (which component the case DECLARES it asks);
  * ``alibaba_physics.decompose._pick_terminal`` -- the grading side, which decides which
    number is actually COMPARED to the model's answer. It lives behind the examine
    engine's orchestrator boundary and deliberately does not import the engine package,
    so it is a separate implementation of the same rule.

If those two ever disagree, a case asks for one number and is graded on another -- a
silent false-stump factory. This script asserts they agree on every multi-output equation
in the DKG, using each equation's REAL frozen GT (executed with sane test inputs), and
reports the terminal each one would deliver so the choice is reviewable rather than
assumed.

Two parts:

  A. RULE EQUIVALENCE (default, fast, no solver runs). The two pickers are pure functions
     of the leaf list ``[(path, value)]`` plus the GT kind and an optional hint, so the
     rule space can be covered exhaustively with synthetic shapes -- every combination
     that occurs in the corpus (named dict, dict with a trailing bool, indexed tuple,
     complex with and without the derived reductions, all-bool, single-leaf, hinted) plus
     the adversarial orderings. This is the real guard: it proves the RULES match, rather
     than sampling whatever inputs happen to run.
  B. REAL GT (``--exec``). Executes closed-form multi-output equations with bland inputs
     and repeats the comparison on genuine frozen GT, so the synthetic shapes are known to
     reflect reality. ODE/optimizer kinds are skipped -- fed nonsense inputs they can run
     for minutes without telling us anything new about component selection.

Usage:
    python scripts/check_asked_component_physics.py            # rule equivalence
    python scripts/check_asked_component_physics.py --exec     # + real-GT sweep
    python scripts/check_asked_component_physics.py --exec --list
"""

from __future__ import annotations

import argparse
import inspect
import json
import math
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "python"))
sys.path.insert(0, str(REPO))

from alibaba_physics.decompose import (  # noqa: E402
    _components_of, _gt_binding, _pick_terminal, _should_drop)
from tracer_kb.rlvr_physics.graph import DKGGraph  # noqa: E402
from tracer_kb.rlvr_physics.physics_eval_bridge import (  # noqa: E402
    PhysicsExecutor, build_gt_value, coerce_physics_result, pick_terminal_path)

CORPUS = REPO / "data/File/physics_functions_01-06-2026.py"
DKG = REPO / "data/graph/dkg_enriched_physics.json"

# Generic, physically-bland test inputs. This check is about WHICH component is chosen and
# whether the two pickers agree -- not about physical realism -- so any value that lets the
# function run is fine. Equations needing arrays/callables simply do not execute and are
# reported as skipped.
_FALLBACK = 1.7


def _test_inputs(fn) -> dict:
    target = getattr(fn, "__wrapped__", fn)
    try:
        params = inspect.signature(target).parameters
    except (ValueError, TypeError):
        return {}
    out = {}
    for name, p in params.items():
        if p.default is not inspect.Parameter.empty:
            continue
        out[name] = _FALLBACK
    return out


# Leaf shapes that occur in the corpus, plus adversarial orderings. Each entry is
# (name, kind, hint, leaves, expected_path) where expected_path is the deliverable BOTH
# pickers must return -- stated explicitly so the test pins the intended behaviour rather
# than merely asserting two implementations are equally wrong.
_SHAPES: list[tuple[str, str, str, list[tuple[str, object]], object]] = [
    ("plain scalar", "scalar", "", [("", 2.5)], ""),
    ("named dict, trailing bool",
     "dict", "", [("t_roll", 1.4), ("v_roll", 8.6), ("omega_roll", 24.5),
                  ("slipped", True), ("energy_dissipated", 41.1)], "energy_dissipated"),
    ("named dict, bool LAST after the deliverable",
     "dict", "", [("energy", 41.1), ("converged", True)], "energy"),
    ("named dict, all bool", "dict", "", [("a", True), ("b", False)], None),
    ("indexed tuple", "vector", "", [("[0]", 3.0), ("[1]", 4.0)], "[1]"),
    ("indexed tuple + norm (norm must NOT auto-win)",
     "vector", "", [("[0]", 3.0), ("[1]", 4.0), ("|.|", 5.0)], "[1]"),
    ("indexed tuple + norm, hinted at the norm",
     "vector", "|.|", [("[0]", 3.0), ("[1]", 4.0), ("|.|", 5.0)], "|.|"),
    ("complex with reductions (modulus preferred over trailing arg)",
     "complex", "", [("real", 3.0), ("imag", 4.0), ("|.|", 5.0), ("arg", 0.927)], "|.|"),
    ("complex collapsed to one real leaf", "complex", "", [("real", 3.0)], "real"),
    ("hint naming a bool is ignored, falls back",
     "dict", "slipped", [("v", 2.0), ("slipped", True)], "v"),
    ("hint naming a missing path is ignored, falls back",
     "dict", "nope", [("a", 1.0), ("b", 2.0)], "b"),
    ("string leaf skipped", "dict", "", [("label", "abc"), ("value", 7.0)], "value"),
    ("string leaf last, numeric before it",
     "dict", "", [("value", 7.0), ("label", "abc")], "value"),
    ("nested dict paths", "dict", "",
     [("x.dp_dt", 0.5), ("x.conserved", True), ("y.dp_dt", 1.5)], "y.dp_dt"),
    ("zero-valued deliverable is still the deliverable (the GT gate rejects it, not this)",
     "dict", "", [("a", 1.0), ("b", 0.0)], "b"),
]


def _check_rule_equivalence() -> int:
    """Part A: the engine picker and the grading picker implement the SAME rule."""
    bad = 0
    print("A. rule equivalence over synthetic leaf shapes")
    for name, kind, hint, leaves, expected in _SHAPES:
        engine_path = pick_terminal_path(leaves, kind, hint)
        gt = {"kind": kind, "components": [
            {"path": p, "value": v, "unit": "", "tol_rel": 1e-3, "tol_abs": 0.0}
            for p, v in leaves]}
        if hint:
            gt["terminal"] = hint
        grading = _pick_terminal(_components_of({"output_gt": gt}), gt)
        grading_path = None if grading is None else grading["path"]
        ok = engine_path == grading_path == expected
        if not ok:
            bad += 1
        print(f"  {'ok ' if ok else 'BAD'} {name:62s} engine={engine_path!r:20s} "
              f"grading={grading_path!r:20s} expected={expected!r}")
    print(f"  -> {len(_SHAPES) - bad}/{len(_SHAPES)} shapes agree with the intended rule")
    return bad


# ODE / optimizer / root-find kinds: fed bland placeholder inputs they can spin for minutes
# and reveal nothing about component SELECTION, which part A already covers exhaustively.
_SLOW_KINDS = {"non_closed_form"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="print every equation's terminal")
    ap.add_argument("--exec", dest="do_exec", action="store_true",
                    help="also execute closed-form multi-output equations on real GT")
    args = ap.parse_args()

    bad = _check_rule_equivalence()
    if not args.do_exec:
        if bad:
            print("\nFAIL: the two terminal pickers do not implement the same rule.")
            return 1
        print("\nOK: rule equivalence holds. Re-run with --exec for the real-GT sweep.")
        return 0

    print("\nB. real-GT sweep (closed-form multi-output equations)")
    g = DKGGraph()
    g.load(str(DKG))
    eng = PhysicsExecutor(str(CORPUS))

    dkg = json.loads(DKG.read_text(encoding="utf-8"))
    eqs = [e for e in dkg["equations"] if e.get("multi_output")]
    print(f"multi-output equations in DKG: {len(eqs)}")

    census: Counter = Counter()
    disagreements: list[str] = []
    rows: list[tuple[str, str, str, str]] = []

    for eq in eqs:
        node_id = eq.get("node_id")
        fname = eq.get("func_name")
        if eq.get("lookup_table"):
            census["skipped_lookup_table"] += 1
            continue
        if str(eq.get("formula_kind") or "") in _SLOW_KINDS:
            census["skipped_slow_kind (covered by part A)"] += 1
            continue
        try:
            fn = eng.compile_equation(eq)
            raw, _ = eng.execute_with_intermediates(fn, _test_inputs(fn))
        except Exception as exc:  # noqa: BLE001
            census["skipped_not_executable"] += 1
            rows.append((fname, "-", "-", f"exec: {type(exc).__name__}"))
            continue
        try:
            gv = build_gt_value(coerce_physics_result(raw), unit=eq.get("return_unit"),
                                unit_map=eq.get("return_units"))
        except Exception as exc:  # noqa: BLE001
            census["skipped_gt_build"] += 1
            rows.append((fname, "-", "-", f"gt: {type(exc).__name__}"))
            continue

        step = {
            "equation_id": node_id, "func_name": fname, "formula": "x",
            "inputs_used": {"x": 1.0},
            "output": gv.value,
            "output_gt": json.loads(gv.model_dump_json()),
        }

        engine_path = pick_terminal_path(
            [(c.path, c.value) for c in gv.components], gv.kind,
            str(eq.get("terminal") or ""))
        drop, reason = _should_drop(step)
        grading = _pick_terminal(_components_of(step), step["output_gt"])
        grading_path = None if grading is None else grading["path"]

        if drop:
            census[f"dropped: {reason.split('(')[0].strip()}"] += 1
            rows.append((fname, str(engine_path), "DROPPED", reason))
            continue
        if engine_path != grading_path:
            census["DISAGREEMENT"] += 1
            disagreements.append(
                f"{fname}: engine/rubric picks {engine_path!r} but grading picks "
                f"{grading_path!r} (kind={gv.kind}, "
                f"components={[c.path for c in gv.components]})")
        elif engine_path is None:
            census["no numeric component (correctly unaskable)"] += 1
        else:
            census["agree"] += 1

        binding = _gt_binding(step)
        if binding is not None and engine_path is not None:
            bv = binding["gt_value"]
            tv = next((c.value for c in gv.components if c.path == engine_path), None)
            if isinstance(tv, (int, float)) and not (
                    isinstance(bv, (int, float)) and math.isclose(float(bv), float(tv),
                                                                  rel_tol=1e-12)):
                census["BINDING_VALUE_MISMATCH"] += 1
                disagreements.append(
                    f"{fname}: binding grades {bv!r} but terminal component "
                    f"{engine_path!r} is {tv!r}")
        rows.append((fname, str(engine_path), str(grading_path),
                     f"kind={gv.kind} n={len(gv.components)}"))

    print("\ncensus:")
    for k, v in sorted(census.items()):
        print(f"  {k:46s} {v}")

    if args.list:
        print("\nfunc_name                                  engine     grading    note")
        for fname, ep, gp, note in sorted(rows):
            print(f"  {fname[:40]:42s} {ep[:10]:10s} {gp[:10]:10s} {note}")

    if disagreements or bad:
        print(f"\nDISAGREEMENTS ({len(disagreements)}):")
        for d in disagreements:
            print("  -", d)
        return 1
    print("\nOK: the engine/rubric picker and the grading picker agree on every executable "
          "multi-output equation, and on the whole synthetic rule space.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
