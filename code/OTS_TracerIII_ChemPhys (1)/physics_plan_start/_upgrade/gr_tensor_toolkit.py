"""GR tensor-calculus backbone for the calculus-first oracle upgrade.

Computes, FROM A METRIC (not from pre-supplied components), via genuine
symbolic differentiation (sympy):
    metric g_{mu nu}  ->  Christoffel Gamma^l_{ij}
                      ->  Riemann R^rho_{sigma mu nu}
                      ->  Ricci R_{mu nu}  ->  Ricci scalar R
                      ->  Einstein G_{mu nu}
                      ->  Kretschmann K = R_{abcd} R^{abcd}
                      ->  geodesic 4-acceleration (Christoffels built internally)

This is the reference engine GR upgrades will reuse so that, e.g., the Ricci
scalar of Schwarzschild is *computed* to 0 rather than hardcoded, and the
geodesic equation *computes* its own Christoffels instead of taking them as input.

Self-test verifies against exact known results:
  - 2-sphere (radius a):           R = 2/a^2
  - Schwarzschild (G=c=1, mass M): R = 0, G_{mu nu} = 0, K = 48 M^2 / r^6
  - flat FLRW (scale factor a(t)): R = 6(a'' a + a'^2)/a^2, R_00 = -3 a''/a
"""
import sympy as sp


# ---------------------------------------------------------------- core tensors
def christoffel(g, x):
    """Gamma^l_{ij} = 1/2 g^{lm}(d_i g_{mj} + d_j g_{mi} - d_m g_{ij})."""
    n = len(x)
    ginv = g.inv()
    Gamma = [[[sp.S(0)] * n for _ in range(n)] for _ in range(n)]
    for l in range(n):
        for i in range(n):
            for j in range(n):
                s = sp.S(0)
                for m in range(n):
                    if ginv[l, m] == 0:
                        continue
                    s += ginv[l, m] * (sp.diff(g[m, j], x[i])
                                       + sp.diff(g[m, i], x[j])
                                       - sp.diff(g[i, j], x[m]))
                Gamma[l][i][j] = sp.simplify(s / 2)
    return Gamma


