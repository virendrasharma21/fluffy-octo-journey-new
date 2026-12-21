"""Rigorously confirm every applied spec actually landed in the live oracle:
each upgrade's NEW source must be present and its OLD source absent; each
addition's source must be present. Flags anything that didn't incorporate."""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
LIVE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")
live = open(LIVE, encoding="utf-8").read()

SPECS = ["foundation_spec.json", "upgrades_wave1_patched.json", "upgrades_wave2_patched.json",
         "upgrades_wave3.json", "additions_gaps_pass.json", "additions_repair.json"]

missing_new, old_present, missing_add = [], [], []
n_up = n_add = 0
for sp in SPECS:
    p = os.path.join(UP, sp)
    if not os.path.exists(p):
        print("!! spec not found:", sp)
        continue
    d = json.load(open(p, encoding="utf-8"))
    for u in d.get("upgrades", []):
        n_up += 1
        if u["new"] not in live:
            missing_new.append((sp, u["name"]))
        if u.get("old") and u["old"] in live:
            old_present.append((sp, u["name"]))
    for a in d.get("additions", []):
        n_add += 1
        if a["source"] not in live:
            missing_add.append((sp, a["name"]))

print(f"checked {n_up} upgrades + {n_add} additions across {len(SPECS)} specs")
print(f"\nUPGRADES whose NEW source is MISSING from live: {len(missing_new)}")
for s, n in missing_new:
    print("   MISSING-NEW", s, "::", n)
print(f"\nUPGRADES whose OLD source is STILL PRESENT in live: {len(old_present)}")
for s, n in old_present:
    print("   OLD-STILL ", s, "::", n)
print(f"\nADDITIONS whose source is MISSING from live: {len(missing_add)}")
for s, n in missing_add:
    print("   MISSING-ADD", s, "::", n)
