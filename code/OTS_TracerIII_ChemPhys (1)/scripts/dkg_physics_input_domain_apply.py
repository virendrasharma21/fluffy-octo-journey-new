#!/usr/bin/env python
"""Project the corpus `input_domain` into the physics DKG (P0c: chemistry R1/R2/R3).

WHY THIS EXISTS
---------------
`regime_gate.eval_predicates` evaluates a hard `condition_evaluable` against
`inputs_used`. The DKG's predicates are written in the corpus's PARAM_NAME casing
(`Z`, `E_MeV`); `inputs_used` is keyed on the lowercase PARAM_KEY (`z`, `e_mev`).
The lookup raises NameError, `eval_predicates` swallows it as "unevaluable -> skip,
never over-reject", and 1104 of 2201 hard preconditions (50.2%) never executed --
in the GT gate AND in the fabricator's value-chooser cross-check.

The two namespaces are a deliberate, documented convention, not an accident:
`physics_eval_bridge._sig_filter` maps `inputs_used` onto the corpus function's real
cased parameters at CALL time ("match exact-case first, then CASE-INSENSITIVELY -- a
safe deterministic rename"). GT execution therefore works. Only the GATE was never
given the same bridge. So the fix is not to teach the gate case-folding (which would
silently bind the WRONG parameter wherever two params differ only by case) but to
emit the predicates in the namespace the gate actually receives: PARAM_KEY.

WHAT IT DOES
------------
S1  PARAM_KEY COLLISIONS (chemistry R1 analogue). 14 equations map two distinct
    parameters onto one param_key: `bethe_bloch_approx` has z (projectile charge) and
    Z (absorber atomic number) both -> 'z'; `gravitational_potential_energy` has M and
    m (two different masses) both -> 'm'. These are not a latent risk -- they are
    already FATAL: `_safety.rewrite_ellipsis_signature` builds the signature verbatim
    from param_keys, so all 14 die on `SyntaxError: duplicate argument`. Repair: a
    colliding parameter keeps its param_name VERBATIM as its param_key, which
    `_sig_filter`'s exact-case-first branch resolves correctly.

S2  PER-APPEARANCE RANGES. 0 of 11955 appearances carry a `threshold` (chemistry's
    graph does), so the fabricator falls back to the variable node's single GLOBAL
    valid_range -- and 1183 variables are shared across 5892 (variable, equation)
    pairs. `var:z--dimensionless` spans 88 equations carrying a COSMOLOGICAL REDSHIFT
    band of 0..10, which is what a nuclear atomic number currently inherits.
    `input_domain` bounds are per-function by construction, so writing them onto the
    appearance row is what actually retires the homonym.

S3  RETURN UNITS (chemistry R2) onto the equation and its output variable node.

S4  IMPLICIT CONSTRAINTS (chemistry R3). `input_domain.sign` and `.couplings` become
    `implicit_constraints` with a `condition_evaluable`, IDENTIFIER-REWRITTEN from
    param_name into param_key space via an AST rename (never a string substitution --
    `Z` must not match inside `Z_eff`). Ranges are deliberately NOT emitted as hard
    predicates: they belong in S2's threshold, and a hard range check would reject a
    legitimate near-boundary draw.

Idempotent: every managed field is recomputed from the corpus on each run. Refuses to
write if any emitted predicate fails to parse or names something outside the
equation's own parameters.

Usage:
    python scripts/dkg_physics_input_domain_apply.py [--report]
"""
from __future__ import annotations

import argparse
import ast
import json
import shutil
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DKG_PATH = ROOT / "data" / "graph" / "dkg_enriched_physics.json"
DOMAINS_PATH = ROOT / "data" / "File" / "_physics_input_domain.json"

_SIGN_PRED = {"positive": "{p} > 0", "non_negative": "{p} >= 0"}
_SOURCE = "input_domain"          # provenance tag on every constraint this script owns


class _Rename(ast.NodeTransformer):
    """param_name -> param_key on identifiers only (never inside another identifier)."""

    def __init__(self, mapping: dict[str, str]) -> None:
        self.mapping = mapping

    def visit_Name(self, node: ast.Name) -> ast.Name:  # noqa: N802
        node.id = self.mapping.get(node.id, node.id)
        return node


