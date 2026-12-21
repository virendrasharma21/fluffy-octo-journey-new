M_sun = 1.989e30

# ---- astro_gravitational_wave_inspiral_power ----
m1 = m2 = 1.4 * M_sun
a = 1e9
P_circ = m.astro_gravitational_wave_inspiral_power(m1, m2, a, e=0.0)
G = m.G; c = m.c
closed = (32.0 / 5) * G**4 * m1**2 * m2**2 * (m1 + m2) / (c**5 * a**5)
assert abs(P_circ - closed) / closed < 1e-9, f"circular GW {P_circ} vs {closed}"
# backward-compatible 3-arg call (default e=0)
P_circ3 = m.astro_gravitational_wave_inspiral_power(m1, m2, a)
assert abs(P_circ3 - closed) / closed < 1e-9
# eccentric e=0.5 must equal circular * Peters f(e)
e = 0.5
P_ecc = m.astro_gravitational_wave_inspiral_power(m1, m2, a, e=e)
fe = (1 + 73 * e**2 / 24 + 37 * e**4 / 96) / (1 - e**2)**3.5
assert abs(P_ecc - closed * fe) / (closed * fe) < 1e-6, f"ecc GW {P_ecc} vs {closed*fe}"
print("GW OK", P_circ, P_ecc, P_ecc / closed, fe)

# ---- astro_half_light_radius_sersic ----
b4, L4 = m.astro_half_light_radius_sersic(R_eff=3.0e19, n_sersic=4)
assert abs(b4 - 7.669) < 0.01, f"b_n(n=4)={b4}"
b1, L1 = m.astro_half_light_radius_sersic(R_eff=3.0e19, n_sersic=1)
assert abs(b1 - 1.6783) < 0.01, f"b_n(n=1)={b1}"
# the integral L(<R_e) must equal half the total flux (the defining half-light condition)
# work in dimensionless u=r/R_e to keep quad well-conditioned
from scipy.special import gamma as _gamma
for n_s, b_n, R_e, L_tot in [(4, b4, 3.0e19, L4), (1, b1, 3.0e19, L1)]:
    def prof_u(u, _b=b_n, _n=n_s):
        return np.exp(-_b * (u**(1.0 / _n) - 1.0)) * 2.0 * np.pi * u
    I_in, _ = integrate.quad(prof_u, 0.0, 1.0, limit=300)   # u in [0,1] <-> r in [0,R_e]
    L_in = R_e**2 * I_in
    assert abs(L_in - 0.5 * L_tot) / L_tot < 1e-6, f"half-light n={n_s}: {L_in/L_tot}"
    # closed-form total flux cross-check L_total = 2 pi n e^{b_n} Gamma(2n)/b_n^{2n} * R_e^2
    L_closed = 2 * np.pi * n_s * np.exp(b_n) * _gamma(2 * n_s) / b_n**(2 * n_s) * R_e**2
    assert abs(L_tot - L_closed) / L_closed < 1e-5, f"L_total n={n_s}: {L_tot} vs {L_closed}"
print("Sersic OK", b4, b1)

# ---- dynamical_friction_chandrasekhar ----
G = m.G
M_sat = 1e10 * M_sun
sigma = 200e3      # m/s velocity dispersion
rho = 1e-21        # kg/m^3 background density
def maxwellian(vp):
    return rho * (1.0 / (2 * np.pi * sigma**2)**1.5) * np.exp(-vp**2 / (2 * sigma**2))
v = sigma          # so X = v/(sqrt2 sigma) = 1/sqrt2
F = m.dynamical_friction_chandrasekhar(M_sat, maxwellian, v, ln_Lambda=10.0)
X = v / (np.sqrt(2) * sigma)
bracket = math.erf(X) - 2 * X * np.exp(-X**2) / np.sqrt(np.pi)
F_closed = 4 * np.pi * G**2 * M_sat**2 * rho * 10.0 * bracket / v**2
assert abs(F - F_closed) / F_closed < 1e-3, f"DF {F} vs closed {F_closed}"
# physically: friction opposes motion, magnitude positive
assert F > 0
print("DF OK", F, F_closed, bracket)