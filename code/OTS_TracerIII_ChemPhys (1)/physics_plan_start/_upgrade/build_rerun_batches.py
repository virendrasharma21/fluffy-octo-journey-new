"""Rebuild the 219 remaining (uncovered) flagged functions into SMALLER batches
(target 5) for a re-run tuned to always emit structured output."""
import json, os, re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
RB = os.path.join(UP, "rerun_batches")
os.makedirs(RB, exist_ok=True)

remaining = set(json.load(open(os.path.join(UP, "remaining_names.json"), encoding="utf-8")))
prep = [p for p in json.load(open(os.path.join(UP, "flagged_prepared.json"), encoding="utf-8")) if p["name"] in remaining]


def coarse(d):
    d = (d or "").replace("&amp;", "&")
    return re.split(r"[/(]", d)[0].strip() or "(none)"


byc = defaultdict(list)
for p in prep:
    byc[coarse(p["domain"])].append(p)

TARGET = 5
KEEP = ["name", "severity", "classification", "calculus_kind", "problem",
        "proposed_math", "proposed_signature", "computation_strategy", "proposed_check", "old_source"]
batches, index = [], []
for dom in sorted(byc):
    fs = sorted(byc[dom], key=lambda x: -x.get("severity", 0))
    for i in range(0, len(fs), TARGET):
        batches.append((dom, fs[i:i + TARGET]))
for bid, (dom, fs) in enumerate(batches, 1):
    path = os.path.join(RB, f"rbatch_{bid:03d}.json")
    json.dump({"batch_id": bid, "domain": dom, "functions": [{k: f.get(k) for k in KEEP} for f in fs]},
              open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    index.append({"batch_id": bid, "domain": dom, "n": len(fs)})
json.dump(index, open(os.path.join(UP, "rerun_index.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(prep)} remaining -> {len(batches)} rerun batches (target {TARGET})")
for b in index:
    print(f"  #{b['batch_id']:02d}  n={b['n']}  {b['domain']}")
