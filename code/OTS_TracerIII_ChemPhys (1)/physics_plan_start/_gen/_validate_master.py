import ast, importlib.util, sys, re
sys.stdout.reconfigure(encoding='utf-8')
P = r'C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py'
src = open(P, encoding='utf-8').read()
tree = ast.parse(src)
funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
names = {f.name for f in funcs}
print('functions:', len(funcs))
print('unique names:', len(names), '(duplicates:', len(funcs) - len(names), ')')

# structural completeness across ALL functions
struct = 0
for f in funcs:
    doc = ast.get_docstring(f) or ''
    for fld in ['domain:', 'subdomain:', 'function:', 'y_as_x:', ':return:']:
        if fld not in doc:
            struct += 1
            if struct <= 10: print('  missing', fld, 'in', f.name)
print('structural field issues:', struct)

# full dangling y_as_x sweep
dangle = {}
for f in funcs:
    doc = ast.get_docstring(f) or ''
    mm = re.search(r"y_as_x:\s*(\[[^\]]*\])", doc)
    if mm:
        for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", mm.group(1)):
            t = a or b
            if t and t not in names:
                dangle.setdefault(t, []).append(f.name)
print('dangling y_as_x targets:', len(dangle))
for t, srcs in list(dangle.items())[:20]:
    print('  -', t, '<-', srcs[:3])

# import the real master module
spec = importlib.util.spec_from_file_location('phys_master', P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
callable_fns = [n for n in dir(m) if callable(getattr(m, n)) and not n.startswith('_')]
print('module imported OK; callable public names:', len(callable_fns))
print('VERDICT:', 'PASS' if struct == 0 and len(dangle) == 0 and len(funcs) - len(names) == 0 else 'REVIEW')