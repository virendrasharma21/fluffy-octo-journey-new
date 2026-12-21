a = 1.0
eye = np.eye(3)
fcc = a * np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])

# --- NaCl: FCC, Na at fcc, Cl at fcc+(1/2,0,0); r0 = a/2 ---
na = fcc
cl = fcc + a * np.array([0.5, 0, 0])
pos = np.vstack([na, cl])
charges = np.array([1, 1, 1, 1, -1, -1, -1, -1], float)
E_pair, alpha = m.madelung_energy(charges, pos, a * eye, a / 2.0, n_real=8, n_recip=8)
assert abs(alpha - 1.747565) < 1e-4, f"NaCl Madelung alpha: {alpha}"
# energy cross-check against closed form E = -alpha e^2/(4 pi eps0 r0)
E_closed = -alpha * m.e_charge**2 / (4 * np.pi * m.epsilon_0 * (a / 2.0))
assert abs(E_pair - E_closed) / abs(E_closed) < 1e-12, f"E_pair vs closed: {E_pair} vs {E_closed}"
assert E_pair < 0, "Madelung energy must be attractive (negative)"

# --- CsCl: simple cubic, Cs (0,0,0), Cl (1/2,1/2,1/2); r0 = a*sqrt(3)/2 ---
pos = a * np.array([[0, 0, 0], [0.5, 0.5, 0.5]])
charges = np.array([1, -1], float)
r0 = a * np.sqrt(3) / 2
_, alpha_cscl = m.madelung_energy(charges, pos, a * eye, r0, n_real=10, n_recip=10)
assert abs(alpha_cscl - 1.762675) < 1e-4, f"CsCl Madelung alpha: {alpha_cscl}"

# --- ZnS zincblende: FCC, Zn at fcc, S at fcc+(1/4,1/4,1/4); r0 = a*sqrt(3)/4 ---
zn = fcc
s = fcc + a * np.array([0.25, 0.25, 0.25])
pos = np.vstack([zn, s])
charges = np.array([1, 1, 1, 1, -1, -1, -1, -1], float)
r0 = a * np.sqrt(3) / 4
_, alpha_zns = m.madelung_energy(charges, pos, a * eye, r0, n_real=10, n_recip=10)
assert abs(alpha_zns - 1.638055) < 1e-4, f"ZnS Madelung alpha: {alpha_zns}"

# physical NaCl: a = 5.64e-10 m, r0 = a/2 = 2.82e-10 m. Electrostatic energy/pair
# = -alpha e^2/(4 pi eps0 r0) ~ -1.43e-18 J (~ -8.9 eV).
a_phys = 5.64e-10
fcc_phys = a_phys * np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])
pos_phys = np.vstack([fcc_phys, fcc_phys + a_phys * np.array([0.5, 0, 0])])
E_phys, alpha_phys = m.madelung_energy(charges, pos_phys,
                                       a_phys * eye, a_phys / 2.0, n_real=8, n_recip=8)
assert abs(alpha_phys - 1.747565) < 1e-4
E_phys_closed = -alpha_phys * m.e_charge**2 / (4 * np.pi * m.epsilon_0 * (a_phys / 2.0))
assert abs(E_phys - E_phys_closed) / abs(E_phys_closed) < 1e-12, f"E_phys vs closed: {E_phys} vs {E_phys_closed}"
assert -2.0e-18 < E_phys < -1.0e-18, f"physical NaCl electrostatic energy/pair: {E_phys} J ({E_phys/m.eV} eV)"

print("madelung OK", alpha, alpha_cscl, alpha_zns, E_pair, E_phys / m.eV)
