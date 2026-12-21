"""Collect the new gap functions agents wrote to _scratch/gaps/*.new.py into an
integrator ADDITIONS spec. Auto-fixes name drift, dedupes, and skips any name that
collides with the live oracle (conservative: additions must not overwrite existing)."""
import ast, glob, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
GAPS = os.path.join(UP, "_scratch", "gaps")
LIVE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")

live_names = {n.name for n in ast.parse(open(LIVE, encoding="utf-8").read()).body if isinstance(n, ast.FunctionDef)}

additions, seen, collisions, dups, issues = [], set(), [], [], []
for f in sorted(glob.glob(os.path.join(GAPS, "*.new.py"))):
    name = os.path.basename(f)[:-len(".new.py")]
    new = open(f, encoding="utf-8").read()
    tf = os.path.join(GAPS, name + ".test.py")
    test = open(tf, encoding="utf-8").read() if os.path.exists(tf) else ""
    if not test:
        issues.append("no test: " + name)
    # name-drift autofix (file name is canonical)
    try:
        defs = [n.name for n in ast.parse(new).body if isinstance(n, ast.FunctionDef)]
    except Exception as e:
        issues.append(f"parse error {name}: {e}")
        continue
    if defs and name not in defs and len(defs) == 1:
        new = re.sub(r"\b" + re.escape(defs[0]) + r"\b", name, new)
        test = re.sub(r"\b" + re.escape(defs[0]) + r"\b", name, test)
    if name in live_names:
        collisions.append(name)
        continue
    if name in seen:
        dups.append(name)
        continue
    seen.add(name)
    additions.append({"name": name, "source": new, "test": test})

json.dump({"upgrades": [], "additions": additions},
          open(os.path.join(UP, "additions_gaps.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"collected {len(additions)} new functions for addition")
print(f"collisions with live oracle (skipped): {len(collisions)} -> {collisions[:20]}")
print(f"duplicate names among gaps (skipped): {len(dups)} -> {dups[:20]}")
for i in issues[:20]:
    print("   !", i)
