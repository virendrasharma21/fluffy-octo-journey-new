"""Foundation wave: add the 6 GR tensor-calculus helpers + `import sympy as sp`,
and rewrite the three flagship offenders the user named (ricci_scalar_schwarzschild,
geodesic_equation, young_equation_contact_angle). Builds foundation_spec.json and
runs the integrator (dry run unless --apply passed through)."""
import ast, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")
HELP = os.path.join(UP, "gr_helpers_oracle.py")

# --- extract the 6 helper sources from gr_helpers_oracle.py (def line .. trailing # comments) ---
hlines = open(HELP, encoding="utf-8").read().splitlines()
htree = ast.parse("\n".join(hlines))
hfuncs = {n.name: n for n in htree.body if isinstance(n, ast.FunctionDef)}


def extract(name, src_lines, tree_funcs):
    f = tree_funcs[name]
    start, end = f.lineno, f.end_lineno
    while end < len(src_lines) and re.match(r"^\s+#", src_lines[end]):
        end += 1
    return "\n".join(src_lines[start - 1:end])


HELPERS = ["christoffel_symbols", "riemann_tensor", "ricci_tensor_general",
           "ricci_scalar_general", "einstein_tensor_general", "kretschmann_scalar_general"]

# per-helper verification snippets (mirror the proven toolkit self-test)
SPHERE = ("a, th, ph = sp.symbols('a theta phi', positive=True)\n"
          "gsph = sp.diag(a**2, a**2*sp.sin(th)**2)\n")
SCHW = ("t, r, M = sp.symbols('t r M', positive=True)\n"
        "th2, ph2 = sp.symbols('theta phi', positive=True)\n"
        "f = 1 - 2*M/r\n"
        "gsch = sp.diag(-f, 1/f, r**2, r**2*sp.sin(th2)**2)\n"
        "csch = [t, r, th2, ph2]\n")

HELPER_TESTS = {
    "christoffel_symbols": SPHERE + (
        "G = m.christoffel_symbols(gsph, [th, ph])\n"
        "assert sp.simplify(G[0][1][1] + sp.sin(th)*sp.cos(th)) == 0\n"
        "assert sp.simplify(G[1][0][1] - sp.cos(th)/sp.sin(th)) == 0\n"),
    "riemann_tensor": (
        "co = list(sp.symbols('t x y z'))\n"
        "R = m.riemann_tensor(sp.diag(-1,1,1,1), co)\n"
        "assert all(R[a][b][c][d] == 0 for a in range(4) for b in range(4) for c in range(4) for d in range(4))\n"),
    "ricci_tensor_general": SCHW + (
        "assert m.ricci_tensor_general(gsch, csch) == sp.zeros(4)\n"),
    "ricci_scalar_general": SPHERE + SCHW + (
        "assert sp.simplify(m.ricci_scalar_general(gsph, [th, ph]) - 2/a**2) == 0\n"
        "assert sp.simplify(m.ricci_scalar_general(gsch, csch)) == 0\n"),
    "einstein_tensor_general": SCHW + (
        "assert m.einstein_tensor_general(gsch, csch) == sp.zeros(4)\n"),
    "kretschmann_scalar_general": SCHW + (
        "K = m.kretschmann_scalar_general(gsch, csch)\n"
        "assert sp.simplify(K - 48*M**2/r**6) == 0\n"),
}

additions = [{"name": h, "source": extract(h, hlines, hfuncs), "test": HELPER_TESTS[h]} for h in HELPERS]

# --- flagged old_source lookup ---
prepared = {p["name"]: p for p in json.load(open(os.path.join(UP, "flagged_prepared.json"), encoding="utf-8"))}

NEW = {}
NEW["ricci_scalar_schwarzschild"] = '''def ricci_scalar_schwarzschild(M, r, theta=np.pi/2):
    """
    domain: ['General Relativity']
    subdomain: ['Schwarzschild', 'Curvature']
    function: "Ricci scalar of the Schwarzschild metric, COMPUTED from the metric via Christoffels->Riemann->Ricci (ricci_scalar_general); equals 0 in vacuum as a DERIVED result. Cross-check kretschner_scalar_schwarzschild = 48 G^2 M^2/c^4 r^6 != 0 to confirm the spacetime is genuinely curved."
    y_as_x: ['ricci_scalar_general', 'kretschner_scalar_schwarzschild']
    :param M: "Black-hole mass in kg"
    :param r: "Areal (Schwarzschild) radius in metres, r > 2GM/c^2"
    :param theta: "Polar angle in radians (default pi/2; R is theta-independent)"
    :return: "Ricci scalar R in 1/m^2 (computed; ~0 in vacuum)"
    """
    t_, r_, th_, ph_ = sp.symbols('t r theta phi', positive=True)
    rs = 2 * G * M / c**2
    f = 1 - rs / r_
    metric = sp.diag(-f, 1 / f, r_**2, r_**2 * sp.sin(th_)**2)
    R = ricci_scalar_general(metric, [t_, r_, th_, ph_])
    return float(R.subs({r_: r, th_: theta}))
    # check: any r>rs -> |R|<1e-9 (computed, not hardcoded); kretschner_scalar_schwarzschild(M,r)>0
'''

