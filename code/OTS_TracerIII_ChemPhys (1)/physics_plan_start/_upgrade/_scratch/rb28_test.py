# ---- s_matrix_unitarity ----
K = np.array([[0.5, 0.2], [0.2, 0.3]])
res = m.s_matrix_unitarity(K)
assert res < 1e-10, f"symmetric K should be unitary, got {res}"
# single channel K=tan(delta) recovers S=exp(2i delta), |S|^2=1 -> residual ~0
delta = 0.73
res1 = m.s_matrix_unitarity(np.tan(delta))
assert res1 < 1e-10, f"single-channel unitary failed: {res1}"
# explicitly verify S = exp(2i delta) for single channel
Kc = np.tan(delta)
S = (1 + 1j * Kc) / (1 - 1j * Kc)
assert abs(S - np.exp(2j * delta)) < 1e-12
# non-symmetric K breaks unitarity
res_bad = m.s_matrix_unitarity(np.array([[0.0, 1.0], [0.0, 0.0]]))
assert res_bad > 1e-6, f"non-symmetric K should break unitarity, got {res_bad}"
print("s_matrix_unitarity OK", res, res1, res_bad)

# ---- tunnel_probability_rectangular ----
V0 = 2.0 * m.eV
E = 1.0 * m.eV
L = 1e-9
T = m.tunnel_probability_rectangular(V0, E, L)
kappa = np.sqrt(2 * m.m_e * (V0 - E)) / m.hbar
T_closed = np.exp(-2 * kappa * L)
assert abs(T - T_closed) / T_closed < 1e-4, f"rect mismatch {T} vs {T_closed}"
# general V_func: flat barrier via callable should match the rectangular closed form
Vflat = lambda x: V0 if 0.0 <= x <= L else 0.0
T_gen = m.tunnel_probability_rectangular(None, E, L, V_func=Vflat, x1=0.0, x2=L)
assert abs(T_gen - T_closed) / T_closed < 1e-3, f"general flat mismatch {T_gen} vs {T_closed}"
# triangular barrier V(x)=V0(1-x/d) from x=0..d; turning point where V=E at x2=d(1-E/V0)
d = 2e-9
Vtri = lambda x: V0 * (1 - x / d) if x < d else 0.0
T_tri = m.tunnel_probability_rectangular(None, E, L=d, V_func=Vtri)
# closed-form WKB exponent: 2*integral_0^{x2} sqrt(2m(V0(1-x/d)-E))/hbar dx
x2 = d * (1 - E / V0)
expo = (2.0 / m.hbar) * (2.0 / 3.0) * np.sqrt(2 * m.m_e) * d / V0 * (V0 - E)**1.5
T_tri_closed = np.exp(-expo)
assert abs(T_tri - T_tri_closed) / T_tri_closed < 1e-2, f"triangular {T_tri} vs {T_tri_closed}"
print("tunnel_probability_rectangular OK", T, T_tri, T_tri_closed)

# ---- lippmann_schwinger_equation (Born / Yukawa) ----
g = 1e-28  # J*m
mu = 1.0 / m.a_0
q = 2.0 / m.a_0
Vyuk = lambda r: g * np.exp(-mu * r) / r
f_num = m.lippmann_schwinger_equation(Vyuk, q, m=m.m_e)
f_ana = -2.0 * m.m_e * g / (m.hbar**2 * (q**2 + mu**2))
assert abs(f_num - f_ana) / abs(f_ana) < 5e-3, f"Yukawa Born {f_num} vs {f_ana}"
# limiting: smaller mu (longer range) increases |f| toward Rutherford 1/q^2 behavior
mu2 = 0.1 / m.a_0
f2 = m.lippmann_schwinger_equation(lambda r: g * np.exp(-mu2 * r) / r, q, m=m.m_e)
assert abs(f2) > abs(f_num), "longer range should increase |f|"
print("lippmann_schwinger_equation OK", f_num, f_ana)

# ---- transition_dipole_moment_hydrogen ----
d2 = m.transition_dipole_moment_hydrogen(1, 0, 2, 1)
# exact radial integral <2p|r|1s> = 128*sqrt(6)/243 * a0 ~ 1.29027 a0; S_ang=1/3 ->
# z-component |d_z| = 128*sqrt(2)/243 * e a0 ~ 0.74490 e a0 (tabulated Lyman-alpha dipole).
d_z_expected = 128.0 * np.sqrt(2) / 243.0 * m.e_charge * m.a_0
d2_expected = d_z_expected**2
assert abs(d2 - d2_expected) / d2_expected < 1e-2, f"1s->2p {d2} vs {d2_expected}"
# selection rule: 1s->2s forbidden
assert m.transition_dipole_moment_hydrogen(1, 0, 2, 0) == 0.0
# recovered z-component |d_z| in units of e*a0 ~ 0.7449
d_over_ea0 = np.sqrt(d2) / (m.e_charge * m.a_0)
assert abs(d_over_ea0 - 0.74490) < 0.01, f"|d_z|/(e a0)={d_over_ea0}"
# cross-check the underlying radial integral magnitude = 1.29027 a0 (=sqrt(3)*0.7449)
R_radial = np.sqrt(d2 / (1.0 / 3.0)) / m.e_charge  # back out radial part from S_ang=1/3
assert abs(R_radial / m.a_0 - 1.29027) < 0.02, f"radial/a0={R_radial/m.a_0}"
print("transition_dipole_moment_hydrogen OK", d2, d_over_ea0, R_radial / m.a_0)

# ---- thomas_fermi_energy_atom ----
E_tf = m.thomas_fermi_energy_atom(10)
# coefficient check: E = coeff * Z^{7/3} * Ry, coeff should be ~0.7687
coeff = -E_tf / (10**(7.0 / 3.0) * m.Ry_eV)
assert abs(coeff - 0.7687) < 0.01, f"TF coeff {coeff} != 0.7687"
# Z=1 limit
E1 = m.thomas_fermi_energy_atom(1)
assert abs(-E1 / m.Ry_eV - 0.7687) < 0.01, f"Z=1 {E1}"
print("thomas_fermi_energy_atom OK", E_tf, coeff)
