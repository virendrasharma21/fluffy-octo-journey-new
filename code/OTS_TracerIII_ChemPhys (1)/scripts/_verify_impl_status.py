"""Cross-check each unit-change row against the CURRENT decorator in the file.
Tells us, per row, whether the proposed `new` is already implemented, still at `old`,
or at some third value. Pure comparison; no physics judgment here."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
changes = json.loads((ROOT / "data/File/_unit_changes_final.json").read_text(encoding="utf-8"))
srcs = json.loads((ROOT / "data/File/_audit_fn_sources.json").read_text(encoding="utf-8"))

def current_value(fn, target):
    decl = srcs[fn]["decl"]
    if decl is None:
        return "<no-enforce_units>"
    if target == "_return":
        return decl.get("_return", "<no _return key>")
    return decl["params"].get(target, "<param-not-declared>")

rows = []
n_impl = n_old = n_other = 0
for c in changes:
    cur = current_value(c["function"], c["target"])
    new = c["new"]; old = c["old"]
    if cur == new:
        status = "IMPLEMENTED"; n_impl += 1
    elif cur == old:
        status = "STILL_OLD"; n_old += 1
    else:
        status = "OTHER"; n_other += 1
    rows.append({**c, "current": cur, "status": status})

(ROOT / "data/File/_impl_status.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
print(f"rows={len(rows)} IMPLEMENTED={n_impl} STILL_OLD={n_old} OTHER={n_other}")
print("\n--- NOT yet implemented (STILL_OLD or OTHER) ---")
for r in rows:
    if r["status"] != "IMPLEMENTED":
        print(f'  [{r["status"]}] {r["function"]}.{r["target"]}: current={r["current"]!r}  new={r["new"]!r}  old={r["old"]!r}')
