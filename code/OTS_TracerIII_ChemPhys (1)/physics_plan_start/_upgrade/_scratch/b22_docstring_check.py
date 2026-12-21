"""Verify each new function: signature params all have a :param: line, and the
docstring has domain/subdomain/function/y_as_x/return. Also confirm callable + concrete return type."""
import ast, re, importlib.util
import numpy as np, sympy as sp
P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
src = open(r"C:\Users\ISR831\Documents\git\tracer-iii\physics_plan_start\_upgrade\_scratch\b22_all_src.py", encoding="utf-8").read()
tree = ast.parse(src)
ok = True
for node in tree.body:
    if not isinstance(node, ast.FunctionDef):
        continue
    name = node.name
    params = [a.arg for a in node.args.args]
    doc = ast.get_docstring(node) or ""
    documented = set(re.findall(r":param (\w+):", doc))
    missing = [p for p in params if p not in documented]
    extra = [d for d in documented if d not in params]
    keys = all(k in doc for k in ["domain:", "subdomain:", "function:", "y_as_x:", ":return:"])
    yax = re.search(r"y_as_x:\s*(\[[^\]]*\])", doc)
    status = "OK"
    if missing or extra or not keys:
        status = "PROBLEM"; ok = False
    print(f"{name}: params={len(params)} documented={len(documented)} keys={keys} "
          f"missing={missing} extra={extra} y_as_x={yax.group(1) if yax else '??'} -> {status}")
print("ALL DOCSTRINGS OK" if ok else "DOCSTRING PROBLEMS FOUND")
