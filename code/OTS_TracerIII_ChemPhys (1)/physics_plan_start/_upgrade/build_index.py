"""Build a machine-readable index of every top-level function in the physics
oracle file: name, line range, domain/subdomain/description (from docstring),
arg names, and whether it carries an inline '# check:' (gap-fill marker).

Outputs:
  _upgrade/function_index.json   - full per-function index
  _upgrade/chunks.json           - contiguous chunk boundaries for the audit fan-out
Prints a domain histogram and the chunk table.
"""
import ast, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'C:\Users\ISR831\Documents\git\tracer-iii'
SRC = os.path.join(ROOT, 'data', 'File', 'physics_functions_01-06-2026.py')
OUT = os.path.join(ROOT, 'physics_plan_start', '_upgrade')
os.makedirs(OUT, exist_ok=True)

src = open(SRC, encoding='utf-8').read()
lines = src.splitlines()
tree = ast.parse(src)
funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]


def field(doc, key):
    m = re.search(rf"{key}:\s*(.+)", doc)
    return m.group(1).strip() if m else ""


index = []
for f in funcs:
    doc = ast.get_docstring(f) or ""
    start = f.lineno                      # 'def' line (1-based)
    end = f.end_lineno                    # last line of body (1-based, inclusive)
    body_src = "\n".join(lines[start - 1:end])
    index.append({
        "name": f.name,
        "start": start,
        "end": end,
        "nlines": end - start + 1,
        "domain": field(doc, "domain"),
        "subdomain": field(doc, "subdomain"),
        "function": field(doc, "function"),
        "args": [a.arg for a in f.args.args],
        "has_check": "# check:" in body_src,
    })

json.dump(index, open(os.path.join(OUT, "function_index.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)

# domain histogram (parsed from docstring domain field)
hist = {}
for it in index:
    d = it["domain"] or "(none)"
    hist[d] = hist.get(d, 0) + 1
print(f"total functions: {len(index)}")
print(f"with inline '# check:' (gap-fill set): {sum(it['has_check'] for it in index)}")
print("\nDOMAIN HISTOGRAM (from docstrings):")
for d, n in sorted(hist.items(), key=lambda kv: -kv[1]):
    print(f"  {n:4d}  {d}")

# contiguous chunks of ~TARGET functions, snapped so each chunk spans whole funcs.
TARGET = 130
chunks = []
i = 0
while i < len(index):
    grp = index[i:i + TARGET]
    chunks.append({
        "chunk_id": len(chunks) + 1,
        "first_func": grp[0]["name"],
        "last_func": grp[-1]["name"],
        "read_start": grp[0]["start"],
        "read_end": grp[-1]["end"],
        "n_funcs": len(grp),
        "func_names": [g["name"] for g in grp],
    })
    i += TARGET

json.dump(chunks, open(os.path.join(OUT, "chunks.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)
print(f"\nCHUNKS ({len(chunks)} total, ~{TARGET} funcs each):")
for c in chunks:
    print(f"  #{c['chunk_id']:2d}  lines {c['read_start']:6d}-{c['read_end']:6d}  "
          f"({c['n_funcs']} funcs)  {c['first_func']} .. {c['last_func']}")