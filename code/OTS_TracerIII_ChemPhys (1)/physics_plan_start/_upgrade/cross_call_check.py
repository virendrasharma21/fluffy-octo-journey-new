"""Static safety check: did any upgraded function's signature change break a
caller elsewhere in the oracle? Finds call sites of upgraded functions inside
other functions and flags positional/keyword arg-count mismatches vs the new signature."""
import ast, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
LIVE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")

fnd = {"ricci_scalar_schwarzschild", "geodesic_equation", "young_equation_contact_angle"}
wave1 = {u["name"] for u in json.load(open(os.path.join(UP, "upgrades_wave1_patched.json"), encoding="utf-8"))["upgrades"]
         if u["name"] != "header_astro_constants"}
upgraded = fnd | wave1

tree = ast.parse(open(LIVE, encoding="utf-8").read())
funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}


def sig(n):
    a = funcs[n].args
    n_req = len(a.args) - len(a.defaults)
    n_pos = len(a.args)
    has_var = a.vararg is not None or a.kwarg is not None
    return n_req, n_pos, has_var


issues, edges = [], []
for caller, node in funcs.items():
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id in upgraded and sub.func.id != caller:
            callee = sub.func.id
            npos, nkw = len(sub.args), len(sub.keywords)
            edges.append((caller, callee))
            n_req, n_pos, has_var = sig(callee)
            starred = any(isinstance(a, ast.Starred) for a in sub.args)
            if not has_var and not starred and (npos + nkw < n_req or npos > n_pos):
                issues.append((caller, callee, npos, nkw, n_req, n_pos, sub.lineno))

print(f"upgraded functions: {len(upgraded)}")
print(f"cross-call edges into upgraded functions: {len(edges)}")
for c, ce in sorted(set(edges)):
    print(f"   {c} -> {ce}")
print(f"\nARG-COUNT MISMATCHES (potential breakage): {len(issues)}")
for c, ce, np_, nk, r, p, ln in issues:
    print(f"  line {ln}: {c} calls {ce}(): passes {np_} pos + {nk} kw, signature needs {r}..{p}")
