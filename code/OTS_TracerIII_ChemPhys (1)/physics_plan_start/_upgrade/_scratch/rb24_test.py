import numpy as np
import sympy as sp

cc = m.c  # speed of light from oracle

# ===== 1. fiber_dispersion_parameter ========================================
# Fused-silica Sellmeier default at 1.55 um -> D ~ +21.9 ps/(nm km) = +2.19e-5 s/m^2
D155 = fiber_dispersion_parameter(wavelength=1.55e-6)
assert abs(D155 - 2.19e-5) < 0.1e-5, D155
assert 1.5e-5 < D155 < 2.5e-5, D155            # ~ +20 ps/(nm km) band
# zero-dispersion wavelength (material) ~1.2728 um -> D crosses zero (root of d2n/dlam2).
from scipy import optimize
zdw = optimize.brentq(lambda L: fiber_dispersion_parameter(wavelength=L), 1.1e-6, 1.4e-6)
assert 1.26e-6 < zdw < 1.29e-6, zdw             # material ZDW ~1.273 um
assert abs(fiber_dispersion_parameter(wavelength=zdw)) < 1e-9, "D->0 at material ZDW"
# sign flip across the ZDW (normal vs anomalous): D<0 below ZDW, D>0 above
assert fiber_dispersion_parameter(wavelength=1.1e-6) < 0, "below ZDW must be normal (D<0)"
assert fiber_dispersion_parameter(wavelength=1.55e-6) > 0, "above ZDW must be anomalous (D>0)"
# legacy scalar path still works: D = -(lam/c)*d2n
D_leg = fiber_dispersion_parameter(wavelength=1.55e-6, d2n_dlambda2=-4.238e9)
assert abs(D_leg - (-(1.55e-6 / cc) * (-4.238e9))) < 1e-12, D_leg
# custom n(lambda) model: constant n -> d2n/dlam2=0 -> D=0
D_const = fiber_dispersion_parameter(n_func=lambda L: 1.5, wavelength=1.3e-6)
assert abs(D_const) < 1e-10, D_const
print("fiber_dispersion_parameter OK", D155, "ZDW(um)", zdw * 1e6)

# ===== 2. transformation_optics_epsilon_mu ==================================
# Default Pendry cylindrical cloak at r=1.5: eps' anisotropic, three distinct eigenvalues.
eps_p, mu_p = transformation_optics_epsilon_mu()
eigs = np.sort(np.linalg.eigvalsh(0.5 * (eps_p + eps_p.T)))
# distinctness (the whole point of transformation optics) and known cloak principal values
assert np.ptp(eigs) > 0.5, eigs                                   # strongly anisotropic
assert (eigs[1] - eigs[0]) > 1e-3 and (eigs[2] - eigs[1]) > 1e-3, eigs   # all distinct
assert np.allclose(eigs, [0.42857143, 1.71428571, 2.33333333], atol=1e-3), eigs
# rigorous invariant: det(eps') = det(eps_orig)/det(J).  Recompute J for the default Cartesian cloak.
R1, R2 = 1.0, 2.0
def cloak(x):
    x_, y_, z_ = x
    r = np.hypot(x_, y_)
    s = (R1 + r * (R2 - R1) / R2) / r
    return np.array([s * x_, s * y_, z_])
x0 = np.array([1.5, 0.0, 0.0]); hh = 1e-6
J = np.zeros((3, 3))
for kc in range(3):
    dx = np.zeros(3); st = hh * (abs(x0[kc]) + 1.0); dx[kc] = st
    J[:, kc] = (cloak(x0 + dx) - cloak(x0 - dx)) / (2 * st)
assert abs(np.linalg.det(eps_p) - 1.0 / np.linalg.det(J)) < 1e-6, (np.linalg.det(eps_p), 1/np.linalg.det(J))
# CROSS-VALIDATION: identity map J=I -> eps'=eps_orig, mu'=mu_orig (no anisotropy).
eps0 = np.diag([2.0, 3.0, 4.0])
eps_id, mu_id = transformation_optics_epsilon_mu(J_jacobian=np.eye(3),
                                                 epsilon_orig=eps0, mu_orig=np.eye(3))
