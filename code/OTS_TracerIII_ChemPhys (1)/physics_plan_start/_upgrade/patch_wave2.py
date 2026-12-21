"""Wave-2 fixes: inline the leaked module-level helper in tunnel_probability_rectangular,
and defer other_lorenz_fn (under-converged Lyapunov, 0.694 vs true 0.906) to wave 3
rather than accept a wrong ground-truth value."""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
UP = r"C:\Users\ISR831\Documents\git\tracer-iii\physics_plan_start\_upgrade"

spec = json.load(open(os.path.join(UP, "upgrades_wave2.json"), encoding="utf-8"))
remaining = set(json.load(open(os.path.join(UP, "remaining_wave2.json"), encoding="utf-8")))

out = []
for u in spec["upgrades"]:
    if u["name"] == "other_lorenz_fn":
        remaining.add("other_lorenz_fn")          # defer: real convergence bug
        continue
    if u["name"] == "tunnel_probability_rectangular":
        nw = u["new"].replace(
            "integrate_root_local(V_func, E, xs[i], xs[i + 1])",
            "float(optimize.brentq(lambda xx: float(V_func(xx)) - E, xs[i], xs[i + 1]))")
        nw = nw.split("\ndef integrate_root_local")[0].rstrip() + "\n"   # drop the leaked helper
        u["new"] = nw
    out.append(u)

json.dump({"upgrades": out, "additions": []},
          open(os.path.join(UP, "upgrades_wave2_patched.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(sorted(remaining), open(os.path.join(UP, "remaining_wave2.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"wave2 patched: {len(out)} upgrades (tunnel helper inlined, lorenz deferred); remaining now {len(remaining)}")
