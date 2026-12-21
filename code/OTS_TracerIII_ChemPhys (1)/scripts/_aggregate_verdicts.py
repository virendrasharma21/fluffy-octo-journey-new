import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
VD = ROOT / "data/File/_audit_verdicts"
allv = []
for i in range(12):
    p = VD / f"batch_{i:02d}_verdicts.json"
    allv.extend(json.loads(p.read_text(encoding="utf-8")))

# index by (function,target) for the report join later
by_key = {(v["function"], v["target"]): v for v in allv}
(ROOT / "data/File/_verdicts_all.json").write_text(json.dumps(allv, indent=1), encoding="utf-8")

from collections import Counter
sev = Counter(v["severity"] for v in allv)
good = Counter(bool(v["is_good"]) for v in allv)
print("total verdicts:", len(allv))
print("severity:", dict(sev))
print("is_good:", dict(good))
print("decl_mismatch=True:", sum(1 for v in allv if v.get("decl_mismatch")))
print("\n=== WRONG (is_good=False) ===")
for v in allv:
    if not v["is_good"] or v["severity"] == "wrong":
        print(f'  {v["function"]}.{v["target"]}: new={v["new"]!r} -> corrected={v.get("corrected_unit")!r} | {v["reason"][:160]}')
print("\n=== NIT (is_good=True, flagged) ===")
for v in allv:
    if v["severity"] == "nit":
        print(f'  {v["function"]}.{v["target"]}: new={v["new"]!r} | {v["reason"][:150]}')
