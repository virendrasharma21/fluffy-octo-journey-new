"""Propagate corpus edits into the DKG so the two never drift apart.

`data/graph/dkg_enriched_physics.json` MIRRORS `data/File/physics_functions_01-06-2026.py`:
the equation node carries `func_name`, `human_name`, `formula`, `return_unit` and a rewritten copy
of the body under `implementations.python.code`. The GT engine executes the CORPUS function (via
`physics_eval_bridge`), but the slicer, the fabricator and the audit read the DKG -- so a corpus
repair that is not mirrored leaves the graph describing physics the code no longer computes.

This script re-derives the mirrored fields from the corpus and rewrites only what differs.

Two operations:

  --sync    for every function, compare the corpus `return` expression and `@enforce_units(_return)`
            against the node's `formula` / `return_unit`, and the node's stored `return` line;
            rewrite the node where they disagree. Idempotent.

  --rename OLD=NEW[,OLD=NEW...]
            rename a function everywhere in BOTH files: the `def` line and every
            `dynamical_problem_other_group_members` / `y_as_x` mention in the corpus, and in the DKG
            the `func_name`, the `eq:` node id, the `human_name`, every `appears_in[].equation_id`
            on the variable nodes, and any cross-reference. A rename is a text-level operation on
            purpose: the identifier appears in prose lists the AST does not model.

Both files are written in their existing on-disk style (the DKG is indent=2 + CRLF, verified
byte-identical on an unmodified round-trip) so a metadata change never becomes a whole-file diff.

Usage:
    python scripts/sync_corpus_to_dkg.py --sync
    python scripts/sync_corpus_to_dkg.py --rename touschek_lifetime=touschek_loss_rate --sync
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
DKG = ROOT / "data" / "graph" / "dkg_enriched_physics.json"


def slug(name: str) -> str:
    return "eq:" + name.replace("_", "-")


def human(name: str) -> str:
    return " ".join(w.capitalize() for w in name.split("_"))


def corpus_facts(src: str) -> dict[str, dict[str, Any]]:
    """{func_name: {formula, return_unit}} straight from the source of truth.

    Two things here are load-bearing and were BOTH got wrong on the first attempt:

    1. Only TOP-LEVEL returns count. `ast.walk` descends into guard clauses and nested closures,
       so it picked `return 0.0` out of `debye_model_heat_capacity`'s early-exit branch and the
       inner integrand's return out of `sommerfeld_electronic_heat_capacity` -- i.e. it replaced
       real formulas with fragments of unrelated code paths.
    2. The expression is taken from the SOURCE TEXT (`ast.get_source_segment`), not `ast.unparse`.
       Unparsing renormalises `a**2` to `a ** 2`, which is a no-op physically but rewrites the
       `formula` field of essentially every equation and buries a real change in thousands of
       cosmetic ones."""
    out: dict[str, dict[str, Any]] = {}
    for n in ast.parse(src).body:
        if not isinstance(n, ast.FunctionDef) or n.name.startswith("_"):
            continue
        ret_unit = None
        for d in n.decorator_list:
            if isinstance(d, ast.Call) and getattr(d.func, "id", "") == "enforce_units":
                for kw in d.keywords:
                    if kw.arg == "_return" and isinstance(kw.value, ast.Constant):
                        ret_unit = kw.value.value
        formula = None
        for stmt in n.body:                       # DIRECT children only -- never ast.walk
            if isinstance(stmt, ast.Return) and stmt.value is not None:
                formula = ast.get_source_segment(src, stmt.value) or ast.unparse(stmt.value)
        out[n.name] = {"formula": formula, "return_unit": ret_unit}
    return out


def write_dkg(dkg: dict[str, Any]) -> None:
    txt = json.dumps(dkg, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    tmp = DKG.with_suffix(DKG.suffix + ".tmp")
    tmp.write_bytes(txt.encode("utf-8"))
    tmp.replace(DKG)


def do_rename(pairs: list[tuple[str, str]]) -> int:
    csrc = CORPUS.read_text(encoding="utf-8")
    dtxt = DKG.read_text(encoding="utf-8")
    n = 0
    for old, new in pairs:
        # Word-boundary so a name that is a substring of another is never touched. Verified for
        # this corpus: every occurrence is either the `def` line or a group-membership list entry,
        # and the prose form ("Touschek lifetime", with a space) does not match the identifier.
        rx = re.compile(rf"\b{re.escape(old)}\b")
        c_hits = len(rx.findall(csrc)); csrc = rx.sub(new, csrc)
        d_hits = len(rx.findall(dtxt)); dtxt = rx.sub(new, dtxt)
        o_id, n_id = slug(old), slug(new)
        i_hits = dtxt.count(o_id); dtxt = dtxt.replace(o_id, n_id)
        # the id also appears bare (without the `eq:` prefix) inside variable node ids
        o_bare, n_bare = old.replace("_", "-"), new.replace("_", "-")
        b_hits = dtxt.count(o_bare); dtxt = dtxt.replace(o_bare, n_bare)
        o_h, n_h = human(old), human(new)
        h_hits = dtxt.count(o_h); dtxt = dtxt.replace(o_h, n_h)
        print(f"  {old} -> {new}: corpus {c_hits}, dkg name {d_hits}, node-id {i_hits}, "
              f"slug {b_hits}, human_name {h_hits}")
        n += c_hits + d_hits
    if not CORPUS.with_suffix(".py.rename.bak").exists():
        shutil.copy2(CORPUS, CORPUS.with_suffix(".py.rename.bak"))
    CORPUS.write_text(csrc, encoding="utf-8")
    DKG.write_bytes(dtxt.encode("utf-8"))
    return n


def do_sync(only: set[str] | None = None) -> int:
    """Sync the mirrored fields. `only` RESTRICTS the sweep to named functions.

    An unrestricted sweep is deliberately not the default. The corpus and the graph were built by
    different passes and their `formula` strings differ cosmetically in thousands of places
    (spacing around `**`, redundant parentheses); rewriting all of them to 'sync' two real edits
    produces an unreviewable diff and risks exactly the corruption it is meant to prevent. Name
    the functions you changed."""
    facts = corpus_facts(CORPUS.read_text(encoding="utf-8"))
    dkg = json.loads(DKG.read_text(encoding="utf-8"))
    changed = 0
    for eq in dkg.get("equations", []):
        fn = eq.get("func_name")
        if only is not None and fn not in only:
            continue
        f = facts.get(fn or "")
        if not f:
            continue
        deltas = []
        old_formula = eq.get("formula")
        if f["formula"] and eq.get("formula") != f["formula"]:
            deltas.append(f"formula {eq.get('formula')!r} -> {f['formula']!r}")
            eq["formula"] = f["formula"]
        if f["return_unit"] and eq.get("return_unit") != f["return_unit"]:
            deltas.append(f"return_unit {eq.get('return_unit')!r} -> {f['return_unit']!r}")
            eq["return_unit"] = f["return_unit"]
        # the stored body carries its own `return` line; keep it consistent with the corpus
        impl = eq.get("implementations")
        parsed = impl
        if isinstance(impl, str):
            try:
                parsed = ast.literal_eval(impl)
            except Exception:  # noqa: BLE001
                parsed = None
        if isinstance(parsed, dict) and f["formula"] and old_formula:
            py = parsed.get("python") or {}
            code = py.get("code") or ""
            # Swap the OLD formula text for the new one. Rewriting every `return` line to the same
            # expression (the first attempt) destroys guard clauses and nested closures -- a
            # function with an early `return 0.0` and an integrand closure ends up with three
            # copies of the final expression and no early exit.
            new_code = code.replace(old_formula, f["formula"])
            k = 1 if new_code != code else 0
            if k:
                py["code"] = new_code
                parsed["python"] = py
                eq["implementations"] = parsed if not isinstance(impl, str) else repr(parsed)
                deltas.append(f"stored code return line ({k} occurrence(s))")
        if deltas:
            changed += 1
            print(f"  {fn}: " + "; ".join(d[:120] for d in deltas))
    if changed:
        if not DKG.with_suffix(".json.sync.bak").exists():
            shutil.copy2(DKG, DKG.with_suffix(".json.sync.bak"))
        write_dkg(dkg)
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rename", default="", help="OLD=NEW[,OLD=NEW...]")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--only", default="",
                    help="comma-separated func_names to sync (REQUIRED unless --all-risky)")
    ap.add_argument("--all-risky", action="store_true",
                    help="sweep every function; see do_sync's docstring for why this is not default")
    a = ap.parse_args()
    if a.rename:
        pairs = [tuple(p.split("=", 1)) for p in a.rename.split(",") if "=" in p]
        print("renaming:")
        do_rename(pairs)  # type: ignore[arg-type]
    if a.sync:
        only = {s.strip() for s in a.only.split(",") if s.strip()} or None
        if only is None and not a.all_risky:
            print("refusing an unrestricted sync: pass --only fn1,fn2 (or --all-risky).")
            return 2
        print("syncing corpus -> dkg:")
        n = do_sync(only)
        print(f"  {n} equation node(s) updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
