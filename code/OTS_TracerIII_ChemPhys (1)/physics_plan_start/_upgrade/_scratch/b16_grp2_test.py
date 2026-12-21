# ---- jerk_parameter ----
# LCDM -> j=1 exactly at z=0 and z=1
j0 = m.jerk_parameter(0.3, 0.7, w=-1.0, z=0.0)
assert abs(j0 - 1.0) < 1e-9, j0
j1 = m.jerk_parameter(0.3, 0.7, w=-1.0, z=1.0)
assert abs(j1 - 1.0) < 1e-8, j1
# flat wCDM (no Lambda): Omega_Lambda=0 so Omega_de = 1 - Om; w=-0.9
jw = m.jerk_parameter(0.3, 0.0, w=-0.9, z=0.0)
# analytic flat-wCDM jerk at z=0: j0 = 1 + (9/2) w (1+w) Omega_de
Ode = 1 - 0.3
j_analytic = 1 + 4.5 * (-0.9) * (1 + (-0.9)) * Ode
assert abs(jw - j_analytic) < 1e-9, (jw, j_analytic)
assert abs(jw - 1.0) > 0.2, jw  # genuinely != 1
# consistency: q(z=0) used internally equals deceleration_parameter for LCDM
q_ref = m.deceleration_parameter(0.3, 0.7)  # = 0.15 - 0.7 = -0.55
assert abs(q_ref - (0.15 - 0.7)) < 1e-12
print("jerk_parameter OK", j0, j1, jw, j_analytic)

# ---- slow_roll_parameter_epsilon ----
m_inf = 1e-6
def V_quad(phi):
    return 0.5 * m_inf**2 * phi**2

eps = m.slow_roll_parameter_epsilon(V_quad, 15.0, M_pl=1.0)
assert abs(eps - 2.0 / 15.0**2) < 1e-6, (eps, 2.0 / 225.0)  # 0.008889
# slow-roll ends near epsilon=1 at phi=sqrt(2)
import numpy as np
eps_end = m.slow_roll_parameter_epsilon(V_quad, np.sqrt(2.0), M_pl=1.0)
assert abs(eps_end - 1.0) < 1e-5, eps_end
# eta companion: for V~phi^2, eta = 2/phi^2 = epsilon
eps2, eta2 = m.slow_roll_parameter_epsilon(V_quad, 15.0, M_pl=1.0, return_eta=True)
assert abs(eta2 - 2.0 / 225.0) < 1e-6, eta2
assert abs(eps2 - eta2) < 1e-6, (eps2, eta2)
# default M_pl path runs (SI value) without crashing for a generic V
from scipy import constants as const
Mpl_si = np.sqrt(const.hbar * const.c / (8 * np.pi * const.G))
eps_si = m.slow_roll_parameter_epsilon(lambda p: p**2, 1e9)  # arbitrary, just exercise default
assert eps_si > 0
print("slow_roll_parameter_epsilon OK", eps, eps_end, eta2)
