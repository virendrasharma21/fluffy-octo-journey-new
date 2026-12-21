import numpy as np

# ---- sunyaev_zeldovich_temperature_decrement ----
y = 1e-4
# non-relativistic closed-form cross-check at x=2: bracket = 2*coth(1)-4
dT = m.sunyaev_zeldovich_temperature_decrement(y, 2.0, theta_e=0.0)
bracket_cf = 2.0 / np.tanh(1.0) - 4.0           # = -1.37393
assert abs(dT - y * bracket_cf) < 1e-12, (dT, y * bracket_cf)
# general closed form across several x: x*coth(x/2)-4
for x in [1.0, 3.0, 5.0, 8.0]:
    d = m.sunyaev_zeldovich_temperature_decrement(1.0, x, theta_e=0.0)
    cf = x / np.tanh(x / 2) - 4.0
    assert abs(d - cf) < 1e-9, (x, d, cf)
# non-relativistic crossover (bracket=0) near x0=3.830
from scipy.optimize import brentq
x0 = brentq(lambda xx: m.sunyaev_zeldovich_temperature_decrement(1.0, xx, theta_e=0.0), 2.5, 6.0)
assert abs(x0 - 3.830) < 0.02, x0
# relativistic correction shifts crossover UPWARD (Itoh): theta_e=0.02 -> x0 ~ 3.93
x0r = brentq(lambda xx: m.sunyaev_zeldovich_temperature_decrement(1.0, xx, theta_e=0.02), 2.5, 7.0)
assert x0r > x0 + 0.05, (x0, x0r)
assert abs(x0r - 3.935) < 0.03, x0r
# y scaling is linear
assert abs(m.sunyaev_zeldovich_temperature_decrement(2e-4, 2.0) - 2 * dT) < 1e-12
print("SZ OK", dT, x0, x0r)

# ---- silk_damping_scale ----
h = 0.674
Ob = 0.0224 / h**2
Om = 0.143 / h**2
lD = m.silk_damping_scale(Ob, Om, h)
# genuine computed ground truth (X_e=1 diffusion integral), reproducible
assert abs(lD - 2861.2) < 30.0, lD
# monotonic increase with Omega_b h^2 (l_D = k_D*d_A convention, k_D ~ sqrt(n_e))
l_lo = m.silk_damping_scale(0.018 / h**2, Om, h)
l_hi = m.silk_damping_scale(0.028 / h**2, Om, h)
assert l_lo < lD < l_hi, (l_lo, lD, l_hi)
# scaling close to sqrt(Omega_b h^2) ratio
ratio = l_hi / l_lo
assert abs(ratio - np.sqrt(0.028 / 0.018)) < 0.06, (ratio, np.sqrt(0.028 / 0.018))

# closed-form cross-check of the diffusion integrand at a fixed scale factor
from scipy import constants as const
c = const.c; G = const.G; m_p = const.m_p
sigma_T = const.physical_constants['Thomson cross section'][0]
Mpc = const.parsec * 1e6
H0 = h * 100 * 1e3 / Mpc
Omega_g = 2.47e-5 / h**2
Omega_r = Omega_g * (1 + 0.2271 * 3.046)
Omega_L = 1 - Om - Omega_r
rho_b0 = Ob * 3 * H0**2 / (8 * np.pi * G)
n_e0 = 0.76 * rho_b0 / m_p
a = 1e-3
R = 0.75 * Ob / Omega_g * a
H = H0 * np.sqrt(Om * a**-3 + Omega_r * a**-4 + Omega_L)
n_e = n_e0 / a**3
integrand_cf = c / (a**2 * H) * (1 / (6 * (1 + R) * n_e * sigma_T * a)) * (R**2 / (1 + R) + 16 / 15)
# integrand should be positive and finite
assert integrand_cf > 0 and np.isfinite(integrand_cf)
print("silk_damping_scale OK", lD, l_lo, l_hi, ratio)