import math

# ---------------------------------------------------------------------------
# 1. phonon_group_velocity: differentiate omega(k) of a 1D monatomic chain.
# ---------------------------------------------------------------------------
omega_m = 5e13
a = 3e-10
omega = lambda k: omega_m * math.sin(k * a / 2.0)

# k=0 -> sound speed omega_m*a/2 = 7500 m/s
vg0 = m.phonon_group_velocity(omega, 0.0)
expected0 = omega_m * a / 2.0
assert abs(vg0 - 7500.0) < 1.0, f"vg(0)={vg0}"
assert abs(vg0 - expected0) < 1e-3 * expected0, f"vg(0) vs closed form: {vg0} vs {expected0}"

# k = pi/a (zone boundary) -> 0 (standing wave)
vgb = m.phonon_group_velocity(omega, math.pi / a)
assert abs(vgb) < 1.0, f"vg(pi/a)={vgb} should be ~0"

# Closed-form cross-check at a generic interior point k = pi/(2a).
kmid = math.pi / (2.0 * a)
vgm = m.phonon_group_velocity(omega, kmid)
analytic_mid = omega_m * (a / 2.0) * math.cos(kmid * a / 2.0)
assert abs(vgm - analytic_mid) < 1e-4 * abs(analytic_mid), f"vg(mid)={vgm} vs {analytic_mid}"

# ---------------------------------------------------------------------------
# 2. thomson_coefficient: differentiate S(T).
# ---------------------------------------------------------------------------
c = 1e-8
S_lin = lambda T: c * T            # Mott metallic Seebeck
mu = m.thomson_coefficient(S_lin, 300.0)
assert abs(mu - 3e-6) < 1e-9, f"mu_T(300)={mu}"          # T*c = 3e-6
assert abs(mu - 300.0 * c) < 1e-12 + 1e-6 * abs(300.0 * c)

# Cubic S(T)=a*T + b*T^3 -> mu_T = T(a + 3 b T^2)
aa, bb = 2e-8, 5e-13
S_cub = lambda T: aa * T + bb * T**3
Tt = 250.0
mu_cub = m.thomson_coefficient(S_cub, Tt)
analytic_cub = Tt * (aa + 3.0 * bb * Tt**2)
assert abs(mu_cub - analytic_cub) < 1e-4 * abs(analytic_cub), f"{mu_cub} vs {analytic_cub}"

# ---------------------------------------------------------------------------
# 3. berry_phase_two_level: Wilson loop over a d-vector circle.
# ---------------------------------------------------------------------------
def circle_at_theta(theta, N=400):
    phis = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
    return np.column_stack([
        np.sin(theta) * np.cos(phis),
        np.sin(theta) * np.sin(phis),
        np.full_like(phis, np.cos(theta)),
    ])

def wrap_pi(x):
    return (x + np.pi) % (2.0 * np.pi) - np.pi

# Equator theta=pi/2 -> Omega = 2*pi, gamma = -pi
g_eq = m.berry_phase_two_level(circle_at_theta(np.pi / 2.0))
assert abs(abs(g_eq) - np.pi) < 1e-3, f"equator gamma={g_eq} (|.| should be pi)"

# General theta=pi/3 -> Omega = 2*pi*(1-cos theta), gamma = -pi*(1-cos theta)
theta = np.pi / 3.0
g_t = m.berry_phase_two_level(circle_at_theta(theta))
expected_t = -np.pi * (1.0 - np.cos(theta))
assert abs(wrap_pi(g_t - expected_t)) < 1e-3, f"gamma(theta)={g_t} vs {expected_t}"

# Tight loop near north pole theta->0 -> Omega->0 -> gamma->0
g_np = m.berry_phase_two_level(circle_at_theta(0.05))
assert abs(g_np) < 1e-2, f"north-pole gamma={g_np} should be ~0"

# ---------------------------------------------------------------------------
# 4. fuchs_sondheimer_thin_film: evaluate the F-S integral.
# ---------------------------------------------------------------------------
rho_b = 1.7e-8
mfp = 4e-8
# Thick film: kappa=10 (thickness = 10*mfp), p=0 -> ratio ~ 1.0375
d_thick = 10.0 * mfp
rho_thick = m.fuchs_sondheimer_thin_film(rho_b, mfp, d_thick, 0.0)
ratio_thick = rho_thick / rho_b
asymp_thick = 1.0 + 3.0 / (8.0 * 10.0)     # 1.0375
assert abs(ratio_thick - asymp_thick) < 0.01 * asymp_thick, f"thick ratio={ratio_thick} vs {asymp_thick}"

# Thin film kappa=0.1, p=0 -> strongly enhanced, of order several
# (integral gives rho_film/rho_bulk ~ 4.78, matching the proposed_check ~4.75).
d_thin = 0.1 * mfp
rho_thin = m.fuchs_sondheimer_thin_film(rho_b, mfp, d_thin, 0.0)
ratio_thin = rho_thin / rho_b
assert ratio_thin > 2.0, f"thin ratio={ratio_thin} should be >2 (enhanced)"
assert abs(ratio_thin - 4.75) < 0.1, f"thin ratio={ratio_thin} vs proposed ~4.75"

# Deep thin limit kappa=0.01: the thick-film asymptotic badly OVERESTIMATES the
# true integral, proving the integral is required (the closed form fails here).
d_vthin = 0.01 * mfp
ratio_vthin = m.fuchs_sondheimer_thin_film(rho_b, mfp, d_vthin, 0.0) / rho_b
asymp_vthin = 1.0 + 3.0 / (8.0 * 0.01)     # 38.5
assert ratio_vthin < 0.8 * asymp_vthin, f"integral {ratio_vthin} should be well below asymptotic {asymp_vthin}"

# Fully specular p=1 -> film == bulk for any kappa
rho_spec = m.fuchs_sondheimer_thin_film(rho_b, mfp, d_thin, 1.0)
assert abs(rho_spec - rho_b) < 1e-18, f"specular rho={rho_spec} vs bulk {rho_b}"

# ---------------------------------------------------------------------------
# 5. landauer_conductance: from the transmission amplitude matrix.
# ---------------------------------------------------------------------------
G0 = 2.0 * const.e**2 / const.h

# Single open channel
G_single = m.landauer_conductance([[1.0]])
assert abs(G_single - G0) < 1e-12 * G0, f"single-channel G={G_single} vs G0={G0}"

# Diagonal diag(1, 0.5, 0) -> sum T_n = 1.25
t_diag = np.diag([1.0, 0.5, 0.0]).astype(complex)
G_diag = m.landauer_conductance(t_diag)
assert abs(G_diag - 1.25 * G0) < 1e-9 * G0, f"diag G={G_diag} vs {1.25*G0}"

# Cross-check trace == sum of Hermitian eigenvalues
M = t_diag.conj().T @ t_diag
assert abs(np.trace(M).real - np.linalg.eigvalsh(M).sum()) < 1e-12

# Rotated unitary t (perfect transmission, off-diagonal) -> Tr(t^dag t)=Nch -> G=Nch*G0
th = 0.7
U = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]], dtype=complex)
G_unit = m.landauer_conductance(U)
assert abs(G_unit - 2.0 * G0) < 1e-9 * G0, f"unitary G={G_unit} vs {2*G0}"

print("all asserts passed")
