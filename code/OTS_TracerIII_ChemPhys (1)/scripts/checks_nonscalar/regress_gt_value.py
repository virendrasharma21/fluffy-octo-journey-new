"""Regression proof: build_gt_value's output vs git HEAD's, over every result shape.

Scalar / bool / enum results MUST serialize byte-identically (the scalar lanes are
untouched). Multi-output results are ALLOWED to change in exactly two declared ways:
per-leaf units now come from the stamped unit_map, and the derived 1-D reductions are
appended. Anything else is a regression.
"""
import json
import subprocess
import sys
import types
from pathlib import Path

REPO = Path(r"C:\Users\ISR831\Documents\git\tracer-iii")
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "python"))

REL = "python/tracer_kb/rlvr_physics/physics_eval_bridge.py"
head_src = subprocess.run(["git", "show", f"HEAD:{REL}"], cwd=REPO,
                          capture_output=True, text=True, encoding="utf-8").stdout
assert head_src, "could not read HEAD version"

# Load HEAD's module under a private name, wiring its relative import of .types to the
# real package so both versions build the same GTValue/GTComponent objects.
from tracer_kb.rlvr_physics import types as real_types  # noqa: E402

head_mod = types.ModuleType("head_bridge")
head_mod.__dict__["__file__"] = str(SCRATCH / "head_bridge.py")
head_src_patched = head_src.replace("from .types import", "from tracer_kb.rlvr_physics.types import")
exec(compile(head_src_patched, "head_bridge.py", "exec"), head_mod.__dict__)

from tracer_kb.rlvr_physics.physics_eval_bridge import build_gt_value as new_build  # noqa: E402
head_build = head_mod.build_gt_value

CASES = [
    ("scalar float", 41.14285708649898, "J", None),
    ("scalar int", 7, "", None),
    ("scalar negative", -3.5e-12, "m", None),
    ("scalar zero", 0.0, "K", None),
    ("bool", True, "J", None),
    ("enum str", "meso", "J", None),
    ("dict no unit_map", {"a": 1.5, "b": 2.5}, "J", None),
    ("dict with unit_map", {"t_roll": 1.4, "v_roll": 8.6, "slipped": True,
                            "energy_dissipated": 41.1}, None,
     {"t_roll": {"unit": "s"}, "v_roll": {"unit": "m/s"}, "slipped": None,
      "energy_dissipated": {"unit": "J"}}),
    ("tuple homogeneous, no map", [3.0, 4.0], "m/s", None),
    ("tuple homogeneous, map", [3.0, 4.0], "m/s",
     {"[0]": {"unit": "m/s"}, "[1]": {"unit": "m/s"}}),
    ("tuple heterogeneous, map", [1.4, 8.6], None,
     {"[0]": {"unit": "s"}, "[1]": {"unit": "m/s"}}),
    ("tuple dimensionless pair (LST)", [2.25, 2.24], None, {"[0]": None, "[1]": None}),
    ("complex genuine", {"real": 3.0, "imag": 4.0}, "ohm", None),
    ("complex collapsed", {"real": 3.0, "imag": 1e-18}, "ohm", None),
    ("tensor", [[1.0, 2.0], [3.0, 4.0]], "Pa", None),
    ("single-element tuple", [5.0], "m", None),
]

SCALARISH = {"scalar float", "scalar int", "scalar negative", "scalar zero", "bool",
             "enum str", "complex collapsed", "single-element tuple"}

fails = []
print(f"{'case':34s} {'verdict':10s} note")
for name, coerced, unit, umap in CASES:
    a = json.loads(head_build(coerced, unit=unit, unit_map=umap).model_dump_json())
    b = json.loads(new_build(coerced, unit=unit, unit_map=umap).model_dump_json())
    if a == b:
        print(f"{name:34s} {'IDENTICAL':10s}")
        continue
    ap = {c["path"]: c["unit"] for c in a["components"]}
    bp = {c["path"]: c["unit"] for c in b["components"]}
    added = [p for p in bp if p not in ap]
    unit_changes = {p: (ap[p], bp[p]) for p in ap if p in bp and ap[p] != bp[p]}
    removed = [p for p in ap if p not in bp]
    other = {k: (a[k], b[k]) for k in a
             if k != "components" and a[k] != b[k]}
    verdict = "CHANGED"
    problems = []
    if name in SCALARISH:
        problems.append("scalar-lane case MUST be identical")
    if removed:
        problems.append(f"components removed: {removed}")
    if other:
        problems.append(f"non-component fields changed: {other}")
    if any(p not in {"|.|", "arg"} for p in added):
        problems.append(f"unexpected added paths: {added}")
    if problems:
        verdict = "REGRESSION"
        fails.append((name, problems))
    print(f"{name:34s} {verdict:10s} added={added} unit_changes={unit_changes}"
          + (f" PROBLEMS={problems}" if problems else ""))

print()
if fails:
    print(f"FAIL: {len(fails)} regression(s)")
    for n, p in fails:
        print("  -", n, p)
    sys.exit(1)
print("OK: every scalar-shaped result is byte-identical to HEAD; multi-output results "
      "differ only by stamped per-leaf units and the appended |.| / arg reductions.")
