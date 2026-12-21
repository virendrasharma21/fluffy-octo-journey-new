"""Promote inequality-shaped SOFT predicates into enforced corpus couplings (FIX-5).

WHY THIS EXISTS
---------------
The fabricator and the GT gate both select predicates with the same filter --
``binding == "hard"`` AND a non-empty ``condition_evaluable``:

    fabricator.py:498-504          -> the value-chooser's coupling_constraints
    regime_gate.hard_predicates    -> eval_preconditions, the GT-build gate

Everything else is invisible to the entire pipeline. The physics corpus carries **1504
soft predicates that are perfectly evaluable** and are read by nothing, anywhere, at any
stage. 185 equations have no *other* deterministic protection at all, so for those the
soft predicate is the only physics anyone wrote down and it has never once run.

Measured example (bad-physics audit): ``em_wave_relation_E_B`` states
``0 < E0/B0 <= 2.998e8 * 1.0001`` as ``binding=soft``. E0 and B0 are then drawn
independently, the ratio lands anywhere across eighteen orders of magnitude, and a
"speed" of 7.55e13 m/s ships as graded ground truth.

WHAT IS PROMOTED -- and what is deliberately not
------------------------------------------------
1. **Inequality-shaped only.** ``v <= c``, ``0 < x < 1``, ``T < Tc`` keep positive measure
   under the rejection sampler, so enforcing them costs a few redraws. An EQUALITY has
   measure zero: a hard ``E0 == c*B0`` would reject every draw and hang the sampler
   (``pipeline.py:345`` notes the couplings are inequalities for exactly this reason).
   Equalities are the job of FIX-6, which DERIVES the coupled input instead of sampling it.
2. **Structurally evaluable only.** A predicate the AST whitelist refuses can never run,
   and since FIX-4 an unevaluable HARD predicate fails the case -- promoting one would
   convert a dormant check into a dead equation.
3. **True at the declared band midpoint.** The safety check that makes this reversible:
   evaluate the candidate at the geometric centre of its own ``input_domain`` bands. If it
   is FALSE there, the predicate and the bands contradict each other and promoting it would
   reject not just outliers but the middle of the documented domain. Those are reported as
   a worklist for a physicist, never promoted automatically.

WHERE IT WRITES
---------------
Into the corpus ``input_domain.couplings``, NOT into the DKG's ``binding`` field. The corpus
is the authority in this repo's pipeline (build -> inject -> sync -> apply), so a promotion
written here survives a DKG rebuild and is projected into
``implicit_constraints`` as a hard, param_key-space predicate by
``dkg_physics_input_domain_apply.py``. Flipping ``binding`` in the DKG directly would be
undone by the next rebuild and would leave the corpus and the DKG disagreeing.

Run order after this script:
    python scripts/physics_input_domain_sync.py          # corpus -> sidecar
    python scripts/dkg_physics_input_domain_apply.py     # corpus -> DKG (hard predicates)
    python scripts/extract_unit_metadata.py ...          # if signatures changed
    python scripts/build_symmetry_coordinate_tags.py ... # if signatures changed

Usage:
    python scripts/physics_promote_soft_predicates.py [--check] [--limit N]
"""
from __future__ import annotations

import argparse
import ast
import json
import math
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "python"))

DEFAULT_CORPUS = REPO_ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
DEFAULT_DKG = REPO_ROOT / "data" / "graph" / "dkg_enriched_physics.json"
DEFAULT_SIDECAR = REPO_ROOT / "data" / "File" / "_physics_input_domain.json"

_INEQ_OPS = (ast.Lt, ast.LtE, ast.Gt, ast.GtE)


def is_inequality(expr: str) -> bool:
    """True when `expr` compares with <, <=, > or >= and never with ==.

    `!=` is allowed through (a `B0 != 0` nonzero guard is an open condition, not a point),
    but a bare equality is not: it has measure zero under the sampler.
    """
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        return False
    ops = [type(o) for n in ast.walk(tree) if isinstance(n, ast.Compare) for o in n.ops]
    if not ops:
        return False
    if any(o is ast.Eq for o in ops):
        return False
    return any(o in _INEQ_OPS for o in ops)