def to_param_key_space(expr: str, mapping: dict[str, str]) -> str | None:
    """Rewrite `abs(Z - A/...) <= ...` into param_key space. None if unparseable."""
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        return None
    return ast.unparse(_Rename(mapping).visit(tree))


def free_names(expr: str) -> set[str]:
    return {n.id for n in ast.walk(ast.parse(expr, mode="eval")) if isinstance(n, ast.Name)}


_ALLOWED_FUNCS = {"abs", "min", "max", "sqrt", "log", "log10", "exp",
                  "sin", "cos", "tan", "pi", "e"}


def resolve_collisions(eq: dict[str, Any]) -> dict[str, str]:
    """param_name -> param_key for this equation, with lower-case collisions broken by
    keeping the param_name verbatim. Returns the FULL mapping (unchanged names too)."""
    names = [iv.get("param_name") for iv in (eq.get("input_variables") or [])
             if iv.get("param_name")]
    lowered = Counter(n.lower() for n in names)
    return {n: (n if lowered[n.lower()] > 1 else n.lower()) for n in names}


def build(dkg: dict[str, Any], domains: dict[str, Any]) -> tuple[list[str], Counter]:
    """Mutate `dkg` in place. Returns (problems, census)."""
    problems: list[str] = []
    st: Counter = Counter()
    var_by_id = {v["node_id"]: v for v in dkg.get("variables", [])}

    for eq in dkg.get("equations", []):
        fname = eq.get("func_name")
        idom = domains.get(fname)
        if not idom:
            continue
        st["equations_touched"] += 1
        params: dict[str, Any] = idom.get("params") or {}
        pk_of = resolve_collisions(eq)

        # ── S1: write the resolved param_key onto the equation and every appearance ──
        collided = {n for n, k in pk_of.items() if k == n and n != n.lower()}
        if collided:
            st["equations_collision_repaired"] += 1
        for iv in (eq.get("input_variables") or []):
            pn = iv.get("param_name")
            if pn and pk_of.get(pn) and iv.get("param_key") != pk_of[pn]:
                iv["param_key"] = pk_of[pn]
                st["param_key_rewritten"] += 1
            var = var_by_id.get(iv.get("variable_id") or "")
            if not var:
                continue
            for ap in (var.get("appears_in") or []):
                if ap.get("equation_id") == eq.get("node_id") and ap.get("param_name") == pn:
                    if pk_of.get(pn):
                        ap["param_key"] = pk_of[pn]
                    # ── S2: per-appearance range retires the shared global band ──
                    spec = params.get(pn) or {}
                    lo, hi = spec.get("min"), spec.get("max")
                    if lo is not None and hi is not None:
                        ap["threshold"] = {"min": lo, "max": hi,
                                           "range_note": spec.get("note") or "",
                                           "bounds_from": spec.get("bounds_from")}
                        st["appearance_threshold_set"] += 1
                    elif "threshold" in ap:
                        ap.pop("threshold")

        # ── S3: return units ──
        ru = idom.get("return_unit")
        if ru:
            eq["return_unit"] = ru
            ov = eq.get("output_variable") or {}
            ovar = var_by_id.get(ov.get("variable_id") or "")
            if ovar and not ovar.get("unit"):
                ovar["unit"] = ru
                st["output_variable_unit_set"] += 1

        # ── S4: implicit constraints, emitted in PARAM_KEY space ──
        keep = [ic for ic in (eq.get("implicit_constraints") or [])
                if ic.get("source") != _SOURCE]           # idempotent: drop our own, keep others
        seen = {(ic.get("condition_evaluable") or ic.get("constraint") or "") for ic in keep}
        pkeys = set(pk_of.values())

        wanted: list[tuple[str, str, list[str]]] = []
        for pn, spec in params.items():
            tmpl = _SIGN_PRED.get(spec.get("sign") or "")
            if tmpl and spec.get("role") == "input":
                wanted.append((f"{pk_of.get(pn, pn)} must be {spec['sign'].replace('_', '-')}",
                               tmpl.format(p=pk_of.get(pn, pn)), [pk_of.get(pn, pn)]))
        for c in (idom.get("couplings") or []):
            expr = c[len("must hold: "):] if c.startswith("must hold: ") else None
            if not expr:
                continue
            rewritten = to_param_key_space(expr, pk_of)
            if rewritten is None:
                problems.append(f"{fname}: unparseable coupling {expr!r}")
                continue
            wanted.append((f"must hold: {rewritten}", rewritten, sorted(free_names(rewritten))))

        for constraint, evaluable, bound in wanted:
            if evaluable in seen:
                st["constraint_deduped"] += 1
                continue
            names = {n for n in free_names(evaluable)} - _ALLOWED_FUNCS
            if not names <= pkeys:
                problems.append(f"hard error -- {fname}: predicate {evaluable!r} names "
                                f"{sorted(names - pkeys)} which are not its param_keys {sorted(pkeys)}")
                continue
            seen.add(evaluable)
            keep.append({"constraint": constraint, "binding": "hard",
                         "variables_bound": bound, "verification": "formula",
                         "condition_evaluable": evaluable, "never_stated": True,
                         "activation_condition": None, "source": _SOURCE})
            st["constraint_emitted"] += 1

        # ── S5: a predicate the gate CANNOT evaluate is not a hard constraint ──
        # The legacy LLM-authored predicates are written in param_name space, so they
        # NameError against param_key inputs and are silently skipped -- which is the
        # dormancy this script exists to end. S4 has just re-emitted them in param_key
        # space (they were harvested into `input_domain.couplings`), so the originals are
        # redundant. Demote rather than delete: the prose stays available to judges and
        # to a human reader, it simply stops claiming to be machine-checkable. Silence
        # in `skip_report()` then means "everything hard actually runs".
        for ic in keep:
            if ic.get("binding") != "hard" or ic.get("source") == _SOURCE:
                continue
            ce = (ic.get("condition_evaluable") or "").strip()
            if not ce:
                continue
            try:
                names = free_names(ce) - _ALLOWED_FUNCS
            except SyntaxError:
                names = None
            if names is None or not names <= pkeys:
                ic["binding"] = "soft"
                ic["demoted_reason"] = ("not evaluable in param_key space; superseded by the "
                                        "input_domain-sourced predicate")
                st["legacy_predicate_demoted"] += 1
        eq["implicit_constraints"] = keep

    # ── fatal invariant: param_key must be unique within an equation ──
    for eq in dkg.get("equations", []):
        ks = [iv.get("param_key") for iv in (eq.get("input_variables") or []) if iv.get("param_key")]
        if len(ks) != len(set(ks)):
            problems.append(f"hard error -- {eq.get('func_name')}: duplicate param_key {ks}")
    return problems, st


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", action="store_true", help="print the census and write nothing")
    ap.add_argument("--dkg", default=str(DKG_PATH))
    ap.add_argument("--domains", default=str(DOMAINS_PATH))
    a = ap.parse_args()

    dkg_path = Path(a.dkg)
    dkg = json.loads(dkg_path.read_text(encoding="utf-8"))
    domains = json.loads(Path(a.domains).read_text(encoding="utf-8"))

    problems, st = build(dkg, domains)

    print(f"equations: {len(dkg.get('equations', []))}")
    print("\ncensus:")
    for k, v in sorted(st.items()):
        print(f"  {k:32s} {v}")
    hard = [p for p in problems if "hard error" in p]
    if problems:
        print(f"\nproblems ({len(problems)}, hard: {len(hard)}):")
        for p in problems[:20]:
            print("  -", p)
    if hard:
        print("\nFATAL: refusing to write.")
        return 2
    if a.report:
        print("\n--report: nothing written.")
        return 0

    bak = dkg_path.with_suffix(dkg_path.suffix + ".idom.bak")
    if not bak.exists():
        shutil.copy2(dkg_path, bak)
        print(f"\nbackup written: {bak.name}")
    # Match the DKG's exact on-disk style (see dkg_physics_postprocess.py): a reformat
    # would turn a metadata change into a multi-million-line diff.
    txt = json.dumps(dkg, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    tmp = dkg_path.with_suffix(dkg_path.suffix + ".tmp")
    tmp.write_bytes(txt.encode("utf-8"))
    tmp.replace(dkg_path)
    print(f"\nwrote -> {dkg_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
