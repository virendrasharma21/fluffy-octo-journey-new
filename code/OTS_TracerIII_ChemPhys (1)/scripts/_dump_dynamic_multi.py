"""Dump the return construction + :return: docstring + input units for the dynamic
multi-output functions, so per-output units can be assigned."""
import ast, io, json

src = io.open("data/File/physics_functions_01-06-2026.py", encoding="utf-8").read()
tree = ast.parse(src)
rows = json.load(io.open("data/physics/_dynamic_multi.json", encoding="utf-8"))
targets = {r["name"]: r for r in rows if r.get("scalar_declared")}
fns = {fn.name: fn for fn in tree.body if isinstance(fn, ast.FunctionDef)}

for name, meta in targets.items():
    fn = fns[name]
    # the assigned dict/tuple bound to the returned name, or the returned tuple
    construction = []
    assigned = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Dict, ast.Tuple, ast.List, ast.DictComp)):
            for tgt in n.targets:
                if isinstance(tgt, ast.Name):
                    assigned[tgt.id] = ast.unparse(n.value)
    for n in ast.walk(fn):
        if isinstance(n, ast.Return) and n.value is not None:
            v = n.value
            if isinstance(v, ast.Name) and v.id in assigned:
                construction.append(assigned[v.id])
            else:
                construction.append(ast.unparse(v))
    doc = ast.get_docstring(fn) or ""
    i = doc.find(":return:")
    rdoc = doc[i:i + 700] if i >= 0 else ""
    # input units from decorator
    inp = {}
    for d in fn.decorator_list:
        if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units":
            for kw in d.keywords:
                if kw.arg and kw.arg != "_return":
                    inp[kw.arg] = ast.unparse(kw.value)
    print("=" * 70)
    print(f"{name}  [{meta['shape']}]  declared _return={meta['declared_return']}")
    print("INPUT_UNITS:", inp)
    print("RETURN_CONSTRUCTION:", " | ".join(c[:300] for c in construction[:3]))
    print("RETURN_DOC:", rdoc.replace("\n", " ")[:680])
