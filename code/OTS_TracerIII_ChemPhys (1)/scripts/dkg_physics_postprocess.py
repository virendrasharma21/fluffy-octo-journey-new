#!/usr/bin/env python
"""Physics DKG postprocess -- stamp per-component metadata for MULTI-OUTPUT equations.

WHY THIS EXISTS
---------------
~324 corpus functions return a container (dict / tuple / list) or a non-numeric scalar
instead of one float. The GT engine already computes them correctly and already knows how
to stamp a per-leaf unit on every component -- ``build_gt_value(..., unit_map=...)`` reads
``eq_data["return_units"]`` (``ground_truth.py``) -- but NO equation node in
``dkg_enriched_physics.json`` carries that field, so the capability is dormant and every
multi-output leaf ends up unit-less (or, worse, would broadcast one unit across
mixed-dimension outputs). The per-component facts DO exist, in two sidecars the DKG build
never joined:

  * ``data/physics/unit_metadata.json``  -- ``functions[fn].return_units``: the
    ``@enforce_units(_return={...})`` declaration normalised to a per-leaf map whose key
    style ALREADY matches ``physics_eval_bridge._gt_leaves`` (``"[0]"``/``"[1]"`` for a
    tuple return, the literal key for a dict return).  A ``null`` entry means the author
    declared ``None`` -- a deliberately unit-less output (bool flag / label / count /
    pure number) -- NOT "unknown".  A leaf path ABSENT from the map is unknown.
  * ``data/graph/physics_graph_ir.json`` -- ``equations[].outputs``: the ordered
    ``[{name, expr}]`` of the return statement, i.e. RETURN ORDER plus the source
    expression behind each component (``float(E_per_pair)`` -> ``E_per_pair``), which is
    the only human-readable name a component has.

This script joins both into the DKG.  It is a pure metadata stamp: it never touches
``output_variable`` (its single-dict shape is a ``DKGGraph.load`` invariant), never edits
a formula, and is fully idempotent -- every field is recomputed from the sources on each
run, so re-running after a corpus/IR refresh is safe and is the intended workflow.

WHAT IT STAMPS (equation nodes only)
------------------------------------
``multi_output``  bool -- the function returns more than one leaf.  This is the field the
                  multistep chain builder must gate on (see ``_chainable_output`` in
                  ``pipeline_physics_general.py``): a multi-output function cannot feed a
                  scalar parameter wholesale, so it is not a plain-scalar chain candidate.
                  It is stamped as its OWN flag rather than reusing "has return_units"
                  because ~100 multi-output functions have no unit declaration at all --
                  keying chain candidacy on unit metadata would silently conflate
                  "returns several things" with "we know their units".
``return_units``  {path: UnitInfo|None} -- consumed by ``build_gt_value`` unchanged.
``outputs``       [{path, name, expr}] -- return-order component identities.
``lookup_table``  bool -- a zero-argument table of tabulated constants.  Such an equation
                  must never be ASKED (its terminal value IS the answer -> the C25(b)
                  value-is-answer reject) and never CHAINED; it is a fabrication-time fact
                  anchor only.  Stamped as an active excluder, not decoration.
``anchor_map``    {consumer_func, param_key, direction} -- curated binding for a lookup
                  table.  Auto-detection by unit/quantity-kind match was tried and
                  REJECTED: it is ambiguous for the flagship case (``debye_temp_common``
                  -> ``debye_model_heat_capacity`` has two kelvin params, ``t`` and
                  ``theta_d``) and confidently WRONG for others (the ``work_function``
                  table unit-matches the vacuum-level param ``v_surface``, a different
                  physical quantity; the superconducting-``T_c`` table unit-matches
                  ``mcmillan_tc``'s Debye temperature).  ``direction="reverse"`` marks a
                  table that holds the CONSUMER'S OUTPUT (so it cannot be a forward input
                  anchor at all) and is excluded from the forward lane.
``terminal``      str -- an explicit deliverable component path, stamped ONLY from the
                  curated overrides below.  The DEFAULT is deliberately no stamp: the
                  frozen GT's component order IS return order (dicts preserve insertion
                  order; tuples are indexed), so ``decompose._pick_terminal``'s runtime
                  "last numeric non-bool component" already selects the synthesizing
                  result per system-prompt 3b -- e.g. ``rolling_with_slipping`` ->
                  ``energy_dissipated``, correctly skipping the ``slipped`` bool.  A
                  STATIC last-numeric rule computed from ``unit_metadata`` key order would
                  be wrong here (that map is in decorator/alphabetical order, whose last
                  numeric entry is ``v_roll``), and a wrong hint silently overrides a
                  correct runtime pick -- so the hint is opt-in and validated.

Usage:
    python scripts/dkg_physics_postprocess.py --report     # census, writes nothing
    python scripts/dkg_physics_postprocess.py              # stamp in place (+ .bak once)
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
DKG_PATH = REPO / "data/graph/dkg_enriched_physics.json"
UNIT_META_PATH = REPO / "data/physics/unit_metadata.json"
IR_PATH = REPO / "data/graph/physics_graph_ir.json"
CORPUS_PATH = REPO / "data/File/physics_functions_01-06-2026.py"

# --------------------------------------------------------------------------- #
# Curated tables
# --------------------------------------------------------------------------- #

# Lookup tables -> the input they legitimately anchor.  `param_key` is the DKG param_key
# (lowercased) of the CONSUMER equation.  Sourced from each table's own DKG
# output_variable.description, which names the consumer argument explicitly, e.g.
# debye_temp_common: "downstream they are consumed as the theta_D argument of
# debye_model_heat_capacity"; lattice_constants: "downstream it is the 'a' argument of
# ... d_spacing_cubic".  direction="reverse" = the table holds the consumer's OUTPUT
# (a consistency-check / reverse-solve fact, not a forward input) -> parked, excluded
# from the forward anchor lane.
_ANCHOR_MAP: dict[str, dict[str, str]] = {
    # --- forward: the table holds a genuine INPUT of the named consumer -------------
    "debye_temp_common": {
        "consumer_func": "debye_model_heat_capacity", "param_key": "theta_d",
        "direction": "forward",
        "why": "output_variable.description: 'consumed as the theta_D argument of "
               "debye_model_heat_capacity'. Curation is load-bearing here: the consumer has "
               "TWO kelvin/temperature params (t, theta_d), so a unit/kind match is ambiguous.",
    },
    "lattice_constants": {
        "consumer_func": "d_spacing_cubic", "param_key": "a",
        "direction": "forward",
        "why": "description: \"downstream it is the 'a' argument of ... d_spacing_cubic\". "
               "Table unit is angstrom, param var is length/m -> value must be converted.",
    },
    "radiation_weighting_factors": {
        "consumer_func": "equivalent_dose", "param_key": "w_r",
        "direction": "forward",
        "why": "description: 'consumed downstream to weight per-...'; equivalent_dose takes a "
               "SCALAR dimensionless w_r, and the tabulated w_R values (1/2/20/5) are exactly "
               "that. No unit evidence exists on the table (return_unit=None) -- curation "
               "supplies what auto-detection could not.",
    },
    # --- reverse: the table holds what the consumer COMPUTES, so it can never be a
    # forward input anchor.  Owner decision 3: parked for a properly designed
    # reverse/consistency lane; excluded here, never silently mis-bound. ------------
    "work_function_common": {
        "consumer_func": "work_function_metal", "param_key": "", "direction": "reverse",
        "why": "tabulates phi, the consumer's OUTPUT. Its only unit-match is v_surface (the "
               "vacuum level) -- a DIFFERENT quantity, since phi = V_surface - E_F.",
    },
    "superconductor_tc_common": {
        "consumer_func": "mcmillan_tc", "param_key": "", "direction": "reverse",
        "why": "tabulates T_c, the consumer's OUTPUT. Its only unit+kind match is mcmillan_tc's "
               "theta_d (a Debye temperature ~275 K for Nb vs T_c 9.3 K) -- confidently wrong.",
    },
    "ferromagnet_tc_common": {
        "consumer_func": "mean_field_tc", "param_key": "", "direction": "reverse",
        "why": "tabulates T_C, the consumer's OUTPUT; the corpus docstring states the use is "
               "REVERSE ('seed mean-field exchange-constant calculations, J ~ k_B*T_C/...'), "
               "and mean_field_tc has no kelvin param to anchor.",
    },
    "electron_effective_mass_common": {
        "consumer_func": "effective_mass_from_curvature", "param_key": "", "direction": "reverse",
        "why": "declared consumer COMPUTES m* from band curvature (params e_of_k, k0, dk -- none "
               "is a mass), so the table is that consumer's output, not its input.",
    },
    # --- out of scope: no forward scalar binding exists at all --------------------
    "tissue_weighting_factors": {
        "consumer_func": "effective_dose", "param_key": "", "direction": "out_of_scope",
        "why": "the correct target w_t_array is an ARRAY param (paired elementwise with "
               "h_t_array); a scalar fact-anchor cannot fill it. Needs an array-anchor design.",
    },
    "ising_critical_exponent_2d_exact": {
        "consumer_func": "ising_2d_onsager_tc", "param_key": "", "direction": "out_of_scope",
        "why": "the declared edge is topical, not an input binding: the consumer takes exchange "
               "energies (j, jy), which no critical exponent can supply.",
    },
    "mean_field_critical_exponents": {
        "consumer_func": "", "param_key": "", "direction": "out_of_scope",
        "why": "feeds_out_to is empty -- no consumer declares these exponents as an input.",
    },
    "ising_3d_critical_exponents": {
        "consumer_func": "", "param_key": "", "direction": "out_of_scope",
        "why": "feeds_out_to is empty -- no consumer declares these exponents as an input.",
    },
    "heisenberg_critical_exponents": {
        "consumer_func": "", "param_key": "", "direction": "out_of_scope",
        "why": "feeds_out_to is empty -- no consumer declares these exponents as an input.",
    },
    "xy_critical_exponents": {
        "consumer_func": "", "param_key": "", "direction": "out_of_scope",
        "why": "feeds_out_to is empty -- no consumer declares these exponents as an input.",
    },
}

# Explicit deliverable overrides: func_name -> GT component path.  Only needed where the
# runtime "last numeric component in return order" is NOT the physically-final result.
# Validated on every run against the real leaf paths (a stale/misspelled path is a hard
# error, never a silent fallback).
_TERMINAL_OVERRIDES: dict[str, str] = {}

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

_WRAPPERS = ("float", "bool", "int", "str", "complex", "list", "tuple", "abs")
_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _strip_wrappers(expr: str) -> str:
    """``float(E_per_pair)`` -> ``E_per_pair``; leave anything non-trivial alone."""
    s = (expr or "").strip()
    for _ in range(4):
        m = re.match(r"^(%s)\s*\((.*)\)$" % "|".join(_WRAPPERS), s, re.DOTALL)
        if not m:
            break
        s = m.group(2).strip()
    return s


def _component_name(ir_name: str, expr: str) -> str:
    """Human-usable component name, or ``""`` when the component genuinely has none.

    Prefers the source identifier behind the expression (``float(E_per_pair)`` ->
    ``E_per_pair``); a dict return's IR name is already the literal key and is kept.
    ``out_0``/``out_1`` are POSITIONAL PLACEHOLDERS, not names -- returning them would
    hand the authoring step something that looks like a physics name but means nothing
    (and a bare ``[1]``/``out_1`` in a question is exactly the malformed ask this field
    exists to prevent).  So when the expression is a compound formula and the IR name is
    a placeholder, we return "" and let the consumer fall back to the equation's
    ``output_variable.description`` / the stamped ``expr``, both of which are meaningful.
    """
    inner = _strip_wrappers(expr)
    if _NAME_RE.match(inner):
        return inner
    if re.fullmatch(r"out_\d+", ir_name or ""):
        return ""
    return ir_name or ""


def _load_json(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


def _eq_list(dkg: dict[str, Any]) -> list[dict[str, Any]]:
    eqs = dkg.get("equations")
    if isinstance(eqs, dict):
        return list(eqs.values())
    return list(eqs or [])


def _param_keys(eq: dict[str, Any]) -> list[str]:
    out = []
    for iv in eq.get("input_variables") or []:
        if isinstance(iv, dict) and iv.get("param_key"):
            out.append(str(iv["param_key"]))
    return out


def _constant_dict_returns(corpus_path: Path) -> dict[str, dict[str, Any]]:
    """AST-scan the corpus for zero-argument functions whose ONLY return is a dict
    literal of constant values -- the structural signature of a tabulated-fact table.
    Returns ``{func_name: {key: literal_value}}``.

    Kept deliberately narrow: a table must take NO arguments (nothing to compute from)
    and every value must be a plain literal, so a computed dict can never be mistaken
    for tabulated data.
    """
    tree = ast.parse(corpus_path.read_text(encoding="utf-8"))
    tables: dict[str, dict[str, Any]] = {}
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        a = node.args
        if a.args or a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg:
            continue
        returns = [n for n in ast.walk(node) if isinstance(n, ast.Return)]
        if len(returns) != 1 or not isinstance(returns[0].value, ast.Dict):
            continue
        d = returns[0].value
        entries: dict[str, Any] = {}
        ok = True
        for k, v in zip(d.keys, d.values):
            try:
                key = ast.literal_eval(k)
                val = ast.literal_eval(v)
            except (ValueError, TypeError, SyntaxError):
                ok = False
                break
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                ok = False
                break
            entries[str(key)] = val
        if ok and entries:
            tables[node.name] = entries
    return tables


# --------------------------------------------------------------------------- #
# Core
# --------------------------------------------------------------------------- #


def build_stamps(
    dkg: dict[str, Any],
    unit_meta: dict[str, Any],
    ir: dict[str, Any],
    tables: dict[str, dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], list[str], dict[str, Any]]:
    """Compute the per-equation stamp payloads.  Returns ``(stamps, problems, census)``."""
    um = unit_meta.get("functions") or {}
    ir_by_fn = {e.get("func_name"): e for e in (ir.get("equations") or [])}
    by_fn = {e.get("func_name"): e for e in _eq_list(dkg)}
    stamps: dict[str, dict[str, Any]] = {}
    problems: list[str] = []
    census: Counter = Counter()

    for eq in _eq_list(dkg):
        fn = eq.get("func_name")
        node_id = eq.get("node_id")
        if not fn or not node_id:
            continue
        fk = str(eq.get("formula_kind") or "")
        ru = (um.get(fn) or {}).get("return_units")
        ru = ru if isinstance(ru, dict) else None
        ir_eq = ir_by_fn.get(fn) or {}
        ir_outputs = ir_eq.get("outputs") or []

        n_leaves = max(len(ru or {}), len(ir_outputs))
        multi = bool(n_leaves > 1 or fk in {"tuple", "dict"})
        if not multi:
            continue

        stamp: dict[str, Any] = {"multi_output": True}
        if ru:
            stamp["return_units"] = ru
            census["with_return_units"] += 1
        else:
            census["no_return_units"] += 1

        # Ordered component identities.  IR tuple components are positional placeholders
        # (out_0/out_1) whose ORDER is the return order -> translate to the engine's leaf
        # path style ("[i]").  A dict return's IR name IS the literal key, which already
        # matches the engine's path, so it is used verbatim.
        if ir_outputs:
            comps = []
            ru_keys = list(ru or {})
            bracket_style = all(k.startswith("[") for k in ru_keys) if ru_keys else fk == "tuple"
            for i, o in enumerate(ir_outputs):
                if not isinstance(o, dict):
                    continue
                ir_name = str(o.get("name") or "")
                expr = str(o.get("expr") or "")
                if bracket_style or re.fullmatch(r"out_\d+", ir_name):
                    path = f"[{i}]"
                else:
                    path = ir_name
                comps.append({"path": path, "name": _component_name(ir_name, expr), "expr": expr})
            if comps:
                stamp["outputs"] = comps
                census["with_outputs"] += 1
                # Cross-check the two sources agree on the leaf set where both exist.
                if ru:
                    ir_paths = {c["path"] for c in comps}
                    ru_paths = set(ru)
                    if ir_paths != ru_paths:
                        census["path_set_mismatch"] += 1
                        problems.append(
                            f"{fn}: IR output paths {sorted(ir_paths)} != return_units paths "
                            f"{sorted(ru_paths)} (nested container or stale IR; per-component "
                            f"routing will be skipped for the unmatched leaves)"
                        )
        else:
            census["no_outputs"] += 1

        if fn in tables and fk == "dict":
            stamp["lookup_table"] = True
            stamp["table_keys"] = sorted(tables[fn])
            census["lookup_table"] += 1
            anchor = _ANCHOR_MAP.get(fn)
            if anchor is None:
                census["anchor_uncurated"] += 1
                problems.append(
                    f"{fn}: lookup table with NO curated _ANCHOR_MAP entry -- the fabrication "
                    f"fact-anchor lane will ignore it. Add a forward binding or an explicit "
                    f"reverse/out_of_scope classification so the exclusion is intentional."
                )
            else:
                direction = str(anchor.get("direction") or "")
                stamp["anchor_map"] = dict(anchor)
                census[f"anchor_{direction or 'unset'}"] += 1
                if direction == "forward":
                    consumer = by_fn.get(str(anchor.get("consumer_func") or ""))
                    pk = str(anchor.get("param_key") or "")
                    if consumer is None:
                        problems.append(
                            f"{fn}: anchor consumer_func {anchor.get('consumer_func')!r} is not a "
                            f"DKG equation -- hard error"
                        )
                    elif pk not in _param_keys(consumer):
                        problems.append(
                            f"{fn}: anchor param_key {pk!r} is not a param of "
                            f"{anchor.get('consumer_func')} (has {_param_keys(consumer)}) -- a "
                            f"typo here would silently never bind: hard error"
                        )

        if fn in _TERMINAL_OVERRIDES:
            path = _TERMINAL_OVERRIDES[fn]
            known = set(ru or {}) | {c["path"] for c in stamp.get("outputs", [])}
            if known and path not in known:
                problems.append(
                    f"{fn}: _TERMINAL_OVERRIDES path {path!r} is not a real leaf path "
                    f"{sorted(known)} -- a hint that does not match a component is silently "
                    f"ignored by _pick_terminal, so this is a hard error"
                )
            else:
                stamp["terminal"] = path
                census["terminal_override"] += 1

        stamps[node_id] = stamp
        census["multi_output"] += 1
        census[f"fk_{fk}"] += 1

    # Mirror every FORWARD anchor onto its CONSUMER as `input_anchors`, with the tabulated
    # values inlined. The fabricator resolves an anchor by reading the equation node it is
    # already fabricating for -- no graph-wide scan (DKGGraph exposes no all-equations
    # iterator) and no importing/executing corpus code at fabrication time. The values come
    # from the same AST literals as the lookup_table detection, and are recomputed on every
    # run, so the DKG copy cannot drift from the corpus.
    for table_fn, anchor in _ANCHOR_MAP.items():
        if str(anchor.get("direction")) != "forward":
            continue
        consumer = by_fn.get(str(anchor.get("consumer_func") or ""))
        pk = str(anchor.get("param_key") or "")
        table = tables.get(table_fn)
        if consumer is None or not pk or not table:
            continue
        cid = consumer.get("node_id")
        if not cid:
            continue
        entry = {
            "source_function": table_fn,
            "unit": str((um.get(table_fn) or {}).get("return_unit") or ""),
            "values": {k: table[k] for k in sorted(table)},
        }
        stamps.setdefault(cid, {}).setdefault("input_anchors", {})[pk] = entry
        census["input_anchors_stamped"] += 1

    return stamps, problems, census


def apply_stamps(dkg: dict[str, Any], stamps: dict[str, dict[str, Any]]) -> int:
    """Write the stamps onto the equation nodes.  Idempotent: fields the stamp no longer
    contains are REMOVED, so a re-run after a source refresh cannot leave stale metadata
    behind."""
    managed = ("multi_output", "return_units", "outputs", "lookup_table",
               "table_keys", "anchor_map", "terminal", "input_anchors")
    n = 0
    for eq in _eq_list(dkg):
        node_id = eq.get("node_id")
        stamp = stamps.get(node_id)
        for k in managed:
            if k in eq and (stamp is None or k not in stamp):
                # `return_units` is a legitimate pre-existing DKG field name; only drop it
                # when this script owns the node (i.e. it is multi-output) to avoid
                # clobbering a value some other producer set.
                if k == "return_units" and stamp is None:
                    continue
                eq.pop(k, None)
        if stamp:
            eq.update(stamp)
            n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", action="store_true",
                    help="print the census and write nothing")
    ap.add_argument("--dkg", default=str(DKG_PATH))
    args = ap.parse_args()

    dkg_path = Path(args.dkg)
    dkg = _load_json(dkg_path)
    unit_meta = _load_json(UNIT_META_PATH)
    ir = _load_json(IR_PATH)
    tables = _constant_dict_returns(CORPUS_PATH)

    stamps, problems, census = build_stamps(dkg, unit_meta, ir, tables)

    print(f"equations: {len(_eq_list(dkg))}")
    print(f"constant-dict tables found in corpus (zero-arg, literal values): {len(tables)}")
    print("\ncensus:")
    for k, v in sorted(census.items()):
        print(f"  {k:24s} {v}")
    if problems:
        print(f"\nproblems ({len(problems)}):")
        for p in problems:
            print("  -", p)

    hard = [p for p in problems if "hard error" in p]
    if hard:
        print("\nFATAL: curated table does not match the data; refusing to stamp.")
        return 2

    if args.report:
        print("\n--report: nothing written.")
        return 0

    bak = dkg_path.with_suffix(dkg_path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(dkg_path, bak)
        print(f"\nbackup written: {bak.name}")
    n = apply_stamps(dkg, stamps)
    # Serialize in the DKG's EXACT existing style -- ensure_ascii=False, indent=2, CRLF
    # line endings, no trailing newline -- verified byte-identical on an unmodified
    # round-trip. Matching it matters: a reformat would turn a ~200-node metadata stamp
    # into a 1.3M-line diff and make human review of this change impossible.
    txt = json.dumps(dkg, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    tmp = dkg_path.with_suffix(dkg_path.suffix + ".tmp")
    tmp.write_bytes(txt.encode("utf-8"))
    tmp.replace(dkg_path)
    print(f"\nstamped {n} equation nodes -> {dkg_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
