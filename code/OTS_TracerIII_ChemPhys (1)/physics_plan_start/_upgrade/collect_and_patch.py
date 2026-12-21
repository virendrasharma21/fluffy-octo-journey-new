"""Generalized collector: parse an upgrade-workflow output, auto-fix function-name
drift (rename the agent's renamed def back to the canonical name in new+test),
join with exact old_source -> integrator spec, and recompute the remaining set.
Usage: collect_and_patch.py <task_output> <tag> [expected_remaining_json]"""
import ast, json, os, re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
OUTFILE, TAG = sys.argv[1], sys.argv[2]
EXPECTED = sys.argv[3] if len(sys.argv) > 3 else os.path.join(UP, "remaining_names.json")

raw = open(OUTFILE, encoding="utf-8").read()
data, _ = json.JSONDecoder().raw_decode(raw[raw.index("{"):])
if "result" in data and "verified" not in data:
    data = data["result"]
verified, skipped, failed = data.get("verified", []), data.get("skipped", []), data.get("failed", [])

prep = json.load(open(os.path.join(UP, "flagged_prepared.json"), encoding="utf-8"))
oldmap = {p["name"]: p["old_source"] for p in prep}
dommap = {p["name"]: p["domain"] for p in prep}
expected = set(json.load(open(EXPECTED, encoding="utf-8")))

# auto-fix name drift
drift = 0
for v in verified:
    try:
        defs = [n.name for n in ast.parse(v["new"]).body if isinstance(n, ast.FunctionDef)]
    except Exception:
        continue
    if defs and v["name"] not in defs and len(defs) == 1:
        dr = defs[0]
        v["new"] = re.sub(r"\b" + re.escape(dr) + r"\b", v["name"], v["new"])
        v["test"] = re.sub(r"\b" + re.escape(dr) + r"\b", v["name"], v["test"])
        drift += 1

upgrades, missing, seen = [], [], set()
for v in verified:
    n = v["name"]
    if n in seen or n not in oldmap:
        if n not in oldmap:
            missing.append(n)
        continue
    seen.add(n)
    upgrades.append({"name": n, "old": oldmap[n], "new": v["new"], "test": v["test"]})

json.dump({"upgrades": upgrades, "additions": []},
          open(os.path.join(UP, f"upgrades_{TAG}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

covered = {v["name"] for v in verified} | {s["name"] for s in skipped}
new_remaining = [n for n in expected if n not in covered]
json.dump(new_remaining, open(os.path.join(UP, f"remaining_{TAG}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

print(f"verified={len(verified)} skipped={len(skipped)} failed={len(failed)} | name-drift auto-fixed={drift}")
print(f"upgrades_{TAG}.json: {len(upgrades)} (missing old_source: {missing})")
print(f"remaining after {TAG}: {len(new_remaining)} (written remaining_{TAG}.json)")
byd = defaultdict(int)
for n in new_remaining:
    byd[re.split(r"[/(]", (dommap.get(n, "?")).replace("&amp;", "&"))[0].strip()] += 1
for d, c in sorted(byd.items(), key=lambda kv: -kv[1]):
    print(f"  {c:3d}  {d}")
