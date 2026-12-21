"""Deterministic integrator for the calculus-first oracle upgrade.

Reads a JSON spec of in-place upgrades + new additions, applies them to a
STAGING copy of the oracle, verifies EVERY touched function by executing its
test snippet against the staged module (so SymPy/callable inputs are fine),
runs the global structural validation, and ONLY with --apply (and zero
problems) atomically promotes staging to the live file (after backing up .prev).

Spec JSON:
{
  "upgrades": [
    {"name": str,
     "old":  str,   # EXACT current source (incl docstring + trailing '# check:'), must match the file once
     "new":  str,   # full replacement source (docstring fields preserved + inline '# check:')
     "test": str}   # python; namespace has m (staged module), np, sp, math, const, integrate; assert/raise on fail
  ],
  "additions": [
    {"name": str, "source": str, "test": str}
  ]
}

Usage:
  .venv/Scripts/python.exe apply_upgrades.py <spec.json>          # dry run (stages + verifies, no promote)
  .venv/Scripts/python.exe apply_upgrades.py <spec.json> --apply  # promote to live if zero problems
"""
import ast, importlib.util, json, math, os, re, shutil, sys, traceback
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import sympy as sp
from scipy import constants as const
from scipy import integrate

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
LIVE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")
STAGE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.staging.py")
STRUCT_FIELDS = ["domain:", "subdomain:", "function:", "y_as_x:", ":return:"]


def main(spec_path, apply=False):
    spec = json.load(open(spec_path, encoding="utf-8"))
    src = open(LIVE, encoding="utf-8").read()
    n_before = len([n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)])
    problems = []

    # 1) in-place upgrades — exact match, count must be exactly 1
    for up in spec.get("upgrades", []):
        old, new = up["old"], up["new"]
        c = src.count(old)
        if c != 1:
            problems.append(f"upgrade {up['name']}: 'old' matched {c}x (need exactly 1)")
            continue
        src = src.replace(old, new)

    # 2) additions — append, refusing name collisions / dups
    existing = {n.name for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}
    add_blocks = []
    for ad in spec.get("additions", []):
        if ad["name"] in existing:
            problems.append(f"addition {ad['name']}: name already present")
            continue
        existing.add(ad["name"])
        add_blocks.append(ad["source"].strip())
    if add_blocks:
        src += ("\n\n\n# " + "=" * 78 +
                "\n# CALCULUS-FIRST ADDITIONS\n# " + "=" * 78 + "\n\n" +
                "\n\n\n".join(add_blocks) + "\n")

    open(STAGE, "w", encoding="utf-8").write(src)

    # 3) structural validation over the whole staged file
    tree = ast.parse(src)
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    names = [f.name for f in funcs]
    nameset = set(names)
    dups = sorted({n for n in names if names.count(n) > 1})
    if dups:
        problems.append(f"duplicate function names: {dups}")
    for f in funcs:
        doc = ast.get_docstring(f) or ""
        for fld in STRUCT_FIELDS:
            if fld not in doc:
                problems.append(f"{f.name}: missing docstring field {fld}")
    dangle = set()
    for f in funcs:
        doc = ast.get_docstring(f) or ""
        mm = re.search(r"y_as_x:\s*(\[[^\]]*\])", doc)
        if mm:
            for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", mm.group(1)):
                t = a or b
                if t and t not in nameset:
                    dangle.add(t)
    if dangle:
        problems.append(f"dangling y_as_x targets: {sorted(dangle)[:20]}")

    # 4) import staged module
    m = None
    try:
        s = importlib.util.spec_from_file_location("phys_stage", STAGE)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
    except Exception:
        problems.append("staged import FAILED:\n" + traceback.format_exc())

    # 5) execute every test snippet against the staged module
    npass = nfail = 0
    if m is not None:
        ns_base = dict(m.__dict__)  # expose oracle globals (G, c, hbar, ...) + all functions to tests
        ns_base.update({"m": m, "np": np, "sp": sp, "math": math, "const": const, "integrate": integrate})
        for item in spec.get("upgrades", []) + spec.get("additions", []):
            test = (item.get("test") or "").strip()
            if not test:
                problems.append(f"{item['name']}: no test snippet")
                nfail += 1
                continue
            try:
                exec(compile(test, f"<test:{item['name']}>", "exec"), dict(ns_base))
                npass += 1
                print(f"  [PASS] {item['name']}")
            except Exception:
                nfail += 1
                tb = traceback.format_exc()
                print(f"  [FAIL] {item['name']}\n        " + tb.replace("\n", "\n        ").rstrip())
                problems.append(f"{item['name']}: test FAILED")

    print(f"\nfunctions: {n_before} -> {len(funcs)} (delta {len(funcs) - n_before})")
    print(f"tests: {npass} pass / {nfail} fail")
    print(f"problems: {len(problems)}")
    for p in problems[:40]:
        print("  -", p.split(chr(10))[0])

    if apply and not problems:
        shutil.copyfile(LIVE, LIVE + ".prev")
        shutil.move(STAGE, LIVE)
        print(f"\nAPPLIED to live oracle: {len(funcs)} functions. Previous saved as physics_functions_01-06-2026.py.prev")
    elif apply:
        print("\nNOT APPLIED — fix problems first. Staging left at .staging.py for inspection.")
    else:
        print("\nDRY RUN — staging written; rerun with --apply to promote to live.")
    return len(problems) == 0


if __name__ == "__main__":
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    spec_path = pos[0] if pos else os.path.join(ROOT, "physics_plan_start", "_upgrade", "upgrades.json")
    ok = main(spec_path, apply="--apply" in sys.argv)
    sys.exit(0 if ok else 1)
