"""Final wave-1 test fixes: give the 2 r_s-dependent GR tests clean, self-contained
bodies (the agents dropped r_s and other scratch vars)."""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
P = r"C:\Users\ISR831\Documents\git\tracer-iii\physics_plan_start\_upgrade\upgrades_wave1_patched.json"
spec = json.load(open(P, encoding="utf-8"))
for u in spec["upgrades"]:
    if u["name"] == "christoffel_symbol_schwarzschild_ttr":
        u["test"] = ("r_s = 2*G*M_sun/c**2\nM = M_sun; r = 10*r_s\n"
                     "got = m.christoffel_symbol_schwarzschild_ttr(M, r)\n"
                     "expected = G*M/(r*(r-r_s)*c**2)\n"
                     "assert abs(got-expected) < 1e-9*abs(expected)+1e-30, (got, expected)\n")
    if u["name"] == "extrinsic_curvature_embedding":
        u["test"] = "r_s = 2*G*M_sun/c**2\n" + u["test"]
json.dump(spec, open(P, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("patched christoffel_symbol_schwarzschild_ttr + extrinsic_curvature_embedding tests")
