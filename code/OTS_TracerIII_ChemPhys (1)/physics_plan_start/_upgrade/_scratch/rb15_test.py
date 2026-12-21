import numpy as np

# ---- 1. magnetic_helicity_conservation ----
B0 = 1e-9; kk = 1e-18; eta = 1.0
def Bff(x, y, z):
    return (0.0, B0 * np.sin(kk * x), B0 * np.cos(kk * x))
L = 1e9
bounds = ((0, L), (0, L), (0, L))
val = magnetic_helicity_conservation(Bff, bounds, eta, n_grid=16)
V = L**3
expected = -(2.0 * eta / mu_0) * kk * B0**2 * V
assert abs(val - expected) / abs(expected) < 0.02, (val, expected)
# potential / uniform field -> curl 0 -> ~0
def Bpot(x, y, z):
    return (1e-9, 0.0, 0.0)
val0 = magnetic_helicity_conservation(Bpot, bounds, eta, n_grid=12)
assert abs(val0) < abs(expected) * 1e-6, val0
print("helicity OK", val, expected)

# ---- 2. jeans_instability_magnetized ----
c_s = 2e2; v_A = 1e2; rho = 1e-18; G_const = G
# unmagnetized check: v_A=0 -> roots {0, c_s^2 k^2 - 4piGrho}
k_test = 1e-17
roots0 = jeans_instability_magnetized(c_s, 0.0, k_test, 0.7, G_const, rho)
analytic = c_s**2 * k_test**2 - 4 * np.pi * G_const * rho
assert any(abs(r - analytic) < 1e-3 * abs(analytic) for r in roots0), (roots0, analytic)
assert any(abs(r) < 1e-30 + 1e-6 * abs(analytic) for r in roots0), roots0
# classic Jeans wavenumber: omega^2=0 at k_J
k_J = np.sqrt(4 * np.pi * G_const * rho) / c_s
rk = jeans_instability_magnetized(c_s, 0.0, k_J, 0.0, G_const, rho)
assert min(rk) < 1e-3 * c_s**2 * k_J**2 + 1e-40 and abs(min(rk)) < 1e-3 * (c_s**2 * k_J**2), rk
# theta=0 (k||B): one branch = c_s^2 k^2 - 4piGrho regardless of v_A
r_par = jeans_instability_magnetized(c_s, v_A, k_test, 0.0, G_const, rho)
assert any(abs(r - analytic) < 1e-2 * abs(analytic) for r in r_par), (r_par, analytic)
# unstable when k small (gravity wins): negative root exists
r_small = jeans_instability_magnetized(c_s, v_A, 1e-19, 0.5, G_const, rho)
assert min(r_small) < 0, r_small
print("jeans OK", roots0, analytic)

# ---- 3. mhd_braginskii_viscosity_parallel ----
eta0 = mhd_braginskii_viscosity_parallel(1e19, 1000.0, m_p, 1, 17.0)
assert 0.5 < eta0 < 50.0, eta0  # order-of-magnitude Pa s
# T^{5/2} scaling at fixed n (tau_i ∝ T^{3/2}, times n k_B T): eta0 ∝ T^{5/2}
e_lo = mhd_braginskii_viscosity_parallel(1e19, 1000.0, m_p, 1, 17.0)
e_hi = mhd_braginskii_viscosity_parallel(1e19, 2000.0, m_p, 1, 17.0)
assert abs(e_hi / e_lo - 2.0**2.5) / 2.0**2.5 < 1e-6, (e_hi / e_lo, 2.0**2.5)
# default m_i = proton
assert abs(mhd_braginskii_viscosity_parallel(1e19, 1000.0) - eta0) / eta0 < 1e-12
print("braginskii OK", eta0)

# ---- 4. mhd_spindown_fn ----
B = 1e8; P = 0.033; R = 1e4
L_int = mhd_spindown_fn(B, P, R, alpha=np.pi / 2)
Om = 2 * np.pi / P
L_closed = B**2 * R**6 * Om**4 / (6 * mu_0 * c**3)
assert abs(L_int - L_closed) / L_closed < 1e-6, (L_int, L_closed)
# aligned rotator alpha=0 -> no radiation
assert mhd_spindown_fn(B, P, R, alpha=0.0) < 1e-6 * L_closed
# force-free is larger and nonzero even when... (orthogonal): (1+sin^2)=2 -> 12x closed-form? check positivity & ratio>vacuum
L_ff = mhd_spindown_fn(B, P, R, alpha=np.pi / 2, force_free=True)
assert L_ff > L_int > 0, (L_ff, L_int)
print("spindown OK", L_int, L_closed)

# ---- 5. parker_instability_growth ----
# solar-photosphere-like, beta~1, long horizontal wavelength -> unstable
g = 274.0; cs = 8e3; H = 1.5e5
rho_p = 1e-4
# choose B so v_A ~ 8e3 (beta~1): v_A = B/sqrt(mu0 rho) -> B = v_A sqrt(mu0 rho)
B_beta1 = 8e3 * np.sqrt(mu_0 * rho_p)
kx = 1.1e-6; kz = 0.0
gam = parker_instability_growth(kx, kz, B_beta1, rho_p, g, cs, H)
assert 1e-2 < gam < 1e-1, gam  # growth ~ sqrt(g/H) scale (~4e-2)
# B -> very large stabilizes (tension dominates): growth -> 0
v_A_huge = 1e6
B_huge = v_A_huge * np.sqrt(mu_0 * rho_p)
gstrong = parker_instability_growth(kx, kz, B_huge, rho_p, g, cs, H)
assert gstrong == 0.0, gstrong
# short wavelength stable
gshort = parker_instability_growth(1e-4, 0.0, B_beta1, rho_p, g, cs, H)
assert gshort == 0.0, gshort
# growth bounded by sqrt(g/H) scale
assert gam < np.sqrt(g / H) * 1.2, (gam, np.sqrt(g / H))
print("parker OK", gam, gstrong)
print("ALL DONE")
