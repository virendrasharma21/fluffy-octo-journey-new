# ============ effective_mass_from_curvature ============
hbar = m.hbar
m_e = m.m_e

# Free electron: E = hbar^2 k^2 / (2 m_e) -> m* = m_e for all k
def E_free(k):
    return hbar**2 * k**2 / (2.0 * m_e)
ms = m.effective_mass_from_curvature(E_free, k0=3e9)
assert abs(ms - m_e) / m_e < 1e-4, f"free-electron m* should be m_e, got {ms}"
ms0 = m.effective_mass_from_curvature(E_free, k0=0.0)
assert abs(ms0 - m_e) / m_e < 1e-4, f"free-electron m* at k=0 should be m_e, got {ms0}"

# Tight binding E = eps0 - 2 t cos(k a): d2E/dk2 = 2 t a^2 cos(ka)
eps0 = 0.0
t = 1.0 * m.eV
a = 3e-10
def E_tb(k):
    return eps0 - 2.0 * t * np.cos(k * a)
# k=0 (band bottom): m* = hbar^2/(2 t a^2), positive
m_bottom = m.effective_mass_from_curvature(E_tb, k0=0.0)
m_pred = hbar**2 / (2.0 * t * a**2)
assert abs(m_bottom - m_pred) / m_pred < 1e-3, f"TB band bottom m*: {m_bottom} vs {m_pred}"
assert m_bottom > 0
# k = pi/a (band top): m* = -hbar^2/(2 t a^2), negative (hole)
m_top = m.effective_mass_from_curvature(E_tb, k0=np.pi / a)
assert abs(m_top - (-m_pred)) / m_pred < 1e-3, f"TB band top m*: {m_top} vs {-m_pred}"
assert m_top < 0

# Anisotropic 3D parabolic band -> inverse-Hessian tensor: E = hbar^2(kx^2/2mx+ky^2/2my+kz^2/2mz)
mx, my, mz = m_e, 2.0 * m_e, 3.0 * m_e
def E_aniso(kx, ky, kz):
    return hbar**2 * (kx**2 / (2 * mx) + ky**2 / (2 * my) + kz**2 / (2 * mz))
Mt = m.effective_mass_from_curvature(E_aniso, k0=(0.0, 0.0, 0.0), dk=1e8)
assert Mt.shape == (3, 3)
assert abs(Mt[0, 0] - mx) / mx < 1e-3, f"tensor mx: {Mt[0,0]}"
assert abs(Mt[1, 1] - my) / my < 1e-3, f"tensor my: {Mt[1,1]}"
assert abs(Mt[2, 2] - mz) / mz < 1e-3, f"tensor mz: {Mt[2,2]}"
assert abs(Mt[0, 1]) < 1e-3 * mx, "off-diagonal should vanish"

# ============ kronig_penney_condition ============
# Free-electron limit P->0, band 0: E = hbar^2 k^2/(2 m_e)
aa = 5e-10
for ka in [0.3, 1.0, 2.5]:
    E_kp = m.kronig_penney_condition(1e-9, ka, a=aa, m=m_e, band=0)
    k = ka / aa
    E_exact = hbar**2 * k**2 / (2.0 * m_e)
    assert abs(E_kp - E_exact) / E_exact < 1e-3, f"P->0 band0 at ka={ka}: {E_kp} vs {E_exact}"

# P = 2pi, a=5e-10, ka=0: lowest band energy on order of 1e-19 J (few eV), alpha*a ~ 1.9 rad
E0 = m.kronig_penney_condition(2 * np.pi, 0.0, a=aa, m=m_e, band=0)
alpha_a = np.sqrt(2 * m_e * E0) / hbar * aa
assert 1.0 < alpha_a < 2.6, f"lowest-band alpha*a should be ~1.9, got {alpha_a}"
assert 1e-20 < E0 < 1e-17, f"E0 should be order eV, got {E0} J  ({E0/m.eV} eV)"
# verify it actually solves the transcendental relation
lhs = (2 * np.pi) * np.sin(alpha_a) / alpha_a + np.cos(alpha_a)
assert abs(lhs - np.cos(0.0)) < 1e-3, f"K-P relation not satisfied: lhs={lhs} vs cos(ka)=1"

# Large P limit: lowest band edge alpha*a -> pi (square well ground state) as ka spans 0..pi
E_big = m.kronig_penney_condition(500.0, np.pi, a=aa, m=m_e, band=0)
aa_big = np.sqrt(2 * m_e * E_big) / hbar * aa
assert abs(aa_big - np.pi) < 0.2, f"large-P band-0 top should approach pi, got {aa_big}"

print("emass+kp OK", ms, m_bottom, m_top, Mt[1, 1] / m_e, E0 / m.eV, alpha_a)
