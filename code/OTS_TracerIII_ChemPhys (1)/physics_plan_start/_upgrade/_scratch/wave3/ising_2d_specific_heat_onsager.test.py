# Test for ising_2d_specific_heat_onsager: C/k_B per spin via 2nd T-derivative of the
# Onsager free-energy double integral, cross-checked against Onsager's exact elliptic form.
J = k_B
T_c = m.ising_2d_onsager_tc(J)  # 2.269185... K
assert abs(T_c - 2.269185314213022) < 1e-9

def cv_exact(T):
    # Onsager 1944 exact specific heat per spin C/k_B (complete elliptic integrals;
    # scipy ellipk/ellipe take parameter mm = kappa^2).
    K = J / (k_B * T)
    kappa = 2.0 * np.sinh(2.0 * K) / np.cosh(2.0 * K)**2
    mm = kappa * kappa
    K1 = sp_special_ellipk(mm)
    E1 = sp_special_ellipe(mm)
    coth2 = 1.0 / np.tanh(2.0 * K)
    th2 = np.tanh(2.0 * K)**2
    pref = (2.0 / np.pi) * (2.0 * K * coth2)**2
    return float(pref * (K1 - E1 - (1.0 - th2) * (np.pi / 2.0 + (2.0 * th2 - 1.0) * K1)))

# pull scipy.special elliptic integrals from the const/integrate-bearing namespace
from scipy.special import ellipk as sp_special_ellipk, ellipe as sp_special_ellipe

# --- proposed_check: T=1.5 (away from Tc) -> finite, smooth, ~0.3945 ---
C15 = m.ising_2d_specific_heat_onsager(1.5, J)
assert abs(C15 - 0.394549) < 1e-4, C15
assert np.isfinite(C15) and C15 > 0.0

# --- limiting/closed-form cross-check: match exact Onsager elliptic formula away from Tc ---
for T in (1.0, 1.5, 2.0, 2.5, 3.0):
    Ci = m.ising_2d_specific_heat_onsager(T, J)
    Ce = cv_exact(T)
    assert abs(Ci - Ce) < 5e-3 * (abs(Ce) + 1.0), (T, Ci, Ce)

# --- backward compatibility: legacy 3-arg call with explicit T_c still works/ignored ---
C15b = m.ising_2d_specific_heat_onsager(1.5, J, T_c)
assert abs(C15b - C15) < 1e-9, (C15b, C15)

# --- divergence: C grows large approaching T_c (logarithmic divergence) ---
C_near = m.ising_2d_specific_heat_onsager(0.99 * T_c, J)
assert C_near > C15 * 3.0, (C_near, C15)          # far above the off-critical value
C_nearer = m.ising_2d_specific_heat_onsager(0.999 * T_c, J)
assert C_nearer > C_near, (C_nearer, C_near)      # keeps growing as t -> 0

# --- divergence amplitude sanity: leading coefficient (2/pi)(2 K_c)^2 ~ 0.4945 ---
K_c = J / (k_B * T_c)
amp = (2.0 / np.pi) * (2.0 * K_c)**2
assert abs(amp - 0.49454) < 1e-4, amp
print("ising_2d_specific_heat_onsager OK: C(1.5)=", C15, " amp=", amp)
