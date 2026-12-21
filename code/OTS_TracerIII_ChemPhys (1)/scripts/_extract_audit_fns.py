"""Extract full source + current @enforce_units decoration for every function named in
the unit-audit change list. No import of the physics module (avoids side effects); pure AST.

Outputs:
  data/File/_audit_fn_sources.json   {fn_name: {"src": <full source incl decorators>,
                                                "decl": {"_return": <repr|None>,
                                                         "params": {p: <unit str>}}}}
"""
import ast, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
PYFILE = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
CHANGES = ROOT / "data" / "File" / "_unit_changes_final.json"
OUT = ROOT / "data" / "File" / "_audit_fn_sources.json"

src_text = PYFILE.read_text(encoding="utf-8")
src_lines = src_text.splitlines(keepends=True)
tree = ast.parse(src_text)

changes = json.loads(CHANGES.read_text(encoding="utf-8"))
wanted = sorted({c["function"] for c in changes})


def literal(node):
    """Best-effort: turn an AST literal into a python value, else the source segment."""
    try:
        return ast.literal_eval(node)
    except Exception:
        try:
            return ast.unparse(node)
        except Exception:
            return "<unparseable>"


def parse_enforce(dec):
    """If decorator is enforce_units(...), return {'_return':..., 'params':{...}}."""
    if not (isinstance(dec, ast.Call) and getattr(dec.func, "id", None) == "enforce_units"):
        return None
    out = {"_return": None, "params": {}}
    for kw in dec.keywords:
        if kw.arg == "_return":
            out["_return"] = literal(kw.value)
        elif kw.arg is None:
            # **something splat — rare; record marker
            out["params"]["**splat"] = ast.unparse(kw.value)
        else:
            out["params"][kw.arg] = literal(kw.value)
    # positional _return (first positional)
    if dec.args:
        out["_return"] = literal(dec.args[0])
    return out


result = {}
for node in tree.body:
    if not isinstance(node, ast.FunctionDef):
        continue
    if node.name not in wanted:
        continue
    start = (node.decorator_list[0].lineno if node.decorator_list else node.lineno) - 1
    end = node.end_lineno
    full_src = "".join(src_lines[start:end])
    decl = None
    for dec in node.decorator_list:
        d = parse_enforce(dec)
        if d is not None:
            decl = d
            break
    result[node.name] = {"src": full_src, "decl": decl, "lineno": node.lineno}

missing = sorted(set(wanted) - set(result))
OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
print(f"wanted={len(wanted)} extracted={len(result)} missing={len(missing)}")
if missing:
    print("MISSING:", missing)
# sanity: total source chars
print("total_src_chars=", sum(len(v["src"]) for v in result.values()))
