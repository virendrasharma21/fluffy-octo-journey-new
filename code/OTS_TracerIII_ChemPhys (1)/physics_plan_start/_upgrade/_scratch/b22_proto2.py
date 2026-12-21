"""Prototype the harder numerical pieces: ADM mass surface integral, geodesic
deviation contraction, fr-gravity box term, extrinsic curvature."""
import importlib.util, math
import numpy as np, sympy as sp
from scipy import constants as const, integrate

P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
G = m.G; c = m.c

# ============ ADM mass surface integral ============
# M_ADM = 1/(16 pi G) lim oint (d_j g_ij - d_i g_jj) n^i dS
# For g_ij = (1 + 2GM/(c^2 r)) delta_ij  (isotropic-ish linearized).
# NOTE: the standard ADM result needs the factor convention. Let's derive:
# phi = 2GM/(c^2 r). g_ij = (1+phi) delta_ij. h_ij = phi delta_ij.
# integrand = d_j h_ij - d_i h_jj summed with n^i.
#   d_j h_ij = d_i phi  (since h_ij = phi delta_ij, sum_j d_j(phi delta_ij)=d_i phi)
#   d_i h_jj = d_i (3 phi) = 3 d_i phi
#   (d_j h_ij - d_i h_jj) n^i = (d_i phi - 3 d_i phi) n^i = -2 (d_i phi) n^i = -2 dphi/dr (since n^i radial)
# dphi/dr = -2GM/(c^2 r^2). So integrand = -2 * (-2GM/(c^2 r^2)) = 4GM/(c^2 r^2).
# oint dS = 4 pi r^2. So oint integrand dS = 4GM/(c^2 r^2) * 4 pi r^2 = 16 pi G M / c^2.
# M_ADM = 1/(16 pi G) * 16 pi G M / c^2 = M / c^2  ??? Off by c^2.
# The correct ADM normalization with SI metric (dimensionless g_ij) gives mass in kg:
#   M_ADM = c^2/(16 pi G) oint (...) dS.  Let's check: c^2/(16 pi G)*16 pi G M/c^2 = M. YES.
# So the SI-correct prefactor is c^2/(16 pi G), NOT 1/(16 pi G) (which assumes geometric units).
M_sun = 1.98847e30
def g_ij_func(x, y, z):
    r = math.sqrt(x*x + y*y + z*z)
    phi = 2.0 * G * M_sun / (c**2 * r)
    return (1.0 + phi) * np.eye(3)

def adm_test(g_func, r_b, n_theta=64, n_phi=128, h_rel=1e-4):
    # Gauss-Legendre in cos(theta) for the 2-sphere; trapezoid in phi (periodic).
    mu_nodes, mu_w = np.polynomial.legendre.leggauss(n_theta)  # cos theta in [-1,1]
    phis = np.linspace(0.0, 2*np.pi, n_phi, endpoint=False)
    dphi = 2*np.pi / n_phi
    h = h_rel * r_b
    total = 0.0
    for ci, mu in enumerate(mu_nodes):
        sinth = math.sqrt(max(0.0, 1.0 - mu*mu))
        for ph in phis:
            nx = sinth*math.cos(ph); ny = sinth*math.sin(ph); nz = mu
            x0 = r_b*nx; y0 = r_b*ny; z0 = r_b*nz
            n = np.array([nx, ny, nz])
            # numerical gradient of g_ij via central differences:
            # dg[k][i][j] = d g_ij / d x_k
            dg = np.zeros((3,3,3))
            base = [x0, y0, z0]
            for k in range(3):
                p_plus = list(base); p_plus[k]+=h
                p_minus = list(base); p_minus[k]-=h
                gp = g_func(*p_plus); gm = g_func(*p_minus)
                dg[k] = (gp - gm)/(2*h)
            # integrand = sum_{i,j} (d_j g_ij - d_i g_jj) n^i
            integ = 0.0
            for i in range(3):
                term = 0.0
                for j in range(3):
                    term += dg[j][i][j] - dg[i][j][j]
                integ += term * n[i]
            # dS = r^2 dOmega; gauss-leg over mu already includes weight; phi trapz=dphi
            total += integ * (r_b**2) * mu_w[ci] * dphi
    return (c**2 / (16.0*np.pi*G)) * total

r_s = 2*G*M_sun/c**2
val = adm_test(g_ij_func, 1e6 * r_s)
print("ADM mass (M_sun units):", val, "ratio:", val/M_sun)

# flat
def flat(x,y,z): return np.eye(3)
print("ADM flat:", adm_test(flat, 1e6*r_s))

# ============ geodesic deviation contraction (Schwarzschild, G=c=1) ============
print("--- geodesic deviation ---")
t, r, th, ph, M = sp.symbols('t r theta phi M', positive=True)
f = 1 - 2*M/r
gS = sp.Matrix([[-f,0,0,0],[0,1/f,0,0],[0,0,r**2,0],[0,0,0,r**2*sp.sin(th)**2]])
coordsS=[t,r,th,ph]
Riem = m.riemann_tensor(gS, coordsS)  # R^rho_{sig mu nu}
# D^2 xi^a/dtau^2 = -R^a_{bcd} u^b xi^c u^d
# static observer u^a = (1/sqrt(f),0,0,0); xi radial (0,1,0,0)
subs = {M:1.0, r:10.0, th:sp.pi/2}
uval = [1.0/math.sqrt(1-2*1.0/10.0), 0.0, 0.0, 0.0]
xival = [0.0, 1.0, 0.0, 0.0]
Rn = np.zeros((4,4,4,4))
for A in range(4):
  for B in range(4):
    for Cc in range(4):
      for D in range(4):
        Rn[A][B][Cc][D] = float(Riem[A][B][Cc][D].subs(subs))
acc = np.einsum('abcd,b,c,d->a', Rn, uval, xival, uval)
acc = -acc
print("deviation accel a^a =", acc)
# expected radial tidal accel ~ -2M/r^3 * (u^t)^2 ... let's check magnitude
print("expected ~ -2*M/r^3 *(u^t)^2 =", -2*1.0/10.0**3 * uval[0]**2)
print("a^r =", acc[1])
print("DONE2")