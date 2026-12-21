# ---- Tests for rbatch_010 (namespace has m, np, sp, math, const, integrate + oracle globals) ----

# ============ 1. nuclear_quadrupole_moment ============
# Uniformly charged prolate spheroid, charge Z*e, semi-axes a (along z) > b (perp).
# Analytic Q = (2/5) Z (a^2 - b^2). Work in fm with e_charge=1 so rho = Z/V and Q is in fm^2.
a, b, Z = 6.0, 5.0, 50.0
V = (4.0 / 3.0) * np.pi * a * b**2  # fm^3
rho0 = Z * 1.0 / V                  # "charge" density (e=1)

def rho_spheroid(r, theta):
    # surface: (r sin t / b)^2 + (r cos t / a)^2 = 1
    s = (r * np.sin(theta) / b)**2 + (r * np.cos(theta) / a)**2
    return rho0 if s <= 1.0 else 0.0

Q = m.nuclear_quadrupole_moment(rho_spheroid, R_max=a, e_charge=1.0)
Q_exact = (2.0 / 5.0) * Z * (a**2 - b**2)  # 220 fm^2
assert abs(Q - Q_exact) / Q_exact < 5e-3, f"quad spheroid: {Q} vs {Q_exact}"

# limiting case: sphere a=b -> Q=0
def rho_sphere(r, theta):
    return rho0 if r <= 5.0 else 0.0
Q_sph = m.nuclear_quadrupole_moment(rho_sphere, R_max=5.0, e_charge=1.0)
assert abs(Q_sph) < 1e-6 * Q_exact, f"sphere Q should be ~0, got {Q_sph}"
print("nuclear_quadrupole_moment OK  Q_prolate=%.3f fm^2 (exact 220), Q_sphere=%.2e" % (Q, Q_sph))


# ============ 2. pion_decay_rate ============
tau = m.pion_decay_rate()
assert abs(tau - 2.6033e-8) / 2.6033e-8 < 0.05, f"pion tau: {tau}"
# helicity suppression: e channel vs mu channel branching ratio ~ 1.28e-4
m_e_MeV = 0.51099895
tau_e = m.pion_decay_rate(m_mu_MeV=m_e_MeV)
BR_e_over_mu = tau / tau_e  # ratio of rates Gamma_e/Gamma_mu = tau_mu/tau_e
assert abs(BR_e_over_mu - 1.28e-4) / 1.28e-4 < 0.05, f"helicity BR: {BR_e_over_mu}"
print("pion_decay_rate OK  tau=%.4e s, BR(e/mu)=%.3e (exp 1.23e-4)" % (tau, BR_e_over_mu))


# ============ 3. qcd_running_coupling_two_loop ============
a_10 = m.qcd_running_coupling_two_loop(10.0, 91.2, 0.118, 5)
a_200 = m.qcd_running_coupling_two_loop(200.0, 91.2, 0.118, 5)
a_self = m.qcd_running_coupling_two_loop(91.2, 91.2, 0.118, 5)
assert abs(a_self - 0.118) < 1e-9, f"self-consistency: {a_self}"
assert 0.16 < a_10 < 0.20, f"alpha_s(10 GeV)={a_10} (expect ~0.178)"
assert 0.10 < a_200 < 0.115, f"alpha_s(200 GeV)={a_200} (expect ~0.107)"
assert a_10 > 0.118 > a_200, "asymptotic freedom ordering"
print("qcd_two_loop OK  a(10)=%.4f a(91.2)=%.4f a(200)=%.4f" % (a_10, a_self, a_200))


