"""Deterministic sweep: for every @enforce_units function with a simple algebraic body,
compute the dimension of the returned expression from the declared INPUT units and compare
to the declared _return unit. Flags the synchrotron class (e.g. _return='dimensionless' on a
body that is actually m^-3*T^2*K^2). Skips anything it cannot evaluate exactly (no false positives)."""
import ast, importlib.util, json

PATH = r'C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py'
spec = importlib.util.spec_from_file_location('physfns', PATH)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
unit_parse = mod._unit_parse

BASES = ('m', 'kg', 's', 'A', 'K', 'mol', 'rad')
ZERO = (0.0,) * 7
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def scale(a, k): return tuple(x * k for x in a)
def eq(a, b): return all(abs(x - y) < 1e-6 for x, y in zip(a, b))
def eqnr(a, b):  # compare ignoring the radian slot (index 6): radian is physically dimensionless
    return all(abs(x - y) < 1e-6 for x, y in zip(a[:6], b[:6]))
def uses_name(node, names):
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and n.id in names:
            return True
    return False
def fmt(d):
    parts = []
    for n, x in zip(BASES, d):
        if abs(x) > 1e-6:
            xs = int(x) if abs(x - round(x)) < 1e-9 else round(x, 3)
            parts.append(f"{n}^{xs}" if xs != 1 else n)
    return "*".join(parts) if parts else "dimensionless"

class Skip(Exception): pass

def pud(u):
    if not isinstance(u, str): raise Skip()
    _, d = unit_parse(u)
    return tuple(float(x) for x in d)

def evd(node, env):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool): return ZERO
        raise Skip()
    if isinstance(node, ast.Name):
        if node.id in env: return env[node.id]
        raise Skip()
    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, (ast.UAdd, ast.USub)): return evd(node.operand, env)
        raise Skip()
    if isinstance(node, ast.BinOp):
        if isinstance(node.op, ast.Mult): return add(evd(node.left, env), evd(node.right, env))
        if isinstance(node.op, ast.Div): return sub(evd(node.left, env), evd(node.right, env))
        if isinstance(node.op, ast.Pow):
            ex = node.right
            if isinstance(ex, ast.Constant) and isinstance(ex.value, (int, float)):
                return scale(evd(node.left, env), float(ex.value))
            if isinstance(ex, ast.UnaryOp) and isinstance(ex.op, ast.USub) and isinstance(ex.operand, ast.Constant):
                return scale(evd(node.left, env), -float(ex.operand.value))
            raise Skip()
        if isinstance(node.op, (ast.Add, ast.Sub)):
            l = evd(node.left, env); r = evd(node.right, env)
            if not eq(l, r): raise Skip()
            return l
        raise Skip()
    if isinstance(node, ast.Call):
        fn = node.func
        name = fn.attr if isinstance(fn, ast.Attribute) else (fn.id if isinstance(fn, ast.Name) else None)
        if name == 'sqrt': return scale(evd(node.args[0], env), 0.5)
        if name == 'cbrt': return scale(evd(node.args[0], env), 1/3)
        if name in ('abs', 'fabs'): return evd(node.args[0], env)
        if name in ('max', 'min'):
            ds = [evd(a, env) for a in node.args]
            if all(eq(ds[0], x) for x in ds): return ds[0]
            raise Skip()
        if name in ('sin','cos','tan','exp','log','log10','log2','sinh','cosh','tanh',
                    'arctan','arcsin','arccos','atan','asin','acos','expm1','log1p','arctan2','atan2','radians','degrees'):
            for a in node.args:
                if not eq(evd(a, env), ZERO): raise Skip()
            return ZERO
        raise Skip()
    if isinstance(node, ast.Attribute):
        if node.attr in ('pi', 'e', 'euler_gamma', 'tau'): return ZERO
        raise Skip()
    raise Skip()

src = open(PATH, encoding='utf-8').read()
tree = ast.parse(src)
funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}

total_eu = scalar = checked = skipped = 0
flags = []
for name, obj in vars(mod).items():
    iu = getattr(obj, 'input_units', None)
    ru = getattr(obj, 'return_unit', None)
    if iu is None or not hasattr(obj, 'return_unit'): continue
    total_eu += 1
    if not isinstance(ru, str): continue          # dict/tuple multi-output: separate check
    scalar += 1
    fd = funcs.get(name)
    if fd is None: skipped += 1; continue
    try:
        env = {p: pud(u) for p, u in iu.items()}
        ret = None
        for st in fd.body:
            if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant): continue
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                try: env[st.targets[0].id] = evd(st.value, env)
                except Skip: pass
                continue
            if isinstance(st, ast.Return): ret = st.value; break
            raise Skip()
        if ret is None: raise Skip()
        rdim = evd(ret, env)
        ddim = pud(ru)
    except Skip:
        skipped += 1; continue
    except Exception:
        skipped += 1; continue
    checked += 1
    if eqnr(rdim, ddim):
        continue  # consistent once radian is treated as dimensionless
    in_dep = uses_name(ret, set(iu.keys()))
    if not in_dep:
        cat = "CONSTANT-VALUED"        # returns a fixed number; unit is implied, not computed (C25-type, not a unit bug)
    elif eqnr(ddim, ZERO):
        cat = "DIMENSIONLESS-BUT-DIMENSIONAL"   # the synchrotron class
    else:
        cat = "UNIT-MISMATCH"          # input-dependent body whose dim != declared (real bug OR hidden-unit fit coeff)
    flags.append({"fn": name, "line": fd.lineno, "declared_return": ru,
                  "computed_dim": fmt(rdim), "declared_dim": fmt(ddim),
                  "input_dependent": in_dep, "category": cat})

from collections import Counter
cc = Counter(f['category'] for f in flags)
print(f"@enforce_units functions: {total_eu}  | scalar _return: {scalar}  | "
      f"deterministically checked: {checked}  | skipped(complex/uncheckable): {skipped}")
print(f"FLAGS (radian collapsed to dimensionless): {len(flags)}  ->  {dict(cc)}")
order = {"DIMENSIONLESS-BUT-DIMENSIONAL": 0, "UNIT-MISMATCH": 1, "CONSTANT-VALUED": 2}
flags.sort(key=lambda f: (order[f['category']], f['fn']))
for f in flags:
    if f['category'] == 'CONSTANT-VALUED':
        continue  # listed separately below
    print(f"  [{f['category']}] {f['fn']} (line {f['line']}): _return='{f['declared_return']}' but body = {f['computed_dim']}")
print("\nCONSTANT-VALUED (return a fixed number; not a unit bug, but C25 'recalled value' risk):")
print("  " + ", ".join(f['fn'] for f in flags if f['category'] == 'CONSTANT-VALUED'))
json.dump(flags, open(r'C:\Users\ISR831\Documents\git\tracer-iii\scripts\_return_dim_flags.json', 'w'), indent=1)
