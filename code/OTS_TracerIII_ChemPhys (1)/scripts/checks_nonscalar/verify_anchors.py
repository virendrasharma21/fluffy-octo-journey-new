"""Phase 2 verification: fact anchors are real, flag-gated, provenance-carrying, guarded."""
import json
import sys
from pathlib import Path

REPO = Path(r"C:\Users\ISR831\Documents\git\tracer-iii")
sys.path.insert(0, str(REPO / "python"))

from tracer_kb.rlvr_physics.fabricator import RangeFabricator, BasicFeasibilityCompiler  # noqa: E402
from tracer_kb.rlvr_physics.graph import DKGGraph                       # noqa: E402
from tracer_kb.rlvr_physics.types import InputSet, SliceBundle, WorldState  # noqa: E402

g = DKGGraph()
g.load(str(REPO / "data/graph/dkg_enriched_physics.json"))

dkg = json.loads((REPO / "data/graph/dkg_enriched_physics.json").read_text(encoding="utf-8"))
consumers = [e for e in dkg["equations"] if e.get("input_anchors")]
print(f"consumers carrying input_anchors: {len(consumers)}")
for e in consumers:
    for pk, spec in e["input_anchors"].items():
        print(f"  {e['func_name']}.{pk} <- {spec['source_function']} "
              f"unit={spec['unit']!r} keys={list(spec['values'])[:6]}")


def world(seed, anchors):
    return WorldState(
        seed=seed, regime="lab", jurisdiction="-", entity_type="-", accounting_basis="-",
        currency="-", fx_source_currency="-", time_horizon="annual",
        notation_convention="SI", visibility_regime="explicit", stressor_budget=0.0,
        timestamp="1970-01-01", use_fact_anchors=anchors)


def mk(eid):
    return SliceBundle(eq_ids=(eid,), var_ids=(), topology_class="t", d_c_estimate=0.0,
                       capability_tags=(), rationale="t")


fab = RangeFabricator()
NODE = "eq:debye-model-heat-capacity"
slc = mk(NODE)

print("\n(a) flag OFF -> no anchor, no provenance (byte-identical lane)")
off = fab.fabricate(slc, g, world(11, False))
print("   provenance:", off.provenance, "| theta_d =", off.values.get("theta_d"))
assert off.provenance == {}

print("\n(b) flag ON -> theta_d is a REAL tabulated Debye temperature")
tbl = {}
for e in consumers:
    if e["func_name"] == "debye_model_heat_capacity":
        tbl = e["input_anchors"]["theta_d"]["values"]
on = fab.fabricate(slc, g, world(11, True))
print("   provenance:", json.dumps(on.provenance))
print("   theta_d =", on.values.get("theta_d"), "| table:", tbl)
assert "theta_d" in on.provenance, "theta_d not anchored"
p = on.provenance["theta_d"]
assert p["method"] == "corpus_lookup" and p["source_function"] == "debye_temp_common"
assert float(on.values["theta_d"]) == float(tbl[p["key"]]), "value is not the tabulated one"
print(f"   -> '{p['key']}' has theta_D = {tbl[p['key']]} K, and the case uses exactly that")

print("\n(c) other inputs still vary; the anchored one does not")
seen_anchor, seen_other = set(), set()
for s in range(11, 21):
    i = fab.fabricate(slc, g, world(s, True))
    seen_anchor.add(round(float(i.values["theta_d"]), 9))
    seen_other.add(round(float(i.values["t"]), 9))
print(f"   distinct theta_d over 10 seeds: {len(seen_anchor)} (all from the table: "
      f"{sorted(seen_anchor)})")
print(f"   distinct t over 10 seeds: {len(seen_other)}")
assert seen_anchor <= {round(float(v), 9) for v in tbl.values()}
assert len(seen_other) > 1, "non-anchored inputs must still vary"

print("\n(d) describe() withholds the anchored key from the value chooser")
spec_off = fab.describe(slc, g, world(11, False))
spec_on = fab.describe(slc, g, world(11, True))
print("   offered OFF:", sorted(spec_off), "\n   offered ON :", sorted(spec_on))
assert "theta_d" in spec_off and "theta_d" not in spec_on

print("\n(e) repair() carries units AND provenance (both were dropped before)")
rep = BasicFeasibilityCompiler().repair(slc, world(11, True), on, g)
print("   provenance kept:", "theta_d" in rep.provenance,
      "| units kept:", bool(rep.units))
assert "theta_d" in rep.provenance and rep.units

print("\n(f) unit conversion: angstrom table -> the consumer's code-true unit")
lat = mk("eq:d-spacing-cubic")
def _conv(v, frm, to):
    from tracer_kb.rlvr_physics.physics_eval_bridge import load_physics_corpus
    mod = load_physics_corpus(str(REPO / "data/File/physics_functions_01-06-2026.py"))
    return mod.convert_units(v, frm, to)
lin = fab.fabricate(lat, g, world(7, True), convert=_conv)
lp = lin.provenance.get("a")
print("   provenance:", json.dumps(lin.provenance))
print(f"   a = {lin.values.get('a')} {lin.units.get('a')!r} (table says "
      f"{lp and lp['key']} in angstrom)")
assert lp and lp["method"] == "corpus_lookup"

print("\nANCHORS_OK")

