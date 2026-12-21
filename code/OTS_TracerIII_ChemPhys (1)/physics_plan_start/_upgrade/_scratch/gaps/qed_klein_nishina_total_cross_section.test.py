import numpy as np
from scipy import constants as const

r_e = const.physical_constants['classical electron radius'][0]
mec2_keV = (const.m_e * const.c**2) / (1e3 * const.e)

# Thomson limit: x -> 0 gives sigma_T = (8 pi/3) r_e^2.
sigma_T = (8.0 * np.pi / 3.0) * r_e**2
s_low = m.qed_klein_nishina_total_cross_section(1e-3)   # 1 eV photon, x ~ 2e-6
assert abs(s_low - sigma_T) / sigma_T < 1e-4, f"Thomson limit failed: {s_low} vs {sigma_T}"

# Closed-form Klein-Nishina total at arbitrary x must match the quadrature.
def kn_closed(E_keV):
    x = E_keV / mec2_keV
    term1 = (1 + x) / x**2 * (2 * (1 + x) / (1 + 2 * x) - np.log(1 + 2 * x) / x)
    term2 = np.log(1 + 2 * x) / (2 * x) - (1 + 3 * x) / (1 + 2 * x)**2
    return 2.0 * np.pi * r_e**2 * (term1 + term2)

for E in (100.0, mec2_keV, 1000.0, 5000.0):
    got = m.qed_klein_nishina_total_cross_section(E)
    exp = kn_closed(E)
    assert abs(got - exp) / exp < 1e-6, f"KN total mismatch at {E} keV: {got} vs {exp}"

# Cross section must fall monotonically with energy (KN suppression).
assert m.qed_klein_nishina_total_cross_section(50.0) > m.qed_klein_nishina_total_cross_section(2000.0)
print("qed_klein_nishina_total_cross_section OK", s_low, m.qed_klein_nishina_total_cross_section(mec2_keV))
