import importlib.util as u, math
import numpy as np, sympy as sp
P=r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s=u.spec_from_file_location('m',P); m=u.module_from_spec(s); s.loader.exec_module(m)

# paste candidate general implementation here for testing
def gr_israel_junction(g_plus, g_minus, coords, point, normal_index=1):
    '''docstring placeholder'''
    from scipy import constants as _const
    c_ = _const.c; G_ = _const.G
    n = len(coords)
    ni = normal_index

    def extrinsic_mixed(g):
        # unit normal to hypersurface coords[ni]=const. n_a proportional to delta^{ni}_a.
        ginv = g.inv()
        gnn = ginv[ni, ni]                       # g^{ni ni}
        norm = sp.sqrt(sp.Abs(gnn))              # |g^{ni ni}|^{1/2}
        n_low = [sp.S(0)] * n
        n_low[ni] = 1 / norm                     # lower-index unit normal (covariant)
        Gam = christoffel(g, coords)
        # K_ab = nabla_a n_b = d_a n_b - Gamma^c_ab n_c
        K = sp.zeros(n)
        for a in range(n):
            for b in range(n):
                expr = sp.diff(n_low[b], coords[a])
                for cc in range(n):
                    if Gam[cc][a][b] != 0:
                        expr -= Gam[cc][a][b] * n_low[cc]
                K[a, b] = expr
        # mixed K^a_b = g^{ac} K_cb ; project out the normal row/col (tangential only)
        Kmix = sp.zeros(n)
        for a in range(n):
            for b in range(n):
                ssum = sp.S(0)
                for cc in range(n):
                    if ginv[a, cc] != 0:
                        ssum += ginv[a, cc] * K[cc, b]
                Kmix[a, b] = ssum
        return Kmix

    christoffel = m.christoffel_symbols
    Kp = extrinsic_mixed(g_plus)
    Km = extrinsic_mixed(g_minus)
    jump = Kp - Km                                # [K^a_b]
    # zero the normal row/column (tangential projection)
    for i in range(n):
        jump[ni, i] = 0; jump[i, ni] = 0
    trace = sum(jump[i, i] for i in range(n))     # [K] = h^{ij}[K_ij] = tangential trace
    Smix = sp.zeros(n)
    pref = -(c_**4) / (8 * sp.pi * G_)
    for a in range(n):
        for b in range(n):
            val = jump[a, b] - (trace if a == b else sp.S(0))
            Smix[a, b] = pref * val
    Smix[ni, :] = sp.zeros(1, n); Smix[:, ni] = sp.zeros(n, 1)
    Snum = np.array([[float(Smix[a, b].subs(point)) for b in range(n)] for a in range(n)], dtype=float)
    return Snum

# ---- test: Schwarzschild exterior vs flat interior, static shell radius R ----
t,r,th,ph = sp.symbols('t r theta phi', positive=True)
M_s = sp.symbols('M_s', positive=True)
G=m.G; c=m.c
coords=[t,r,th,ph]
f_ext = 1 - 2*G*M_s/(c**2*r)
g_plus = sp.diag(-f_ext, 1/f_ext, r**2, r**2*sp.sin(th)**2)
g_minus = sp.diag(sp.Integer(-1), sp.Integer(1), r**2, r**2*sp.sin(th)**2)
Msun=1.98892e30; Rval=1e9
pt={r:Rval, th:math.pi/2, M_s:Msun}
S = gr_israel_junction(g_plus, g_minus, coords, pt)
print('S matrix:\n', S)
sigma = -S[0,0]/c**2
print('sigma (=-S^t_t/c^2):', sigma)
sigma_exp = -(c**2/(4*math.pi*G*Rval))*(math.sqrt(1-2*G*Msun/(c**2*Rval))-1)
print('sigma_expected:', sigma_exp, 'rel', abs(sigma-sigma_exp)/sigma_exp)

# vacuum check: identical metrics -> S=0
S0 = gr_israel_junction(g_plus, g_plus, coords, pt)
print('vacuum maxabs', np.max(np.abs(S0)))
