"""A lookup table must be refused at GT build (never become a recall case), while a real
multi-output equation still passes."""
import sys
from pathlib import Path

REPO = Path(r"C:\Users\ISR831\Documents\git\tracer-iii")
sys.path.insert(0, str(REPO / "python"))

from tracer_kb.rlvr_physics.graph import DKGGraph                      # noqa: E402
from tracer_kb.rlvr_physics.ground_truth import compute_ground_truth   # noqa: E402
from tracer_kb.rlvr_physics.physics_eval_bridge import PhysicsExecutor  # noqa: E402
from tracer_kb.rlvr_physics.types import InputSet, SliceBundle          # noqa: E402

g = DKGGraph()
g.load(str(REPO / "data/graph/dkg_enriched_physics.json"))
eng = PhysicsExecutor(str(REPO / "data/File/physics_functions_01-06-2026.py"))

mk = lambda eid: SliceBundle(eq_ids=(eid,), var_ids=(), topology_class="t",
                             d_c_estimate=0.0, capability_tags=(), rationale="t")

# (a) every stamped lookup table is refused
import json                                                            # noqa: E402
dkg = json.loads((REPO / "data/graph/dkg_enriched_physics.json").read_text(encoding="utf-8"))
tables = [e for e in dkg["equations"] if e.get("lookup_table")]
print(f"lookup tables stamped: {len(tables)}")
for e in tables:
    gt = compute_ground_truth(mk(e["node_id"]),
                              InputSet(values={}, units={}, fabrication_mode="test",
                                       source_ranges={}),
                              g, eng)
    s = gt.steps[0]
    ok = s.status == "failed" and "lookup table" in (s.error or "")
    print(f"  {'ok ' if ok else 'BAD'} {e['func_name']:36s} status={s.status} "
          f"err={(s.error or '')[:52]}")
    assert ok, e["func_name"]

# (b) a genuine multi-output equation is NOT refused
nd = g.node_data("eq:rolling-with-slipping")
gt = compute_ground_truth(
    mk("eq:rolling-with-slipping"),
    InputSet(values={"v0": 12.0, "omega0": 0.0, "r": 0.35, "mass": 2.0, "mu_k": 0.25,
                     "i_factor": 0.4, "i_cm": 0.098, "incline_angle": 0.0,
                     "g_local": 9.80665, "t_max": 5.0},
             units={}, fabrication_mode="test", source_ranges={}),
    g, eng)
s = gt.steps[0]
print(f"\nrolling_with_slipping -> status={s.status} err={s.error}")
assert s.status == "ok", s.error
print("terminal component present:",
      [c.path for c in s.output_gt.components])

# (c) a structurally-zero terminal is redrawn (no-slip regime: already rolling)
gt0 = compute_ground_truth(
    mk("eq:rolling-with-slipping"),
    InputSet(values={"v0": 12.0, "omega0": 12.0 / 0.35, "r": 0.35, "mass": 2.0,
                     "mu_k": 0.25, "i_factor": 0.4, "i_cm": 0.098, "incline_angle": 0.0,
                     "g_local": 9.80665, "t_max": 5.0},
             units={}, fabrication_mode="test", source_ranges={}),
    g, eng)
s0 = gt0.steps[0]
print(f"\nno-slip seed -> status={s0.status} err={(s0.error or '')[:120]}")
assert s0.status == "failed" and "exact-zero GT" in (s0.error or ""), s0.error
assert "regime/precondition" in (s0.error or ""), "must carry the redraw tag"

print("\nLOOKUP_REFUSAL_OK")