def midpoint_namespace(idom: dict[str, Any]) -> dict[str, Any]:
    """Geometric centre of each declared band (arithmetic when the band crosses zero)."""
    ns: dict[str, Any] = {}
    for name, spec in ((idom or {}).get("params") or {}).items():
        lo, hi = spec.get("min"), spec.get("max")
        if isinstance(lo, (int, float)) and isinstance(hi, (int, float)) \
                and not isinstance(lo, bool) and not isinstance(hi, bool):
            mid = math.sqrt(lo * hi) if lo > 0 and hi > 0 else (lo + hi) / 2.0
            ns[name] = mid
            ns.setdefault(name.lower(), mid)
    return ns


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    ap.add_argument("--dkg", type=Path, default=DEFAULT_DKG)
    ap.add_argument("--sidecar", type=Path, default=DEFAULT_SIDECAR)
    ap.add_argument("--check", action="store_true", help="report only; write nothing")
    args = ap.parse_args()

    from tracer_kb.rlvr_physics import regime_gate as rg  # noqa: PLC0415 - needs sys.path above

    dkg = json.loads(args.dkg.read_text(encoding="utf-8"))
    sidecar = json.loads(args.sidecar.read_text(encoding="utf-8"))

    promote: dict[str, list[str]] = {}
    contradicts: list[tuple[str, str]] = []
    stats = {"soft": 0, "inequality": 0, "structural": 0, "promote": 0,
             "false_at_midpoint": 0, "unevaluable_at_midpoint": 0, "already_hard": 0}

    for eq in dkg.get("equations", []):
        fn = eq.get("func_name")
        if not fn:
            continue
        softs = [ic for ic in (eq.get("implicit_constraints") or [])
                 if ic.get("binding") == "soft" and (ic.get("condition_evaluable") or "").strip()]
        if not softs:
            continue
        idom = sidecar.get(fn) or {}
        existing = {c.replace("must hold:", "").strip() for c in (idom.get("couplings") or [])}
        ns = midpoint_namespace(idom)
        for ic in softs:
            ce = ic["condition_evaluable"].strip()
            stats["soft"] += 1
            if not is_inequality(ce):
                continue
            stats["inequality"] += 1
            if rg.is_structurally_unevaluable(ce):
                continue
            stats["structural"] += 1
            if ce in existing:
                stats["already_hard"] += 1
                continue
            try:
                ok = bool(rg._safe_eval(ce, ns))
            except Exception:  # noqa: BLE001 - unbound symbol: cannot judge, do not promote
                stats["unevaluable_at_midpoint"] += 1
                continue
            if not ok:
                stats["false_at_midpoint"] += 1
                contradicts.append((fn, ce))
                continue
            promote.setdefault(fn, []).append(ce)
            stats["promote"] += 1

    print("soft evaluable predicates            :", stats["soft"])
    print("  inequality-shaped                  :", stats["inequality"])
    print("  + structurally evaluable           :", stats["structural"])
    print("  + already a corpus coupling        :", stats["already_hard"])
    print("  + unevaluable at band midpoint     :", stats["unevaluable_at_midpoint"])
    print("  + FALSE at midpoint (WORKLIST)     :", stats["false_at_midpoint"])
    print(f"  => PROMOTE                         : {stats['promote']} "
          f"across {len(promote)} equations")

    if contradicts:
        print("\nWORKLIST -- predicate contradicts its own declared bands at the band centre.")
        print("A physicist must decide which is wrong; promoting would reject the middle of")
        print("the documented domain, not just outliers.")
        for fn, ce in contradicts[:15]:
            print(f"    {fn}: {ce[:88]}")
        if len(contradicts) > 15:
            print(f"    ... and {len(contradicts) - 15} more")

    if args.check:
        print("\n--check: nothing written.")
        return 0
    if not promote:
        print("\nnothing to promote.")
        return 0

    # ---- rewrite the corpus input_domain lines ------------------------------------------
    src = args.corpus.read_text(encoding="utf-8")
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    edits: list[tuple[int, str]] = []          # (0-based line index, new text)

    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        adds = promote.get(node.name)
        if not adds:
            continue
        doc_node = node.body[0] if node.body else None
        if not (isinstance(doc_node, ast.Expr) and isinstance(doc_node.value, ast.Constant)
                and isinstance(doc_node.value.value, str)):
            continue
        for idx in range(doc_node.lineno - 1, doc_node.end_lineno):
            raw = lines[idx]
            stripped = raw.strip()
            if not stripped.startswith("input_domain:"):
                continue
            indent = raw[:len(raw) - len(raw.lstrip())]
            try:
                obj = ast.literal_eval(stripped[len("input_domain:"):].strip())
            except (ValueError, SyntaxError):
                break
            if not isinstance(obj, dict):
                break
            coup = list(obj.get("couplings") or [])
            have = {c.replace("must hold:", "").strip() for c in coup}
            for ce in adds:
                if ce not in have:
                    coup.append(f"must hold: {ce}")
                    have.add(ce)
            obj["couplings"] = coup
            edits.append((idx, f"{indent}input_domain: {obj!r}\n"))
            break

    for idx, text in edits:
        lines[idx] = text
    args.corpus.write_text("".join(lines), encoding="utf-8", newline="")

    # Re-parse: a malformed rewrite must never be left on disk.
    try:
        ast.parse(args.corpus.read_text(encoding="utf-8"))
    except SyntaxError as exc:
        print(f"\nFATAL: corpus no longer parses after rewrite ({exc}). Restore the backup.",
              file=sys.stderr)
        return 2

    print(f"\nrewrote {len(edits)} input_domain block(s) in {args.corpus.name}")
    print("NEXT: physics_input_domain_sync.py, then dkg_physics_input_domain_apply.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
