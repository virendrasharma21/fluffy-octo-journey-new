import numpy as np
from scipy import special

# ---------- 1. wigner_function_fock_state ----------
# n=0 at origin -> 1/pi (positive Gaussian); n=1 at origin -> -1/pi (nonclassical).
w0 = wigner_function_fock_state(0, 0.0, 0.0)
w1 = wigner_function_fock_state(1, 0.0, 0.0)
assert abs(w0 - 1.0 / np.pi) < 1e-6, f"W0(0,0)={w0}"
assert abs(w1 + 1.0 / np.pi) < 1e-6, f"W1(0,0)={w1}"
# Limiting/closed-form cross-check at a generic point vs Laguerre form, for n=0,1,2.
for n in (0, 1, 2):
    for (x, p) in [(0.3, 0.7), (1.1, -0.4), (0.0, 0.9)]:
        r2 = x * x + p * p
        closed = ((-1) ** n / np.pi) * special.eval_laguerre(n, 2 * r2) * np.exp(-r2)
        got = wigner_function_fock_state(n, x, p)
        assert abs(got - closed) < 1e-6, f"n={n} x={x} p={p}: got {got} vs {closed}"
print("wigner_function_fock_state OK", w0, w1)

# Normalization: Int W dx dp = 1 (do n=1 to confirm negativity still integrates to 1).
from scipy import integrate as _intg
norm, _ = _intg.dblquad(lambda p, x: wigner_function_fock_state(1, x, p),
                        -6, 6, lambda x: -6, lambda x: 6, epsabs=1e-6, epsrel=1e-6)
assert abs(norm - 1.0) < 1e-3, f"norm(n=1)={norm}"

# ---------- 2. schwinger_anomalous_magnetic_moment ----------
a_e = schwinger_anomalous_magnetic_moment()
closed_ae = alpha_fs / (2.0 * np.pi)
assert abs(a_e - closed_ae) < 1e-9, f"a_e={a_e} vs {closed_ae}"
assert abs(a_e - 1.16141e-3) < 1e-7, f"a_e numeric={a_e}"
# Limiting case: doubling alpha doubles a_e (linearity of the prefactor).
a_e2 = schwinger_anomalous_magnetic_moment(alpha=2.0 * alpha_fs)
assert abs(a_e2 - 2.0 * a_e) < 1e-9, f"a_e2={a_e2}"
print("schwinger_anomalous_magnetic_moment OK", a_e)

# ---------- 3. born_approximation_yukawa ----------
# Yukawa: dsigma/dOmega should match closed form |2 m V0/(hbar^2(mu^2+q^2))|^2.
m_red = m_e
V0 = 1e-28        # J*m (arbitrary small)
mu = 1e10         # 1/m
k = 5e10          # 1/m
theta = 1.0
q = 2.0 * k * np.sin(theta / 2.0)
closed = (2.0 * m_red * V0 / (hbar ** 2 * (mu ** 2 + q ** 2))) ** 2
got = born_approximation_yukawa(m_red, V0, mu, k, theta)
assert abs(got - closed) / closed < 1e-4, f"born got {got} vs {closed}"
# Limiting case: at theta->0, q->0, dsigma -> (2 m V0/(hbar^2 mu^2))^2.
got0 = born_approximation_yukawa(m_red, V0, mu, k, 1e-9)
closed0 = (2.0 * m_red * V0 / (hbar ** 2 * mu ** 2)) ** 2
assert abs(got0 - closed0) / closed0 < 1e-3, f"forward got {got0} vs {closed0}"
print("born_approximation_yukawa OK", got, closed)

# ---------- 4. voigt_profile_width ----------
# Mixed: G_fwhm = L_fwhm = 1 GHz -> Voigt FWHM ~ 1.6376 GHz (Olivero-Longbothum).
G = 1.0e9
L = 1.0e9
vw = voigt_profile_width(G, L)
ol = 0.5346 * L + np.sqrt(0.2166 * L ** 2 + G ** 2)
assert abs(vw - ol) / ol < 0.005, f"voigt mixed {vw} vs OL {ol}"
# Pure Gaussian limit (L->0): FWHM -> G.
vg = voigt_profile_width(1.0e9, 0.0)
assert abs(vg - 1.0e9) / 1.0e9 < 1e-4, f"pure gaussian {vg}"
# Pure Lorentzian limit (G->0): FWHM -> L.
vl = voigt_profile_width(0.0, 1.0e9)
assert abs(vl - 1.0e9) / 1.0e9 < 1e-9, f"pure lorentzian {vl}"
print("voigt_profile_width OK", vw, ol)

# ---------- 5. bohr_sommerfeld_quantization ----------
# Coulomb with Langer correction recovers exact hydrogen levels -Ry/(n_r+l+1)^2.
e00 = bohr_sommerfeld_quantization(0, 0)   # ground state -> -13.6057 eV
assert abs(e00 - (-Ry_eV)) < 5e-3, f"E(0,0)={e00}"
e10 = bohr_sommerfeld_quantization(1, 0)   # -Ry/4
assert abs(e10 - (-Ry_eV / 4.0)) < 5e-3, f"E(1,0)={e10}"
e01 = bohr_sommerfeld_quantization(0, 1)   # n=2 shell -> -Ry/4
assert abs(e01 - (-Ry_eV / 4.0)) < 5e-3, f"E(0,1)={e01}"
print("bohr_sommerfeld_quantization OK", e00, e10, e01)

print("ALL_TESTS_PASSED")