NEW["geodesic_equation"] = '''def geodesic_equation(metric, coords, x_vals, u_vals):
    """
    domain: ['General Relativity']
    subdomain: ['Geodesics', 'Equation of Motion']
    function: "Four-acceleration along a geodesic, d2x^mu/dtau2 = -Gamma^mu_{ab} u^a u^b, with the Christoffel symbols COMPUTED from the metric via christoffel_symbols (NOT supplied as input). Evaluated numerically at the given event and four-velocity."
    y_as_x: ['christoffel_symbols', 'riemann_tensor']
    :param metric: "n x n sympy Matrix g_{ij} in the coordinate symbols"
    :param coords: "list of n sympy coordinate symbols"
    :param x_vals: "numeric coordinate values at the event (length n)"
    :param u_vals: "four-velocity u^a = dx^a/dtau at the event (length n)"
    :return: "length-n list of floats: four-acceleration components"
    """
    n = len(coords)
    Gamma = christoffel_symbols(metric, coords)
    subs = {coords[i]: x_vals[i] for i in range(n)}
    acc = []
    for mu in range(n):
        s = 0.0
        for aa in range(n):
            for bb in range(n):
                gv = Gamma[mu][aa][bb].subs(subs)
                if gv != 0:
                    s += -float(gv) * u_vals[aa] * u_vals[bb]
        acc.append(s)
    return acc
    # check: Minkowski diag(-1,1,1,1) -> [0,0,0,0]; Schwarzschild static u=(u^t,0,0,0) -> a^r<0 (inward)
'''

NEW["young_equation_contact_angle"] = '''def young_equation_contact_angle(gamma_sv, gamma_sl, gamma_lv, tau=0.0, r=np.inf):
    """
    domain: ['Soft Matter Physics']
    subdomain: ['Wetting', 'Interfaces']
    function: "Modified Young equation with line tension: cos(theta) = (gamma_sv - gamma_sl)/gamma_lv - tau/(gamma_lv * r). The classic Young equation is the tau=0 (equivalently r->infinity) limit."
    y_as_x: ['wenzel_equation', 'cassie_baxter_contact_angle']
    :param gamma_sv: "Solid-vapour surface energy in J/m^2"
    :param gamma_sl: "Solid-liquid surface energy in J/m^2"
    :param gamma_lv: "Liquid-vapour surface tension in J/m^2"
    :param tau: "Line tension in J/m (default 0 -> classic Young)"
    :param r: "Radius of the circular three-phase contact line in metres (default inf -> classic Young)"
    :return: "Contact angle in radians"
    """
    cos_theta = (gamma_sv - gamma_sl) / gamma_lv - tau / (gamma_lv * r)
    return np.arccos(np.clip(cos_theta, -1, 1))
    # check: tau=0 -> classic Young; tau>0, finite r -> larger angle (smaller cos); r=inf -> classic
'''

NEW_TESTS = {
    "ricci_scalar_schwarzschild": (
        "assert abs(m.ricci_scalar_schwarzschild(1.989e30, 1e7)) < 1e-9\n"
        "assert m.kretschner_scalar_schwarzschild(1.989e30, 1e7) > 0\n"),
    "geodesic_equation": (
        "mink = sp.diag(-1,1,1,1); co = list(sp.symbols('t x y z'))\n"
        "acc = m.geodesic_equation(mink, co, [0,10.0,1.5,0.3], [1.0,0.2,0.0,0.0])\n"
        "assert all(abs(v) < 1e-12 for v in acc)\n"
        "t_, r_, th_, ph_ = sp.symbols('t r theta phi', positive=True)\n"
        "rs = 2*6.674e-11*1.989e30/(2.998e8)**2; rr = 1e7\n"
        "fexpr = 1 - rs/r_\n"
        "gs = sp.diag(-fexpr, 1/fexpr, r_**2, r_**2*sp.sin(th_)**2)\n"
        "ut = 1.0/math.sqrt(1 - rs/rr)\n"
        "accS = m.geodesic_equation(gs, [t_,r_,th_,ph_], [0, rr, math.pi/2, 0], [ut,0,0,0])\n"
        "assert accS[1] < 0\n"),
    "young_equation_contact_angle": (
        "assert abs(m.young_equation_contact_angle(0.05,0.03,0.04) - np.arccos(0.5)) < 1e-9\n"
        "c1 = m.young_equation_contact_angle(0.05,0.03,0.04)\n"
        "c2 = m.young_equation_contact_angle(0.05,0.03,0.04, tau=1e-11, r=1e-7)\n"
        "assert c2 > c1\n"),
}

upgrades = [{
    "name": "header_import_sympy",
    "old": "from scipy import special, optimize, integrate, stats\nimport warnings",
    "new": "from scipy import special, optimize, integrate, stats\nimport warnings\nimport sympy as sp",
    "test": "assert hasattr(m, 'sp')",
}]
for nm in ["ricci_scalar_schwarzschild", "geodesic_equation", "young_equation_contact_angle"]:
    upgrades.append({"name": nm, "old": prepared[nm]["old_source"], "new": NEW[nm], "test": NEW_TESTS[nm]})

spec = {"upgrades": upgrades, "additions": additions}
spec_path = os.path.join(UP, "foundation_spec.json")
json.dump(spec, open(spec_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"foundation_spec.json: {len(additions)} additions + {len(upgrades)} upgrades")

import importlib.util
s = importlib.util.spec_from_file_location("au", os.path.join(UP, "apply_upgrades.py"))
au = importlib.util.module_from_spec(s); s.loader.exec_module(au)
au.main(spec_path, apply="--apply" in sys.argv)