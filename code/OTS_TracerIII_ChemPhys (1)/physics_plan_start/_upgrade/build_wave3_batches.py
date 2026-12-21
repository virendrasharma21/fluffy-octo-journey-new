"""Build wave-3 batches (target 3) for the 40 stubborn remaining functions."""
import json, os, re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
W3 = os.path.join(UP, "wave3_batches")
os.makedirs(W3, exist_ok=True)

remaining = set(json.load(open(os.path.join(UP, "remaining_wave2.json"), encoding="utf-8")))
prep = [p for p in json.load(open(os.path.join(UP, "flagged_prepared.json"), encoding="utf-8")) if p["name"] in remaining]
coarse = lambda d: re.split(r"[/(]", (d or "").replace("&amp;", "&"))[0].strip() or "(none)"
byc = defaultdict(list)
for p in prep:
    byc[coarse(p["domain"])].append(p)

TARGET = 3
KEEP = ["name", "severity", "classification", "calculus_kind", "problem",
        "proposed_math", "proposed_signature", "computation_strategy", "proposed_check", "old_source"]
batches, index = [], []
for dom in sorted(byc):
    fs = sorted(byc[dom], key=lambda x: -x.get("severity", 0))
    for i in range(0, len(fs), TARGET):
        batches.append((dom, fs[i:i + TARGET]))
for bid, (dom, fs) in enumerate(batches, 1):
    json.dump({"batch_id": bid, "domain": dom, "functions": [{k: f.get(k) for k in KEEP} for f in fs]},
              open(os.path.join(W3, f"w3_{bid:03d}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    index.append({"batch_id": bid, "domain": dom, "n": len(fs)})
json.dump(index, open(os.path.join(UP, "wave3_index.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(prep)} remaining -> {len(batches)} wave3 batches (target {TARGET})")
for b in index:
    print(f"  #{b['batch_id']:02d} n={b['n']} {b['domain']}")
