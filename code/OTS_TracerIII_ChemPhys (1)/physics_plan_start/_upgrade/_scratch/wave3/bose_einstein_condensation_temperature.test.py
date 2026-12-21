# Test for bose_einstein_condensation_temperature: Bose integral g_3/2(1) vs zeta(3/2),
# and inversion for T_c cross-checked against the 2*pi*hbar^2 closed form.
from scipy.special import zeta as sp_special_zeta, gamma as sp_special_gamma

# --- the dimensionless Bose integral equals zeta(3/2)*Gamma(3/2); recover g_3/2(1)=zeta(3/2) ---
def integrand(x):
    if x <= 0.0 or x > 700.0:
        return 0.0
    return np.sqrt(x) / np.expm1(x)
I, _ = integrate.quad(integrand, 0.0, np.inf, limit=200)
g_32 = I / sp_special_gamma(1.5)
assert abs(g_32 - sp_special_zeta(1.5)) < 1e-6, (g_32, sp_special_zeta(1.5))
assert abs(g_32 - 2.6124) < 1e-3, g_32          # cross-checks the old hard-coded constant

# --- proposed_check: Rb-87, n = 1e19 m^-3 -> T_c ~ 86 nK ---
m_Rb = 1.443e-25
n = 1e19
T_c = m.bose_einstein_condensation_temperature(n, m_Rb)
assert abs(T_c * 1e9 - 85.83) < 1.0, (T_c, T_c * 1e9)   # ~85.8 nK
assert 5e-8 < T_c < 1.5e-7

# --- closed-form cross-check (the # check): 2*pi*hbar^2/(m k_B) * (n/zeta(3/2))^(2/3) ---
T_c_closed = (2.0 * np.pi * hbar**2 / (m_Rb * k_B)) * (n / sp_special_zeta(1.5))**(2.0 / 3.0)
assert abs(T_c - T_c_closed) / T_c_closed < 1e-6, (T_c, T_c_closed)

# --- backward compatibility: 2-arg call (no dos_exponent) still works ---
T_c2 = m.bose_einstein_condensation_temperature(n, m_Rb)
assert T_c2 == T_c

# --- scaling: T_c ~ n^{2/3} (double n -> factor 2^{2/3}) ---
T_c_2n = m.bose_einstein_condensation_temperature(2.0 * n, m_Rb)
assert abs(T_c_2n / T_c - 2.0**(2.0 / 3.0)) < 1e-6, (T_c_2n / T_c)

# --- generality: a different DOS exponent (harmonic-trap-like) changes the integral/T_c ---
T_c_trap = m.bose_einstein_condensation_temperature(n, m_Rb, dos_exponent=2.0)
assert np.isfinite(T_c_trap) and T_c_trap > 0.0
assert abs(T_c_trap - T_c) > 1e-9, (T_c_trap, T_c)   # no longer the zeta(3/2) prefactor
print("bose_einstein_condensation_temperature OK: g_3/2=", g_32, " Tc=", T_c * 1e9, "nK")
