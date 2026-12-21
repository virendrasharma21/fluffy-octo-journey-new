"""Dedupe the 132 research gaps, bucket them into the 5 Gemini weak-spot families,
and batch them for the research+add workflow."""
import json, os, re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
GB = os.path.join(UP, "gap_batches")
os.makedirs(GB, exist_ok=True)

gaps = json.load(open(os.path.join(UP, "audit_gaps.json"), encoding="utf-8"))


def bucket(g):
    s = (g.get("weak_spot", "") + " " + g.get("topic", "")).lower()
    if any(k in s for k in ["qft", "qcd", "loop", "electroweak", "renormaliz", "feynman", "gauge", "qed"]):
        return "qft_qcd"
    if any(k in s for k in ["relativit", "tensor", "metric", "curvature", "geodesic", "black hole", "kerr", "schwarzschild"]):
        return "tensor_gr"
    if any(k in s for k in ["nonlinear", "chaos", "turbulence", "navier", "lyapunov", "soliton", "instab"]):
        return "nonlinear"
    if any(k in s for k in ["topolog", "condensed", "berry", "chern", "band", "hall", "superconduct", "graphene"]):
        return "topological_cm"
    if any(k in s for k in ["composite", "multi-subfield", "multi subfield"]):
        return "composite"
    return "other"


def norm(t):
    return re.sub(r"[^a-z0-9 ]", "", (t or "").lower()).strip()[:70]


seen = set()
uniq = []
for g in gaps:
    k = norm(g.get("topic"))
    if k in seen:
        continue
    seen.add(k)
    g = dict(g)
    g["bucket"] = bucket(g)
    uniq.append(g)

print(f"{len(gaps)} gaps -> {len(uniq)} unique (removed {len(gaps) - len(uniq)} dups)")

byb = defaultdict(list)
for g in uniq:
    byb[g["bucket"]].append(g)
print("\nBY WEAK-SPOT BUCKET:")
for b, gs in sorted(byb.items(), key=lambda kv: -len(kv[1])):
    print(f"  {len(gs):3d}  {b}")

TARGET = 7
batches = []
for b in sorted(byb):
    gs = byb[b]
    for i in range(0, len(gs), TARGET):
        batches.append((b, gs[i:i + TARGET]))

index = []
for bid, (b, gs) in enumerate(batches, 1):
    path = os.path.join(GB, f"gap_batch_{bid:03d}.json")
    json.dump({"gap_batch_id": bid, "bucket": b, "gaps": gs}, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    index.append({"gap_batch_id": bid, "bucket": b, "n": len(gs), "path": path})
json.dump(index, open(os.path.join(UP, "gap_batches_index.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"\n{len(uniq)} gaps -> {len(batches)} gap-batches (target {TARGET})")
for b in index:
    print(f"  #{b['gap_batch_id']:02d}  n={b['n']}  {b['bucket']}")