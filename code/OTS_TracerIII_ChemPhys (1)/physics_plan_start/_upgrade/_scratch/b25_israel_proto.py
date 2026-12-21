import importlib.util as u, math
import numpy as np, sympy as sp
P=r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s=u.spec_from_file_location('m',P); m=u.module_from_spec(s); s.loader.exec_module(m)
christoffel = m.christoffel_symbols
G=m.G; c=m.c

# Static spherically symmetric bulk: ds^2 = -f(r) dt^2 + dr^2/f(r) + r^2 dOmega^2.
# Hypersurface Sigma: r = R = const (timelike). Unit normal n_a points in +r.
# Coordinates (t,r,theta,phi). Tangent basis on Sigma: e_t, e_theta, e_phi (drop r).
# Extrinsic curvature K_ij = e^a_i e^b_j nabla_a n_b, where n_b = N delta^r_b normalized:
#   n_b n^b = +1 (spacelike normal) => n_r = 1/sqrt(g^{rr}) = 1/sqrt(f) ... g^{rr}=f, so n_r = 1/sqrt(f)?
#   n^a = (0, sqrt(f), 0, 0) (unit), n_a = g_ab n^b = (0, 1/sqrt(f)*?, ...).
#   g_rr = 1/f => n_r = g_rr n^r = (1/f)*sqrt(f) = 1/sqrt(f). Check n^a n_a = n^r n_r = sqrt(f)*(1/sqrt(f))?
#   = sqrt(f)*1/sqrt(f) = 1. Good (=+1 spacelike).
# K_ab = nabla_a n_b projected = (partial_a n_b - Gamma^c_{ab} n_c) on tangential a,b.
# Standard result: K_theta^theta = K_phi^phi = sqrt(f)/r ; K_t^t = f'/(2 sqrt(f)).

t,r,th,ph = sp.symbols('t r theta phi', positive=True)
M_s, R_s = sp.symbols('M_s R_s', positive=True)

def K_mixed_static(f_expr, Rval, Msub):
    coords=[t,r,th,ph]
    g = sp.diag(-f_expr, 1/f_expr, r**2, r**2*sp.sin(th)**2)
    Gam = christoffel(g, coords)
    fval = f_expr
    # unit normal lower index: n_a = (0, 1/sqrt(f), 0, 0)
    sqrtf = sp.sqrt(f_expr)
    n_low = [sp.S(0), 1/sqrtf, sp.S(0), sp.S(0)]
    # K_ab = partial_a n_b - sum_c Gamma^c_ab n_c  (full, then restrict tangential a,b != r index=1)
    n=4
    K = sp.zeros(n)
    for aa in range(n):
        for bb in range(n):
            expr = sp.diff(n_low[bb], coords[aa])
            for cc in range(n):
                expr -= Gam[cc][aa][bb]*n_low[cc]
            K[aa,bb]=sp.simplify(expr)
    # induced metric h_ab = g_ab - n_a n_b (here n_a only has r-comp). tangential indices: t,theta,phi
    ginv = g.inv()
    # raise: K^a_b = g^{ac} K_cb (restrict to tangential)
    # Just report K_theta_theta lowered and mixed
    subs={r:Rval, M_s:Msub}
    Ktt = K[2,2]  # K_{theta theta}
    g_thth = g[2,2]
    Kmix_th = sp.simplify(Ktt/g_thth)  # K^theta_theta
    Kmix_t = sp.simplify((ginv[0,0]*K[0,0]))
    return sp.simplify(Kmix_th.subs(subs)), sp.simplify(Kmix_t.subs(subs)), sp.simplify(K[2,2].subs(subs))

# Exterior Schwarzschild f = 1 - 2 G M /(c^2 r). Interior flat f=1.
f_ext = 1 - 2*G*M_s/(c**2*r)
f_int = sp.Integer(1)

Mval=m_msun=1.98892e30; Rval=1e9
Kth_ext,Kt_ext,Kthth_ext = K_mixed_static(f_ext, Rval, Mval)
Kth_int,Kt_int,Kthth_int = K_mixed_static(f_int, Rval, Mval)
print('K^th_th ext', float(Kth_ext), 'int', float(Kth_int))
# expected K^theta_theta = sqrt(f)/r
print('expected sqrt(f_ext)/R', math.sqrt(1-2*G*Mval/(c**2*Rval))/Rval, ' 1/R', 1/Rval)

# Israel: S^i_j = -(c^4/(8 pi G)) ([K^i_j] - [K] delta^i_j), [X]=X+ - X-
# Surface energy density sigma = -S^t_t / c^2  (since S^t_t = -sigma c^2 in (-+++)).
# For shell: [K^theta_theta] both angular equal. The energy density:
# sigma = -(c^2/(4 pi G R)) (sqrt(f_ext) - sqrt(f_int))  (standard, with f_int=1)
sigma_expected = -(c**2/(4*math.pi*G*Rval))*(math.sqrt(1-2*G*Mval/(c**2*Rval))-1)
print('sigma_expected', sigma_expected)

# Compute via S^t_t. Trace [K] = [K^t_t]+2[K^theta_theta].
jump_Kt = float(Kt_ext - Kt_int)
jump_Kth = float(Kth_ext - Kth_int)
trace = jump_Kt + 2*jump_Kth
Stt = -(c**4/(8*math.pi*G))*(jump_Kt - trace)   # S^t_t = -(c^4/8piG)([K^t_t]-[K])
sigma = -Stt/c**2
print('sigma from S^t_t', sigma)
# Also the angular-only formula: sigma uses [K^theta_theta]: S^t_t component
# Actually: [K^t_t]-[K] = [K^t_t]-([K^t_t]+2[K^theta_theta]) = -2[K^theta_theta]
Stt2 = -(c**4/(8*math.pi*G))*(-2*jump_Kth)
print('sigma via -2[K_th]', -Stt2/c**2, ' = (c^2/4piG)[K^th_th]*? ')
print('jump_Kth', jump_Kth)