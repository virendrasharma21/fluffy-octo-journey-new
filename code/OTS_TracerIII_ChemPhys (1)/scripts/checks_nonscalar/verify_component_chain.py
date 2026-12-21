"""Phase 3 verification: one COMPONENT of a multi-output equation routes into a downstream
parameter, the engine carries the right leaf, and the gates verify/reject correctly."""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(r"C:\Users\ISR831\Documents\git\tracer-iii")
sys.path.insert(0, str(REPO / "python"))
sys.path.insert(0, str(REPO))

from tracer_kb.rlvr_physics.ground_truth import (                        # noqa: E402
    routed_links, _component_routes, _norm_route_unit)


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


gen = _load("gen_phys", "scripts/generate_rlvr_cases_physics.py")

# ---------------- (1) the pair-unambiguity rule ---------------------------------
print("(1) component-route pair unambiguity")


class G:
    def __init__(self, kinds, units):
        self.kinds, self.units = kinds, units

    def node_data(self, vid):
        return {"economic_type": self.kinds.get(vid, ""), "unit": self.units.get(vid, "")}


def probe(ru, ivs, kinds, units, label, expect):
    got = _component_routes(G(kinds, units), {"return_units": ru}, ivs)
    ok = got == expect
    print(f"  {'ok ' if ok else 'BAD'} {label:52s} -> {got}  (expect {expect})")
    return ok


bad = 0
iv_ang = [{"param_key": "omega", "variable_id": "v:omega"}]
kinds = {"v:omega": "angular_velocity", "v:speed": "velocity"}
units = {"v:omega": "rad/s", "v:speed": "m/s"}
bad += not probe(
    {"omega_roll": {"unit": "rad/s", "quantity_kind": "angular_velocity"},
     "v_roll": {"unit": "m/s", "quantity_kind": "velocity"}},
    iv_ang, kinds, units, "one leaf matches the one param", [("omega_roll", "omega")])
bad += not probe(
    {"a": {"unit": "rad/s", "quantity_kind": "angular_velocity"},
     "b": {"unit": "rad/s", "quantity_kind": "angular_velocity"}},
    iv_ang, kinds, units, "TWO leaves match -> ambiguous, refuse", [])
bad += not probe(
    {"omega_roll": None, "v_roll": {"unit": "m/s", "quantity_kind": "velocity"}},
    iv_ang, kinds, units, "unit-less leaf never routes", [])
bad += not probe(
    {"omega_roll": {"unit": "rad/s", "quantity_kind": "angular_velocity"}},
    [{"param_key": "v", "variable_id": "v:speed"}], kinds, units,
    "kind mismatch -> refuse", [])
bad += not probe(
    {"omega_roll": {"unit": "1/s", "quantity_kind": "angular_velocity"}},
    iv_ang, kinds, units, "kind matches but UNIT differs -> refuse", [])

# ---------------- (2) marker edge round-trip ------------------------------------
print("\n(2) 4-element edge survives the marker (and does not crash the 3-way unpack)")
gt = {"steps": [
    {"func_name": "up_fn", "equation_id": "eq:up", "status": "ok",
     "output": {"t_roll": 1.4, "omega_roll": 24.5},
     "output_gt": {"kind": "dict", "components": [
         {"path": "t_roll", "value": 1.4, "unit": "s", "tol_rel": 1e-3, "tol_abs": 0.0},
         {"path": "omega_roll", "value": 24.5, "unit": "rad/s", "tol_rel": 1e-3,
          "tol_abs": 0.0}]}},
    {"func_name": "down_fn", "equation_id": "eq:down", "status": "ok",
     "output": 7.5, "inputs_used": {"omega": 24.5}, "input_units": {"omega": "rad/s"},
     "output_gt": {"kind": "scalar", "unit": "J", "components": [
         {"path": "", "value": 7.5, "unit": "J", "tol_rel": 1e-3, "tol_abs": 0.0}]}},
], "inputs": {"omega": 24.5, "x": 3.0}}
marker = {"sink": "down_fn", "edges": [["up_fn", "down_fn", "omega", "omega_roll"]]}

rub = {"items": [{"equation_id": "eq:up", "visibility": "stated"},
                 {"equation_id": "eq:down", "visibility": "stated"}]}
g2 = json.loads(json.dumps(gt))
gen._apply_multistep_marker(g2, rub, marker)          # must not raise
print("  marker edges:", g2["multistep"]["edges"])
assert g2["multistep"]["edges"] == [["up_fn", "down_fn", "omega", "omega_roll"]]
assert "omega" not in g2["inputs"] and "x" in g2["inputs"], g2["inputs"]
print("  routed pk pruned from free inputs:", "omega" not in g2["inputs"])
print("  interior rubric item demoted:", rub["items"][0]["visibility"])
assert rub["items"][0]["visibility"] == "implicit"

# ---------------- (3) the deterministic gate on a component edge ----------------
print("\n(3) _verify_multistep_chain on component edges")
iss = gen._verify_multistep_chain(gt, marker)
print("  correct edge ->", iss or "PASS")
assert not iss, iss

wrong_leaf = {"sink": "down_fn", "edges": [["up_fn", "down_fn", "omega", "t_roll"]]}
iss = gen._verify_multistep_chain(gt, wrong_leaf)
print("  wrong leaf declared ->", (iss or ["PASS"])[0][:110])
assert iss and "did NOT route" in iss[0]

missing_leaf = {"sink": "down_fn", "edges": [["up_fn", "down_fn", "omega", "nope"]]}
iss = gen._verify_multistep_chain(gt, missing_leaf)
print("  nonexistent leaf ->", (iss or ["PASS"])[0][:110])
assert iss and "not a component" in iss[0]

gt_pun = json.loads(json.dumps(gt))
gt_pun["steps"][1]["input_units"] = {"omega": "m/s"}       # same value, wrong dimension
iss = gen._verify_multistep_chain(gt_pun, marker)
print("  unit pun on the routed leaf ->", (iss or ["PASS"])[0][:110])
assert iss and "UNITS differ" in iss[0]

# ---------------- (4) LLM gate payload names the component ---------------------
print("\n(4) edge-gate payload carries the component identity")
import inspect                                                            # noqa: E402
src = inspect.getsource(gen._verify_multistep_edges_llm)
assert "up_component" in src and "up_component_note" in src
print("  payload includes up_component / up_component_note / up_component_expr:",
      all(k in src for k in ("up_component", "up_component_note", "up_component_expr")))

print(f"\nCOMPONENT_CHAIN_OK (rule failures: {bad})")
assert bad == 0
