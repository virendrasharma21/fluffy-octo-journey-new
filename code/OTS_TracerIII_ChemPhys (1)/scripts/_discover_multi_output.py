"""Deterministic discovery of multi-output (dict/tuple-return) functions in the
physics corpus, for the per-output `_return` unit refactor. Writes a worklist JSON."""
from __future__ import annotations
import ast
import io
import json
import sys

PATH = "data/File/physics_functions_01-06-2026.py"
OUT = "data/physics/_multi_output_worklist.json"


def deco_call(fn):
    for d in fn.decorator_list:
        if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units":
            return d
    return None


def kw_val(call, name):
    for kw in call.keywords:
        if kw.arg == name:
            return kw.value
    return None


def classify_returns(fn):
    shapes = []
    dict_keys = set()
    arity = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Return) and node.value is not None:
            v = node.value
            if isinstance(v, ast.Dict):
                shapes.append("dict")
                for k in v.keys:
                    if isinstance(k, ast.Constant):
                        dict_keys.add(k.value)
            elif isinstance(v, ast.Tuple):
                shapes.append("tuple")
                arity.add(len(v.elts))
    if "dict" in shapes:
        return "dict", sorted(dict_keys), sorted(arity)
    if "tuple" in shapes:
        return "tuple", sorted(dict_keys), sorted(arity)
    return "scalar", [], []


def main():
    src = io.open(PATH, encoding="utf-8").read()
    tree = ast.parse(src)
    rows = []
    n_dict = n_tuple = n_scalar = n_decorated = 0
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        call = deco_call(fn)
        if call is None:
            continue
        n_decorated += 1
        shape, keys, arity = classify_returns(fn)
        cur_ret = kw_val(call, "_return")
        cur_rets = kw_val(call, "_returns")
        if shape == "dict":
            n_dict += 1
        elif shape == "tuple":
            n_tuple += 1
        else:
            n_scalar += 1
        if shape in ("dict", "tuple"):
            doc = ast.get_docstring(fn) or ""
            m = doc.find(":return:")
            ret_doc = doc[m:m + 1400] if m >= 0 else ""
            rows.append({
                "name": fn.name,
                "lineno": fn.lineno,
                "shape": shape,
                "dict_keys": keys,
                "tuple_arity": arity,
                "cur_return": ast.get_source_segment(src, cur_ret) if cur_ret is not None else None,
                "cur_returns": ast.get_source_segment(src, cur_rets) if cur_rets is not None else None,
                "return_doc": ret_doc,
                "input_units": {kw.arg: ast.get_source_segment(src, kw.value)
                                for kw in call.keywords if kw.arg not in ("_return", "_returns")},
            })
    io.open(OUT, "w", encoding="utf-8").write(json.dumps(rows, indent=1, ensure_ascii=False))
    n_dict_nokeys = sum(1 for r in rows if r["shape"] == "dict" and not r["dict_keys"])
    print(f"decorated={n_decorated} dict={n_dict} tuple={n_tuple} scalar={n_scalar} rows={len(rows)}")
    print(f"already_have__returns={sum(1 for r in rows if r['cur_returns'])}")
    print(f"dict_returns_with_no_constant_keys={n_dict_nokeys}")
    print("sample:")
    for r in rows[:10]:
        print("  ", r["name"], r["shape"], r["dict_keys"] or f"arity={r['tuple_arity']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
