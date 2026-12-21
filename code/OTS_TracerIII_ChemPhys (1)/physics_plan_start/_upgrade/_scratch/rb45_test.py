import math
from scipy import special

# ---- 1. bec_heat_capacity_below_tc ----
cusp = bec_heat_capacity_below_tc(1.0, 1.0)
assert abs(cusp - 1.9257) < 0.02, f"BEC cusp {cusp}"
half = bec_heat_capacity_below_tc(0.5, 1.0)
assert abs(half - 1.9257 * 0.5 ** 1.5) < 0.01, f"BEC half {half}"
# limiting/closed-form cross-check: ratio recovered ~0.5135
ratio = special.zeta(2.5) / special.zeta(1.5)
assert abs((4.0 / 15.0) * cusp - ratio) < 0.01, f"ratio {ratio}"
print("OK bec_heat_capacity_below_tc", cusp, half)

# ---- 2. chemical_potential_fermi_gas_low_T ----
E_F = 1.0  # joules (units cancel)
# kT/E_F = 0.1 -> T = 0.1*E_F/k_B
T1 = 0.1 * E_F / k_B
mu1 = chemical_potential_fermi_gas_low_T(E_F, T1)
somm1 = E_F * (1 - math.pi ** 2 / 12 * 0.1 ** 2)
assert abs(mu1 / E_F - 0.99178) < 5e-3, f"mu1 {mu1}"
assert abs(mu1 / E_F - somm1 / E_F) < 5e-3, f"mu1 vs Sommerfeld {mu1} {somm1}"
# limiting case T->0 -> E_F
mu0 = chemical_potential_fermi_gas_low_T(E_F, 1e-6 * E_F / k_B)
assert abs(mu0 / E_F - 1.0) < 1e-3, f"mu0 {mu0}"
# high T (kT/E_F=0.5): integral solution remains finite & below E_F
mu_hi = chemical_potential_fermi_gas_low_T(E_F, 0.5 * E_F / k_B)
assert mu_hi < E_F, f"mu_hi {mu_hi}"
print("OK chemical_potential_fermi_gas_low_T", mu1 / E_F, mu0 / E_F, mu_hi / E_F)

# ---- 3. electronic_specific_heat_coefficient ----
n = 8.5e28
E_F_cu = 7.0 * eV
gamma = electronic_specific_heat_coefficient(n, E_F_cu)
gamma_cf = math.pi ** 2 * n * k_B ** 2 / (2 * E_F_cu)
assert abs(gamma - gamma_cf) / gamma_cf < 0.02, f"gamma {gamma} vs {gamma_cf}"
assert abs(gamma_cf - 71.0) / 71.0 < 0.05, f"gamma_cf {gamma_cf}"  # ~71 J/m^3/K^2
print("OK electronic_specific_heat_coefficient", gamma, gamma_cf)

# ---- 4. chapman_enskog_viscosity ----
# hard-sphere limit (Omega_star=1 explicit): N2 ~ 1.7e-5 Pa s
mu_hs = chapman_enskog_viscosity(300.0, 4.65e-26, 3.7e-10, Omega_star=1)
assert abs(mu_hs - 1.7e-5) / 1.7e-5 < 0.15, f"mu_hs {mu_hs}"
# LJ collision integral at T*=1 -> ~1.59 (Neufeld)
Om = _lj_collision_integral_22(1.0)
assert abs(Om - 1.59) < 0.12, f"Omega(2,2)* {Om}"
# computed-LJ viscosity path runs and yields a positive finite value
mu_lj = chapman_enskog_viscosity(300.0, 4.65e-26, 3.7e-10, Omega_star=None,
                                 epsilon_well=100.0 * k_B, potential='LJ')
assert mu_lj > 0 and math.isfinite(mu_lj), f"mu_lj {mu_lj}"
print("OK chapman_enskog_viscosity", mu_hs, Om, mu_lj)

# ---- 5. kramers_escape_rate ----
E_b = 1.0
def Vfun(x):
    return E_b * (x * x - 1.0) ** 2
kT = 0.1 * E_b
k_exact = kramers_escape_rate(Vfun, T=None, gamma_friction=1.0, m=1.0,
                              x_well=-1.0, x_barrier=0.0, x_abs=3.0, kT=kT)
# harmonic Kramers cross-check: V''(x)=E_b*(12x^2-4); at well x=+-1 -> 8E_b; barrier x=0 -> -4E_b
omega_w = math.sqrt(8.0 * E_b / 1.0)
omega_b = math.sqrt(4.0 * E_b / 1.0)
k_kramers = (omega_w * omega_b / (2 * math.pi * 1.0)) * math.exp(-E_b / kT)
rel = abs(k_exact - k_kramers) / k_kramers
assert k_exact > 0 and math.isfinite(k_exact), f"k_exact {k_exact}"
assert rel < 0.5, f"Kramers vs exact rel={rel} (exact {k_exact}, kramers {k_kramers})"
# limiting: raising kT toward E_b increases the rate (barrier easier)
k_hot = kramers_escape_rate(Vfun, T=None, gamma_friction=1.0, m=1.0,
                            x_well=-1.0, x_barrier=0.0, x_abs=3.0, kT=0.3 * E_b)
assert k_hot > k_exact, f"k_hot {k_hot} not > k_exact {k_exact}"
print("OK kramers_escape_rate", k_exact, k_kramers, rel)

print("ALL TESTS OK")
