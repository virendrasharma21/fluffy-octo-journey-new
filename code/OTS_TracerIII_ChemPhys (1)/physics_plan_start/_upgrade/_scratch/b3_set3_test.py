G = m.G
kpc = 3.0856775814913673e19  # m

# ---- oort_constants_rotation ----
# Flat rotation curve v_c = 220 km/s -> dv/dR=0 -> A=-B=v_c/(2 R0)
vc0 = 220e3
R0 = 8.0 * kpc
A, B = m.oort_constants_rotation(lambda R: vc0, R0)
assert abs(A - vc0 / (2 * R0)) < 1e-3 * abs(vc0 / (2 * R0)), f"flat A={A}"
assert abs(B + vc0 / (2 * R0)) < 1e-3 * abs(vc0 / (2 * R0)), f"flat B={B}"
assert abs(A + B) < 1e-6 * abs(A)  # A = -B for flat curve
# Solid body v_c = Omega*R -> dv/dR = v/R -> A=0, B = -Omega
Omega = 1e-15
A2, B2 = m.oort_constants_rotation(lambda R: Omega * R, R0)
assert abs(A2) < 1e-6 * Omega, f"solid-body A={A2}"
assert abs(B2 + Omega) < 1e-6 * Omega, f"solid-body B={B2}"
print("Oort OK", A, B, A2, B2)

# ---- jeans_escape_flux ----
# Hydrogen on a hot exobase (lambda moderate). Pick numbers and cross-check the closed form.
n_exo = 1e12        # m^-3
T = 1000.0          # K
m_H = m.m_p
g = 8.0             # m/s^2
r_exo = 6.5e6       # m
flux = m.jeans_escape_flux(n_exo, T, m_H, g, r_exo)
v_th = np.sqrt(2 * m.k_B * T / m_H)
lam = m_H * g * r_exo / (m.k_B * T)
flux_closed = n_exo * v_th / (2 * np.sqrt(np.pi)) * (1 + lam) * np.exp(-lam)
assert abs(flux - flux_closed) / flux_closed < 1e-4, f"jeans flux {flux} vs {flux_closed}"
# limiting behaviour: very large lambda (cold/heavy) -> exp-suppressed toward 0
flux_cold = m.jeans_escape_flux(n_exo, 100.0, 28 * m.m_p, g, r_exo)  # N2, cold
assert flux_cold < 1e-30 * flux, f"cold flux not suppressed: {flux_cold}"
# very small lambda -> approaches n_exo v_th/(2 sqrt pi) (free effusion)
flux_hot = m.jeans_escape_flux(n_exo, 5e6, m_H, 0.1, 1e5)  # tiny lambda
lam_hot = m_H * 0.1 * 1e5 / (m.k_B * 5e6)
vth_hot = np.sqrt(2 * m.k_B * 5e6 / m_H)
assert abs(flux_hot - n_exo * vth_hot / (2 * np.sqrt(np.pi))) / (n_exo * vth_hot / (2 * np.sqrt(np.pi))) < 0.05
print("Jeans OK", flux, flux_closed, lam, lam_hot)

# ---- epicyclic_frequency ----
# Kepler: Phi=-GM/R -> Omega^2=GM/R^3 -> kappa=Omega
M = 1.989e30
Rk = 1e11
kap_k = m.epicyclic_frequency(lambda R: -G * M / R, Rk)
Om_k = np.sqrt(G * M / Rk**3)
assert abs(kap_k - Om_k) / Om_k < 1e-5, f"Kepler kappa {kap_k} vs Omega {Om_k}"
# Flat: Phi=v^2 ln R -> kappa = sqrt(2) Omega
v = 220e3
kap_f = m.epicyclic_frequency(lambda R: v**2 * np.log(R), R0)
Om_f = v / R0
assert abs(kap_f - np.sqrt(2) * Om_f) / (np.sqrt(2) * Om_f) < 1e-5, f"flat kappa {kap_f}"
# Solid body: Phi=Omega^2 R^2/2 -> kappa = 2 Omega
Om0 = 1e-15
kap_s = m.epicyclic_frequency(lambda R: 0.5 * Om0**2 * R**2, R0)
assert abs(kap_s - 2 * Om0) / (2 * Om0) < 1e-5, f"solid kappa {kap_s}"
print("Epicyclic OK", kap_k / Om_k, kap_f / Om_f, kap_s / Om0)

# ---- hydrogen_21cm_column_density ----
# Top-hat profile recovers 1.823e18 * T_B * delta_v
T_B = 50.0; dv = 20.0; v0 = 10.0
def tophat(v, _v0=v0, _dv=dv, _T=T_B):
    return _T if (_v0 - _dv / 2) <= v <= (_v0 + _dv / 2) else 0.0
N_top = m.hydrogen_21cm_column_density(tophat, v0 - dv / 2, v0 + dv / 2)
assert abs(N_top - 1.823e18 * T_B * dv) / (1.823e18 * T_B * dv) < 1e-6, f"tophat {N_top}"
# Gaussian profile: integral = T0 sigma sqrt(2 pi)
T0 = 80.0; sig = 8.0; vc = 5.0
def gauss(v, _T=T0, _s=sig, _vc=vc):
    return _T * np.exp(-(v - _vc)**2 / (2 * _s**2))
N_g = m.hydrogen_21cm_column_density(gauss, vc - 8 * sig, vc + 8 * sig)
N_g_closed = 1.823e18 * T0 * sig * np.sqrt(2 * np.pi)
assert abs(N_g - N_g_closed) / N_g_closed < 1e-5, f"gaussian {N_g} vs {N_g_closed}"
print("21cm OK", N_top, N_g, N_g_closed)
