"""Parse an upgrade-workflow output, salvage verified rewrites, join each with its
exact old_source into an integrator spec, and compute the remaining (uncovered)
functions for a re-run. Usage: collect_upgrades.py <task_output_file> <wave_tag>"""
import json, os, re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
OUTFILE = sys.argv[1]
TAG = sys.argv[2] if len(sys.argv) > 2 else "wave1"
DONE3 = {"ricci_scalar_schwarzschild", "geodesic_equation", "young_equation_contact_angle"}

raw = open(OUTFILE, encoding="utf-8").read()
dec = json.JSONDecoder()
data, _ = dec.raw_decode(raw[raw.index("{"):])
if "result" in data and "verified" not in data:
    data = data["result"]
verified = data.get("verified", [])
skipped = data.get("skipped", [])
failed = data.get("failed", [])

prep = json.load(open(os.path.join(UP, "flagged_prepared.json"), encoding="utf-8"))
oldmap = {p["name"]: p["old_source"] for p in prep}
dommap = {p["name"]: p["domain"] for p in prep}
all392 = [p["name"] for p in prep if p["name"] not in DONE3]

covered = {v["name"] for v in verified} | {s["name"] for s in skipped}
remaining = [n for n in all392 if n not in covered]

# build integrator spec from verified rewrites
upgrades, missing_old, dup = [], [], set()
seen = set()
for v in verified:
    n = v["name"]
    if n in seen:
        dup.add(n); continue
    seen.add(n)
    if n not in oldmap:
        missing_old.append(n); continue
    upgrades.append({"name": n, "old": oldmap[n], "new": v["new"], "test": v["test"]})

json.dump({"upgrades": upgrades, "additions": []},
          open(os.path.join(UP, f"upgrades_{TAG}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(remaining, open(os.path.join(UP, "remaining_names.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

def coarse(d):
    d = (d or "").replace("&amp;", "&"); return re.split(r"[/(]", d)[0].strip() or "(none)"

print(f"verified={len(verified)} skipped={len(skipped)} failed={len(failed)}")
print(f"upgrades spec written: {len(upgrades)} (missing old_source: {missing_old}; dup verified: {sorted(dup)})")
print(f"remaining (uncovered) functions: {len(remaining)}")
rem_by = defaultdict(int)
for n in remaining:
    rem_by[coarse(dommap.get(n, "?"))] += 1
for d, c in sorted(rem_by.items(), key=lambda kv: -kv[1]):
    print(f"  {c:3d}  {d}")