assert np.allclose(eps_id, eps0), eps_id
assert np.allclose(mu_id, np.eye(3)), mu_id
# generic numeric Jacobian path: eps'=J eps J^T/det J for eps=I
Jt = np.array([[2.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
eps_t, _ = transformation_optics_epsilon_mu(J_jacobian=Jt)
assert np.allclose(eps_t, (Jt @ np.eye(3) @ Jt.T) / np.linalg.det(Jt)), eps_t
print("transformation_optics_epsilon_mu OK eigs", np.round(eigs, 4))

# ===== 3. grating_compressor_gdd ============================================
d = 1.0 / 1200e3; theta = np.deg2rad(30.0); lam = 800e-9; L = 0.2
gdd = grating_compressor_gdd(d_grating=d, theta_incidence=theta, wavelength=lam, L_grating=L)
# closed-form cross-check
m_ord = lam / d - np.sin(theta)
gdd_closed = -lam**3 * L / (np.pi * cc**2 * d**2 * (1 - m_ord**2)**1.5)
assert gdd < 0, gdd                                              # anomalous (negative) sign
assert abs(gdd - gdd_closed) < 1e-2 * abs(gdd_closed), (gdd, gdd_closed)   # <1%
assert abs(gdd - (-7.460e-25)) < 1e-27, gdd
# user-supplied spectral phase path: phi = a*omega^2 -> d2phi/domega2 = 2a (exact derivative)
omega = sp.symbols('omega', positive=True)
a_coef = 1.234e-25
gdd_quad = grating_compressor_gdd(phi_of_omega=a_coef * omega**2, omega0=2.4e15)
assert abs(gdd_quad - 2 * a_coef) < 1e-30, gdd_quad
print("grating_compressor_gdd OK", gdd, "closed", gdd_closed)

# ===== 4. fiber_dispersion_slope ============================================
lam0 = 1.55e-6; S0 = 0.09
S = fiber_dispersion_slope(lam=lam0, lam0=lam0, S0=S0)
assert abs(S - S0) < 1e-4 * abs(S0), S          # dD/dlambda(lam0)=S0 from the built D model
# closed-form cross-check S0/4(1+3 lam0^4/lam^4) at lam=lam0 = S0
S_closed = (S0 / 4.0) * (1.0 + 3.0 * lam0**4 / lam0**4)
assert abs(S_closed - S0) < 1e-12, S_closed
assert abs(S - S_closed) < 1e-3 * abs(S0), (S, S_closed)
# at lam != lam0 the slope follows S0/4(1+3 lam0^4/lam^4); check at lam=1.6um
lam_op = 1.6e-6
S_op = fiber_dispersion_slope(lam=lam_op, lam0=lam0, S0=S0)
S_op_closed = (S0 / 4.0) * (1.0 + 3.0 * lam0**4 / lam_op**4)
assert abs(S_op - S_op_closed) < 1e-3 * abs(S_op_closed), (S_op, S_op_closed)
# custom D_func: linear D(lambda)=m*lambda -> dD/dlambda = m (exact)
S_lin = fiber_dispersion_slope(lam=1.5e-6, D_func=lambda L: 1234.0 * L)
assert abs(S_lin - 1234.0) < 1e-6, S_lin
print("fiber_dispersion_slope OK", S, "closed", S_closed)

# ===== 5. modulation_instability_gain =======================================
omega = sp.symbols('omega', real=True)
om0 = 1.0
n_disp = 1.45 - 0.01 * (omega - om0)**2
k_disp = n_disp * omega / cc
gamma = 1.3e-3; P = 1.0
# beta_2 = d2k/domega2 at omega0 (negative -> anomalous)
beta2 = float(sp.diff(k_disp, omega, 2).subs(omega, om0))
assert beta2 < 0, beta2
Om_peak = np.sqrt(2 * gamma * P / abs(beta2))     # peak-gain modulation frequency
g_peak = modulation_instability_gain(gamma, P, k_of_omega=k_disp, omega0=om0, omega_mod=Om_peak)
assert abs(g_peak - gamma * P) < 1e-3 * (gamma * P), (g_peak, gamma * P)   # g_peak = gamma*P
# cutoff Omega_c = sqrt(4 gamma P/|beta2|); beyond it gain = 0
Om_c = np.sqrt(4 * gamma * P / abs(beta2))
g_cut = modulation_instability_gain(gamma, P, k_of_omega=k_disp, omega0=om0, omega_mod=1.1 * Om_c)
assert g_cut == 0.0, g_cut
# scan confirms the maximum equals gamma*P at Om_peak
Oms = np.linspace(1e-3 * Om_c, 0.999 * Om_c, 4000)
gs = np.array([modulation_instability_gain(gamma, P, k_of_omega=k_disp, omega0=om0, omega_mod=o) for o in Oms])
assert abs(gs.max() - gamma * P) < 1e-2 * (gamma * P), gs.max()
imax = int(np.argmax(gs))
assert abs(Oms[imax] - Om_peak) < 5e-2 * Om_peak, (Oms[imax], Om_peak)
# legacy beta_2 path: normal GVD (beta_2>0) -> no MI
g_normal = modulation_instability_gain(gamma, P, beta_2=+1e-26, omega_mod=Om_peak)
assert g_normal == 0.0, g_normal
# legacy beta_2 path reproduces same peak as the derived one
g_peak_leg = modulation_instability_gain(gamma, P, beta_2=beta2, omega_mod=Om_peak)
assert abs(g_peak_leg - gamma * P) < 1e-3 * (gamma * P), g_peak_leg
print("modulation_instability_gain OK", g_peak, "beta2", beta2)

print("all-assertions-passed")
