"""Collect repaired gap functions from _scratch/gaps_repair/*.new.py into an
additions spec (collision-checked against the current live oracle)."""
import ast, glob, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
RDIR = os.path.join(UP, "_scratch", "gaps_repair")
LIVE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")

live_names = {n.name for n in ast.parse(open(LIVE, encoding="utf-8").read()).body if isinstance(n, ast.FunctionDef)}
additions, collisions, issues = [], [], []
for f in sorted(glob.glob(os.path.join(RDIR, "*.new.py"))):
    name = os.path.basename(f)[:-len(".new.py")]
    new = open(f, encoding="utf-8").read()
    tf = os.path.join(RDIR, name + ".test.py")
    test = open(tf, encoding="utf-8").read() if os.path.exists(tf) else ""
    try:
        defs = [n.name for n in ast.parse(new).body if isinstance(n, ast.FunctionDef)]
        if defs and name not in defs and len(defs) == 1:
            new = re.sub(r"\b" + re.escape(defs[0]) + r"\b", name, new)
            test = re.sub(r"\b" + re.escape(defs[0]) + r"\b", name, test)
    except Exception as e:
        issues.append(f"parse {name}: {e}")
        continue
    if name in live_names:
        collisions.append(name)
        continue
    if not test:
        issues.append("no test: " + name)
    additions.append({"name": name, "source": new, "test": test})
json.dump({"upgrades": [], "additions": additions},
          open(os.path.join(UP, "additions_repair.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"repaired functions collected: {len(additions)}; collisions: {collisions}; issues: {issues}")
for a in additions:
    print("   +", a["name"])
