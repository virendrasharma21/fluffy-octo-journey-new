"""Group the remaining flagged functions (minus the 3 done in the foundation wave)
into domain-coherent batches for the upgrade workflow. Writes batches/batch_NNN.json
and batches_index.json."""
import json, os, re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
BATCHES = os.path.join(UP, "batches")
os.makedirs(BATCHES, exist_ok=True)

DONE = {"ricci_scalar_schwarzschild", "geodesic_equation", "young_equation_contact_angle"}
prepared = [p for p in json.load(open(os.path.join(UP, "flagged_prepared.json"), encoding="utf-8"))
            if p["name"] not in DONE]


def coarse(d):
    d = (d or "").replace("&amp;", "&")
    return re.split(r"[/(]", d)[0].strip() or "(none)"


byc = defaultdict(list)
for p in prepared:
    byc[coarse(p["domain"])].append(p)

TARGET = 9
batches = []
for dom in sorted(byc):
    fs = sorted(byc[dom], key=lambda x: -x.get("severity", 0))
    for i in range(0, len(fs), TARGET):
        batches.append((dom, fs[i:i + TARGET]))

KEEP = ["name", "severity", "classification", "calculus_kind", "problem",
        "proposed_math", "proposed_signature", "computation_strategy", "proposed_check", "old_source"]
index = []
for bid, (dom, fs) in enumerate(batches, 1):
    funcs = [{k: f.get(k) for k in KEEP} for f in fs]
    path = os.path.join(BATCHES, f"batch_{bid:03d}.json")
    json.dump({"batch_id": bid, "domain": dom, "functions": funcs},
              open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    index.append({"batch_id": bid, "domain": dom, "n": len(fs), "path": path})

json.dump(index, open(os.path.join(UP, "batches_index.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(prepared)} functions -> {len(batches)} batches (target {TARGET}/batch)")
for b in index:
    print(f"  #{b['batch_id']:02d}  n={b['n']:2d}  {b['domain']}")