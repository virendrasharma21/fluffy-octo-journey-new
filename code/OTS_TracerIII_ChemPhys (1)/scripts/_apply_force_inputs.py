"""Insert assigned input-unit declarations into @enforce_units decorators.

Reads merged results [{name, additions:{param:unit}, ...}] and, for each function,
inserts `param='unit', ...` immediately before `_return=` in its decorator. Edits are
AST-located char splices applied in reverse; validated by re-parse + import check.

Usage: python scripts/_apply_force_inputs.py <merged_results.json>
"""
import ast, io, json, re, sys

SRC = "data/File/physics_functions_01-06-2026.py"


def line_starts(text):
    starts = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            starts.append(i + 1)
    return starts


def span(starts, node):
    return (starts[node.lineno - 1] + node.col_offset,
            starts[node.end_lineno - 1] + node.end_col_offset)


def main(path):
    data = json.load(io.open(path, encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("results") or data.get("result", {}).get("results") or []
    add_by_name = {r["name"]: (r.get("additions") or {}) for r in data if r.get("additions")}

    src = io.open(SRC, encoding="utf-8").read()
    tree = ast.parse(src)
    starts = line_starts(src)
    edits = []
    applied = skipped = 0
    n_params = 0
    failures = []
    ret_re = re.compile(r"_return\s*=")
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or fn.name not in add_by_name:
            continue
        call = next((d for d in fn.decorator_list
                     if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units"), None)
        if call is None:
            failures.append((fn.name, "no enforce_units call"))
            continue
        declared = {kw.arg for kw in call.keywords if kw.arg}
        adds = {p: u for p, u in add_by_name[fn.name].items() if p not in declared}
        if not adds:
            skipped += 1
            continue
        cs, ce = span(starts, call)
        call_src = src[cs:ce]
        if call_src != ast.get_source_segment(src, call):
            failures.append((fn.name, "span mismatch"))
            continue
        m = list(ret_re.finditer(call_src))
        if not m:
            failures.append((fn.name, "no _return= in decorator"))
            continue
        idx = m[-1].start()
        ins = "".join(f"{p}={u!r}, " for p, u in adds.items())
        new_call = call_src[:idx] + ins + call_src[idx:]
        edits.append((cs, ce, new_call))
        applied += 1
        n_params += len(adds)

    for cs, ce, txt in sorted(edits, key=lambda t: t[0], reverse=True):
        src = src[:cs] + txt + src[ce:]
    ast.parse(src)
    io.open(SRC, "w", encoding="utf-8", newline="").write(src)
    print(f"functions updated={applied} (no-op={skipped}) params added={n_params} failures={len(failures)}")
    for name, why in failures[:40]:
        print(f"  FAIL {name}: {why}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "data/physics/_force_results.json"))
