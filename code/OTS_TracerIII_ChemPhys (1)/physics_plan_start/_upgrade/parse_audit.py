"""Parse the audit workflow result, persist a clean catalog, validate flagged
names against the function index, and print a prioritized summary."""
import json, os, re, sys
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
OUT = r"C:\Users\ISR831\AppData\Local\Temp\claude\C--Users-ISR831-Documents-git-tracer-iii\961f2d4f-9818-42b4-b398-28f21b1deb41\tasks\w51pwfubi.output"

raw = open(OUT, encoding="utf-8").read()
dec = json.JSONDecoder()
i = raw.index("{")
data, _ = dec.raw_decode(raw[i:])
if "result" in data and "flagged" not in data:
    data = data["result"]

flagged = data["flagged"]
gaps = data["gaps"]
totals = data["totals"]

json.dump(flagged, open(os.path.join(UP, "audit_flagged.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(gaps, open(os.path.join(UP, "audit_gaps.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(totals, open(os.path.join(UP, "audit_totals.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# validate flagged names against the function index
idx = json.load(open(os.path.join(UP, "function_index.json"), encoding="utf-8"))
known = {it["name"] for it in idx}
flag_names = [f["name"] for f in flagged]
unknown = sorted(n for n in flag_names if n not in known)
dups = sorted({n for n in flag_names if flag_names.count(n) > 1})

print(f"flagged: {len(flagged)} | gaps: {len(gaps)}")
print(f"unknown flagged names (not in index): {len(unknown)}")
for n in unknown[:30]:
    print("   ??", n)
print(f"duplicate flagged names (same fn flagged by >1 chunk): {len(dups)}")
for n in dups[:30]:
    print("   dup", n)

print("\nBY CLASSIFICATION:", dict(Counter(f["classification"] for f in flagged)))
print("BY CALCULUS_KIND:", dict(Counter(f["calculus_kind"] for f in flagged)))
print("SEVERITY HIST:", dict(sorted(Counter(f["severity"] for f in flagged).items())))

# coarse domain clustering for batch planning
def coarse(d):
    d = (d or "").replace("&amp;", "&")
    d = re.split(r"[/(]", d)[0].strip()
    return d or "(none)"

byc = defaultdict(list)
for f in flagged:
    byc[coarse(f["domain"])].append(f)
print("\nFLAGGED BY COARSE DOMAIN (for upgrade batches):")
for d, fs in sorted(byc.items(), key=lambda kv: -len(kv[1])):
    print(f"  {len(fs):4d}  {d}")

# the user's explicitly named offenders
named = ["ricci_scalar_schwarzschild", "geodesic_equation", "young_equation_contact_angle",
         "kerr_metric", "riemann_curvature_tensor", "einstein_field_equation", "ricci_tensor",
         "geodesic_equation_schwarzschild"]
fset = set(flag_names)
print("\nUSER-NAMED OFFENDERS — flagged?")
for n in named:
    print(f"  {'YES' if n in fset else 'no '}  {n}")

# severity-5 flags
print("\nSEVERITY-5 FLAGS:")
for f in sorted([f for f in flagged if f["severity"] >= 5], key=lambda x: x["domain"]):
    print(f"  [{f['classification'][:4]}|{f['calculus_kind'][:6]}] {f['name']}  ({coarse(f['domain'])})")

# gaps by weak spot
print("\nGAPS BY WEAK_SPOT:")
for w, n in Counter(g["weak_spot"] for g in gaps).most_common():
    print(f"  {n:3d}  {w[:70]}")
print("\nwrote audit_flagged.json, audit_gaps.json, audit_totals.json")