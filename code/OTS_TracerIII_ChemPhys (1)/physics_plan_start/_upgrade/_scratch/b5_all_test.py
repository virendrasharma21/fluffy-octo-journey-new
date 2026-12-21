import numpy as np

# ---------- 1. dispersion_measure_pulsar ----------
# Exponential thin-disk model: n_e(l)=n0 exp(-l/L), n0=0.03 cm^-3, L=1000 pc, d=3000 pc.
n0, L, d = 0.03, 1000.0, 3000.0
dm = m.dispersion_measure_pulsar(lambda l: n0*np.exp(-l/L), d)
dm_closed = n0*L*(1 - np.exp(-d/L))            # analytic integral = 28.51 pc cm^-3
assert abs(dm - 28.51) < 0.1, f"DM exp disk={dm}"
assert abs(dm - dm_closed) < 1e-6, f"DM vs closed form {dm} vs {dm_closed}"
# Uniform check: constant density reduces to n_e*d.
dm_uni = m.dispersion_measure_pulsar(0.03, 3000.0)
assert abs(dm_uni - 90.0) < 1e-6, f"DM uniform={dm_uni}"
dm_uni2 = m.dispersion_measure_pulsar(lambda l: 0.03, 3000.0)
assert abs(dm_uni2 - 90.0) < 1e-6, f"DM uniform callable={dm_uni2}"

# ---------- 2. sz_thermal_decrement ----------
# theta_e=0 must equal y*(x coth(x/2) - 4) exactly.
y, x = 1e-4, 2.0
sz = m.sz_thermal_decrement(y, x, theta_e=0.0)
closed = y*(x/np.tanh(x/2) - 4)
assert abs(sz - closed) < 1e-12, f"SZ nonrel {sz} vs {closed}"
# default arg (no theta_e) also non-relativistic.
assert abs(m.sz_thermal_decrement(y, x) - closed) < 1e-12
# Null of g0 at x~3.83 (217 GHz): decrement ~ 0.
sz_null = m.sz_thermal_decrement(1.0, 3.830, theta_e=0.0)
assert abs(sz_null) < 1e-3, f"SZ null {sz_null}"
# Relativistic correction shifts the null upward: at x=3.83 with theta_e>0, decrement > 0
# (positive crossing has moved to higher x), and the new null is > 3.83.
from scipy.optimize import brentq
gfun = lambda xx: m.sz_thermal_decrement(1.0, xx, theta_e=0.01)
x_null_rel = brentq(gfun, 3.0, 5.0)
assert x_null_rel > 3.83, f"rel null should exceed 3.83, got {x_null_rel}"
assert abs(x_null_rel - 3.877) < 0.02, f"rel null {x_null_rel}"

# ---------- 3. supernova_nickel_56_luminosity ----------
# t=0: only Ni decays -> L = M_Ni*6.45e43*1e-7.
L0 = m.supernova_nickel_56_luminosity(0.6, 0.0)
assert abs(L0 - 3.87e36) < 1e34, f"SN L(0)={L0}"
# solve_ivp vs analytic Bateman closed form at t=20 d.
tauNi, tauCo = 8.8, 111.3
lNi, lCo = 1/tauNi, 1/tauCo
A_Ni, A_Co = 6.45e43, 1.45e43
qNi = A_Ni/lNi
coef = lNi/(lCo-lNi)
qCo = -A_Co/(lCo*coef)
def L_analytic(M, t):
    nNi = np.exp(-lNi*t)
    nCo = coef*(np.exp(-lNi*t)-np.exp(-lCo*t))
    return M*(qNi*lNi*nNi + qCo*lCo*nCo)*1e-7
for t in [5.0, 20.0, 60.0]:
    Lv = m.supernova_nickel_56_luminosity(0.6, t)
    La = L_analytic(0.6, t)
    assert abs(Lv - La)/La < 1e-5, f"SN t={t}: ivp {Lv} vs analytic {La}"
# Late-time convergence to the fitted two-exponential (file form) within 0.1%.
def L_file(M,t):
    return M*(A_Ni*np.exp(-t/tauNi)+A_Co*np.exp(-t/tauCo))*1e-7
Lv150 = m.supernova_nickel_56_luminosity(0.6, 150.0)
assert abs(Lv150 - L_file(0.6,150.0))/L_file(0.6,150.0) < 1e-3, "late-time convergence"

# ---------- 4. astro_dust_to_gas_ratio ----------
assert abs(m.astro_dust_to_gas_ratio() - 0.01) < 1e-12             # MW default
assert abs(m.astro_dust_to_gas_ratio(1.0, 1.0) - 0.01) < 1e-12
assert abs(m.astro_dust_to_gas_ratio(0.1, 1.0) - 1e-3) < 1e-9      # SMC-like
assert abs(m.astro_dust_to_gas_ratio(2.0, 0.5) - 0.01) < 1e-12     # scales with Z and depletion

# ---------- 5. astro_hertzsprung_russell_position ----------
# MS-derived luminosity: Sun at T=5772 -> log L = 0 exactly.
assert abs(m.astro_hertzsprung_russell_position(5772.0)) < 1e-9
# A star at 10000 K -> ~1.76 (physically A-star regime, between 1.3 and 2.0).
logL_A = m.astro_hertzsprung_russell_position(10000.0)
assert 1.3 < logL_A < 2.0, f"A-star logL={logL_A}"
assert abs(logL_A - 1.759) < 0.05, f"A-star logL={logL_A}"
# Monotonic increase with T (hotter MS stars are more luminous).
assert m.astro_hertzsprung_russell_position(8000.0) > m.astro_hertzsprung_russell_position(5772.0)
# Backward-compatible (T, L) point form.
lt, ll = m.astro_hertzsprung_russell_position(5772.0, 1.0)
assert abs(lt - np.log10(5772.0)) < 1e-12 and abs(ll - 0.0) < 1e-12

print("all batch-5 assertions passed")
