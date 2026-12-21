"""Find decorated functions whose RUNTIME return is a dict/tuple but reached via a
variable / call / comprehension (so the literal-only discovery missed them). These are
candidates that may need a per-output `_return` instead of a scalar one."""
import ast, io, json

src = io.open("data/File/physics_functions_01-06-2026.py", encoding="utf-8").read()
tree = ast.parse(src)
literal_multi = {r["name"] for r in json.load(io.open("data/physics/_multi_output_worklist.json", encoding="utf-8"))}

# library calls that return a tuple/multiple values
TUPLE_CALLS = {"welch", "eig", "eigh", "eigvals", "eigvalsh", "svd", "qr", "lstsq",
               "meshgrid", "histogram", "curve_fit", "polyfit", "find_peaks", "periodogram",
               "linregress", "leastsq", "stft", "spectrogram"}


def deco(fn):
    for d in fn.decorator_list:
        if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units":
            return d
    return None


def call_name(node):
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


rows = []
for fn in tree.body:
    if not isinstance(fn, ast.FunctionDef):
        continue
    call = deco(fn)
    if call is None or fn.name in literal_multi:
        continue
    # variables assigned a dict/tuple/list literal in the body
    assigned = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign):
            v = n.value
            kind = ("dict" if isinstance(v, (ast.Dict, ast.DictComp))
                    else "tuple" if isinstance(v, (ast.Tuple, ast.List, ast.ListComp, ast.GeneratorExp))
                    else None)
            if kind:
                for tgt in n.targets:
                    if isinstance(tgt, ast.Name):
                        assigned[tgt.id] = kind
    shape = None
    for n in ast.walk(fn):
        if isinstance(n, ast.Return) and n.value is not None:
            v = n.value
            if isinstance(v, (ast.Dict, ast.DictComp)):
                shape = "dict"
            elif isinstance(v, ast.Name) and v.id in assigned:
                shape = assigned[v.id]
            elif isinstance(v, ast.Call) and call_name(v) in TUPLE_CALLS:
                shape = "tuple"
            if shape:
                break
    if shape:
        ret = None
        for kw in call.keywords:
            if kw.arg == "_return":
                ret = ast.unparse(kw.value)
        # scalar-declared (string/dimensionless/None) is the broadcast-risk case
        scalar_decl = not (ret and (ret.strip().startswith("{") or ret.strip().startswith("(")))
        rows.append({"name": fn.name, "lineno": fn.lineno, "shape": shape,
                     "declared_return": ret, "scalar_declared": scalar_decl})

io.open("data/physics/_dynamic_multi.json", "w", encoding="utf-8").write(json.dumps(rows, indent=1, ensure_ascii=False))
n_scalar = sum(1 for r in rows if r["scalar_declared"])
print(f"dynamic multi-output (missed by literal discovery): {len(rows)}")
print(f"  of which still scalar-declared (need per-output _return): {n_scalar}")
for r in rows[:40]:
    print(f"  {'SCALAR' if r['scalar_declared'] else 'multi '} {r['name']} [{r['shape']}] _return={r['declared_return']}")
