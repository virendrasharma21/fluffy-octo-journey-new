"""Split gap additions: sanitize y_as_x (drop names not in oracle+additions),
bank the 74 clean ones (additions_gaps_pass.json), and route the 7 problem ones
(5 test-fails + 2 no-test) to repair_items.json with diagnostic hints."""
import ast, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
LIVE = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")

oracle = {n.name for n in ast.parse(open(LIVE, encoding="utf-8").read()).body if isinstance(n, ast.FunctionDef)}
adds = json.load(open(os.path.join(UP, "additions_gaps.json"), encoding="utf-8"))["additions"]

REPAIR = {
    "cm_chern_qwz_bz": "Chern number test asserted a value but got 1; check the QWZ Chern-number sign/convention (C=-1 for 0<u<2, +1 for -2<u<0, 0 otherwise) and that the test asserts the matching integer.",
    "cm_lindhard_dielectric_function": "Static epsilon wrong: got -18.76 vs +20.5 (sign flip + factor). Recheck the Lindhard polarizability sign and the prefactor; static limit q->0 must give eps = 1 + k_TF^2/q^2 > 1.",
    "cm_weiss_mean_field_magnetization_curve": "Function likely fine; the TEST's critical-exponent fit gave beta=0.117 vs mean-field 0.5. Fix the test: fit ln M vs ln((Tc-T)/Tc) only for reduced temperature in ~[1e-3, 3e-2] (very near Tc) where M~(Tc-T)^0.5.",
    "fluid_sabra_shell_model_spectrum_slope": "polyfit got an empty x-vector: the inertial-range shell selection produced no points. Fix the shell-index slicing/mask so the inertial range is non-empty, then fit the -5/3 (or anomalous) slope.",
    "topo_hofstadter_spectrum_chern_numbers": "Chern numbers came out non-integer (2.732). Compute integer Chern numbers per gap via the Diophantine/TKNN relation or a Berry-curvature plaquette sum over the magnetic BZ; assert they are integers summing appropriately.",
    "cm_double_well_wkb_instanton": "NO TEST. Add a correctness test: the WKB instanton (bounce) action should match the analytic quartic-double-well value S0 = (2/3) m omega0 a^2 (or cross-check the level splitting); assert within tolerance.",
    "gr_kerr_kretschmann_numeric": "NO TEST. Add a test: at a=0 it must reduce to Schwarzschild K=48 G^2 M^2/c^4 r^6; and it should agree with kretschmann_scalar_general evaluated on the Kerr metric at the same point.",
}


def sanitize(src, valid):
    m = re.search(r"(y_as_x:\s*)(\[[^\]]*\])", src)
    if not m:
        return src
    pairs = re.findall(r"'([^']*)'|\"([^\"]*)\"", m.group(2))
    kept = [a or b for a, b in pairs if (a or b) in valid]
    newlist = "[" + ", ".join(f"'{n}'" for n in kept) + "]"
    return src[:m.start(2)] + newlist + src[m.end(2):]


pass_add = [a for a in adds if a["name"] not in REPAIR]
valid = oracle | {a["name"] for a in pass_add}
sanit = 0
for a in pass_add:
    s2 = sanitize(a["source"], valid)
    if s2 != a["source"]:
        sanit += 1
        a["source"] = s2

json.dump({"upgrades": [], "additions": pass_add},
          open(os.path.join(UP, "additions_gaps_pass.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

repair_items = []
for a in adds:
    if a["name"] in REPAIR:
        repair_items.append({"name": a["name"], "source": a["source"], "test": a.get("test", ""), "hint": REPAIR[a["name"]]})
json.dump(repair_items, open(os.path.join(UP, "repair_items.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

print(f"pass additions: {len(pass_add)} (y_as_x sanitized in {sanit}); repair items: {len(repair_items)}")
