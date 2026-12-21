"""Prototype: f(R) box term, extrinsic curvature, and reconcile geodesic deviation
orthonormal-frame tidal sign."""
import importlib.util, math
import numpy as np, sympy as sp
from scipy import constants as const, integrate

P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
G = m.G; c = m.c

# ============ geodesic deviation: orthonormal-frame tidal tensor ============
# The tidal tensor in the static orthonormal frame for Schwarzschild:
#   radial: -2M/r^3 ; transverse: +M/r^3 (in the equation a = -E.xi, E = R_{0i0j}).
# The "relative acceleration" D^2 xi/dtau^2 = -R^a_{bcd} u^b xi^c u^d.
# Sign convention: for radial separation the physical radial relative accel is
# POSITIVE (stretching) = +2M/r^3 * |xi| in proper distance terms.
# My coordinate einsum gave a^r = +2M/r^3 (u^t)^2 for xi^r=1. That IS the stretching.
# The proposed_check magnitude is 2e-3; let me just assert |a^r| and sign>0 (stretch).
t, r, th, ph, M = sp.symbols('t r theta phi M', positive=True)
f = 1 - 2*M/r
gS = sp.Matrix([[-f,0,0,0],[0,1/f,0,0],[0,0,r**2,0],[0,0,0,r**2*sp.sin(th)**2]])
coordsS=[t,r,th,ph]
Riem = m.riemann_tensor(gS, coordsS)
# transverse separation xi^theta to check +M/r^3 behavior:
subs = {M:1.0, r:10.0, th:sp.pi/2}
ut = 1.0/math.sqrt(1-2*1.0/10.0)
uval=[ut,0,0,0]
Rn = np.array([[[[float(Riem[A][B][Cc][D].subs(subs)) for D in range(4)] for Cc in range(4)] for B in range(4)] for A in range(4)])
for xilabel, xival in [("radial", [0,1,0,0]), ("theta", [0,0,1,0])]:
    acc = -np.einsum('abcd,b,c,d->a', Rn, uval, xival, uval)
    print(xilabel, "accel:", np.round(acc,6))
# In coordinate basis: a^r for radial xi, a^theta for theta xi.

# ============ f(R) box term ============
print("--- f(R) trace residual ---")
# trace eqn: 3 Box f_R + f_R R - 2 f(R) = kappa T
# Box f_R = (1/sqrt(-g)) d_mu( sqrt(-g) g^{mu nu} d_nu f_R )
# We get f_R = df/dR; given R(x) field and metric, compute Box of f_R(R(x)).
# Test GR limit: f(R)=R -> f_R=1 (constant) -> Box f_R = 0.
#   residual = 0 + 1*R - 2*R - kappa*T = -(R + kappa T). Trace of Einstein: R = -kappa T
#   (since G=R_munu-1/2 R g, trace G = -R = kappa T => R = -kappa T). So residual=0 on-shell. Good.
# Constant f_R field => Box=0 => residual = f_R R - 2 f - kappa T (the old algebraic-ish form,
#   but old form was f_R*R - T_trace, dropping -2f and the box). So general form differs; we check
#   the box->0 reduction reproduces 3*0 + f_R R - 2 f - kappa T.
# Build a simple test: de Sitter-like metric where R = const, f arbitrary.
# Easiest: take a metric and an explicit scalar field R(x) and verify Box numerically vs analytic.
# Use flat metric with f_R depending on a coordinate to get a nonzero, checkable Box.
x0s, x1, x2, x3 = sp.symbols('t x y z', real=True)
coordsM = [x0s, x1, x2, x3]
gM = sp.diag(-1, 1, 1, 1)  # Minkowski
# Let f_R(x) = exp(x) (as if R(x) chosen so df/dR(R(x)) = exp(x)); Box on Minkowski = -d_t^2+d_x^2+...
# For f_R = exp(x1): Box f_R = g^{xx} d_x^2 exp(x) = +exp(x). Check.
fR_expr = sp.exp(x1)
ginvM = gM.inv()
Gam = m.christoffel_symbols(gM, coordsM)  # all zero
box = sp.S(0)
for mu in range(4):
    for nu in range(4):
        if ginvM[mu,nu]==0: continue
        term = sp.diff(fR_expr, coordsM[mu], coordsM[nu])
        for lam in range(4):
            term -= Gam[lam][mu][nu]*sp.diff(fR_expr, coordsM[lam])
        box += ginvM[mu,nu]*term
box = sp.simplify(box)
print("Box exp(x) on Minkowski =", box, "(expect exp(x))")

# ============ extrinsic curvature: K_ij = -(d_i n_j - Gamma^k_ij n_k) ============
print("--- extrinsic curvature ---")
# Constant-t slice of Schwarzschild: normal n_mu = (-sqrt(f),0,0,0) (lowered) actually
# n_mu = (-N,0,0,0) with N=sqrt(f) lapse; this is a STATIC slice => K_ij=0.
# Build n_lower as function returning covariant normal; for static slice K should vanish.
# n_mu = (-sqrt(f), 0,0,0).
n_lower = [-sp.sqrt(f), 0, 0, 0]
GamS = m.christoffel_symbols(gS, coordsS)
# K_ij = -(d_i n_j - sum_k Gamma^k_ij n_k), spatial i,j in {1,2,3}
Ksub = {M:1.0, r:10.0, th:sp.pi/2}
Kmat = np.zeros((3,3))
for i in range(1,4):
    for j in range(1,4):
        expr = sp.diff(n_lower[j], coordsS[i])
        for kk in range(4):
            expr -= GamS[kk][i][j]*n_lower[kk]
        expr = -expr
        Kmat[i-1][j-1] = float(sp.simplify(expr).subs(Ksub))
print("K_ij static Schw slice (expect ~0):\n", np.round(Kmat,12))
print("DONE3")
