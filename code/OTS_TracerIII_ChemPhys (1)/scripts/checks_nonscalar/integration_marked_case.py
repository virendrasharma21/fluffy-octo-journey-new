"""Integration test of the whole multi-output lane, no LLM required.

real GT -> build_gt_json (marker) -> both _question_count twins -> split_case ->
decompose (one SubQuestion, graded on the terminal) -> rubric visibilities ->
worked-arithmetic checker sees the graded number.
"""
import importlib.util
import inspect
import json
import sys
import tempfile
from pathlib import Path

REPO = Path(r"C:\Users\ISR831\Documents\git\tracer-iii")
sys.path.insert(0, str(REPO / "python"))
sys.path.insert(0, str(REPO))

from tracer_kb.rlvr_physics.graph import DKGGraph                       # noqa: E402
from tracer_kb.rlvr_physics.physics_eval_bridge import (                 # noqa: E402
    PhysicsExecutor, build_gt_value, coerce_physics_result)


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


gen = _load("gen_phys", "scripts/generate_rlvr_cases_physics.py")
chk = _load("chk_arith", "scripts/check_worked_arithmetic_physics.py")
pgen = _load("pipe_gen", "tracer_process/processes/physics/general_case/pipeline_physics_general.py")
pali = _load("pipe_ali", "tracer_process/processes/physics/pipeline_alibaba_physics.py")
from alibaba_physics.decompose import decompose                          # noqa: E402
from alibaba_physics.orchestrator import split_case                      # noqa: E402

g = DKGGraph()
g.load(str(REPO / "data/graph/dkg_enriched_physics.json"))
eng = PhysicsExecutor(str(REPO / "data/File/physics_functions_01-06-2026.py"))

NODE = "eq:rolling-with-slipping"
nd = g.node_data(NODE)
fn = eng.compile_equation(nd)
VALS = {"v0": 12.0, "omega0": 0.0, "r": 0.35, "mass": 2.0, "mu_k": 0.25,
        "i_factor": 0.4, "i_cm": 0.098, "incline_angle": 0.0}
sig = inspect.signature(getattr(fn, "__wrapped__", fn))
inputs = {n: VALS[n.lower()] for n in sig.parameters if n.lower() in VALS}
raw, _ = eng.execute_with_intermediates(fn, inputs)
gv = build_gt_value(coerce_physics_result(raw), unit=nd.get("return_unit"),
                    unit_map=nd.get("return_units"))

case_dict = {"canonical": {"ground_truth": {"steps": [{
    "equation_id": NODE, "func_name": nd["func_name"],
    "computes": "energy dissipated to friction before pure rolling",
    "formula": nd.get("formula") or "x",
    "inputs_used": inputs, "input_units": {},
    "output": gv.value, "output_gt": json.loads(gv.model_dump_json()),
    "status": "ok", "tolerance": 1e-6,
}], "execution_order": [NODE]}},
    "inputs": {"values": inputs}}

gt_json = gen.build_gt_json(case_dict, "case_test", data_origin="fabricated")
ac = gt_json.get("asked_component")
print("1) marker stamped:", json.dumps(ac, indent=1) if ac else "MISSING")
assert ac and ac["verified"], "marker missing"
assert ac["terminal_path"] == "energy_dissipated", ac["terminal_path"]
assert ac["terminal_unit"] == "J", ac["terminal_unit"]
assert sorted(ac["implicit_paths"]) == ["omega_roll", "slipped", "t_roll", "v_roll"]

n_gen, n_ali = pgen._question_count(gt_json), pali._question_count(gt_json)
print(f"2) _question_count -> general={n_gen} alibaba={n_ali} (both must be 1)")
assert n_gen == 1 and n_ali == 1

no_marker = {k: v for k, v in gt_json.items() if k != "asked_component"}
print(f"   without the marker -> general={pgen._question_count(no_marker)} "
      f"alibaba={pali._question_count(no_marker)} (this is the old drop behaviour)")

PROMPT = """# Task

## Reference data and conventions
- **Initial speed:** $v_0 = 12.0\\ \\mathrm{m/s}$
- **Radius:** $r = 0.35\\ \\mathrm{m}$

**Q1.** A solid body is launched sliding and reaches pure rolling. Determine the energy
dissipated by friction, in $\\mathrm{J}$.
"""
IDEAL = """## Step 1 - transition to rolling
The friction impulse brings slipping to an end.

**Final answer:** $41.14\\ \\mathrm{J}$
"""
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    (td / "prompt.md").write_text(PROMPT, encoding="utf-8")
    (td / "ideal_response.md").write_text(IDEAL, encoding="utf-8")
    (td / "ground_truth.json").write_text(json.dumps(gt_json, indent=2), encoding="utf-8")

    dirs = split_case(td / "prompt.md", td / "ideal_response.md", td / "ground_truth.json",
                      out_root=td / "split", case_id="case_test")
    print(f"3) split_case produced {len(dirs)} dir(s)")
    assert len(dirs) == 1, dirs
    split_gt = json.loads((dirs[0] / "ground_truth.json").read_text(encoding="utf-8"))
    print("   marker survived split_case:", bool((split_gt.get('asked_component') or {}).get('verified')))
    assert (split_gt.get("asked_component") or {}).get("verified"), "marker lost in split_case"
    assert pgen._question_count(split_gt) == 1

    subqs = decompose(dirs[0] / "prompt.md", dirs[0] / "ideal_response.md",
                      dirs[0] / "ground_truth.json")
    print(f"4) decompose -> {len(subqs)} SubQuestion(s)")
    assert len(subqs) == 1, subqs
    sq = subqs[0]
    print(f"   graded value={sq.gt_value!r} unit={sq.gt_unit!r} kind={sq.gt_kind} "
          f"terminal_path={sq.terminal_path!r}")
    print(f"   implicit checks: {[(c.path, c.kind, c.unit) for c in sq.implicit_checks]}")
    assert sq.terminal_path == "energy_dissipated"
    assert abs(sq.gt_value - 41.14285708649898) < 1e-9
    assert sq.gt_unit == "J"
    assert {c.path for c in sq.implicit_checks} == {"t_roll", "v_roll", "omega_roll", "slipped"}
    assert any(c.kind == "bool" and c.path == "slipped" for c in sq.implicit_checks)

    # the declared ask == the graded number
    assert ac["terminal_path"] == sq.terminal_path
    assert abs(float(ac["terminal_value"]) - float(sq.gt_value)) < 1e-12
    print("5) declared ask == graded number: OK")

    # the arithmetic checker now sees the graded component
    print("6) worked-arithmetic checker:")
    print("   _scalar_gt WITHOUT marker ->",
          chk._scalar_gt(gt_json["steps"][0], no_marker))
    got = chk._scalar_gt(gt_json["steps"][0], gt_json)
    print("   _scalar_gt WITH marker    ->", got)
    assert got is not None and abs(got - 41.14285708649898) < 1e-9
    crit, warn = chk.verify_worked_steps({"worked_steps": []}, gt_json)
    print("   empty worked_steps ->", crit[:1] or "no critical (BAD: would ship unchecked)")
    assert crit, "C30 must now demand worked_steps for a marked multi-output case"

print("\nINTEGRATION_OK")
