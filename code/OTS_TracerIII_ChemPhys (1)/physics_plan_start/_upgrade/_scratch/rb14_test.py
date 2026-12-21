import numpy as np
import sympy as sp

mu0 = m.mu_0

# ---- 1. coronal_heating_rate_estimate: Poynting flux ----
# Default braided flux tube: B_h=B_z=1e-2 T, horizontal shuffle v=1e3 m/s, n=+z.
F = coronal_heating_rate_estimate(x_bounds=(-0.5, 0.5), y_bounds=(-0.5, 0.5))
F_expected = (1e-2)**2 / mu0 * 1e3          # (B_h*B_z/mu0)*v with B_h=B_z=1e-2, v=1e3
assert abs(F - F_expected) / F_expected < 1e-6, (F, F_expected)
assert 1e4 <= F <= 1e5, F                    # active-region band cross-check
# limiting case: v parallel B -> E = -v x B = 0 -> zero Poynting flux
F0 = coronal_heating_rate_estimate(
    B_field_func=lambda x, y: np.array([1e-2, 0.0, 1e-2]),
    v_field_func=lambda x, y: np.array([1e-2, 0.0, 1e-2]))   # v || B
assert abs(F0) < 1e-6, F0
print("coronal_heating_rate_estimate OK", F)

# ---- 2. cross_helicity_mhd: volume integral of v.B ----
v0, B0 = 3.0, 4.0
box = ((0.0, 2.0), (0.0, 1.0), (0.0, 1.5))   # V = 3.0
V = 2.0 * 1.0 * 1.5
Hc = cross_helicity_mhd(lambda x, y, z: np.array([v0, 0, 0]),
                        lambda x, y, z: np.array([B0, 0, 0]), box)
assert abs(Hc - v0 * B0 * V) < 1e-9, (Hc, v0 * B0 * V)
# orthogonal -> 0
Hc_perp = cross_helicity_mhd(lambda x, y, z: np.array([v0, 0, 0]),
                             lambda x, y, z: np.array([0, B0, 0]), box)
assert abs(Hc_perp) < 1e-9, Hc_perp
# Alfven wave v = -B/sqrt(mu0 rho) -> negative
rho = 1e-12
Hc_alf = cross_helicity_mhd(lambda x, y, z: np.array([-B0 / np.sqrt(mu0 * rho), 0, 0]),
                            lambda x, y, z: np.array([B0, 0, 0]), box)
assert Hc_alf < 0, Hc_alf
print("cross_helicity_mhd OK", Hc)

# ---- 3. mhd_grad_shafranov_simplified: elliptic operator residual ----
R, Z = sp.symbols('R Z', positive=True)
# psi = c R^2 -> (1/R)dpsi/dR = 2c -> d/dR(2c)=0 -> R*0 + 0 = 0; so Delta*psi = 0.
c0 = 0.5
psi1 = c0 * R**2
res = mhd_grad_shafranov_simplified(psi1, R0=2.0, Z0=0.3, p_prime=0.0, FFprime=0.0)
assert abs(res - 0.0) < 1e-9, res
# With nonzero source, residual = LHS - RHS = 0 - (-FF') = FF'
res2 = mhd_grad_shafranov_simplified(psi1, R0=2.0, Z0=0.3, p_prime=0.0, FFprime=7.0)
assert abs(res2 - 7.0) < 1e-9, res2
# Solovev-like psi = A*Z^2 -> Delta* psi = d2/dZ2 = 2A (constant), R-part zero
A0 = 1.5
psi2 = A0 * Z**2
res3 = mhd_grad_shafranov_simplified(psi2, R0=3.0, Z0=0.1, p_prime=0.0, FFprime=0.0)
assert abs(res3 - 2 * A0) < 1e-9, res3
# callable (finite-difference) path agrees with symbolic
res_cb = mhd_grad_shafranov_simplified(lambda r, z: A0 * z**2, R0=3.0, Z0=0.1,
                                       p_prime=0.0, FFprime=0.0)
assert abs(res_cb - 2 * A0) < 1e-3, res_cb
print("mhd_grad_shafranov_simplified OK", res3)

# ---- 4. mhd_jxb_force: cross product ----
f = mhd_jxb_force(np.array([0, 0, 5.0]), np.array([2.0, 0, 0]))
assert np.allclose(f, [0, 10.0, 0]), f          # Jz*Bx in +y
# force-free J || B
f0 = mhd_jxb_force(np.array([0, 0, 5.0]), np.array([0, 0, 3.0]))
assert np.allclose(f0, [0, 0, 0]), f0
# field form: B = (0, B0*x, 0) -> curl B = (0,0,B0); J = (0,0,B0/mu0); f = J x B at x=(1,0,0)
B0f = 0.01
ffield = mhd_jxb_force(None, None, B_field=lambda x, y, z: np.array([0.0, B0f * x, 0.0]),
                       x=np.array([1.0, 0.0, 0.0]))
# J=(0,0,B0/mu0), B=(0,B0,0) -> J x B = (Jz*Bx? ) = (0*0-? ) compute: cross([0,0,Jz],[0,B0,0]) = (-Jz*B0,0,0)
Jz = B0f / mu0
expected_ff = np.cross([0, 0, Jz], [0, B0f * 1.0, 0])
assert np.allclose(ffield, expected_ff, rtol=1e-3, atol=1e-6), (ffield, expected_ff)
print("mhd_jxb_force OK", f, ffield)

# ---- 5. rayleigh_taylor_mhd_growth: Sturm-Liouville eigenproblem ----
# sharp step rho_h=2 (top), rho_l=1 (bottom), B=0, k=1, g=1 -> gamma^2 -> g k * Atwood = 1/3
g2 = rayleigh_taylor_mhd_growth(rho_heavy=2.0, rho_light=1.0, B_parallel=0.0,
                                k_wave=1.0, g_eff=1.0, z_bounds=(-8.0, 8.0), n_grid=600)
assert abs(g2 - 1.0 / 3.0) < 0.04, g2
# Magnetic stabilization threshold is tiny: (k B)^2/mu0 = g k (rho_h-rho_l) at B ~ 1.1e-3 T.
B_thr = np.sqrt(mu0 * 1.0 * 1.0 * (2.0 - 1.0)) / 1.0
# Sub-threshold field reduces gamma^2 but stays unstable (positive).
g2B = rayleigh_taylor_mhd_growth(rho_heavy=2.0, rho_light=1.0, B_parallel=0.6 * B_thr,
                                 k_wave=1.0, g_eff=1.0, z_bounds=(-8.0, 8.0), n_grid=600)
assert 0.0 < g2B < g2, (g2B, g2)
# Above threshold -> magnetic tension stabilizes -> gamma^2 < 0.
g2sup = rayleigh_taylor_mhd_growth(rho_heavy=2.0, rho_light=1.0, B_parallel=1.6 * B_thr,
                                   k_wave=1.0, g_eff=1.0, z_bounds=(-8.0, 8.0), n_grid=600)
assert g2sup < 0.0, g2sup
print("rayleigh_taylor_mhd_growth OK", g2, g2B, g2sup)
