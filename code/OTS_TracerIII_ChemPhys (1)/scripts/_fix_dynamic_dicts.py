"""Give the 4 dynamic dict-returning functions a proper per-output `_return`
(nested leaves addressed with dotted paths matching _gt_leaves)."""
import ast, io, sys

SRC = "data/File/physics_functions_01-06-2026.py"

FIXES = {
    "momentum_conservation_by_axis":
        "{'x.dp_dt': 'N', 'x.conserved': None, 'y.dp_dt': 'N', 'y.conserved': None, "
        "'z.dp_dt': 'N', 'z.conserved': None}",
    "angular_momentum_conservation_by_axis":
        "{'x.dL_dt': 'N*m', 'x.conserved': None, 'y.dL_dt': 'N*m', 'y.conserved': None, "
        "'z.dL_dt': 'N*m', 'z.conserved': None}",
    "flrw_einstein_tensor_friedmann":
        "{'G_tt': '1/s^2', 'G_xx': '1/m^2', 'H': '1/s', 'friedmann_residual': None, "
        "'acceleration_residual': None}",
    "topo_hofstadter_spectrum_chern_numbers":
        "{'flux': None, 'q': None, 'band_edges': 'eV', 'energy_min': 'eV', 'energy_max': 'eV', "
        "'chern_numbers': None, 'chern_sum': None, 'open_gaps': None, 'gap_chern': None, "
        "'selected_chern': None}",
}


def line_starts(text):
    starts = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            starts.append(i + 1)
    return starts


def span(starts, node):
    return (starts[node.lineno - 1] + node.col_offset,
            starts[node.end_lineno - 1] + node.end_col_offset)


src = io.open(SRC, encoding="utf-8").read()
tree = ast.parse(src)
starts = line_starts(src)
edits, done = [], set()
for fn in tree.body:
    if not isinstance(fn, ast.FunctionDef) or fn.name not in FIXES:
        continue
    call = next((d for d in fn.decorator_list
                 if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "enforce_units"), None)
    kw = next((k for k in (call.keywords if call else []) if k.arg == "_return"), None)
    if kw is None:
        print("WARN no _return:", fn.name); continue
    s, e = span(starts, kw.value)
    if src[s:e] != ast.get_source_segment(src, kw.value):
        raise RuntimeError(f"{fn.name}: span mismatch")
    edits.append((s, e, FIXES[fn.name])); done.add(fn.name)

for s, e, txt in sorted(edits, key=lambda t: t[0], reverse=True):
    src = src[:s] + txt + src[e:]
ast.parse(src)
io.open(SRC, "w", encoding="utf-8", newline="").write(src)
print(f"applied {len(edits)} dynamic-dict fixes; missing={set(FIXES) - done}")