# ============ 4. qcd_running_coupling_one_loop ============
# n_loops=1 must reproduce the closed-form 1-loop solution exactly.
a0, mu0, mu, nf = 0.1179, 91.19, 1.5, 5
b0 = (33 - 2 * nf) / (12 * np.pi)
closed = a0 / (1 + a0 * b0 * np.log(mu**2 / mu0**2))
a_1loop = m.qcd_running_coupling_one_loop(a0, mu0, mu, n_f=nf, n_loops=1)
assert abs(a_1loop - closed) / closed < 1e-4, f"1-loop vs closed: {a_1loop} vs {closed}"
# n_loops>=2 differs (grows faster toward low scale)
a_4loop = m.qcd_running_coupling_one_loop(a0, mu0, mu, n_f=nf, n_loops=4)
assert a_4loop > a_1loop, f"multiloop should run faster: {a_4loop} vs {a_1loop}"
assert (a_4loop - a_1loop) / a_1loop > 0.01, "multiloop deviation should be > 1%"
# self-consistency
assert abs(m.qcd_running_coupling_one_loop(0.1179, 91.19, 91.19, n_f=5, n_loops=1) - 0.1179) < 1e-9
print("qcd_one_loop OK  closed=%.5f int1=%.5f int4=%.5f" % (closed, a_1loop, a_4loop))


# ============ 5. astrophysical_s_factor (Gamow-peak reaction rate) ============
# Constant S-factor; compare saddle-point (Gamow) analytic estimate vs the numeric integral.
# p-p like: Z1=Z2=1, mu ~ 0.5 u, T = 1.5 keV (~ solar core 15 MK).
Z1, Z2, mu_amu, T_keV = 1.0, 1.0, 0.5, 1.5
S0 = 4.0e-22  # keV*barn (arbitrary constant S)
E_max = 200.0  # keV

def S_const(E_keV):
    return S0

rate = m.astrophysical_s_factor(S_const, Z1, Z2, mu_amu, T_keV, E_max)
assert rate > 0.0 and np.isfinite(rate), f"rate not finite/positive: {rate}"

# Analytic Gamow saddle-point cross-check (same unit conventions as the function).
eV = const.eV
keV_J = 1e3 * eV
barn_m2 = 1e-28
u_MeV = 931.49410242
mu_c2_keV = mu_amu * u_MeV * 1e3
kT = T_keV
# b such that 2*pi*eta = b / sqrt(E):  2*pi*eta = 2*pi*alpha*Z1*Z2*sqrt(mu_c2/(2E))
b = 2.0 * np.pi * alpha_fs * Z1 * Z2 * np.sqrt(mu_c2_keV / 2.0)  # units keV^(1/2)
E0 = (b * kT / 2.0)**(2.0 / 3.0)        # Gamow peak energy (keV)
Delta = 4.0 / np.sqrt(3.0) * np.sqrt(E0 * kT)  # Gamow window width (keV)
# Saddle-point: int ~ S0 * exp(-3 E0/kT) * Delta * sqrt(pi)/2  (keV^2 barn)
integral_analytic_keVbarn = S0 * np.exp(-3.0 * E0 / kT) * Delta * np.sqrt(np.pi) / 2.0
integral_SI = integral_analytic_keVbarn * keV_J**2 * barn_m2
mu_kg = mu_amu * const.physical_constants['atomic mass constant'][0]
kT_J = kT * keV_J
rate_analytic = np.sqrt(8.0 / (np.pi * mu_kg)) * kT_J**(-1.5) * integral_SI

rel = abs(rate - rate_analytic) / rate_analytic
assert rel < 0.05, f"Gamow saddle-point mismatch: numeric={rate:.4e} analytic={rate_analytic:.4e} rel={rel:.3f}"

# higher Coulomb barrier (Z1*Z2 larger) -> smaller rate
rate_hi = m.astrophysical_s_factor(S_const, 2.0, 2.0, mu_amu, T_keV, E_max)
assert rate_hi < rate, "higher Z1*Z2 should reduce the rate"
print("astrophysical_s_factor OK  E0=%.2f keV rate=%.4e analytic=%.4e rel=%.3f" % (E0, rate, rate_analytic, rel))

print("ALL RB10 TESTS PASSED")
