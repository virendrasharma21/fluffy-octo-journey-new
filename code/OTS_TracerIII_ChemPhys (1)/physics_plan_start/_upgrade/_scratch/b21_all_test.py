# ---------- poiseuille_velocity_profile ----------
R, dpdx, mu = 0.01, 1000.0, 1e-3
# proposed_check: circular closed form u(r)=(|dp/dx|/4mu)(R^2-r^2)
u_center = m.poiseuille_velocity_profile(R, dpdx, mu, 0.0)
expected_center = dpdx * R**2 / (4 * mu)   # = 25.0
assert abs(u_center - expected_center) < 1e-3, (u_center, expected_center)

# array eval matches parabola at several r
rs = np.array([0.0, 0.002, 0.005, 0.008, 0.01])
u_arr = m.poiseuille_velocity_profile(R, dpdx, mu, rs)
u_cf = dpdx * (R**2 - rs**2) / (4 * mu)
assert np.allclose(u_arr, u_cf, atol=2e-3), (u_arr, u_cf)
assert abs(u_arr[-1]) < 1e-6, u_arr[-1]   # no-slip at wall

# integrated flow rate -> Hagen-Poiseuille Q = pi R^4 |dp/dx|/(8 mu)
def integrand(r):
    return m.poiseuille_velocity_profile(R, dpdx, mu, r) * 2 * np.pi * r
Q, _ = integrate.quad(integrand, 0.0, R, limit=200)
Q_hp = np.pi * R**4 * dpdx / (8 * mu)
assert abs(Q - Q_hp) / Q_hp < 1e-3, (Q, Q_hp)

# annulus: no-slip at both walls, positive interior velocity (log-corrected, not a parabola)
u_in = m.poiseuille_velocity_profile(R, dpdx, mu, 0.005, geometry='annulus', R_inner=0.005)
u_out = m.poiseuille_velocity_profile(R, dpdx, mu, R, geometry='annulus', R_inner=0.005)
u_mid = m.poiseuille_velocity_profile(R, dpdx, mu, 0.0075, geometry='annulus', R_inner=0.005)
assert abs(u_in) < 1e-6 and abs(u_out) < 1e-6, (u_in, u_out)
assert u_mid > 0.0, u_mid

# ---------- von_karman_momentum_integral ----------
nu = 1.5e-5
U0 = 10.0
res = m.von_karman_momentum_integral(lambda x: U0, nu, (1e-3, 1.0), theta0=1e-6)
# theta grows ~ x^{1/2}: theta(x)/theta(x/4) ~ 2
x = res['x']; th = res['theta']
i1 = np.argmin(np.abs(x - 0.25)); i2 = np.argmin(np.abs(x - 1.0))
ratio = th[i2] / th[i1]
assert abs(ratio - 2.0) < 0.1, ratio   # sqrt(1.0/0.25)=2

# C_f at x=1 close to laminar flat-plate (~0.646/sqrt(Re_x); Blasius 0.664/sqrt(Re_x))
Re_x = U0 * 1.0 / nu
Cf_end = res['Cf_end']
Cf_cubic = 0.646 / np.sqrt(Re_x)
assert abs(Cf_end - Cf_cubic) / Cf_cubic < 0.05, (Cf_end, Cf_cubic)
# within ~5% of Blasius 0.664/sqrt(Re_x)
Cf_blasius = 0.664 / np.sqrt(Re_x)
assert abs(Cf_end - Cf_blasius) / Cf_blasius < 0.06, (Cf_end, Cf_blasius)

# proposed_check: at Re_x=1e5, C_f ~ 0.0021
xstar = 1e5 * nu / U0   # x where Re_x=1e5
iz = np.argmin(np.abs(x - xstar))
assert abs(res['Cf'][iz] - 0.0021) < 0.0004, (res['Cf'][iz], xstar)

# ---------- tke_transport_equation_production ----------
R_stress = np.zeros((3, 3))
R_stress[0, 1] = R_stress[1, 0] = -0.01   # <u'v'> = -0.01 m^2/s^2
gradU = np.zeros((3, 3))
gradU[0, 1] = 10.0   # dU1/dx2 = S = 10 s^-1
Pk = m.tke_transport_equation_production(R_stress, gradU)
assert abs(Pk - 0.1) < 1e-9, Pk   # proposed_check: 0.1 m^2/s^3

# cross-check via symmetric strain rate: P_k = -tau_ij S_ij (S symmetric)
S = 0.5 * (gradU + gradU.T)
Pk_sym = -np.einsum('ij,ij->', R_stress, S)
assert abs(Pk_sym - Pk) < 1e-12, (Pk_sym, Pk)

# eddy-viscosity closure cross-check: isotropic -nu_t S_ij => P_k = 2 nu_t S:S
nu_t = 0.05
tau = -2.0 * nu_t * S   # Boussinesq deviatoric (trace-free here)
Pk_evm = m.tke_transport_equation_production(tau, gradU)
Pk_evm_cf = 2.0 * nu_t * np.einsum('ij,ij->', S, S)
assert abs(Pk_evm - Pk_evm_cf) < 1e-12, (Pk_evm, Pk_evm_cf)

# ---------- trouton_ratio_newtonian ----------
assert abs(m.trouton_ratio_newtonian() - 3.0) < 1e-12   # recovers constant
# Newtonian uniaxial: eta_E=3 eta0, eta_shear=eta0 -> 3
Tr_uni = m.trouton_ratio_newtonian(lambda e: 3 * 2.0, lambda g: 2.0, strain_rate=5.0)
assert abs(Tr_uni - 3.0) < 1e-12, Tr_uni
# Planar Newtonian -> 4
Tr_planar = m.trouton_ratio_newtonian(lambda e: 4 * 2.0, lambda g: 2.0, strain_rate=5.0)
assert abs(Tr_planar - 4.0) < 1e-12, Tr_planar
# Shear-thinning via the oracle power_law (n<1): eta_E const, eta_shear small at high rate
eta_E = lambda e: 3.0   # constant extensional
eta_sh = lambda g: m.power_law_viscosity(1.0, g, 0.5)   # K=1, n=0.5 -> eta=g^-0.5
Tr_thin = m.trouton_ratio_newtonian(eta_E, eta_sh, strain_rate=1.0, shear_rate=100.0)
assert Tr_thin > 3.0, Tr_thin   # eta_shear=100^-0.5=0.1 -> Tr=30 >> 3
assert abs(Tr_thin - 30.0) < 1e-6, Tr_thin