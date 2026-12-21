# Composite Schwarzschild thermodynamics: each piece has an exact closed-form cross-check.
M = 1.989e30   # one solar mass (kg)
res = gr_blackhole_specific_heat_hawking_luminosity(M)

assert isinstance(res, dict), f"return must be dict, got {type(res)}"
for key in ('surface_gravity', 'hawking_temperature', 'entropy', 'heat_capacity', 'luminosity'):
    assert key in res, f"missing key {key}"
    assert isinstance(res[key], float), f"{key} must be float, got {type(res[key])}"

# (1) surface gravity kappa = c^4/(4 G M)
kappa_cf = c**4 / (4.0 * G * M)
assert abs(res['surface_gravity'] - kappa_cf) / kappa_cf < 1e-9, \
    f"kappa {res['surface_gravity']:.6e} vs {kappa_cf:.6e}"

# (2) Hawking temperature T_H = hbar c^3 / (8 pi G M k_B)
T_cf = hbar * c**3 / (8.0 * math.pi * G * M * k_B)
assert abs(res['hawking_temperature'] - T_cf) / T_cf < 1e-9, \
    f"T_H {res['hawking_temperature']:.6e} vs {T_cf:.6e}"

# (3) entropy S = 4 pi G M^2 k_B / (hbar c)
S_cf = 4.0 * math.pi * G * M**2 * k_B / (hbar * c)
assert abs(res['entropy'] - S_cf) / S_cf < 1e-9, f"S {res['entropy']:.6e} vs {S_cf:.6e}"

# (4) heat capacity C = -8 pi G M^2 k_B / (hbar c)  (negative)
C_cf = -8.0 * math.pi * G * M**2 * k_B / (hbar * c)
assert res['heat_capacity'] < 0.0, "Schwarzschild heat capacity must be negative"
assert abs(res['heat_capacity'] - C_cf) / abs(C_cf) < 1e-8, \
    f"C {res['heat_capacity']:.6e} vs {C_cf:.6e}"

# (5) luminosity: geometric-optics grey body L = (27 pi r_s^2 / 4) * sigma_SB * T_H^4,
#     with sigma_SB = pi^2 k_B^4 / (60 hbar^3 c^2) (the integral INT = pi^4/15 reconstructs it).
r_s = 2.0 * G * M / c**2
sigma_SB = math.pi**2 * k_B**4 / (60.0 * hbar**3 * c**2)
L_cf = (27.0 * math.pi * r_s**2 / 4.0) * sigma_SB * T_cf**4
assert abs(res['luminosity'] - L_cf) / L_cf < 1e-6, \
    f"L {res['luminosity']:.6e} vs {L_cf:.6e}"
assert res['luminosity'] > 0.0

print(f"OK BH: kappa={res['surface_gravity']:.4e} T={res['hawking_temperature']:.4e} "
      f"S={res['entropy']:.4e} C={res['heat_capacity']:.4e} L={res['luminosity']:.4e}")
