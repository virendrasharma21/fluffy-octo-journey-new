"""Collect wave-3 upgrades from the .new.py/.test.py files agents wrote to
_scratch/wave3/ (file-based delivery, robust to structured-output failure).
Auto-fixes name drift, joins exact old_source, reports any still-missing."""
import ast, glob, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
W3 = os.path.join(UP, "_scratch", "wave3")

prep = {p["name"]: p for p in json.load(open(os.path.join(UP, "flagged_prepared.json"), encoding="utf-8"))}
remaining = set(json.load(open(os.path.join(UP, "remaining_wave2.json"), encoding="utf-8")))

ups, got, issues = [], set(), []
for f in glob.glob(os.path.join(W3, "*.new.py")):
    name = os.path.basename(f)[:-len(".new.py")]
    if name not in prep:
        issues.append("unknown name: " + name)
        continue
    new = open(f, encoding="utf-8").read()
    tf = os.path.join(W3, name + ".test.py")
    test = open(tf, encoding="utf-8").read() if os.path.exists(tf) else ""
    if not test:
        issues.append("no test file: " + name)
    try:
        defs = [n.name for n in ast.parse(new).body if isinstance(n, ast.FunctionDef)]
        if defs and name not in defs and len(defs) == 1:
            new = re.sub(r"\b" + re.escape(defs[0]) + r"\b", name, new)
            test = re.sub(r"\b" + re.escape(defs[0]) + r"\b", name, test)
    except Exception as e:
        issues.append(f"parse error {name}: {e}")
    ups.append({"name": name, "old": prep[name]["old_source"], "new": new, "test": test})
    got.add(name)

json.dump({"upgrades": ups, "additions": []},
          open(os.path.join(UP, "upgrades_wave3.json", ), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
miss = sorted(remaining - got)
json.dump(miss, open(os.path.join(UP, "remaining_wave3.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"collected {len(ups)} upgrades from files; still missing {len(miss)}")
for n in miss:
    print("   MISSING", n)
for i in issues[:20]:
    print("   !", i)
