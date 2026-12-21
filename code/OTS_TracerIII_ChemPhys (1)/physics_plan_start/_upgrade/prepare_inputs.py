"""Prepare upgrade inputs: dedupe flagged, drop hallucinated names, inject the
two user-named offenders the auditors missed, and extract each function's EXACT
current source (incl trailing inline '# check:' comments) so the integrator's
old-text match is deterministic and agents only author the new body + test."""
import ast, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
SRC = os.path.join(ROOT, "data", "File", "physics_functions_01-06-2026.py")

flagged = json.load(open(os.path.join(UP, "audit_flagged.json"), encoding="utf-8"))
idx = {it["name"]: it for it in json.load(open(os.path.join(UP, "function_index.json"), encoding="utf-8"))}
lines = open(SRC, encoding="utf-8").read().splitlines()


def extract_source(name):
    """Exact source: def line .. AST end, extended over trailing indented # comments."""
    it = idx[name]
    start, end = it["start"], it["end"]            # 1-based, end inclusive (AST)
    while end < len(lines) and re.match(r"^\s+#", lines[end]):  # lines[end] = line end+1 (1-based)
        end += 1
    return "\n".join(lines[start - 1:end])


# dedupe by name (keep highest severity), drop unknown/placeholder names
best = {}
for f in flagged:
    n = f["name"]
    if n not in idx:
        continue  # hallucinated placeholder etc.
    if n not in best or f.get("severity", 0) > best[n].get("severity", 0):
        best[n] = f

# inject the two user-named offenders the auditors left as KEEP
inject = {
    "ricci_scalar_schwarzschild": {
        "name": "ricci_scalar_schwarzschild", "line": idx["ricci_scalar_schwarzschild"]["start"],
        "domain": "General Relativity", "classification": "BOTH", "calculus_kind": "tensor_derivative",
        "severity": 5,
        "problem": "Returns the literal 0.0. The user wants R COMPUTED from the Schwarzschild metric via Christoffels->Riemann->Ricci->scalar, which then yields ~0 as a DERIVED result (uses the new ricci_scalar_general helper).",
        "proposed_math": "R = g^{mu nu} R_{mu nu}, built from the Schwarzschild metric diag(-(1-2GM/(c^2 r)), 1/(1-2GM/(c^2 r)), r^2, r^2 sin^2 th); equals 0 in vacuum.",
        "proposed_signature": "ricci_scalar_schwarzschild(M, r, theta=pi/2): build the metric symbolically, call ricci_scalar_general, return the computed scalar (~0).",
        "computation_strategy": "sympy symbolic Christoffel/Riemann/Ricci via the new ricci_scalar_general(metric, coords) helper; substitute numeric M,r; return float.",
        "proposed_check": "Any M,r outside horizon -> |R| < 1e-6 (computed, not hardcoded). Cross-check Kretschmann = 48 G^2 M^2/c^4 r^6 != 0 to prove curvature is real.",
    },
    "young_equation_contact_angle": {
        "name": "young_equation_contact_angle", "line": idx["young_equation_contact_angle"]["start"],
        "domain": "Soft Matter Physics", "classification": "GENERALIZE", "calculus_kind": "none",
        "severity": 4,
        "problem": "Implements only the r->infinity Young limit cos th=(gsv-gsl)/glv, deleting the line-tension term. User wants the general modified-Young form keeping -tau/(glv r).",
        "proposed_math": "cos(theta) = (gamma_sv - gamma_sl)/gamma_lv - tau/(gamma_lv * r) (modified Young; classic Young is the tau=0 / r->inf limit).",
        "proposed_signature": "young_equation_contact_angle(gamma_sv, gamma_sl, gamma_lv, tau=0.0, r=np.inf): keep backward-compatible defaults (tau=0 -> classic).",
        "computation_strategy": "Algebraic with the added line-tension term; np.clip the cosine to [-1,1].",
        "proposed_check": "tau=0 -> classic Young recovered exactly; tau>0, finite r -> contact angle increases (cos decreases). e.g. gsv=0.05,gsl=0.03,glv=0.04,tau=1e-11,r=1e-7 -> cos shifted by -tau/(glv r).",
    },
}
for n, e in inject.items():
    if n in idx:
        best[n] = e  # override (force-include even if auditors kept it)

prepared = []
for n, f in best.items():
    f = dict(f)
    f["old_source"] = extract_source(n)
    f["start"], f["end_ast"] = idx[n]["start"], idx[n]["end"]
    prepared.append(f)
prepared.sort(key=lambda x: (x["domain"], -x.get("severity", 0), x["name"]))

json.dump(prepared, open(os.path.join(UP, "flagged_prepared.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"prepared {len(prepared)} upgrade targets (from {len(flagged)} raw flags)")

# sanity: every old_source must appear exactly once in the file
full = open(SRC, encoding="utf-8").read()
bad = [p["name"] for p in prepared if full.count(p["old_source"]) != 1]
print(f"old_source exact-match==1 for all: {'YES' if not bad else 'NO -> ' + str(bad[:10])}")

for nm in ["geodesic_equation", "ricci_scalar_schwarzschild", "young_equation_contact_angle"]:
    p = next(x for x in prepared if x["name"] == nm)
    print(f"\n--- {nm} (sev {p['severity']}, {p['classification']}/{p['calculus_kind']}) old_source ---")
    print(p["old_source"])