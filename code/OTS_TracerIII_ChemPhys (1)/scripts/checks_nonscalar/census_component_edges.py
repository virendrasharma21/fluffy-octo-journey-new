"""How many REAL component edges the corpus admits, and why the rest are refused."""
import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(r"C:\Users\ISR831\Documents\git\tracer-iii")
sys.path.insert(0, str(REPO / "python"))

from tracer_kb.rlvr_physics.graph import DKGGraph                      # noqa: E402
from tracer_kb.rlvr_physics.ground_truth import (                       # noqa: E402
    _component_routes, _kind_of, _norm_route_unit)

g = DKGGraph()
g.load(str(REPO / "data/graph/dkg_enriched_physics.json"))
dkg = json.loads((REPO / "data/graph/dkg_enriched_physics.json").read_text(encoding="utf-8"))
eqs = dkg["equations"]
by_fn = {e.get("func_name"): e for e in eqs}

multi = [e for e in eqs if e.get("multi_output") and not e.get("lookup_table")]
print(f"multi-output, non-table equations: {len(multi)}")

census = Counter()
routes = []
for up in multi:
    outs = up.get("feeds_out_to") or []
    if not outs:
        census["no feeds_out_to (nothing downstream declared)"] += 1
        continue
    ru = up.get("return_units")
    if not isinstance(ru, dict):
        census["no return_units stamped"] += 1
        continue
    usable_leaves = [p for p, i in ru.items() if isinstance(i, dict)
                     and i.get("unit") is not None and i.get("quantity_kind")]
    if not usable_leaves:
        census["no leaf with BOTH unit and quantity_kind"] += 1
        continue
    hit = False
    for ds in outs:
        d = by_fn.get(ds)
        if d is None:
            continue
        pairs = _component_routes(g, up, d.get("input_variables") or [])
        if pairs:
            hit = True
            for comp, pk in pairs:
                routes.append((up["func_name"], comp, ds, pk,
                               (ru[comp] or {}).get("unit")))
    census["ROUTES" if hit else "declares consumers but no unambiguous pair"] += 1

print("\ncensus:")
for k, v in census.most_common():
    print(f"  {k:52s} {v}")

print(f"\nreal component edges available: {len(routes)}")
for fn, comp, ds, pk, u in sorted(routes)[:25]:
    print(f"  {fn}.{comp} ({u}) -> {ds}.{pk}")
