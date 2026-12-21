"""Build rich per-function shards (name, input units, :return: doc, declared unit)
for the full-corpus adversarial unit audit of the single-output (scalar) functions.
Uses ast.unparse (fast) instead of get_source_segment (which re-splits the source
on every call)."""
import ast, io, json, os

src = io.open("data/File/physics_functions_01-06-2026.py", encoding="utf-8").read()
tree = ast.parse(src)
multi = {r["name"] for r in json.load(io.open("data/physics/_multi_output_worklist.json", encoding="utf-8"))}


def deco(fn):
    for d in fn.decorator_list:
        if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units":
            return d
    return None


rows = []
for fn in tree.body:
    if not isinstance(fn, ast.FunctionDef):
        continue
    call = deco(fn)
    if call is None or fn.name in multi:
        continue
    inp, ret = {}, None
    for kw in call.keywords:
        if kw.arg == "_return":
            ret = ast.unparse(kw.value)
        elif kw.arg:
            inp[kw.arg] = ast.unparse(kw.value)
    doc = ast.get_docstring(fn) or ""
    i = doc.find(":return:")
    rdoc = doc[i:i + 550] if i >= 0 else ""
    rows.append({"name": fn.name, "lineno": fn.lineno, "input_units": inp,
                 "declared_return": ret, "return_doc": rdoc})

os.makedirs("data/physics/_verify_shards", exist_ok=True)
B = 70
shards = [rows[i:i + B] for i in range(0, len(rows), B)]
for k, sh in enumerate(shards):
    io.open(f"data/physics/_verify_shards/shard_{k:03d}.json", "w", encoding="utf-8").write(
        json.dumps(sh, indent=0, ensure_ascii=False))
print(f"scalar funcs={len(rows)} shards={len(shards)} batch={B}")
