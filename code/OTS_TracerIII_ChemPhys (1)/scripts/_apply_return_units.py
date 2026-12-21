"""Apply per-output `_return` unit maps to the physics corpus decorators.

Reads merged unit specs (from the workflow) + the discovery worklist (for the exact
current `_return` / `_returns` decorator source), rewrites each multi-output function's
``@enforce_units`` so ``_return`` becomes a per-key dict (dict returns) or per-position
tuple (tuple returns), and removes the interim ``_returns=`` keyword. Edits are computed
as AST char-offset splices and applied in reverse so they never shift each other. The
result is re-parsed to validate.

Usage: python scripts/_apply_return_units.py <merged_specs.json>
"""
from __future__ import annotations
import ast
import io
import json
import sys

SRC = "data/File/physics_functions_01-06-2026.py"
WORKLIST = "data/physics/_multi_output_worklist.json"


def _lit(u: str | None) -> str:
    """Render one unit token as a Python literal: "" / None -> None, else 'unit'."""
    if u is None or u == "":
        return "None"
    return repr(str(u))


def render_return(spec: dict, dict_keys: list[str], arity: list[int]) -> str:
    kind = spec.get("kind")
    if kind == "map":
        um = spec.get("units_map") or {}
        # preserve the function's own key order from discovery where possible
        keys = dict_keys or list(um.keys())
        # include any keys the agent added that discovery missed
        for k in um:
            if k not in keys:
                keys.append(k)
        body = ", ".join(f"{k!r}: {_lit(um.get(k))}" for k in keys)
        return "{" + body + "}"
    if kind == "list":
        ul = spec.get("units_list") or []
        return "(" + ", ".join(_lit(u) for u in ul) + (",)" if len(ul) == 1 else ")")
    if kind == "scalar":
        su = spec.get("scalar_unit")
        # a genuinely scalar dimensionless result keeps the corpus's 'dimensionless'
        # token (not None, which is reserved for non-dimensional dict/tuple leaves).
        if su is None or su == "":
            return "'dimensionless'"
        return repr(str(su))
    raise ValueError(f"unknown kind {kind!r} for {spec.get('name')}")


def line_starts(text: str) -> list[int]:
    offs = [0]
    for ch in text:
        offs.append(offs[-1] + 1)
    # we actually need per-line starts:
    starts = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            starts.append(i + 1)
    return starts


def node_span(starts: list[int], node) -> tuple[int, int]:
    s = starts[node.lineno - 1] + node.col_offset
    e = starts[node.end_lineno - 1] + node.end_col_offset
    return s, e


def main(specs_path: str) -> int:
    specs = json.load(io.open(specs_path, encoding="utf-8"))
    if isinstance(specs, dict):
        specs = specs.get("results") or specs.get("result", {}).get("results") or []
    by_name = {s["name"]: s for s in specs}

    wl = json.load(io.open(WORKLIST, encoding="utf-8"))
    wl_by_name = {r["name"]: r for r in wl}

    src = io.open(SRC, encoding="utf-8").read()
    tree = ast.parse(src)
    starts = line_starts(src)

    edits: list[tuple[int, int, str]] = []
    applied = 0
    missing = []
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        if fn.name not in by_name:
            continue
        call = None
        for d in fn.decorator_list:
            if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units":
                call = d
                break
        if call is None:
            missing.append(fn.name)
            continue
        spec = by_name[fn.name]
        row = wl_by_name.get(fn.name, {})
        new_ret = render_return(spec, list(row.get("dict_keys") or []), list(row.get("tuple_arity") or []))

        cs, ce = node_span(starts, call)
        call_src = src[cs:ce]
        seg_check = ast.get_source_segment(src, call)
        if call_src != seg_check:
            raise RuntimeError(f"{fn.name}: span/segment mismatch (offset drift) — refusing to edit")
        new_call = call_src

        # 1) remove an interim `_returns=...` keyword (with its leading comma/space)
        kw_ret = kw_rets = None
        for kw in call.keywords:
            if kw.arg == "_returns":
                kw_rets = kw
            elif kw.arg == "_return":
                kw_ret = kw
        if kw_rets is not None:
            rs, re_ = node_span(starts, kw_rets.value)
            seg = src[rs:re_]
            frag = f"_returns={seg}"
            idx = new_call.find(frag)
            if idx == -1:
                raise RuntimeError(f"{fn.name}: could not locate _returns fragment")
            # eat a preceding comma + whitespace
            j = idx
            k = idx + len(frag)
            pre = new_call.rfind(",", 0, j)
            if pre != -1 and new_call[pre:j].strip() == "":
                j = pre
            new_call = new_call[:j] + new_call[k:]

        # 2) replace or insert `_return=...`
        if kw_ret is not None:
            rs, re_ = node_span(starts, kw_ret.value)
            seg = src[rs:re_]
            frag = f"_return={seg}"
            idx = new_call.find(frag)
            if idx == -1:
                raise RuntimeError(f"{fn.name}: could not locate _return fragment {frag!r}")
            new_call = new_call[:idx] + f"_return={new_ret}" + new_call[idx + len(frag):]
        else:
            # insert before the final ')'
            rp = new_call.rfind(")")
            inner = new_call[:rp].rstrip()
            sep = "" if inner.endswith("(") else ", "
            new_call = inner + sep + f"_return={new_ret}" + new_call[rp:]

        if new_call != call_src:
            edits.append((cs, ce, new_call))
            applied += 1

    # apply edits in reverse offset order
    for cs, ce, txt in sorted(edits, key=lambda t: t[0], reverse=True):
        src = src[:cs] + txt + src[ce:]

    # validate
    ast.parse(src)
    io.open(SRC, "w", encoding="utf-8", newline="").write(src)

    print(f"applied {applied} decorator rewrites")
    if missing:
        print(f"MISSING enforce_units call: {missing}")
    not_in_specs = [r["name"] for r in wl if r["name"] not in by_name]
    if not_in_specs:
        print(f"WARNING: {len(not_in_specs)} worklist funcs had NO spec (left unchanged): {not_in_specs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "data/physics/_return_specs_merged.json"))
