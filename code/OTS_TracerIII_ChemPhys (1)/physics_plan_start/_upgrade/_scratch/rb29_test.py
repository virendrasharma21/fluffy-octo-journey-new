# ---- 1. harmonic_oscillator_propagator: spectral sum vs Mehler closed form ----
def mehler(x, x0, t, m_ho, omega):
    s = np.sin(omega * t); co = np.cos(omega * t)
    pre = np.sqrt(m_ho * omega / (2 * np.pi * 1j * hbar * s))
    exp = 1j * m_ho * omega / (2 * hbar * s) * ((x**2 + x0**2) * co - 2 * x * x0)
    return pre * np.exp(exp)

# proposed_check: m=omega=hbar=1, omega*t=pi/2, x=x0=0 -> K = sqrt(1/(2 pi i)), |K|=1/sqrt(2 pi)
reg = 0.02
K = harmonic_oscillator_propagator(0.0, 0.0, np.pi / 2, 1.0, 1.0, n_max=400, regulator=reg, hbar_val=1.0)
assert abs(abs(K) - 1.0 / np.sqrt(2 * np.pi)) < 1e-3, abs(K)
# cross-check vs Mehler at a generic point, using the SAME i-epsilon regulated time (hbar=1)
Kg = harmonic_oscillator_propagator(0.3, -0.2, 0.7, 1.0, 1.0, n_max=600, regulator=reg, hbar_val=1.0)
def mehler_h(x, x0, t, m_ho, omega, hb):
    s = np.sin(omega * t); co = np.cos(omega * t)
    pre = np.sqrt(m_ho * omega / (2 * np.pi * 1j * hb * s))
    exp = 1j * m_ho * omega / (2 * hb * s) * ((x**2 + x0**2) * co - 2 * x * x0)
    return pre * np.exp(exp)
Km = mehler_h(0.3, -0.2, 0.7 - 1j * reg / 1.0, 1.0, 1.0, 1.0)
assert abs(Kg - Km) < 5e-3, (Kg, Km)
# limiting case: short time -> |K(x=x0)| >> |K(x far from x0)| (delta-like peak), natural units
near = abs(harmonic_oscillator_propagator(0.0, 0.0, 0.05, 1.0, 1.0, n_max=600, hbar_val=1.0))
far = abs(harmonic_oscillator_propagator(2.0, 0.0, 0.05, 1.0, 1.0, n_max=600, hbar_val=1.0))
assert near > 5 * far, (near, far)

# ---- 2. degenerate_perturbation_secular: NxN Hermitian diagonalization ----
ev2 = degenerate_perturbation_secular(np.array([[1.0, 2.0], [2.0, 1.0]]))
assert np.allclose(np.sort(ev2), [-1.0, 3.0], atol=1e-9), ev2
# 3x3 case: no 2x2 formula reproduces this; trace must equal sum of eigenvalues
V3 = np.array([[5.0, 1.0, 0.5], [1.0, 3.0, 0.2], [0.5, 0.2, 1.0]])
ev3 = degenerate_perturbation_secular(V3)
assert len(ev3) == 3
assert abs(np.sum(ev3) - np.trace(V3)) < 1e-9, ev3
# complex Hermitian: V12 = 2i -> eigenvalues 1 +/- 2
evc = degenerate_perturbation_secular(np.array([[1.0, 2j], [-2j, 1.0]]))
assert np.allclose(np.sort(evc), [-1.0, 3.0], atol=1e-9), evc

# ---- 3. wigner_function_coherent: Fourier-transform definition ----
alpha = 1.0 + 0.5j
sigma = np.sqrt(hbar / (1.0 * 1.0))
x0 = np.sqrt(2.0) * sigma * np.real(alpha)
p0 = np.sqrt(2.0) * (hbar / sigma) * np.imag(alpha)
Wpeak = wigner_function_coherent(x0, p0, alpha, 1.0, 1.0)
# relative tolerance: peak value is 1/(pi hbar) ~ 3e33 in SI units
assert abs(Wpeak - 1.0 / (np.pi * hbar)) / (1.0 / (np.pi * hbar)) < 1e-4, Wpeak
# closed-form Gaussian cross-check at an off-center point (offsets scaled by the widths)
sx2 = hbar / (1.0 * 1.0); sp2 = hbar * 1.0 * 1.0
xx, pp = x0 + 0.4 * sigma, p0 - 0.3 * (hbar / sigma)
W_cf = (1.0 / (np.pi * hbar)) * np.exp(-((xx - x0)**2 / sx2 + (pp - p0)**2 / sp2))
W_num = wigner_function_coherent(xx, pp, alpha, 1.0, 1.0)
assert abs(W_num - W_cf) / W_cf < 1e-4, (W_num, W_cf)

# ---- 4. schwinger_pair_production_rate: instanton series ----
E_crit = m_e**2 * c**3 / (e_charge * hbar)
# weak field: series ~ leading exponential (legacy n=1 value)
E = 0.1 * E_crit
legacy = alpha_fs * E**2 / np.pi**2 * np.exp(-np.pi * E_crit / E) / (hbar * c)
new = schwinger_pair_production_rate(E, n_terms=50)
assert abs(new - legacy) / legacy < 1e-6, (new, legacy)
# strong field E=E_crit: full series > single-term value by >1%
one = schwinger_pair_production_rate(E_crit, n_terms=1)
full = schwinger_pair_production_rate(E_crit, n_terms=50)
assert (full - one) / one > 0.01, (one, full)

# ---- 5. concurrence_two_qubit: build R + diagonalize ----
bell = 0.5 * np.array([[1, 0, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0], [1, 0, 0, 1]], dtype=complex)
assert abs(concurrence_two_qubit(bell) - 1.0) < 1e-9, concurrence_two_qubit(bell)
# Werner p=0.5 -> C = (3p-1)/2 = 0.25
p = 0.5
werner = p * bell + (1 - p) * np.eye(4, dtype=complex) / 4
assert abs(concurrence_two_qubit(werner) - 0.25) < 1e-9, concurrence_two_qubit(werner)
# product state |00><00| -> C=0
prod = np.zeros((4, 4), dtype=complex); prod[0, 0] = 1.0
assert abs(concurrence_two_qubit(prod)) < 1e-9, concurrence_two_qubit(prod)
# consistency with downstream entanglement_of_formation (Bell -> 1 bit)
assert abs(entanglement_of_formation(concurrence_two_qubit(bell)) - 1.0) < 1e-9