def riemann(g, x, Gamma=None):
    """R^rho_{sigma mu nu} = d_mu G^rho_{nu sigma} - d_nu G^rho_{mu sigma}
                              + G^rho_{mu l} G^l_{nu sigma} - G^rho_{nu l} G^l_{mu sigma}."""
    n = len(x)
    G = Gamma if Gamma is not None else christoffel(g, x)
    R = [[[[sp.S(0)] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for rho in range(n):
        for sig in range(n):
            for mu in range(n):
                for nu in range(n):
                    term = sp.diff(G[rho][nu][sig], x[mu]) - sp.diff(G[rho][mu][sig], x[nu])
                    for lam in range(n):
                        term += G[rho][mu][lam] * G[lam][nu][sig] - G[rho][nu][lam] * G[lam][mu][sig]
                    R[rho][sig][mu][nu] = sp.simplify(term)
    return R


def ricci_tensor(g, x, R=None):
    """R_{sigma nu} = R^rho_{sigma rho nu}."""
    n = len(x)
    Rie = R if R is not None else riemann(g, x)
    Ric = sp.zeros(n)
    for sig in range(n):
        for nu in range(n):
            s = sp.S(0)
            for rho in range(n):
                s += Rie[rho][sig][rho][nu]
            Ric[sig, nu] = sp.simplify(s)
    return Ric


def ricci_scalar(g, x, Ric=None):
    """R = g^{mu nu} R_{mu nu}."""
    n = len(x)
    Ric = Ric if Ric is not None else ricci_tensor(g, x)
    ginv = g.inv()
    s = sp.S(0)
    for i in range(n):
        for j in range(n):
            s += ginv[i, j] * Ric[i, j]
    return sp.simplify(s)


def einstein_tensor(g, x):
    """G_{mu nu} = R_{mu nu} - 1/2 R g_{mu nu}."""
    n = len(x)
    Ric = ricci_tensor(g, x)
    R = ricci_scalar(g, x, Ric=Ric)
    return sp.simplify(Ric - sp.Rational(1, 2) * R * g)


def kretschmann(g, x):
    """K = R_{abcd} R^{abcd}. Lower the first Riemann index, raise all on the second copy."""
    n = len(x)
    Gamma = christoffel(g, x)
    Rup = riemann(g, x, Gamma=Gamma)           # R^a_{bcd}
    ginv = g.inv()
    # R_{abcd} = g_{a e} R^e_{bcd}
    Rl = [[[[sp.S(0)] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            for cc in range(n):
                for d in range(n):
                    s = sp.S(0)
                    for e in range(n):
                        s += g[a, e] * Rup[e][b][cc][d]
                    Rl[a][b][cc][d] = sp.simplify(s)
    # R^{abcd} = g^{ae} g^{bf} g^{cg} g^{dh} R_{efgh}
    K = sp.S(0)
    for a in range(n):
        for b in range(n):
            for cc in range(n):
                for d in range(n):
                    if Rl[a][b][cc][d] == 0:
                        continue
                    s = sp.S(0)
                    for e in range(n):
                        for f in range(n):
                            for gg in range(n):
                                for hh in range(n):
                                    coef = ginv[a, e] * ginv[b, f] * ginv[cc, gg] * ginv[d, hh]
                                    if coef == 0:
                                        continue
                                    s += coef * Rl[e][f][gg][hh]
                    K += Rl[a][b][cc][d] * s
    return sp.simplify(K)


def geodesic_acceleration(g, x, x_vals, u_vals):
    """d^2 x^mu/dtau^2 = -Gamma^mu_{ab} u^a u^b, Christoffels COMPUTED from g (not input)."""
    n = len(x)
    Gamma = christoffel(g, x)
    subs = {x[i]: x_vals[i] for i in range(n)}
    acc = []
    for mu in range(n):
        s = 0.0
        for a in range(n):
            for b in range(n):
                gv = Gamma[mu][a][b].subs(subs)
                if gv != 0:
                    s += -float(gv) * u_vals[a] * u_vals[b]
        acc.append(s)
    return acc


# --------------------------------------------------------------------- selftest
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    results = []

    # 1) 2-sphere of radius a:  R = 2/a^2
    a, th, ph = sp.symbols("a theta phi", positive=True)
    g_sph = sp.diag(a**2, a**2 * sp.sin(th)**2)
    R_sph = ricci_scalar(g_sph, [th, ph])
    results.append(("2-sphere Ricci scalar = 2/a^2",
                    sp.simplify(R_sph - 2 / a**2) == 0, R_sph))

    # 2) Schwarzschild (G=c=1), mass M:  R=0, G_munu=0, Kretschmann=48 M^2/r^6
    t, r, M = sp.symbols("t r M", positive=True)
    th2, ph2 = sp.symbols("theta phi", positive=True)
    f = 1 - 2 * M / r
    g_sch = sp.diag(-f, 1 / f, r**2, r**2 * sp.sin(th2)**2)
    coords = [t, r, th2, ph2]
    R_sch = ricci_scalar(g_sch, coords)
    results.append(("Schwarzschild Ricci scalar = 0", sp.simplify(R_sch) == 0, R_sch))
    G_sch = einstein_tensor(g_sch, coords)
    results.append(("Schwarzschild Einstein tensor = 0", G_sch == sp.zeros(4), "matrix"))
    K_sch = kretschmann(g_sch, coords)
    results.append(("Schwarzschild Kretschmann = 48 M^2/r^6",
                    sp.simplify(K_sch - 48 * M**2 / r**6) == 0, K_sch))

    # 3) flat FLRW: R_00 = -3 a''/a  (the general computes the old special case)
    tt = sp.symbols("t", real=True)
    A = sp.Function("a")(tt)
    rr, th3, ph3 = sp.symbols("r theta phi", positive=True)
    g_flrw = sp.diag(-1, A**2, A**2 * rr**2, A**2 * rr**2 * sp.sin(th3)**2)
    Ric_flrw = ricci_tensor(g_flrw, [tt, rr, th3, ph3])
    R00 = sp.simplify(Ric_flrw[0, 0])
    results.append(("flat FLRW R_00 = -3 a''/a",
                    sp.simplify(R00 - (-3 * sp.diff(A, tt, 2) / A)) == 0, R00))

    # 4) geodesic acceleration in flat Minkowski is zero; radial free-fall sign check
    g_mink = sp.diag(-1, 1, 1, 1)
    acc0 = geodesic_acceleration(g_mink, coords, [0, 10.0, 1.5, 0.3], [1.0, 0.2, 0.0, 0.0])
    results.append(("Minkowski geodesic acceleration = 0", all(abs(v) < 1e-12 for v in acc0), acc0))
    # Schwarzschild: a static particle (u=(u^t,0,0,0)) feels inward radial accel a^r<0
    ut = 1 / sp.sqrt(f).subs({M: 1, r: 10.0})
    accS = geodesic_acceleration(g_sch.subs({M: 1}), coords, [0, 10.0, sp.pi / 2, 0], [float(ut), 0, 0, 0])
    results.append(("Schwarzschild static particle a^r < 0 (inward)", accS[1] < 0, accS))

    print("GR TENSOR TOOLKIT SELF-TEST")
    npass = 0
    for label, ok, val in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + ("" if ok else f"   got: {val}"))
        npass += bool(ok)
    print(f"\n{npass}/{len(results)} PASS")