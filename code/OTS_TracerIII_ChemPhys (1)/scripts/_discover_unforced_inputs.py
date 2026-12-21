"""Find decorated functions whose OUTPUT is forced (_return present & not None) but
which have one or more INPUT parameters left undeclared in @enforce_units. These are
the bgk_relaxation class: a forced output resting on unforced inputs, so the output
unit is not fully derivable from the declared inputs. Emit a sharded worklist."""
import ast, io, json, os

SRC = "data/File/physics_functions_01-06-2026.py"
src = io.open(SRC, encoding="utf-8").read()
tree = ast.parse(src)
SKIP_PARAMS = {"units", "self", "cls"}


def deco(fn):
    for d in fn.decorator_list:
        if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units":
            return d
    return None


def param_doc(doc, p):
    key = f":param {p}:"
    i = doc.find(key)
    if i < 0:
        return ""
    j = doc.find(":param ", i + 1)
    k = doc.find(":return:", i + 1)
    end = min(x for x in (j, k, i + 400) if x > 0) if (j > 0 or k > 0) else i + 400
    return doc[i:end].replace("\n", " ").strip()[:380]


rows = []
for fn in tree.body:
    if not isinstance(fn, ast.FunctionDef):
        continue
    call = deco(fn)
    if call is None:
        continue
    # forced output?  _return present and not the literal None
    ret_node = next((kw.value for kw in call.keywords if kw.arg == "_return"), None)
    forced = ret_node is not None and not (isinstance(ret_node, ast.Constant) and ret_node.value is None)
    if not forced:
        continue
    declared = {kw.arg for kw in call.keywords if kw.arg and kw.arg != "_return"}
    # signature params (positional/keyword), with defaults & annotations
    a = fn.args
    pos = a.posonlyargs + a.args + a.kwonlyargs
    defaults = {}
    # map kwonly defaults
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        if d is not None:
            defaults[arg.arg] = ast.unparse(d)
    # positional defaults align to the tail of posonly+args
    base = a.posonlyargs + a.args
    for arg, d in zip(base[len(base) - len(a.defaults):], a.defaults):
        defaults[arg.arg] = ast.unparse(d)
    doc = ast.get_docstring(fn) or ""
    undeclared = []
    for arg in pos:
        p = arg.arg
        if p in SKIP_PARAMS or p in declared:
            continue
        undeclared.append({"name": p, "default": defaults.get(p),
                           "annotation": ast.unparse(arg.annotation) if arg.annotation else None,
                           "doc": param_doc(doc, p)})
    if undeclared:
        i = doc.find(":return:")
        rows.append({"name": fn.name, "lineno": fn.lineno,
                     "declared_inputs": {kw.arg: ast.unparse(kw.value) for kw in call.keywords if kw.arg and kw.arg != "_return"},
                     "return_unit": ast.unparse(ret_node),
                     "undeclared": undeclared,
                     "return_doc": (doc[i:i + 400] if i >= 0 else "")})

os.makedirs("data/physics/_unforced_shards", exist_ok=True)
B = 35
shards = [rows[i:i + B] for i in range(0, len(rows), B)]
for k, sh in enumerate(shards):
    io.open(f"data/physics/_unforced_shards/shard_{k:03d}.json", "w", encoding="utf-8").write(
        json.dumps(sh, indent=0, ensure_ascii=False))
io.open("data/physics/_unforced_worklist.json", "w", encoding="utf-8").write(json.dumps(rows, indent=0, ensure_ascii=False))
n_params = sum(len(r["undeclared"]) for r in rows)
print(f"functions with forced output + undeclared inputs: {len(rows)}")
print(f"total undeclared input params: {n_params}")
print(f"shards: {len(shards)} (batch {B})")
print("sample:")
for r in rows[:6]:
    print(f"  {r['name']}: undeclared={[u['name'] for u in r['undeclared']]} return={r['return_unit'][:40]}")
